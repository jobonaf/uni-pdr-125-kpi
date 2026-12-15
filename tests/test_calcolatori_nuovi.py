# tests/test_calcolatori_nuovi.py — calcolatori g5, oc2, oc4, oc6, oc7, r2, r3 (issue #15).
import json
import pathlib

import pytest

from src.data.kpi_catalog import AREE, CALCOLATORI_KPI
from src.logic.calcolatori import calcola_kpi, valuta

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = json.loads((ROOT / "tests" / "fixtures" / "calcolatori_nuovi_golden.json").read_text(encoding="utf-8"))

# (indicatore, input, valore atteso, valutazione attesa): calcolati a mano, indipendenti dal codice
A_MANO = [
    ("g5", {"donne_cda": 3, "uomini_cda": 6}, 100 / 3, "Sì"),        # esattamente 1/3
    ("g5", {"donne_cda": 6, "uomini_cda": 3}, 100 / 3, "Sì"),        # vale anche a generi invertiti
    ("g5", {"donne_cda": 2, "uomini_cda": 6}, 25.0, "No"),
    ("g5", {"donne_cda": 5, "uomini_cda": 5}, 50.0, "Sì"),
    ("oc2", {"perc_donne": 45, "media_settore": 33, "perc_donne_prec": 0.0}, 12.0, "Sì"),
    ("oc2", {"perc_donne": 43, "media_settore": 33, "perc_donne_prec": 0.0}, 10.0, "Sì"),    # sulla soglia
    ("oc2", {"perc_donne": 42.5, "media_settore": 33, "perc_donne_prec": 0.0}, 9.5, "No"),
    ("oc4", {"perc_dirigenti_donne": 28, "media_settore": 18, "perc_dirigenti_donne_prec": 0.0}, 10.0, "Sì"),
    ("oc4", {"perc_dirigenti_donne": 20, "media_settore": 18, "perc_dirigenti_donne_prec": 0.0}, 2.0, "No"),
    ("oc6", {"donne_prima_linea": 3, "totale_prima_linea": 10, "media_dirigenti_donne": 18, "perc_prima_linea_prec": 0.0}, 12.0, "Sì"),
    ("oc6", {"donne_prima_linea": 2, "totale_prima_linea": 10, "media_dirigenti_donne": 18, "perc_prima_linea_prec": 0.0}, 2.0, "No"),
    ("oc7", {"donne_con_delega": 5, "totale_con_delega": 10, "media_dirigenti_donne": 40, "perc_con_delega_prec": 0.0}, 10.0, "Sì"),
    ("oc7", {"donne_con_delega": 4, "totale_con_delega": 10, "media_dirigenti_donne": 40, "perc_con_delega_prec": 0.0}, 0.0, "No"),
    ("r2", {"promossi_uomini": 5, "totale_uomini": 10, "promosse_donne": 4, "totale_donne": 10}, 10.0, "No"),
    ("r2", {"promossi_uomini": 5, "totale_uomini": 10, "promosse_donne": 6, "totale_donne": 10}, -10.0, "Sì"),
    ("r2", {"promossi_uomini": 1, "totale_uomini": 3, "promosse_donne": 2, "totale_donne": 6}, 0.0, "Sì"),   # tassi uguali
    ("r3", {"uomini_con_variabile": 8, "totale_uomini_variabile": 10, "donne_con_variabile": 6, "totale_donne_variabile": 10}, 20.0, "No"),
    ("r3", {"uomini_con_variabile": 4, "totale_uomini_variabile": 10, "donne_con_variabile": 4, "totale_donne_variabile": 10}, 0.0, "Sì"),
]


@pytest.mark.parametrize("kpi_id,inputs,valore,valutazione", A_MANO)
def test_calcolati_a_mano(kpi_id, inputs, valore, valutazione):
    r = calcola_kpi(kpi_id, inputs)
    assert r is not None and r[0] == pytest.approx(valore, abs=1e-9) and r[1] == valutazione


@pytest.mark.parametrize("kpi_id,inputs", [
    ("g5", {"donne_cda": 0, "uomini_cda": 0}),
    ("oc6", {"donne_prima_linea": 1, "totale_prima_linea": 0, "media_dirigenti_donne": 18, "perc_prima_linea_prec": 0.0}),
    ("r2", {"promossi_uomini": 1, "totale_uomini": 0, "promosse_donne": 1, "totale_donne": 4}),
    ("r3", {"uomini_con_variabile": 1, "totale_uomini_variabile": 4, "donne_con_variabile": 1, "totale_donne_variabile": 0}),
])
def test_totali_a_zero_non_danno_risultato(kpi_id, inputs):
    assert calcola_kpi(kpi_id, inputs) is None


