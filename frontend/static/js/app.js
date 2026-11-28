// frontend/static/js/app.js — interfaccia (DOM). La logica è in scoring.js e stato.js.
import { calcolaScoreArea, calcolaScoreGlobale, calcolaKpiNonCompilati, kpiApplicabile, certificabile } from "./scoring.js";
import { calcolaKpi } from "./calcolatori.js";
import { confrontaAnni } from "./confronto.js";
import { statoIniziale, creaExport, validaImport } from "./stato.js";

const CHIAVE = "uni-pdr-125-kpi:stato";
const VISTE = { org: "Dati dell'organizzazione", comp: "Compila gli indicatori", dash: "Il tuo punteggio", conf: "Confronto tra anni", rep: "Rapporto stampabile", dati: "Salva e riprendi" };
const SPRITE = "static/vendor/bootstrap-italia/svg/sprites.svg";
const ETICHETTA = { "N/V": "Non valutato" };
const lab = (x) => ETICHETTA[x] ?? x;
const TESTO_VALUTAZIONE = "Sì: l'indicatore è soddisfatto pienamente. Parziale: lo è in parte (vale metà dei punti). No: non è soddisfatto. Non valutato: non l'hai ancora compilato.";
const TESTO_NOTE = "Scrivi i fatti, i documenti o i dati che dimostrano la tua valutazione (ad esempio: «verbale del CdA del 12 marzo»). Il testo compare nel rapporto stampabile.";
let annoRif = null, areaAttiva = null;
const SIMBOLO = { su: ["it-arrow-up", "migliorato"], giu: ["it-arrow-down", "peggiorato"], uguale: ["it-arrow-right", "invariato"], nd: [null, "non confrontabile"] };
let catalogo, stato, vista = "org", messaggio = null;

const el = (tag, attrs = {}, ...figli) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v;
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) e.setAttribute(k, v);
  }
  e.append(...figli.flat().filter((f) => f != null));   // append(testo) = textContent: nessun HTML dai dati
  return e;
};

function icona(id, classe = "icon icon-sm") {
  const NS = "http://www.w3.org/2000/svg";
  const s = document.createElementNS(NS, "svg"), u = document.createElementNS(NS, "use");
  s.setAttribute("class", classe); s.setAttribute("aria-hidden", "true"); s.setAttribute("focusable", "false");
  u.setAttribute("href", `${SPRITE}#${id}`); s.append(u); return s;
}

// Pulsante (i) che apre/chiude un testo di aiuto: funziona con tastiera e touch, non solo con il mouse.
function aiuto(id, testo) {
  const box = el("div", { id: `aiuto-${id}`, class: "small p-2 mb-2 bg-light border rounded", hidden: "" }, testo);
  const b = el("button", { type: "button", class: "btn btn-link p-0 ms-2 align-baseline", "aria-expanded": "false", "aria-controls": `aiuto-${id}`,
    onclick: () => { const apri = box.hidden; box.hidden = !apri; b.setAttribute("aria-expanded", String(apri)); } },
    icona("it-info-circle", "icon icon-sm icon-primary"), el("span", { class: "visually-hidden" }, "Mostra o nascondi la spiegazione"));
  return [b, box];
}
const titoloAiuto = (titolo, id, testo) => { const [b, box] = aiuto(id, testo); return [el("div", { class: "small fw-bold mt-2" }, titolo, b), box]; };

function salva() { try { localStorage.setItem(CHIAVE, JSON.stringify(stato)); } catch { /* storage non disponibile */ } }
function ripristina() {
  try {
    const grezzo = localStorage.getItem(CHIAVE);
    const r = grezzo && validaImport(catalogo, JSON.parse(grezzo));
    return r && r.ok ? r.stato : null;
  } catch { return null; }
}

function renderTabs() {
  const ul = document.getElementById("tabs");
  ul.replaceChildren(...Object.entries(VISTE).map(([id, nome]) => el("li", { class: "nav-item" },
    el("button", { class: "nav-link" + (id === vista ? " active" : ""), type: "button",
      "aria-current": id === vista ? "page" : false, onclick: () => { vista = id; messaggio = null; render(); } }, nome))));
}

