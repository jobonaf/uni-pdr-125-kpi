# Conformità del catalogo alla UNI/PdR 125:2022

Verifica del catalogo (`src/data/kpi_catalog.py`) rispetto al testo della prassi di riferimento UNI/PdR 125:2022, pubblicata il 16 marzo 2022
e distribuita gratuitamente da UNI. Il foglio Excel «Indicatori UNI/PdR 125:2022» contiene gli stessi Prospetti 3–8 del PDF, senza regole in più.
I dati della norma sono trascritti in `tests/fixtures/uni_pdr_125_prospetti.json` e `tests/fixtures/prospetto_b1.json`, **indipendenti dal catalogo**:
`tests/test_conformita_norma.py` e `tests/test_ateco.py` li confrontano con il catalogo a ogni modifica.

## 1. Cosa coincide con la norma (verificato dai test)

- Soglia di certificazione del **60%** sullo score complessivo e le quattro fasce (1–9, 10–49, 50–249, 250 e oltre addetti).
- **Peso** delle sei aree (15, 15, 10, 20, 20, 20: somma 100), **punti** e **tipologia** (qualitativo/quantitativo) di tutti i 33 indicatori.
- Gli indicatori **«necessari»** per le fasce 1 e 2 e quelli applicabili alle fasce 3 e 4, comprese le coppie oc1/oc2 e oc3/oc4 che la norma dichiara «applicabili solo» a fasce diverse. In `kpi_catalog.py` si scrivono solo questi dati della norma (`necessarioFasce`, `soloFasce`): `fasceRichieste` e `KPI_DA_RENDICONTARE_PER_FASCIA` ne **derivano**, quindi non possono contraddirla.
- **Numero** dell'indicatore nel prospetto, **modalità di misurazione** (Sì/No o regola quantitativa), **fonte** dei dati (Interna, Istat, INPS e dati interni, normativa) e, dove c'è, la **nota** del prospetto; per ogni area il paragrafo, il prospetto e il nome ufficiale. I testi sono una sintesi con parole nostre: per il testo ufficiale vale la prassi.
- Le soglie dei calcolatori dove la norma ne dà una: g5 (1/3), oc1–oc4 e oc6–oc7 (+10 punti percentuali), oc5 (40%), r1 (< 10%), r2 e r3 (parità), ge4 e ge5 (100%).

## 2. Scostamenti e decisioni aperte

