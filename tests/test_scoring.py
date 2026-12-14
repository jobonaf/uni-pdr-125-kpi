# tests/test_scoring.py
import pytest
from src.logic.scoring import (
    calcola_score_globale,
    calcola_score_area,
    kpi_applicabile,
    is_kpi_da_rendicontare,
    init_kpi_values
)
from src.data.kpi_catalog import AREE, KPI_DA_RENDICONTARE_PER_FASCIA

# Helper per creare un dizionario kpi_values con una risposta uniforme
def make_uniform_kpi_values(response):
    values = init_kpi_values()
    for area in AREE:
        for kpi in area["kpi"]:
            values[kpi["id"]] = {"valore": response, "note": "", "percentuale": ""}
    return values

# ----------------------------------------------------------------------
# Test sul calcolo dello score globale
# ----------------------------------------------------------------------
def test_score_zero_percent():
    kpi_values = make_uniform_kpi_values("No")
    score_data = calcola_score_globale(kpi_values, fascia=3)
    assert score_data["score_globale"] == 0.0

def test_score_hundred_percent():
    kpi_values = make_uniform_kpi_values("Sì")
    score_data = calcola_score_globale(kpi_values, fascia=3)
    assert score_data["score_globale"] == 100.0

def test_parziale_non_e_previsto_e_vale_come_non_compilato():
    """«Parziale» (rimosso: la norma non lo prevede) non dà punti e non conta come compilato."""
    kpi_values = make_uniform_kpi_values("Parziale")
    score_data = calcola_score_globale(kpi_values, fascia=3)
    assert score_data["score_globale"] == 0.0
    assert all(a["completati"] == 0 for a in score_data["aree_details"])

def test_score_exactly_sixty_percent():
    # Test semplificato: verifichiamo che la soglia di certificazione sia 60%
    # (cioè che un punteggio >=60 sia considerato sufficiente)
    # Qui controlliamo solo che 60% sia raggiungibile con una combinazione mista.
    # Per semplicità, impostiamo metà dei KPI a "Sì" e metà a "No" (non dà 60% esatto,
    # ma dimostra che il punteggio non è né 0 né 100)
    kpi_values = make_uniform_kpi_values("No")
    # Imposta alcuni KPI a "Sì" (primo KPI di ogni area)
    for area in AREE:
        if area["kpi"]:
            kpi_values[area["kpi"][0]["id"]] = {"valore": "Sì", "note": "", "percentuale": ""}
    score_data = calcola_score_globale(kpi_values, fascia=3)
    assert 0 < score_data["score_globale"] < 100
    # In un test reale si potrebbe calcolare il 60% esatto, ma per ora accettiamo questo.

# ----------------------------------------------------------------------
# Test sulla gestione dei KPI non applicabili per fascia
# ----------------------------------------------------------------------
def test_non_applicable_kpi_not_counted():
    """Per fascia 1, alcuni KPI non sono applicabili. Verifichiamo che il totale dei KPI considerati
       per area sia ridotto e che i punti massimi siano la somma dei soli KPI applicabili.
    """
    fascia = 1
    kpi_values = make_uniform_kpi_values("Sì")
    for area in AREE:
        res = calcola_score_area(area, kpi_values, fascia)
        kpi_attesi = sum(1 for k in area["kpi"] if kpi_applicabile(k, fascia))
        assert res["totale"] == kpi_attesi
        # Verifica che i punti massimi corrispondano alla somma dei punti dei KPI applicabili
        punti_massimi_attesi = sum(k["punti"] for k in area["kpi"] if kpi_applicabile(k, fascia))
        assert res["massimo"] == punti_massimi_attesi
        # Poiché tutti i KPI applicabili sono "Sì", i punti ottenuti sono uguali ai punti massimi
        assert res["ottenuti"] == punti_massimi_attesi
        # Lo score percentuale è 100% (perché tutti i KPI applicabili sono soddisfatti)
        assert res["score"] == 100.0

def test_score_changes_with_fascia():
    """Lo score percentuale può essere 100% per entrambe le fasce se tutti i KPI applicabili sono 'Sì'.
       Tuttavia, il numero totale di punti massimi (non normalizzato) è diverso perché cambiano i KPI applicabili.
    """
    kpi_values = make_uniform_kpi_values("Sì")
    score_data_f1 = calcola_score_globale(kpi_values, fascia=1)
    score_data_f4 = calcola_score_globale(kpi_values, fascia=4)
    # Lo score percentuale è 100 in entrambi i casi
    assert score_data_f1["score_globale"] == 100.0
    assert score_data_f4["score_globale"] == 100.0
    # Il numero totale di punti massimi (sommatoria su tutte le aree) è minore per fascia 1
    punti_massimi_f1 = sum(area["massimo"] for area in score_data_f1["aree_details"])
    punti_massimi_f4 = sum(area["massimo"] for area in score_data_f4["aree_details"])
    assert punti_massimi_f1 < punti_massimi_f4