function vistaOrg() {
  const a = stato.azienda;
  const [bFascia, boxFascia] = aiuto("fascia", "Scegli la fascia in base al numero di addetti indicato in ogni scheda: determina quali indicatori ti vengono richiesti.");
  const campo = (id, etichetta, tipo, chiave, aiutoTesto) => {
    const [pulsante, riquadro] = aiuto(id, aiutoTesto);
    return el("div", { class: "col-md-4 mb-3" },
      el("label", { for: id, class: "form-label" }, etichetta, pulsante), riquadro,
      el("input", { id, type: tipo, class: "form-control", value: a[chiave],
        oninput: (e) => { a[chiave] = tipo === "number" ? Number(e.target.value) : e.target.value; salva(); } }));
  };
  return el("section", {},
    el("h1", { class: "h3" }, "Dati dell'organizzazione"),
    el("div", { class: "row" }, campo("nome", "Nome", "text", "nome", "Nome dell'organizzazione che compila l'autovalutazione. Compare nel rapporto stampabile."), campo("settore", "Settore", "text", "settore", "Settore di attività dell'organizzazione, in testo libero. Compare nel rapporto stampabile."), campo("anno", "Anno", "number", "anno", "Anno a cui si riferiscono i dati che inserisci. Serve per salvarlo nello storico e per il confronto tra anni.")),
    el("h2", { class: "h5 mt-3" }, "Fascia dimensionale", bFascia), boxFascia,
    el("div", { class: "row", role: "radiogroup", "aria-label": "Fascia dimensionale" }, catalogo.cluster.map((c) =>
      el("div", { class: "col-6 col-lg-3 mb-3" },
        el("button", { type: "button", role: "radio", "aria-checked": String(a.fascia === c.id),
          class: "card card-body w-100 text-start fascia-card" + (a.fascia === c.id ? " selected" : ""),
          onclick: () => { a.fascia = c.id; salva(); render(); } },
          el("strong", {}, a.fascia === c.id ? icona("it-check-circle", "icon icon-sm icon-primary me-1") : null, `Fascia ${c.id} — ${c.nome}`), el("span", {}, c.range)))))
  );
}

function calcolatore(k, v) {
  const cfg = catalogo.calcolatori[k.id];
  if (!cfg) return null;
  const dati = () => stato.calc_data[k.id] ?? {};   // la voce si crea solo quando l'utente scrive
  const esito = el("div", { class: "small mt-2", role: "status" });
  const campi = cfg.inputs.map((i) => el("div", { class: "mb-2" },
    el("label", { for: `c-${k.id}-${i.name}`, class: "form-label small" }, i.label),
    el("input", { id: `c-${k.id}-${i.name}`, type: "number", class: "form-control w-auto", value: dati()[i.name] ?? "",
      step: i.type === "int" ? "1" : "any", min: i.min, max: i.max,
      oninput: (e) => {
        const d = (stato.calc_data[k.id] ??= {});
        if (e.target.value === "") delete d[i.name]; else d[i.name] = Number(e.target.value);
        if (!Object.keys(d).length) delete stato.calc_data[k.id];
        salva();
      } })));
  const applica = () => {
    const r = calcolaKpi(catalogo, k.id, dati());
    if (!r) { esito.textContent = "Compila tutti i campi con valori validi (i totali devono essere maggiori di zero)."; return; }
    v.valore = r.valutazione; v.percentuale = r.valore.toFixed(1); salva();
    document.getElementById(`v-${k.id}`).value = r.valutazione;
    esito.textContent = `Valore calcolato: ${v.percentuale} → ${r.valutazione}`;
  };
  return el("details", { class: "mt-2" }, el("summary", { class: "small" }, "Calcolatore"),
    el("p", { class: "small fw-bold mt-2 mb-2" }, cfg.label), campi,
    el("button", { class: "btn btn-sm btn-outline-primary", type: "button", onclick: applica }, "Calcola e imposta valutazione"), esito);
}

function areeApplicabili() {
  return catalogo.aree.filter((a) => a.kpi.some((k) => kpiApplicabile(k, stato.azienda.fascia)));
}

