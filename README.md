# Strumento di autovalutazione UNI/PdR 125:2022

> **L'app Streamlit è stata rimossa nella versione 0.3.0.** Si usa il frontend statico (Bootstrap Italia, nessun server):
> <https://jobonaf.github.io/uni-pdr-125-kpi/>. L'ultima versione con Streamlit è nel tag `streamlit-ultima-versione`
> (motivi e parità di funzioni in [`docs/dismissione-streamlit.md`](docs/dismissione-streamlit.md)).

## Descrizione

Applicazione web per la compilazione, il monitoraggio e il rapporto degli indicatori (KPI) previsti dalla **Prassi di Riferimento UNI/PdR 125:2022** sulla **parità di genere nelle organizzazioni** pubbliche e private.

Lo strumento è sviluppato in conformità alle Linee Guida AGID sull'acquisizione e il riuso di software per le PA (art. 69 D.Lgs. 82/2005 — Codice dell'Amministrazione Digitale).

## ⚠️ Limiti e avvertenze

Questo strumento è fornito a scopo di **autovalutazione** e supporto alla preparazione per la certificazione UNI/PdR 125:2022.

La certificazione ufficiale di parità di genere, che consente l'accesso agli incentivi previsti dalla legge (es. sgravi contributivi L. 162/2021), **può essere rilasciata esclusivamente da un Organismo di Certificazione accreditato da Accredia**, ai sensi del Regolamento CE 765/2008 e del Decreto Ministeriale 29 aprile 2022 (GU n. 152 del 01/07/2022).

Il punteggio calcolato da questa applicazione non sostituisce in alcun modo il giudizio di un Organismo di Certificazione. Per l'elenco degli organismi abilitati, consultare il sito ufficiale del Dipartimento per le Pari Opportunità:
<https://certificazione.pariopportunita.gov.it/public/organismi-di-certificazione>

## Funzionalità principali

- **Presentazione** iniziale: a che cosa serve lo strumento, come funziona e che cosa non è
- **Compilazione guidata degli indicatori** per fascia dimensionale (1–4), area per area
- **Verifica automatica** degli indicatori da rendicontare («necessari») per fascia
- **Calcolo del punteggio complessivo ponderato** (soglia per la certificazione: 60%)
- **Pannello del punteggio** con grafico radar e barre per area
- **Confronto tra anni** delle annualità salvate
- **Salvataggio e ripresa dei dati** in un file JSON
- **Rapporto stampabile**, salvabile in PDF con la stampa del browser

## Riferimenti normativi

- **UNI/PdR 125:2022** (pubblicata il 16 marzo 2022, ICS 03.100.01)
- **D.Lgs. 11 aprile 2006 n.198** — Codice delle pari opportunità
- **L. 162/2021** — Parità salariale
- **Agenda ONU 2030** — Goal 5 (uguaglianza di genere)

## Tecnologie

