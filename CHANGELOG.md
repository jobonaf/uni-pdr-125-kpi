# Changelog

Tutte le modifiche rilevanti a questo progetto sono documentate in questo file.

Il formato segue [Keep a Changelog](https://keepachangelog.com/it/1.0.0/),
e il progetto adotta il [Versionamento Semantico](https://semver.org/lang/it/).

## [Non rilasciato]

### Sintesi

Allineamento alle Linee guida di design per i siti internet e i servizi digitali della PA (sezione 4 «Requisiti»), pagina di presentazione, compilazione e testi più semplici, nomi di file prevedibili. **Nessuna modifica ai calcoli né al formato dei file salvati:** i file esistenti si aprono come prima.

### Aggiunto

- **Presentazione** come prima scheda: a che cosa serve lo strumento, come funziona in quattro passi, le sei aree, che cosa non è (non sostituisce la certificazione), dove restano i dati. È sempre la pagina iniziale del sito; se ci sono già dati salvati il pulsante diventa «Continua dai dati dell'organizzazione»
- Link al testo della prassi UNI/PdR 125:2022 (PDF gratuito pubblicato dal Dipartimento per le pari opportunità) nella presentazione, nella scheda di compilazione e nelle scelte interpretative del rapporto, dove compaiono riferimenti a prospetti e paragrafi
- **Informativa sulla privacy** (`frontend/informativa-privacy.html`), linkata dal footer di ogni pagina (4.2): dati solo nel browser, nessun cookie né analisi, hosting su GitHub Pages, segnalazioni su GitHub
- **File `LICENSE`** con il testo della EUPL-1.2 e **link alla licenza** nel footer (4.7)
- **Versione e data di aggiornamento** nel footer (4.3); un test ne impedisce lo scostamento da `publiccode.yml` (`softwareVersion`, `releaseDate`)
- **Contatto email** `jobonaf@proton.me` nel footer di ogni pagina (anche per le segnalazioni di accessibilità), nell'informativa sulla privacy, in `publiccode.yml` e in `CONTRIBUTING.md` (4.4)
- Il file dei dati si chiama ora `uni-pdr-125-<organizzazione>-<anno>-<AAAAMMGGhhmmss>.json`: minuscolo, senza spazi né caratteri speciali (accenti e simboli tolti), con data e ora per non sovrascrivere versioni diverse. Senza nome dell'organizzazione compare `org`
- Il nome che il browser propone per il PDF del rapporto è lo stesso (senza estensione): il titolo della pagina cambia solo durante la stampa
- Nuovo modulo `frontend/static/js/nomefile.js` con test
- La CI pubblica anche la pagina dell'informativa; test su footer, licenza, versione e accessibilità (axe-core) della nuova pagina
- **Logo** dello strumento (PNG trasparente, senza rettangolo bianco) nella presentazione e nell'informativa sulla privacy, e come `logo` in `publiccode.yml` per il catalogo di Developers Italia (PNG trasparente di 1024 px, come richiede lo standard). Sta solo su sfondi chiari: sul blu dell'intestazione il blu notte del segno «=» e il verde acqua si perderebbero. `scripts/prepara_logo.py` rifà i file dall'originale

### Modificato

- «Confronto tra anni»: l'etichetta «Anno di riferimento» sta ora sopra la tendina, su una riga propria; su schermi stretti o medi finiva accanto al pulsante «Salva l'anno…» e lontana dalla tendina
- Scheda di compilazione: tolti il peso percentuale dell'area, i punti di ogni indicatore, la distinzione qualitativo/quantitativo e il titoletto «Che cosa significa»; resta la soglia, se l'indicatore ne ha una. Per i due indicatori sul congedo di paternità il tasso raggiunto è espresso come quota del valore dell'indicatore, senza punti. Il peso delle aree resta nel pannello del punteggio, dove serve a capire il risultato
- «Dati dell'organizzazione»: tolto il campo libero «Settore» (resta il settore ATECO, che precompila le medie di settore); il rapporto mostra il settore ATECO scelto. Il campo `settore` resta nel file di salvataggio, così i file esistenti si aprono come prima
- Equità Remunerativa ha l'icona della carta di pagamento al posto della spunta, che si confondeva con quella di «area completata»
- Soglie scritte per esteso («punti percentuali», «consiglio di amministrazione»)
- Tolti dai testi mostrati i codici interni (`oc1`, `ge4`, «scelta C8»…): le scelte interpretative e le note dei calcolatori parlano degli indicatori per nome
- Parole inglesi evitabili sostituite: «benchmark» → «media di settore», «policy» → «politiche», «benefit» → «benefici», «bias» → «pregiudizi», «turnover» → «ricambio del personale», «panel» → «dibattiti», «smart working» → «lavoro agile», «KPI» → «indicatori»
- L'area «Processi HR» si chiama «Gestione del personale» nell'interfaccia (il nome della norma resta nel catalogo)

### Documentazione e test

- `README.md`: titolo «Strumento di autovalutazione UNI/PdR 125:2022» (come il sito), terminologia dell'interfaccia («indicatori», «punteggio», «rapporto stampabile») al posto di KPI/score/dashboard, struttura del repository con `informativa-privacy.html` e `LICENSE`, link all'informativa e alla licenza, versione e data in fondo corrette (erano 0.2.0 e 2026-04-20)
- `publiccode.yml`: solo piattaforma `web` (tolti `linux` e `windows`) e niente «installabile ed eseguibile su Linux e Windows» (sito statico, senza installazione); nome e descrizioni in italiano come l'interfaccia; `landingURL` punta al sito pubblicato
- Screenshot in `docs/screenshots/` rigenerati (anche quello della presentazione): mostravano ancora la valutazione «Parziale», tolta nella 0.4.0; nuovo `scripts/genera_screenshot.py` per rifarli
- Nuova dipendenza di sviluppo: `pyyaml` (in `requirements-dev.txt` e `environment.yml`), usata per leggere `publiccode.yml` nei test
- Nuovi test (`tests/test_documentazione_coerente.py`): versione e data del README uguali a `publiccode.yml`, solo web, limiti di lunghezza, nome uguale al titolo del sito, terminologia italiana
- Nuovo test (`tests/test_testi_per_chi_compila.py`) che impedisce di reintrodurre codici interni e anglicismi nei testi del catalogo e dell'interfaccia
- `CONTRIBUTING.md`: completate le sezioni vuote (sviluppo, test, convenzioni, struttura) e aggiunta la checklist di **rilascio** con tutti i punti in cui versione e data devono coincidere
- `docs/verifica-accessibilita.md`: nuove righe per la presentazione (B8) e per i nomi dei file (G4); tolti «settore» e «KPI» dove non compaiono più. `docs/architettura.md` e `docs/dismissione-streamlit.md` allineati (formato del file 2.0, campo `settore` conservato per compatibilità, nome del file); README e `CONTRIBUTING.md` indicano il contatto email

## [0.4.0] - 2026-12-15

### Sintesi

Il catalogo è stato **riscritto sui Prospetti 3–8 della UNI/PdR 125:2022** e le decisioni sui punti in cui la norma è ambigua sono state prese e **tracciate**. Cambiano gli score, quindi i risultati di questa versione non sono confrontabili con quelli della 0.3.0 senza rivalutare gli indicatori interessati:

- **Valutazioni:** solo Sì, No e Non valutato; «Parziale» non è nella norma ed è stato tolto (nei file salvati diventa «Non valutato», con un avviso)
- **Fascia 2:** non si applicano più c2, g5 e oc5, che non sono tra gli indicatori necessari
- **ge4 e ge5:** punti proporzionali al tasso raggiunto, non più «Sì» solo al 100%
- **Calcolatori:** la tendenza anno su anno (oc2, oc4–oc7, r1) cambia l'esito e usa il valore dell'anno precedente, precompilato dallo storico; g5 accetta la quota di legge applicabile (soglia: la maggiore tra quella e 1/3), con un esempio normativo da verificare sul testo vigente
- **Scelte interpretative** (C2, C4, C5, C6, C7, C8) **non verificate con UNI**: sono in `docs/conformita-norma.md`, nel catalogo e in una sezione «Scelte interpretative» del rapporto, per le sole fasce a cui si applicano
- **Compatibilità dei file:** i file della 0.3.0 si aprono senza modifiche; le annualità dello storico acquistano i dati dei calcolatori (chiave opzionale `calc_data`)

### Modificato (C6 risolta: quota di legge facoltativa nel calcolatore di g5)

- Il calcolatore di g5 ha un campo **facoltativo «quota prevista dalla normativa applicabile (%)»**: la soglia «Sì» è la **maggiore tra 1/3 e la quota indicata** (la quota di legge non abbassa mai l'1/3). Lo strumento non codifica le norme: la quota la indica chi compila. Il campo ha un **esempio reale con riferimento normativo** (società quotate: due quinti, art. 147-ter c. 1-ter e art. 148 c. 1-bis D.Lgs. 58/1998 come modificati da L. 160/2019 art. 1 c. 302-304; consiglio di 15 componenti: 1/3 = 5 persone, due quinti = 6; avvertenza sul D.Lgs. 47/2026, in vigore dal 29 aprile 2026, da verificare). L'esito e il rapporto riportano la soglia applicata. La lettura è tracciata come scelta C6
- Logica: input `facoltativo` (si può omettere), `valutazione.soglia_da_input`, `soglia_effettiva`/`sogliaEffettiva`, `descriviSoglia`; golden di g5 con e senza quota di legge
- **Tutte le decisioni C1–C8 sono prese:** tolte le bozze delle issue (`issues/`), lo script `crea_issue_conformita.sh` e il suo test; il quadro resta in `docs/conformita-norma.md`

### Modificato (C5 risolta: «pari» letto come «uguale o superiore»)

- Decisione del referente del progetto, con una lettura dello strumento non verificata con UNI: per r2 e r3 «pari» vale come **«uguale o superiore»** (un tasso più alto per le donne non è uno svantaggio) e il confronto usa i **totali**, non i singoli livelli funzionali. Il calcolo non cambia; la scelta è ora tracciata in `docs/conformita-norma.md`, in `SCELTE_INTERPRETATIVE` (C5, per le fasce 3 e 4, quindi nel rapporto) e nelle note dei calcolatori. Un calcolatore per livello resta possibile in futuro. Tolta la bozza dell'issue C5 (resta la C6)

### Modificato (C4 risolta: tendenza anno su anno con lo storico)

- **La tendenza ora cambia l'esito.** Per oc2, oc4, oc5, oc6, oc7 (crescita «fino alla parità») e r1 (differenza decrescente) il calcolatore dà «Sì» solo se la soglia **e** la tendenza sono rispettate; la nota di ciascuno non dice più «verifica solo la soglia». Il valore dell'anno precedente è un input **richiesto** del calcolatore e viene **precompilato dallo storico**; senza di esso il calcolatore non dà esito e la valutazione si sceglie a mano (primo anno di rendicontazione)
- **Storico:** ogni annualità salvata conserva anche i dati dei calcolatori (`calc_data`, chiave opzionale: i file precedenti restano validi) e «Carica» li ripristina. La voce dell'anno − 1 fornisce il valore: `valorePrecedenteDaStorico` (precisione piena, niente arrotondamenti); cambiando anno gli input «anno precedente» si azzerano e si ricavano di nuovo
- **Letture dello strumento, non verificate con UNI** (tracciate in `docs/conformita-norma.md`, `SCELTE_INTERPRETATIVE` e nel rapporto, ora anche per le fasce 1 e 2 e 3 e 4): si confronta la **percentuale propria** (non lo scarto dalla media di settore, che cambia ogni anno); la crescita è **stretta**, salvo **parità (50%)** già raggiunta; per r1 la differenza deve diminuire, salvo che sia già nulla; la tendenza è verificata solo per questi sei indicatori, anche se nella cella di r1 compare «come per ogni indicatore»
- Logica: `valore_tendenza`, `valuta_tendenza` (Python) e `valoreTendenza`, `valutaTendenza`, `descriviTendenza`, `valorePrecedenteDaStorico` (JavaScript), con nuove fixture golden (`calcolatori_tendenza_golden.json`, generata da `scripts/export_golden_calcolatori_tendenza.py`); i golden storici sono invariati. L'esito del calcolatore mostra la tendenza e dice quando «la soglia è raggiunta, ma la tendenza non è rispettata»; il rapporto riporta la riga «Tendenza»
- Tolta la bozza dell'issue C4 (restano C5 e C6)

### Modificato (C8 risolta: punti proporzionali per ge4 e ge5, scelta tracciata)

- **ge4 e ge5 non sono più «Sì» solo al 100%.** Il Prospetto 8 (§5.7, p. 28) dice che si considerano «progressivamente raggiunti» avvicinandosi al 100%, mentre il §5.1 parla di raggiungimento «o meno» e nessuna formula è data. **Scelta interpretativa** del referente del progetto (non verificata con UNI): i punti sono **proporzionali al tasso raggiunto**, limitato a 0–100% (90% = 90% dei punti). Nuovo campo `punteggio: "proporzionale"` sui due indicatori; in `percentuale` sta il tasso, e la valutazione ne deriva («Sì» al 100%, altrimenti «No»); senza tasso valgono «Sì» = 100% e «No» = 0. Per gli altri indicatori `percentuale` non incide sul punteggio. Python (`quota_raggiunta`, `tasso_valido`) e JavaScript restano allineati dalle fixture golden, ora con scenari sui tassi
- **Tracciamento dell'ambiguità e della scelta:** `docs/conformita-norma.md` (C8 con i due riferimenti e le alternative scartate), `interpretazione` su ge4 e ge5, nota dei calcolatori, nuovo elenco `SCELTE_INTERPRETATIVE` (C2, C7, C8) nel catalogo e nel JSON, e sezione **«Scelte interpretative»** nel rapporto, limitata alle fasce a cui ciascuna si applica
- Interfaccia: campo «Tasso raggiunto (%)» con i punti calcolati sotto la valutazione di ge4 e ge5 (il calcolatore lo compila); il rapporto mostra «90% dei punti (9.0 su 10)»; il confronto tra anni confronta la quota di punti. Corretto durante i test un caso in cui il campo del tasso non si riallineava cambiando la valutazione
- Tolta la bozza dell'issue C8 (restano C4, C5 e C6)

### Modificato (C7 risolta: score d'area sugli indicatori applicabili)

- Decisione del referente del progetto: lo score di un'area si calcola sui soli indicatori applicabili alla fascia (punti ottenuti / punti applicabili), come già faceva lo strumento. Con la divisione per i 100 punti dell'area chi raggiunge tutti gli indicatori necessari non arriverebbe al 60% (35,25% in fascia 1, 50,5% in fascia 2). Nessuna modifica al calcolo: documentazione (`docs/conformita-norma.md`, `docs/logica-calcolo.md`), due test che ripetono il calcolo e tolta la bozza dell'issue C7 (restano C4, C5, C6 e C8; la dashboard dichiara su quali indicatori si calcola il punteggio d'area)

### Modificato (C2 risolta: «necessario» vale come obbligo di rendicontare)

- Decisione del referente del progetto: le frasi che chiudono i Prospetti 3–8 («è considerato necessario il raggiungimento…») fissano **che cosa va rendicontato** per ciascuna scala dimensionale; l'**unico criterio di raggiungimento resta il 60%** sullo score complessivo e nessun indicatore blocca da solo la certificazione. È il comportamento già in uso: non cambia il calcolo, solo `docs/conformita-norma.md` (C2 risolta), il commento in `kpi_catalog.py` e le bozze delle issue (tolta la C2, restano C4–C8; epic, script e test aggiornati)
- Nelle bozze delle issue sostituite due citazioni lunghe della norma con una sintesi

### Modificato (catalogo riscritto sulla norma)

- **Catalogo (`kpi_catalog.py`) riscritto sui Prospetti 3–8 della UNI/PdR 125:2022.** Ogni indicatore riporta numero, punti, tipologia, modalità di misurazione, fonte dei dati ed eventuale nota del prospetto; ogni area, paragrafo, prospetto e nome ufficiale. I testi sono sintesi con parole nostre, senza i dettagli che non stavano nella norma (ad esempio «ultimo anno» in c3 o «almeno un'indagine strutturata» in c6)
- **Fasce ricavate dai dati della norma:** nel catalogo si scrivono solo `necessarioFasce` e `soloFasce`; `fasceRichieste` e `KPI_DA_RENDICONTARE_PER_FASCIA` ne derivano. **Corretta la fascia 2:** non applica più **c2, g5 e oc5**, che non sono tra gli indicatori necessari; il massimo punti dell'area in fascia 2 è la somma dei necessari (50 in Cultura, Governance e Crescita). Cambiano quindi gli score di chi è in fascia 2 (C1 risolta)
- Interfaccia: sotto «Che cosa significa» compaiono «Come si misura» (per i quantitativi), la nota del prospetto e la fonte dei dati quando non è interna; nel calcolatore r1 le etichette seguono la norma e la nota ricorda di escludere straordinari, indennità e rimborsi
- Test: `tests/test_conformita_norma.py` confronta anche numero, fonte, paragrafo, nome ufficiale e massimo punti per fascia (nessuno scostamento noto); tolta la bozza dell'issue C1 (restano C2 e C4–C8)

### Modificato (conformità alla norma: tolto «Parziale»)

- **«Parziale» non esiste più.** La UNI/PdR 125:2022 misura gli indicatori come raggiunti o non raggiunti (presenza / non presenza per i qualitativi, soglia per i quantitativi): le valutazioni ammesse sono ora **Sì, No e Non valutato**. Lo score non conteggia più «metà dei punti» e il parametro `FATTORE_PARZIALE` (`fattoreParziale` nel catalogo JSON) è stato eliminato, in Python e JavaScript
- **Calcolatori:** tolte le soglie «Parziale» che erano una convenzione dello strumento (oc1 e oc3 da +5 punti, oc5 da 30%, r1 sotto il 15%, ge4 e ge5 da 80%); ora assegnano solo «Sì» o «No». Una `soglia_parziale` eventualmente presente in una configurazione è ignorata. Le note sotto i calcolatori riportano il criterio della norma
- **File precedenti:** un «Parziale» in un file salvato (e nelle annualità dello storico) torna **«Non valutato»**, con note e percentuale conservate e un avviso (per lo storico con l'anno) che chiede di rivalutare l'indicatore con Sì o No. Corretto anche il controllo dell'anno duplicato nello storico, che veniva saltato per le voci con avvisi
- Interfaccia: testo di aiuto sulle valutazioni, colori del grafico e confronto tra anni (ordine No < Sì) aggiornati
- `docs/conformita-norma.md`: C3 risolta; nuova decisione aperta **C8** (ge4 e ge5 «progressivamente raggiunti») con bozza in `issues/conformita-norma/C8.md`; la bozza C3 è stata tolta dalle issue da creare (restano C1, C2 e C4–C8)
- Test: golden di calcolatori e scoring rigenerati; aggiornati i test Python, JavaScript ed end-to-end e la documentazione (`docs/logica-calcolo.md`, `docs/architettura.md`, README, lista di controllo di accessibilità, dati di prova)

### Aggiunto (issue per l'allineamento alla norma)

- Bozze delle issue **C1, C2 e C4–C8** (la C3 è risolta) e dell'epic di tracciamento in `issues/conformita-norma/` (contesto nella norma, comportamento attuale, impatto calcolato dal catalogo, opzioni, proposta e criteri di accettazione) e script `scripts/crea_issue_conformita.sh` per crearle con la GitHub CLI; test di coerenza

### Aggiunto (benchmark ATECO e verifica sulla norma, issue #19)

- **Settore ATECO** nei dati dell'organizzazione (Prospetto 2, 12 settori; campo `azienda.ateco` nel file, compatibile con i file precedenti): precompila la «media di settore» delle donne dirigenti nei calcolatori di **oc4, oc6 e oc7** con il valore di esempio del Prospetto B.1 (anno 2017), modificabile e riportato nel rapporto. oc2 non si precompila (il B.1 ha un'altra misura); i settori «N.A.» (A, O) non hanno valore
- Note sotto tutti i 13 calcolatori: criterio della norma e la condizione di crescita anno su anno che i calcolatori non verificano; g5 avverte dei requisiti normativi diversi
- `docs/conformita-norma.md`: verifica del catalogo sulla UNI/PdR 125:2022 e decisioni aperte (C1–C8); `tests/test_conformita_norma.py` (dati della norma trascritti in `tests/fixtures/`, scostamenti noti elencati esplicitamente) e `tests/test_ateco.py`
- `trova_ateco()` / `benchmark_ateco()` in Python e `trovaAteco()` / `benchmarkAteco()` in JavaScript

### Modificato (rapporto stampabile)

- La tabella del rapporto ha **due colonne** (Indicatore, Valutazione): le colonne «Valore» e «Note», quasi sempre vuote, sono state tolte. Sotto l'indicatore compaiono, **solo quando esistono**, una riga «Calcolo» (dati inseriti nel calcolatore, risultato e, se diversa da quella calcolata, «valutazione scelta a mano»), una riga «Valore indicato» (file importati da Streamlit con un valore ma senza calcolo) e una riga «Note / evidenze»
- `descriviCalcolo()` in `static/js/calcolatori.js`, con test

### Aggiunto (calcolatori mancanti, issue #15)

- Calcolatori per **g5, oc2, oc4, oc6, oc7, r2 e r3**: ora tutti i 13 indicatori quantitativi hanno il calcolatore. Le formule e le soglie vengono dalle descrizioni del catalogo (g5: almeno 1/3 del genere meno rappresentato; oc2, oc4, oc6, oc7: almeno +10 punti percentuali rispetto alla media di settore; r2, r3: parità tra uomini e donne)
- Dove il catalogo dà **una sola soglia** il calcolatore assegna «Sì» o «No» (dichiarato sotto il calcolatore)
- Nuovi tipi di formula (`quota_minoritaria`, `percentuale_meno_riferimento`, `differenza_di_percentuali`) e di confronto (`minore_uguale`), con tolleranza di 1e-9 sulle soglie (3 su 9 = esattamente 1/3), in Python e JavaScript
- `risultato` e `nota` facoltativi nella configurazione dei calcolatori: etichetta del valore calcolato e avvertenza mostrata nell'interfaccia
- Test: casi calcolati a mano, 398 casi di riferimento condivisi tra Python e JavaScript (`tests/fixtures/calcolatori_nuovi_golden.json`, `scripts/export_golden_calcolatori_nuovi.py`) e prove end-to-end per ogni indicatore in ogni fascia
- Corretto: dopo il calcolo con un calcolatore l'elenco delle aree e il conteggio «N di M indicatori compilati» non si aggiornavano (valeva anche per i calcolatori già esistenti)
- Da verificare sul testo della norma: l'interpretazione di r2 e r3 (parità raggiunta se il tasso delle donne è uguale o superiore) e il confronto su totali invece che «per livello»

### Aggiunto

- `docs/verifica-accessibilita.md`: lista di controllo per la verifica manuale di accessibilità (57 righe su tastiera, lettori di schermo, visione, telefono, stampa e linguaggio, con riferimenti WCAG 2.1), difetti già noti, registro delle sessioni e passi per la dichiarazione di accessibilità AgID; `docs/verifica-accessibilita-esempio.json` come dati di prova da importare; test di coerenza

### Corretto (accessibilità, difetti N1–N8 della lista di controllo)

- Dopo il cambio di scheda il **focus va al titolo della vista** (prima finiva su `body`) e nelle altre azioni resta sul controllo che l'aveva; tolto `aria-live` da `<main>`; titolo della pagina diverso per ogni vista; link «Salta al contenuto»
- Campi dell'organizzazione con nome accessibile pulito (il pulsante (i) non è più dentro l'etichetta) e pulsanti (i) con nomi distinti; card della fascia navigabili con le frecce
- **«Apri un file salvato» ora è raggiungibile da tastiera** (il campo file era nascosto con `hidden`)
- Aggiunto il footer con l'avviso sulla dichiarazione di accessibilità e un link provvisorio di segnalazione
- Test: `tests/e2e/test_correzioni_accessibilita.py`

## [0.3.0] - 2026-11-28

### Rimosso

- L'app Streamlit (`streamlit_app.py`, `src/ui/`, test di interfaccia) e le dipendenze `streamlit`, `plotly`, `pandas` e `numpy`: la parità di funzioni è in `docs/dismissione-streamlit.md` e l'ultima versione con Streamlit resta nel tag `streamlit-ultima-versione`. `requirements.txt` non ha più dipendenze di runtime; gli strumenti di test sono in `requirements-dev.txt` (e in `environment.yml`)

### Aggiunto

- La nota sugli indicatori equivalenti (oc1/oc2, oc3/oc4) è presente anche nel frontend (`static/js/catalogo.js`), con test su fixture condivise con il Python: sarebbe altrimenti sparita insieme a Streamlit

### Modificato

- README, documentazione di architettura e `publiccode.yml` (demo pubblica su GitHub Pages, versione 0.3.0); la CI installa `requirements-dev.txt`

### Aggiunto (parità con Streamlit nella pagina «Il tuo punteggio»)

- Tabella dei punteggi per area con barre, indicatori compilati e contributo; grafico radar in SVG con assi numerati e descrizione testuale; distribuzione delle valutazioni (barra segmentata con elenco e percentuali); elenco degli indicatori da rendicontare non ancora compilati con pulsante «Compila» che apre l'area corrispondente
- `static/js/grafici.js` (`puntiRadar`, `distribuzioneValutazioni`) con test

### Modificato (compilazione a settori, issue #18)

- La pagina «Compila gli indicatori» mostra **un'area per volta**: elenco delle aree a sinistra sugli schermi larghi e in alto (due colonne) sul telefono, con stato per area («3 di 7 compilati», spunta quando è completa), indicatore «Area N di M · X di Y indicatori compilati» e pulsanti «Area precedente / successiva» (l'ultima porta a «Il tuo punteggio»); al cambio area il focus passa al titolo, annunciato dai lettori di schermo
- La **descrizione estesa** di ogni indicatore è sempre visibile, accanto a valutazione e note (una sotto l'altra su telefono)
- Le schede principali vanno a capo invece di scorrere (prima le ultime due erano nascoste anche a 1180 px); icona dell'ultima area a contorno come le altre
- Test: navigazione tra aree e focus, stato per area, descrizione visibile accanto alle note, posizione dell'elenco su schermo largo e stretto, percorso fino al punteggio

### Modificato (leggibilità e linguaggio del frontend, Linee guida AgID)

- Testo base a 18 px e nessun testo sotto i 14 px; interfaccia in italiano con «indicatori» al posto di «KPI» («KPI» solo come «(KPI)» alla prima occorrenza); schede più esplicative (Dati dell'organizzazione, Compila gli indicatori, Il tuo punteggio, Confronto tra anni, Rapporto stampabile, Salva e riprendi); «Non valutato» al posto di «N/V»; «punteggio» al posto di «score»
- Icone SVG di Bootstrap Italia al posto delle emoji (campo `iconaSvg` per ogni area nel catalogo); frecce di variazione e spunta di selezione non affidate solo al colore
- Icone (i) accanto ai campi dell'organizzazione, alla fascia, alla valutazione e alle note: pulsanti con `aria-expanded`, apribili da tastiera
- Card della fascia con bordo visibile e selezione con spunta
- Test: dimensione minima del testo, assenza di parole inglesi nelle viste, nessuna emoji, icone presenti nello sprite, aiuto (i) da tastiera

### Aggiunto (ambiente conda)

- `environment.yml` (conda-forge): dipendenze dell'app e strumenti di test, alternativa a pip utile dietro proxy. Verificato con micromamba: l'ambiente si risolve e i test (esclusi gli end-to-end) passano con le versioni conda-forge
- `tests/test_environment.py`: `requirements.txt` ed `environment.yml` devono dichiarare le stesse dipendenze e le stesse versioni minime
- Nota: su conda-forge `playwright` è il pacchetto Node; i binding Python si chiamano `playwright-python`

### Aggiunto (test end-to-end e accessibilità, issue #25 e #27)

- `tests/e2e/`: flusso completo, calcolatore, persistenza tra sessioni, stato salvato corrotto, export/import con file validi e non validi, navigazione da tastiera, assenza di scorrimento orizzontale a 360/390/768/1280 px (Chromium, Playwright)
- Scansione automatica **WCAG 2.1 AA con axe-core 4.14.0** su tutte le viste (incluso nel repository, solo per i test)
- La CI installa Chromium ed esegue i test e2e; con `E2E_OBBLIGATORI=1` la mancanza del browser è un errore, non uno skip

### Corretto

- Contrasto dell'intestazione (2,55:1, sotto il minimo di 4,5:1): testo bianco sul blu

### Aggiunto (deploy su GitHub Pages, issue #20)

- Workflow `.github/workflows/ci.yml`: test Python e JavaScript, controllo del catalogo JSON e, solo da `main`, pubblicazione di `index.html` e `static/` su GitHub Pages
- Test sulle risorse del frontend (`tests/test_frontend_assets.py`): font, file referenziati dall'HTML, percorsi relativi, workflow

### Corretto

- I font Titillium Web erano nel repository ma non collegati: Bootstrap Italia non dichiara gli `@font-face`, ora sono in `frontend/static/css/app.css` e il sito usa il font senza CDN

### Aggiunto (report e confronto tra anni nel frontend, issue #24)

- Pagina **Report** stampabile (A4, stili di stampa dedicati): intestazione, score globale, tabella dei KPI per area con valutazione, valore e note; "Stampa / salva PDF"
- Campo **Note** per ogni KPI nella Compilazione (incluso nel report e nell'export)
- Pagina **Confronto**: salvataggio dell'anno nello storico, score a confronto con un anno di riferimento, andamento, tabella per area e per KPI (⬆️ ⬇️ ➡️), caricamento ed eliminazione di annualità
- Lo storico è salvato nel browser e nell'export come chiave opzionale `storico` (ignorata da Streamlit, i cui file si importano ancora); l'import scarta voci non valide o con anno duplicato, con avviso
- `static/js/confronto.js` (`confrontaAnni`, `variazioneKpi`) con test e riga in `docs/logica-calcolo.md`

### Aggiunto (calcolatori nel frontend, issue #15)

- Calcolatore nella pagina Compilazione per i KPI quantitativi che ne hanno uno nel catalogo (oc1, oc3, oc5, r1, ge4, ge5): inserisce gli input, calcola con `calcolaKpi`, imposta valutazione e valore percentuale
- Gli input dei calcolatori vengono salvati nel browser e nell'export (`calc_data`, come in Streamlit); all'import vengono filtrati (calcolatori noti, solo valori numerici) e coperti da test

### Aggiunto (frontend statico, prima versione, issue #24)

- `frontend/index.html` e `static/js/app.js`: pagine Organizzazione (fascia con card), Compilazione KPI per area, Dashboard (score globale, soglia, barre per area, stampa) e Salva/carica; dati nel `localStorage`
- `static/js/stato.js`: export compatibile con il JSON versione 2.0 di Streamlit e **validazione dell'import** (fascia, id e valori dei KPI)
- Bootstrap Italia 2.18.3 incluso in `frontend/static/vendor/` (CSS, icone, font), senza dipendere da CDN
- Non ancora presenti: calcolatori dei KPI quantitativi, report dedicato, storico e confronto

### Aggiunto (documentazione della logica e note sui KPI equivalenti, issue #21 e #14)

- `docs/logica-calcolo.md`: input/output di ogni funzione critica, perimetro della logica "pura", stato della validazione, tre diagrammi di flusso (Mermaid), esempio numerico e tabella di equivalenza Python ↔ JavaScript
- `src/logic/catalogo.py` (`trova_kpi`, `formatta_fasce`, `nota_equivalente`) e campo `equivalente` sui KPI oc1–oc4: l'interfaccia mostra accanto al badge una nota sulle fasce di applicabilità e sull'indicatore equivalente
- Test: purezza di `src/data` e `src/logic` (niente UI, rete, database, file system), copertura della documentazione (ogni funzione pubblica Python e ogni export JavaScript deve essere documentata), nota visibile nell'interfaccia, coppie di KPI ricavate dai dati

### Aggiunto (logica di scoring in JavaScript, issue #22)

- `frontend/static/js/scoring.js` e `calcolatori.js`: porting dei moduli Python `scoring.py` e `calcolatori.py` (funzioni pure che ricevono il catalogo JSON, nessun accesso al DOM)
- Test JavaScript con il runner integrato di Node (`cd frontend && node --test`), eseguiti contro fixture condivise con il Python: `tests/fixtures/calcolatori_golden.json` e `tests/fixtures/scoring_golden.json` (124 scenari su 4 fasce, generati da `scripts/export_golden_scoring.py`)
- `tests/test_scoring_golden.py`: il Python rispetta le stesse fixture

### Modificato (calcolatori)

- `calcola_kpi()` restituisce `None` anche in caso di divisione per zero (prima sollevava `ZeroDivisionError`), come la versione JavaScript

### Aggiunto (esportazione catalogo, issue #23)

- `scripts/export_catalog.py` genera `frontend/static/data/kpi-catalog.json` (aree, KPI, cluster, KPI da rendicontare, calcolatori, parametri di scoring); con `--check` verifica che il file sia aggiornato
- `src/data/export_catalog.py`: costruzione del dizionario JSON, senza dipendenze da Streamlit
- Test `tests/test_export_catalog.py`: falliscono se `kpi_catalog.py` cambia senza rigenerare il JSON

### Modificato

- Parametri di scoring centralizzati in `kpi_catalog.py` (`SOGLIA_CERTIFICAZIONE`, `FATTORE_PARZIALE`, `VALUTAZIONI`, `FASCE_CON_KPI_DA_RENDICONTARE`): la soglia del 60% era scritta a mano in quattro file della UI

- Calcolatori KPI (`CALCOLATORI_KPI`) resi **dichiarativi**: formule e soglie sono dati (serializzabili in JSON) invece di funzioni lambda; l'interpretazione è nel nuovo modulo puro `src/logic/calcolatori.py` (prerequisito per #22 e #23)
- `src/logic/scoring.py` non importa più Streamlit; rimossa la doppia definizione di `init_calculator_state` e la funzione `update_kpi_from_calculator`, ora sostituite da `calcola_kpi()` e dalla callback `applica_calcolatore` in `src/ui/compilazione.py` (issue #21)
- Commento inline sulle coppie KPI mutuamente esclusive oc1/oc2 e oc3/oc4 (issue #14)

### Corretto

- Il pulsante "Calcola e imposta valutazione" sollevava `StreamlitAPIException` (modifica di un widget già istanziato): ora usa una callback `on_click`
- README: comando di avvio su Windows puntava a `src/app.py` anziché a `streamlit_app.py`

### Aggiunto

- Test di equivalenza dei calcolatori con fixture generate dalle funzioni originali (`tests/fixtures/calcolatori_golden.json`), test di serializzabilità JSON, di separazione dei livelli e di integrazione UI (`AppTest`)
- `.gitignore`

### Rimosso

- `issues/epic-migrazione-bootstrap-italia-github-pages.md`: bozza generica con riferimenti a issue inesistenti; l'epic di riferimento è la #20 su GitHub

### In corso
- Migrazione dell'interfaccia da Streamlit a Bootstrap Italia (Design System .italia)
- Calcolatore inline per i KPI quantitativi
- Precompilazione dei benchmark ATECO da Appendice B della norma

---

## [0.2.0] - 2026-04-18

### Aggiunto
- Sezione `⚠️ Limiti e avvertenze` nel README con riferimento agli organismi
  di certificazione accreditati Accredia (issue #5)
- Struttura del repository reorganizzata: cartelle `src/`, `docs/`, `tests/`
  in conformità alle Linee Guida AGID su acquisizione e riuso (issue #13)

### Modificato
- Logica dei KPI "necessari": rinominato `KPI_OBBLIGATORI_PER_FASCIA` in
  `KPI_DA_RENDICONTARE_PER_FASCIA`; il termine "necessario" nella norma
  indica obbligo di rendicontazione, non di esito positivo (issue #2)
- `is_kpi_obbligatorio()` rinominata `is_kpi_da_rendicontare()`: per fascia
  3-4 restituisce ora `False` — nessun KPI individuale è bloccante per la
  certificazione, che dipende solo dallo score globale ≥ 60% (issue #1)
- `calcola_obbligatori_mancanti()` rinominata `calcola_kpi_non_compilati()`:
  segnala i KPI non ancora compilati (N/V) per fascia 1-2, non quelli con
  risposta negativa (issue #2, #3)
- Il messaggio "bloccanti per la certificazione" sostituito con un avviso
  informativo che spiega la logica dello score globale (issue #4)
- Aggiunti commenti normativi inline al dizionario `KPI_DA_RENDICONTARE_PER_FASCIA`
  con riferimento ai Prospetti 3-8 della norma (issue #3)
- Valore iniziale dei KPI impostato a `"N/V"` (invece di `None`) per coerenza
  con le opzioni del selectbox e corretto funzionamento del calcolo score
- Gestione dello stato Streamlit (`st.session_state`) per i widget di
  compilazione KPI riscritta per eliminare il disallineamento tra key dei
  widget e `kpi_values`

### Corretto
- Bug: il calcolo dello score assegnava punti errati a causa del conflitto
  tra il parametro `index=` del selectbox e la key in `st.session_state`
- Bug: `is_kpi_obbligatorio()` con `fascia >= 3: return True` causava la
  segnalazione di tutti i KPI di fascia 3-4 come "bloccanti" anche con
  score ≥ 60% (issue #1)

---

## [0.1.0] - 2026-03-27

### Aggiunto
- Prima versione funzionante dell'applicazione Streamlit
- Compilazione guidata dei KPI per le 6 aree UNI/PdR 125:2022
- Supporto alle 4 fasce dimensionali (micro, piccola, media, grande)
- Calcolo dello score globale ponderato con soglia di certificazione al 60%
- Dashboard con radar chart e bar chart per area (Plotly)
- Confronto storico tra annualità
- Export/import dati in JSON
- Report stampabile in PDF via browser
- `publiccode.yml` per il catalogo Developers Italia
- Licenza EUPL-1.2

[Non rilasciato]: https://github.com/jobonaf/uni-pdr-125-kpi/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/jobonaf/uni-pdr-125-kpi/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/jobonaf/uni-pdr-125-kpi/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/jobonaf/uni-pdr-125-kpi/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/jobonaf/uni-pdr-125-kpi/releases/tag/v0.1.0