function apriArea(id) {
  areaAttiva = id; render();
  document.getElementById("titolo-area")?.focus();   // il lettore di schermo annuncia la nuova area
  window.scrollTo(0, 0);
}

function bloccoIndicatore(k) {
  const v = stato.kpi_values[k.id];
  return el("div", { class: "kpi" },
    el("label", { for: `v-${k.id}`, class: "fw-bold d-block" }, k.testo),
    el("div", { class: "small text-muted" }, `${k.tipo} · ${k.punti} punti` + (k.soglia ? ` · soglia: ${k.soglia}` : "")),
    el("div", { class: "row mt-2" },
      el("div", { class: "col-lg-6 mb-3" }, el("div", { class: "small fw-bold" }, "Che cosa significa"), el("p", { class: "mb-0" }, k.descrizione)),
      el("div", { class: "col-lg-6" },
        titoloAiuto("Valutazione", `val-${k.id}`, TESTO_VALUTAZIONE),
        el("select", { id: `v-${k.id}`, class: "form-select w-auto", onchange: (e) => { v.valore = e.target.value; salva(); render_nav(); } },
          catalogo.scoring.valutazioni.map((o) => el("option", { value: o, selected: o === v.valore }, lab(o)))),
        calcolatore(k, v),
        titoloAiuto("Note / evidenze", `note-${k.id}`, TESTO_NOTE),
        el("textarea", { class: "form-control", rows: "3", "aria-label": `Note: ${k.testo}`,
          oninput: (e) => { v.note = e.target.value; salva(); } }, v.note))));
}

function renderNav() {
  const fascia = stato.azienda.fascia, aree = areeApplicabili();
  return el("ol", { class: "settori list-unstyled" }, aree.map((a) => {
    const st = calcolaScoreArea(catalogo, a, stato.kpi_values, fascia), fatto = st.completati === st.totale;
    return el("li", {}, el("button", { type: "button", class: "settore" + (a.id === areaAttiva ? " attivo" : ""),
      "aria-current": a.id === areaAttiva ? "step" : false, onclick: () => apriArea(a.id) },
      icona(a.iconaSvg, "icon icon-sm me-2"),
      el("span", {}, a.nome, el("span", { class: "d-block small" }, `${st.completati} di ${st.totale} compilati`)),
      fatto ? icona("it-check-circle", "icon icon-sm icon-primary ms-auto") : null));
  }));
}
const render_nav = () => { const n = document.querySelector("ol.settori"); if (n) n.replaceWith(renderNav()); const c = document.getElementById("conteggio"); if (c) c.textContent = conteggio(); };

function conteggio() {
  const fascia = stato.azienda.fascia, aree = areeApplicabili();
  const tot = aree.reduce((x, a) => { const st = calcolaScoreArea(catalogo, a, stato.kpi_values, fascia); return [x[0] + st.completati, x[1] + st.totale]; }, [0, 0]);
  return `Area ${aree.findIndex((a) => a.id === areaAttiva) + 1} di ${aree.length} · ${tot[0]} di ${tot[1]} indicatori compilati`;
}

