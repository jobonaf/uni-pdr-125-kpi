import { test } from "node:test";
import assert from "node:assert/strict";
import { calcolaValore, valuta, calcolaKpi } from "../static/js/calcolatori.js";
import { catalogo, caricaJson } from "./helpers.js";

const golden = caricaJson("tests", "fixtures", "calcolatori_golden.json");

test("calcolatori: stesso risultato dell'implementazione originale (fixture golden)", () => {
  let n = 0;
  for (const [kpiId, casi] of Object.entries(golden)) {
    const config = catalogo.calcolatori[kpiId];
    assert.ok(config, `calcolatore ${kpiId} assente dal catalogo`);
    for (const c of casi) {
      const valore = calcolaValore(config, c.inputs);
      assert.ok(
        Math.abs(valore - c.valore) <= 1e-9,
        `${kpiId} ${JSON.stringify(c.inputs)}: atteso ${c.valore}, ottenuto ${valore}`
      );
      assert.equal(valuta(config, valore), c.valutazione, `${kpiId} ${JSON.stringify(c.inputs)}`);
      n += 1;
    }
  }
  assert.ok(n > 600);
});

test("calcolaKpi: esempi", () => {
  const r1 = calcolaKpi(catalogo, "r1", { retr_uomini: 30000, retr_donne: 27000, gap_prec: 20 });
  assert.ok(Math.abs(r1.valore - 10) < 1e-9);
  assert.equal(r1.valutazione, "No");                                                   // «inferiore al 10%»: 10 non basta
  assert.equal(calcolaKpi(catalogo, "r1", { retr_uomini: 30000, retr_donne: 28000, gap_prec: 20 }).valutazione, "Sì");
  const oc5 = calcolaKpi(catalogo, "oc5", { donne_responsabili: 4, totale_responsabili: 10, perc_prec: 30 });
  assert.equal(oc5.valutazione, "Sì");
});

test("calcolaKpi: null con input mancanti, KPI senza calcolatore o divisione per zero", () => {
  assert.equal(calcolaKpi(catalogo, "oc5", { donne_responsabili: 4 }), null);
  assert.equal(calcolaKpi(catalogo, "oc5", { donne_responsabili: 4, totale_responsabili: "" }), null);
  assert.equal(calcolaKpi(catalogo, "oc5", { donne_responsabili: 4, totale_responsabili: NaN }), null);
  assert.equal(calcolaKpi(catalogo, "oc5", { donne_responsabili: 4, totale_responsabili: 0 }), null);
  assert.equal(calcolaKpi(catalogo, "c1", {}), null);
});


import { descriviCalcolo } from "../static/js/calcolatori.js";

test("descriviCalcolo: dati inseriti, risultato e valutazione scelta a mano", () => {
  const inputs = { perc_donne: 45, media_settore: 33, perc_donne_prec: 40 };
  const c = descriviCalcolo(catalogo, "oc2", inputs, "Sì");
  assert.deepEqual(c.dati.map((d) => d.valore), [45, 33, 40]);
  assert.equal(c.tendenza, "% donne sull'organico: 45% contro 40% dell'anno precedente → crescita rispettata");
  assert.equal(c.etichetta, "Scarto rispetto alla media di settore (punti percentuali)");
  assert.ok(Math.abs(c.valore - 12) < 1e-9 && c.valutazione === "Sì" && c.sceltaAMano === false);
  assert.equal(descriviCalcolo(catalogo, "oc2", inputs, "Parziale").sceltaAMano, true);   // valutazione diversa da quella calcolata
  assert.equal(descriviCalcolo(catalogo, "oc2", inputs, "N/V").sceltaAMano, false);
});

test("descriviCalcolo: null se il calcolo non è completo o non definito", () => {
  assert.equal(descriviCalcolo(catalogo, "oc2", { perc_donne: 45 }, "Sì"), null);
  assert.equal(descriviCalcolo(catalogo, "oc2", { perc_donne: 45, media_settore: 33 }, "Sì"), null);   // manca l'anno precedente
  assert.equal(descriviCalcolo(catalogo, "g5", { donne_cda: 0, uomini_cda: 0 }, "Sì"), null);   // totale a zero
  assert.equal(descriviCalcolo(catalogo, "c1", { x: 1 }, "Sì"), null);                          // indicatore senza calcolatore
  assert.equal(descriviCalcolo(catalogo, "oc2", undefined, "Sì"), null);
});
