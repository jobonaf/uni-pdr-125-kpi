import { test } from "node:test";
import assert from "node:assert/strict";
import { marcaTemporale, nomeFile, slug } from "../static/js/nomefile.js";

const quando = new Date(2026, 11, 17, 9, 5, 7);                  // 17/12/2026 09:05:07, ora locale

test("slug: minuscolo, senza accenti, spazi né caratteri speciali", () => {
  assert.equal(slug("ARPA FVG"), "arpa-fvg");
  assert.equal(slug("Città di Udine S.p.A. — Settore 1/2"), "citta-di-udine-s-p-a-settore-1-2");
  assert.equal(slug("Bonafè & Figli"), "bonafe-figli");
  assert.equal(slug("  --  "), "");
  assert.equal(slug(undefined), "");
  assert.equal(slug(2025), "2025");
});

test("slug: lunghezza limitata, senza trattino finale", () => {
  const s = slug("Azienda con un nome davvero molto molto lungo e ripetitivo ripetitivo");
  assert.ok(s.length <= 40 && !s.endsWith("-") && !s.startsWith("-"), s);
});

test("marcaTemporale: AAAAMMGGhhmmss con zeri iniziali", () => {
  assert.equal(marcaTemporale(quando), "20261217090507");
  assert.equal(marcaTemporale(new Date(2027, 0, 2, 0, 0, 0)), "20270102000000");
});

test("nomeFile: organizzazione, anno e marca temporale; «org» se manca il nome", () => {
  assert.equal(nomeFile({ nome: "ARPA FVG", anno: 2025 }, quando, "json"), "uni-pdr-125-arpa-fvg-2025-20261217090507.json");
  assert.equal(nomeFile({ nome: "", anno: 2025 }, quando, "json"), "uni-pdr-125-org-2025-20261217090507.json");
  assert.equal(nomeFile({ nome: "Ente è nuovo", anno: 2026 }, quando), "uni-pdr-125-ente-e-nuovo-2026-20261217090507");
  assert.equal(nomeFile(undefined, quando, "json"), "uni-pdr-125-org-20261217090507.json");
});

test("nomeFile: solo caratteri sicuri", () => {
  assert.match(nomeFile({ nome: "Qualche/nome:strano*?\"<>|\\ à ü ñ", anno: 2025 }, quando, "json"), /^[a-z0-9.-]+$/);
});
