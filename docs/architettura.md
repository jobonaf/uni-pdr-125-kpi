# Architettura del sistema

## Panoramica

Lo strumento è strutturato in tre livelli separati:

- **Dati** (`src/data/`) — catalogo KPI, pesi delle aree, fasce dimensionali
- **Logica** (`src/logic/`) — calcolo score, validazione, gestione stato
- **Interfaccia** (`frontend/`) — pagine statiche in JavaScript con Bootstrap Italia, che usano `kpi-catalog.json` e la logica portata in JavaScript

Questa separazione ha permesso di sostituire l'interfaccia (da Streamlit a Bootstrap Italia, completata nella versione 0.3.0) senza modificare la logica di calcolo.

Funzioni, input/output, regole di validazione, diagrammi di flusso ed equivalenza
Python ↔ JavaScript sono descritti in [`logica-calcolo.md`](logica-calcolo.md).

## Struttura di `src/` e `frontend/`

```
src/                        # catalogo e implementazione di riferimento (solo libreria standard)
├── data/
│   ├── kpi_catalog.py      # AREE, CLUSTER, KPI_DA_RENDICONTARE_PER_FASCIA, CALCOLATORI_KPI, parametri di scoring
│   └── export_catalog.py   # costruzione del JSON per il frontend
└── logic/
    ├── scoring.py          # calcola_score_area(), calcola_score_globale(), kpi_applicabile(),
    │                       # is_kpi_da_rendicontare(), calcola_kpi_non_compilati()
    ├── calcolatori.py      # calcola_valore(), valuta(), calcola_kpi()
    └── catalogo.py         # trova_kpi(), formatta_fasce(), nota_equivalente()

frontend/                   # sito statico pubblicato su GitHub Pages
├── index.html
├── informativa-privacy.html   # informativa sulla privacy (statica, linkata dal footer)
└── static/js/              # app.js (interfaccia); scoring, calcolatori, stato, confronto, grafici, catalogo, nomefile (logica pura)
```

## Modello dati

### Struttura di un KPI

```python
{
    "id": "c1",                    # identificatore univoco
    "numero": 1,                   # numero dell'indicatore nel prospetto della norma
    "punti": 20,                   # punteggio massimo (colonna «Punti»)
    "tipo": "qualitativo",         # "qualitativo" | "quantitativo" (colonna «Tipologia»)
    "testo": "...",                # titolo breve per l'interfaccia (sintesi con parole nostre)
    "descrizione": "...",          # che cosa misura, in sintesi
    "misurazione": "...",          # colonna «Modalità di misurazione»: Sì/No oppure la regola quantitativa
    "fonte": "Interna",            # colonna «Fonte»: Interna, Istat, INPS e dati interni, normativa
    "nota": "...",                 # opzionale: nota del prospetto
    "soglia": "...",               # solo per KPI quantitativi: soglia in breve
    "necessarioFasce": [1, 2],     # fasce 1-2 in cui la norma lo dichiara «necessario»
    "soloFasce": [1, 2],           # opzionale: fasce a cui la norma lo limita («applicabile solo a…»)
    "punteggio": "proporzionale",  # opzionale (solo ge4, ge5, scelta C8): punti = punti × tasso in `percentuale`; assente = Sì/No
    "interpretazione": "...",      # opzionale: la scelta interpretativa dello strumento, mostrata nella scheda
    "equivalente": "oc2",          # opzionale: altro KPI della coppia mutuamente esclusiva
    "fasceRichieste": [1, 2, 3, 4] # DERIVATO da soloFasce e necessarioFasce (non si scrive a mano)
}
```

Fasce 3 e 4: tutti gli indicatori (salvo «applicabile solo a…»). Fasce 1 e 2: solo i necessari (§5.1).
`KPI_DA_RENDICONTARE_PER_FASCIA` deriva a sua volta da `necessarioFasce`. Ogni area ha anche `paragrafo`,
`prospetto` e `nomeNorma` (nome ufficiale). Il catalogo ha anche `SCELTE_INTERPRETATIVE` (C2, C7, C8: dove la norma è
ambigua o silente, con riferimento al paragrafo e fasce a cui si applicano), esportate nel JSON come `scelteInterpretative`
e riportate nel rapporto. Il confronto con la norma è in `tests/test_conformita_norma.py`.

### Struttura di `kpi_values` (session state)

```python
{
    "c1": {
        "valore": "Sì",      # "Sì" | "No" | "N/V"
        "note": "...",        # evidenze documentali
        "percentuale": "38.5" # solo per KPI quantitativi
    },
    ...
}
```

### Struttura del file JSON esportato

```json
{
    "version": "2.0",
    "compilazione_parziale": true,
    "kpi_compilati": 12,
    "kpi_totali": 19,
    "azienda": {
        "nome": "Esempio S.r.l.",
        "settore": "",
        "ateco": "J",
        "fascia": 2,
        "anno": 2025
    },
    "kpi_values": { ... },
    "esportato": "2025-04-20T10:30:00"
}
```

