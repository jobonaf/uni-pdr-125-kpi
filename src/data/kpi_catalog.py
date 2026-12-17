# src/data/kpi_catalog.py
# Dati strutturali: AREE, CLUSTER, KPI_DA_RENDICONTARE_PER_FASCIA, CALCOLATORI_KPI, ATECO
# e parametri di scoring (SOGLIA_CERTIFICAZIONE, VALUTAZIONI)

# =============================================================================
# DATI STRUTTURALI — UNI/PdR 125:2022
# =============================================================================

# Ogni indicatore riporta i dati del Prospetto della norma (numero, punti, tipologia, modalità di misurazione, fonte).
# I testi sono una sintesi con parole nostre, non la trascrizione della norma: il riferimento è il numero dell'indicatore
# nel prospetto. `fasceRichieste` NON si scrive a mano: lo ricava `_applica_fasce()` da `soloFasce` e `necessarioFasce`
# (vedi sotto), così il catalogo non può contraddire quanto la norma dice sulle fasce.
#   necessarioFasce : fasce 1-2 in cui la norma dichiara l'indicatore «necessario» (dopo ogni prospetto)
#   soloFasce       : fasce a cui la norma limita l'indicatore («applicabile solo a…»); se manca vale per tutte
# Per le fasce 1 e 2 la norma prevede «semplificazioni»: si applicano solo gli indicatori necessari;
# per le fasce 3 e 4 «sono applicati la totalità degli indicatori» (§5.1).

_QUALITATIVO = "Presenza o non presenza (Sì/No)"

# Esempio reale per il campo «quota prevista dalla normativa» di g5. Fonti verificate: art. 147-ter c. 1-ter e
# art. 148 c. 1-bis D.Lgs. 58/1998 (TUF) come modificati da L. 160/2019 art. 1 c. 302-304 (due quinti per sei mandati,
# dal primo rinnovo dopo il 1° gennaio 2020; prima era un terzo, L. 120/2011); D.Lgs. 27 marzo 2026, n. 47 (in vigore dal
# 29 aprile 2026) ha riformato il TUF anche su questo punto, con «un terzo» per gli organi di tre persone.
_AIUTO_QUOTA_NORMATIVA = (
    "Lascia vuoto se non c'è una quota di legge più alta di 1/3. Esempio: per le società quotate in mercati regolamentati il genere "
    "meno rappresentato deve avere almeno due quinti (40%) dei componenti sia dell'organo di amministrazione sia di quello di controllo, "
    "per sei mandati consecutivi (art. 147-ter, comma 1-ter, e art. 148, comma 1-bis, del D.Lgs. 58/1998, nel testo della legge "
    "160/2019, art. 1, commi 302-304; per gli organi di tre persone vale un terzo). Con un consiglio di 15 componenti 1/3 sono 5 persone "
    "e due quinti sono 6: indica 40. Il D.Lgs. 47/2026, in vigore dal 29 aprile 2026, ha riformato il TUF anche su questo punto: "
    "verifica sempre il testo vigente per la tua organizzazione."
)

# Scelta interpretativa C8 (docs/conformita-norma.md): la norma parla di raggiungimento «progressivo» per ge4 e ge5
# (Prospetto 8, §5.7) ma non dà una formula. Lo strumento assegna punti PROPORZIONALI al tasso raggiunto.
_INTERPRETAZIONE_PROGRESSIVA = (
    "La norma dice che l'indicatore si considera raggiunto «progressivamente» avvicinandosi al 100% (Prospetto 8, §5.7), "
    "ma non indica come tradurlo in punti. Scelta interpretativa dello strumento: i punti sono proporzionali al tasso "
    "raggiunto, fino a un massimo del 100%; non è una regola verificata con UNI."
)

