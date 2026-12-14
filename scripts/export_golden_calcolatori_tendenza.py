#!/usr/bin/env python3
"""Genera tests/fixtures/calcolatori_tendenza_golden.json: esiti dei calcolatori con tendenza anno su anno (oc2, oc4, oc5, oc6, oc7, r1).

Prodotti dall'implementazione Python (src/logic/calcolatori.py) e verificati da pytest e da `node --test`. Includono anni precedenti
più bassi, uguali e più alti, e la parità già raggiunta. Rigenerare solo se la logica cambia volontariamente:

    python scripts/export_golden_calcolatori_tendenza.py
"""
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.data.kpi_catalog import CALCOLATORI_KPI  # noqa: E402
from src.logic.calcolatori import calcola_kpi  # noqa: E402

OUTPUT = ROOT / "tests" / "fixtures" / "calcolatori_tendenza_golden.json"
CON_TENDENZA = ["oc2", "oc4", "oc5", "oc6", "oc7", "r1"]
INTERI = [0, 3, 10]
PERC = [18.0, 33.0, 45.0, 50.0]
RETR = [26000.0, 30000.0]
GAP_PREC = [0.0, 5.0, 10.0]


def costruisci():
    out = {}
    for kid in CON_TENDENZA:
        cfg = CALCOLATORI_KPI[kid]
        nomi = [i["name"] for i in cfg["inputs"]]
        if kid == "r1":
            griglie = [RETR if n.startswith("retr_") else GAP_PREC for n in nomi]
        else:
            griglie = [INTERI if i["type"] == "int" else PERC for i in cfg["inputs"]]
        casi = []
        for combo in itertools.product(*griglie):
            inputs = dict(zip(nomi, combo))
            if kid in ("oc5", "oc6", "oc7") and inputs.get("totale_responsabili", 1) == 0:
                continue
            try:
                r = calcola_kpi(kid, inputs)
            except ZeroDivisionError:
                r = None
            casi.append({"inputs": inputs, "risultato": None if r is None else [r[0], r[1]]})
        out[kid] = casi
    return out


if __name__ == "__main__":
    dati = costruisci()
    OUTPUT.write_text(json.dumps(dati, ensure_ascii=False, indent=None, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"Scritti {sum(len(v) for v in dati.values())} casi in {OUTPUT.relative_to(ROOT)}")