`ateco` è il codice del settore ATECO scelto. `settore` (testo libero) non è più chiesto dall'interfaccia: resta nel file per compatibilità con i file già salvati.
Il nome proposto per il file è `uni-pdr-125-<organizzazione>-<anno>-<AAAAMMGGhhmmss>.json` (minuscolo, senza spazi né caratteri speciali; vedi `nomefile.js`).

## Calcolatori dei KPI quantitativi

`CALCOLATORI_KPI` (in `kpi_catalog.py`) descrive ogni calcolatore **solo con dati**
(input, tipo di formula, soglie), senza funzioni: è quindi serializzabile in JSON e
riusabile lato client. `src/logic/calcolatori.py` ne interpreta `formula`
(`differenza`, `percentuale`, `gap_percentuale`, `quota_minoritaria`, `percentuale_meno_riferimento`, `differenza_di_percentuali`) e `valutazione`
(`maggiore_uguale`, `minore`, `minore_uguale`). Livelli `data` e `logic` non importano Streamlit
(verificato da `tests/test_calcolatori.py`).

**Tendenza anno su anno (scelta C4).** Dove la norma la chiede (oc2, oc4, oc5, oc6, oc7: crescita; r1: decrescita) il
calcolatore ha un blocco `tendenza` e un input in più, flaggato `"storico": true`:

```python
"tendenza": {
    "etichetta": "% donne sull'organico",
    "direzione": "crescita",                       # "crescita" | "decrescita"
    "limite": 50.0,                                # parità: oltre non si chiede più la crescita (per la decrescita: differenza già nulla)
    "corrente": {"tipo": "input", "nome": "perc_donne"},   # o {"tipo": "risultato"} o una formula (parte/totale)
    "precedente": "perc_donne_prec",               # nome dell'input con il valore dell'anno precedente
}
```

L'input `precedente` è richiesto (senza, il calcolatore non dà esito: si sceglie la valutazione a mano) e l'interfaccia lo
precompila dalla voce di storico dell'anno − 1. Per questo ogni voce di `storico` del file può avere la chiave opzionale
`calc_data` (stessa forma di quella dell'anno corrente); i file precedenti, senza, restano validi. Cambiando l'anno,
l'interfaccia azzera gli input `storico` perché si ricavino di nuovo dallo storico.

## Esportazione per il frontend statico

`scripts/export_catalog.py` serializza il catalogo (`src/data/export_catalog.py`) in
`frontend/static/data/kpi-catalog.json`, che il frontend JavaScript (issue #20) usa come
unica fonte dei dati. I parametri di scoring (soglia di certificazione e
valutazioni ammesse: Sì, No, N/V) vivono in `kpi_catalog.py` e sono esportati nella sezione
`scoring` del JSON. `tests/test_export_catalog.py` impedisce che JSON e catalogo divergano.

## Logica di scoring in JavaScript

`frontend/static/js/scoring.js` e `calcolatori.js` replicano `scoring.py` e `calcolatori.py`
come funzioni pure che ricevono il catalogo (`kpi-catalog.json`) come primo argomento.
Le due implementazioni sono tenute allineate da fixture condivise in `tests/fixtures/`
(`calcolatori_golden.json`, `scoring_golden.json`): i test Python (`pytest`) e quelli
JavaScript (`cd frontend && node --test`) verificano gli stessi risultati. Se la logica di
scoring cambia volontariamente, rigenerare con `python scripts/export_golden_scoring.py`
e aggiornare entrambe le implementazioni.

## Logica di calcolo dello score

Lo score di ogni area è calcolato come:

```
score_area = (punti_ottenuti / punti_massimi) * 100
```

dove `punti_ottenuti` vale:
- `punti` del KPI se valore = `"Sì"`
- `0` se valore = `"No"` o `"N/V"` (la norma non prevede «Parziale»)

Lo score globale è la somma pesata degli score delle aree:

```
score_globale = Σ (score_area / 100) * peso_area
```

I pesi delle aree sono definiti nella norma (UNI/PdR 125:2022, §5.1):

| Area | Peso |
|---|---|
| Cultura e Strategia | 15% |
| Governance | 15% |
| Processi HR | 10% |
| Opportunità di Crescita | 20% |
| Equità Remunerativa | 20% |
| Tutela Genitorialità | 20% |

La soglia per accedere alla certificazione è **score globale ≥ 60%**.

## KPI "necessari" per fascia

Per fascia 1 e 2, la norma identifica un sottoinsieme di KPI che devono essere
obbligatoriamente misurati e rendicontati (UNI/PdR 125:2022, Prospetti 3-8).
Il termine "necessario" indica l'obbligo di rendicontazione, non di esito
positivo: un KPI con risposta "No" abbassa lo score ma non blocca la
certificazione, che dipende esclusivamente dallo score globale ≥ 60%.

Per fascia 3 e 4 si applicano tutti gli indicatori, senza ulteriori vincoli
individuali oltre alla soglia globale.

## Riferimenti normativi

- UNI/PdR 125:2022, §5.1 (Generalità — sistema di punteggio)
- UNI/PdR 125:2022, §5.2–§5.7 (Prospetti 3-8 — KPI per area)
- UNI/PdR 125:2022, Appendice B (benchmark ATECO)
- Decreto Min. Pari Opportunità 29 aprile 2022 (GU n. 152/2022)