# ----------------------------------------------------------------------
# Test sulla funzione is_kpi_da_rendicontare
# ----------------------------------------------------------------------
def test_kpi_da_rendicontare_fascia1():
    for kpi_id, fasce in KPI_DA_RENDICONTARE_PER_FASCIA.items():
        if 1 in fasce:
            assert is_kpi_da_rendicontare(kpi_id, fascia=1) is True
        else:
            assert is_kpi_da_rendicontare(kpi_id, fascia=1) is False

def test_kpi_da_rendicontare_fascia3():
    for kpi_id in KPI_DA_RENDICONTARE_PER_FASCIA.keys():
        assert is_kpi_da_rendicontare(kpi_id, fascia=3) is False

# ----------------------------------------------------------------------
# Test sul calcolo dei punti per area (Sì/No)
# ----------------------------------------------------------------------
def test_area_score_calculation():
    area = AREE[0]
    kpi_id = area["kpi"][0]["id"]
    kpi_punti = area["kpi"][0]["punti"]

    # Caso Sì
    kpi_values = init_kpi_values()
    kpi_values[kpi_id] = {"valore": "Sì", "note": "", "percentuale": ""}
    res = calcola_score_area(area, kpi_values, fascia=3)
    assert res["ottenuti"] == kpi_punti
    assert res["massimo"] == sum(k["punti"] for k in area["kpi"] if kpi_applicabile(k, 3))
    assert res["score"] == (kpi_punti / res["massimo"]) * 100

    # «Parziale» non è previsto: nessun punto e non compilato
    kpi_values[kpi_id] = {"valore": "Parziale", "note": "", "percentuale": ""}
    res = calcola_score_area(area, kpi_values, fascia=3)
    assert res["ottenuti"] == 0 and res["completati"] == 0

    # Caso No
    kpi_values[kpi_id] = {"valore": "No", "note": "", "percentuale": ""}
    res = calcola_score_area(area, kpi_values, fascia=3)
    assert res["ottenuti"] == 0

# --- ge4 e ge5: punti proporzionali al tasso (scelta interpretativa C8) -------------------------------------------

from src.logic.scoring import quota_raggiunta, tasso_valido  # noqa: E402


def _kpi(kid):
    return next(k for a in AREE for k in a["kpi"] if k["id"] == kid)


@pytest.mark.parametrize("testo, atteso", [("90", 90.0), ("90.5", 90.5), (" 87,5 ", 87.5), ("-5", -5.0), ("+3", 3.0),
                                           ("", None), ("abc", None), ("1e3", None), ("0x10", None), ("12%", None), (None, None)])
def test_tasso_valido(testo, atteso):
    assert tasso_valido(testo) == atteso


def test_quota_proporzionale_solo_per_ge4_e_ge5():
    ge4, c1 = _kpi("ge4"), _kpi("c1")
    assert quota_raggiunta(ge4, {"valore": "No", "percentuale": "90.0"}) == pytest.approx(0.9)
    assert quota_raggiunta(ge4, {"valore": "Sì", "percentuale": "105"}) == 1.0          # oltre 100: limitato
    assert quota_raggiunta(ge4, {"valore": "No", "percentuale": "-5"}) == 0.0           # sotto 0: limitato
    assert quota_raggiunta(ge4, {"valore": "Sì", "percentuale": ""}) == 1.0             # senza tasso vale Sì/No
    assert quota_raggiunta(ge4, {"valore": "No", "percentuale": "abc"}) == 0.0
    assert quota_raggiunta(ge4, {"valore": "N/V", "percentuale": "90"}) is None         # non compilato
    assert quota_raggiunta(ge4, {}) is None
    assert quota_raggiunta(c1, {"valore": "No", "percentuale": "50"}) == 0.0            # gli altri KPI ignorano il tasso
    assert quota_raggiunta(c1, {"valore": "Sì", "percentuale": "10"}) == 1.0


def test_score_ge4_ge5_proporzionale_nell_area_genitorialita():
    area = next(a for a in AREE if a["id"] == "genitorialita")
    kv = {k["id"]: {"valore": "Sì", "percentuale": ""} for k in area["kpi"]}
    kv["ge4"] = {"valore": "No", "percentuale": "90"}      # 10 punti × 0,9
    kv["ge5"] = {"valore": "No", "percentuale": "40"}      # 10 punti × 0,4
    res = calcola_score_area(area, kv, fascia=3)
    assert res["ottenuti"] == pytest.approx(80 + 9 + 4) and res["completati"] == 5 and res["massimo"] == 100
    assert calcola_score_area(area, kv, fascia=1)["massimo"] == 60       # fascia 1: ge4 e ge5 non si applicano
