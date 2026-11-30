# tests/test_environment.py
# requirements-dev.txt (pip, usato dalla CI) ed environment.yml (conda) devono dichiarare gli stessi strumenti,
# e il progetto non deve più dipendere da Streamlit e dalle sue librerie.
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOMI_CONDA = {"playwright": "playwright-python"}   # su conda-forge «playwright» è il pacchetto Node
RIMOSSE = {"streamlit", "plotly", "pandas", "numpy"}


def _nomi(percorso):
    righe = (ROOT / percorso).read_text(encoding="utf-8").splitlines()
    return {re.split(r"[<>=!~ ]", r.strip(), maxsplit=1)[0].lower() for r in righe if r.strip() and not r.startswith("#")}


def _dipendenze_conda():
    nomi = set()
    for riga in (ROOT / "environment.yml").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s+- ([A-Za-z0-9_.\-]+)", riga)
        if m:
            nomi.add(m.group(1).lower())
    return nomi


def test_strumenti_di_test_allineati_tra_pip_e_conda():
    conda = _dipendenze_conda()
    mancanti = {NOMI_CONDA.get(n, n) for n in _nomi("requirements-dev.txt")} - conda
    assert not mancanti, f"in requirements-dev.txt ma non in environment.yml: {sorted(mancanti)}"
    assert "nodejs" in conda and "playwright" not in conda


def test_nessuna_dipendenza_da_streamlit_e_librerie_collegate():
    for f in ("requirements.txt", "requirements-dev.txt"):
        assert not (_nomi(f) & RIMOSSE), f
    assert not (_dipendenze_conda() & RIMOSSE)
    assert not (ROOT / "streamlit_app.py").exists() and not (ROOT / "src" / "ui").exists()
