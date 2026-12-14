# src/logic/calcolatori.py
# Logica pura dei calcolatori per i KPI quantitativi (nessuna dipendenza esterna).
# La configurazione dichiarativa è in src.data.kpi_catalog.CALCOLATORI_KPI.
from src.data.kpi_catalog import CALCOLATORI_KPI

EPS = 1e-9   # tolleranza sui confronti con la soglia (es. 3 su 9 = 1/3 con il rumore dei decimali)


def calcola_valore(config, inputs):
    """Calcola il valore dell'indicatore a partire dagli input del calcolatore."""
    f = config["formula"]
    tipo = f["tipo"]
    if tipo == "differenza":
        return inputs[f["a"]] - inputs[f["b"]]
    if tipo == "percentuale":
        return inputs[f["parte"]] / inputs[f["totale"]] * 100
    if tipo == "gap_percentuale":
        rif = inputs[f["riferimento"]]
        if rif <= 0:
            return 0
        return (rif - inputs[f["confronto"]]) / rif * 100
    if tipo == "quota_minoritaria":            # % del genere meno rappresentato sul totale
        a, b = inputs[f["a"]], inputs[f["b"]]
        return min(a, b) / (a + b) * 100
    if tipo == "percentuale_meno_riferimento":  # % calcolata da due conteggi, meno un valore di riferimento
        return inputs[f["parte"]] / inputs[f["totale"]] * 100 - inputs[f["riferimento"]]
    if tipo == "differenza_di_percentuali":     # (parte_a/totale_a - parte_b/totale_b) in punti percentuali
        return (inputs[f["parte_a"]] / inputs[f["totale_a"]] - inputs[f["parte_b"]] / inputs[f["totale_b"]]) * 100
    raise ValueError(f"Tipo di formula sconosciuto: {tipo}")


def valuta(config, valore):
    """Converte il valore calcolato in valutazione: 'Sì' (soglia raggiunta) o 'No', come nella norma (nessun «Parziale»)."""
    v = config["valutazione"]
    if v["confronto"] == "maggiore_uguale":
        return "Sì" if valore >= v["soglia_si"] - EPS else "No"
    if v["confronto"] == "minore":
        return "Sì" if valore < v["soglia_si"] else "No"
    if v["confronto"] == "minore_uguale":
        return "Sì" if valore <= v["soglia_si"] + EPS else "No"
    raise ValueError(f"Tipo di confronto sconosciuto: {v['confronto']}")


def valore_tendenza(config, inputs):
    """Valore dell'anno corrente da confrontare con quello dell'anno precedente (blocco `tendenza` del catalogo).

    `corrente` può essere un input (`tipo: "input"`), il risultato del calcolatore (`tipo: "risultato"`) o una
    formula (es. la % donne = parte/totale, distinta dallo scarto dalla media). Solleva KeyError/ZeroDivisionError
    se mancano dati.
    """
    c = config["tendenza"]["corrente"]
    if c["tipo"] == "input":
        return inputs[c["nome"]]
    if c["tipo"] == "risultato":
        return calcola_valore(config, inputs)
    return calcola_valore({"formula": c}, inputs)


def valuta_tendenza(config, inputs):
    """Verifica la tendenza anno su anno (scelta C4). None se il calcolatore non la prevede.

    Crescita: rispettata se il valore supera quello dell'anno precedente, oppure se ha già raggiunto la parità (`limite`).
    Decrescita: rispettata se il valore è minore di quello dell'anno precedente, oppure se ha già raggiunto il `limite`.
    """
    t = config.get("tendenza")
    if not t:
        return None
    corrente = valore_tendenza(config, inputs)
    precedente = inputs[t["precedente"]]
    if t["direzione"] == "crescita":
        rispettata = corrente > precedente + EPS or corrente >= t["limite"] - EPS
    elif t["direzione"] == "decrescita":
        rispettata = corrente < precedente - EPS or corrente <= t["limite"] + EPS
    else:
        raise ValueError(f"Direzione sconosciuta: {t['direzione']}")
    return {"corrente": corrente, "precedente": precedente, "direzione": t["direzione"], "limite": t["limite"], "rispettata": rispettata}


def calcola_kpi(kpi_id, inputs):
    """Esegue il calcolatore di un KPI.

    Restituisce (valore, valutazione), oppure None se il KPI non ha un
    calcolatore, se manca almeno un input (compreso il valore dell'anno
    precedente, dove la norma chiede la tendenza) o se il calcolo non è
    definito (divisione per zero). «Sì» solo se la soglia è raggiunta e,
    dove prevista, la tendenza è rispettata.
    """
    config = CALCOLATORI_KPI.get(kpi_id)
    if not config:
        return None
    nomi = [i["name"] for i in config["inputs"]]
    if any(inputs.get(n) in (None, "") for n in nomi):
        return None
    try:
        valore = calcola_valore(config, inputs)
        tendenza = valuta_tendenza(config, inputs)
    except ZeroDivisionError:
        return None
    valutazione = valuta(config, valore)
    if tendenza is not None and not tendenza["rispettata"]:
        valutazione = "No"
    return valore, valutazione
