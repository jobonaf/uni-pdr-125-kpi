# tests/test_issue_conformita.py — le bozze delle issue C1, C2, C4-C8 (issues/conformita-norma/) restano coerenti con il catalogo e con la documentazione.
import json
import pathlib
import re
import subprocess

import pytest

from src.data.kpi_catalog import AREE

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / "issues" / "conformita-norma"
SIGLE = ["C1", "C2", "C4", "C5", "C6", "C7", "C8"]      # C3 («Parziale») è risolta: non ha una bozza
NORMA = json.loads((ROOT / "tests" / "fixtures" / "uni_pdr_125_prospetti.json").read_text(encoding="utf-8"))
DOC = (ROOT / "docs" / "conformita-norma.md").read_text(encoding="utf-8")


def _testo(nome):
    return (DIR / f"{nome}.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("sigla", SIGLE)
def test_struttura_della_bozza(sigla):
    t = _testo(sigla)
    righe = t.splitlines()
    assert righe[0].startswith(f"# [Norma {sigla}] ") and righe[1] == ""
    for sezione in ("**Decisione richiesta:**", "## Cosa dice la norma", "## Cosa fa oggi lo strumento", "## Opzioni", "## Proposta", "criteri di accettazione"):
        assert sezione in t, f"{sigla}: manca «{sezione}»"
    assert "- [ ] " in t and "docs/conformita-norma.md" in t


@pytest.mark.parametrize("sigla", SIGLE)
def test_sigla_presente_nel_documento_di_conformita(sigla):
    assert f"| **{sigla}** |" in DOC


def test_titoli_univoci_e_epic_con_segnaposto():
    titoli = [_testo(s).splitlines()[0] for s in SIGLE]
    assert len(set(titoli)) == 7
    epic = _testo("00-epic")
    assert "{{ELENCO}}" in epic and all(s in epic for s in ("C1", "C2", "C3", "C7", "C8"))


def test_c1_massimi_punti_ricalcolati_dal_catalogo():
    t = _testo("C1")
    A = {a["id"]: a for a in AREE}
    for aid, extra, etichetta in (("cultura", "c2", "Cultura e Strategia"), ("governance", "g5", "Governance"), ("crescita", "oc5", "Opportunità di crescita")):
        applicabili = [k for k in A[aid]["kpi"] if 2 in k["fasceRichieste"]]
        con = sum(k["punti"] for k in applicabili)
        senza = sum(k["punti"] for k in applicabili if k["id"] != extra)
        assert f"| {etichetta} | {con} | {senza} |" in t, etichetta


def test_c7_totali_senza_normalizzazione_ricalcolati():
    t = _testo("C7")
    for fascia, atteso in (("1", "35,25%"), ("2", "50,5%")):
        totale = sum(sum(n["punti"][i - 1] for i in n["necessari"][fascia]) / 100 * n["peso"] for n in NORMA["aree"].values())
        assert f"{totale:g}".replace(".", ",") + "%" == atteso and f"**{atteso}**" in t
        assert totale < NORMA["soglia_certificazione"]


def test_script_di_creazione_valido_e_completo():
    sh = ROOT / "scripts" / "crea_issue_conformita.sh"
    assert subprocess.run(["bash", "-n", str(sh)], capture_output=True).returncode == 0
    testo = sh.read_text(encoding="utf-8")
    assert "gh issue create" in testo and all(s in testo for s in SIGLE) and "00-epic.md" in testo
    assert not re.search(r"gh issue (close|delete|edit)", testo)          # lo script crea soltanto
