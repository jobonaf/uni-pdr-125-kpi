// frontend/static/js/app.js — interfaccia (DOM). La logica è in scoring.js e stato.js.
import { calcolaScoreArea, calcolaScoreGlobale, calcolaKpiNonCompilati, kpiApplicabile, certificabile, quotaRaggiunta, tassoValido } from "./scoring.js";
import { calcolaKpi, descriviCalcolo, descriviSoglia, descriviTendenza, valorePrecedenteDaStorico } from "./calcolatori.js";
import { confrontaAnni } from "./confronto.js";
import { benchmarkAteco, notaEquivalente, trovaAteco } from "./catalogo.js";
import { distribuzioneValutazioni, puntiRadar } from "./grafici.js";
import { statoIniziale, creaExport, validaImport } from "./stato.js";
import { nomeFile } from "./nomefile.js";

const CHIAVE = "uni-pdr-125-kpi:stato";
const VISTE = { intro: "Presentazione", org: "Dati dell'organizzazione", comp: "Compila gli indicatori", dash: "Il tuo punteggio", conf: "Confronto tra anni", rep: "Rapporto stampabile", dati: "Salva e riprendi" };
const SPRITE = "static/vendor/bootstrap-italia/svg/sprites.svg";
// Testo ufficiale della prassi, distribuito gratuitamente da UNI e pubblicato dal Dipartimento per le pari opportunità.
const URL_PRASSI = "https://www.pariopportunita.gov.it/media/2208/prassi-di-riferimento-unipdr-125-2022.pdf";
const ETICHETTA = { "N/V": "Non valutato" };
const lab = (x) => ETICHETTA[x] ?? x;
const TESTO_VALUTAZIONE = "Sì: l'indicatore è raggiunto (presente). No: non è raggiunto. Non valutato: non l'hai ancora compilato. La norma non prevede valutazioni intermedie.";
const TESTO_NOTE = "Scrivi i fatti, i documenti o i dati che dimostrano la tua valutazione (ad esempio: «verbale del CdA del 12 marzo»). Il testo compare nel rapporto stampabile.";
let annoRif = null, areaAttiva = null;
const SIMBOLO = { su: ["it-arrow-up", "migliorato"], giu: ["it-arrow-down", "peggiorato"], uguale: ["it-arrow-right", "invariato"], nd: [null, "non confrontabile"] };
let catalogo, stato, vista = "intro", messaggio = null, haDatiSalvati = false;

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

// Pulsante (i) che apre/chiude un testo di aiuto: funziona con tastiera e touch e ha un nome diverso per ogni campo.
function aiuto(id, testo, nome) {
  const box = el("div", { id: `aiuto-${id}`, class: "small p-2 mb-2 bg-light border rounded", hidden: "" }, testo);
  const b = el("button", { type: "button", class: "btn btn-link p-0 ms-2 align-baseline", "aria-expanded": "false", "aria-controls": `aiuto-${id}`,
    "data-foco": `aiuto-btn-${id}`, onclick: () => { const apri = box.hidden; box.hidden = !apri; b.setAttribute("aria-expanded", String(apri)); } },
    icona("it-info-circle", "icon icon-sm icon-primary"), el("span", { class: "visually-hidden" }, `Spiegazione: ${nome}`));
  return [b, box];
}
const titoloAiuto = (titolo, id, testo, nome = titolo) => { const [b, box] = aiuto(id, testo, nome); return [el("div", { class: "small fw-bold mt-2" }, titolo, b), box]; };

const linkPrassi = () => el("a", { href: URL_PRASSI, target: "_blank", rel: "noopener" }, "testo della UNI/PdR 125:2022 (PDF, si apre in una nuova scheda)");

function salva() { try { localStorage.setItem(CHIAVE, JSON.stringify(stato)); haDatiSalvati = true; } catch { /* storage non disponibile */ } }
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
      "aria-current": id === vista ? "page" : false, "data-foco": `scheda-${id}`, onclick: () => { vista = id; messaggio = null; render({ titolo: true }); } }, nome))));
}