function vistaComp() {
  const fascia = stato.azienda.fascia, aree = areeApplicabili();
  if (!aree.some((a) => a.id === areaAttiva)) areaAttiva = aree[0].id;
  const i = aree.findIndex((a) => a.id === areaAttiva), area = aree[i];
  const indietro = i > 0 ? el("button", { class: "btn btn-outline-primary", type: "button", onclick: () => apriArea(aree[i - 1].id) },
    icona("it-chevron-left", "icon icon-sm icon-primary me-1"), `Area precedente: ${aree[i - 1].nome}`) : el("span");
  const avanti = i < aree.length - 1
    ? el("button", { class: "btn btn-primary", type: "button", onclick: () => apriArea(aree[i + 1].id) }, `Area successiva: ${aree[i + 1].nome}`, icona("it-chevron-right", "icon icon-sm icon-white ms-1"))
    : el("button", { class: "btn btn-primary", type: "button", onclick: () => { vista = "dash"; render(); } }, "Vedi il punteggio");
  return el("section", {}, el("h1", { class: "h3" }, `Compila gli indicatori — fascia ${fascia}`),
    el("p", { class: "text-muted" }, "Per ogni indicatore (KPI) scegli la valutazione e, se vuoi, annota le evidenze. Il punteggio si aggiorna da solo."),
    el("div", { class: "comp" },
      el("nav", { "aria-label": "Aree di compilazione", class: "no-print" }, renderNav()),
      el("div", {},
        el("p", { class: "text-muted mb-1", id: "conteggio", "aria-live": "polite" }, conteggio()),
        el("h2", { id: "titolo-area", tabindex: "-1", class: "h4" }, icona(area.iconaSvg, "icon me-2"), `${area.nome} (peso ${area.peso}%)`),
        el("p", { class: "text-muted" }, area.descrizione),
        area.kpi.filter((k) => kpiApplicabile(k, fascia)).map(bloccoIndicatore),
        el("div", { class: "d-flex justify-content-between flex-wrap gap-2 mt-4 no-print" }, indietro, avanti))));
}

function vistaDash() {
  const { scoreGlobale, areeDetails } = calcolaScoreGlobale(catalogo, stato.kpi_values, stato.azienda.fascia);
  const ok = certificabile(catalogo, scoreGlobale);
  const nc = calcolaKpiNonCompilati(catalogo, stato.kpi_values, stato.azienda.fascia).length;
  return el("section", {}, el("h1", { class: "h3" }, "Il tuo punteggio"),
    el("div", { class: "alert " + (ok ? "alert-success" : "alert-warning"), role: "status" },
      `Punteggio complessivo: ${scoreGlobale.toFixed(1)}% — ` + (ok
        ? `soglia di certificazione (${catalogo.scoring.sogliaCertificazione}%) raggiunta`
        : `mancano ${(catalogo.scoring.sogliaCertificazione - scoreGlobale).toFixed(1)} punti alla soglia del ${catalogo.scoring.sogliaCertificazione}%`)),
    nc ? el("p", {}, icona("it-info-circle", "icon icon-sm icon-primary me-1"), `${nc} indicatori da rendicontare non ancora compilati.`) : null,
    areeDetails.filter((a) => a.totale > 0).map((a) => el("div", { class: "mb-3" },
      el("div", {}, icona(a.iconaSvg, "icon me-1"), ` ${a.nome}: ${a.score.toFixed(1)}% (${a.completati}/${a.totale} indicatori compilati, contributo ${a.contributo.toFixed(1)} su ${a.peso})`),
      el("div", { class: "barra", role: "img", "aria-label": `${a.nome} ${a.score.toFixed(0)}%` },
        el("span", { style: `width:${a.score}%;background:${a.colore}` })))),
    el("button", { class: "btn btn-outline-primary no-print", type: "button", onclick: () => window.print() }, "Stampa"));
}

const tabella = (intest, righe) => el("div", { class: "table-responsive" }, el("table", { class: "table table-sm" },
  el("thead", {}, el("tr", {}, intest.map((t) => el("th", { scope: "col" }, t)))),
  el("tbody", {}, righe.map((r) => el("tr", {}, r.map((c) => el("td", {}, c)))))));
const pp = (x) => `${x >= 0 ? "+" : ""}${x.toFixed(1)} punti`;

