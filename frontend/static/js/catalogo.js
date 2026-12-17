// frontend/static/js/catalogo.js — letture del catalogo (logica pura). Porting di src/logic/catalogo.py.
export function trovaKpi(catalogo, id) {
  for (const area of catalogo.aree) for (const k of area.kpi) if (k.id === id) return k;
  return null;
}

/** [2] → "2", [1, 2] → "1–2", [1, 3] → "1, 3". */
export function formattaFasce(fasce) {
  const f = [...fasce].sort((a, b) => a - b);
  if (f.length === 1) return String(f[0]);
  if (f.every((x, i) => x === f[0] + i)) return `${f[0]}–${f[f.length - 1]}`;
  return f.join(", ");
}

/** Nota per gli indicatori di una coppia mutuamente esclusiva (oc1/oc2, oc3/oc4); null per gli altri. */
export function notaEquivalente(catalogo, kpi) {
  const altro = kpi.equivalente ? trovaKpi(catalogo, kpi.equivalente) : null;
  if (!altro) return null;
  const confronto = Math.min(...altro.fasceRichieste) >= 3 ? "confronto con la media di settore" : "confronto con il biennio precedente";
  return `Applicabile alle organizzazioni di fascia ${formattaFasce(kpi.fasceRichieste)} — per fascia ${formattaFasce(altro.fasceRichieste)} vedi l'indicatore equivalente (${confronto})`;
}

/** Voce ATECO (Prospetto 2) con l'id dato (ad esempio "J" o "B-E"), o null. */
export function trovaAteco(catalogo, id) {
  return catalogo.ateco.find((x) => x.id === id) ?? null;
}

/** Valore di esempio del Prospetto B.1 per il settore (percentuale), o null se il settore non c'è o la norma riporta «N.A.». */
export function benchmarkAteco(catalogo, id, chiave) {
  return trovaAteco(catalogo, id)?.[chiave] ?? null;
}
