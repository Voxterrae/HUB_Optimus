"""Aritmética de importes EUR ya extraídos. No OCR ni acceso de red."""
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

CENT = Decimal("0.01")

def money(x):
    if not isinstance(x, str) or not re.fullmatch(r"-?\d{1,12}(?:\.\d{1,2})?", x):
        raise ValueError(f"Se esperaba una cadena decimal EUR: {x!r}")
    return Decimal(x).quantize(CENT)

def nonblank(x):
    if not isinstance(x, str) or not x.strip():
        raise ValueError("Identificador o referencia vacíos")
    return x

def verify(data):
    budget = None if data.get("limite_eur") is None else money(data["limite_eur"])
    output, ids = [], set()
    for offer in data["ofertas"]:
        key = nonblank(offer["id"])
        if key in ids:
            raise ValueError(f"oferta duplicada: {key}")
        ids.add(key)
        values, reasons, unknown = [], [], False
        for line in offer["partidas"]:
            ref = nonblank(line["ref"])
            state = line["estado"]
            if state not in {"firme", "provisional", "no_consta"}:
                raise ValueError(f"estado de partida inválido: {state}")
            if state == "no_consta":
                if line["importe_eur"] is not None:
                    raise ValueError("Un importe desconocido debe ser null")
                unknown = True
            else:
                values.append(money(line["importe_eur"]))
            if state != "firme":
                reasons.append({"motivo": state, "ref": ref})
        for item in offer["condiciones"]:
            name, ref, state = nonblank(item["nombre"]), nonblank(item["ref"]), item["estado"]
            if state not in {"confirmada", "provisional", "no_consta", "excluida"}:
                raise ValueError(f"estado de condición inválido: {state}")
            if state != "confirmada":
                reasons.append({"motivo": f"{name}: {state}", "ref": ref})
        declared = offer.get("declarado_eur")
        total = sum(values, Decimal("0.00")) if values else None
        delta = None
        if declared is not None:
            ref = nonblank(offer.get("ref_total"))
            declared = money(declared)
            if total is not None and not unknown:
                delta = (total - declared).quantize(CENT)
                if delta:
                    reasons.append({"motivo": "total declarado no cuadra", "ref": ref})
        closed = total is not None and not unknown and not reasons
        status = "cerrado" if closed else "incompleto" if unknown or total is None else "no_cerrado"
        def fmt(n):
            return None if n is None else f"{n:.2f}"
        margin = budget - total if not unknown and total is not None and budget is not None else None
        output.append({"id": key, "estado": status, "total_partidas_con_importe_eur": fmt(total),
                       "total_declarado_eur": fmt(declared), "diferencia_eur": fmt(delta),
                       "margen_aritmetico_eur": fmt(margin), "margen_confirmado_eur": fmt(margin) if closed else None,
                       "motivos": reasons})
    return output

if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("uso: comprobar.py archivo.json")
        print(json.dumps(verify(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))),
                         ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        sys.exit(f"Entrada no válida: {exc}")