AREE = [
    {
        "id": "cultura",
        "nome": "Cultura e Strategia",
        "nomeNorma": "Cultura e strategia",
        "paragrafo": "5.2",
        "prospetto": 3,
        "peso": 15,
        "colore": "#1a5f7a",
        "icona": "🧭",
        "iconaSvg": "it-flag",
        "descrizione": "Verifica che principi e obiettivi di inclusione, parità di genere e attenzione alla diversità di genere siano coerenti con la visione, le finalità e i valori che caratterizzano l'ambiente di lavoro.",
        "kpi": [
            {
                "id": "c1", "numero": 1, "punti": 20, "tipo": "qualitativo",
                "testo": "Piano strategico formalizzato e attuato",
                "descrizione": "L'organizzazione ha formalizzato e attua un piano strategico, come definito al punto 6.3 della prassi, che sostiene un ambiente di lavoro inclusivo e prevede valori aziendali coerenti con una cultura inclusiva.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "c2", "numero": 2, "punti": 10, "tipo": "qualitativo",
                "testo": "Procedure per esprimere opinioni e suggerimenti, anche in forma anonima",
                "descrizione": "Esistono procedure interne con cui le persone possono dare opinioni e suggerimenti per il cambiamento, anche in forma anonima, favorendo dialogo e confronto nell'organizzazione.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "nota": "Oltre alle procedure in senso stretto contano iniziative, progetti e valori aziendali con lo stesso scopo: permettere alle persone di esprimersi e creare un ambiente aperto al confronto.",
                "necessarioFasce": []
            },
            {
                "id": "c3", "numero": 3, "punti": 20, "tipo": "qualitativo",
                "testo": "Comunicazione interna e sensibilizzazione su comportamenti e linguaggio inclusivi",
                "descrizione": "Sono svolte attività di comunicazione interna e di sensibilizzazione che promuovono comportamenti e un linguaggio capaci di garantire un ambiente di lavoro inclusivo e rispettoso delle diversità di genere.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [2]
            },
            {
                "id": "c4", "numero": 4, "punti": 10, "tipo": "qualitativo",
                "testo": "Rappresentanza equilibrata dei generi tra chi interviene a dibattiti ed eventi",
                "descrizione": "Esistono politiche che garantiscono una rappresentanza equa dei generi tra le persone che intervengono a tavole rotonde, eventi, convegni o altre occasioni, anche di carattere scientifico.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "c5", "numero": 5, "punti": 10, "tipo": "qualitativo",
                "testo": "Formazione su differenza di genere, stereotipi e pregiudizi inconsci (ultimo biennio)",
                "descrizione": "Nell'ultimo biennio sono stati realizzati interventi formativi, a tutti i livelli e compresi i vertici, sulla differenza di genere e il suo valore, sugli stereotipi e sui pregiudizi inconsci.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [2]
            },
            {
                "id": "c6", "numero": 6, "punti": 20, "tipo": "qualitativo",
                "testo": "Analisi della percezione del personale sulle pari opportunità (ultimo anno)",
                "descrizione": "Nell'ultimo anno sono stati realizzati interventi per analizzare come le persone che lavorano nell'organizzazione percepiscono le pari opportunità.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "c7", "numero": 7, "punti": 10, "tipo": "qualitativo",
                "testo": "Promozione delle pari opportunità fuori dall'organizzazione (ultimo biennio)",
                "descrizione": "Nell'ultimo biennio sono stati realizzati interventi per promuovere le pari opportunità fuori dal proprio contesto organizzativo, con attività di comunicazione e coinvolgimento dei diversi stakeholder su inclusione, parità di genere e integrazione.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
        ]
    },
    {
        "id": "governance",
        "nome": "Governance",
        "nomeNorma": "Governance",
        "paragrafo": "5.3",
        "prospetto": 4,
        "peso": 15,
        "colore": "#2d8a6e",
        "icona": "🏛️",
        "iconaSvg": "it-pa",
        "descrizione": "Verifica la maturità del modello di governance: presidi organizzativi adeguati, presenza del genere meno rappresentato negli organi di indirizzo e controllo e processi per individuare e rimediare a ogni evento di non inclusione.",
        "kpi": [
            {
                "id": "g1", "numero": 1, "punti": 25, "tipo": "qualitativo",
                "testo": "Presidio per inclusione e parità di genere nella governance",
                "descrizione": "La governance prevede un presidio (comitato, unità o funzione, ruolo organizzativo o simile) che gestisce e monitora i temi di inclusione, parità di genere e integrazione.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "nota": "Il tipo di presidio può variare con la dimensione e la complessità dell'organizzazione; per la fascia 1 è ipotizzabile un presidio di base.",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "g2", "numero": 2, "punti": 25, "tipo": "qualitativo",
                "testo": "Processi per individuare e gestire ogni forma di non inclusività",
                "descrizione": "Esistono processi per identificare, approfondire e gestire qualsiasi forma di non inclusività.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [2]
            },
            {
                "id": "g3", "numero": 3, "punti": 15, "tipo": "qualitativo",
                "testo": "Budget per le attività di inclusione e parità di genere",
                "descrizione": "L'organizzazione dispone di un budget per sviluppare attività a supporto di inclusione, parità di genere e integrazione.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "g4", "numero": 4, "punti": 15, "tipo": "qualitativo",
                "testo": "Obiettivi di parità di genere assegnati a vertici e management",
                "descrizione": "Sono definiti obiettivi legati alla parità di genere e sono attribuiti ai vertici e al management, che vengono valutati sul loro raggiungimento.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "g5", "numero": 5, "punti": 20, "tipo": "quantitativo",
                "testo": "Presenza del genere meno rappresentato negli organi di amministrazione e controllo",
                "descrizione": "Nell'organo amministrativo e di controllo sono presenti esponenti del genere meno rappresentato.",
                "misurazione": "Numero assoluto di componenti del genere meno rappresentato rispetto ai requisiti normativi di riferimento o comunque pari a 1/3 della composizione complessiva del consiglio di amministrazione",
                "fonte": "Normativa vigente o regolamentazione interna",
                "soglia": "quota prevista dalla normativa o comunque ≥ 1/3 del consiglio di amministrazione",
                "necessarioFasce": []
            },
        ]
    },
    {
        "id": "hr",
        "nome": "Gestione del personale",
        "nomeNorma": "Processi HR",
        "paragrafo": "5.4",
        "prospetto": 5,
        "peso": 10,
        "colore": "#5b7fa6",
        "icona": "👥",
        "iconaSvg": "it-user",
        "descrizione": "Verifica la maturità dei principali processi di gestione del personale lungo il ciclo di vita delle persone, che dovrebbero basarsi su inclusione e rispetto delle diversità.",
        "kpi": [
            {
                "id": "h1", "numero": 1, "punti": 25, "tipo": "qualitativo",
                "testo": "Processi di gestione e sviluppo del personale a favore dell'inclusione",
                "descrizione": "Sono definiti processi di gestione e sviluppo delle risorse umane a favore di inclusione, parità di genere e integrazione, come selezione, condizioni generali di contratto e on-boarding neutrali e valutazione delle prestazioni.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "h2", "numero": 2, "punti": 15, "tipo": "qualitativo",
                "testo": "Analisi del ricambio del personale per genere",
                "descrizione": "Esistono meccanismi per analizzare il ricambio del personale (entrate e uscite) in base al genere.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "h3", "numero": 3, "punti": 15, "tipo": "qualitativo",
                "testo": "Partecipazione equa a formazione e percorsi di valorizzazione",
                "descrizione": "Esistono politiche che garantiscono una partecipazione equa e paritaria, con la presenza di entrambi i sessi, a percorsi di formazione e valorizzazione, compresi i corsi per chi ricopre ruoli di guida.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "h4", "numero": 4, "punti": 20, "tipo": "qualitativo",
                "testo": "Mobilità interna e successione coerenti con la parità di genere",
                "descrizione": "Esistono politiche di mobilità interna e di successione alle posizioni manageriali coerenti con i principi di un'organizzazione inclusiva e rispettosa della parità di genere.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [2]
            },
            {
                "id": "h5", "numero": 5, "punti": 15, "tipo": "qualitativo",
                "testo": "Tutela del posto di lavoro e del livello retributivo dopo la maternità",
                "descrizione": "Esistono meccanismi che proteggono il posto di lavoro e garantiscono lo stesso livello retributivo dopo la maternità.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "h6", "numero": 6, "punti": 10, "tipo": "qualitativo",
                "testo": "Referenti e prassi contro molestie e mobbing",
                "descrizione": "Esistono referenti e prassi aziendali a tutela dell'ambiente di lavoro, con particolare riferimento a episodi di molestie o mobbing.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [1, 2]
            },
        ]
    },
    {
        "id": "crescita",
        "nome": "Opportunità di Crescita",
        "nomeNorma": "Opportunità di crescita ed inclusione delle donne in azienda",
        "paragrafo": "5.5",
        "prospetto": 6,
        "peso": 20,
        "colore": "#7b5ea7",
        "icona": "📈",
        "iconaSvg": "it-chart-line",
        "descrizione": "Verifica la maturità rispetto all'accesso neutrale dei generi ai percorsi di carriera e di crescita interni e alla relativa accelerazione.",
        "kpi": [
            # NB: oc1/oc2 e oc3/oc4 sono coppie MUTUAMENTE ESCLUSIVE: la norma le dichiara «applicabili solo» a fasce
            # diverse (oc1 fasce 1-2, oc2 fasce 3-4, oc3 fascia 2, oc4 fasce 3-4): stessa metrica, benchmark diverso
            # (biennio precedente per le fasce 1-2, media di settore per le fasce 3-4). Le `fasceRichieste` delle due
            # KPI di ciascuna coppia NON devono mai sovrapporsi, altrimenti lo score conta due volte la stessa metrica
            # (verificato da tests/test_catalogo.py). Il campo `equivalente` indica l'altro KPI della coppia ed è usato
            # dall'interfaccia per spiegare perché in un'area compaiono indicatori quasi identici.
            {
                "id": "oc1", "numero": 1, "punti": 25, "tipo": "quantitativo",
                "testo": "% donne sull'organico: variazione sul biennio precedente (fasce 1-2)",
                "descrizione": "Percentuale di donne sul totale dell'organico, considerando anche le altre forme di collaborazione. Vale solo per le organizzazioni di fascia 1 e 2.",
                "misurazione": "Raggiunto con un aumento di almeno 10 punti percentuali rispetto al valore del biennio precedente, fino al raggiungimento della parità",
                "fonte": "Interna",
                "soglia": "+10 punti percentuali sul biennio precedente, fino alla parità",
                "equivalente": "oc2", "soloFasce": [1, 2], "necessarioFasce": [1, 2]
            },
            {
                "id": "oc2", "numero": 2, "punti": 25, "tipo": "quantitativo",
                "testo": "% donne sull'organico rispetto alla media di settore (fasce 3-4)",
                "descrizione": "Percentuale di donne sul totale dell'organico, considerando anche le altre forme di collaborazione, rispetto alla media del settore di riferimento. Vale solo per le organizzazioni di fascia 3 e 4.",
                "misurazione": "Raggiunto con una differenza di almeno +10 punti percentuali rispetto al valore medio del settore di appartenenza e comunque in crescita anno su anno, fino al raggiungimento della parità",
                "fonte": "Istat, Rilevazione sulle Forze di lavoro",
                "nota": "Per la percentuale di riferimento si usa il codice ATECO più disaggregato.",
                "soglia": "+10 punti percentuali sulla media di settore, in crescita fino alla parità",
                "equivalente": "oc1", "soloFasce": [3, 4], "necessarioFasce": []
            },
            {
                "id": "oc3", "numero": 3, "punti": 25, "tipo": "quantitativo",
                "testo": "% donne dirigenti: variazione sul biennio precedente (fascia 2)",
                "descrizione": "Percentuale di donne con qualifica di dirigente nell'organizzazione. Vale solo per le organizzazioni di fascia 2.",
                "misurazione": "Raggiunto con un aumento di almeno 10 punti percentuali rispetto al valore del biennio precedente, fino al raggiungimento della parità",
                "fonte": "Interna",
                "nota": "Nelle imprese familiari si considerano anche le donne con ruoli dirigenziali espressione della proprietà.",
                "soglia": "+10 punti percentuali sul biennio precedente, fino alla parità",
                "equivalente": "oc4", "soloFasce": [2], "necessarioFasce": [2]
            },
            {
                "id": "oc4", "numero": 4, "punti": 25, "tipo": "quantitativo",
                "testo": "% donne dirigenti rispetto alla media di settore (fasce 3-4)",
                "descrizione": "Percentuale di donne con qualifica di dirigente nell'organizzazione. Vale solo per le organizzazioni di fascia 3 e 4.",
                "misurazione": "Raggiunto con una differenza di almeno +10 punti percentuali rispetto al valore medio del settore di appartenenza e comunque in crescita anno su anno, fino al raggiungimento della parità",
                "fonte": "Istat, Rilevazione sulle Forze di lavoro",
                "nota": "Nelle imprese familiari si considerano solo le donne non espressione della proprietà.",
                "soglia": "+10 punti percentuali sulla media di settore, in crescita fino alla parità",
                "equivalente": "oc3", "soloFasce": [3, 4], "necessarioFasce": []
            },
            {
                "id": "oc5", "numero": 5, "punti": 20, "tipo": "quantitativo",
                "testo": "% donne responsabili di unità organizzative",
                "descrizione": "Percentuale di donne responsabili di una o più unità organizzative rispetto al totale della popolazione di riferimento.",
                "misurazione": "Raggiunto con una quota di almeno il 40% del totale dei responsabili e comunque in crescita anno su anno, fino al raggiungimento della parità",
                "fonte": "Interna",
                "soglia": "≥ 40% dei responsabili, in crescita fino alla parità",
                "necessarioFasce": []
            },
            {
                "id": "oc6", "numero": 6, "punti": 20, "tipo": "quantitativo",
                "testo": "% donne nella prima linea di riporto al Vertice",
                "descrizione": "Percentuale di donne presenti nella prima linea di riporto al Vertice.",
                "misurazione": "Raggiunto con una differenza di almeno +10 punti percentuali rispetto al valore medio della % di donne con qualifica di dirigente nel settore di appartenenza e comunque in crescita anno su anno, fino al raggiungimento della parità",
                "fonte": "Interna",
                "soglia": "+10 punti percentuali sulla % di donne dirigenti del settore, in crescita fino alla parità",
                "necessarioFasce": []
            },
            {
                "id": "oc7", "numero": 7, "punti": 10, "tipo": "quantitativo",
                "testo": "% donne con delega su un budget di spesa o investimento",
                "descrizione": "Percentuale di donne presenti nell'organizzazione con delega su un budget di spesa o di investimento.",
                "misurazione": "Raggiunto con una differenza di almeno +10 punti percentuali rispetto al valore medio della % di donne con qualifica di dirigente nel settore di appartenenza e comunque in crescita anno su anno, fino al raggiungimento della parità",
                "fonte": "Interna",
                "nota": "Nel calcolo si considerano le donne con delega di spesa o nella prima linea di riporto al vertice, come per i responsabili di unità organizzative nell'indicatore 5, rispetto al numero totale delle persone di questi gruppi.",
                "soglia": "+10 punti percentuali sulla % di donne dirigenti del settore, in crescita fino alla parità",
                "necessarioFasce": []
            },
        ]
    },
    {
        "id": "retribuzione",
        "nome": "Equità Remunerativa",
        "nomeNorma": "Equità remunerativa per genere",
        "paragrafo": "5.6",
        "prospetto": 7,
        "peso": 20,
        "colore": "#c4622d",
        "icona": "⚖️",
        "iconaSvg": "it-card",
        "descrizione": "Verifica la maturità rispetto al differenziale retributivo considerando la retribuzione complessiva, che comprende anche compensi non monetari come il welfare aziendale e il benessere delle persone.",
        "kpi": [
            {
                "id": "r1", "numero": 1, "punti": 40, "tipo": "quantitativo",
                "testo": "Differenza retributiva tra generi a pari livello e competenze",
                "descrizione": "Percentuale di differenza retributiva tra uomini e donne a parità di livello di inquadramento e di competenze.",
                "misurazione": "Raggiunto quando la differenza tra retribuzione media maschile e femminile, a parità di mansione o ruolo, è inferiore al 10% e, come per ogni indicatore, decrescente negli anni successivi",
                "fonte": "Interna",
                "nota": "Dal computo si escludono le somme legate a prestazioni maggiori o diverse, come straordinari, indennità e rimborsi vari.",
                "soglia": "differenza < 10% e decrescente",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "r2", "numero": 2, "punti": 30, "tipo": "quantitativo",
                "testo": "Parità nella percentuale di promozioni annue per genere",
                "descrizione": "Percentuale di promozioni delle donne su base annua, confrontata con quella degli uomini.",
                "misurazione": "Raggiunto quando la % di donne promosse sul totale delle donne in organico è pari alla % di uomini promossi sul totale degli uomini, considerando i diversi livelli funzionali e non i valori assoluti",
                "fonte": "Interna",
                "soglia": "% promosse donne = % promossi uomini, per livello",
                "necessarioFasce": []
            },
            {
                "id": "r3", "numero": 3, "punti": 30, "tipo": "quantitativo",
                "testo": "Parità di accesso alla remunerazione variabile",
                "descrizione": "Percentuale di donne con remunerazione variabile: la parte variabile va corrisposta in modo equo e vanno rese note alle lavoratrici e ai lavoratori procedure e criteri seguiti nelle politiche retributive per questa parte del salario.",
                "misurazione": "Raggiunto quando la % di donne con variabile target sul totale delle donne in organico è pari alla % di uomini con variabile target sul totale degli uomini",
                "fonte": "Interna",
                "soglia": "% donne con variabile = % uomini con variabile",
                "necessarioFasce": []
            },
        ]
    },
    {
        "id": "genitorialita",
        "nome": "Tutela Genitorialità",
        "nomeNorma": "Tutela della genitorialità e conciliazione vita-lavoro",
        "paragrafo": "5.7",
        "prospetto": 8,
        "peso": 20,
        "colore": "#b8873f",
        "icona": "🌱",
        "iconaSvg": "it-star-outline",
        "descrizione": "Verifica la maturità rispetto alle politiche a sostegno della genitorialità nelle diverse forme e alle procedure che facilitano e supportano la presenza anche di donne con figli e figlie in età prescolare.",
        "kpi": [
            {
                "id": "ge1", "numero": 1, "punti": 20, "tipo": "qualitativo",
                "testo": "Servizi dedicati al rientro dopo maternità o paternità",
                "descrizione": "Esistono servizi dedicati al rientro dopo la maternità o la paternità, ad esempio procedure e attività per il rientro al lavoro, accompagnamento individuale (coaching), tempo parziale temporaneo e reversibile su richiesta, lavoro agile, un piano di welfare dedicato o un asilo nido aziendale.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": []
            },
            {
                "id": "ge2", "numero": 2, "punti": 35, "tipo": "qualitativo",
                "testo": "Politiche oltre il CCNL per maternità, paternità e conciliazione vita-lavoro",
                "descrizione": "Esistono politiche, oltre quelle del CCNL di riferimento, dedicate alla tutela della maternità e della paternità e servizi per conciliare i tempi di vita personale e di lavoro, ad esempio congedo di paternità oltre il CCNL, rientro al lavoro, accompagnamento individuale (coaching), tempo parziale reversibile, lavoro agile, welfare dedicato, asilo nido aziendale, programmi volontari per restare in contatto durante il congedo di maternità.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "ge3", "numero": 3, "punti": 25, "tipo": "qualitativo",
                "testo": "Politiche per mantenere i benefici e valorizzare la genitorialità",
                "descrizione": "Esistono politiche per mantenere benefici e iniziative che valorizzino la genitorialità come occasione per acquisire nuove competenze, a vantaggio della persona e dell'organizzazione, e che tutelino il rapporto tra persona e azienda prima, durante e dopo la maternità o la paternità.",
                "misurazione": _QUALITATIVO, "fonte": "Interna",
                "necessarioFasce": [1, 2]
            },
            {
                "id": "ge4", "numero": 4, "punti": 10, "tipo": "quantitativo",
                "testo": "Uomini che fruiscono del congedo di paternità obbligatorio",
                "descrizione": "Rapporto tra gli uomini che hanno effettivamente fruito dei congedi di paternità obbligatori e il totale dei beneficiari potenziali, nei primi dodici anni di vita del bambino.",
                "misurazione": "Considerato progressivamente raggiunto quanto più ci si avvicina al 100%",
                "fonte": "INPS e dati interni",
                "soglia": "valutazione proporzionale al tasso raggiunto (100% = valore pieno)",
                "punteggio": "proporzionale", "interpretazione": _INTERPRETAZIONE_PROGRESSIVA,
                "necessarioFasce": []
            },
            {
                "id": "ge5", "numero": 5, "punti": 10, "tipo": "quantitativo",
                "testo": "Giorni di congedo di paternità obbligatorio fruiti",
                "descrizione": "Rapporto tra il numero medio di giorni di congedo di paternità obbligatorio fruiti e il totale dei giorni potenziali previsti dalla legge.",
                "misurazione": "Considerato progressivamente raggiunto quanto più ci si avvicina al 100%",
                "fonte": "INPS e dati interni",
                "soglia": "valutazione proporzionale al tasso raggiunto (100% = valore pieno)",
                "punteggio": "proporzionale", "interpretazione": _INTERPRETAZIONE_PROGRESSIVA,
                "necessarioFasce": []
            },
        ]
    }
]


def _applica_fasce():
    """Ricava `fasceRichieste` dai dati della norma (`soloFasce`, `necessarioFasce`).

    Fasce 3 e 4: tutti gli indicatori (salvo «applicabile solo a…»). Fasce 1 e 2: solo gli indicatori «necessari».
    """
    for area in AREE:
        for k in area["kpi"]:
            applicabili = k.get("soloFasce", [1, 2, 3, 4])
            k["fasceRichieste"] = [f for f in applicabili if f in (3, 4) or f in k["necessarioFasce"]]


_applica_fasce()


CLUSTER = [
    {"id": 1, "nome": "Micro", "range": "1–9 addetti", "emoji": "🔹"},
    {"id": 2, "nome": "Piccola", "range": "10–49 addetti", "emoji": "🔷"},
    {"id": 3, "nome": "Media", "range": "50–249 addetti", "emoji": "🔶"},
    {"id": 4, "nome": "Grande", "range": "≥ 250 addetti", "emoji": "🟠"},
]

# Parametri di scoring (UNI/PdR 125:2022, §5.1). Unica fonte di verità: li usano
# sia la logica Python di riferimento sia l'esportazione JSON per il frontend statico.
SOGLIA_CERTIFICAZIONE = 60      # score globale minimo (%) per la certificazione
VALUTAZIONI = ["N/V", "No", "Sì"]   # come nella norma: raggiunto (Sì) o non raggiunto (No); "N/V" = non ancora valutato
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

# Indicatori «necessari» per le fasce 1 e 2: UNI/PdR 125:2022, frase che chiude ciascuno dei Prospetti 3-8
# («è considerato necessario il raggiungimento dell'indicatore…»). Non si scrive a mano: deriva da `necessarioFasce`
# di ciascun indicatore, quindi non può divergere da AREE. Per le fasce 1 e 2 sono gli unici indicatori applicati
# (`fasceRichieste`); per le fasce 3 e 4 si applicano tutti, ma nessun indicatore blocca da solo la certificazione:
# conta lo score complessivo >= 60% (§5.1). «Necessario» vale come obbligo di RENDICONTARE (non di ottenere «Sì»):
# decisione C2 del referente del progetto, in docs/conformita-norma.md.
KPI_DA_RENDICONTARE_PER_FASCIA = {
    k["id"]: list(k["necessarioFasce"]) for area in AREE for k in area["kpi"] if k["necessarioFasce"]
}

# Scelte interpretative dello strumento dove la norma è ambigua o silente: le decisioni sono del referente del progetto e
# NON sono state verificate con UNI (dettaglio e storia in docs/conformita-norma.md). Il rapporto le riporta, per le sole
# fasce a cui si applicano, così chi legge sa su quali letture si basa il punteggio.
SCELTE_INTERPRETATIVE = [
    {
        "id": "C2", "fasce": [1, 2],
        "titolo": "«Necessario» vale come obbligo di rendicontare",
        "riferimento": "Frasi che chiudono i Prospetti 3-8 (§5.2-5.7)",
        "testo": "Nelle fasce 1 e 2 la norma indica quali indicatori sono «necessari». Lo strumento li legge come gli indicatori da rendicontare per quella scala dimensionale, non come indicatori che debbano avere esito «Sì»: l'unico criterio di raggiungimento è il punteggio complessivo di almeno il 60%.",
    },
    {
        "id": "C4", "fasce": [1, 2, 3, 4],
        "titolo": "Tendenza anno su anno verificata con i dati dell'anno precedente",
        "riferimento": "Prospetto 6 (opportunità di crescita) e Prospetto 7 (equità remunerativa)",
        "testo": "La norma chiede, per le percentuali di donne sull'organico, tra i dirigenti, tra i responsabili, nella prima linea di riporto e con delega su budget, una crescita anno su anno fino alla parità e, per la differenza retributiva, una differenza decrescente (nella cella della differenza retributiva compare «come per ogni indicatore»). Lo strumento verifica la tendenza solo per questi sei indicatori, confrontando la percentuale propria, non lo scarto dalla media di settore, con il valore dell'anno precedente (da storico o inserito): serve una crescita stretta, salvo parità (50%) già raggiunta; per la differenza retributiva una differenza minore, salvo differenza già nulla. Con la tendenza non rispettata l'indicatore è «No» anche a soglia raggiunta; senza anno precedente la valutazione si sceglie a mano.",
    },
    {
        "id": "C5", "fasce": [3, 4],
        "titolo": "«Pari» letto come «uguale o superiore», sui totali (promozioni e remunerazione variabile)",
        "riferimento": "Prospetto 7, indicatori 2 e 3 (§5.6)",
        "testo": "Per le promozioni e per la remunerazione variabile la norma chiede che la percentuale di donne promosse, o con retribuzione variabile, sia «pari» a quella degli uomini; per le promozioni aggiunge di considerare i diversi livelli funzionali e non il valore assoluto. Lo strumento assegna «Sì» se la percentuale delle donne è uguale o superiore a quella degli uomini, perché un tasso più alto per le donne non è una disparità a loro svantaggio, e confronta i totali dell'organizzazione, non livello per livello: per le promozioni la verifica per livello si fa ripetendo il calcolo e scegliendo la valutazione a mano.",
    },
    {
        "id": "C6", "fasce": [3, 4],
        "titolo": "Organi di amministrazione e controllo: il maggiore tra la quota di legge indicata e 1/3",
        "riferimento": "Prospetto 4, indicatore 5 (§5.3)",
        "testo": "Per la presenza del genere meno rappresentato negli organi di amministrazione e controllo la norma confronta il numero di componenti del genere meno rappresentato con i requisiti normativi di riferimento o, comunque, con 1/3 del consiglio di amministrazione. Lo strumento legge 1/3 come soglia minima in ogni caso e, se chi compila indica una quota di legge più alta, usa quella: la soglia è la maggiore delle due. La quota di legge non è codificata nello strumento: la indica chi compila, sulla normativa vigente (esempio nel campo del calcolatore).",
    },
    {
        "id": "C7", "fasce": [1, 2],
        "titolo": "Punteggio d'area calcolato sugli indicatori applicabili",
        "riferimento": "§5.1 (ponderazione per il peso dell'area)",
        "testo": "La norma pesa ogni indicatore per l'area ma non dice su quale totale si calcola il punteggio d'area quando gli indicatori applicabili sono pochi. Lo strumento divide per i punti degli indicatori applicabili alla fascia: dividendo per i 100 punti dell'area il 60% non sarebbe raggiungibile nelle fasce 1 e 2.",
    },
    {
        "id": "C8", "fasce": [3, 4],
        "titolo": "Punti proporzionali al tasso per i due indicatori sul congedo di paternità",
        "riferimento": "Prospetto 8, indicatori 4 e 5 (§5.7, p. 28); §5.1 (p. 18)",
        "testo": "Per gli uomini che fruiscono del congedo di paternità obbligatorio e per i giorni fruiti la norma parla di raggiungimento progressivo avvicinandosi al 100%, mentre altrove di raggiungimento «o meno» (§5.1), e non dà una formula. Lo strumento assegna punti proporzionali al tasso raggiunto, fino a un massimo del 100%.",
    },
]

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
#   "maggiore_uguale"  -> Sì se v >= soglia_si, altrimenti No
#   "minore"           -> Sì se v <  soglia_si, altrimenti No
#   "minore_uguale"    -> Sì se v <= soglia_si, altrimenti No
# (la norma non prevede «Parziale»: i calcolatori assegnano solo Sì o No)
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
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "nota": "Criterio della norma: almeno +10 punti percentuali rispetto al valore del biennio precedente, fino al raggiungimento della parità. «Sì» se raggiunto, altrimenti «No»."
    },
    "oc3": {
        "label": "Calcola Δ percentuale donne dirigenti (biennale)",
        "inputs": [
            {"name": "perc_dir_corrente", "label": "% donne dirigenti anno corrente", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "perc_dir_precedente", "label": "% donne dirigenti biennio precedente", "type": "float", "min": 0.0, "max": 100.0}
        ],
        "formula": {"tipo": "differenza", "a": "perc_dir_corrente", "b": "perc_dir_precedente"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "nota": "Criterio della norma: almeno +10 punti percentuali rispetto al valore del biennio precedente, fino al raggiungimento della parità. «Sì» se raggiunto, altrimenti «No»."
    },
    "oc5": {
        "label": "Calcola % donne responsabili di unità organizzative",
        "inputs": [
            {"name": "donne_responsabili", "label": "Numero donne responsabili", "type": "int", "min": 0},
            {"name": "totale_responsabili", "label": "Numero totale responsabili", "type": "int", "min": 1},
            {"name": "perc_prec", "label": "% donne tra i responsabili, anno precedente", "type": "float", "min": 0.0, "max": 100.0, "storico": True}
        ],
        "formula": {"tipo": "percentuale", "parte": "donne_responsabili", "totale": "totale_responsabili"},
        "soglia": 40,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 40},
        "tendenza": {
            "etichetta": "% donne responsabili", "direzione": "crescita", "limite": 50.0,
            "corrente": {"tipo": "risultato"}, "precedente": "perc_prec"
        },
        "nota": "Criterio della norma: quota di donne tra i responsabili almeno pari al 40% e comunque in crescita anno su anno fino alla parità. Il calcolatore confronta la quota con quella dell'anno precedente, precompilata dallo storico se c'è: crescita stretta, salvo parità (50%) già raggiunta. «Sì» solo se quota e tendenza sono rispettate, altrimenti «No». Se non c'è un anno precedente, scegli la valutazione a mano."
    },
    "r1": {
        "label": "Calcola gap retributivo per stesso livello/mansione",
        "inputs": [
            {"name": "retr_uomini", "label": "Retribuzione media uomini (€)", "type": "float", "min": 0.0},
            {"name": "retr_donne", "label": "Retribuzione media donne (€)", "type": "float", "min": 0.0},
            {"name": "gap_prec", "label": "Differenza retributiva dell'anno precedente (%)", "type": "float", "storico": True}
        ],
        "formula": {"tipo": "gap_percentuale", "riferimento": "retr_uomini", "confronto": "retr_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "minore", "soglia_si": 10},
        "tendenza": {
            "etichetta": "differenza retributiva", "direzione": "decrescita", "limite": 0.0,
            "corrente": {"tipo": "risultato"}, "precedente": "gap_prec"
        },
        "nota": "Criterio della norma: differenza retributiva inferiore al 10% a parità di mansione/ruolo e decrescente negli anni successivi. Il calcolatore confronta la differenza con quella dell'anno precedente, precompilata dallo storico se c'è: diminuzione stretta, salvo differenza già nulla. «Sì» solo se soglia e tendenza sono rispettate, altrimenti «No». Se non c'è un anno precedente, scegli la valutazione a mano. Dal computo vanno escluse le somme legate a prestazioni maggiori o diverse (straordinari, indennità, rimborsi vari)."
    },
    "ge4": {
        "label": "Calcola tasso di fruizione congedi di paternità obbligatori",
        "inputs": [
            {"name": "padri_fruitori", "label": "Numero padri che hanno fruito del congedo", "type": "int", "min": 0},
            {"name": "padri_potenziali", "label": "Numero totale padri potenziali", "type": "int", "min": 1}
        ],
        "formula": {"tipo": "percentuale", "parte": "padri_fruitori", "totale": "padri_potenziali"},
        "soglia": 100,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100},
        "nota": "La norma considera l'indicatore «progressivamente raggiunto» avvicinandosi al 100% (Prospetto 8, §5.7) ma non dice come tradurlo in punti: per scelta interpretativa dello strumento i punti sono proporzionali al tasso, fino al 100%. Il calcolatore imposta «Sì» al 100% e «No» altrimenti, ma il punteggio usa il tasso."
    },
    "ge5": {
        "label": "Calcola tasso di fruizione giorni di congedo di paternità",
        "inputs": [
            {"name": "giorni_fruiti", "label": "Giorni medi fruiti per padre", "type": "float", "min": 0.0},
            {"name": "giorni_legge", "label": "Giorni previsti dalla legge", "type": "float", "min": 1.0}
        ],
        "formula": {"tipo": "percentuale", "parte": "giorni_fruiti", "totale": "giorni_legge"},
        "soglia": 100,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100},
        "nota": "La norma considera l'indicatore «progressivamente raggiunto» avvicinandosi al 100% (Prospetto 8, §5.7) ma non dice come tradurlo in punti: per scelta interpretativa dello strumento i punti sono proporzionali al tasso, fino al 100%. Il calcolatore imposta «Sì» al 100% e «No» altrimenti, ma il punteggio usa il tasso."
    },
    # --- Indicatori con una sola soglia nel catalogo: il calcolatore assegna Sì o No ---
    "g5": {
        "label": "Calcola la quota del genere meno rappresentato nel CdA / organo di controllo",
        "inputs": [
            {"name": "donne_cda", "label": "Numero di donne nel CdA / organo di controllo", "type": "int", "min": 0},
            {"name": "uomini_cda", "label": "Numero di uomini nel CdA / organo di controllo", "type": "int", "min": 0},
            {"name": "quota_normativa", "label": "Quota prevista dalla normativa applicabile, se c'è (%) — facoltativo", "type": "float", "min": 0.0, "max": 100.0,
             "facoltativo": True, "aiuto": _AIUTO_QUOTA_NORMATIVA}
        ],
        "formula": {"tipo": "quota_minoritaria", "a": "donne_cda", "b": "uomini_cda"},
        "soglia": 100 / 3,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 100 / 3, "soglia_da_input": "quota_normativa"},
        "risultato": "Quota del genere meno rappresentato (%)",
        "nota": "Si considera il genere meno rappresentato (donne o uomini): «Sì» se ha almeno 1/3 dei componenti, altrimenti «No». Se per l'organizzazione vale una quota di legge più alta, indicala nel campo facoltativo: la soglia diventa la maggiore tra 1/3 e quella quota. Lo strumento non conosce le norme applicabili alla singola organizzazione: la quota la indichi tu, sulla normativa vigente."
    },
    "oc2": {
        "label": "Calcola lo scarto delle donne sull'organico rispetto alla media di settore",
        "inputs": [
            {"name": "perc_donne", "label": "% donne sull'organico totale", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "media_settore", "label": "Media di settore (ATECO), % donne sull'organico", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "perc_donne_prec", "label": "% donne sull'organico, anno precedente", "type": "float", "min": 0.0, "max": 100.0, "storico": True}
        ],
        "formula": {"tipo": "differenza", "a": "perc_donne", "b": "media_settore"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla media di settore (punti percentuali)",
        "tendenza": {
            "etichetta": "% donne sull'organico", "direzione": "crescita", "limite": 50.0,
            "corrente": {"tipo": "input", "nome": "perc_donne"}, "precedente": "perc_donne_prec"
        },
        "nota": "«Sì» se lo scarto è di almeno +10 punti percentuali, altrimenti «No». La media di settore va inserita da chi compila. Il Prospetto B.1 non riporta la % di donne sull'organico (ma quella con contratto a tempo indeterminato): usa il dato Istat, Rilevazione sulle Forze di lavoro, per il codice ATECO più disaggregato. La norma richiede anche la crescita anno su anno fino alla parità: il calcolatore la verifica sulla % donne dell'organico (non sullo scarto dalla media), confrontandola con l'anno precedente, precompilato dallo storico se c'è. Crescita stretta, salvo parità (50%) già raggiunta. «Sì» solo se soglia e tendenza sono rispettate. Se non c'è un anno precedente, scegli la valutazione a mano."
    },
    "oc4": {
        "label": "Calcola lo scarto delle donne dirigenti rispetto alla media di settore",
        "inputs": [
            {"name": "perc_dirigenti_donne", "label": "% donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0},
            {"name": "media_settore", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"},
            {"name": "perc_dirigenti_donne_prec", "label": "% donne tra i dirigenti, anno precedente", "type": "float", "min": 0.0, "max": 100.0, "storico": True}
        ],
        "formula": {"tipo": "differenza", "a": "perc_dirigenti_donne", "b": "media_settore"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla media di settore (punti percentuali)",
        "tendenza": {
            "etichetta": "% donne dirigenti", "direzione": "crescita", "limite": 50.0,
            "corrente": {"tipo": "input", "nome": "perc_dirigenti_donne"}, "precedente": "perc_dirigenti_donne_prec"
        },
        "nota": "«Sì» se lo scarto è di almeno +10 punti percentuali, altrimenti «No». La media di settore si precompila dal Prospetto B.1 se scegli il settore ATECO, e si può modificare. La norma richiede anche la crescita anno su anno fino alla parità: il calcolatore la verifica sulla % di donne dirigenti (non sullo scarto dalla media), confrontandola con l'anno precedente, precompilato dallo storico se c'è. Crescita stretta, salvo parità (50%) già raggiunta. «Sì» solo se soglia e tendenza sono rispettate. Se non c'è un anno precedente, scegli la valutazione a mano."
    },
    "oc6": {
        "label": "Calcola lo scarto delle donne nella prima linea di riporto al Vertice",
        "inputs": [
            {"name": "donne_prima_linea", "label": "Numero di donne in riporto diretto al Vertice", "type": "int", "min": 0},
            {"name": "totale_prima_linea", "label": "Numero totale di persone in riporto diretto al Vertice", "type": "int", "min": 1},
            {"name": "media_dirigenti_donne", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"},
            {"name": "perc_prima_linea_prec", "label": "% donne in riporto al Vertice, anno precedente", "type": "float", "min": 0.0, "max": 100.0, "storico": True}
        ],
        "formula": {"tipo": "percentuale_meno_riferimento", "parte": "donne_prima_linea", "totale": "totale_prima_linea", "riferimento": "media_dirigenti_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla % media di dirigenti donne (punti percentuali)",
        "tendenza": {
            "etichetta": "% donne in prima linea", "direzione": "crescita", "limite": 50.0,
            "corrente": {"tipo": "percentuale", "parte": "donne_prima_linea", "totale": "totale_prima_linea"}, "precedente": "perc_prima_linea_prec"
        },
        "nota": "«Sì» se la % di donne in prima linea supera di almeno 10 punti percentuali la % media di dirigenti donne del settore, altrimenti «No». La norma richiede anche la crescita anno su anno fino alla parità: il calcolatore la verifica sulla % di donne in prima linea (non sullo scarto dalla media), confrontandola con l'anno precedente, precompilato dallo storico se c'è. Crescita stretta, salvo parità (50%) già raggiunta. «Sì» solo se soglia e tendenza sono rispettate. Se non c'è un anno precedente, scegli la valutazione a mano."
    },
    "oc7": {
        "label": "Calcola lo scarto delle donne con delega su budget",
        "inputs": [
            {"name": "donne_con_delega", "label": "Numero di donne con delega formale su budget", "type": "int", "min": 0},
            {"name": "totale_con_delega", "label": "Numero totale di persone con delega formale su budget", "type": "int", "min": 1},
            {"name": "media_dirigenti_donne", "label": "Media di settore (ATECO), % donne tra i dirigenti", "type": "float", "min": 0.0, "max": 100.0, "benchmark": "donneDirigenti"},
            {"name": "perc_con_delega_prec", "label": "% donne con delega su budget, anno precedente", "type": "float", "min": 0.0, "max": 100.0, "storico": True}
        ],
        "formula": {"tipo": "percentuale_meno_riferimento", "parte": "donne_con_delega", "totale": "totale_con_delega", "riferimento": "media_dirigenti_donne"},
        "soglia": 10,
        "valutazione": {"confronto": "maggiore_uguale", "soglia_si": 10},
        "risultato": "Scarto rispetto alla % media di dirigenti donne (punti percentuali)",
        "tendenza": {
            "etichetta": "% donne con delega", "direzione": "crescita", "limite": 50.0,
            "corrente": {"tipo": "percentuale", "parte": "donne_con_delega", "totale": "totale_con_delega"}, "precedente": "perc_con_delega_prec"
        },
        "nota": "«Sì» se la % di donne con delega su budget supera di almeno 10 punti percentuali la % media di dirigenti donne del settore, altrimenti «No». La norma richiede anche la crescita anno su anno fino alla parità: il calcolatore la verifica sulla % di donne con delega (non sullo scarto dalla media), confrontandola con l'anno precedente, precompilato dallo storico se c'è. Crescita stretta, salvo parità (50%) già raggiunta. «Sì» solo se soglia e tendenza sono rispettate. Se non c'è un anno precedente, scegli la valutazione a mano."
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
        "nota": "«Sì» se il tasso di promozione delle donne è uguale o superiore a quello degli uomini, altrimenti «No». Il calcolo usa i totali e legge «pari» come «uguale o superiore»; il testo dell'indicatore parla di parità «per livello»: per verificarla livello per livello ripeti il calcolo per ciascun livello e scegli la valutazione a mano."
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
        "nota": "«Sì» se la % di donne con remunerazione variabile è uguale o superiore a quella degli uomini (la norma dice «pari»), altrimenti «No»."
    },
}
