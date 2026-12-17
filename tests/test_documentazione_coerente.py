# tests/test_documentazione_coerente.py
# README e publiccode.yml devono descrivere lo strumento com'è oggi: sito statico, solo web, terminologia dell'interfaccia.
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
PUBLICCODE = yaml.safe_load((ROOT / "publiccode.yml").read_text(encoding="utf-8"))
DESCRIZIONE = PUBLICCODE["description"]["it"]
PAROLE_INGLESI = re.compile(r"\b(dashboard|report|score|export|import|radar chart|bar chart|deploy)\b", re.I)


def test_versione_e_data_del_readme_come_in_publiccode():
    versione = re.search(r"\*\*Versione:\*\* (\S+)", README).group(1)
    data = re.search(r"\*\*Ultimo aggiornamento:\*\* (\S+)", README).group(1)
    assert versione == PUBLICCODE["softwareVersion"], "aggiornare la versione in fondo al README a ogni rilascio"
    assert data == str(PUBLICCODE["releaseDate"]), "aggiornare la data in fondo al README a ogni rilascio"


def test_publiccode_descrive_un_sito_statico_solo_web():
    assert PUBLICCODE["platforms"] == ["web"]
    testo = DESCRIZIONE["longDescription"]
    assert "Streamlit" not in testo and not re.search(r"Linux|Windows|installabile", testo)
    assert PUBLICCODE["landingURL"].startswith("https://jobonaf.github.io/uni-pdr-125-kpi")


def test_publiccode_rispetta_i_limiti_di_lunghezza():
    assert len(DESCRIZIONE["shortDescription"]) <= 150
    assert 150 <= len(DESCRIZIONE["longDescription"]) <= 10000


def test_publiccode_e_readme_con_terminologia_italiana():
    testi = [PUBLICCODE["name"], DESCRIZIONE["localisedName"], DESCRIZIONE["shortDescription"],
             DESCRIZIONE["longDescription"], *DESCRIZIONE["features"]]
    for testo in testi:
        assert not PAROLE_INGLESI.search(testo), testo
    funzionalita = README[README.index("## Funzionalità principali"):README.index("## Riferimenti normativi")]
    assert not PAROLE_INGLESI.search(funzionalita)


def test_il_nome_e_quello_mostrato_dal_sito():
    index = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    titolo = re.search(r"<title>(.*?)</title>", index).group(1)
    assert PUBLICCODE["name"] == titolo and README.startswith(f"# {titolo}\n")


def test_screenshot_e_file_collegati_esistono():
    for url in DESCRIZIONE["screenshots"]:
        assert (ROOT / "docs" / "screenshots" / url.rsplit("/", 1)[1]).exists(), url
    assert (ROOT / "scripts" / "genera_screenshot.py").exists()
    assert "(LICENSE)" in README and (ROOT / "LICENSE").exists()


def test_contatto_e_checklist_di_rilascio_documentati():
    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert README.count("jobonaf@proton.me") >= 2
    assert "## Rilascio" in contributing and "softwareVersion" in contributing and "informativa-privacy.html" in contributing
    assert "(README.md#rilascio" not in README                      # il link del README punta a CONTRIBUTING.md
    assert "CONTRIBUTING.md#rilascio" in README
