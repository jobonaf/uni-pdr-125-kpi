# src/data/kpi_catalog.py
# Dati strutturali: AREE, CLUSTER, KPI_DA_RENDICONTARE_PER_FASCIA, CALCOLATORI_KPI
# e parametri di scoring (SOGLIA_CERTIFICAZIONE, FATTORE_PARZIALE, VALUTAZIONI)

# =============================================================================
# DATI STRUTTURALI — UNI/PdR 125:2022
# =============================================================================

AREE = [
    {
        "id": "cultura",
        "nome": "Cultura e Strategia",
        "peso": 15,
        "colore": "#1a5f7a",
        "icona": "🧭",
        "iconaSvg": "it-flag",
        "descrizione": "Misura la coerenza dei valori, della visione e degli obiettivi di inclusione dell'organizzazione con le politiche dichiarate e i comportamenti concreti.",
        "kpi": [
            {
                "id": "c1", "punti": 20, "tipo": "qualitativo",
                "testo": "Piano strategico formalizzato e implementato",
                "descrizione": "L'organizzazione ha adottato un piano strategico formale che favorisce e sostiene lo sviluppo di un ambiente di lavoro inclusivo, con valori aziendali esplicitamente coerenti con una cultura della parità.",
                "fasceRichieste": [1, 2, 3, 4]
            },
            {
                "id": "c2", "punti": 10, "tipo": "qualitativo",
                "testo": "Procedure interne per espressione anonima di opinioni",
                "descrizione": "Esistono strumenti concreti che consentono a tutto il personale di esprimere opinioni e suggerimenti in modo anonimo.",
                "fasceRichieste": [2, 3, 4]
            },
            {
                "id": "c3", "punti": 20, "tipo": "qualitativo",
                "testo": "Comunicazione interna e sensibilizzazione sul linguaggio inclusivo",
                "descrizione": "Nell'ultimo anno sono state realizzate iniziative sistematiche di comunicazione interna che promuovono comportamenti e un linguaggio capace di garantire un ambiente di lavoro inclusivo.",
                "fasceRichieste": [2, 3, 4]
            },
            {
                "id": "c4", "punti": 10, "tipo": "qualitativo",
                "testo": "Politiche per rappresentanza di genere in eventi e panel",
                "descrizione": "Esistono policy esplicite che garantiscono la rappresentanza equa dei generi tra i relatori di eventi aziendali.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "c5", "punti": 10, "tipo": "qualitativo",
                "testo": "Formazione su genere, stereotipi e unconscious bias (ultimo biennio)",
                "descrizione": "Nell'ultimo biennio sono stati realizzati interventi formativi specifici su differenza di genere, stereotipi e bias inconsci.",
                "fasceRichieste": [2, 3, 4]
            },
            {
                "id": "c6", "punti": 20, "tipo": "qualitativo",
                "testo": "Survey sulla percezione delle pari opportunità (ultimo anno)",
                "descrizione": "Nell'ultimo anno è stata condotta almeno un'indagine strutturata per rilevare la percezione dei dipendenti sulle pari opportunità.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "c7", "punti": 10, "tipo": "qualitativo",
                "testo": "Promozione delle pari opportunità verso stakeholder esterni (ultimo biennio)",
                "descrizione": "Nell'ultimo biennio l'organizzazione ha realizzato iniziative verso l'esterno su temi di inclusione e parità.",
                "fasceRichieste": [3, 4]
            },
        ]
    },
    {
        "id": "governance",
        "nome": "Governance",
        "peso": 15,
        "colore": "#2d8a6e",
        "icona": "🏛️",
        "iconaSvg": "it-pa",
        "descrizione": "Verifica la presenza di presidi organizzativi formali, responsabilità assegnate e risorse allocate per la gestione delle tematiche di genere.",
        "kpi": [
            {
                "id": "g1", "punti": 25, "tipo": "qualitativo",
                "testo": "Presidio organizzativo dedicato all'inclusione e parità di genere",
                "descrizione": "Esiste nella struttura organizzativa un presidio specifico con mandato esplicito sulla gestione e il monitoraggio delle tematiche di inclusione e parità.",
                "fasceRichieste": [1, 2, 3, 4]
            },
            {
                "id": "g2", "punti": 25, "tipo": "qualitativo",
                "testo": "Processi per gestire episodi di non inclusività",
                "descrizione": "Sono definiti e operativi processi documentati per ricevere, istruire e risolvere segnalazioni di discriminazione.",
                "fasceRichieste": [2, 3, 4]
            },
            {
                "id": "g3", "punti": 15, "tipo": "qualitativo",
                "testo": "Budget dedicato alle iniziative di inclusione e parità",
                "descrizione": "È presente una voce di bilancio dedicata esplicitamente a iniziative per l'inclusione e la parità di genere.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "g4", "punti": 15, "tipo": "qualitativo",
                "testo": "Obiettivi di parità di genere inseriti nella valutazione del management",
                "descrizione": "I vertici e il management hanno obiettivi specifici e misurabili legati alla parità di genere inseriti nel sistema di valutazione della performance.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "g5", "punti": 20, "tipo": "quantitativo",
                "testo": "Quota del genere meno rappresentato nel CdA/organo di controllo ≥ 1/3",
                "descrizione": "Il genere meno rappresentato deve costituire almeno 1/3 della composizione complessiva del consiglio di amministrazione.",
                "fasceRichieste": [2, 3, 4],
                "soglia": "≥ 1/3 composizione CdA"
            },
        ]
    },
    {
        "id": "hr",
        "nome": "Processi HR",
        "peso": 10,
        "colore": "#5b7fa6",
        "icona": "👥",
        "iconaSvg": "it-user",
        "descrizione": "Valuta la neutralità rispetto al genere dei principali processi di gestione del personale lungo tutto il ciclo di vita lavorativo.",
        "kpi": [
            {
                "id": "h1", "punti": 25, "tipo": "qualitativo",
                "testo": "Processi HR neutrali rispetto al genere (selezione, contratto, on-boarding, valutazione)",
                "descrizione": "I processi chiave del ciclo HR sono documentati e prevedono esplicite misure anti-discriminatorie.",
                "fasceRichieste": [1, 2, 3, 4]
            },
            {
                "id": "h2", "punti": 15, "tipo": "qualitativo",
                "testo": "Analisi del turnover disaggregata per genere",
                "descrizione": "L'organizzazione raccoglie e analizza regolarmente i dati di turnover disaggregati per genere.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "h3", "punti": 15, "tipo": "qualitativo",
                "testo": "Accesso equo a formazione e percorsi di valorizzazione",
                "descrizione": "Esistono policy che garantiscono la partecipazione equa e paritaria di uomini e donne a tutti i percorsi formativi.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "h4", "punti": 20, "tipo": "qualitativo",
                "testo": "Politiche di mobilità interna e piani di successione inclusivi",
                "descrizione": "I processi di mobilità interna e i piani di successione sono strutturati in modo da garantire pari opportunità.",
                "fasceRichieste": [2, 3, 4]
            },
            {
                "id": "h5", "punti": 15, "tipo": "qualitativo",
                "testo": "Protezione del ruolo e della retribuzione nel post-maternità",
                "descrizione": "Esistono procedure documentate che garantiscono al dipendente che rientra da un congedo di maternità di ritrovare la stessa posizione o una equivalente.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "h6", "punti": 10, "tipo": "qualitativo",
                "testo": "Referente aziendale e prassi a tutela da molestie e mobbing",
                "descrizione": "È presente almeno una figura referente con mandato esplicito sulla tutela dei dipendenti da molestie e mobbing.",
                "fasceRichieste": [1, 2, 3, 4]
            },
        ]
    },
    {
        "id": "crescita",
        "nome": "Opportunità di Crescita",
        "peso": 20,
        "colore": "#7b5ea7",
        "icona": "📈",
        "iconaSvg": "it-chart-line",
        "descrizione": "Misura l'effettivo accesso neutrale rispetto al genere ai percorsi di carriera e di crescita professionale.",
        "kpi": [
            # NB: oc1/oc2 e oc3/oc4 sono coppie MUTUAMENTE ESCLUSIVE: stessa metrica,
            # benchmark diverso a seconda della fascia (biennio precedente per le
            # fasce 1-2, media ATECO di settore per le fasce 3-4). Le `fasceRichieste`
            # delle due KPI di ciascuna coppia NON devono mai sovrapporsi, altrimenti
            # lo score conta due volte la stessa metrica (verificato da tests/test_catalogo.py).
            # Il campo `equivalente` indica l'altro KPI della coppia ed è usato dall'interfaccia
            # per spiegare all'utente perché in un'area compaiono indicatori quasi identici.
            # Cfr. UNI/PdR 125:2022, Prospetto 6.
            {
                "id": "oc1", "punti": 25, "tipo": "quantitativo",
                "testo": "% donne sull'organico totale — fascia 1-2 (confronto biennale)",
                "descrizione": "La percentuale di donne sull'organico totale deve crescere di almeno +10 punti percentuali rispetto al biennio precedente.",
                "fasceRichieste": [1, 2],
                "equivalente": "oc2",
                "soglia": "+10pp vs biennio precedente → parità"
            },
            {
                "id": "oc2", "punti": 25, "tipo": "quantitativo",
                "testo": "% donne sull'organico totale vs benchmark industry — fascia 3-4",
                "descrizione": "La percentuale di donne sull'organico deve essere almeno +10 punti percentuali superiore alla media del settore di appartenenza.",
                "fasceRichieste": [3, 4],
                "equivalente": "oc1",
                "soglia": "+10pp vs media ATECO industry"
            },
            {
                "id": "oc3", "punti": 25, "tipo": "quantitativo",
                "testo": "% donne dirigenti — fascia 2 (confronto biennale)",
                "descrizione": "La percentuale di donne con qualifica dirigenziale deve crescere di almeno +10 punti percentuali rispetto al biennio precedente.",
                "fasceRichieste": [2],
                "equivalente": "oc4",
                "soglia": "+10pp vs biennio precedente"
            },
            {
                "id": "oc4", "punti": 25, "tipo": "quantitativo",
                "testo": "% donne dirigenti vs benchmark industry — fascia 3-4",
                "descrizione": "La percentuale di donne con qualifica di dirigente deve essere almeno +10pp superiore alla media dell'industry.",
                "fasceRichieste": [3, 4],
                "equivalente": "oc3",
                "soglia": "+10pp vs media ATECO industry"
            },
            {
                "id": "oc5", "punti": 20, "tipo": "quantitativo",
                "testo": "% donne responsabili di unità organizzative ≥ 40%",
                "descrizione": "La percentuale di donne tra i responsabili di unità organizzative deve essere almeno pari al 40%.",
                "fasceRichieste": [2, 3, 4],
                "soglia": "≥ 40% del totale responsabili"
            },
            {
                "id": "oc6", "punti": 20, "tipo": "quantitativo",
                "testo": "% donne nella prima linea di riporto al Vertice",
                "descrizione": "La percentuale di donne nei ruoli di riporto diretto al CEO deve essere almeno +10pp superiore alla percentuale media di dirigenti donne.",
                "fasceRichieste": [3, 4],
                "soglia": "+10pp vs % dirigenti femminili industry"
            },
            {
                "id": "oc7", "punti": 10, "tipo": "quantitativo",
                "testo": "% donne con delega su budget di spesa/investimento",
                "descrizione": "La percentuale di donne con delega formale su budget deve essere almeno +10pp superiore alla % media di dirigenti donne.",
                "fasceRichieste": [3, 4],
                "soglia": "+10pp vs % dirigenti femminili industry"
            },
        ]
    },
    {
        "id": "retribuzione",
        "nome": "Equità Remunerativa",
        "peso": 20,
        "colore": "#c4622d",
        "icona": "⚖️",
        "iconaSvg": "it-check-circle",
        "descrizione": "Misura il differenziale retributivo tra generi in logica di total reward.",
        "kpi": [
            {
                "id": "r1", "punti": 40, "tipo": "quantitativo",
                "testo": "Gap retributivo per stesso livello e mansione < 10%",
                "descrizione": "La differenza tra la retribuzione media lorda annua di uomini e donne a parità di livello deve essere inferiore al 10%.",
                "fasceRichieste": [1, 2, 3, 4],
                "soglia": "Gap < 10% e decrescente nel tempo"
            },
            {
                "id": "r2", "punti": 30, "tipo": "quantitativo",
                "testo": "Parità nel tasso di promozione annuale per genere",
                "descrizione": "La percentuale di donne promosse deve essere uguale alla percentuale di uomini promossi.",
                "fasceRichieste": [3, 4],
                "soglia": "Tasso promozione F = Tasso promozione M per livello"
            },
            {
                "id": "r3", "punti": 30, "tipo": "quantitativo",
                "testo": "Accesso paritario alla remunerazione variabile",
                "descrizione": "La percentuale di donne che ricevono remunerazione variabile deve essere uguale alla percentuale di uomini.",
                "fasceRichieste": [3, 4],
                "soglia": "% accesso variabile F = % accesso variabile M"
            },
        ]
    },
    {
        "id": "genitorialita",
        "nome": "Tutela Genitorialità",
        "peso": 20,
        "colore": "#b8873f",
        "icona": "🌱",
        "iconaSvg": "it-star-outline",
        "descrizione": "Valuta la presenza di politiche a sostegno della genitorialità in tutte le sue forme.",
        "kpi": [
            {
                "id": "ge1", "punti": 20, "tipo": "qualitativo",
                "testo": "Servizi dedicati al rientro post maternità/paternità",
                "descrizione": "Esistono servizi strutturati per il rientro al lavoro dopo un congedo di maternità o paternità.",
                "fasceRichieste": [3, 4]
            },
            {
                "id": "ge2", "punti": 35, "tipo": "qualitativo",
                "testo": "Policy oltre CCNL per maternità/paternità e conciliazione vita-lavoro",
                "descrizione": "L'organizzazione ha adottato policy che vanno oltre quanto previsto dal CCNL.",
                "fasceRichieste": [1, 2, 3, 4]
            },
            {
                "id": "ge3", "punti": 25, "tipo": "qualitativo",
                "testo": "Policy per valorizzare la genitorialità come acquisizione di competenze",
                "descrizione": "Esistono policy esplicite che riconoscono e valorizzano la genitorialità come momento di acquisizione di nuove competenze.",
                "fasceRichieste": [1, 2, 3, 4]
            },
            {
                "id": "ge4", "punti": 10, "tipo": "quantitativo",
                "testo": "Tasso di fruizione effettiva dei congedi di paternità obbligatori",
                "descrizione": "Rapporto tra il numero di padri che hanno fruito del congedo di paternità obbligatorio e il totale dei padri potenzialmente beneficiari.",
                "fasceRichieste": [3, 4],
                "soglia": "→ 100% fruizione"
            },
            {
                "id": "ge5", "punti": 10, "tipo": "quantitativo",
                "testo": "Tasso di fruizione dei giorni di congedo di paternità previsti dalla legge",
                "descrizione": "Rapporto tra i giorni medi di congedo di paternità effettivamente fruiti e il totale dei giorni potenziali.",
                "fasceRichieste": [3, 4],
                "soglia": "→ 100% giorni fruiti"
            },
        ]
    }
]

