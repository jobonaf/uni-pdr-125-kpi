#!/usr/bin/env python3
"""Genera tests/fixtures/calcolatori_golden.json: risultati dei sei calcolatori storici (oc1, oc3, oc5, r1, ge4, ge5).

Prodotte dall'implementazione Python (src/logic/calcolatori.py) e verificate da pytest e da `node --test`. Nata come copia del comportamento
originale (versione 0.2.0); rigenerata quando la norma ha imposto di togliere «Parziale». Le soglie sono verificate in modo indipendente
da tests/test_calcolatori.py (test_soglie_della_norma). Rigenerare solo se la logica cambia volontariamente:

    python scripts/export_golden_calcolatori.py
"""
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data.kpi_catalog import CALCOLATORI_KPI  # noqa: E402
from src.logic.calcolatori import calcola_valore, valuta  # noqa: E402

OUTPUT = ROOT / "tests" / "fixtures" / "calcolatori_golden.json"
STORICI = ["oc1", "oc3", "oc5", "r1", "ge4", "ge5"]


def griglia(inp):
    if inp["type"] == "int":
        vals = [0, 1, 2, 3, 5, 7, 10, 25, 40, 80, 100, 250]
    elif inp["name"].startswith("perc_"):
        vals = [0.0, 5.0, 12.5, 25.0, 30.0, 38.5, 40.0, 49.9, 50.0, 62.5, 100.0]
    elif inp["name"].startswith("retr_"):
        vals = [0.0, 18000.0, 20000.0, 25000.0, 27000.0, 30000.0, 32000.0, 35000.0, 40000.0]
    else:
        vals = [0.0, 1.0, 5.0, 8.0, 10.0, 12.0, 15.0, 80.0, 100.0]
    lo, hi = inp.get("min"), inp.get("max")
    return [v for v in vals if (lo is None or v >= lo) and (hi is None or v <= hi)]


def costruisci():
    out = {}
    for kid in STORICI:
        cfg = CALCOLATORI_KPI[kid]
        formula = [i for i in cfg["inputs"] if not i.get("storico")]    # il valore dell'anno precedente (tendenza) non entra in formula
        nomi = [i["name"] for i in formula]
        casi = []
        for combo in itertools.product(*[griglia(i) for i in formula]):
            inputs = dict(zip(nomi, combo))
            valore = calcola_valore(cfg, inputs)
            casi.append({"inputs": inputs, "valore": valore, "valutazione": valuta(cfg, valore)})
        out[kid] = casi
    return out


if __name__ == "__main__":
    dati = costruisci()
    OUTPUT.write_text(json.dumps(dati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Scritti {sum(len(v) for v in dati.values())} casi in {OUTPUT.relative_to(ROOT)}")