function vistaIntro() {
  const soglia = catalogo.scoring.sogliaCertificazione;
  const inizia = () => { vista = "org"; messaggio = null; render({ titolo: true }); };
  const etichettaPulsante = haDatiSalvati ? "Continua dai dati dell'organizzazione" : "Inizia dai dati dell'organizzazione";
  return el("section", {},
    el("img", { class: "logo mb-3", src: "static/img/logo.png", alt: "Logo dello strumento: i simboli femminile e maschile uniti dal segno di uguale", width: 260, height: 147 }),
    el("h1", { class: "h3" }, "Autovalutazione sulla parità di genere"),
    el("p", { class: "lead" }, "Scopri a che punto è la tua organizzazione rispetto agli indicatori della prassi di riferimento UNI/PdR 125:2022 sulla parità di genere."),
    el("p", {}, `Rispondi agli indicatori, area per area, e ottieni subito un punteggio da confrontare con la soglia del ${soglia}% prevista per la certificazione. Non serve registrarsi e non si invia nulla a nessuno.`),
    el("h2", { class: "h4 mt-4" }, "Come funziona"),
    el("ol", {},
      el("li", {}, el("strong", {}, "Descrivi l'organizzazione. "), "Nome, anno e dimensione (fascia): la fascia decide quali indicatori ti vengono richiesti."),
      el("li", {}, el("strong", {}, "Compila gli indicatori. "), "Per ognuno scegli Sì o No e, se vuoi, annota le evidenze. Per gli indicatori con dei numeri c'è un calcolatore."),
      el("li", {}, el("strong", {}, "Guarda il punteggio. "), "Il risultato complessivo e quello di ogni area, con gli indicatori ancora da compilare."),
      el("li", {}, el("strong", {}, "Salva, confronta, stampa. "), "Scarica i dati per riprendere il lavoro, confronta più anni e stampa il rapporto.")),
    el("p", {}, "Gli indicatori sono raggruppati in sei aree:"),
    el("ul", { class: "list-unstyled" }, catalogo.aree.map((a) => el("li", { class: "mb-1" }, icona(a.iconaSvg, "icon icon-sm me-2"), a.nome))),
    el("h2", { class: "h4 mt-4" }, "Che cosa è, e che cosa non è"),
    el("p", {}, "È uno strumento di autovalutazione: serve a preparare la certificazione, ma non la sostituisce, perché la rilascia solo un organismo accreditato."),
    el("p", {}, "Dove la prassi lascia margini di interpretazione, lo strumento fa delle scelte: le trovi elencate nel rapporto e non sono state verificate con UNI."),
    el("h2", { class: "h4 mt-4" }, "I tuoi dati"),
    el("p", {}, "Restano nel tuo browser, sul tuo dispositivo. Per i dettagli leggi l'", el("a", { href: "informativa-privacy.html" }, "informativa sulla privacy"), "."),
    el("h2", { class: "h4 mt-4" }, "La prassi di riferimento"),
    el("p", {}, "I riferimenti a prospetti e paragrafi (per esempio «Prospetto 8») sono quelli della prassi, che è gratuita: ", linkPrassi(), "."),
    el("button", { class: "btn btn-primary mt-2", type: "button", onclick: inizia }, etichettaPulsante));
}

function vistaOrg() {
  const a = stato.azienda;
  const scegli = (id) => { a.fascia = id; salva(); render(); };
  const tastoFascia = (e, id) => {       // frecce come in un gruppo di opzioni; la scelta segue il focus
    const passo = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (!passo) return;
    e.preventDefault();
    const ids = catalogo.cluster.map((c) => c.id), nuovo = ids[(ids.indexOf(id) + passo + ids.length) % ids.length];
    scegli(nuovo); document.querySelector(`[data-foco="fascia-${nuovo}"]`)?.focus();
  };
  const [bAteco, boxAteco] = aiuto("ateco", "Classificazione ATECO del Prospetto 2 della UNI/PdR 125:2022. Serve a precompilare, nei calcolatori sulle donne dirigenti, in prima linea e con delega su budget, la media di settore delle donne dirigenti (valori di esempio del Prospetto B.1, anno 2017).", "settore ATECO");
  const [bFascia, boxFascia] = aiuto("fascia", "Scegli la fascia in base al numero di addetti indicato in ogni scheda: determina quali indicatori ti vengono richiesti.", "fascia dimensionale");
  const campo = (id, etichetta, tipo, chiave, aiutoTesto) => {
    const [pulsante, riquadro] = aiuto(id, aiutoTesto, etichetta);
    return el("div", { class: "col-md-6 mb-3" },
      el("div", { class: "d-flex align-items-center" }, el("label", { for: id, class: "form-label mb-0" }, etichetta), pulsante), riquadro,
      el("input", { id, type: tipo, class: "form-control", value: a[chiave],
        oninput: (e) => { a[chiave] = tipo === "number" ? Number(e.target.value) : e.target.value; if (chiave === "anno") azzeraAnnoPrecedente(); salva(); } }));
  };
  return el("section", {},
    el("h1", { class: "h3" }, "Dati dell'organizzazione"),
    el("div", { class: "row" }, campo("nome", "Nome", "text", "nome", "Nome dell'organizzazione che compila l'autovalutazione. Compare nel rapporto stampabile."), campo("anno", "Anno", "number", "anno", "Anno a cui si riferiscono i dati che inserisci. Serve per salvarlo nello storico e per il confronto tra anni.")),
    el("div", { class: "row" }, el("div", { class: "col-md-12 mb-3" },
      el("div", { class: "d-flex align-items-center" }, el("label", { for: "ateco", class: "form-label mb-0" }, "Settore ATECO"), bAteco), boxAteco,
      el("select", { id: "ateco", class: "form-select", onchange: (e) => { a.ateco = e.target.value; salva(); } },
        el("option", { value: "" }, "Non indicato"),
        catalogo.ateco.map((x) => el("option", { value: x.id, selected: x.id === a.ateco }, `${x.id} — ${x.etichetta}`))))),
    el("div", { class: "d-flex align-items-center mt-3" }, el("h2", { class: "h5 mb-0" }, "Fascia dimensionale"), bFascia), boxFascia,
    el("div", { class: "row", role: "radiogroup", "aria-label": "Fascia dimensionale" }, catalogo.cluster.map((c) =>
      el("div", { class: "col-6 col-lg-3 mb-3" },
        el("button", { type: "button", role: "radio", "aria-checked": String(a.fascia === c.id),
          class: "card card-body w-100 text-start fascia-card" + (a.fascia === c.id ? " selected" : ""),
          onclick: () => scegli(c.id), onkeydown: (e) => tastoFascia(e, c.id),
          tabindex: a.fascia === c.id ? "0" : "-1", "data-foco": `fascia-${c.id}` },
          el("strong", {}, a.fascia === c.id ? icona("it-check-circle", "icon icon-sm icon-primary me-1") : null, `Fascia ${c.id} — ${c.nome}`), el("span", {}, c.range)))))
  );
}

