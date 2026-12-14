// frontend/tests/tendenza.test.js — verifica della tendenza anno su anno (scelta C4), come src/logic/calcolatori.py.
import { test } from "node:test";
import assert from "node:assert/strict";
import { calcolaKpi, valoreTendenza, valutaTendenza, descriviTendenza, valorePrecedenteDaStorico } from "../static/js/calcolatori.js";
import { validaImport, creaExport, statoIniziale } from "../static/js/stato.js";
import { catalogo, caricaJson } from "./helpers.js";

const golden = caricaJson("tests", "fixtures", "calcolatori_tendenza_golden.json");   // generato dal Python

test("tendenza: stessi risultati del Python su tutti i casi (oc2, oc4, oc5, oc6, oc7, r1)", () => {
  let n = 0;
  for (const [kpiId, casi] of Object.entries(golden)) {
    for (const c of casi) {
      const r = calcolaKpi(catalogo, kpiId, c.inputs);
      if (c.risultato === null) assert.equal(r, null, `${kpiId} ${JSON.stringify(c.inputs)}`);
      else {
        assert.ok(r, `${kpiId} ${JSON.stringify(c.inputs)}`);
        assert.ok(Math.abs(r.valore - c.risultato[0]) < 1e-9, `${kpiId} ${JSON.stringify(c.inputs)}`);
        assert.equal(r.valutazione, c.risultato[1], `${kpiId} ${JSON.stringify(c.inputs)}`);
      }
      n += 1;
    }
  }
  assert.ok(n > 400);
});

test("tendenza: crescita, invarianza, calo, parità già raggiunta; la soglia resta necessaria", () => {
  const base = { donne_responsabili: 45, totale_responsabili: 100 };           // 45%
  assert.equal(calcolaKpi(catalogo, "oc5", { ...base, perc_prec: 40 }).valutazione, "Sì");
  const invariata = calcolaKpi(catalogo, "oc5", { ...base, perc_prec: 45 });
  assert.equal(invariata.valutazione, "No"); assert.equal(invariata.soglia, "Sì"); assert.equal(invariata.tendenza.rispettata, false);
  assert.equal(calcolaKpi(catalogo, "oc5", { ...base, perc_prec: 50 }).valutazione, "No");               // in calo
  assert.equal(calcolaKpi(catalogo, "oc5", { donne_responsabili: 6, totale_responsabili: 10, perc_prec: 60 }).valutazione, "Sì");   // oltre la parità
  assert.equal(calcolaKpi(catalogo, "oc2", { perc_donne: 40, media_settore: 33, perc_donne_prec: 20 }).valutazione, "No");           // soglia non raggiunta
  assert.equal(calcolaKpi(catalogo, "oc5", base), null);                                                  // senza anno precedente: nessun esito
});

test("tendenza: oc2 confronta la % propria, non lo scarto; r1 deve diminuire", () => {
  const t = valutaTendenza(catalogo.calcolatori.oc2, { perc_donne: 45, media_settore: 33, perc_donne_prec: 40 });
  assert.equal(t.corrente, 45); assert.equal(t.rispettata, true);
  assert.equal(valoreTendenza(catalogo.calcolatori.oc6, { donne_prima_linea: 3, totale_prima_linea: 10, media_dirigenti_donne: 18 }), 30);
  const ok = { retr_uomini: 30000, retr_donne: 28000 };
  assert.equal(calcolaKpi(catalogo, "r1", { ...ok, gap_prec: 9 }).valutazione, "Sì");
  assert.equal(calcolaKpi(catalogo, "r1", { ...ok, gap_prec: 5 }).valutazione, "No");
  assert.equal(calcolaKpi(catalogo, "r1", { retr_uomini: 30000, retr_donne: 30000, gap_prec: 0 }).valutazione, "Sì");   // già nulla
  assert.equal(valutaTendenza(catalogo.calcolatori.oc1, { perc_donne_corrente: 40, perc_donne_precedente: 30 }), null);   // oc1: nessuna tendenza
});

test("descriviTendenza: testo per chi compila e per il rapporto", () => {
  const cfg = catalogo.calcolatori.oc5;
  assert.equal(descriviTendenza(cfg, valutaTendenza(cfg, { donne_responsabili: 45, totale_responsabili: 100, perc_prec: 38 })),
    "% donne responsabili: 45% contro 38% dell'anno precedente → crescita rispettata");
  assert.match(descriviTendenza(cfg, valutaTendenza(cfg, { donne_responsabili: 45, totale_responsabili: 100, perc_prec: 45 })), /crescita non rispettata/);
  assert.match(descriviTendenza(cfg, valutaTendenza(cfg, { donne_responsabili: 6, totale_responsabili: 10, perc_prec: 60 })), /parità già raggiunta/);
});

const voce = (anno, calc_data) => ({ azienda: { nome: "X", settore: "", ateco: "", fascia: 3, anno }, kpi_values: statoIniziale(catalogo, anno).kpi_values, ...(calc_data ? { calc_data } : {}) });

test("valorePrecedenteDaStorico: dall'anno − 1, con la metrica giusta e senza arrotondare", () => {
  const storico = [voce(2024, { oc5: { donne_responsabili: 1, totale_responsabili: 3 }, oc2: { perc_donne: 38, media_settore: 30 }, r1: { retr_uomini: 30000, retr_donne: 27000 } }),
                   voce(2023, { oc2: { perc_donne: 10, media_settore: 30 } })];
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc2", storico, 2025), 38);
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc5", storico, 2025), (1 / 3) * 100);       // precisione piena: 1/3 e 2/6 restano uguali
  assert.ok(Math.abs(valorePrecedenteDaStorico(catalogo, "r1", storico, 2025) - 10) < 1e-9);
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc2", storico, 2026), null);                 // nessuna voce del 2025: non si usa il 2023
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc4", storico, 2025), null);                 // nessun dato di quel calcolatore
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc1", storico, 2025), null);                 // oc1 non ha tendenza
  assert.equal(valorePrecedenteDaStorico(catalogo, "oc5", [voce(2024)], 2025), null);            // voce senza calc_data (file precedenti)
});

test("storico: i dati dei calcolatori sono conservati nell'export e nell'import, e i file precedenti restano validi", () => {
  const s = statoIniziale(catalogo, 2025);
  s.storico = [voce(2024, { oc5: { donne_responsabili: 4, totale_responsabili: 10, perc_prec: 30 }, ignoto: { x: 1 } })];
  const r = validaImport(catalogo, JSON.parse(JSON.stringify(creaExport(catalogo, s))));
  assert.equal(r.ok, true);
  assert.deepEqual(r.stato.storico[0].calc_data, { oc5: { donne_responsabili: 4, totale_responsabili: 10, perc_prec: 30 } });   // calcolatore sconosciuto scartato
  const vecchio = JSON.parse(JSON.stringify(creaExport(catalogo, s)));
  delete vecchio.storico[0].calc_data;
  const rv = validaImport(catalogo, vecchio);
  assert.equal(rv.ok, true); assert.equal(rv.stato.storico[0].calc_data, undefined);
});
