# Verifica manuale di accessibilità

Lista di controllo per la verifica **manuale** dell'applicazione, in vista della dichiarazione di accessibilità (issue #12).
I test automatici (axe-core, WCAG 2.1 A/AA) coprono solo una parte dei requisiti: qui si verifica ciò che richiede una persona,
una tastiera e un lettore di schermo. Riferimento: WCAG 2.1 livello AA, su cui si basa la norma UNI CEI EN 301 549 richiamata dalle
Linee guida AgID sull'accessibilità degli strumenti informatici.

**Come si usa.** Una sessione di verifica per ogni versione pubblicata: compilare il registro in fondo, segnare ogni riga con
✔ (conforme), ✖ (non conforme) o n.a., e aprire per ogni ✖ una issue con l'etichetta `accessibilità` citando l'ID della riga.

## 1. Già coperto dai test automatici (non va rifatto a mano)

Scansione axe-core su tutte le viste (contrasto, nomi e ruoli ARIA, struttura), testo ≥ 14 px e base 18 px, nessuno scorrimento
orizzontale a 360, 390, 768 e 1280 px, navigazione da tastiera tra schede, fasce e valutazioni, apertura da tastiera delle icone (i),
assenza di parole inglesi e di codici interni nei testi. Vedi `tests/e2e/`.

## 2. Difetti trovati prima della prima sessione (corretti: da riverificare)

Misurati il 28/11/2026 con Chromium e poi corretti. I test `tests/e2e/test_correzioni_accessibilita.py` impediscono che tornino, ma
**non sostituiscono la prova con un lettore di schermo**: le righe collegate vanno comunque verificate.

| ID | Difetto osservato | WCAG | Stato | Righe collegate |
|---|---|---|---|---|
| N1 | Dopo Invio su una scheda il focus finiva su `body` (la scheda veniva ricreata); lo stesso accadeva dopo molte azioni nella pagina | 2.4.3 | Corretto: il focus va al titolo della vista; nelle altre azioni resta sul controllo | A2, B3 |
| N2 | `<main>` aveva `aria-live="polite"`: a ogni cambio di vista poteva essere riletta l'intera pagina | 4.1.3 | Corretto: tolto; si annuncia il titolo su cui va il focus | B3, B4 |
| N3 | Il nome accessibile dei campi includeva il pulsante (i): «NomeMostra o nascondi la spiegazione» | 4.1.2, 2.5.3 | Corretto: il pulsante sta accanto all'etichetta, non dentro | C1, C3 |
| N4 | Le card della fascia avevano `role="radio"` ma le frecce non spostavano la scelta | 4.1.2, 2.1.1 | Corretto: frecce (con ritorno al primo/ultimo) e un solo elemento nell'ordine di `Tab` | A4, C4 |
| N5 | Il titolo della pagina era lo stesso in tutte le viste | 2.4.2 | Corretto: «Vista — Strumento di autovalutazione UNI/PdR 125:2022» | B2 |
| N6 | Nessun link «Salta al contenuto» | 2.4.1 | Corretto: primo elemento raggiungibile con `Tab` | A3, B2 |
| N7 | Tutti i pulsanti (i) avevano lo stesso nome | 2.4.6, 4.1.2 | Corretto: «Spiegazione: Nome», «Spiegazione: valutazione di «…»» | C3 |
| N8 | «Apri un file salvato» usava un campo `hidden`: **non raggiungibile da tastiera** | 2.1.1 | Corretto: campo nascosto alla vista ma focalizzabile, con il focus visibile sul pulsante | A1, C6 |

## 3. Preparazione

**Ambienti** (almeno i primi tre; JAWS è facoltativo ma molto diffuso nella PA):

| Ambiente | Lettore di schermo | Browser |
|---|---|---|
| Windows | NVDA | Firefox e Chrome |
| macOS | VoiceOver (`Cmd+F5`) | Safari |
| iPhone/iPad | VoiceOver | Safari |
| Android | TalkBack | Chrome |