// Cambiando anno, il valore «anno precedente» dei calcolatori con tendenza (C4) non vale più: si ricava di nuovo dallo storico.
function azzeraAnnoPrecedente() {
  for (const [kid, dati] of Object.entries(stato.calc_data)) {
    for (const i of catalogo.calcolatori[kid]?.inputs ?? []) if (i.storico) delete dati[i.name];
  }
}

// ge4 e ge5 (scelta C8): i punti sono proporzionali al tasso raggiunto; `percentuale` è la fonte, `valore` ne deriva.
const progressivo = (k) => k.punteggio === "proporzionale";
const percentuale = (q) => `${Math.round(q * 1000) / 10}%`;
function riepilogoProgressivo(k, v) {
  const q = quotaRaggiunta(k, v);
  return q === null ? "Indica il tasso raggiunto o scegli la valutazione."
    : `Tasso ${percentuale(q)} → l'indicatore conta per il ${percentuale(q)} del suo valore`;
}
function aggiornaProgressivo(k, v, riallineaCampo = true) {   // false se la modifica viene dal campo stesso (non lo riscrive mentre si digita)
  const t = document.getElementById(`p-${k.id}`), o = document.getElementById(`punti-${k.id}`);
  if (t && riallineaCampo) t.value = v.percentuale;
  if (o) o.textContent = riepilogoProgressivo(k, v);
}

