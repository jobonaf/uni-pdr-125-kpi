# tests/test_conformita_norma.py — il catalogo coincide con i Prospetti 3-8 della UNI/PdR 125:2022
# (fixture trascritta a mano dal PDF: tests/fixtures/uni_pdr_125_prospetti.json). Vedi docs/conformita-norma.md.
import json
import pathlib

import pytest

from src.data.kpi_catalog import AREE, CLUSTER, SOGLIA_CERTIFICAZIONE, KPI_DA_RENDICONTARE_PER_FASCIA

N = json.loads((pathlib.Path(__file__).parent / "fixtures" / "uni_pdr_125_prospetti.json").read_text(encoding="utf-8"))
AREA = {a["id"]: a for a in AREE}

# Indicatori applicabili alla fascia 2 oltre a quelli «necessari» elencati dalla norma: scostamento NOTO, da decidere
# (docs/conformita-norma.md). Se lo si corregge, aggiornare questo insieme: il test impedisce che cambi senza accorgersene.
SCOSTAMENTI_NOTI = {("cultura", 2): {2}, ("governance", 2): {5}, ("crescita", 2): {5}}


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
    extra = SCOSTAMENTI_NOTI.get((area_id, fascia), set())
    assert reale == atteso | extra, f"{area_id} fascia {fascia}: catalogo {sorted(reale)}, norma {sorted(atteso)}, scostamenti noti {sorted(extra)}"
    assert not (extra & atteso)


def test_kpi_da_rendicontare_coincidono_con_i_necessari_della_norma():
    for area_id, n in N["aree"].items():
        ids = [k["id"] for k in AREA[area_id]["kpi"]]
        for fascia in ("1", "2"):
            richiesti = {i + 1 for i, kid in enumerate(ids) if int(fascia) in KPI_DA_RENDICONTARE_PER_FASCIA.get(kid, [])}
            assert richiesti == set(n["necessari"][fascia]), f"{area_id} fascia {fascia}"
