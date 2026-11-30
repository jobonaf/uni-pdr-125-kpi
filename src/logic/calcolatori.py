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
    """Converte il valore calcolato in valutazione: 'Sì', 'Parziale' o 'No'.

    `soglia_parziale` è facoltativa: se manca, il calcolatore non assegna mai «Parziale».
    """
    v = config["valutazione"]
    parziale = v.get("soglia_parziale")
    if v["confronto"] == "maggiore_uguale":
        if valore >= v["soglia_si"] - EPS:
            return "Sì"
        return "Parziale" if parziale is not None and valore >= parziale - EPS else "No"
    if v["confronto"] == "minore":
        if valore < v["soglia_si"]:
            return "Sì"
        return "Parziale" if parziale is not None and valore < parziale else "No"
    if v["confronto"] == "minore_uguale":
        if valore <= v["soglia_si"] + EPS:
            return "Sì"
        return "Parziale" if parziale is not None and valore <= parziale + EPS else "No"
    raise ValueError(f"Tipo di confronto sconosciuto: {v['confronto']}")


def calcola_kpi(kpi_id, inputs):
    """Esegue il calcolatore di un KPI.

    Restituisce (valore, valutazione), oppure None se il KPI non ha un
    calcolatore, se manca almeno un input o se il calcolo non è definito
    (divisione per zero).
    """
    config = CALCOLATORI_KPI.get(kpi_id)
    if not config:
        return None
    nomi = [i["name"] for i in config["inputs"]]
    if any(inputs.get(n) in (None, "") for n in nomi):
        return None
    try:
        valore = calcola_valore(config, inputs)
    except ZeroDivisionError:
        return None
    return valore, valuta(config, valore)
