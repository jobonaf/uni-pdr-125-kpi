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

/** Valutazione come nella norma: «Sì» se la soglia è raggiunta, altrimenti «No» (nessun «Parziale»). */
export function sogliaEffettiva(config, inputs = {}) {
  const v = config.valutazione;
  const indicata = v.soglia_da_input ? inputs[v.soglia_da_input] : undefined;
  return indicata === undefined || indicata === null || indicata === "" ? v.soglia_si : Math.max(v.soglia_si, indicata);
}

/** Come `soglia_effettiva`: la soglia «Sì», o la maggiore tra la soglia e l'input facoltativo (g5, scelta C6). */
export function valuta(config, valore, inputs = {}) {
  const v = config.valutazione, soglia = sogliaEffettiva(config, inputs);
  if (v.confronto === "maggiore_uguale") return valore >= soglia - EPS ? "Sì" : "No";
  if (v.confronto === "minore") return valore < soglia ? "Sì" : "No";
  if (v.confronto === "minore_uguale") return valore <= soglia + EPS ? "Sì" : "No";
  throw new Error(`Tipo di confronto sconosciuto: ${v.confronto}`);
}

/** Valore dell'anno corrente da confrontare con quello dell'anno precedente (blocco `tendenza`): un input, il risultato o una formula. */
export function valoreTendenza(config, inputs) {
  const c = config.tendenza.corrente;
  if (c.tipo === "input") return inputs[c.nome];
  if (c.tipo === "risultato") return calcolaValore(config, inputs);
  return calcolaValore({ formula: c }, inputs);
}

/**
 * Tendenza anno su anno (scelta C4); null se il calcolatore non la prevede. Crescita: rispettata se il valore supera quello
 * dell'anno precedente o ha già raggiunto la parità (`limite`); decrescita: se è minore o ha già raggiunto il `limite`.
 */
export function valutaTendenza(config, inputs) {
  const t = config.tendenza;
  if (!t) return null;
  const corrente = valoreTendenza(config, inputs), precedente = inputs[t.precedente];
  let rispettata;
  if (t.direzione === "crescita") rispettata = corrente > precedente + EPS || corrente >= t.limite - EPS;
  else if (t.direzione === "decrescita") rispettata = corrente < precedente - EPS || corrente <= t.limite + EPS;
  else throw new Error(`Direzione sconosciuta: ${t.direzione}`);
  return { corrente, precedente, direzione: t.direzione, limite: t.limite, rispettata };
}

/** Testo per l'utente: «% donne: 45% contro 38% dell'anno precedente: crescita rispettata». */
export function descriviTendenza(config, tendenza) {
  const n = (x) => `${Math.round(x * 10) / 10}%`;
  const crescita = tendenza.direzione === "crescita";
  const esito = tendenza.rispettata ? (crescita ? "crescita rispettata" : "diminuzione rispettata") : (crescita ? "crescita non rispettata" : "diminuzione non rispettata");
  const gia = tendenza.rispettata && (crescita ? tendenza.corrente <= tendenza.precedente + EPS : tendenza.corrente >= tendenza.precedente - EPS)
    ? (crescita ? " (parità già raggiunta)" : " (nessuna differenza)") : "";
  return `${config.tendenza.etichetta}: ${n(tendenza.corrente)} contro ${n(tendenza.precedente)} dell'anno precedente → ${esito}${gia}`;
}

/**
 * Valore dell'anno precedente per un calcolatore con tendenza, ricavato dalla voce di storico dell'anno − 1 (che conserva i dati
 * del calcolatore). Precisione piena (niente arrotondamenti, per non trasformare due rapporti uguali in una «crescita»).
 * null se non c'è la voce, mancano i dati o il calcolo non è definito.
 */
export function valorePrecedenteDaStorico(catalogo, kpiId, storico, anno) {
  const cfg = catalogo.calcolatori[kpiId];
  if (!cfg?.tendenza) return null;
  const dati = (storico ?? []).find((e) => e.azienda.anno === anno - 1)?.calc_data?.[kpiId];
  if (!dati) return null;
  const v = valoreTendenza(cfg, dati);
  return Number.isFinite(v) ? v : null;
}

function mancante(x) {
  return x === undefined || x === null || x === "" || Number.isNaN(x);
}

/**
 * Esegue il calcolatore di un KPI.
 * Restituisce { valore, valutazione, soglia, tendenza }, oppure null se il KPI non ha un calcolatore, se manca almeno
 * un input (compreso il valore dell'anno precedente, dove la norma chiede la tendenza) o se il calcolo non è definito
 * (es. divisione per zero). `soglia` è l'esito della sola soglia; `tendenza` è null dove non è prevista; la
 * valutazione è «Sì» solo se la soglia è raggiunta e la tendenza, dove prevista, è rispettata.
 */
export function calcolaKpi(catalogo, kpiId, inputs) {
  const config = catalogo.calcolatori[kpiId];
  if (!config) return null;
  if (config.inputs.some((i) => !i.facoltativo && mancante(inputs[i.name]))) return null;
  const valore = calcolaValore(config, inputs);
  if (!Number.isFinite(valore)) return null;
  const soglia = valuta(config, valore, inputs);
  const tendenza = valutaTendenza(config, inputs);
  if (tendenza && !Number.isFinite(tendenza.corrente)) return null;
  return { valore, valutazione: soglia === "Sì" && (!tendenza || tendenza.rispettata) ? "Sì" : "No", soglia, tendenza };
}

/** Testo sulla soglia applicata quando dipende da un requisito di legge indicato (g5); null altrimenti. */
export function descriviSoglia(config, inputs) {
  const nome = config.valutazione.soglia_da_input;
  if (!nome || mancante(inputs[nome])) return null;
  const n = (x) => `${Math.round(x * 10) / 10}%`;
  return `soglia applicata ${n(sogliaEffettiva(config, inputs))} (la maggiore tra ${n(config.valutazione.soglia_si)} e la quota di legge indicata, ${n(inputs[nome])})`;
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
    dati: cfg.inputs.filter((i) => !i.facoltativo || !mancante(inputs[i.name])).map((i) => ({ etichetta: i.label, valore: inputs[i.name] })),
    soglia: descriviSoglia(cfg, inputs),
    etichetta: cfg.risultato ?? "Valore calcolato",
    valore: r.valore,
    valutazione: r.valutazione,
    tendenza: r.tendenza ? descriviTendenza(cfg, r.tendenza) : null,
    sceltaAMano: Boolean(valutazione) && valutazione !== "N/V" && valutazione !== r.valutazione,
  };
}