CLUSTER = [
    {"id": 1, "nome": "Micro", "range": "1–9 addetti", "emoji": "🔹"},
    {"id": 2, "nome": "Piccola", "range": "10–49 addetti", "emoji": "🔷"},
    {"id": 3, "nome": "Media", "range": "50–249 addetti", "emoji": "🔶"},
    {"id": 4, "nome": "Grande", "range": "≥ 250 addetti", "emoji": "🟠"},
]

# Parametri di scoring (UNI/PdR 125:2022, §5.1). Unica fonte di verità: li usano
# sia la logica Python di riferimento sia l'esportazione JSON per il frontend statico.
SOGLIA_CERTIFICAZIONE = 60      # score globale minimo (%) per la certificazione
FATTORE_PARZIALE = 0.5          # frazione dei punti assegnata a una valutazione "Parziale"
VALUTAZIONI = ["N/V", "No", "Parziale", "Sì"]   # "N/V" = non valutato (non conta come compilato)
FASCE_CON_KPI_DA_RENDICONTARE = [1, 2]          # per le fasce 3-4 si applicano tutti gli indicatori

# Classificazione ATECO (Prospetto 2) con i valori di esempio del Prospetto B.1 (Appendice B) della UNI/PdR 125:2022.
# I valori sono percentuali (None = «N.A.» nella norma): % donne con contratto a tempo indeterminato sul totale dei dipendenti (2017),
# % donne dirigenti sul totale dei dirigenti (2017), differenziale retributivo di genere (2018, negativo = donne pagate meno).
# NB: nel Prospetto B.1 i codici di H e I sono scambiati rispetto al Prospetto 2 (B.1: H=5, I=6; Prospetto 2: I=5, H=6):
# qui si usano le lettere come identificativo e i codici del Prospetto 2. La norma dice che il benchmark va aggiornato ogni anno
# con i dati Istat (Rilevazione sulle Forze di lavoro): questi valori sono quindi un esempio, non il dato corrente.
ATECO = [
    {"id": "A",   "codice": "01", "etichetta": "Agricoltura, silvicoltura e pesca", "donneTempoIndeterminato": None, "donneDirigenti": None, "differenzialeRetributivo": None},
    {"id": "B-E", "codice": "02", "etichetta": "Industria in senso stretto", "donneTempoIndeterminato": 25, "donneDirigenti": 12, "differenzialeRetributivo": -9},
    {"id": "F",   "codice": "03", "etichetta": "Costruzioni", "donneTempoIndeterminato": 10, "donneDirigenti": 7, "differenzialeRetributivo": -2},
    {"id": "G",   "codice": "04", "etichetta": "Commercio", "donneTempoIndeterminato": 41, "donneDirigenti": 17, "differenzialeRetributivo": -17},
    {"id": "I",   "codice": "05", "etichetta": "Alberghi e ristoranti", "donneTempoIndeterminato": 34, "donneDirigenti": 19, "differenzialeRetributivo": -7},
    {"id": "H",   "codice": "06", "etichetta": "Trasporto e magazzinaggio", "donneTempoIndeterminato": 20, "donneDirigenti": 13, "differenzialeRetributivo": -5},
    {"id": "J",   "codice": "07", "etichetta": "Servizi di informazione e comunicazione", "donneTempoIndeterminato": 38, "donneDirigenti": 17, "differenzialeRetributivo": -17},
    {"id": "K",   "codice": "08", "etichetta": "Attività finanziarie e assicurative", "donneTempoIndeterminato": 49, "donneDirigenti": 15, "differenzialeRetributivo": -29},
    {"id": "L-N", "codice": "09", "etichetta": "Attività immobiliari, servizi alle imprese e altre attività professionali e imprenditoriali", "donneTempoIndeterminato": 41, "donneDirigenti": 20, "differenzialeRetributivo": -19},
    {"id": "O",   "codice": "10", "etichetta": "Amministrazione pubblica e difesa, assicurazione sociale obbligatoria", "donneTempoIndeterminato": None, "donneDirigenti": None, "differenzialeRetributivo": None},
    {"id": "P-Q", "codice": "11", "etichetta": "Istruzione, sanità e altri servizi sociali", "donneTempoIndeterminato": 66, "donneDirigenti": 44, "differenzialeRetributivo": -19},
    {"id": "R-U", "codice": "12", "etichetta": "Altri servizi collettivi e personali", "donneTempoIndeterminato": 49, "donneDirigenti": 19, "differenzialeRetributivo": -35},
]