function calcolatore(k, v) {
  const cfg = catalogo.calcolatori[k.id];
  if (!cfg) return null;
  const dati = () => stato.calc_data[k.id] ?? {};   // la voce si crea solo quando l'utente scrive
  const predefinito = (i) => (i.benchmark ? benchmarkAteco(catalogo, stato.azienda.ateco, i.benchmark)
    : i.storico ? valorePrecedenteDaStorico(catalogo, k.id, stato.storico, stato.azienda.anno) : null);
  const suggerimento = (i) => {
    if (i.storico) {      // valore dell'anno precedente per la tendenza (C4): dallo storico, se c'è
      const anno = stato.azienda.anno - 1;
      return el("div", { class: "small text-muted mb-1" }, predefinito(i) !== null
        ? `Valore del ${anno} ricavato dallo storico: modificalo se serve.`
        : `Nessun dato del ${anno} nello storico: inseriscilo tu. Se è il primo anno di rendicontazione, scegli la valutazione a mano.`);
    }
    if (!i.benchmark) return null;
    const at = trovaAteco(catalogo, stato.azienda.ateco);
    const testo = !at ? "Scegli il settore ATECO nei dati dell'organizzazione per precompilare la media di settore (Prospetto B.1), oppure inseriscila tu."
      : predefinito(i) === null ? `Il Prospetto B.1 non riporta un valore per «${at.etichetta}»: inseriscilo tu (fonte Istat, Rilevazione sulle Forze di lavoro).`
      : `Valore di esempio del Prospetto B.1 della UNI/PdR 125:2022 (dati 2017) per «${at.etichetta}»: sostituiscilo con il dato Istat più aggiornato per il codice ATECO più disaggregato.`;
    return el("div", { class: "small text-muted mb-1" }, testo);
  };
  const esito = el("div", { class: "small mt-2", role: "status" });
  const campi = cfg.inputs.map((i) => el("div", { class: "mb-2" },
    el("label", { for: `c-${k.id}-${i.name}`, class: "form-label small" }, i.label), suggerimento(i),
    i.aiuto ? el("div", { class: "small text-muted mb-1" }, i.aiuto) : null,
    el("input", { id: `c-${k.id}-${i.name}`, type: "number", class: "form-control w-auto", value: dati()[i.name] ?? predefinito(i) ?? "",
      step: i.type === "int" ? "1" : "any", min: i.min, max: i.max,
      oninput: (e) => {
        const d = (stato.calc_data[k.id] ??= {});
        if (e.target.value === "") delete d[i.name]; else d[i.name] = Number(e.target.value);
        if (!Object.keys(d).length) delete stato.calc_data[k.id];
        salva();
      } })));
  const applica = () => {
    for (const i of cfg.inputs) {      // il valore precompilato che l'utente non ha toccato entra nel calcolo e nel rapporto
      if (dati()[i.name] === undefined && predefinito(i) !== null) (stato.calc_data[k.id] ??= {})[i.name] = predefinito(i);
    }
    const r = calcolaKpi(catalogo, k.id, dati());
    if (!r) { esito.textContent = "Compila tutti i campi con valori validi (i totali devono essere maggiori di zero)."; return; }
    v.valore = r.valutazione; v.percentuale = r.valore.toFixed(1); salva();
    document.getElementById(`v-${k.id}`).value = r.valutazione;
    render_nav();                                   // aggiorna «N di M compilati» e il conteggio
    if (progressivo(k)) aggiornaProgressivo(k, v);
    esito.textContent = `${cfg.risultato ?? "Valore calcolato"}: ${v.percentuale} → ${progressivo(k) ? riepilogoProgressivo(k, v) : r.valutazione}`
      + (descriviSoglia(cfg, dati()) ? ` · ${descriviSoglia(cfg, dati())}` : "")
      + (r.tendenza ? ` · ${descriviTendenza(cfg, r.tendenza)}${r.soglia === "Sì" && r.valutazione === "No" ? " (soglia raggiunta, ma tendenza non rispettata)" : ""}` : "");
  };
  return el("details", { class: "mt-2" }, el("summary", { class: "small" }, "Calcolatore"),
    el("p", { class: "small fw-bold mt-2 mb-2" }, cfg.label), campi,
    cfg.nota ? el("p", { class: "small text-muted mb-2" }, cfg.nota) : null,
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
    k.soglia ? el("div", { class: "small text-muted" }, `Soglia: ${k.soglia}`) : null,
    notaEquivalente(catalogo, k) ? el("div", { class: "small mt-1" }, icona("it-info-circle", "icon icon-sm icon-primary me-1"), notaEquivalente(catalogo, k)) : null,
    el("div", { class: "row mt-2" },
      el("div", { class: "col-lg-6 mb-3" }, el("p", { class: "mb-1" }, k.descrizione),
        k.tipo === "quantitativo" && k.misurazione ? el("p", { class: "small mb-1" }, el("strong", {}, "Come si misura: "), k.misurazione) : null,
        k.nota ? el("p", { class: "small mb-1" }, el("strong", {}, "Nota della norma: "), k.nota) : null,
        k.fonte && k.fonte !== "Interna" ? el("p", { class: "small mb-1" }, el("strong", {}, "Fonte dei dati: "), k.fonte) : null,
        k.interpretazione ? el("p", { class: "small mb-0" }, el("strong", {}, "Scelta interpretativa dello strumento: "), k.interpretazione) : null),
      el("div", { class: "col-lg-6" },
        titoloAiuto("Valutazione", `val-${k.id}`, TESTO_VALUTAZIONE, `valutazione di «${k.testo}»`),
        el("select", { id: `v-${k.id}`, class: "form-select w-auto", onchange: (e) => {
          v.valore = e.target.value;
          if (progressivo(k)) { v.percentuale = v.valore === "Sì" ? "100" : v.valore === "No" ? "0" : ""; aggiornaProgressivo(k, v); }
          salva(); render_nav(); } },
          catalogo.scoring.valutazioni.map((o) => el("option", { value: o, selected: o === v.valore }, lab(o)))),
        progressivo(k) ? el("div", { class: "mt-2" },
          el("label", { for: `p-${k.id}`, class: "form-label small mb-1" }, "Tasso raggiunto (%)"),
          el("input", { id: `p-${k.id}`, type: "number", class: "form-control w-auto", min: "0", step: "any", value: v.percentuale,
            oninput: (e) => {
              const t = tassoValido(e.target.value);
              if (e.target.value.trim() === "") { v.percentuale = ""; v.valore = "N/V"; }
              else if (t !== null) { v.percentuale = e.target.value.trim(); v.valore = Math.min(Math.max(t, 0), 100) >= 100 ? "Sì" : "No"; }
              else return;
              document.getElementById(`v-${k.id}`).value = v.valore; aggiornaProgressivo(k, v, false); salva(); render_nav();
            } }),
          el("div", { id: `punti-${k.id}`, class: "small mt-1", role: "status" }, riepilogoProgressivo(k, v))) : null,
        calcolatore(k, v),
        titoloAiuto("Note / evidenze", `note-${k.id}`, TESTO_NOTE, `note di «${k.testo}»`),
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
    : el("button", { class: "btn btn-primary", type: "button", onclick: () => { vista = "dash"; render({ titolo: true }); } }, "Vedi il punteggio");
  return el("section", {}, el("h1", { class: "h3" }, `Compila gli indicatori — fascia ${fascia}`),
    el("p", { class: "text-muted" }, "Per ogni indicatore scegli la valutazione e, se vuoi, annota le evidenze. Il punteggio si aggiorna da solo. I riferimenti a prospetti e paragrafi sono quelli del ", linkPrassi(), "."),
    el("div", { class: "comp" },
      el("nav", { "aria-label": "Aree di compilazione", class: "no-print" }, renderNav()),
      el("div", {},
        el("p", { class: "text-muted mb-1", id: "conteggio", "aria-live": "polite" }, conteggio()),
        el("h2", { id: "titolo-area", tabindex: "-1", class: "h4" }, icona(area.iconaSvg, "icon me-2"), area.nome),
        el("p", { class: "text-muted" }, area.descrizione),
        area.kpi.filter((k) => kpiApplicabile(k, fascia)).map(bloccoIndicatore),
        el("div", { class: "d-flex justify-content-between flex-wrap gap-2 mt-4 no-print" }, indietro, avanti))));
}

const COLORE_VALUTAZIONE = { "Sì": "#0b6e4f", No: "#b30000", "N/V": "#5c6f82" };

// Radar in SVG: gli assi sono numerati (1, 2, …) come le righe della tabella, che è l'alternativa testuale completa.
function radar(aree) {
  if (aree.length < 3) return null;
  const NS = "http://www.w3.org/2000/svg", C = [170, 160], R = 105, n = aree.length;
  const s = (tag, attrs = {}, ...figli) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); e.append(...figli); return e; };
  const poligono = (pts, attrs) => s("polygon", { points: pts.map((q) => q.map((x) => x.toFixed(1)).join(",")).join(" "), ...attrs });
  const pieno = Array(n).fill(100);
  return s("svg", { viewBox: "0 0 340 330", class: "radar", role: "img", "aria-labelledby": "radar-t radar-d" },
    s("title", { id: "radar-t" }, "Grafico radar del punteggio per area"),
    s("desc", { id: "radar-d" }, "Scala da 0 a 100%. " + aree.map((a, i) => `${i + 1} ${a.nome} ${a.score.toFixed(0)}%`).join("; ")),
    ...[25, 50, 75, 100].map((l) => poligono(puntiRadar(Array(n).fill(l), R, C), { fill: "none", stroke: "#8a99a8", "stroke-width": 1 })),
    ...puntiRadar(pieno, R, C).map((q) => s("line", { x1: C[0], y1: C[1], x2: q[0], y2: q[1], stroke: "#8a99a8", "stroke-width": 1 })),
    poligono(puntiRadar(aree.map((a) => a.score), R, C), { fill: "rgba(0,102,204,.25)", stroke: "#06c", "stroke-width": 2.5 }),
    ...puntiRadar(pieno, R + 20, C).map((q, i) => s("text", { x: q[0], y: q[1], "text-anchor": "middle", "dominant-baseline": "middle", "font-size": 16, "font-weight": 700, fill: "#1a1a1a" }, String(i + 1))));
}

function vistaDash() {
  const fascia = stato.azienda.fascia;
  const { scoreGlobale, areeDetails } = calcolaScoreGlobale(catalogo, stato.kpi_values, fascia);
  const ok = certificabile(catalogo, scoreGlobale), aree = areeDetails.filter((a) => a.totale > 0);
  const nc = calcolaKpiNonCompilati(catalogo, stato.kpi_values, fascia);
  const dist = distribuzioneValutazioni(catalogo, stato.kpi_values, fascia);
  const totDist = Object.values(dist).reduce((x, y) => x + y, 0) || 1;
  const soglia = catalogo.scoring.sogliaCertificazione;
  return el("section", {}, el("h1", { class: "h3" }, "Il tuo punteggio"),
    el("div", { class: "alert " + (ok ? "alert-success" : "alert-warning"), role: "status" },
      `Punteggio complessivo: ${scoreGlobale.toFixed(1)}% — ` + (ok ? `soglia di certificazione (${soglia}%) raggiunta` : `mancano ${(soglia - scoreGlobale).toFixed(1)} punti alla soglia del ${soglia}%`)),
    el("h2", { class: "h4 mt-4" }, "Punteggio per area"),
    el("p", { class: "small text-muted" }, `Il punteggio di ogni area è calcolato sugli indicatori previsti dalla norma per la fascia ${fascia}, e conta per il peso dell'area.`),
    el("div", { class: "row" },
      el("div", { class: "col-lg-5 mb-3" }, radar(aree)),
      el("div", { class: "col-lg-7 tab-punteggi" }, tabella(["N.", "Area", "Punteggio", "Compilati", "Contributo"], aree.map((a, i) => [
        String(i + 1), [icona(a.iconaSvg, "icon icon-sm me-1"), a.nome,
          el("span", { class: "d-block small d-md-none" }, `${a.completati} di ${a.totale} compilati · contributo ${a.contributo.toFixed(1)} su ${a.peso}`)],
        el("div", {}, `${a.score.toFixed(1)}%`, el("div", { class: "barra", "aria-hidden": "true" }, el("span", { style: `width:${a.score}%;background:${a.colore}` }))),
        `${a.completati}/${a.totale}`, `${a.contributo.toFixed(1)}/${a.peso}`])))),
    el("h2", { class: "h4 mt-4" }, "Distribuzione delle valutazioni"),
    el("div", { class: "dist", "aria-hidden": "true" }, Object.entries(dist).filter(([, n]) => n > 0).map(([v, n]) =>
      el("span", { style: `width:${(n / totDist) * 100}%;background:${COLORE_VALUTAZIONE[v]}` }))),
    el("ul", { class: "list-unstyled dist-lista" }, Object.entries(dist).map(([v, n]) => el("li", {},
      el("span", { class: "campione", style: `background:${COLORE_VALUTAZIONE[v]}`, "aria-hidden": "true" }), `${lab(v)}: ${n} (${Math.round((n / totDist) * 100)}%)`))),
    el("h2", { class: "h4 mt-4" }, "Indicatori da rendicontare non ancora compilati"),
    nc.length === 0 ? el("p", {}, "Nessuno: tutti gli indicatori da rendicontare sono compilati.") : el("details", { open: "" },
      el("summary", {}, `${nc.length} da compilare`),
      el("ul", { class: "list-unstyled mt-2", id: "da-compilare" }, nc.map((m) => el("li", { class: "mb-2" },
        el("strong", {}, m.area), " — ", m.kpi.testo, " ",
        el("button", { class: "btn btn-sm btn-outline-primary ms-1 no-print", type: "button",
          onclick: () => { vista = "comp"; apriArea(catalogo.aree.find((a) => a.nome === m.area).id); } }, "Compila")))),
    ),
    el("button", { class: "btn btn-outline-primary mt-3 no-print", type: "button", onclick: () => window.print() }, "Stampa"));
}

const tabella = (intest, righe) => el("div", { class: "table-responsive" }, el("table", { class: "table table-sm" },
  el("thead", {}, el("tr", {}, intest.map((t) => el("th", { scope: "col" }, t)))),
  el("tbody", {}, righe.map((r) => el("tr", {}, r.map((c) => el("td", {}, c)))))));
const pp = (x) => `${x >= 0 ? "+" : ""}${x.toFixed(1)} punti`;

// Righe di dettaglio sotto l'indicatore nel rapporto: compaiono solo se ci sono (niente colonne quasi vuote).
function dettagliReport(k, v) {
  const riga = (titolo, ...testo) => el("div", { class: "small mt-1" }, el("strong", {}, `${titolo}: `), ...testo);
  const nodi = [];
  const c = v.percentuale ? descriviCalcolo(catalogo, k.id, stato.calc_data[k.id], v.valore) : null;   // percentuale piena = calcolo applicato
  if (c) nodi.push(el("div", { class: "small mt-1" }, el("strong", {}, "Calcolo:"),
    el("ul", { class: "mb-0 ps-3" }, c.dati.map((d) => el("li", {}, `${d.etichetta}: ${d.valore}`))),
    c.tendenza ? el("div", {}, `Tendenza: ${c.tendenza}`) : null,
    c.soglia ? el("div", {}, `Soglia: ${c.soglia}`) : null,
    el("div", {}, `${c.etichetta}: ${c.valore.toFixed(1)} → ${progressivo(k) ? riepilogoProgressivo(k, v) : c.valutazione}`, c.sceltaAMano ? ` (valutazione scelta a mano: ${lab(v.valore)})` : "")));
  else if (v.percentuale) nodi.push(riga("Valore indicato", v.percentuale));
  if (v.note) nodi.push(riga("Note / evidenze", v.note));
  return nodi;
}

// Le letture dello strumento dove la norma è ambigua o silente, per le sole fasce a cui si applicano.
function scelteReport(fascia) {
  const scelte = (catalogo.scelteInterpretative ?? []).filter((s) => s.fasce.includes(fascia));
  if (!scelte.length) return null;
  return el("div", { class: "mb-4", id: "scelte-interpretative" },
    el("h2", { class: "h5" }, "Scelte interpretative"),
    el("p", { class: "small" }, "Dove la norma è ambigua o non dice come procedere, il punteggio si basa su queste letture dello strumento, non verificate con UNI (riferimenti: ", linkPrassi(), "):"),
    el("ul", { class: "small" }, scelte.map((s) => el("li", { class: "mb-2" }, el("strong", {}, `${s.titolo}. `), s.testo,
      el("span", { class: "d-block text-muted" }, `Riferimento: ${s.riferimento}`)))));
}

function vistaRep() {
  const a = stato.azienda, fascia = a.fascia, cl = catalogo.cluster.find((c) => c.id === fascia), ateco = trovaAteco(catalogo, a.ateco);
  const { scoreGlobale, areeDetails } = calcolaScoreGlobale(catalogo, stato.kpi_values, fascia);
  const soglia = catalogo.scoring.sogliaCertificazione;
  return el("section", {},
    el("h1", { class: "h3" }, "Rapporto di autovalutazione UNI/PdR 125:2022"),
    el("p", {}, `${a.nome || "—"}${ateco ? ` · settore: ${ateco.etichetta} (ATECO ${a.ateco})` : ""} · anno ${a.anno} · fascia ${fascia} (${cl.nome}, ${cl.range})`),
    el("p", { class: "fw-bold" }, `Punteggio complessivo: ${scoreGlobale.toFixed(1)}% — soglia del ${soglia}% ${certificabile(catalogo, scoreGlobale) ? "raggiunta" : "non raggiunta"}`),
    areeDetails.filter((x) => x.totale > 0).map((area) => el("div", { class: "mb-4" },
      el("h2", { class: "h5" }, icona(area.iconaSvg, "icon me-1"), ` ${area.nome} — ${area.score.toFixed(1)}% (${area.completati}/${area.totale} indicatori compilati)`),
      tabella(["Indicatore", "Valutazione"], area.kpi.filter((k) => kpiApplicabile(k, fascia)).map((k) => {
        const v = stato.kpi_values[k.id];
        const q = progressivo(k) ? quotaRaggiunta(k, v) : null;
        return [[el("div", {}, k.testo), ...dettagliReport(k, v)], q === null ? lab(v.valore) : `${percentuale(q)} del valore dell'indicatore`];
      })))),
    scelteReport(fascia),
    el("p", { class: "small text-muted" }, `Generato il ${new Date().toLocaleDateString("it-IT")}. Autovalutazione: non sostituisce la certificazione rilasciata da un organismo accreditato.`),
    el("button", { class: "btn btn-primary no-print", type: "button", onclick: () => window.print() }, "Stampa / salva PDF"));
}

function vistaConf() {
  const corr = { azienda: stato.azienda, kpi_values: stato.kpi_values }, sto = stato.storico;
  const salvaAnno = () => {
    const anno = stato.azienda.anno;
    if (sto.some((e) => e.azienda.anno === anno)) messaggio = { tipo: "warning", testo: `L'anno ${anno} è già presente nello storico.` };
    else {
      sto.push(structuredClone({ azienda: stato.azienda, kpi_values: stato.kpi_values, calc_data: stato.calc_data }));
      sto.sort((x, y) => x.azienda.anno - y.azienda.anno); salva();
      messaggio = { tipo: "success", testo: `Anno ${anno} salvato nello storico.` };
    }
    render();
  };
  const testa = [el("h1", { class: "h3" }, "Confronto tra anni"),
    messaggio ? el("div", { class: `alert alert-${messaggio.tipo}`, role: "status" }, messaggio.testo) : null,
    el("button", { class: "btn btn-primary mb-3 no-print", type: "button", id: "salva-anno", onclick: salvaAnno }, `Salva l'anno ${stato.azienda.anno} nello storico`)];
  if (!sto.length) return el("section", {}, testa, el("p", {}, "Nessuna annualità salvata: salva l'anno corrente per attivare il confronto."));
  const rif = sto.find((e) => e.azienda.anno === annoRif) ?? sto[sto.length - 1];
  const r = confrontaAnni(catalogo, corr, rif);
  const score = (e) => calcolaScoreGlobale(catalogo, e.kpi_values, e.azienda.fascia).scoreGlobale;
  const serie = [...sto.map((e) => ({ anno: `${e.azienda.anno}`, s: score(e) })), { anno: `${stato.azienda.anno} (corrente)`, s: r.scoreCorrente }]
    .sort((x, y) => parseInt(x.anno) - parseInt(y.anno));
  return el("section", {}, testa,
    el("div", { class: "mb-3" },
      el("label", { for: "rif", class: "form-label d-block" }, "Anno di riferimento"),
      el("select", { id: "rif", class: "form-select w-auto", onchange: (e) => { annoRif = Number(e.target.value); render(); } },
        sto.map((e) => el("option", { value: e.azienda.anno, selected: e === rif }, e.azienda.anno)))),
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
      el("button", { class: "btn btn-sm btn-outline-primary", type: "button", "data-foco": `carica-${e.azienda.anno}`, onclick: () => {
        stato.azienda = structuredClone(e.azienda); stato.kpi_values = structuredClone(e.kpi_values); stato.calc_data = structuredClone(e.calc_data ?? {});
        salva(); messaggio = { tipo: "success", testo: `Anno ${e.azienda.anno} caricato come annualità corrente.` }; render(); } }, "Carica"),
      el("button", { class: "btn btn-sm btn-outline-danger", type: "button", "data-foco": `elimina-${e.azienda.anno}`, onclick: () => {
        if (confirm(`Eliminare ${e.azienda.anno} dallo storico?`)) { stato.storico = stato.storico.filter((x) => x !== e); salva(); render(); document.getElementById("salva-anno")?.focus(); } } }, "Elimina"))));
}

