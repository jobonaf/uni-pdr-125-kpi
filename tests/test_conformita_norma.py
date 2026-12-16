# tests/test_conformita_norma.py — il catalogo coincide con i Prospetti 3-8 della UNI/PdR 125:2022
# (fixture trascritta a mano dal PDF: tests/fixtures/uni_pdr_125_prospetti.json). Vedi docs/conformita-norma.md.
import json
import pathlib

import pytest

from src.data.kpi_catalog import AREE, CLUSTER, SOGLIA_CERTIFICAZIONE, KPI_DA_RENDICONTARE_PER_FASCIA

N = json.loads((pathlib.Path(__file__).parent / "fixtures" / "uni_pdr_125_prospetti.json").read_text(encoding="utf-8"))
AREA = {a["id"]: a for a in AREE}

def _attesi(area_id, fascia):
    n = N["aree"][area_id]
    tutti = set(range(1, len(n["punti"]) + 1))
    if fascia in (1, 2):
        return set(n["necessari"][str(fascia)])
    solo = n.get("solo_fasce", {})
    return {i for i in tutti if fascia in solo.get(str(i), [fascia])}


def test_soglia_e_fasce():
    assert SOGLIA_CERTIFICAZIONE == N["soglia_certificazione"] == 60
    assert [c["range"].replace("–", "-").replace("≥ ", "").replace(" addetti", "") for c in CLUSTER] == \
           [N["fasce"][str(f)].replace(" e oltre", "") for f in (1, 2, 3, 4)]


@pytest.mark.parametrize("area_id", sorted(N["aree"]))
def test_peso_punti_e_tipologia(area_id):
    n, a = N["aree"][area_id], AREA[area_id]
    assert a["peso"] == n["peso"]
    assert [k["punti"] for k in a["kpi"]] == n["punti"]
    assert "".join("Q" if k["tipo"] == "qualitativo" else "N" for k in a["kpi"]) == n["tipi"]


def test_pesi_sommano_a_100():
    assert sum(n["peso"] for n in N["aree"].values()) == 100


@pytest.mark.parametrize("area_id", sorted(N["aree"]))
@pytest.mark.parametrize("fascia", [1, 2, 3, 4])
def test_indicatori_per_fascia_come_nella_norma(area_id, fascia):
    reale = {i + 1 for i, k in enumerate(AREA[area_id]["kpi"]) if fascia in k["fasceRichieste"]}
    atteso = _attesi(area_id, fascia)
    assert reale == atteso, f"{area_id} fascia {fascia}: catalogo {sorted(reale)}, norma {sorted(atteso)}"


def test_kpi_da_rendicontare_coincidono_con_i_necessari_della_norma():
    for area_id, n in N["aree"].items():
        ids = [k["id"] for k in AREA[area_id]["kpi"]]
        for fascia in ("1", "2"):
            richiesti = {i + 1 for i, kid in enumerate(ids) if int(fascia) in KPI_DA_RENDICONTARE_PER_FASCIA.get(kid, [])}
            assert richiesti == set(n["necessari"][fascia]), f"{area_id} fascia {fascia}"


@pytest.mark.parametrize("area_id", sorted(N["aree"]))
def test_numero_fonte_e_riferimenti_come_nel_prospetto(area_id):
    n, a = N["aree"][area_id], AREA[area_id]
    assert [k["numero"] for k in a["kpi"]] == list(range(1, len(n["punti"]) + 1))
    assert [k["fonte"] for k in a["kpi"]] == [N["legenda_fonti"][c] for c in n["fonti"]]
    assert (a["paragrafo"], a["prospetto"], a["nomeNorma"]) == (n["paragrafo"], n["prospetto"], n["nome"])


@pytest.mark.parametrize("area_id", sorted(N["aree"]))
def test_modalita_di_misurazione_presente_e_coerente_con_la_tipologia(area_id):
    for k in AREA[area_id]["kpi"]:
        assert k["misurazione"].strip(), k["id"]
        assert (k["misurazione"] == "Presenza o non presenza (Sì/No)") == (k["tipo"] == "qualitativo"), k["id"]