# KPI che le organizzazioni di fascia 1 e 2 devono obbligatoriamente
# misurare e rendicontare (non necessariamente con esito positivo).
# Fonte: UNI/PdR 125:2022, Prospetti 3-8, clausole "è considerato necessario".
# NB: per fascia 3 e 4 si applicano tutti gli indicatori (nessuna
# semplificazione), ma non esiste alcun KPI il cui esito negativo blocchi
# individualmente la certificazione: conta solo lo score globale >= 60%.
# Cfr. UNI/PdR 125:2022, §5.1.
KPI_DA_RENDICONTARE_PER_FASCIA = {
    # Area Cultura e Strategia (Prospetto 3)
    "c1": [1, 2],   # Piano strategico formalizzato
    "c3": [2],      # Comunicazione interna e linguaggio inclusivo
    "c5": [2],      # Formazione su genere e bias

    # Area Governance (Prospetto 4)
    "g1": [1, 2],   # Presidio organizzativo dedicato
    "g2": [2],      # Processi per gestire episodi di non inclusività

    # Area Processi HR (Prospetto 5)
    "h1": [1, 2],   # Processi HR neutrali rispetto al genere
    "h4": [2],      # Mobilità interna e piani di successione inclusivi
    "h6": [1, 2],   # Referente aziendale per molestie e mobbing

    # Area Opportunità di Crescita (Prospetto 6)
    "oc1": [1, 2],  # % donne sull’organico totale (confronto biennale)
    "oc3": [2],     # % donne dirigenti (confronto biennale)

    # Area Equità Remunerativa (Prospetto 7)
    "r1": [1, 2],   # Gap retributivo < 10%

    # Area Tutela Genitorialità (Prospetto 8)
    "ge2": [1, 2],  # Policy oltre CCNL per genitorialità e conciliazione
    "ge3": [1, 2],  # Valorizzazione genitorialità come acquisizione competenze
}

