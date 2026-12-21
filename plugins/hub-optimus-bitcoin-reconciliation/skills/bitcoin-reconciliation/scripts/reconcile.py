"""Offline reconciliation of explicitly sourced accounting inputs."""
from datetime import datetime
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sys

def number(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,12})?", value):
        raise ValueError(f"{field}: se requiere un decimal no negativo como texto")
    return Decimal(value)

def record(case, key):
    value = case.get(key)
    if value is not None and (not isinstance(value, dict) or
            not isinstance(value.get("source"), str) or not value["source"].strip()):
        raise ValueError(f"{key}: falta una referencia de evidencia")
    return value

def output(value, cents=False):
    return None if value is None else format(value, ".2f" if cents else "f")

def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("Se requiere fecha y hora UTC con segundos y sufijo Z")
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")

def valid_window(window):
    if not isinstance(window, list) or len(window) != 2 or utc(window[0]) >= utc(window[1]):
        raise ValueError("La ventana UTC debe tener inicio y fin con duración positiva")

def reconcile(case):
    with localcontext() as ctx:
        ctx.prec = 64
        return _reconcile(case)

def _reconcile(case):
    if not isinstance(case, dict) or case.get("network") != "bitcoin-mainnet":
        raise ValueError("Solo se admite Bitcoin mainnet")
    if type(case.get("schema_version")) is not int or case["schema_version"] != 2:
        raise ValueError("Se requiere schema_version 2; usa la plantilla actual y no inventes la atribución")
    order_ref = case.get("order_ref")
    if not isinstance(order_ref, str) or not order_ref.strip():
        raise ValueError("Se requiere order_ref, identificador saneado de la orden")
    window = case.get("window_utc")
    valid_window(window)
    raw = {k: record(case, k) for k in ("order","delivery","payout","costs_eur","valuation")}
    r = dict(raw)
    blockers = {}
    settlement = quote_time = None
    for key, entry in raw.items():
        problems = []
        if entry is None:
            blockers[key] = ["missing_record"]
            continue
        if key != "valuation":
            if entry.get("order_ref") is None:
                problems.append("missing_order_ref")
            elif entry["order_ref"] != order_ref:
                problems.append("order_mismatch")
            if entry.get("window_utc") is None:
                problems.append("missing_window")
            else:
                valid_window(entry["window_utc"])
                if entry["window_utc"] != window:
                    problems.append("window_mismatch")
        if key == "payout":
            if entry.get("status") != "settled":
                problems.append("not_settled")
            elif entry.get("settled_at_utc") is None:
                problems.append("missing_settlement_time")
            elif utc(entry["settled_at_utc"]) < utc(window[0]):
                problems.append("settled_before_window")
            else:
                settlement = entry["settled_at_utc"]
        if key == "valuation":
            quote_time = entry.get("at_utc")
            if quote_time is None:
                problems.append("missing_valuation_time")
            else:
                utc(quote_time)
        if problems:
            blockers[key] = problems
            r[key] = None
    work = {}
    for key in ("order", "delivery"):
        entry = r[key]
        if entry is not None:
            if not isinstance(entry.get("basis"), str) or not entry["basis"].strip():
                raise ValueError(f"{key}: falta la base de medición")
            work[key] = number(entry.get("phs_hours"), f"{key}.phs_hours")
    comparable = len(work) == 2 and r["order"]["basis"] == r["delivery"]["basis"]
    if len(work) == 2 and not comparable:
        blockers["comparison"] = ["different_basis"]
    gap = work["delivery"] - work["order"] if comparable else None
    ratio = (work["delivery"] / work["order"] * 100
             if comparable and work["order"] != 0 else None)
    sats = r["payout"].get("net_sats") if r["payout"] is not None else None
    if r["payout"] is not None and (type(sats) is not int or not 0 <= sats <= 2_100_000_000_000_000):
        raise ValueError("payout.net_sats debe ser un entero no negativo en rango")
    cost = None
    if r["costs_eur"] is not None:
        values = [number(r["costs_eur"][k], f"costs_eur.{k}") if r["costs_eur"].get(k) is not None else None
                  for k in ("rental", "other")]
        if all(v is not None for v in values):
            cost = sum(values)
        else:
            blockers["costs_eur"] = ["incomplete_costs"]
    rate = number(r["valuation"].get("eur_per_btc"), "valuation.eur_per_btc") if r["valuation"] is not None else None
    if rate == 0:
        raise ValueError("valuation.eur_per_btc debe ser mayor que cero")
    valued = Decimal(sats) * rate / Decimal(100_000_000) if sats is not None and rate is not None else None
    margin = valued - cost if valued is not None and cost is not None else None
    return {
        "order_ref": order_ref,
        "window_utc": window,
        "blockers": blockers,
        "settled_at_utc": settlement if r["payout"] is not None else None,
        "valuation_at_utc": quote_time if r["valuation"] is not None else None,
        "work_status": "comparable" if comparable else ("different_basis" if len(work) == 2 else "missing_evidence"),
        "ordered_phs_hours": output(work.get("order")),
        "delivered_phs_hours": output(work.get("delivery")),
        "delivery_gap_phs_hours": output(gap),
        "delivery_ratio_pct": output(ratio, True),
        "net_payout_sats": sats,
        "cost_eur": output(cost, True),
        "payout_valued_eur": output(valued, True),
        "margin_valued_eur": output(margin, True),
        "evidence": {k: v["source"] for k, v in raw.items() if v is not None}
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
        print(json.dumps(reconcile(json.loads(raw, object_pairs_hook=unique_object)), indent=2, ensure_ascii=False))
    except (ValueError, OSError) as exc:
        sys.exit(f"Entrada no conciliada: {exc}")
