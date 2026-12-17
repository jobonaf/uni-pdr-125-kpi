# Logica di calcolo: funzioni, input/output e flusso

Questo documento descrive la logica "pura" dello strumento (`src/data/`, `src/logic/`) e la sua
traduzione JavaScript (`frontend/static/js/`). Accompagna l'issue #21 (analisi e separazione
dei livelli) e l'issue #22 (equivalenza Python ↔ JavaScript).

## 1. Cosa significa "pura"

I moduli di `src/data/` e `src/logic/` **non** hanno:

- librerie di interfaccia o di analisi dati;
- chiamate di rete o API esterne;
- accesso a database;
- lettura/scrittura di file (`open`, `os`, `pathlib`, …).

Ricevono dati in ingresso, restituiscono dati in uscita e non modificano mai i loro argomenti.
Questo è verificato automaticamente da `tests/test_purezza_logica.py`. L'unico codice che
legge o scrive su disco è in `scripts/` (esportazione del catalogo e delle fixture di test).

## 2. Funzioni critiche

Notazione: `kpi_values` = `{kpi_id: {"valore": "Sì"|"No"|"N/V", "note": str, "percentuale": str}}`;
`fascia` = intero 1–4; `AREE`, `KPI_DA_RENDICONTARE_PER_FASCIA` e i parametri di scoring vengono dal catalogo.

### `src/logic/scoring.py`

| Funzione | Input | Output | Note |
|---|---|---|---|
| `kpi_applicabile(kpi, fascia)` | un KPI del catalogo, la fascia | `bool` | `True` se `fascia` ∈ `kpi["fasceRichieste"]` |
| `is_kpi_da_rendicontare(kpi_id, fascia)` | id del KPI, fascia | `bool` | `False` per le fasce fuori da `FASCE_CON_KPI_DA_RENDICONTARE` (3–4); altrimenti `True` se la fascia è nell'elenco del KPI in `KPI_DA_RENDICONTARE_PER_FASCIA` |
| `tasso_valido(testo)` | il contenuto di `percentuale` | `float` oppure `None` | accetta virgola o punto decimale (`90,5`), nessun esponente; vuoto o non valido → `None` |
| `quota_raggiunta(kpi, val)` | un KPI e il suo `{valore, percentuale, …}` | `float` 0–1 oppure `None` | `None` se non è `Sì`/`No`; `Sì` → 1, `No` → 0; per i KPI con `punteggio: "proporzionale"` (ge4, ge5) conta il tasso in `percentuale` limitato a 0–100% |
| `calcola_score_area(area, kpi_values, fascia)` | un'area, i valori, la fascia | `dict` con `score` (0–100), `massimo`, `ottenuti`, `completati`, `totale` | considera solo i KPI applicabili; area senza KPI applicabili → tutti zeri |
| `calcola_score_globale(kpi_values, fascia)` | i valori, la fascia | `dict` con `score_globale` (0–100) e `aree_details` (area + risultati + `contributo`) | somma dei contributi pesati delle aree |
| `calcola_kpi_non_compilati(kpi_values, fascia)` | i valori, la fascia | lista di `dict` (`area`, `icona`, `colore`, `kpi`, `valore_attuale`) | KPI applicabili, "da rendicontare" e ancora `N/V` o assenti |
| `init_kpi_values()` | — | `kpi_values` con `N/V` per ogni KPI del catalogo | stato iniziale |

Regole di punteggio (in `calcola_score_area`):

- `Sì` → tutti i punti del KPI; `No` → 0 punti. La norma non prevede valutazioni intermedie: **non esiste «Parziale»**. Unica eccezione, **ge4 e ge5** (`punteggio: "proporzionale"`, scelta interpretativa C8): i punti sono `punti × tasso`, con il tasso (0–100%) letto da `percentuale`; se `percentuale` è vuota o non valida valgono `Sì` = 100% e `No` = 0. Per gli altri KPI `percentuale` non incide sul punteggio;
- `Sì` e `No` contano come **compilati**; `N/V`, valore assente o qualunque altro valore (compreso un «Parziale» di file precedenti) no, e non danno punti;
- `score = ottenuti / massimo × 100`; `contributo = score / 100 × peso dell'area`;
- `massimo` è la somma dei punti dei soli indicatori **applicabili alla fascia** (nelle fasce 1 e 2, i necessari): è una scelta dichiarata (C7 in `docs/conformita-norma.md`), perché dividendo per i 100 punti dell'area il 60% non sarebbe raggiungibile (35,25% in fascia 1, 50,5% in fascia 2 con tutti gli indicatori necessari raggiunti).

