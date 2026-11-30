// frontend/static/js/calcolatori.js
// Porting JavaScript di src/logic/calcolatori.py (logica pura, nessun accesso al DOM).
// La configurazione dichiarativa dei calcolatori sta in kpi-catalog.json ("calcolatori").
// Il comportamento è verificato contro tests/fixtures/calcolatori_golden.json.

const EPS = 1e-9;   // tolleranza sui confronti con la soglia (es. 3 su 9 = 1/3 con il rumore dei decimali)

export function calcolaValore(config, inputs) {
  const f = config.formula;
  switch (f.tipo) {
    case "differenza":
      return inputs[f.a] - inputs[f.b];
    case "percentuale":
      return (inputs[f.parte] / inputs[f.totale]) * 100;
    case "gap_percentuale": {
      const rif = inputs[f.riferimento];
      if (rif <= 0) return 0;
      return ((rif - inputs[f.confronto]) / rif) * 100;
    }
    case "quota_minoritaria":            // % del genere meno rappresentato sul totale
      return (Math.min(inputs[f.a], inputs[f.b]) / (inputs[f.a] + inputs[f.b])) * 100;
    case "percentuale_meno_riferimento": // % calcolata da due conteggi, meno un valore di riferimento
      return (inputs[f.parte] / inputs[f.totale]) * 100 - inputs[f.riferimento];
    case "differenza_di_percentuali":    // (parte_a/totale_a - parte_b/totale_b) in punti percentuali
      return (inputs[f.parte_a] / inputs[f.totale_a] - inputs[f.parte_b] / inputs[f.totale_b]) * 100;
    default:
      throw new Error(`Tipo di formula sconosciuto: ${f.tipo}`);
  }
}

/** `soglia_parziale` è facoltativa: se manca, il calcolatore non assegna mai «Parziale». */
export function valuta(config, valore) {
  const v = config.valutazione;
  const parziale = v.soglia_parziale;
  const haParziale = parziale !== undefined && parziale !== null;
  if (v.confronto === "maggiore_uguale") {
    if (valore >= v.soglia_si - EPS) return "Sì";
    return haParziale && valore >= parziale - EPS ? "Parziale" : "No";
  }
  if (v.confronto === "minore") {
    if (valore < v.soglia_si) return "Sì";
    return haParziale && valore < parziale ? "Parziale" : "No";
  }
  if (v.confronto === "minore_uguale") {
    if (valore <= v.soglia_si + EPS) return "Sì";
    return haParziale && valore <= parziale + EPS ? "Parziale" : "No";
  }
  throw new Error(`Tipo di confronto sconosciuto: ${v.confronto}`);
}

function mancante(x) {
  return x === undefined || x === null || x === "" || Number.isNaN(x);
}

/**
 * Esegue il calcolatore di un KPI.
 * Restituisce { valore, valutazione }, oppure null se il KPI non ha un calcolatore,
 * se manca almeno un input o se il calcolo non è definito (es. divisione per zero).
 */
export function calcolaKpi(catalogo, kpiId, inputs) {
  const config = catalogo.calcolatori[kpiId];
  if (!config) return null;
  if (config.inputs.some((i) => mancante(inputs[i.name]))) return null;
  const valore = calcolaValore(config, inputs);
  if (!Number.isFinite(valore)) return null;
  return { valore, valutazione: valuta(config, valore) };
}

/**
 * Descrive il calcolo fatto con un calcolatore, per il rapporto: dati inseriti, risultato e se la valutazione
 * indicata è stata scelta a mano (diversa da quella calcolata). Restituisce null se il calcolo non è completo.
 */
export function descriviCalcolo(catalogo, kpiId, inputs, valutazione) {
  const cfg = catalogo.calcolatori[kpiId];
  if (!cfg || !inputs) return null;
  const r = calcolaKpi(catalogo, kpiId, inputs);
  if (!r) return null;
  return {
    dati: cfg.inputs.map((i) => ({ etichetta: i.label, valore: inputs[i.name] })),
    etichetta: cfg.risultato ?? "Valore calcolato",
    valore: r.valore,
    valutazione: r.valutazione,
    sceltaAMano: Boolean(valutazione) && valutazione !== "N/V" && valutazione !== r.valutazione,
  };
}