**Dati di prova.** Aprire il sito, andare in *Salva e riprendi*, scegliere «Apri un file salvato» e caricare
[`verifica-accessibilita-esempio.json`](verifica-accessibilita-esempio.json): fascia 3, 24 indicatori compilati con valutazioni miste,
una nota e un anno nello storico (2025). Così tutte le viste hanno dati e l'elenco «da compilare» non è vuoto.

**Strumenti utili.** Colour Contrast Analyser (contrasto), un segnalibro «text spacing» (1.4.12), il tema «contrasto elevato» di
Windows, DevTools per l'emulazione di schermi stretti.

## 4. Lista di controllo

### A. Solo tastiera (scollegare o non usare il mouse)

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| A1 | Con `Tab` si raggiungono, in ordine logico, schede, campi, pulsanti, elenco aree, valutazioni, calcolatori e note; nulla è raggiungibile solo col mouse | 2.1.1 | | |
| A2 | Invio/Spazio su una scheda cambia vista **e il focus resta in un punto sensato** (non torna a inizio pagina) | 2.4.3 | | |
| A3 | È possibile saltare la barra delle schede e andare al contenuto senza premere `Tab` sei volte | 2.4.1 | | |
| A4 | Le fasce si scelgono con le frecce (gruppo di opzioni) e con Spazio | 2.1.1 | | |
| A5 | L'indicatore del focus è sempre visibile, su ogni controllo e su ogni sfondo | 2.4.7 | | |
| A6 | Nessuna trappola del focus (si esce da elenco aree, riquadri di aiuto, calcolatore, caricamento file) | 2.1.2 | | |
| A7 | Cambiando area il focus passa al titolo dell'area; con «Compila» nell'elenco da compilare si arriva all'area giusta | 2.4.3 | | |
| A8 | Le icone (i) si aprono e si chiudono con Invio e il testo di aiuto è subito dopo il campo nell'ordine di lettura | 1.3.2 | | |
| A9 | Le tabelle larghe (che scorrono) sono raggiungibili e scorrevoli con la tastiera | 2.1.1 | | |
| A10 | Nessuna azione parte solo perché un controllo riceve il focus o cambia valore (salvo l'aggiornamento della valutazione, annunciato) | 3.2.1, 3.2.2 | | |

### B. Lettore di schermo: struttura e orientamento

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| B1 | La pagina è annunciata in italiano (pronuncia corretta dei testi) | 3.1.1 | | |
| B2 | Titolo della pagina, regioni (intestazione, navigazione «Sezioni», contenuto) e salto ai punti principali con le scorciatoie del lettore (titoli, regioni) | 2.4.1, 2.4.2 | | |
| B3 | Cambiando vista si capisce **dove si è finiti** (titolo annunciato, scheda attiva «pagina corrente») senza che venga riletta tutta la pagina | 4.1.3, 2.4.3 | | |
| B4 | Cambiando area di compilazione si sente il nome dell'area e «Area N di M» | 4.1.3 | | |
| B5 | I titoli seguono una gerarchia logica (h1 della vista, h2 delle sezioni) e leggendoli in sequenza si capisce il contenuto | 1.3.1, 2.4.6 | | |
| B6 | L'elenco delle aree dice per ciascuna «N di M compilati» e quale è l'area corrente | 1.3.1 | | |
| B7 | Gli avvisi (file caricato, errore di lettura, anno salvato, soglia raggiunta) vengono annunciati una volta sola | 4.1.3 | | |
| B8 | **Presentazione** (pagina iniziale): l'elenco numerato dei passi e l'elenco delle aree sono annunciati come elenchi; il link alla prassi dice che è un PDF e che si apre in una nuova scheda | 1.3.1, 2.4.4, 3.2.5 | | |

### C. Lettore di schermo: moduli e controlli

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| C1 | Ogni campo (nome, anno, settore ATECO, valutazione, note, input dei calcolatori) è annunciato con un nome chiaro, **senza testo estraneo** | 4.1.2, 3.3.2 | | |
| C2 | La valutazione è annunciata con il testo dell'indicatore e i valori «Sì, No, Non valutato» | 4.1.2 | | |
| C3 | Ogni icona (i) dice a quale campo si riferisce e se è aperta o chiusa | 4.1.2, 2.4.6 | | |
| C4 | Le card della fascia sono annunciate come gruppo («Fascia dimensionale»), con la scelta corrente e il numero di elementi | 4.1.2 | | |
| C5 | Il calcolatore: etichette degli input, esito («Valore calcolato: 10.0 → No») annunciato, messaggio se mancano dati | 3.3.1, 4.1.3 | | |
| C6 | «Apri un file salvato»: si capisce cosa fa, e l'esito (riuscito o errore con spiegazione) viene annunciato | 3.3.1, 3.3.3 | | |
| C7 | «Cancella tutti i dati» chiede conferma in modo comprensibile e annullabile | 3.3.4 | | |
| C8 | Ogni pulsante e link ha un nome che ne spiega lo scopo anche fuori contesto («Compila» nell'elenco dice cosa e dove?) | 2.4.4, 2.4.6 | | |

### D. Lettore di schermo: contenuti non testuali e dati

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| D1 | Il radar è annunciato con titolo e descrizione («1 Cultura e Strategia 65%; …») e la tabella ne è un'alternativa completa | 1.1.1 | | |
| D2 | La tabella dei punteggi si legge cella per cella con le intestazioni (Area, Punteggio, Compilati, Contributo); su telefono i dati sono sotto il nome dell'area | 1.3.1 | | |
| D3 | La barra di distribuzione non è letta due volte; l'elenco «Sì: 18 (58%)» basta | 1.1.1 | | |
| D4 | Le frecce del confronto sono annunciate «migliorato / peggiorato / invariato» | 1.1.1, 1.4.1 | | |
| D5 | Le icone decorative non vengono annunciate; quelle significative hanno un'alternativa | 1.1.1 | | |
| D6 | L'esito sulla soglia di certificazione è chiaro anche senza vedere i colori | 1.4.1 | | |

### E. Visione e adattamento

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| E1 | Zoom del browser al 200%: nessuna perdita di contenuto o funzioni | 1.4.4 | | |
| E2 | Zoom al 400% (equivale a 320 px di larghezza): contenuto in una sola colonna, senza scorrimento orizzontale della pagina | 1.4.10 | | |
| E3 | Spaziatura del testo aumentata (segnalibro «text spacing»): niente sovrapposizioni o testo tagliato | 1.4.12 | | |
| E4 | Contrasto elevato di Windows / colori forzati: bordi, selezione della fascia, barre e icone restano visibili | 1.4.11 | | |
| E5 | Contrasto di testi, bordi dei campi e indicatore del focus ≥ 4,5:1 (testo) e ≥ 3:1 (componenti) misurato con lo strumento | 1.4.3, 1.4.11 | | |
| E6 | Nessuna informazione affidata solo al colore (selezione, stato dell'area, distribuzione, esito) | 1.4.1 | | |
| E7 | Dimensione del testo del browser portata a «molto grande»: il layout regge | 1.4.4 | | |
| E8 | Lo schermo ruotato (verticale e orizzontale) funziona | 1.3.4 | | |

### F. Touch e telefono

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| F1 | I bersagli (schede, aree, (i), pulsanti, valutazioni) sono abbastanza grandi (almeno 24×24 px, meglio 44×44) e distanziati | 2.5.8 (WCAG 2.2) | | |
| F2 | Con VoiceOver/TalkBack si scorre l'intera pagina con scorrimento a sinistra/destra senza elementi saltati o doppi | 1.3.2 | | |
| F3 | Il pizzico per ingrandire funziona (la pagina non lo blocca) | 1.4.4 | | |
| F4 | Il campo numerico apre la tastiera numerica e si compila senza difficoltà | 3.3.2 | | |

### G. Stampa e file

| ID | Verifica e risultato atteso | WCAG | Esito | Note |
|---|---|---|---|---|
| G1 | «Rapporto stampabile» → stampa in PDF: titoli, tabelle e note restano leggibili; il PDF, aperto con un lettore di schermo, ha titoli e tabelle riconoscibili | 1.3.1 | | |
| G2 | Nel PDF non compaiono menu né pulsanti, e i colori non sono l'unico modo per capire i dati | 1.4.1 | | |
| G3 | Il file dei dati scaricato si può salvare e riaprire senza aiuto (nome del file chiaro) | 3.3.2 | | |
| G4 | Il nome proposto per il file dei dati e per il PDF è leggibile e senza spazi né caratteri speciali (`uni-pdr-125-organizzazione-anno-AAAAMMGGhhmmss`) | 3.3.2 | | |

### H. Linguaggio e comprensibilità (issue #8)

| ID | Verifica e risultato atteso | WCAG / AgID | Esito | Note |
|---|---|---|---|---|
| H1 | Le istruzioni e i messaggi si capiscono alla prima lettura, senza termini tecnici o inglesi | Linee guida AgID (linguaggio) | | |
| H2 | «ATECO», «fascia», «CCNL» e le altre sigle sono spiegate alla prima comparsa | 3.1.4 (AAA) buona pratica | | |
| H3 | Le descrizioni degli indicatori (testo della norma) sono comprensibili da chi compila; quelle che non lo sono vanno segnalate | 3.1.5 (AAA) buona pratica | | |
| H4 | I messaggi d'errore dicono cosa è successo e cosa fare | 3.3.1, 3.3.3 | | |

## 5. Registro della sessione

| Data | Verificatore | Versione (commit o tag) | Ambiente (sistema, lettore, browser) | Righe ✖ | Issue aperte |
|---|---|---|---|---|---|
| | | | | | |

## 6. Dopo la verifica: dichiarazione di accessibilità

Per una pubblica amministrazione la dichiarazione si redige e si pubblica **solo** con l'applicazione online di AgID
(<https://form.agid.gov.it>), sotto la responsabilità del Responsabile per la transizione al digitale (RTD), le cui credenziali di accesso arrivano
all'indirizzo email dell'RTD pubblicato su IndicePA. Riferimento: <https://www.agid.gov.it/it/design-servizi/accessibilita/dichiarazione-accessibilita>.

1. **Stato di conformità** — «conforme», «parzialmente conforme» o «non conforme», ricavato contando i punti di controllo soddisfatti della UNI CEI EN 301 549; AgID mette a disposizione il *Modello di autovalutazione* (allegato 2 alle Linee guida). Le righe ✖ di questa lista, con i test automatici, sono la base.
2. **Contenuti, sezioni e funzioni non accessibili**, se la conformità non è totale: elencare le righe ✖ rimaste aperte.
3. **Meccanismo di feedback** con recapiti: serve un canale reale (ad esempio un indirizzo email dell'ente, non un account GitHub) e va indicato nella dichiarazione. Se l'ente non risponde entro 30 giorni, chi ha segnalato può rivolgersi al Difensore civico per il digitale (la «procedura di attuazione»).
4. **Informazioni sull'applicazione e sull'amministrazione**, richieste dal modello.
5. **Pubblicazione**: al termine si riceve un link da esporre nel *footer* del sito con l'etichetta «Dichiarazione di accessibilità» (o «Accessibilità»). Il footer c'è già, con l'avviso «dichiarazione in preparazione» e un link provvisorio di segnalazione verso GitHub: dopo la pubblicazione va sostituito con il link alla dichiarazione, e il canale di segnalazione con un recapito dell'ente (chi non ha un account GitHub non può usarlo).
6. **Aggiornamento**: la dichiarazione va riesaminata e, se serve, aggiornata ogni anno entro il 23 settembre; gli obiettivi di accessibilità si pubblicano entro il 31 marzo.

**Da chiarire con l'RTD prima di tutto:** chi è l'ente titolare dell'applicazione e se ricade nell'obbligo. Oggi il sito è pubblicato su un
dominio personale (`jobonaf.github.io`): per una dichiarazione a nome dell'ente conviene decidere dove deve vivere (dominio istituzionale o
meno) e chi ne risponde.
