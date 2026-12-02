import { test } from "node:test";
import assert from "node:assert/strict";
import { formattaFasce, notaEquivalente, trovaKpi } from "../static/js/catalogo.js";
import { catalogo, caricaJson } from "./helpers.js";

const golden = caricaJson("tests", "fixtures", "note_equivalenti.json");   // generato dal Python

test("formattaFasce: stesse stringhe del Python", () => {
  for (const [fasce, atteso] of golden.fasce) assert.equal(formattaFasce(fasce), atteso);
});

test("notaEquivalente: stesse note del Python per tutti gli indicatori", () => {
  const ids = Object.keys(golden.note);
  assert.deepEqual(ids.sort(), ["oc1", "oc2", "oc3", "oc4"]);
  for (const k of catalogo.aree.flatMap((a) => a.kpi)) {
    assert.equal(notaEquivalente(catalogo, k), golden.note[k.id] ?? null, k.id);
  }
  assert.equal(trovaKpi(catalogo, "inesistente"), null);
});

import { benchmarkAteco, trovaAteco } from "../static/js/catalogo.js";

const b1 = caricaJson("tests", "fixtures", "prospetto_b1.json");   // trascritto a mano dal Prospetto B.1

test("benchmarkAteco: valori del Prospetto B.1, null per «N.A.» e per settori sconosciuti", () => {
  for (const [settore, valori] of Object.entries(b1.settori)) {
    b1.chiavi.forEach((chiave, i) => assert.equal(benchmarkAteco(catalogo, settore, chiave), valori[i], `${settore} ${chiave}`));
  }
  assert.equal(benchmarkAteco(catalogo, "zz", "donneDirigenti"), null);
  assert.equal(trovaAteco(catalogo, "B-E").etichetta, "Industria in senso stretto");
  assert.equal(catalogo.ateco.length, 12);
});