# =============================================================================
# CALCOLATORI PER KPI QUANTITATIVI
# =============================================================================

# Ogni calcolatore è descritto SOLO con dati (nessuna funzione), così il
# catalogo è serializzabile in JSON e riusabile lato client (JavaScript).
# L'interpretazione di "formula" e "valutazione" è in src/logic/calcolatori.py.
#
# formula.tipo:
#   "differenza"       -> a - b
#   "percentuale"      -> parte / totale * 100
#   "gap_percentuale"  -> (riferimento - confronto) / riferimento * 100
#                         (0 se riferimento <= 0)
#   "quota_minoritaria" -> min(a, b) / (a + b) * 100            (quota del genere meno rappresentato)
#   "percentuale_meno_riferimento" -> parte / totale * 100 - riferimento
#   "differenza_di_percentuali"    -> (parte_a / totale_a - parte_b / totale_b) * 100
# valutazione.confronto:
#   "maggiore_uguale"  -> Sì se v >= soglia_si; Parziale se v >= soglia_parziale; altrimenti No
#   "minore"           -> Sì se v <  soglia_si; Parziale se v <  soglia_parziale; altrimenti No
#   "minore_uguale"    -> Sì se v <= soglia_si; Parziale se v <= soglia_parziale; altrimenti No
# `soglia_parziale` è facoltativa: se manca il calcolatore assegna solo Sì o No («Parziale» si sceglie a mano).
# `nota` (testo mostrato sotto il calcolatore) e `risultato` (etichetta del valore calcolato) sono facoltativi.

