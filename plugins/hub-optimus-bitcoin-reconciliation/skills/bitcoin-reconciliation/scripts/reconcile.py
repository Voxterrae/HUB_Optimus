"""Offline reconciliation of explicitly sourced accounting inputs."""
from datetime import datetime
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
import json
from pathlib import Path
import re
import sys
import unicodedata


MAX_SATS = 2_100_000_000_000_000
SCOPED = {"source", "order_ref", "window_utc"}
FIELDS = {
    "order": SCOPED | {"basis", "phs_hours"},
    "delivery": SCOPED | {"basis", "phs_hours"},
    "payout": SCOPED | {"status", "settled_at_utc", "net_sats", "payout_ref"},
    "costs_eur": SCOPED | {"rental", "other"},
    "valuation": {"source", "at_utc", "eur_per_btc"},
}
CASE_FIELDS = {"network", "schema_version", "order_ref", "window_utc", "payouts"} | set(FIELDS)


def number(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,12})?", value):
        raise ValueError(f"{field}: se requiere un decimal no negativo como texto")
    return Decimal(value)


def output(value, cents=False):
    return None if value is None else format(value, ".2f" if cents else "f")


def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("Se requiere fecha y hora UTC con segundos y sufijo Z")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")


def valid_window(window):
    if not isinstance(window, list) or len(window) != 2 or utc(window[0]) >= utc(window[1]):
        raise ValueError("La ventana UTC debe tener inicio y fin con duración positiva")


def valid_reference(value):
    # Invisible formatting, control codes and unpaired surrogates can hide duplicates.
    return (isinstance(value, str) and bool(value.strip())
            and all(unicodedata.category(c) not in {"Cf", "Cc", "Cs"} for c in value))


def record(entry, kind, label, case, evidence):
    if entry is None:
        return ["missing_record"]
    if not isinstance(entry, dict):
        hint = ". Para varios pagos usa payouts" if kind == "payout" else ""
        raise ValueError(f"{label} requiere un objeto{hint}")
    if entry.keys() - FIELDS[kind]:
        raise ValueError(f"{label} contiene campos no admitidos")
    if not valid_reference(entry.get("source")):
        raise ValueError(f"{label}: falta una referencia de evidencia válida")
    evidence[label] = entry["source"]
    problems = []
    if kind == "valuation":
        if entry.get("at_utc") is None:
            return ["missing_valuation_time"]
        utc(entry["at_utc"])
        return problems
    if entry.get("order_ref") is None:
        problems.append("missing_order_ref")
    elif entry["order_ref"] != case["order_ref"]:
        problems.append("order_mismatch")
    if entry.get("window_utc") is None:
        problems.append("missing_window")
    else:
        valid_window(entry["window_utc"])
        if entry["window_utc"] != case["window_utc"]:
            problems.append("window_mismatch")
    return problems


def identity(value):
    # Flag ambiguous matches for review. Never silently discard a payment.
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def payments(case, blockers, evidence):
    batch = "payouts" in case
    if batch and "payout" in case:
        raise ValueError("Usa payout o payouts por separado, nunca ambos")
    rows = case["payouts"] if batch else [case.get("payout")]
    if not isinstance(rows, list) or not rows:
        raise ValueError("payouts requiere una lista no vacía de pagos")
    seen_refs, seen_sources = set(), set()
    settlements = []
    for index, row in enumerate(rows):
        label = f"payouts[{index}]" if batch else "payout"
        problems = record(row, "payout", label, case, evidence)
        if row is None:
            blockers[label] = problems
            continue
        ref = row.get("payout_ref")
        if batch or "payout_ref" in row:
            if not valid_reference(ref):
                problems.append("missing_payout_ref")
            else:
                token = identity(ref)
                if token in seen_refs:
                    problems.append("duplicate_payout_ref")
                seen_refs.add(token)
        source = identity(row["source"])
        if source in seen_sources:
            problems.append("duplicate_payout_source")
        seen_sources.add(source)
        if row.get("status") != "settled":
            problems.append("not_settled")
        elif row.get("settled_at_utc") is None:
            problems.append("missing_settlement_time")
        elif utc(row["settled_at_utc"]) < utc(case["window_utc"][0]):
            problems.append("settled_before_window")
        if problems:
            blockers[label] = problems
            continue
        sats = row.get("net_sats")
        if type(sats) is not int or not 0 <= sats <= MAX_SATS:
            raise ValueError(f"{label}.net_sats debe ser un entero no negativo en rango")
        settlements.append({"payout_ref": ref, "source": row["source"],
                            "settled_at_utc": row["settled_at_utc"], "net_sats": sats})
    # Never treat a partial sum as the settled total for this order.
    if len(settlements) != len(rows):
        return None, []
    total = sum(row["net_sats"] for row in settlements)
    if total > MAX_SATS:
        raise ValueError("El total de pagos supera el rango admitido")
    return total, settlements