### `src/logic/calcolatori.py`

| Funzione | Input | Output | Note |
|---|---|---|---|
| `calcola_valore(config, inputs)` | configurazione del calcolatore (da `CALCOLATORI_KPI`), dict degli input | `float` | `formula.tipo`: `differenza`, `percentuale`, `gap_percentuale`, `quota_minoritaria`, `percentuale_meno_riferimento`, `differenza_di_percentuali` |
| `soglia_effettiva(config, inputs=None)` | configurazione del calcolatore, input | `float` | soglia «Sì»: quella del catalogo o, se `valutazione.soglia_da_input` indica un input facoltativo compilato (g5, scelta C6), la maggiore tra la soglia e quel valore |
| `valuta(config, valore, inputs=None)` | configurazione, valore calcolato, input (solo dove la soglia ne dipende) | `"Sì"` o `"No"` | `valutazione.confronto`: `maggiore_uguale`, `minore` o `minore_uguale`, con `soglia_si`; un'eventuale `soglia_parziale` è ignorata; tolleranza di 1e-9 sui confronti con la soglia (3 su 9 vale esattamente 1/3) |
| `calcola_kpi(kpi_id, inputs)` | id del KPI, dict degli input | `(valore, valutazione)` oppure `None` | `None` se il KPI non ha un calcolatore, manca un input obbligatorio (`None` o `""`, compreso il valore dell'anno precedente dove la norma chiede la tendenza; gli input `facoltativo` si possono omettere) o c'è una divisione per zero; «Sì» solo se la soglia è raggiunta e, dove prevista, la tendenza è rispettata |
| `valore_tendenza(config, inputs)` | configurazione del calcolatore, input | `float` | valore dell'anno corrente da confrontare con quello precedente: un input, il risultato o una formula (es. la % donne, non lo scarto dalla media) |
| `valuta_tendenza(config, inputs)` | configurazione del calcolatore, input | `dict` (`corrente`, `precedente`, `direzione`, `limite`, `rispettata`) oppure `None` | `None` se il calcolatore non prevede la tendenza; crescita rispettata se il valore supera quello precedente o ha già raggiunto la parità, decrescita se è minore o già a `limite` |

### `src/logic/catalogo.py`

| Funzione | Input | Output | Note |
|---|---|---|---|
| `trova_kpi(kpi_id)` | id del KPI | `dict` del KPI o `None` | |
| `formatta_fasce(fasce)` | lista di fasce | `str` (`"2"`, `"1–2"`, `"1, 3"`) | |
| `nota_equivalente(kpi)` | un KPI | `str` o `None` | testo mostrato accanto ai KPI con un `equivalente` (coppie oc1/oc2 e oc3/oc4, issue #14) |
| `trova_ateco(ateco_id)` | id ATECO (`"J"`, `"B-E"`) | voce del Prospetto 2 o `None` | |
| `benchmark_ateco(ateco_id, chiave)` | id ATECO, misura (`donneDirigenti`, …) | valore di esempio del Prospetto B.1 (percentuale) o `None` | `None` anche per i settori «N.A.» della norma |

## 3. Validazione: cosa c'è e cosa no

Dove si trova oggi la validazione dei KPI:

- **Valori ammessi**: `VALUTAZIONI` (`N/V`, `No`, `Sì`) è definito nel catalogo. La logica di scoring **non solleva errori** su un valore sconosciuto: lo tratta come non compilato. L'import del frontend (`stato.js`) converte un «Parziale» dei file precedenti in «Non valutato», conservando note e percentuale, e avvisa (anche per le annualità dello storico, indicando l'anno).
- **Tendenza anno su anno (scelta C4)**: oc2, oc4, oc5, oc6, oc7 (crescita) e r1 (decrescita) hanno un blocco `tendenza` nel catalogo e un input «anno precedente» (`storico: true`). Il calcolatore dà «Sì» solo se soglia **e** tendenza sono rispettate; senza il valore dell'anno precedente non dà alcun esito (si sceglie la valutazione a mano). L'interfaccia lo precompila dalla voce di storico dell'anno − 1, che ora conserva anche `calc_data` (chiave opzionale: i file precedenti restano validi).
- **Calcolatori**: i limiti dei campi (`min`, `max`) sono nel catalogo e li applica l'interfaccia; la logica protegge solo dai dati mancanti e dalla divisione per zero (`calcola_kpi` → `None`).
- **Import di un file JSON** (versione Streamlit ≤ 0.2.0, rimossa; il frontend valida l'import in `stato.js`): controlla solo che esistano le chiavi `azienda` e `kpi_values`; non verifica gli id dei KPI né i valori. È un limite noto: nel frontend statico conviene validare l'import (id esistenti, valori ammessi, fascia 1–4).
- **Coerenza del catalogo**: `tests/test_catalogo.py` controlla id univoci, pesi delle aree (somma 100), punti per area nelle fasce 3–4 (somma 100) e coppie di KPI mutuamente esclusive.

## 4. Flusso dei calcoli

### Score globale

```mermaid
flowchart TD
    A["Input: kpi_values + fascia"] --> B["Per ogni area del catalogo"]
    B --> C["Filtra i KPI applicabili<br/>kpi_applicabile: fascia in fasceRichieste"]
    C --> D{"Nessun KPI applicabile?"}
    D -- "sì" --> E["Area a zero<br/>score 0, contributo 0"]
    D -- "no" --> F["Per ogni KPI leggi il valore"]
    F --> G{"Valore"}
    G -- "Sì" --> H["+ punti del KPI<br/>compilato"]
    G -- "No" --> J["+ 0 punti<br/>compilato"]
    G -- "N/V o assente" --> K["+ 0 punti<br/>non compilato"]
    H --> L["score area = ottenuti / massimo × 100"]
    J --> L
    K --> L
    L --> M["contributo = score area / 100 × peso area"]
    E --> N["score globale = somma dei contributi"]
    M --> N
    N --> O{"score globale ≥ 60?"}
    O -- "sì" --> P["Soglia di certificazione raggiunta"]
    O -- "no" --> Q["Soglia non raggiunta"]
```

### Calcolatore di un KPI quantitativo

```mermaid
flowchart TD
    A["Input dell'utente nel calcolatore"] --> B{"KPI con calcolatore<br/>e tutti gli input presenti?"}
    B -- "no" --> C["calcola_kpi restituisce None<br/>nessuna modifica alla valutazione"]
    B -- "sì" --> D["calcola_valore: differenza, percentuale<br/>o gap percentuale"]
    D --> E{"Divisione per zero?"}
    E -- "sì" --> C
    E -- "no" --> F["valuta: confronta con soglia_si"]
    F --> G["Valutazione Sì o No<br/>+ valore calcolato (percentuale)"]
    G --> H["L'interfaccia imposta la valutazione del KPI"]
```

### KPI ancora da compilare

```mermaid
flowchart TD
    A["Per ogni KPI del catalogo"] --> B{"Applicabile alla fascia?"}
    B -- "no" --> Z["Escluso"]
    B -- "sì" --> C{"Da rendicontare per la fascia?<br/>solo fasce 1-2"}
    C -- "no" --> Z
    C -- "sì" --> D{"Valore N/V o assente?"}
    D -- "no" --> Z
    D -- "sì" --> E["Incluso in calcola_kpi_non_compilati"]
```

### Esempio numerico

Area **retribuzione** (peso 20), fascia 3: `r1` (40 punti) = Sì, `r2` (30 punti) = Sì, `r3` (30 punti) = No.

- ottenuti = 40 + 30 + 0 = 70 su un massimo di 100 → score area = 70 %;
- contributo allo score globale = 70 / 100 × 20 = **14 punti**.

## 5. Equivalenza Python ↔ JavaScript

Le funzioni JavaScript ricevono il catalogo (`kpi-catalog.json`) come primo argomento invece di leggere la costante globale. Le due implementazioni sono confrontate su fixture condivise
(`tests/fixtures/calcolatori_golden.json`, `tests/fixtures/scoring_golden.json`) da `pytest` e da `cd frontend && node --test`.

| Python | JavaScript | Differenze |
|---|---|---|
| `scoring.kpi_applicabile(kpi, fascia)` | `kpiApplicabile(kpi, fascia)` | — |
| `scoring.is_kpi_da_rendicontare(kpi_id, fascia)` | `isKpiDaRendicontare(catalogo, kpiId, fascia)` | catalogo esplicito |
| `scoring.tasso_valido(testo)` | `tassoValido(testo)` | `None` → `null` |
| `scoring.quota_raggiunta(kpi, val)` | `quotaRaggiunta(kpi, val)` | `None` → `null`; stessa regola, stessi valori (fixture golden con le `percentuali`) |
| `scoring.calcola_score_area(area, kpi_values, fascia)` | `calcolaScoreArea(catalogo, area, kpiValues, fascia)` | chiavi del risultato identiche |
| `scoring.calcola_score_globale(kpi_values, fascia)` | `calcolaScoreGlobale(catalogo, kpiValues, fascia)` | `score_globale`/`aree_details` → `scoreGlobale`/`areeDetails` |
| `scoring.calcola_kpi_non_compilati(kpi_values, fascia)` | `calcolaKpiNonCompilati(catalogo, kpiValues, fascia)` | `valore_attuale` → `valoreAttuale` (`null` se assente) |
| `scoring.init_kpi_values()` | `initKpiValues(catalogo)` | — |
| `calcolatori.calcola_valore(config, inputs)` | `calcolaValore(config, inputs)` | — |
| `calcolatori.soglia_effettiva(config, inputs)` | `sogliaEffettiva(config, inputs)` | stesso risultato (golden: `calcolatori_nuovi_golden.json`, con g5 con e senza quota di legge) |
| — (solo JavaScript) | `descriviSoglia(config, inputs)` | testo «soglia applicata 40% (la maggiore tra 33.3% e la quota di legge indicata, 40%)» per l'esito e il rapporto; `null` se la soglia non dipende da un input indicato |
| `calcolatori.valuta(config, valore, inputs)` | `valuta(config, valore, inputs)` | — |
| `calcolatori.valore_tendenza(config, inputs)`, `calcolatori.valuta_tendenza(config, inputs)` | `valoreTendenza(config, inputs)`, `valutaTendenza(config, inputs)` | stesso risultato; `None` → `null` (golden: `tests/fixtures/calcolatori_tendenza_golden.json`) |
| — (versione Streamlit: nessuna tendenza) | `descriviTendenza(config, tendenza)`, `valorePrecedenteDaStorico(catalogo, kpiId, storico, anno)` | solo JavaScript: testo della verifica («45% contro 38% dell'anno precedente → crescita rispettata») e valore dell'anno − 1 ricavato dai dati del calcolatore conservati nello storico (precisione piena; `null` se manca) |
| `calcolatori.calcola_kpi(kpi_id, inputs)` | `calcolaKpi(catalogo, kpiId, inputs)` | restituisce `{valore, valutazione, soglia, tendenza}` invece di una tupla; `null` anche con `NaN` o risultato non finito |
| `catalogo.trova_kpi`, `formatta_fasce`, `nota_equivalente` | `trovaKpi(catalogo, kpiId)`, `formattaFasce(fasce)`, `notaEquivalente(catalogo, kpi)` | stesse stringhe, verificate con `tests/fixtures/note_equivalenti.json` |
| — (la UI confronta con `SOGLIA_CERTIFICAZIONE`) | `certificabile(catalogo, scoreGlobale)` | solo JavaScript |
| — (versione Streamlit: confronto calcolato nella UI) | `confrontaAnni(catalogo, corrente, riferimento)`, `variazioneKpi(da, a)` | solo JavaScript (`confronto.js`): score globale, per area e per KPI di due annualità; `variazioneKpi` ordina `No` < `Sì` e restituisce `nd` se uno dei due valori è `N/V` |
| — (versione Streamlit: grafici con Plotly) | `puntiRadar(valori, raggio, centro)`, `distribuzioneValutazioni(catalogo, kpiValues, fascia)` | solo JavaScript (`grafici.js`): vertici del radar (primo asse in alto, senso orario, valori limitati a 0–100) e conteggio degli indicatori applicabili per valutazione |
| — (versione Streamlit: nome file fisso con spazi e caratteri speciali) | `nomeFile(azienda, data, estensione)`, `slug(testo, max)`, `marcaTemporale(data)` | solo JavaScript (`nomefile.js`): nome del file dei dati e del PDF, `uni-pdr-125-<organizzazione>-<anno>-<AAAAMMGGhhmmss>`; minuscolo, senza accenti, spazi né caratteri speciali, con data e ora locali per non sovrascrivere versioni diverse; «org» se manca il nome |
| `catalogo.trova_ateco`, `catalogo.benchmark_ateco` | `trovaAteco(catalogo, id)`, `benchmarkAteco(catalogo, id, chiave)` | valori verificati con `tests/fixtures/prospetto_b1.json` |
| — (versione Streamlit: valore indicato a mano) | `descriviCalcolo(catalogo, kpiId, inputs, valutazione)` | solo JavaScript: dati inseriti, risultato calcolato e se la valutazione indicata è stata scelta a mano; usato dal rapporto stampabile |
| — (versione Streamlit: stato in `st.session_state`) | `statoIniziale(catalogo, anno)`, `creaExport(catalogo, stato, adesso)`, `validaImport(catalogo, dati)` | solo JavaScript (`stato.js`): stesso formato versione 2.0; l'import è **validato** (fascia 1–4, id e valori ammessi), cosa che l'app Streamlit non fa |
