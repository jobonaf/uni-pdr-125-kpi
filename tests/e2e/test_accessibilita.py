# tests/e2e/test_accessibilita.py — scansione automatica WCAG 2.1 AA con axe-core (issue #9, #10, #12, #27)
# e controllo di responsività (nessuno scorrimento orizzontale) a larghezze di mobile, tablet e desktop.
import pathlib

import pytest

from .conftest import VISTE, area, vai

AXE = pathlib.Path(__file__).parent / "vendor" / "axe.min.js"
TAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"]


def _prepara(p):
    """Stato con dati reali, perché alcune viste sono vuote senza storico."""
    vai(p, "Organizzazione")
    p.fill("#nome", "ARPA FVG"); p.click("text=Fascia 1"); vai(p, "Compilazione"); area(p, "cultura")
    p.select_option("#v-c1", "Sì"); area(p, "retribuzione"); p.select_option("#v-r1", "No")
    vai(p, "Confronto"); p.click("text=Salva l'anno")
    vai(p, "Compilazione"); area(p, "cultura"); p.select_option("#v-c1", "No")


@pytest.mark.parametrize("vista", VISTE)
def test_nessuna_violazione_axe(pagina, vista):
    pagina.add_script_tag(path=str(AXE))
    _prepara(pagina); vai(pagina, vista)
    r = pagina.evaluate("tag => axe.run(document, { runOnly: { type: 'tag', values: tag } })", TAG)
    assert not r["violations"], "\n".join(
        f"[{v['impact']}] {v['id']}: {v['help']} — {[n['target'] for n in v['nodes']][:3]}" for v in r["violations"])


@pytest.mark.parametrize("larghezza", [360, 390, 768, 1280])
@pytest.mark.parametrize("vista", VISTE)
def test_nessuno_scorrimento_orizzontale(browser, url, vista, larghezza):
    ctx = browser.new_context(viewport={"width": larghezza, "height": 800}); p = ctx.new_page(); p.goto(url); p.wait_for_selector("h1")
    _prepara(p); vai(p, vista)
    assert not p.evaluate("document.documentElement.scrollWidth > innerWidth"), f"{vista} a {larghezza}px"
    ctx.close()


@pytest.mark.parametrize("vista", VISTE)
def test_testo_non_troppo_piccolo(pagina, vista):
    """Linee guida AgID: testo base 18 px, nessun testo visibile sotto i 14 px."""
    _prepara(pagina); vai(pagina, vista)
    assert pagina.evaluate("parseFloat(getComputedStyle(document.body).fontSize)") >= 18
    piccoli = pagina.evaluate("""() => { const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const n = w.currentNode, t = n.textContent.trim(), e = n.parentElement;
        if (!t || !e || e.closest('script,style,noscript,.visually-hidden')) continue;
        const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
        const px = parseFloat(getComputedStyle(e).fontSize); if (px < 14) out.push(px + 'px: ' + t.slice(0, 40)); }
      return out; }""")
    assert not piccoli, piccoli[:5]


@pytest.mark.parametrize("vista", VISTE)
def test_nessuna_parola_inglese_nei_testi(pagina, vista):
    """Interfaccia in italiano: niente Dashboard/Report/Score; «KPI» solo come «(KPI)» accanto a «indicatori»."""
    import re
    _prepara(pagina); vai(pagina, vista)
    testo = pagina.inner_text("body").replace("(KPI)", "")
    trovate = set(re.findall(r"\b(Dashboard|Report|Score|score|KPI|Download|Upload|Loading)\b", testo))
    assert not trovate, f"{vista}: parole da sostituire: {trovate}"