- **Frontend:** HTML, CSS e JavaScript senza framework né server, con [Bootstrap Italia](https://italia.github.io/bootstrap-italia/) 2.18 (incluso nel repository) e font Titillium Web
- **Catalogo e riferimento dei test:** Python ≥ 3.9, solo libreria standard (`src/data`, `src/logic`)
- **Test:** pytest, Node.js ≥ 20 (`node --test`), Playwright (Chromium) e axe-core per l'accessibilità
- **Pubblicazione:** GitHub Pages, tramite GitHub Actions

## Struttura del repository

```
├── frontend/                    # sito statico pubblicato su GitHub Pages
│   ├── index.html
│   ├── informativa-privacy.html
│   ├── static/
│   │   ├── js/                  # app.js (interfaccia) e moduli di logica pura (scoring, calcolatori, stato, …)
│   │   ├── css/                 # stili e font
│   │   ├── data/kpi-catalog.json  # generato da scripts/export_catalog.py
│   │   └── vendor/bootstrap-italia/
│   └── tests/                   # test JavaScript (node --test)
├── src/                         # catalogo e implementazione di riferimento in Python
│   ├── data/kpi_catalog.py      # AREE, CLUSTER, calcolatori, parametri di scoring
│   └── logic/                   # scoring, calcolatori, utilità del catalogo
├── scripts/                     # esportazione del catalogo JSON, fixture di test, screenshot e logo
├── tests/                       # test Python (logica, catalogo, documentazione) ed end-to-end (tests/e2e)
├── docs/                        # documentazione tecnica (docs/logo: logo a 1024 px per publiccode.yml)
├── .github/workflows/ci.yml     # test e pubblicazione su GitHub Pages
├── environment.yml · requirements.txt · requirements-dev.txt
└── AUTHORS.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE · README.md · publiccode.yml
```

## Uso

**Online:** <https://jobonaf.github.io/uni-pdr-125-kpi/>. I dati restano nel browser dell'utente e non vengono trasmessi ([informativa sulla privacy](https://jobonaf.github.io/uni-pdr-125-kpi/informativa-privacy.html)).

**In locale** (nessuna installazione: basta un server web statico):

```bash
python -m http.server -d frontend 8000     # poi aprire http://localhost:8000
```

## Sviluppo

Servono Python ≥ 3.9 (catalogo e test) e Node.js ≥ 20 (test JavaScript).

**Con conda** (consigliato se pip non raggiunge i repository, ad esempio dietro proxy):

```bash
conda env create -f environment.yml
conda activate uni-pdr
```

**Con pip:**

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
```

Dopo ogni modifica a `src/data/kpi_catalog.py` rigenerare il catalogo del frontend: `python scripts/export_catalog.py`.
Gli screenshot in `docs/screenshots/` si rifanno con `python scripts/genera_screenshot.py` (serve Chromium). Prima di un rilascio si segue la checklist in [CONTRIBUTING.md](CONTRIBUTING.md#rilascio).

## Test

```bash
python -m pytest -q tests          # Python: logica, catalogo, documentazione e test end-to-end
cd frontend && node --test         # JavaScript
```

I test end-to-end e di accessibilità (`tests/e2e/`, Chromium + axe-core) richiedono Playwright e
`python -m playwright install chromium` (dietro proxy impostare prima `HTTPS_PROXY`); senza, vengono saltati (in CI sono obbligatori).

## Come si usa

1. Alla prima visita si apre la **Presentazione**, con una guida in quattro passi; poi in **Dati dell'organizzazione** inserire nome, anno e settore ATECO (precompila la media di settore di alcuni calcolatori), e scegliere la fascia dimensionale (1–4, in base al numero di addetti)
2. In **Compila gli indicatori** passare area per area (sono 6) scegliendo per ogni indicatore tra `Sì`, `No` e `Non valutato` (come nella norma, senza valutazioni intermedie); tutti i 13 indicatori quantitativi hanno un calcolatore che assegna «Sì» o «No»
3. In **Il tuo punteggio** verificare il punteggio complessivo (deve essere ≥ 60% per accedere alla certificazione), il radar, il dettaglio per area e gli indicatori ancora da compilare
4. In **Confronto tra anni** salvare l'annualità e confrontarla con quelle precedenti
5. In **Rapporto stampabile** stampare o salvare in PDF con la funzione di stampa del browser (Ctrl+P / Cmd+P)
6. In **Salva e riprendi** scaricare il file dei dati per conservarlo e riaprirlo in un'altra sessione (il nome ha la forma `uni-pdr-125-organizzazione-anno-AAAAMMGGhhmmss.json`, così le versioni non si sovrascrivono)

## Accessibilità

Lo strumento è sviluppato con attenzione alle **Linee Guida AGID sull'accessibilità** (WCAG 2.1 livello AA).

L'interfaccia usa il Design System .italia (Bootstrap Italia). A ogni modifica la CI esegue una scansione automatica WCAG 2.1 AA (axe-core) su tutte le viste, oltre a controlli su dimensione del testo, navigazione da tastiera e responsività. Questi controlli coprono solo una parte dei requisiti: la dichiarazione di accessibilità sarà pubblicata dopo una verifica manuale con lettori di schermo, per la quale c'è una lista di controllo in [`docs/verifica-accessibilita.md`](docs/verifica-accessibilita.md).

Per segnalare problemi di accessibilità: scrivere a jobonaf@proton.me oppure aprire una segnalazione su <https://github.com/jobonaf/uni-pdr-125-kpi/issues>

## Licenza

**European Union Public Licence v1.2 (EUPL-1.2)**
Testo completo nel file [`LICENSE`](LICENSE); testo ufficiale: <https://joinup.ec.europa.eu/collection/eupl/eupl-text-eupl-12>

Questo software è rilasciato sotto licenza EUPL-1.2 e può essere liberamente utilizzato, studiato, modificato e ridistribuito a condizione che le opere derivate siano distribuite con la stessa licenza e che venga mantenuta l'attribuzione all'autore.

## Autori

**Giovanni Bonafè**
ORCID: [0000-0002-7815-8866](https://orcid.org/0000-0002-7815-8866)

## Contribuzioni

Le contribuzioni sono benvenute! Per maggiori dettagli, si prega di consultare [CONTRIBUTING.md](CONTRIBUTING.md).

## Supporto

Per segnalare bug, suggerimenti o domande:

- **Email**: jobonaf@proton.me
- **GitHub Issues**: <https://github.com/jobonaf/uni-pdr-125-kpi/issues>

---

**Versione:** 0.4.0
**Ultimo aggiornamento:** 2026-12-15
**Status:** In sviluppo