def test_ogni_indicatore_quantitativo_ha_un_calcolatore():
    quantitativi = {k["id"] for a in AREE for k in a["kpi"] if k["tipo"] == "quantitativo"}
    assert quantitativi == set(CALCOLATORI_KPI) and len(quantitativi) == 13


def test_i_calcolatori_non_assegnano_mai_parziale():
    """La norma non prevede «Parziale»: i calcolatori assegnano solo Sì o No."""
    for kid, casi in GOLDEN.items():
        assert "soglia_parziale" not in CALCOLATORI_KPI[kid]["valutazione"]
        assert {c["risultato"][1] for c in casi if c["risultato"]} <= {"Sì", "No"}, kid


def test_nota_e_risultato_dichiarati_per_i_nuovi_calcolatori():
    for kid in GOLDEN:
        cfg = CALCOLATORI_KPI[kid]
        assert "«Sì»" in cfg["nota"] and "«No»" in cfg["nota"] and cfg["risultato"]


def test_valuta_assegna_solo_si_o_no_anche_se_la_configurazione_ha_una_soglia_parziale_residua():
    """Una `soglia_parziale` eventualmente rimasta in una configurazione è ignorata."""
    residua = {"valutazione": {"confronto": "minore_uguale", "soglia_si": 0, "soglia_parziale": 5}}
    senza = {"valutazione": {"confronto": "minore_uguale", "soglia_si": 0}}
    assert [valuta(residua, x) for x in (-1, 0, 3, 6)] == ["Sì", "Sì", "No", "No"]
    assert [valuta(senza, x) for x in (-1, 0, 3, 6)] == ["Sì", "Sì", "No", "No"]
    for confronto, soglia, casi in (("maggiore_uguale", 10, (9.99, 10, 11)), ("minore", 10, (9.99, 10, 11))):
        cfg = {"valutazione": {"confronto": confronto, "soglia_si": soglia}}
        assert {valuta(cfg, x) for x in casi} <= {"Sì", "No"}


def test_golden_nuovi_calcolatori_aggiornati():
    """Se fallisce: python scripts/export_golden_calcolatori_nuovi.py (e controllare la differenza)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen", ROOT / "scripts" / "export_golden_calcolatori_nuovi.py")
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    assert json.loads(json.dumps(gen.costruisci())) == GOLDEN


# --- g5: quota di legge facoltativa (scelta C6) ---------------------------------------------------------------------

from src.logic.calcolatori import soglia_effettiva  # noqa: E402


def test_g5_senza_quota_di_legge_vale_un_terzo_come_prima():
    assert calcola_kpi("g5", {"donne_cda": 5, "uomini_cda": 10}) == (pytest.approx(100 / 3), "Sì")          # 5 su 15
    assert calcola_kpi("g5", {"donne_cda": 5, "uomini_cda": 10, "quota_normativa": ""}) == (pytest.approx(100 / 3), "Sì")
    assert soglia_effettiva(CALCOLATORI_KPI["g5"], {}) == pytest.approx(100 / 3)


def test_g5_esempio_societa_quotate_due_quinti():
    """Società quotata (art. 147-ter c. 1-ter e art. 148 c. 1-bis TUF, L. 160/2019): consiglio di 15, 1/3 = 5 persone, due quinti = 6."""
    assert calcola_kpi("g5", {"donne_cda": 5, "uomini_cda": 10, "quota_normativa": 40.0}) == (pytest.approx(100 / 3), "No")
    assert calcola_kpi("g5", {"donne_cda": 6, "uomini_cda": 9, "quota_normativa": 40.0}) == (pytest.approx(40.0), "Sì")
    assert soglia_effettiva(CALCOLATORI_KPI["g5"], {"quota_normativa": 40.0}) == 40.0


def test_g5_la_quota_di_legge_non_abbassa_mai_la_soglia_di_un_terzo():
    assert soglia_effettiva(CALCOLATORI_KPI["g5"], {"quota_normativa": 20.0}) == pytest.approx(100 / 3)
    assert calcola_kpi("g5", {"donne_cda": 2, "uomini_cda": 8, "quota_normativa": 20.0})[1] == "No"        # 20% < 1/3
    assert calcola_kpi("g5", {"donne_cda": 4, "uomini_cda": 8, "quota_normativa": 20.0})[1] == "Sì"


def test_g5_l_esempio_nel_campo_cita_la_norma_e_i_numeri_tornano():
    campo = next(i for i in CALCOLATORI_KPI["g5"]["inputs"] if i["name"] == "quota_normativa")
    assert campo["facoltativo"] is True and "147-ter" in campo["aiuto"] and "148" in campo["aiuto"] and "160/2019" in campo["aiuto"]
    assert "15 componenti" in campo["aiuto"] and "5 persone" in campo["aiuto"] and "6" in campo["aiuto"]
    assert 15 / 3 == 5 and 15 * 2 / 5 == 6
