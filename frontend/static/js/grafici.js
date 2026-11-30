// frontend/static/js/grafici.js — dati per i grafici della pagina «Il tuo punteggio» (logica pura, nessun DOM).
import { kpiApplicabile } from "./scoring.js";

/** Vertici di un radar: un asse per valore (0–100), il primo in alto, in senso orario. */
export function puntiRadar(valori, raggio = 100, centro = [0, 0]) {
  const n = valori.length;
  return valori.map((v, i) => {
    const angolo = -Math.PI / 2 + (2 * Math.PI * i) / n;
    const r = (Math.max(0, Math.min(100, v)) / 100) * raggio;
    return [centro[0] + r * Math.cos(angolo), centro[1] + r * Math.sin(angolo)];
  });
}

/** Numero di indicatori applicabili alla fascia per ciascuna valutazione (valori non validi contano come N/V). */
export function distribuzioneValutazioni(catalogo, kpiValues, fascia) {
  const conteggio = Object.fromEntries(catalogo.scoring.valutazioni.map((v) => [v, 0]));
  for (const area of catalogo.aree) {
    for (const k of area.kpi) {
      if (!kpiApplicabile(k, fascia)) continue;
      const v = kpiValues[k.id]?.valore;
      conteggio[v in conteggio ? v : "N/V"] += 1;
    }
  }
  return conteggio;
}
