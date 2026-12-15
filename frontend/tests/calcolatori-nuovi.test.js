import { test } from "node:test";
import assert from "node:assert/strict";
import { calcolaKpi, valuta, sogliaEffettiva, descriviSoglia, descriviCalcolo } from "../static/js/calcolatori.js";
import { catalogo, caricaJson } from "./helpers.js";

const golden = caricaJson("tests", "fixtures", "calcolatori_nuovi_golden.json");   // generato dal Python

test("calcolatori nuovi (g5, oc2, oc4, oc6, oc7, r2, r3): stessi risultati del Python su tutti i casi", () => {
  let n = 0;
  for (const [kpiId, casi] of Object.entries(golden)) {
    for (const c of casi) {
      const r = calcolaKpi(catalogo, kpiId, c.inputs);
      if (c.risultato === null) assert.equal(r, null, `${kpiId} ${JSON.stringify(c.inputs)}`);
      else {
        assert.ok(r, `${kpiId} ${JSON.stringify(c.inputs)}: atteso un risultato`);
        assert.ok(Math.abs(r.valore - c.risultato[0]) < 1e-9, `${kpiId} ${JSON.stringify(c.inputs)}: ${r.valore} ≠ ${c.risultato[0]}`);
        assert.equal(r.valutazione, c.risultato[1], `${kpiId} ${JSON.stringify(c.inputs)}`);
      }
      n += 1;
    }
  }
  assert.ok(n > 350);
});

test("calcolati a mano: g5 sulla soglia di 1/3, oc2 sulla soglia di +10, r2 con tassi uguali", () => {
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 3, uomini_cda: 6 }).valutazione, "Sì");
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 2, uomini_cda: 6 }).valutazione, "No");
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 0, uomini_cda: 0 }), null);
  assert.equal(calcolaKpi(catalogo, "oc2", { perc_donne: 43, media_settore: 33, perc_donne_prec: 0 }).valutazione, "Sì");
  assert.equal(calcolaKpi(catalogo, "oc2", { perc_donne: 42.5, media_settore: 33, perc_donne_prec: 0 }).valutazione, "No");
  const r2 = calcolaKpi(catalogo, "r2", { promossi_uomini: 1, totale_uomini: 3, promosse_donne: 2, totale_donne: 6 });
  assert.ok(Math.abs(r2.valore) < 1e-9 && r2.valutazione === "Sì");
});

test("valuta assegna solo Sì o No (la norma non prevede «Parziale») e nessun calcolatore ha una soglia parziale", () => {
  for (const [kpiId, cfg] of Object.entries(catalogo.calcolatori)) assert.equal(cfg.valutazione.soglia_parziale, undefined, kpiId);
  const config = { valutazione: { confronto: "minore_uguale", soglia_si: 0 } };
  assert.deepEqual([-1, 0, 3, 6].map((x) => valuta(config, x)), ["Sì", "Sì", "No", "No"]);
  for (const casi of Object.values(golden)) for (const c of casi) if (c.risultato) assert.ok(["Sì", "No"].includes(c.risultato[1]));
});

test("tutti i 13 indicatori quantitativi del catalogo hanno un calcolatore", () => {
  const quantitativi = catalogo.aree.flatMap((a) => a.kpi).filter((k) => k.tipo === "quantitativo").map((k) => k.id);
  assert.equal(quantitativi.length, 13);
  for (const id of quantitativi) assert.ok(catalogo.calcolatori[id], id);
});

test("g5: quota di legge facoltativa (scelta C6), come in Python", () => {
  const senza = calcolaKpi(catalogo, "g5", { donne_cda: 5, uomini_cda: 10 });
  assert.equal(senza.valutazione, "Sì");                                            // 5 su 15 = 1/3
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 5, uomini_cda: 10, quota_normativa: "" }).valutazione, "Sì");
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 5, uomini_cda: 10, quota_normativa: 40 }).valutazione, "No");   // società quotata: due quinti
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 6, uomini_cda: 9, quota_normativa: 40 }).valutazione, "Sì");
  assert.equal(calcolaKpi(catalogo, "g5", { donne_cda: 2, uomini_cda: 8, quota_normativa: 20 }).valutazione, "No");    // 20 < 1/3: non abbassa la soglia
  assert.ok(Math.abs(sogliaEffettiva(catalogo.calcolatori.g5, { quota_normativa: 20 }) - 100 / 3) < 1e-9);
  assert.equal(sogliaEffettiva(catalogo.calcolatori.g5, { quota_normativa: 40 }), 40);
  assert.equal(descriviSoglia(catalogo.calcolatori.g5, { donne_cda: 6 }), null);
  assert.match(descriviSoglia(catalogo.calcolatori.g5, { quota_normativa: 40 }), /soglia applicata 40% \(la maggiore tra 33\.3% e la quota di legge indicata, 40%\)/);
  const c = descriviCalcolo(catalogo, "g5", { donne_cda: 6, uomini_cda: 9, quota_normativa: 40 }, "Sì");
  assert.equal(c.dati.length, 3); assert.match(c.soglia, /soglia applicata 40%/);
  assert.equal(descriviCalcolo(catalogo, "g5", { donne_cda: 6, uomini_cda: 9 }, "Sì").dati.length, 2);     // il campo facoltativo vuoto non compare
});