| ID | Cosa dice la norma | Cosa fa lo strumento | Decisione da prendere |
|---|---|---|---|
| **C1** | Per la fascia 2 sono «necessari» solo alcuni indicatori (Cultura 1, 3, 5; Governance 1, 2; HR 1, 4, 6; Crescita 1, 3; Equità 1; Genitorialità 2, 3) e per le fasce 1 e 2 «sono previste semplificazioni» (§5.1) | **Risolta:** il catalogo è stato riscritto sui Prospetti 3–8 e `fasceRichieste` si ricava dai dati della norma (`soloFasce`, `necessarioFasce`). Prima la fascia 2 applicava anche **c2, g5 e oc5**: ora no, e il massimo punti di ogni area in fascia 2 coincide con la somma dei necessari (50 in Cultura, Governance e Crescita) | Nessuna. Resta il significato di «necessario» (C2) e di score nelle fasce 1 e 2 (C7) |
| **C2** | Dopo ciascun prospetto, per le fasce 1 e 2, la norma dice che «è considerato necessario il raggiungimento» di certi indicatori | **Risolta per decisione del referente del progetto (dicembre 2026):** «necessario» indica **che cosa va rendicontato** a seconda della dimensione dell'organizzazione, non un esito che l'indicatore debba avere. Lo scopo di quelle frasi è fissare le diverse necessità di rendicontazione per scala dimensionale; l'**unico criterio di raggiungimento resta il 60%** sullo score complessivo. Nessun indicatore blocca da solo la certificazione. Lo strumento si comporta già così e non è stato chiesto un parere a UNI | Nessuna. Se UNI o un organismo di certificazione dovessero precisare diversamente, si riaprirebbe la questione |
| **C3** | Gli indicatori qualitativi si misurano come **presenza / non presenza**; i quantitativi come soglia raggiunta o no | **Risolta:** «Parziale» (metà dei punti, e le soglie «Parziale» di oc1, oc3, oc5, r1, ge4, ge5) **non è nella norma** ed è stato tolto: valgono solo «Sì» e «No». Un «Parziale» presente in un file precedente torna «Non valutato» all'apertura, con un avviso | Nessuna: scelta l'opzione «togliere». Resta aperto il caso di ge4 e ge5 (C8) |
| **C4** | **Prospetto 6, indicatori 2 e 4–7:** soglia **e** crescita anno su anno «fino al raggiungimento della parità»; **Prospetto 7, indicatore 1:** differenza retributiva sotto il 10% e decrescente negli anni successivi (nella cella compare anche «come per ogni indicatore») | **Risolta per decisione del referente del progetto (dicembre 2026), con letture dello strumento non verificate con UNI:** la tendenza **cambia l'esito** («Sì» solo con soglia e tendenza) e si verifica con il valore dell'anno precedente, richiesto dal calcolatore e **precompilato dallo storico** (la voce dell'anno − 1 conserva ora `calc_data`). Letture: si confronta la **percentuale propria**, non lo scarto dalla media di settore; la crescita deve essere **stretta**, salvo **parità (50%)** già raggiunta; per r1 la differenza deve diminuire, salvo che sia già nulla; la tendenza è verificata solo per questi sei indicatori. Senza anno precedente non c'è esito e la valutazione si sceglie a mano | Se UNI chiarisse la parità, la crescita stretta o «come per ogni indicatore», si cambiano i `limite` e le direzioni nel blocco `tendenza` |
| **C5** | r2 e r3: percentuali «pari» tra donne e uomini, r2 «per livello funzionale» | Si assegna «Sì» se il tasso delle donne è uguale **o superiore**; il confronto usa i totali | Confermare «uguale o superiore» e se serve il confronto per livello |
| **C6** | g5: quota di genere pari ai requisiti normativi di riferimento o comunque a 1/3 del CdA | Soglia di 1/3; se vale un requisito normativo diverso (ad esempio per le quotate) si valuta a mano | — |
| **C7** | Associa a ogni indicatore un punteggio ponderato per il peso dell'area, ma non dice su quale totale si calcola lo score d'area nelle fasce 1 e 2, dove si applicano pochi indicatori | **Risolta per decisione del referente del progetto (dicembre 2026):** score d'area = punti ottenuti / punti degli indicatori **applicabili alla fascia**; contributo = score × peso dell'area. È l'unica lettura per cui il 60% è raggiungibile: dividendo per i 100 punti dell'area, chi raggiunge tutti gli indicatori necessari arriverebbe al 35,25% in fascia 1 e al 50,5% in fascia 2 (calcolo ripetuto dai test) | Nessuna |
| **C8** | **Prospetto 8 (§5.7, p. 28), indicatori 4 e 5 (ge4, ge5):** la frase «I KPI si considerano progressivamente raggiunti quanto più si avvicinano al 100%» è nella colonna «Modalità di misurazione». Il §5.1 (p. 18) parla invece di un punteggio il cui raggiungimento «o meno» è ponderato per il peso dell'area, quindi in modo binario. La norma non dà una formula | **Risolta con una scelta interpretativa (referente del progetto, dicembre 2026, non verificata con UNI):** per ge4 e ge5 i punti sono **proporzionali al tasso raggiunto**, con tasso limitato a 0–100% (90% = 90% dei punti). Le alternative erano «Sì» solo al 100% e una soglia convenzionale. Il tasso sta in `percentuale`; la valutazione ne deriva («Sì» al 100%, altrimenti «No»). Tracciata in `SCELTE_INTERPRETATIVE`, in `interpretazione` di ge4 e ge5, nelle note dei calcolatori e nella sezione «Scelte interpretative» del rapporto | Se UNI o un organismo di certificazione indicassero un'altra regola basta cambiare `punteggio` (assente = «Sì» o «No») nel catalogo |

Le bozze delle issue per C5 e C6 (C1, C2, C3, C4, C7 e C8 sono risolte; con opzioni, proposta e criteri di accettazione) sono in `issues/conformita-norma/`; si creano su GitHub con `bash scripts/crea_issue_conformita.sh` (serve la GitHub CLI `gh`).

## 3. Appendice B e benchmark ATECO (issue #19)

Il Prospetto B.1 riporta, per i dodici settori del Prospetto 2, tre valori di **esempio**: % donne con contratto a tempo indeterminato (2017),
% donne dirigenti (2017) e differenziale retributivo di genere (2018). Lo strumento li usa così:

- **oc4, oc6, oc7**: la «media di settore» delle donne dirigenti si precompila dal Prospetto B.1 quando si sceglie il settore ATECO; si può modificare, e il valore usato compare nel rapporto.
- **oc2**: il Prospetto B.1 non ha la % di donne sull'organico (ha quella con contratto a tempo indeterminato), quindi **non si precompila**; la nota rinvia ai dati Istat (Rilevazione sulle Forze di lavoro).
- **Settori «N.A.»** (A Agricoltura, O Pubblica amministrazione): nessun valore, va inserito a mano.
- La norma dice che il benchmark si aggiorna ogni anno con i dati Istat: i valori del Prospetto B.1 sono quindi **esempi del 2017**, e l'interfaccia lo dichiara.
- **Incongruenza della norma:** nel Prospetto B.1 i codici di H e I sono scambiati rispetto al Prospetto 2 (B.1: H = 5, I = 6; Prospetto 2: I = 05, H = 06). Lo strumento identifica i settori con le **lettere** e usa i codici del Prospetto 2.

## 4. Altre indicazioni della norma, non realizzate

- Il documento non si applica alle partite IVA senza dipendenti.
- Monitoraggio annuale e verifica ogni due anni; la certificazione si rivaluta ogni due anni (§5.1, §5.2).
- Il «modello di calcolo è dinamico»: la media per codice ATECO cambia ogni anno.
