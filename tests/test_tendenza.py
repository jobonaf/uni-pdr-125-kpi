# tests/test_tendenza.py — verifica della tendenza anno su anno (scelta C4): oc2, oc4, oc5, oc6, oc7 (crescita), r1 (decrescita).
import json
import pathlib

import pytest

from src.data.kpi_catalog import AREE, CALCOLATORI_KPI
from src.logic.calcolatori import calcola_kpi, valore_tendenza, valuta_tendenza

ROOT = pathlib.Path(__file__).resolve().parent.parent
GOLDEN = json.loads((ROOT / "tests" / "fixtures" / "calcolatori_tendenza_golden.json").read_text(encoding="utf-8"))
CON_TENDENZA = ["oc2", "oc4", "oc5", "oc6", "oc7", "r1"]

# indicatore -> (input che soddisfano la soglia con la % propria al 45% o la differenza all'8%, nome del valore dell'anno precedente)
BASE = {
    "oc2": ({"perc_donne": 45.0, "media_settore": 33.0}, "perc_donne_prec"),
    "oc4": ({"perc_dirigenti_donne": 28.0, "media_settore": 18.0}, "perc_dirigenti_donne_prec"),    # 28%
    "oc5": ({"donne_responsabili": 45, "totale_responsabili": 100}, "perc_prec"),                      # 45%
    "oc6": ({"donne_prima_linea": 3, "totale_prima_linea": 10, "media_dirigenti_donne": 18.0}, "perc_prima_linea_prec"),  # 30%
    "oc7": ({"donne_con_delega": 5, "totale_con_delega": 10, "media_dirigenti_donne": 40.0}, "perc_con_delega_prec"),     # 50%: già a parità
}
PROPRIA = {"oc2": 45.0, "oc4": 28.0, "oc5": 45.0, "oc6": 30.0, "oc7": 50.0}


def test_la_tendenza_e_prevista_solo_dove_la_norma_la_chiede():
    assert sorted(k for k, c in CALCOLATORI_KPI.items() if c.get("tendenza")) == sorted(CON_TENDENZA)
    for kid in CON_TENDENZA:
        cfg = CALCOLATORI_KPI[kid]
        prec = next(i for i in cfg["inputs"] if i["name"] == cfg["tendenza"]["precedente"])
        assert prec.get("storico") is True, kid                      # l'input dell'anno precedente si precompila dallo storico
        assert cfg["tendenza"]["direzione"] == ("decrescita" if kid == "r1" else "crescita")


@pytest.mark.parametrize("kid", ["oc2", "oc4", "oc5", "oc6"])
def test_crescita_rispettata_o_no(kid):
    base, prec = BASE[kid]
    propria = PROPRIA[kid]
    assert valore_tendenza(CALCOLATORI_KPI[kid], base) == pytest.approx(propria)
    assert calcola_kpi(kid, {**base, prec: propria - 5})[1] == "Sì"           # in crescita
    assert calcola_kpi(kid, {**base, prec: propria})[1] == "No"               # invariata: non è crescita
    assert calcola_kpi(kid, {**base, prec: propria + 5})[1] == "No"           # in calo
    t = valuta_tendenza(CALCOLATORI_KPI[kid], {**base, prec: propria + 5})
    assert t["rispettata"] is False and t["precedente"] == propria + 5 and t["direzione"] == "crescita"


def test_a_parita_raggiunta_non_si_chiede_piu_la_crescita():
    base, prec = BASE["oc7"]                                                  # 5 donne su 10 = 50%
    for precedente in (40.0, 50.0, 60.0):
        assert calcola_kpi("oc7", {**base, prec: precedente})[1] == "Sì", precedente
    base = {"donne_responsabili": 6, "totale_responsabili": 10}               # 60% oltre la parità
    assert calcola_kpi("oc5", {**base, "perc_prec": 60.0})[1] == "Sì"


def test_la_soglia_resta_necessaria_anche_con_la_tendenza_rispettata():
    base = {"perc_donne": 40.0, "media_settore": 33.0}                       # scarto 7 < 10: soglia non raggiunta
    assert calcola_kpi("oc2", {**base, "perc_donne_prec": 20.0}) == (pytest.approx(7.0), "No")


def test_la_tendenza_riguarda_la_percentuale_propria_non_lo_scarto_dalla_media():
    """oc2: la % donne sale da 40 a 45 (cresce) anche se lo scarto dalla media di settore (che cambia ogni anno) scende."""
    cfg = CALCOLATORI_KPI["oc2"]
    t = valuta_tendenza(cfg, {"perc_donne": 45.0, "media_settore": 33.0, "perc_donne_prec": 40.0})
    assert t["corrente"] == 45.0 and t["rispettata"] is True


def test_r1_differenza_retributiva_decrescente():
    ok = {"retr_uomini": 30000.0, "retr_donne": 28000.0}                      # differenza 6,67%
    assert calcola_kpi("r1", {**ok, "gap_prec": 9.0}) == (pytest.approx(20 / 3), "Sì")     # scende da 9
    assert calcola_kpi("r1", {**ok, "gap_prec": 20 / 3})[1] == "No"           # invariata
    assert calcola_kpi("r1", {**ok, "gap_prec": 5.0})[1] == "No"              # in aumento
    assert calcola_kpi("r1", {"retr_uomini": 30000.0, "retr_donne": 30000.0, "gap_prec": 0.0})[1] == "Sì"   # già nulla: niente da ridurre
    assert calcola_kpi("r1", {"retr_uomini": 30000.0, "retr_donne": 26000.0, "gap_prec": 10.0})[1] == "No"  # 13,3%: soglia non raggiunta


def test_senza_anno_precedente_nessun_esito():
    for kid in ("oc2", "oc5"):
        base, prec = BASE[kid]
        assert calcola_kpi(kid, base) is None
        assert calcola_kpi(kid, {**base, prec: ""}) is None


def test_i_calcolatori_senza_tendenza_non_cambiano():
    for kid, cfg in CALCOLATORI_KPI.items():
        assert bool(cfg.get("tendenza")) == (kid in CON_TENDENZA)
        assert valuta_tendenza(cfg, {}) is None if kid not in CON_TENDENZA else True


@pytest.mark.parametrize("kid", CON_TENDENZA)
def test_golden_tendenza(kid):
    assert GOLDEN[kid]
    for caso in GOLDEN[kid]:
        r = calcola_kpi(kid, caso["inputs"])
        assert (None if r is None else [r[0], r[1]]) == caso["risultato"] or (
            r is not None and caso["risultato"] is not None and r[1] == caso["risultato"][1] and r[0] == pytest.approx(caso["risultato"][0])), caso


def test_golden_tendenza_aggiornati():
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen", ROOT / "scripts" / "export_golden_calcolatori_tendenza.py")
    gen = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
    assert json.loads(json.dumps(gen.costruisci())) == GOLDEN, "Rigenera: python scripts/export_golden_calcolatori_tendenza.py"
