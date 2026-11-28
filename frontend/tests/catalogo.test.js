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
