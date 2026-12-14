# tests/test_calcolatori.py
import json
import pathlib

import pytest

from src.data.kpi_catalog import CALCOLATORI_KPI, AREE
from src.logic.calcolatori import calcola_valore, valuta, calcola_kpi

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = json.loads((ROOT / "tests" / "fixtures" / "calcolatori_golden.json").read_text(encoding="utf-8"))


def _casi():
    for kpi_id, casi in GOLDEN.items():
        for c in casi:
            yield pytest.param(kpi_id, c, id=f"{kpi_id}-{'-'.join(str(v) for v in c['inputs'].values())}")


@pytest.mark.parametrize("kpi_id,caso", list(_casi()))
def test_identico_al_comportamento_originale(kpi_id, caso):
    """Le fixture 'golden' sono state generate con le lambda originali (v0.2.0)."""
    config = CALCOLATORI_KPI[kpi_id]
    valore = calcola_valore(config, caso["inputs"])
    assert valore == pytest.approx(caso["valore"], rel=1e-12, abs=1e-12)
    assert valuta(config, valore) == caso["valutazione"]


def test_catalogo_calcolatori_serializzabile_json():
    """Prerequisito per la migrazione a JavaScript (issue #23)."""
    assert json.loads(json.dumps(CALCOLATORI_KPI)) == CALCOLATORI_KPI


def test_calcolatori_riferiscono_kpi_quantitativi_esistenti():
    quantitativi = {k["id"] for a in AREE for k in a["kpi"] if k["tipo"] == "quantitativo"}
    assert set(CALCOLATORI_KPI) <= quantitativi


def test_formule_usano_solo_input_dichiarati():
    for kpi_id, cfg in CALCOLATORI_KPI.items():
        nomi = {i["name"] for i in cfg["inputs"]}
        usati = {v for k, v in cfg["formula"].items() if k != "tipo"}
        assert usati <= nomi, kpi_id


def test_calcola_kpi_esempi():
    assert calcola_kpi("r1", {"retr_uomini": 30000.0, "retr_donne": 27000.0, "gap_prec": 20.0}) == (pytest.approx(10.0), "No")
    assert calcola_kpi("oc5", {"donne_responsabili": 4, "totale_responsabili": 10, "perc_prec": 30.0}) == (pytest.approx(40.0), "Sì")


def test_calcola_kpi_senza_anno_precedente_non_da_esito_dove_la_norma_chiede_la_tendenza():
    assert calcola_kpi("oc5", {"donne_responsabili": 4, "totale_responsabili": 10}) is None
    assert calcola_kpi("r1", {"retr_uomini": 30000.0, "retr_donne": 28000.0}) is None
    assert calcola_kpi("oc1", {"perc_donne_corrente": 40, "perc_donne_precedente": 30}) == (pytest.approx(10.0), "Sì")   # senza tendenza


def test_calcola_kpi_input_mancanti_o_kpi_senza_calcolatore():
    assert calcola_kpi("oc5", {"donne_responsabili": 4}) is None
    assert calcola_kpi("oc5", {"donne_responsabili": 4, "totale_responsabili": ""}) is None
    assert calcola_kpi("c1", {}) is None


def test_calcola_kpi_divisione_per_zero_restituisce_none():
    assert calcola_kpi("oc5", {"donne_responsabili": 4, "totale_responsabili": 0}) is None
