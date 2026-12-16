# tests/test_testi_per_chi_compila.py
# I testi mostrati a chi compila non devono contenere codici interni (oc1, ge4, «scelta C8»…) né
# anglicismi evitabili. I codici restano nel codice e nella documentazione per sviluppatori.
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOGO = json.loads((ROOT / "frontend" / "static" / "data" / "kpi-catalog.json").read_text(encoding="utf-8"))
CHIAVI_TESTO = {"nome", "testo", "descrizione", "misurazione", "nota", "interpretazione", "titolo", "riferimento",
                "label", "aiuto", "risultato", "etichetta", "intestazione"}
IDS = {k["id"] for a in CATALOGO["aree"] for k in a["kpi"]}
CODICI = re.compile(r"\b(?:" + "|".join(sorted(IDS, key=len, reverse=True)) + r"|C[1-8])\b|\bKPI\b")
# h1…h6 sono anche i titoli HTML: nell'interfaccia si cercano gli altri codici
CODICI_UI = re.compile(r"\b(?:" + "|".join(sorted(IDS - {f"h{i}" for i in range(1, 7)}, key=len, reverse=True)) + r"|C[1-8])\b|\bKPI\b")
ANGLICISMI = re.compile(r"\b(?:benchmark|policy|policies|benefit|bias|panel|turnover|leadership|unconscious|back to work|"
                        r"smart working|total reward|well-being|engagement|report|dashboard|score)\b", re.I)


def _testi(nodo, chiave=None):
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            if k != "ateco":
                yield from _testi(v, k)
    elif isinstance(nodo, list):
        for v in nodo:
            yield from _testi(v, chiave)
    elif isinstance(nodo, str) and chiave in CHIAVI_TESTO:
        yield nodo


def test_il_catalogo_non_mostra_codici_interni():
    trovati = [(t[:80], m.group()) for t in _testi(CATALOGO) for m in [CODICI.search(t)] if m]
    assert not trovati, trovati


def test_il_catalogo_non_ha_anglicismi_evitabili():
    trovati = [(t[:80], m.group()) for t in _testi(CATALOGO) for m in [ANGLICISMI.search(t)] if m]
    assert not trovati, trovati


def test_l_interfaccia_non_mostra_codici_interni():
    for nome in ["frontend/index.html", "frontend/informativa-privacy.html", "frontend/static/js/app.js"]:
        testo = (ROOT / nome).read_text(encoding="utf-8")
        testo = re.sub(r"<!--.*?-->", "", testo, flags=re.S)
        testo = re.sub(r'(?:href|src)="[^"]*"', "", testo)             # gli indirizzi (es. %C3%A0) non sono testo
        if nome.endswith(".html"):
            testo = re.sub(r"<[^>]+>", " ", testo)                     # restano i soli testi visibili
        testo = re.sub(r"(?m)^\s*//.*$|\s//\s.*$", "", testo)          # commenti JS
        trovati = sorted({m.group() for m in CODICI_UI.finditer(testo)})
        assert not trovati, f"{nome}: {trovati}"