function vistaDati() {
  const scarica = () => {
    const blob = new Blob([JSON.stringify(creaExport(catalogo, stato), null, 2)], { type: "application/json" });
    const a = el("a", { href: URL.createObjectURL(blob), download: nomeFile(stato.azienda, new Date(), "json") });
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
    el("input", { id: "file-dati", type: "file", accept: "application/json", class: "visually-hidden file-dati", onchange: carica }),
    el("label", { for: "file-dati", class: "btn btn-outline-primary mb-0" }, "Apri un file salvato (JSON)"),
    el("button", { class: "btn btn-outline-danger ms-2", type: "button",
      onclick: () => { if (confirm("Cancellare tutti i dati inseriti?")) { stato = statoIniziale(catalogo); salva(); render(); } } }, "Cancella tutti i dati"));
}

// Dopo ogni disegno della pagina il focus non deve andare perso: si cambia vista → titolo della vista;
// altre azioni nella stessa vista → si ripristina il controllo che aveva il focus (id o data-foco).
const chiaveFoco = () => { const a = document.activeElement; return a && a !== document.body ? (a.id || a.dataset?.foco || null) : null; };
const ripristinaFoco = (k) => { if (k) (document.getElementById(k) ?? document.querySelector(`[data-foco="${CSS.escape(k)}"]`))?.focus(); };

