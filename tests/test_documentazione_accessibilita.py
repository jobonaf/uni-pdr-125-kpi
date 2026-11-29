# tests/test_documentazione_accessibilita.py
# Coerenza della lista di controllo per la verifica manuale (docs/verifica-accessibilita.md).
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOC = (ROOT / "docs" / "verifica-accessibilita.md").read_text(encoding="utf-8")


def test_id_delle_righe_univoci():
    ids = re.findall(r"^\| ([A-HN]\d+) \|", DOC, re.M)
    assert len(ids) > 40 and len(ids) == len(set(ids)) and {"N1", "N8"} <= set(ids)


def test_righe_collegate_ai_difetti_noti_esistono():
    ids = set(re.findall(r"^\| ([A-H]\d+) \|", DOC, re.M))
    sezione = DOC[DOC.index("## 2."):DOC.index("## 3.")]
    for riga in re.findall(r"^\| N\d \|.*$", sezione, re.M):
        citate = re.findall(r"\b([A-H]\d+)\b", riga.split("|")[-2])
        assert citate and set(citate) <= ids, riga


def test_file_dati_di_prova_collegato_esiste():
    assert "verifica-accessibilita-esempio.json" in DOC
    assert (ROOT / "docs" / "verifica-accessibilita-esempio.json").exists()


def test_riferimenti_agid_presenti():
    assert "form.agid.gov.it" in DOC and "23 settembre" in DOC and "footer" in DOC
