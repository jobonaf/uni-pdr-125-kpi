# tests/test_ateco.py — Prospetto 2 e Prospetto B.1 della UNI/PdR 125:2022 (issue #19).
import json
import pathlib

import pytest

from src.data.kpi_catalog import ATECO, CALCOLATORI_KPI
from src.logic.catalogo import benchmark_ateco, trova_ateco

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "prospetto_b1.json").read_text(encoding="utf-8"))   # trascritto dal PDF


def test_dodici_settori_del_prospetto_2():
    assert [x["id"] for x in ATECO] == ["A", "B-E", "F", "G", "I", "H", "J", "K", "L-N", "O", "P-Q", "R-U"]
    assert [x["codice"] for x in ATECO] == [f"{n:02d}" for n in range(1, 13)]


@pytest.mark.parametrize("settore", sorted(FX["settori"]))
def test_valori_come_nel_prospetto_b1(settore):
    attesi = dict(zip(FX["chiavi"], FX["settori"][settore]))
    for chiave, valore in attesi.items():
        assert benchmark_ateco(settore, chiave) == valore, f"{settore} {chiave}"


def test_na_della_norma_sono_none():
    for s in ("A", "O"):
        assert all(benchmark_ateco(s, c) is None for c in FX["chiavi"])
    assert benchmark_ateco("sconosciuto", "donneDirigenti") is None and trova_ateco("sconosciuto") is None


def test_codici_h_e_i_come_nel_prospetto_2_non_nel_b1():
    """Nel Prospetto B.1 H=5 e I=6; nel Prospetto 2 I=05 e H=06: si segue il Prospetto 2 e si identifica con la lettera."""
    assert trova_ateco("I")["codice"] == "05" and trova_ateco("H")["codice"] == "06"
    assert benchmark_ateco("H", "donneDirigenti") == 13 and benchmark_ateco("I", "donneDirigenti") == 19


def test_input_con_benchmark_usano_la_misura_giusta():
    previsti = {("oc4", "media_settore"), ("oc6", "media_dirigenti_donne"), ("oc7", "media_dirigenti_donne")}
    trovati = {(k, i["name"]) for k, c in CALCOLATORI_KPI.items() for i in c["inputs"] if i.get("benchmark")}
    assert trovati == previsti
    assert {i["benchmark"] for c in CALCOLATORI_KPI.values() for i in c["inputs"] if i.get("benchmark")} == {"donneDirigenti"}
    assert not any(i.get("benchmark") for i in CALCOLATORI_KPI["oc2"]["inputs"])        # B.1 non ha la % di donne sull'organico


def test_ogni_calcolatore_ha_una_nota_che_distingue_norma_e_convenzione():
    for kid, cfg in CALCOLATORI_KPI.items():
        assert cfg.get("nota"), kid
        if cfg["valutazione"].get("soglia_parziale") is not None:
            assert "convenzione dello strumento" in cfg["nota"], kid
        else:
            assert "«Parziale» va scelto a mano" in cfg["nota"], kid
