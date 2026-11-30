import { test } from "node:test";
import assert from "node:assert/strict";
import { puntiRadar, distribuzioneValutazioni } from "../static/js/grafici.js";
import { initKpiValues, kpiApplicabile } from "../static/js/scoring.js";
import { catalogo } from "./helpers.js";

const vicino = (a, b) => Math.abs(a - b) < 1e-9;

test("puntiRadar: primo asse in alto, senso orario, valore 0 al centro", () => {
  const p = puntiRadar([100, 100, 100, 100], 10, [50, 50]);
  assert.ok(vicino(p[0][0], 50) && vicino(p[0][1], 40));   // in alto
  assert.ok(vicino(p[1][0], 60) && vicino(p[1][1], 50));   // a destra
  assert.ok(vicino(p[2][0], 50) && vicino(p[2][1], 60));   // in basso
  const z = puntiRadar([0, 50], 10, [5, 5]);
  assert.deepEqual(z[0], [5, 5]);
  assert.ok(vicino(z[1][0], 5) && vicino(z[1][1], 10));   // 50% sull'asse in basso (due assi: alto e basso)
});

test("puntiRadar: valori fuori scala limitati a 0–100", () => {
  const [a, b] = puntiRadar([250, -30], 10);
  assert.ok(vicino(Math.hypot(...a), 10) && vicino(Math.hypot(...b), 0));
});

test("distribuzioneValutazioni: somma = indicatori applicabili, valori non validi come N/V", () => {
  for (const fascia of [1, 2, 3, 4]) {
    const kv = initKpiValues(catalogo);
    const applicabili = catalogo.aree.flatMap((a) => a.kpi).filter((k) => kpiApplicabile(k, fascia));
    kv[applicabili[0].id].valore = "Sì"; kv[applicabili[1].id].valore = "Parziale"; kv[applicabili[2].id].valore = "boh";
    const d = distribuzioneValutazioni(catalogo, kv, fascia);
    assert.equal(Object.values(d).reduce((x, y) => x + y, 0), applicabili.length);
    assert.equal(d["Sì"], 1); assert.equal(d["Parziale"], 1); assert.equal(d["N/V"], applicabili.length - 2);
  }
});
