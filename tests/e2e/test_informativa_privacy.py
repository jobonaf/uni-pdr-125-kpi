# tests/e2e/test_informativa_privacy.py — link all'informativa dal footer di ogni vista e accessibilità della pagina informativa
# (Linee guida di design PA, 4.2: link all'informativa visibile su ogni pagina).
import pathlib

import pytest

from .conftest import VISTE, vai

AXE = pathlib.Path(__file__).parent / "vendor" / "axe.min.js"
TAG = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "best-practice"]


@pytest.fixture
def url_informativa(url):
    return url.replace("index.html", "informativa-privacy.html")


@pytest.mark.parametrize("vista", VISTE)
def test_link_informativa_nel_footer_di_ogni_vista(pagina, vista):
    vai(pagina, vista)
    assert pagina.locator("footer").get_by_role("link", name="Informativa sulla privacy").count() == 1
    assert pagina.locator("footer").get_by_role("link", name="EUPL-1.2").count() == 1
    assert "Versione" in pagina.inner_text("footer")
    assert pagina.locator("footer a[href='mailto:jobonaf@proton.me']").count() == 1


def test_dal_footer_si_apre_l_informativa_e_si_torna_allo_strumento(pagina):
    pagina.locator("footer").get_by_role("link", name="Informativa sulla privacy").click()
    pagina.wait_for_selector("h1:has-text('Informativa sulla privacy')")
    assert pagina.title().startswith("Informativa sulla privacy")
    pagina.get_by_role("link", name="Torna allo strumento").click()
    pagina.wait_for_selector("button.nav-link")


def _apri(contesto, indirizzo):
    p = contesto.new_page(); errori = []
    p.on("pageerror", lambda e: errori.append(str(e)))
    p.on("response", lambda r: r.status >= 400 and errori.append(f"{r.status} {r.url}"))
    p.goto(indirizzo); p.wait_for_selector("h1")
    return p, errori


def test_informativa_nessuna_violazione_axe(contesto, url_informativa):
    p, errori = _apri(contesto, url_informativa)
    p.add_script_tag(path=str(AXE))
    r = p.evaluate("tag => axe.run(document, { runOnly: { type: 'tag', values: tag } })", TAG)
    assert not r["violations"], "\n".join(f"[{v['impact']}] {v['id']}: {v['help']}" for v in r["violations"])
    assert not errori


@pytest.mark.parametrize("larghezza", [360, 768, 1280])
def test_informativa_responsiva_e_testo_leggibile(browser, url_informativa, larghezza):
    ctx = browser.new_context(viewport={"width": larghezza, "height": 800}); p = ctx.new_page()
    p.goto(url_informativa); p.wait_for_selector("h1")
    assert not p.evaluate("document.documentElement.scrollWidth > innerWidth")
    assert p.evaluate("parseFloat(getComputedStyle(document.body).fontSize)") >= 18
    piccoli = p.evaluate("""() => { const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      while (w.nextNode()) { const n = w.currentNode, t = n.textContent.trim(), e = n.parentElement;
        if (!t || !e || e.closest('script,style,noscript')) continue; const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
        const px = parseFloat(getComputedStyle(e).fontSize); if (px < 14) out.push(px + 'px: ' + t.slice(0, 40)); }
      return out; }""")
    assert not piccoli, piccoli[:5]
    ctx.close()


def test_informativa_salta_al_contenuto(contesto, url_informativa):
    p, _ = _apri(contesto, url_informativa)
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.textContent.trim()") == "Salta al contenuto"
    p.keyboard.press("Enter")
    assert p.evaluate("document.activeElement.id") == "main"