function vistaRep() {
  const a = stato.azienda, fascia = a.fascia, cl = catalogo.cluster.find((c) => c.id === fascia);
  const { scoreGlobale, areeDetails } = calcolaScoreGlobale(catalogo, stato.kpi_values, fascia);
  const soglia = catalogo.scoring.sogliaCertificazione;
  return el("section", {},
    el("h1", { class: "h3" }, "Rapporto di autovalutazione UNI/PdR 125:2022"),
    el("p", {}, `${a.nome || "—"} · ${a.settore || "—"} · anno ${a.anno} · fascia ${fascia} (${cl.nome}, ${cl.range})`),
    el("p", { class: "fw-bold" }, `Punteggio complessivo: ${scoreGlobale.toFixed(1)}% — soglia del ${soglia}% ${certificabile(catalogo, scoreGlobale) ? "raggiunta" : "non raggiunta"}`),
    areeDetails.filter((x) => x.totale > 0).map((area) => el("div", { class: "mb-4" },
      el("h2", { class: "h5" }, icona(area.iconaSvg, "icon me-1"), ` ${area.nome} — ${area.score.toFixed(1)}% (${area.completati}/${area.totale} indicatori compilati)`),
      tabella(["Indicatore", "Valutazione", "Valore", "Note"], area.kpi.filter((k) => kpiApplicabile(k, fascia)).map((k) => {
        const v = stato.kpi_values[k.id]; return [k.testo, lab(v.valore), v.percentuale || "—", v.note || ""];
      })))),
    el("p", { class: "small text-muted" }, `Generato il ${new Date().toLocaleDateString("it-IT")}. Autovalutazione: non sostituisce la certificazione rilasciata da un organismo accreditato.`),
    el("button", { class: "btn btn-primary no-print", type: "button", onclick: () => window.print() }, "Stampa / salva PDF"));
}

function vistaConf() {
  const corr = { azienda: stato.azienda, kpi_values: stato.kpi_values }, sto = stato.storico;
  const salvaAnno = () => {
    const anno = stato.azienda.anno;
    if (sto.some((e) => e.azienda.anno === anno)) messaggio = { tipo: "warning", testo: `L'anno ${anno} è già presente nello storico.` };
    else {
      sto.push(structuredClone({ azienda: stato.azienda, kpi_values: stato.kpi_values }));
      sto.sort((x, y) => x.azienda.anno - y.azienda.anno); salva();
      messaggio = { tipo: "success", testo: `Anno ${anno} salvato nello storico.` };
    }
    render();
  };
  const testa = [el("h1", { class: "h3" }, "Confronto tra anni"),
    messaggio ? el("div", { class: `alert alert-${messaggio.tipo}`, role: "status" }, messaggio.testo) : null,
    el("button", { class: "btn btn-primary mb-3 no-print", type: "button", onclick: salvaAnno }, `Salva l'anno ${stato.azienda.anno} nello storico`)];
  if (!sto.length) return el("section", {}, testa, el("p", {}, "Nessuna annualità salvata: salva l'anno corrente per attivare il confronto."));
  const rif = sto.find((e) => e.azienda.anno === annoRif) ?? sto[sto.length - 1];
  const r = confrontaAnni(catalogo, corr, rif);
  const score = (e) => calcolaScoreGlobale(catalogo, e.kpi_values, e.azienda.fascia).scoreGlobale;
  const serie = [...sto.map((e) => ({ anno: `${e.azienda.anno}`, s: score(e) })), { anno: `${stato.azienda.anno} (corrente)`, s: r.scoreCorrente }]
    .sort((x, y) => parseInt(x.anno) - parseInt(y.anno));
  return el("section", {}, testa,
    el("label", { for: "rif", class: "form-label" }, "Anno di riferimento"),
    el("select", { id: "rif", class: "form-select w-auto mb-3", onchange: (e) => { annoRif = Number(e.target.value); render(); } },
      sto.map((e) => el("option", { value: e.azienda.anno, selected: e === rif }, e.azienda.anno))),
    el("p", { class: "fw-bold" }, `${rif.azienda.anno}: ${r.scoreRiferimento.toFixed(1)}% → anno corrente: ${r.scoreCorrente.toFixed(1)}% (${pp(r.delta)})`),
    el("h2", { class: "h5" }, "Andamento del punteggio complessivo"),
    serie.map((x) => el("div", { class: "mb-2" }, `${x.anno}: ${x.s.toFixed(1)}%`,
      el("div", { class: "barra", role: "img", "aria-label": `${x.anno} ${x.s.toFixed(0)}%` }, el("span", { style: `width:${x.s}%;background:#06c` })))),
    el("h2", { class: "h5 mt-4" }, "Per area"),
    tabella(["Area", String(rif.azienda.anno), "Corrente", "Δ"], r.aree.map((a) => [a.nome, `${a.riferimento.toFixed(1)}%`, `${a.corrente.toFixed(1)}%`, pp(a.delta)])),
    el("h2", { class: "h5 mt-4" }, "Per indicatore"),
    tabella(["Area", "Indicatore", String(rif.azienda.anno), "Corrente", "Variazione"], r.kpi.map((k) => {
      const [sim, desc] = SIMBOLO[k.variazione];
      return [k.area, k.testo, lab(k.riferimento), lab(k.corrente), el("span", { role: "img", "aria-label": desc }, sim ? icona(sim, "icon icon-sm icon-primary") : "—")];
    })),
    el("h2", { class: "h5 mt-4" }, "Storico salvato"),
    [...sto].reverse().map((e) => el("div", { class: "d-flex align-items-center gap-2 mb-2" },
      el("span", { class: "me-auto" }, `${e.azienda.anno} — ${e.azienda.nome || "—"} — ${score(e).toFixed(1)}%`),
      el("button", { class: "btn btn-sm btn-outline-primary", type: "button", onclick: () => {
        stato.azienda = structuredClone(e.azienda); stato.kpi_values = structuredClone(e.kpi_values); stato.calc_data = {};
        salva(); messaggio = { tipo: "success", testo: `Anno ${e.azienda.anno} caricato come annualità corrente.` }; render(); } }, "Carica"),
      el("button", { class: "btn btn-sm btn-outline-danger", type: "button", onclick: () => {
        if (confirm(`Eliminare ${e.azienda.anno} dallo storico?`)) { stato.storico = stato.storico.filter((x) => x !== e); salva(); render(); } } }, "Elimina"))));
}

