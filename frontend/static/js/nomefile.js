// frontend/static/js/nomefile.js — nomi di file prevedibili: minuscolo, senza spazi né caratteri speciali,
// con data e ora (AAAAMMGGhhmmss) per non sovrascrivere versioni diverse.

export function slug(testo, max = 40) {
  return String(testo ?? "")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")      // «è» → «e»
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")                           // spazi, punteggiatura e simboli → trattino
    .replace(/^-+|-+$/g, "")
    .slice(0, max).replace(/-+$/g, "");
}

export function marcaTemporale(data = new Date()) {
  const due = (n) => String(n).padStart(2, "0");
  return `${data.getFullYear()}${due(data.getMonth() + 1)}${due(data.getDate())}${due(data.getHours())}${due(data.getMinutes())}${due(data.getSeconds())}`;
}

// uni-pdr-125-<organizzazione>-<anno>-<AAAAMMGGhhmmss>[.estensione]
export function nomeFile(azienda, data = new Date(), estensione = "") {
  const parti = ["uni-pdr-125", slug(azienda?.nome) || "org", slug(azienda?.anno), marcaTemporale(data)].filter(Boolean);
  return parti.join("-") + (estensione ? `.${estensione}` : "");
}