CALCOLATORI_KPI = {
    "oc1": {
        "label": "Calcola Δ percentuale donne sull'organico (biennale)",
        "inputs": [
            {"name": "perc_donne_corrente", "label": "% donne anno corrente", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "perc_donne_precedente", "label": "% donne biennio precedente", "type": "float", "min": 0.0, "max": 100.0}
        ],
        "formula": {"tipo": "differenza", "a": "perc_donne_corrente", "b": "perc_donne_precedente"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10, "soglia_parziale": 5},
        "nota": "Criterio della norma: almeno +10 punti percentuali rispetto al biennio precedente, fino al raggiungimento della parità. «Parziale» (almeno +5 punti) è una convenzione dello strumento, non della norma."
    },
    "oc3": {
        "label": "Calcola Δ percentuale donne dirigenti (biennale)",
        "inputs": [
            {"name": "perc_dir_corrente", "label": "% donne dirigenti anno corrente", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "perc_dir_precedente", "label": "% donne dirigenti biennio precedente", "type": "float", "min": 0.0, "max": 100.0}
        ],
        "formula": {"tipo": "differenza", "a": "perc_dir_corrente", "b": "perc_dir_precedente"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10, "soglia_parziale": 5},
        "nota": "Criterio della norma: almeno +10 punti percentuali rispetto al biennio precedente, fino al raggiungimento della parità. «Parziale» (almeno +5 punti) è una convenzione dello strumento, non della norma."
    },
    "oc5": {
        "label": "Calcola % donne responsabili di unità organizzative",
        "inputs": [
            {"name": "donne_responsabili", "label": "Numero donne responsabili", "type": "int", "min": 0},
            {"name": "totale_responsabili", "label": "Numero totale responsabili", "type": "int", "min": 1}
        ],
        "formula": {"tipo": "percentuale", "parte": "donne_responsabili", "totale": "totale_responsabili"},
        "soglia": 40,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 40, "soglia_parziale": 30},
        "nota": "Criterio della norma: almeno il 40% di donne tra i responsabili e comunque in crescita anno su anno fino alla parità; il calcolatore verifica solo la quota. «Parziale» (almeno 30%) è una convenzione dello strumento, non della norma."
    },
    "r1": {
        "label": "Calcola gap retributivo per stesso livello/mansione",
        "inputs": [
            {"name": "retr_uomini", "label": "Retribuzione media annua lorda uomini (€)", "type": "float", "min": 0.0},
            {"name": "retr_donne", "label": "Retribuzione media annua lorda donne (€)", "type": "float", "min": 0.0}
        ],
        "formula": {"tipo": "gap_percentuale", "riferimento": "retr_uomini", "confronto": "retr_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "minore", "soglia_si": 10, "soglia_parziale": 15},
        "nota": "Criterio della norma: differenza retributiva inferiore al 10% a parità di mansione/ruolo e decrescente negli anni successivi; il calcolatore verifica solo la soglia. «Parziale» (sotto il 15%) è una convenzione dello strumento, non della norma."
    },
    "ge4": {
        "label": "Calcola tasso di fruizione congedi di paternità obbligatori",
        "inputs": [
            {"name": "padri_fruitori", "label": "Numero padri che hanno fruito del congedo", "type": "int", "min": 0},
            {"name": "padri_potenziali", "label": "Numero totale padri potenziali", "type": "int", "min": 1}
        ],
        "formula": {"tipo": "percentuale", "parte": "padri_fruitori", "totale": "padri_potenziali"},
        "soglia": 100,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100, "soglia_parziale": 80},
        "nota": "La norma considera l'indicatore «progressivamente raggiunto» quanto più ci si avvicina al 100%. «Sì» da 100%; «Parziale» (almeno 80%) è una convenzione dello strumento, non della norma."
    },
    "ge5": {
        "label": "Calcola tasso di fruizione giorni di congedo di paternità",
        "inputs": [
            {"name": "giorni_fruiti", "label": "Giorni medi fruiti per padre", "type": "float", "min": 0.0},
            {"name": "giorni_legge", "label": "Giorni previsti dalla legge", "type": "float", "min": 1.0}
        ],
        "formula": {"tipo": "percentuale", "parte": "giorni_fruiti", "totale": "giorni_legge"},
        "soglia": 100,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100, "soglia_parziale": 80},
        "nota": "La norma considera l'indicatore «progressivamente raggiunto» quanto più ci si avvicina al 100%. «Sì» da 100%; «Parziale» (almeno 80%) è una convenzione dello strumento, non della norma."
    },
    # --- Indicatori con una sola soglia nel catalogo: il calcolatore assegna Sì o No, «Parziale» resta manuale ---
    "g5": {
        "label": "Calcola la quota del genere meno rappresentato nel CdA / organo di controllo",
        "inputs": [
            {"name": "donne_cda", "label": "Numero di donne nel CdA / organo di controllo", "type": "int", "min": 0},
            {"name": "uomini_cda", "label": "Numero di uomini nel CdA / organo di controllo", "type": "int", "min": 0}
        ],
        "formula": {"tipo": "quota_minoritaria", "a": "donne_cda", "b": "uomini_cda"},
        "soglia": 100 / 3,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100 / 3},
        "risultato": "Quota del genere meno rappresentato (%)",
        "nota": "Si considera il genere meno rappresentato (donne o uomini): «Sì» se ha almeno 1/3 dei componenti, altrimenti «No». Se per l'organizzazione vale un requisito normativo diverso (ad esempio per le società quotate) valuta a mano. «Parziale» va scelto a mano."
    },
    "oc2": {
        "label": "Calcola lo scarto delle donne sull'organico rispetto alla media di settore",
        "inputs": [
            {"name": "perc_donne", "label": "% donne sull'organico totale", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "media_settore", "label": "Media di settore (ATECO), % donne sull'organico", "type": "float", "min": 0.0, "max": 100.0}
        ],
        "formula": {"tipo": "differenza", "a": "perc_donne", "b": "media_settore"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla media di settore (punti percentuali)",
        "nota": "«Sì» se lo scarto è di almeno +10 punti percentuali, altrimenti «No». «Parziale» va scelto a mano. La media di settore va inserita da chi compila. Il Prospetto B.1 non riporta la % di donne sull'organico (ma quella con contratto a tempo indeterminato): usa il dato Istat, Rilevazione sulle Forze di lavoro, per il codice ATECO più disaggregato. La norma richiede anche che il valore sia in crescita anno su anno fino alla parità: il calcolatore verifica solo la soglia."
    },
    "oc4": {
        "label": "Calcola lo scarto delle donne dirigenti rispetto alla media di settore",
        "inputs": [
            {"name": "perc_dirigenti_donne", "label": "% donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "media_settore", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"}
        ],
        "formula": {"tipo": "differenza", "a": "perc_dirigenti_donne", "b": "media_settore"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla media di settore (punti percentuali)",
        "nota": "«Sì» se lo scarto è di almeno +10 punti percentuali, altrimenti «No». «Parziale» va scelto a mano. La media di settore si precompila dal Prospetto B.1 se scegli il settore ATECO, e si può modificare. La norma richiede anche che il valore sia in crescita anno su anno fino alla parità: il calcolatore verifica solo la soglia."
    },
    "oc6": {
        "label": "Calcola lo scarto delle donne nella prima linea di riporto al Vertice",
        "inputs": [
            {"name": "donne_prima_linea", "label": "Numero di donne in riporto diretto al Vertice", "type": "int", "min": 0},
            {"name": "totale_prima_linea", "label": "Numero totale di persone in riporto diretto al Vertice", "type": "int", "min": 1},
            {"name": "media_dirigenti_donne", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"}
        ],
        "formula": {"tipo": "percentuale_meno_riferimento", "parte": "donne_prima_linea", "totale": "totale_prima_linea", "riferimento": "media_dirigenti_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla % media di dirigenti donne (punti percentuali)",
        "nota": "«Sì» se la % di donne in prima linea supera di almeno 10 punti percentuali la % media di dirigenti donne del settore, altrimenti «No». «Parziale» va scelto a mano. La norma richiede anche che il valore sia in crescita anno su anno fino alla parità: il calcolatore verifica solo la soglia."
    },
    "oc7": {
        "label": "Calcola lo scarto delle donne con delega su budget",
        "inputs": [
            {"name": "donne_con_delega", "label": "Numero di donne con delega formale su budget", "type": "int", "min": 0},
            {"name": "totale_con_delega", "label": "Numero totale di persone con delega formale su budget", "type": "int", "min": 1},
            {"name": "media_dirigenti_donne", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"}
        ],
        "formula": {"tipo": "percentuale_meno_riferimento", "parte": "donne_con_delega", "totale": "totale_con_delega", "riferimento": "media_dirigenti_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla % media di dirigenti donne (punti percentuali)",
        "nota": "«Sì» se la % di donne con delega su budget supera di almeno 10 punti percentuali la % media di dirigenti donne del settore, altrimenti «No». «Parziale» va scelto a mano. La norma richiede anche che il valore sia in crescita anno su anno fino alla parità: il calcolatore verifica solo la soglia."
    },
    "r2": {
        "label": "Calcola la differenza tra i tassi di promozione degli uomini e delle donne",
        "inputs": [
            {"name": "promossi_uomini", "label": "Uomini promossi nell'anno", "type": "int", "min": 0},
            {"name": "totale_uomini", "label": "Numero totale di uomini", "type": "int", "min": 1},
            {"name": "promosse_donne", "label": "Donne promosse nell'anno", "type": "int", "min": 0},
            {"name": "totale_donne", "label": "Numero totale di donne", "type": "int", "min": 1}
        ],
        "formula": {"tipo": "differenza_di_percentuali", "parte_a": "promossi_uomini", "totale_a": "totale_uomini", "parte_b": "promosse_donne", "totale_b": "totale_donne"},
        "soglia": 0,
        "valutazione": {"confronto": "minore_uguale", "soglia_si": 0},
        "risultato": "Tasso uomini meno tasso donne (punti percentuali; positivo = donne svantaggiate)",
        "nota": "«Sì» se il tasso di promozione delle donne è uguale o superiore a quello degli uomini, altrimenti «No». Il calcolo usa i totali; il testo dell'indicatore parla di parità «per livello»: per verificarla livello per livello ripeti il calcolo per ciascun livello e scegli la valutazione a mano. «Parziale» va scelto a mano."
    },
    "r3": {
        "label": "Calcola la differenza nell'accesso alla remunerazione variabile",
        "inputs": [
            {"name": "uomini_con_variabile", "label": "Uomini che ricevono remunerazione variabile", "type": "int", "min": 0},
            {"name": "totale_uomini_variabile", "label": "Numero totale di uomini", "type": "int", "min": 1},
            {"name": "donne_con_variabile", "label": "Donne che ricevono remunerazione variabile", "type": "int", "min": 0},
            {"name": "totale_donne_variabile", "label": "Numero totale di donne", "type": "int", "min": 1}
        ],
        "formula": {"tipo": "differenza_di_percentuali", "parte_a": "uomini_con_variabile", "totale_a": "totale_uomini_variabile", "parte_b": "donne_con_variabile", "totale_b": "totale_donne_variabile"},
        "soglia": 0,
        "valutazione": {"confronto": "minore_uguale", "soglia_si": 0},
        "risultato": "% uomini meno % donne con remunerazione variabile (punti percentuali; positivo = donne svantaggiate)",
        "nota": "«Sì» se la % di donne con remunerazione variabile è uguale o superiore a quella degli uomini, altrimenti «No». «Parziale» va scelto a mano."
    },
}
