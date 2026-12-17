# Guida alla Contribuzione

Grazie per l'interesse nel contribuire a questo progetto! Questo documento fornisce le linee guida per partecipare allo sviluppo dello **Strumento KPI UNI/PdR 125:2022**.

## Come contribuire

Le contribuzioni possono assumere diverse forme:

- **Bug report** — Segnalazione di problemi riscontrati
- **Bug fix** — Risoluzione di difetti nel codice
- **Miglioramenti** — Nuove funzionalità o ottimizzazioni
- **Traduzioni** — Localizzazione in altre lingue
- **Documentazione** — Miglioramento della documentazione

## Processo di contribuzione

### 1. Preparazione

1. **Fork il repository** su GitHub
2. **Clona il fork** localmente:
   ```bash
   git clone https://github.com/TUO_UTENTE/uni-pdr-125-kpi.git
   cd uni-pdr-125-kpi
   ```
3. **Configura il remote upstream**:
   ```bash
   git remote add upstream https://github.com/jobonaf/uni-pdr-125-kpi.git
   ```

### 2. Creazione del branch

Crea un branch descrittivo per la tua contribuzione:

```bash
# Per bugfix
git checkout -b fix/descrizione-bug

# Per nuove funzionalità
git checkout -b feature/descrizione-feature

# Per documentazione
git checkout -b docs/descrizione-doc
```

### 3. Sviluppo

Ambiente e comandi sono nel [README](README.md#sviluppo). Il catalogo degli indicatori si modifica solo in `src/data/kpi_catalog.py`; dopo ogni modifica si rigenera il JSON del frontend con `python scripts/export_catalog.py` (un test controlla che sia aggiornato).

### 4. Testing

```bash
python -m pytest -q tests          # Python: logica, catalogo, documentazione e test end-to-end
cd frontend && node --test         # JavaScript
```

I test end-to-end (`tests/e2e/`) richiedono Chromium (`python -m playwright install chromium`); in CI sono obbligatori. Un test impedisce di reintrodurre nei testi mostrati i codici interni (`oc1`, «scelta C8»…) e le parole inglesi evitabili: usa il termine italiano.

### 5. Commit

Scrivi messaggi di commit chiari e descrittivi in italiano:

```bash
# ✓ Buono
git commit -m "fix: correggi calcolo dello score ponderato"
git commit -m "feat: aggiungi export in CSV"
git commit -m "docs: aggiorna README con istruzioni installazione"

# ✗ Evita
git commit -m "aggiustamenti"
git commit -m "fix vari"
```

### 6. Push e Pull Request

```bash
# Sincronizza con upstream
git fetch upstream
git rebase upstream/main

# Push al tuo fork
git push origin TUO_BRANCH

# Crea Pull Request su GitHub
```

**Nel PR includi:**
- Descrizione chiara della modifica
- Riferimento a issue correlate (es. `Closes #123`)
- Screenshot o GIF per cambiamenti visivi
- Checklist di verifica

## Standard di codice

### Naming conventions

Python: `snake_case` (PEP 8). JavaScript: `camelCase`. Nomi di test, commenti e testi dell'interfaccia in italiano.

### Struttura del progetto

La mappa delle cartelle è nel [README](README.md#struttura-del-repository), il modello dei dati in [`docs/architettura.md`](docs/architettura.md) e la logica di calcolo in [`docs/logica-calcolo.md`](docs/logica-calcolo.md): ogni funzione pubblica della logica deve comparire in quest'ultimo documento (lo verifica un test).

### Commenti

Documenta il codice in italiano.

## Rilascio

A ogni rilascio la versione e la data devono coincidere in più punti; i test (`test_linee_guida_design.py`, `test_documentazione_coerente.py`) falliscono se qualcosa resta indietro:

1. `publiccode.yml`: `softwareVersion` e `releaseDate`
2. footer di `frontend/index.html` e di `frontend/informativa-privacy.html` («Versione X · aggiornato al …»), e la riga «Questa informativa si riferisce alla versione X» nell'informativa
3. fondo del `README.md` (versione e data)
4. `CHANGELOG.md`: la sezione «Non rilasciato» diventa la nuova versione, con data
5. screenshot (`python scripts/genera_screenshot.py`) se l'interfaccia è cambiata
6. con la lista di controllo manuale di [`docs/verifica-accessibilita.md`](docs/verifica-accessibilita.md), la verifica con i lettori di schermo se sono cambiate le schede o i testi

## Licenza

Contribuendo a questo progetto, accetti che le tue contribuzioni siano distribuite sotto licenza **EUPL-1.2**. Vedi [LICENSE](LICENSE) per dettagli.

## Linee guida per la segnalazione di bug

### Prima di segnalare

1. Verifica che il bug non sia già stato segnalato
2. Assicurati di aver utilizzato l'ultima versione
3. Raccogli informazioni di sistema (browser, versione)

### Contenuto della segnalazione

```markdown
## Titolo
[Descrizione breve del bug]

## Descrizione
[Descrizione dettagliata del problema]

## Passi per riprodurre
1. [Primo passo]
2. [Secondo passo]
...

## Risultato osservato
[Cosa succede attualmente]

## Risultato atteso
[Cosa dovrebbe succedere]

## Informazioni di sistema
- Browser: [es. Chrome 120]
- SO: [es. Windows 11, macOS 14]
- Versione app: [es. 2.0.0]
```

## Richieste di funzionalità

Proposte per nuove funzionalità sono benvenute! Per segnalare:

1. Apri una Issue su GitHub
2. Descrivi il caso d'uso
3. Spiega come la funzionalità aiuterebbe gli utenti
4. Indica la priorità (bassa, media, alta)

## Comunicazione

- **Dubbi sulla contribuzione?** → Apri una Issue per discutere
- **Discussioni generali** → Usa GitHub Discussions
- **Contatti diretti** → jobonaf@proton.me

## Riconoscimenti

I contributori saranno riconosciuti nel file [AUTHORS.md](AUTHORS.md) e nei release notes.

---

Grazie per il tuo contributo! 🎉