// Il browser propone come nome del PDF il titolo della pagina: durante la stampa diventa lo stesso nome file dell'esportazione.
let titoloPagina = null;
window.addEventListener("beforeprint", () => { titoloPagina = document.title; document.title = nomeFile(stato?.azienda); });
window.addEventListener("afterprint", () => { if (titoloPagina !== null) { document.title = titoloPagina; titoloPagina = null; } });

function render({ titolo = false } = {}) {
  const k = chiaveFoco();
  renderTabs();
  const main = document.getElementById("main");
  main.replaceChildren({ intro: vistaIntro, org: vistaOrg, comp: vistaComp, dash: vistaDash, conf: vistaConf, rep: vistaRep, dati: vistaDati }[vista]());
  const h1 = main.querySelector("h1");
  if (h1) { h1.tabIndex = -1; h1.id = "titolo-vista"; }
  document.title = `${VISTE[vista]} — Strumento di autovalutazione UNI/PdR 125:2022`;
  if (titolo) h1?.focus(); else ripristinaFoco(k);
}

try {
  catalogo = await (await fetch("static/data/kpi-catalog.json")).json();
  const salvato = ripristina();
  stato = salvato ?? statoIniziale(catalogo);
  haDatiSalvati = salvato !== null && salvato !== undefined;       // la pagina iniziale è sempre la presentazione
  render();
} catch (e) {
  document.getElementById("main").textContent = "Impossibile caricare il catalogo. Se apri il file direttamente, avvia un server locale: python -m http.server -d frontend";
}
