import { test } from "node:test";
import assert from "node:assert/strict";
import { statoIniziale, creaExport, validaImport } from "../static/js/stato.js";
import { catalogo, caricaJson } from "./helpers.js";

test("export: stesse chiavi del formato 2.0 di Streamlit", () => {
  const s = statoIniziale(catalogo, 2026);
  const e = creaExport(catalogo, s, new Date("2026-01-01T00:00:00Z"));
  assert.deepEqual(Object.keys(e), ["version", "compilazione_parziale", "kpi_compilati", "kpi_totali", "azienda", "kpi_values", "calc_data", "storico", "esportato"]);
  assert.equal(e.version, "2.0");
  assert.equal(e.kpi_compilati, 0);
  assert.equal(e.compilazione_parziale, true);
});

test("round-trip: export → import restituisce lo stesso stato", () => {
  const s = statoIniziale(catalogo, 2026);
  s.azienda = { nome: "ARPA", settore: "Ambiente", ateco: "J", fascia: 2, anno: 2026 };
  s.kpi_values.c1 = { valore: "Sì", note: "ok", percentuale: "" };
  const r = validaImport(catalogo, JSON.parse(JSON.stringify(creaExport(catalogo, s))));
  assert.equal(r.ok, true);
  assert.deepEqual(r.stato, s);
});

test("import: errori su fascia, valori e struttura non validi", () => {
  const base = () => creaExport(catalogo, statoIniziale(catalogo));
  let d = base(); d.azienda.fascia = 7;
  assert.equal(validaImport(catalogo, d).ok, false);
  d = base(); d.kpi_values.c1.valore = "Forse";
  assert.match(validaImport(catalogo, d).errori[0], /c1/);
  assert.equal(validaImport(catalogo, { azienda: {} }).ok, false);
  assert.equal(validaImport(catalogo, null).ok, false);
  assert.equal(validaImport(catalogo, []).ok, false);
});

test("import: KPI sconosciuti ignorati con avviso, KPI mancanti a N/V", () => {
  const d = creaExport(catalogo, statoIniziale(catalogo));
  d.kpi_values.zzz = { valore: "Sì" }; delete d.kpi_values.c1;
  const r = validaImport(catalogo, d);
  assert.equal(r.ok, true);
  assert.match(r.avvisi[0], /zzz/);
  assert.equal(r.stato.kpi_values.c1.valore, "N/V");
  assert.ok(!("zzz" in r.stato.kpi_values));
});

test("import: calc_data filtrato (calcolatori noti, solo input numerici) e round-trip", () => {
  const s = statoIniziale(catalogo, 2026);
  s.calc_data.r1 = { retr_uomini: 30000, retr_donne: 27000 };
  const d = JSON.parse(JSON.stringify(creaExport(catalogo, s)));
  assert.deepEqual(validaImport(catalogo, d).stato.calc_data, s.calc_data);
  d.calc_data = { r1: { retr_uomini: 1, retr_donne: "x", extra: 5 }, zzz: { a: 1 }, oc5: null };
  assert.deepEqual(validaImport(catalogo, d).stato.calc_data, { r1: { retr_uomini: 1 } });
});

test("il file di dati di prova per la verifica di accessibilità si importa senza errori né avvisi", () => {
  const r = validaImport(catalogo, caricaJson("docs", "verifica-accessibilita-esempio.json"));
  assert.equal(r.ok, true);
  assert.deepEqual(r.avvisi, []);
  assert.equal(r.stato.azienda.fascia, 3);
  assert.equal(r.stato.storico.length, 1);
  assert.equal(Object.values(r.stato.kpi_values).filter((v) => v.valore !== "N/V").length, 24);
});


test("ATECO: codice noto conservato, sconosciuto ignorato con avviso, assente = vuoto", () => {
  const d = creaExport(catalogo, statoIniziale(catalogo));
  d.azienda.ateco = "K";
  assert.equal(validaImport(catalogo, d).stato.azienda.ateco, "K");
  d.azienda.ateco = "ZZ";
  const r = validaImport(catalogo, d);
  assert.equal(r.stato.azienda.ateco, ""); assert.match(r.avvisi.join(" "), /ATECO sconosciuto ignorato: ZZ/);
  delete d.azienda.ateco;
  assert.equal(validaImport(catalogo, d).stato.azienda.ateco, ""); assert.deepEqual(validaImport(catalogo, d).avvisi, []);
});


test("«Parziale» dei file precedenti non è previsto dalla norma: l'indicatore torna «Non valutato» con avviso, note e valore conservati", () => {
  const d = creaExport(catalogo, statoIniziale(catalogo));
  d.kpi_values.c1 = { valore: "Parziale", note: "da verificare", percentuale: "12.5" };
  d.kpi_values.c2 = { valore: "Parziale", note: "", percentuale: "" };
  d.kpi_values.c3 = { valore: "Sì", note: "", percentuale: "" };
  const r = validaImport(catalogo, d);
  assert.equal(r.ok, true);
  assert.deepEqual(r.stato.kpi_values.c1, { valore: "N/V", note: "da verificare", percentuale: "12.5" });
  assert.equal(r.stato.kpi_values.c2.valore, "N/V"); assert.equal(r.stato.kpi_values.c3.valore, "Sì");
  assert.equal(r.avvisi.length, 1); assert.match(r.avvisi[0], /2 indicatori sono tornati «Non valutato»/);
  d.kpi_values.c2.valore = "No";
  assert.match(validaImport(catalogo, d).avvisi[0], /1 indicatore è tornato/);
  const v = validaImport(catalogo, { ...d, kpi_values: { c1: { valore: "Forse" } } });
  assert.equal(v.ok, false);                                                           // un valore sconosciuto resta un errore
});

test("«Parziale» nelle annualità dello storico: convertito con avviso che indica l'anno", () => {
  const s = statoIniziale(catalogo, 2026);
  const vecchio = statoIniziale(catalogo, 2025);
  vecchio.kpi_values.g1.valore = "Parziale";
  const d = JSON.parse(JSON.stringify(creaExport(catalogo, s)));
  d.storico = [{ azienda: vecchio.azienda, kpi_values: vecchio.kpi_values }];
  const r = validaImport(catalogo, d);
  assert.equal(r.ok, true); assert.equal(r.stato.storico.length, 1);
  assert.equal(r.stato.storico[0].kpi_values.g1.valore, "N/V");
  assert.match(r.avvisi.join(" "), /Storico 2025: «Parziale» non è previsto/);
});

test("«Parziale» nello storico: un anno duplicato viene comunque ignorato", () => {
  const s = statoIniziale(catalogo, 2026);
  const a = statoIniziale(catalogo, 2025), b = statoIniziale(catalogo, 2025);
  a.kpi_values.g1.valore = "Parziale";
  const d = JSON.parse(JSON.stringify(creaExport(catalogo, s)));
  d.storico = [{ azienda: a.azienda, kpi_values: a.kpi_values }, { azienda: b.azienda, kpi_values: b.kpi_values }];
  const r = validaImport(catalogo, d);
  assert.equal(r.ok, true); assert.equal(r.stato.storico.length, 1);
  assert.match(r.avvisi.join(" "), /Anno 2025 duplicato nello storico/);
});