function vistaDati() {
  const scarica = () => {
    const blob = new Blob([JSON.stringify(creaExport(catalogo, stato), null, 2)], { type: "application/json" });
    const a = el("a", { href: URL.createObjectURL(blob), download: `uni-pdr-125_${stato.azienda.nome || "org"}_${stato.azienda.anno}.json` });
    a.click(); URL.revokeObjectURL(a.href);
  };
  const carica = async (e) => {
    const file = e.target.files[0]; if (!file) return;
    try {
      const r = validaImport(catalogo, JSON.parse(await file.text()));
      if (r.ok) { stato = r.stato; salva(); }
      messaggio = r.ok ? { tipo: "success", testo: "File caricato." + (r.avvisi.length ? " " + r.avvisi.join(" ") : "") } : { tipo: "danger", testo: r.errori.join(" ") };
    } catch { messaggio = { tipo: "danger", testo: "Il file selezionato non è leggibile: scegli un file salvato da questo strumento." }; }
    render();
  };
  return el("section", {}, el("h1", { class: "h3" }, "Salva e riprendi"),
    el("p", {}, "I dati restano nel tuo browser. Il file salvato è compatibile con quello della versione precedente dello strumento."),
    messaggio ? el("div", { class: `alert alert-${messaggio.tipo}`, role: "alert" }, messaggio.testo) : null,
    el("button", { class: "btn btn-primary me-2", type: "button", onclick: scarica }, "Scarica il file dei dati (JSON)"),
    el("label", { class: "btn btn-outline-primary mb-0" }, "Apri un file salvato (JSON)", el("input", { type: "file", accept: "application/json", hidden: "", onchange: carica })),
    el("button", { class: "btn btn-outline-danger ms-2", type: "button",
      onclick: () => { if (confirm("Cancellare tutti i dati inseriti?")) { stato = statoIniziale(catalogo); salva(); render(); } } }, "Cancella tutti i dati"));
}

function render() {
  renderTabs();
  document.getElementById("main").replaceChildren({ org: vistaOrg, comp: vistaComp, dash: vistaDash, conf: vistaConf, rep: vistaRep, dati: vistaDati }[vista]());
}

try {
  catalogo = await (await fetch("static/data/kpi-catalog.json")).json();
  stato = ripristina() ?? statoIniziale(catalogo);
  render();
} catch (e) {
  document.getElementById("main").textContent = "Impossibile caricare il catalogo. Se apri il file direttamente, avvia un server locale: python -m http.server -d frontend";
}
