# tests/e2e/test_correzioni_accessibilita.py
# Difetti N1–N8 trovati preparando la verifica manuale (docs/verifica-accessibilita.md, sezione 2).
# Questi test non sostituiscono la prova con un lettore di schermo vero: impediscono solo che tornino.
import pytest

from .conftest import ETICHETTE, VISTE, tab, vai


def test_n1_focus_sul_titolo_dopo_il_cambio_di_scheda(pagina):
    p = pagina
    p.focus(tab("Compilazione")); p.keyboard.press("Enter")
    assert p.evaluate("document.activeElement.id") == "titolo-vista"
    assert "Compila gli indicatori" in p.evaluate("document.activeElement.textContent")


def test_n1_focus_conservato_nelle_azioni_nella_stessa_vista(pagina):
    p = pagina
    p.focus("button[role=radio]:has-text('Fascia 2')"); p.keyboard.press("Space")        # le card vengono ricreate
    assert p.evaluate("document.activeElement.dataset.foco") == "fascia-2"
    vai(p, "Confronto"); p.focus("#salva-anno"); p.keyboard.press("Enter")
    assert p.evaluate("document.activeElement.id") == "salva-anno"
    p.once("dialog", lambda d: d.accept())
    p.focus("button[data-foco^='elimina-']"); p.keyboard.press("Enter")
    assert p.evaluate("document.activeElement.id") == "salva-anno"                         # la voce non c'è più: focus sul pulsante vicino


def test_n2_main_senza_aria_live(pagina):
    assert pagina.get_attribute("main", "aria-live") is None
    assert pagina.get_attribute("main", "tabindex") == "-1"                                # destinazione del link «Salta al contenuto»


def test_n3_nome_accessibile_dei_campi_senza_testo_estraneo(pagina):
    p = pagina
    assert p.get_by_role("textbox", name="Nome", exact=True).count() == 1
    assert p.get_by_role("combobox", name="Settore ATECO", exact=True).count() == 1
    assert p.get_by_role("textbox", name="Settore", exact=True).count() == 0           # il settore libero non c'è più
    assert p.get_by_role("spinbutton", name="Anno", exact=True).count() == 1
    assert p.get_by_role("heading", name="Fascia dimensionale", exact=True).count() == 1


def test_n7_pulsanti_di_aiuto_con_nomi_distinti(pagina):
    p = pagina
    def nomi():
        return p.locator("button[aria-controls^='aiuto-']").evaluate_all("els => els.map(e => e.textContent.trim())")
    n = nomi()
    assert len(n) >= 4 and len(set(n)) == len(n) and all(x.startswith("Spiegazione: ") for x in n)
    vai(p, "Compilazione")
    n = nomi()
    assert len(n) > 10 and len(set(n)) == len(n), "nomi duplicati tra i pulsanti (i)"


def test_n4_fasce_con_le_frecce(pagina):
    p = pagina
    def scelta():
        return p.evaluate("document.querySelector('button[role=radio][aria-checked=true]').dataset.foco")
    assert p.locator("button[role=radio][tabindex='0']").count() == 1 and p.locator("button[role=radio][tabindex='-1']").count() == 3
    p.focus("button[role=radio][tabindex='0']")
    assert scelta() == "fascia-3"
    p.keyboard.press("ArrowRight"); assert scelta() == "fascia-4" and p.evaluate("document.activeElement.dataset.foco") == "fascia-4"
    p.keyboard.press("ArrowRight"); assert scelta() == "fascia-1"                           # ricomincia dall'inizio
    p.keyboard.press("ArrowLeft"); assert scelta() == "fascia-4"
    p.keyboard.press("ArrowUp"); assert scelta() == "fascia-3"


@pytest.mark.parametrize("vista", VISTE)
def test_n5_titolo_della_pagina_per_vista(pagina, vista):
    vai(pagina, vista)
    assert pagina.title().startswith(ETICHETTE[vista]) and "UNI/PdR 125" in pagina.title()


def test_n5_titoli_della_pagina_tutti_diversi(pagina):
    titoli = set()
    for v in VISTE:
        vai(pagina, v); titoli.add(pagina.title())
    assert len(titoli) == len(VISTE)


def test_n6_link_salta_al_contenuto(pagina_iniziale):
    p = pagina_iniziale                                                                     # nessun controllo ha ancora il focus
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.textContent.trim()") == "Salta al contenuto"
    box = p.locator("a.salta").bounding_box()
    assert box["x"] >= 0 and box["y"] >= 0                                                  # visibile quando ha il focus
    p.keyboard.press("Enter")
    assert p.evaluate("document.activeElement.id") == "main"


def test_footer_con_avviso_e_segnalazione_di_accessibilita(pagina):
    p = pagina
    assert p.get_by_role("contentinfo").count() == 1 and "Accessibilità" in p.inner_text("footer")
    assert p.get_by_role("link", name="Segnala un problema di accessibilità").count() == 1


def test_n8_apertura_del_file_da_tastiera(pagina):
    p = pagina
    vai(p, "Salva / carica")
    assert p.get_attribute("#file-dati", "hidden") is None
    p.focus("text=Scarica il file dei dati"); p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.id") == "file-dati"
    assert p.evaluate("getComputedStyle(document.querySelector('label[for=file-dati]')).outlineStyle") == "solid"   # il focus si vede