def reconcile(case):
    with localcontext() as ctx:
        ctx.prec = 64
        ctx.rounding = ROUND_HALF_EVEN
        return _reconcile(case)


def _reconcile(case):
    if not isinstance(case, dict) or case.get("network") != "bitcoin-mainnet":
        raise ValueError("Solo se admite Bitcoin mainnet")
    if type(case.get("schema_version")) is not int or case["schema_version"] != 2:
        raise ValueError("Se requiere schema_version 2 y atribución explícita")
    if case.keys() - CASE_FIELDS:
        raise ValueError("El caso contiene campos no admitidos")
    order_ref = case.get("order_ref")
    if not valid_reference(order_ref):
        raise ValueError("Se requiere order_ref, identificador saneado de la orden")
    window = case.get("window_utc")
    valid_window(window)
    blockers, evidence, work = {}, {}, {}
    cost = rate = quote_time = None
    missing_costs = []
    for key in ("order", "delivery", "costs_eur", "valuation"):
        entry = case.get(key)
        problems = record(entry, key, key, case, evidence)
        if problems:
            blockers[key] = problems
            continue
        if key in ("order", "delivery"):
            if not valid_reference(entry.get("basis")):
                raise ValueError(f"{key}: falta la base de medición")
            work[key] = number(entry.get("phs_hours"), f"{key}.phs_hours")
        elif key == "costs_eur":
            values = []
            for field in ("rental", "other"):
                if entry.get(field) is None:
                    missing_costs.append(field)
                else:
                    values.append(number(entry[field], f"costs_eur.{field}"))
            if missing_costs:
                blockers[key] = ["incomplete_costs"]
            else:
                cost = sum(values)
        else:
            quote_time = entry["at_utc"]
            rate = number(entry.get("eur_per_btc"), "valuation.eur_per_btc")
            if rate == 0:
                raise ValueError("valuation.eur_per_btc debe ser mayor que cero")

    status = "missing_evidence"
    gap = ratio = None
    if len(work) == 2:
        if case["order"]["basis"] != case["delivery"]["basis"]:
            status = "different_basis"
        elif not work["order"]:
            status = "zero_order"
        else:
            status = "comparable"
            gap = work["delivery"] - work["order"]
            ratio = work["delivery"] / work["order"] * 100
        if status != "comparable":
            blockers["comparison"] = [status]

    sats, settlements = payments(case, blockers, evidence)
    valued = Decimal(sats) * rate / Decimal(100_000_000) if sats is not None and rate is not None else None
    margin = valued - cost if not blockers and valued is not None and cost is not None else None
    return {
        "order_ref": order_ref,
        "window_utc": window,
        "blockers": blockers,
        "missing_cost_fields": missing_costs,
        "settled_at_utc": settlements[0]["settled_at_utc"] if len(settlements) == 1 else None,
        "settlements": settlements,
        "valuation_at_utc": quote_time,
        "work_status": status,
        "ordered_phs_hours": output(work.get("order")),
        "delivered_phs_hours": output(work.get("delivery")),
        "delivery_gap_phs_hours": output(gap),
        "delivery_ratio_pct": output(ratio, True),
        "net_payout_sats": sats,
        "cost_eur": output(cost, True),
        "payout_valued_eur": output(valued, True),
        "margin_valued_eur": output(margin, True),
        "evidence": evidence,
    }


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Clave JSON duplicada")
        result[key] = value
    return result


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("Uso: reconcile.py archivo.json")
        with Path(sys.argv[1]).open("rb") as stream:
            raw = stream.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("Entrada superior a 1 MiB")
        print(json.dumps(reconcile(json.loads(raw, object_pairs_hook=unique_object)), indent=2))
    except (ValueError, OSError, RecursionError) as exc:
        sys.exit(f"Entrada no conciliada: {exc}")