def test_fasce_ricavate_dai_dati_della_norma_e_non_scritte_a_mano():
    """`fasceRichieste` = indicatori «necessari» per le fasce 1-2 (norma) + tutti gli altri per le fasce 3-4, salvo «applicabile solo a…»."""
    for area in AREE:
        for k in area["kpi"]:
            applicabili = k.get("soloFasce", [1, 2, 3, 4])
            attese = [f for f in applicabili if f in (3, 4) or f in k["necessarioFasce"]]
            assert k["fasceRichieste"] == attese, k["id"]
            assert set(k["necessarioFasce"]) <= {1, 2} and set(k["necessarioFasce"]) <= set(applicabili), k["id"]


def test_massimo_punti_per_area_nelle_fasce_1_e_2_e_il_totale_dei_necessari():
    """Nelle fasce 1 e 2 il massimo di ogni area è la somma dei punti degli indicatori necessari (nessun indicatore in più)."""
    for area_id, n in N["aree"].items():
        for fascia in (1, 2):
            atteso = sum(n["punti"][i - 1] for i in n["necessari"][str(fascia)])
            reale = sum(k["punti"] for k in AREA[area_id]["kpi"] if fascia in k["fasceRichieste"])
            assert reale == atteso, (area_id, fascia)


def test_fasce_3_e_4_hanno_100_punti_per_area():
    for area in AREE:
        for fascia in (3, 4):
            assert sum(k["punti"] for k in area["kpi"] if fascia in k["fasceRichieste"]) == 100, (area["id"], fascia)


def test_c7_senza_normalizzazione_il_60_non_sarebbe_raggiungibile_nelle_fasce_1_e_2():
    """Motivo della scelta C7: score d'area sui soli indicatori applicabili, non su tutti i 100 punti dell'area."""
    attesi = {"1": 35.25, "2": 50.5}
    for fascia, atteso in attesi.items():
        totale = sum(sum(n["punti"][i - 1] for i in n["necessari"][fascia]) / 100 * n["peso"] for n in N["aree"].values())
        assert totale == pytest.approx(atteso) and totale < N["soglia_certificazione"]


@pytest.mark.parametrize("fascia", [1, 2, 3, 4])
def test_c7_raggiungendo_tutti_gli_indicatori_della_fascia_si_ottiene_il_100_per_cento(fascia):
    from src.logic.scoring import calcola_score_globale
    kpi_values = {k["id"]: {"valore": "Sì"} for a in AREE for k in a["kpi"] if fascia in k["fasceRichieste"]}
    assert calcola_score_globale(kpi_values, fascia)["score_globale"] == pytest.approx(100.0)


def test_c8_solo_gli_indicatori_progressivi_della_norma_hanno_punti_proporzionali():
    progressivi = {AREA[a]["kpi"][n - 1]["id"] for a, numeri in N["progressivi"].items() for n in numeri}
    reali = {k["id"] for a in AREE for k in a["kpi"] if k.get("punteggio") == "proporzionale"}
    assert reali == progressivi == {"ge4", "ge5"}
    for a in AREE:
        for k in a["kpi"]:
            assert bool(k.get("interpretazione")) == (k["id"] in progressivi), k["id"]
            if k["id"] in progressivi:
                assert k["tipo"] == "quantitativo" and "Scelta interpretativa dello strumento" in k["interpretazione"]


def test_scelte_interpretative_tracciate_nel_catalogo_e_nella_documentazione():
    from src.data.kpi_catalog import SCELTE_INTERPRETATIVE
    doc = (pathlib.Path(__file__).resolve().parent.parent / "docs" / "conformita-norma.md").read_text(encoding="utf-8")
    assert [s["id"] for s in SCELTE_INTERPRETATIVE] == ["C2", "C4", "C5", "C6", "C7", "C8"]
    for s in SCELTE_INTERPRETATIVE:
        assert s["titolo"] and s["testo"] and s["riferimento"] and set(s["fasce"]) <= {1, 2, 3, 4} and s["fasce"], s["id"]
        assert f"| **{s['id']}** |" in doc, s["id"]
