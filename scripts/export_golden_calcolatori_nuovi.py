#!/usr/bin/env python3
"""Genera tests/fixtures/calcolatori_nuovi_golden.json: risultati di riferimento dei calcolatori g5, oc2, oc4, oc6, oc7, r2, r3.

Prodotte dall'implementazione Python (src/logic/calcolatori.py) e verificate da pytest e da `node --test`; i casi con un totale a zero
valgono `null` (calcolo non definito). Rigenerare solo se la logica cambia volontariamente:

    python scripts/export_golden_calcolatori_nuovi.py
"""
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data.kpi_catalog import CALCOLATORI_KPI  # noqa: E402
from src.logic.calcolatori import calcola_kpi  # noqa: E402

OUTPUT = ROOT / "tests" / "fixtures" / "calcolatori_nuovi_golden.json"
NUOVI = ["g5", "oc2", "oc4", "oc6", "oc7", "r2", "r3"]
OPZIONALI = [None, 20.0, 40.0, 50.0]      # None = campo lasciato vuoto
GRIGLIE = {  # numero di input -> (valori interi, valori percentuali)
    2: ([0, 1, 3, 4, 6, 10], [0.0, 10.0, 18.0, 28.0, 33.0, 45.0]),
    3: ([0, 3, 6, 10], [0.0, 18.0, 28.0, 45.0]),
    4: ([0, 3, 10], [0.0, 18.0, 45.0]),
}


def costruisci():
    out = {}
    for kid in NUOVI:
        cfg = CALCOLATORI_KPI[kid]
        interi, perc = GRIGLIE[len([i for i in cfg["inputs"] if not i.get("facoltativo")])]
        nomi = [i["name"] for i in cfg["inputs"]]
        casi = []
        # gli input facoltativi (g5: quota di legge, scelta C6) si provano anche omessi
        griglie = [(OPZIONALI if i.get("facoltativo") else interi if i["type"] == "int" else perc) for i in cfg["inputs"]]
        for combo in itertools.product(*griglie):
            inputs = {n: v for n, v in zip(nomi, combo) if v is not None}
            r = calcola_kpi(kid, inputs)
            casi.append({"inputs": inputs, "risultato": None if r is None else [r[0], r[1]]})
        out[kid] = casi
    return out


if __name__ == "__main__":
    dati = costruisci()
    OUTPUT.write_text(json.dumps(dati, ensure_ascii=False, indent=None, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"Scritti {sum(len(v) for v in dati.values())} casi in {OUTPUT.relative_to(ROOT)}")
