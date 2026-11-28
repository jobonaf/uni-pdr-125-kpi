# Dismissione dell'app Streamlit

**Decisione:** il frontend statico (Bootstrap Italia, pubblicato su GitHub Pages) sostituisce l'app Streamlit.
Non si attende un confronto di prestazioni: conta la parità di funzioni e la conformità alle Linee guida AgID.
La versione Streamlit resta consultabile nel tag `v0.2.0`.

## Parità di funzioni

| Funzione dell'app Streamlit | Frontend | Note |
|---|---|---|
| Dati dell'organizzazione (nome, settore, anno, fascia) | ✅ | con spiegazioni (i) e fascia scelta con spunta |
| Compilazione per area | ✅ | elenco delle aree con stato, «Area N di M», avanti/indietro |
| Descrizione estesa dell'indicatore | ✅ | sempre visibile, accanto a valutazione e note |
| Calcolatori dei 6 indicatori quantitativi | ✅ | stessa logica, verificata con fixture condivise |
| Punteggio complessivo e soglia di certificazione | ✅ | |
| Punteggio per area | ✅ | barre con valori; **manca la tabella** dei punteggi per area |
| Indicatori da rendicontare non ancora compilati | ⚠️ | il frontend mostra solo il **conteggio**, Streamlit anche l'elenco |
| Grafico radar | ❌ | da realizzare, con alternativa testuale accessibile |
| Distribuzione delle valutazioni (torta) | ❌ | da realizzare, con alternativa testuale accessibile |
| Confronto tra anni (metriche, andamento, tabelle per area e indicatore) | ✅ | in più: lo storico resta salvato nel browser |
| Salvataggio e caricamento del file | ✅ | stesso formato; in più l'import è validato |
| Rapporto stampabile | ✅ | |
| Avanzamento per area (barra laterale) | ✅ | integrato nell'elenco delle aree |

Funzioni presenti solo nel frontend: funziona senza server e offline, storico persistente, import validato,
icone di aiuto, test di accessibilità automatici, interfaccia in italiano senza parole inglesi.

## Percorso

1. **Parità** (prima di rimuovere Streamlit): radar, distribuzione delle valutazioni, elenco degli indicatori da rendicontare, tabella dei punteggi per area.
2. **Annuncio**: avviso di deprecazione nel README (fatto) e rinvio alla versione online.
3. **Rimozione**: eliminare `streamlit_app.py`, `src/ui/`, i test di interfaccia Streamlit e le dipendenze `streamlit`, `plotly`, `pandas` e `numpy` da `requirements.txt` ed `environment.yml`; rilasciare la versione 0.3.0.
4. **Cosa resta di Python**: `src/data/kpi_catalog.py` (sorgente del catalogo, da cui si genera il JSON) e `src/logic/` (implementazione di riferimento con cui si confrontano i test JavaScript).
   Se in futuro il catalogo diventasse un JSON modificato a mano, anche questi moduli si potrebbero eliminare, perdendo però i commenti del catalogo e l'oracolo dei test.
