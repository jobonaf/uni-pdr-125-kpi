# tests/e2e/test_flusso_utente.py — interazione completa, persistenza, import/export (issue #25, #27).
import re
import json

import pytest

from .conftest import NOMI_AREE, area, tab, vai


def test_flusso_completo(pagina):
    p = pagina
    p.fill("#nome", "ARPA FVG"); p.fill("#anno", "2025"); p.click("text=Fascia 1")
    vai(p, "Compilazione")
    p.select_option("#v-c1", "Sì"); area(p, "retribuzione"); p.select_option("#v-r1", "No")
    vai(p, "Dashboard")
    assert "Punteggio complessivo: 15.0%" in p.inner_text(".alert")
    vai(p, "Confronto"); p.click("text=Salva l'anno 2025")
    assert "salvato nello storico" in p.inner_text(".alert")
    vai(p, "Organizzazione"); p.fill("#anno", "2026")
    vai(p, "Compilazione"); area(p, "cultura")
    p.select_option("#v-c1", "Sì"); area(p, "retribuzione"); p.select_option("#v-r1", "Sì")
    p.fill("textarea[aria-label^='Note: ']", "Verbale CdA")
    vai(p, "Confronto")
    assert "(+20.0 punti)" in p.inner_text("p.fw-bold")
    assert p.locator("[aria-label=migliorato]").count() == 1       # solo r1 migliora (No → Sì); c1 resta Sì
    vai(p, "Report")
    testo = p.inner_text("main")
    assert "ARPA FVG" in testo and "Verbale CdA" in testo and "fascia 1" in testo
    assert not p.errori


def test_calcolatore(pagina):
    p = pagina
    p.click("text=Fascia 1"); vai(p, "Compilazione"); area(p, "retribuzione")
    box = "details.mt-2:has(#c-r1-retr_uomini)"
    p.locator(box + " > summary").click()
    p.locator(box + " button").click()
    assert "Compila tutti i campi" in p.locator(box + " [role=status]").inner_text()
    p.fill("#c-r1-retr_uomini", "30000"); p.fill("#c-r1-retr_donne", "27000")
    p.locator(box + " button").click()
    assert "Compila tutti i campi" in p.locator(box + " [role=status]").inner_text()      # manca la differenza dell'anno precedente
    assert "Nessun dato del 2025 nello storico" in p.locator(box).inner_text()
    p.fill("#c-r1-gap_prec", "20"); p.locator(box + " button").click()
    assert p.input_value("#v-r1") == "No"           # 10% non è inferiore al 10%: soglia non raggiunta
    assert "10.0" in p.locator(box + " [role=status]").inner_text()


def test_persistenza_tra_sessioni(contesto, url, browser):
    p = contesto.new_page(); p.goto(url); p.wait_for_selector("h1"); vai(p, "Organizzazione")
    p.fill("#nome", "Ente di prova"); p.click("text=Fascia 2"); vai(p, "Compilazione")
    p.select_option("#v-c1", "Sì")
    p.close()
    p2 = contesto.new_page(); p2.goto(url); p2.wait_for_selector("h1")        # "nuova sessione", stesso browser
    vai(p2, "Organizzazione"); assert p2.input_value("#nome") == "Ente di prova"
    vai(p2, "Compilazione"); assert p2.input_value("#v-c1") == "Sì"
    altro = browser.new_context(); p3 = altro.new_page(); p3.goto(url); p3.wait_for_selector("h1")
    assert p3.inner_text("h1") == "Autovalutazione sulla parità di genere"      # prima visita: la presentazione
    vai(p3, "Organizzazione"); assert p3.input_value("#nome") == ""                                    # un altro profilo parte vuoto
    altro.close()


def test_stato_salvato_corrotto_non_blocca_la_pagina(contesto, url):
    p = contesto.new_page(); p.goto(url)
    p.evaluate("localStorage.setItem('uni-pdr-125-kpi:stato', '{non json')")
    p.reload(); p.wait_for_selector("h1"); vai(p, "Organizzazione")
    assert p.input_value("#nome") == ""


def test_export_import(pagina, contesto, url, tmp_path):
    p = pagina
    p.fill("#nome", "ARPA"); p.click("text=Fascia 1"); vai(p, "Compilazione"); p.select_option("#v-c1", "Sì")
    vai(p, "Salva / carica")
    with p.expect_download() as d:
        p.click("text=Scarica il file dei dati")
    dati = json.load(open(d.value.path(), encoding="utf-8"))
    assert dati["version"] == "2.0" and dati["kpi_values"]["c1"]["valore"] == "Sì"

    nuova = contesto.browser.new_context(); q = nuova.new_page(); q.goto(url); q.wait_for_selector("h1")
    vai(q, "Salva / carica")
    q.set_input_files("input[type=file]", d.value.path())
    q.wait_for_selector(".alert-success:has-text('File caricato')")
    vai(q, "Compilazione"); assert q.input_value("#v-c1") == "Sì"

    cattivo = tmp_path / "x.json"; cattivo.write_text(json.dumps({"azienda": {"fascia": 9}, "kpi_values": {}}))
    vai(q, "Salva / carica"); q.set_input_files("input[type=file]", str(cattivo))
    q.wait_for_selector(".alert-danger:has-text('Fascia non valida')")
    nonjson = tmp_path / "y.json"; nonjson.write_text("non è json")
    q.set_input_files("input[type=file]", str(nonjson))
    q.wait_for_selector(".alert-danger:has-text('non è leggibile')")
    nuova.close()


def test_navigazione_da_tastiera(pagina):
    """Tutto è raggiungibile e azionabile senza mouse (issue #9/#12): schede, fascia, valutazione."""
    p = pagina
    p.focus(tab("Organizzazione"))
    p.keyboard.press("Tab"); p.keyboard.press("Enter")                    # scheda successiva: Compilazione
    assert "Compila gli indicatori" in p.inner_text("h1")
    p.focus(tab("Organizzazione")); p.keyboard.press("Enter")
    p.focus("button[role=radio]:has-text('Fascia 2')"); p.keyboard.press("Space")
    assert p.get_attribute("button[role=radio]:has-text('Fascia 2')", "aria-checked") == "true"
    p.focus(tab("Compilazione")); p.keyboard.press("Enter")
    p.focus("select"); p.keyboard.press("ArrowDown")                      # cambia valutazione con la tastiera
    assert p.evaluate("document.querySelector('select').value") != "N/V"
    focus = p.evaluate("getComputedStyle(document.activeElement).outlineStyle + '|' + getComputedStyle(document.activeElement).boxShadow")
    assert focus.strip("|") not in ("", "none|none"), "indicatore di focus non visibile"


def test_icona_aiuto_apribile_da_tastiera(pagina):
    """Le icone (i) sono pulsanti: si aprono con Invio, espongono lo stato (aria-expanded) e si richiudono."""
    p = pagina
    b = p.locator("button[aria-controls='aiuto-nome']")
    b.focus(); assert b.get_attribute("aria-expanded") == "false" and not p.is_visible("#aiuto-nome")
    p.keyboard.press("Enter")
    assert b.get_attribute("aria-expanded") == "true" and "Compare nel rapporto" in p.inner_text("#aiuto-nome")
    p.keyboard.press("Enter")
    assert b.get_attribute("aria-expanded") == "false" and not p.is_visible("#aiuto-nome")
    vai(p, "Compilazione")
    assert p.locator("button[aria-controls^='aiuto-val-']").count() > 0 and p.locator("button[aria-controls^='aiuto-note-']").count() > 0


NAV = 'nav[aria-label="Aree di compilazione"]'


def test_compilazione_a_settori(pagina):
    """Issue #18: una sola area per volta, con stato per area, «Area N di M» e focus spostato al cambio area."""
    p = pagina
    vai(p, "Compilazione")
    n = p.locator(NAV + " button").count()
    assert n == len(NOMI_AREE) and p.locator("h2#titolo-area").count() == 1
    assert p.get_attribute(NAV + " li:first-child button", "aria-current") == "step"
    assert f"Area 1 di {n}" in p.inner_text("#conteggio")
    p.click("text=Area successiva")
    assert f"Area 2 di {n}" in p.inner_text("#conteggio")
    assert p.evaluate("document.activeElement.id") == "titolo-area"          # focus al titolo della nuova area
    assert p.get_attribute(NAV + " li:nth-child(2) button", "aria-current") == "step"
    p.click("text=Area precedente")
    assert f"Area 1 di {n}" in p.inner_text("#conteggio")


def test_stato_di_compilazione_per_area(pagina):
    p = pagina
    vai(p, "Compilazione")
    totale = p.locator(".kpi select").count()
    primo = NAV + " li:first-child button"
    assert f"0 di {totale} compilati" in p.inner_text(primo)
    assert p.inner_text("#conteggio").split("·")[1].strip().startswith("0 di ")      # nessun indicatore compilato in tutto
    for i in range(totale):
        p.locator(".kpi select").nth(i).select_option("Sì")
    assert f"{totale} di {totale} compilati" in p.inner_text(primo)
    assert p.locator(primo + " svg").count() == 2                              # icona dell'area + spunta di area completa
    assert f"{totale} di " in p.inner_text("#conteggio")


def test_descrizione_estesa_sempre_visibile_accanto_alle_note(pagina):
    p = pagina
    vai(p, "Compilazione")
    blocco = p.locator(".kpi").first
    assert "Che cosa significa" not in blocco.inner_text()                      # niente titolino: la descrizione parla da sé
    desc = blocco.locator("p").first
    assert desc.is_visible() and len(desc.inner_text()) > 30                   # non è nascosta in un riquadro da aprire
    assert blocco.locator("textarea").is_visible()
    d, t = desc.bounding_box(), blocco.locator("textarea").bounding_box()
    assert t["x"] > d["x"] + d["width"] - 1                                    # a destra della descrizione (schermo largo)


def test_posizione_elenco_aree(browser, url):
    """A sinistra sugli schermi larghi, sopra il contenuto sul telefono."""
    for larghezza, a_sinistra in ((1280, True), (390, False)):
        ctx = browser.new_context(viewport={"width": larghezza, "height": 800}); q = ctx.new_page(); q.goto(url); q.wait_for_selector("h1")
        vai(q, "Compilazione")
        nav, corpo = q.locator(NAV).bounding_box(), q.locator("#titolo-area").bounding_box()
        if a_sinistra:
            assert nav["x"] + nav["width"] <= corpo["x"] + 1, "elenco non a sinistra"
        else:
            assert nav["y"] + nav["height"] <= corpo["y"] + 1, "elenco non sopra il contenuto"
        assert not q.evaluate("document.documentElement.scrollWidth > innerWidth")
        ctx.close()


def test_ultima_area_porta_al_punteggio(pagina):
    p = pagina
    vai(p, "Compilazione")
    for _ in range(len(NOMI_AREE) - 1):
        p.click("text=Area successiva")
    p.click("text=Vedi il punteggio")
    assert "Il tuo punteggio" in p.inner_text("h1")


def test_pagina_punteggio_parita_con_streamlit(pagina):
    """Radar, tabella per area, distribuzione delle valutazioni ed elenco da compilare (docs/dismissione-streamlit.md)."""
    import re
    from .conftest import _CATALOGO
    p = pagina
    p.click("text=Fascia 1"); vai(p, "Compilazione"); area(p, "cultura"); p.select_option("#v-c1", "Sì")
    vai(p, "Dashboard")
    assert p.get_attribute("svg.radar", "role") == "img" and "Grafico radar" in p.text_content("svg.radar title")
    righe = p.locator("section table").first.locator("tbody tr").count()
    assert righe >= 3 and p.locator("svg.radar text").count() == righe          # un asse numerato per ogni riga della tabella
    assert "1 Cultura" in p.text_content("svg.radar desc")
    applicabili = sum(1 for a in _CATALOGO["aree"] for k in a["kpi"] if 1 in k["fasceRichieste"])
    voci = p.locator("ul.dist-lista li").all_inner_texts()
    assert sum(int(re.search(r": (\d+) ", v).group(1)) for v in voci) == applicabili
    assert any(v.startswith("Sì: 1 ") for v in voci)
    n = int(re.match(r"(\d+) da compilare", p.inner_text("details summary")).group(1))
    assert n > 0 and p.locator("#da-compilare li").count() == n
    p.locator("#da-compilare li button").first.click()
    assert "Compila gli indicatori" in p.inner_text("h1") and p.evaluate("document.activeElement.id") == "titolo-area"


def test_nota_sugli_indicatori_equivalenti(pagina):
    """Issue #14: oc1/oc2 e oc3/oc4 spiegano a quale fascia si applicano e dove trovare l'altro indicatore."""
    p = pagina
    p.click("text=Fascia 1"); vai(p, "Compilazione"); area(p, "crescita")
    assert "Applicabile alle organizzazioni di fascia 1–2" in p.inner_text("main") and "media di settore" in p.inner_text("main")
    vai(p, "Organizzazione"); p.click("text=Fascia 3"); vai(p, "Compilazione"); area(p, "crescita")
    assert "Applicabile alle organizzazioni di fascia 3–4" in p.inner_text("main") and "biennio precedente" in p.inner_text("main")


def test_calcolatore_per_ogni_indicatore_quantitativo_in_ogni_fascia(pagina):
    """Issue #15: tutti gli indicatori quantitativi applicabili alla fascia hanno il loro calcolatore."""
    from .conftest import _CATALOGO
    p = pagina
    for fascia in (1, 2, 3, 4):
        vai(p, "Organizzazione"); p.click(f"text=Fascia {fascia}")
        vai(p, "Compilazione")
        attesi = {k["id"] for a in _CATALOGO["aree"] for k in a["kpi"] if k["tipo"] == "quantitativo" and fascia in k["fasceRichieste"]}
        trovati = set()
        for i in range(p.locator(NAV + " button").count()):
            p.locator(NAV + " button").nth(i).click()
            p.wait_for_function("document.activeElement && document.activeElement.id === 'titolo-area'")
            trovati |= set(p.evaluate("[...document.querySelectorAll('input[id^=c-]')].map(e => e.id.split('-')[1])"))
        assert trovati == attesi, f"fascia {fascia}: calcolatori {sorted(trovati)} ≠ indicatori quantitativi {sorted(attesi)}"


def test_calcolatori_oc2_g5_r2(pagina):
    p = pagina                                                    # fascia 3 predefinita
    vai(p, "Compilazione"); area(p, "crescita")
    box = "details.mt-2:has(#c-oc2-perc_donne)"
    p.locator(box + " > summary").click()
    assert "«Sì» se" in p.locator(box).inner_text() and "Parziale" not in p.locator(box).inner_text()
    p.fill("#c-oc2-perc_donne", "45"); p.fill("#c-oc2-media_settore", "33"); p.fill("#c-oc2-perc_donne_prec", "40"); p.locator(box + " button").click()
    assert p.input_value("#v-oc2") == "Sì"
    assert "1 di 5 compilati" in p.locator(NAV + ' button:has-text("Opportunità")').inner_text()      # il conteggio dell'area si aggiorna
    assert "Scarto rispetto alla media di settore (punti percentuali): 12.0 → Sì" in p.locator(box + " [role=status]").inner_text()
    assert "45% contro 40% dell'anno precedente → crescita rispettata" in p.locator(box + " [role=status]").inner_text()

    area(p, "governance")
    box = "details.mt-2:has(#c-g5-donne_cda)"
    p.locator(box + " > summary").click()
    p.fill("#c-g5-donne_cda", "2"); p.fill("#c-g5-uomini_cda", "6"); p.locator(box + " button").click()
    assert p.input_value("#v-g5") == "No" and "25.0 → No" in p.locator(box + " [role=status]").inner_text()
    p.fill("#c-g5-donne_cda", "3"); p.locator(box + " button").click()                      # 3 su 9 = esattamente 1/3
    assert p.input_value("#v-g5") == "Sì"

    area(p, "retribuzione")
    box = "details.mt-2:has(#c-r2-promossi_uomini)"
    p.locator(box + " > summary").click()
    for campo, valore in (("promossi_uomini", "5"), ("totale_uomini", "10"), ("promosse_donne", "6"), ("totale_donne", "10")):
        p.fill(f"#c-r2-{campo}", valore)
    p.locator(box + " button").click()
    assert p.input_value("#v-r2") == "Sì" and "-10.0 → Sì" in p.locator(box + " [role=status]").inner_text()


def test_rapporto_con_calcoli_e_note_solo_dove_esistono(pagina, contesto, url, tmp_path):
    """Il rapporto non ha colonne quasi vuote: calcolo e note compaiono sotto l'indicatore solo se ci sono."""
    p = pagina                                                    # fascia 3
    vai(p, "Compilazione"); area(p, "crescita")
    box = "details.mt-2:has(#c-oc2-perc_donne)"
    p.locator(box + " > summary").click()
    p.fill("#c-oc2-perc_donne", "45"); p.fill("#c-oc2-media_settore", "33"); p.fill("#c-oc2-perc_donne_prec", "40"); p.locator(box + " button").click()
    p.locator("textarea[aria-label^='Note: ']").first.fill("Dati HR 2026")           # nota sul primo indicatore dell'area
    vai(p, "Report")
    for tabella in p.locator("section table").all():
        assert [t.strip() for t in tabella.locator("thead th").all_inner_texts()] == ["Indicatore", "Valutazione"]
    corpo = p.inner_text("main")
    assert "Valore indicato" not in corpo and corpo.count("Calcolo:") == 1 and corpo.count("Note / evidenze:") == 1
    assert "% donne sull'organico totale: 45" in corpo and "Scarto rispetto alla media di settore (punti percentuali): 12.0 → Sì" in corpo
    assert "Tendenza: % donne sull'organico: 45% contro 40% dell'anno precedente → crescita rispettata" in corpo
    assert "valutazione scelta a mano" not in corpo and "Dati HR 2026" in corpo
    # se la valutazione viene cambiata a mano dopo il calcolo, il rapporto lo dice
    vai(p, "Compilazione"); area(p, "crescita"); p.select_option("#v-oc2", "No")
    vai(p, "Report")
    assert "valutazione scelta a mano: No" in p.inner_text("main")


def test_rapporto_valore_indicato_nei_file_importati_senza_calcolo(pagina, tmp_path):
    import json
    from pathlib import Path
    dati = json.loads((Path(__file__).resolve().parents[2] / "docs" / "verifica-accessibilita-esempio.json").read_text(encoding="utf-8"))
    dati["kpi_values"]["r1"] = {"valore": "Sì", "note": "", "percentuale": "7.5"}          # come nei file di Streamlit: valore senza calcolo
    dati["calc_data"] = {}
    f = tmp_path / "streamlit.json"; f.write_text(json.dumps(dati), encoding="utf-8")
    p = pagina
    vai(p, "Salva / carica"); p.set_input_files("input[type=file]", str(f))
    p.wait_for_selector(".alert-success")
    vai(p, "Report")
    assert "Valore indicato: 7.5" in p.inner_text("main") and "Calcolo:" not in p.inner_text("main")


def test_ateco_precompila_la_media_di_settore(pagina):
    """Issue #19: il settore ATECO scelto precompila la media di dirigenti donne (Prospetto B.1) in oc4, oc6 e oc7."""
    p = pagina
    p.select_option("#ateco", "J")
    vai(p, "Compilazione"); area(p, "crescita")
    box = "details.mt-2:has(#c-oc4-perc_dirigenti_donne)"
    p.locator(box + " > summary").click()
    assert p.input_value("#c-oc4-media_settore") == "17"
    assert "Prospetto B.1" in p.locator(box).inner_text() and "Servizi di informazione e comunicazione" in p.locator(box).inner_text()
    p.fill("#c-oc4-perc_dirigenti_donne", "30"); p.fill("#c-oc4-perc_dirigenti_donne_prec", "25"); p.locator(box + " button").click()
    assert p.input_value("#v-oc4") == "Sì" and "13.0 → Sì" in p.locator(box + " [role=status]").inner_text()
    vai(p, "Report")
    assert "Media di settore (ATECO), % donne tra i dirigenti: 17" in p.inner_text("main") and "(ATECO J)" in p.inner_text("main")
    # oc2: il Prospetto B.1 non ha quella misura, quindi nessuna precompilazione
    vai(p, "Compilazione"); area(p, "crescita")
    p.locator("details.mt-2:has(#c-oc2-perc_donne) > summary").click()
    assert p.input_value("#c-oc2-media_settore") == ""
    # settore «N.A.» nella norma: nessun valore e spiegazione
    vai(p, "Organizzazione"); p.select_option("#ateco", "O")
    vai(p, "Compilazione"); area(p, "crescita")
    p.locator("details.mt-2:has(#c-oc6-donne_prima_linea) > summary").click()
    assert p.input_value("#c-oc6-media_dirigenti_donne") == ""
    assert "non riporta un valore" in p.locator("details.mt-2:has(#c-oc6-donne_prima_linea)").inner_text()


def test_ateco_nel_file_salvato_e_ripreso(pagina, contesto, url):
    p = pagina
    p.select_option("#ateco", "K")
    vai(p, "Salva / carica")
    with p.expect_download() as d:
        p.click("text=Scarica il file dei dati")
    import json
    assert json.load(open(d.value.path(), encoding="utf-8"))["azienda"]["ateco"] == "K"
    altro = contesto.browser.new_context(); q = altro.new_page(); q.goto(url); q.wait_for_selector("h1")
    vai(q, "Salva / carica"); q.set_input_files("input[type=file]", d.value.path()); q.wait_for_selector(".alert-success")
    vai(q, "Organizzazione")
    assert q.input_value("#ateco") == "K"
    altro.close()


def test_fascia_2_applica_solo_gli_indicatori_necessari_e_mostra_i_dati_della_norma(pagina):
    """Catalogo sulla norma: in fascia 2 non compaiono c2, g5 e oc5; in fascia 3 ogni indicatore mostra misurazione, fonte e nota."""
    p = pagina
    p.click("text=Fascia 2"); vai(p, "Compilazione")
    area(p, "cultura"); assert p.locator("#v-c2").count() == 0 and p.locator("#v-c1, #v-c3, #v-c5").count() == 3
    area(p, "governance"); assert p.locator("#v-g5").count() == 0 and p.locator("#v-g1, #v-g2").count() == 2
    area(p, "crescita"); assert p.locator("#v-oc5").count() == 0 and p.locator("#v-oc1, #v-oc3").count() == 2
    vai(p, "Organizzazione"); p.click("text=Fascia 3"); vai(p, "Compilazione"); area(p, "crescita")
    testo = p.inner_text("main")
    assert "Come si misura:" in testo and "Fonte dei dati: Istat, Rilevazione sulle Forze di lavoro" in testo
    assert "Nota della norma:" in testo and "imprese familiari" in testo
    assert not p.errori


def test_dashboard_dichiara_su_quali_indicatori_si_calcola_il_punteggio_d_area(pagina):
    p = pagina
    p.click("text=Fascia 2"); vai(p, "Dashboard")
    assert "indicatori previsti dalla norma per la fascia 2" in p.inner_text("main")


def test_ge4_ge5_punti_proporzionali_al_tasso_e_scelta_tracciata(pagina):
    """Scelta C8: il tasso (non solo Sì/No) dà i punti; lo strumento dichiara la scelta nella scheda, nel rapporto e nel confronto."""
    p = pagina                                                    # fascia 3
    vai(p, "Compilazione"); area(p, "genitorialita")
    assert "Scelta interpretativa dello strumento" in p.inner_text("main")
    p.fill("#p-ge4", "90")
    assert p.input_value("#v-ge4") == "No"                        # non al 100%
    assert p.inner_text("#punti-ge4") == "Tasso 90% → l'indicatore conta per il 90% del suo valore"
    p.select_option("#v-ge4", "Sì"); assert p.input_value("#p-ge4") == "100" and "conta per il 100% del suo valore" in p.inner_text("#punti-ge4")
    p.select_option("#v-ge4", "N/V"); assert p.input_value("#p-ge4") == ""
    p.fill("#p-ge4", "90")
    box = "details.mt-2:has(#c-ge5-giorni_fruiti)"
    p.locator(box + " > summary").click()
    p.fill("#c-ge5-giorni_fruiti", "4"); p.fill("#c-ge5-giorni_legge", "10"); p.locator(box + " button").click()
    assert p.input_value("#v-ge5") == "No" and p.input_value("#p-ge5") == "40.0" and "conta per il 40% del suo valore" in p.inner_text("#punti-ge5")
    for kid in ("ge1", "ge2", "ge3"): p.select_option(f"#v-{kid}", "Sì")
    vai(p, "Dashboard")
    assert "Punteggio complessivo: 18.6%" in p.inner_text("main")   # 20 × (80 + 9 + 4) / 100 = 18,6
    vai(p, "Report")
    corpo = p.inner_text("main")
    assert "90% del valore dell'indicatore" in corpo and "40% del valore dell'indicatore" in corpo
    assert "Scelte interpretative" in corpo and "Punti proporzionali al tasso per i due indicatori sul congedo di paternità" in corpo
    assert "Riferimento: Prospetto 8, indicatori 4 e 5" in corpo and "non verificate con UNI" in corpo
    assert "obbligo di rendicontare" not in corpo               # C2 e C7 valgono solo per le fasce 1 e 2
    assert not p.errori


def test_rapporto_fasce_1_e_2_dichiara_le_scelte_su_necessario_e_punteggio_d_area(pagina):
    p = pagina
    p.click("text=Fascia 2"); vai(p, "Report")
    corpo = p.inner_text("main")
    assert "«Necessario» vale come obbligo di rendicontare" in corpo and "Punteggio d'area calcolato sugli indicatori applicabili" in corpo
    assert "Punti proporzionali al tasso per ge4 e ge5" not in corpo
    assert not p.errori


def test_tendenza_con_il_valore_dell_anno_precedente_precompilato_dallo_storico(pagina):
    """Scelta C4: la tendenza cambia l'esito e l'anno precedente si ricava dallo storico, che conserva i dati dei calcolatori."""
    p = pagina
    p.fill("#anno", "2025")
    vai(p, "Compilazione"); area(p, "crescita")
    box = "details.mt-2:has(#c-oc5-donne_responsabili)"
    p.locator(box + " > summary").click()
    p.fill("#c-oc5-donne_responsabili", "4"); p.fill("#c-oc5-totale_responsabili", "10"); p.fill("#c-oc5-perc_prec", "30")
    p.locator(box + " button").click()
    assert p.input_value("#v-oc5") == "Sì"                                          # 40% e in crescita su 30%
    vai(p, "Confronto"); p.click("text=Salva l'anno 2025")
    vai(p, "Organizzazione"); p.fill("#anno", "2026")
    vai(p, "Compilazione"); area(p, "crescita")
    p.locator(box + " > summary").click()
    assert p.input_value("#c-oc5-perc_prec") == "40"                                         # 4 su 10 del 2025, non il «30» inserito allora
    assert "Valore del 2025 ricavato dallo storico" in p.locator(box).inner_text()
    p.fill("#c-oc5-donne_responsabili", "4"); p.fill("#c-oc5-totale_responsabili", "10")      # stessa quota del 2025: nessuna crescita
    p.locator(box + " button").click()
    assert p.input_value("#v-oc5") == "No"
    testo = p.locator(box + " [role=status]").inner_text()
    assert "soglia raggiunta, ma tendenza non rispettata" in testo and "crescita non rispettata" in testo
    p.fill("#c-oc5-donne_responsabili", "5"); p.locator(box + " button").click()              # 50%: cresce e raggiunge la parità
    assert p.input_value("#v-oc5") == "Sì"
    vai(p, "Report"); assert "Tendenza: % donne responsabili: 50% contro 40% dell'anno precedente → crescita rispettata" in p.inner_text("main")
    # caricando l'annualità dallo storico tornano anche i dati del calcolatore
    vai(p, "Confronto"); p.click("text=Carica"); vai(p, "Compilazione"); area(p, "crescita")
    p.locator(box + " > summary").click()
    assert p.input_value("#c-oc5-totale_responsabili") == "10" and p.input_value("#c-oc5-perc_prec") == "30"
    assert not p.errori


def test_g5_quota_di_legge_facoltativa_con_esempio_normativo_e_soglia_nel_rapporto(pagina):
    """Scelta C6: campo facoltativo, soglia = il maggiore tra 1/3 e la quota indicata; esempio con riferimento normativo."""
    p = pagina
    vai(p, "Compilazione"); area(p, "governance")
    box = "details.mt-2:has(#c-g5-donne_cda)"
    p.locator(box + " > summary").click()
    aiuto = p.locator(box).inner_text()
    assert "147-ter" in aiuto and "148, comma 1-bis" in aiuto and "160/2019" in aiuto and "due quinti" in aiuto and "15 componenti" in aiuto
    p.fill("#c-g5-donne_cda", "5"); p.fill("#c-g5-uomini_cda", "10"); p.locator(box + " button").click()      # senza quota di legge: 5 su 15 = 1/3
    assert p.input_value("#v-g5") == "Sì" and "soglia applicata" not in p.locator(box + " [role=status]").inner_text()
    p.fill("#c-g5-quota_normativa", "40"); p.locator(box + " button").click()                              # società quotata: due quinti
    assert p.input_value("#v-g5") == "No"
    assert "soglia applicata 40% (la maggiore tra 33.3% e la quota di legge indicata, 40%)" in p.locator(box + " [role=status]").inner_text()
    p.fill("#c-g5-donne_cda", "6"); p.fill("#c-g5-uomini_cda", "9"); p.locator(box + " button").click()    # 6 su 15 = 40%
    assert p.input_value("#v-g5") == "Sì"
    vai(p, "Report")
    corpo = p.inner_text("main")
    assert "Soglia: soglia applicata 40%" in corpo and "Quota prevista dalla normativa applicabile" in corpo
    assert "Organi di amministrazione e controllo: il maggiore tra la quota di legge indicata e 1/3" in corpo
    assert not p.errori


def test_compilazione_senza_pesi_punti_e_tipologia(pagina):
    """La scheda di compilazione non mostra il peso dell'area, i punti dell'indicatore né qualitativo/quantitativo."""
    p = pagina
    vai(p, "Compilazione")
    for _ in range(2):                                                 # prima e seconda area
        corpo = p.inner_text("main")
        assert not re.search(r"\bpeso\b|\d+ punti\b|qualitativ|quantitativ|Che cosa significa", corpo), corpo[:400]
        p.get_by_role("button", name=re.compile("Area successiva")).click()
    vai(p, "Dashboard")
    assert "Contributo" in p.inner_text("main")                        # il peso conta nel punteggio e resta nel pannello


def test_dati_organizzazione_senza_settore_libero_e_rapporto_con_ateco(pagina):
    p = pagina
    assert p.locator("#settore").count() == 0
    p.select_option("#ateco", "J")
    vai(p, "Report")
    assert "settore: " in p.inner_text("main") and "(ATECO J)" in p.inner_text("main")


def test_presentazione_alla_prima_visita(pagina_iniziale):
    p = pagina_iniziale
    assert p.inner_text("h1") == "Autovalutazione sulla parità di genere"
    logo = p.locator("main img.logo")
    assert logo.count() == 1 and len(logo.get_attribute("alt")) > 10
    assert p.evaluate("document.querySelector('main img.logo').naturalWidth") > 0          # si carica davvero
    assert p.evaluate("getComputedStyle(document.body).backgroundColor") in ("rgb(255, 255, 255)", "rgba(0, 0, 0, 0)")  # contesto bianco
    corpo = p.inner_text("main")
    assert "soglia del 60%" in corpo and "Come funziona" in corpo and "non la sostituisce" in corpo and "informativa sulla privacy" in corpo
    assert all(nome in corpo for nome in NOMI_AREE.values())                      # le sei aree, dal catalogo
    prassi = p.get_by_role("link", name="testo della UNI/PdR 125:2022 (PDF, si apre in una nuova scheda)")
    assert prassi.get_attribute("href") == "https://www.pariopportunita.gov.it/media/2208/prassi-di-riferimento-unipdr-125-2022.pdf"
    assert prassi.get_attribute("target") == "_blank" and "noopener" in prassi.get_attribute("rel")
    p.get_by_role("button", name="Inizia dai dati dell'organizzazione").click()
    p.wait_for_selector("#nome")
    assert p.evaluate("document.activeElement.id") == "titolo-vista" and p.inner_text("h1") == "Dati dell'organizzazione"


def test_la_pagina_iniziale_e_sempre_la_presentazione(pagina):
    p = pagina
    p.fill("#nome", "Ente di prova")
    p.reload(); p.wait_for_selector("h1")
    assert p.inner_text("h1") == "Autovalutazione sulla parità di genere"          # anche con dati già salvati
    p.get_by_role("button", name="Continua dai dati dell'organizzazione").click()
    p.wait_for_selector("#nome")
    assert p.inner_text("h1") == "Dati dell'organizzazione" and p.input_value("#nome") == "Ente di prova"


@pytest.mark.parametrize("larghezza", [360, 768, 1280])
def test_confronto_etichetta_anno_sopra_la_tendina_e_sotto_il_pulsante(browser, url, larghezza):
    ctx = browser.new_context(viewport={"width": larghezza, "height": 900}); p = ctx.new_page()
    p.goto(url); p.wait_for_selector("h1"); vai(p, "Confronto")
    p.click("#salva-anno"); p.wait_for_selector("#rif")
    pulsante, etichetta, tendina = (p.locator(s).bounding_box() for s in ("#salva-anno", "label[for=rif]", "#rif"))
    assert etichetta["y"] >= pulsante["y"] + pulsante["height"] - 1                # non accanto al pulsante
    assert 0 <= tendina["y"] - (etichetta["y"] + etichetta["height"]) < 16         # attaccata alla tendina
    assert abs(etichetta["x"] - tendina["x"]) < 2                                  # allineate a sinistra
    ctx.close()


def test_link_alla_prassi_dove_si_citano_i_prospetti(pagina):
    p = pagina
    vai(p, "Compilazione")
    assert p.get_by_role("link", name="testo della UNI/PdR 125:2022 (PDF").count() == 1


def test_nome_file_esportato_minuscolo_senza_spazi_e_con_marca_temporale(pagina):
    p = pagina
    p.fill("#nome", "Città di Udine — Settore 1/2"); p.fill("#anno", "2025")
    vai(p, "Salva / carica")
    with p.expect_download() as d:
        p.click("text=Scarica il file dei dati")
    assert re.fullmatch(r"uni-pdr-125-citta-di-udine-settore-1-2-2025-\d{14}\.json", d.value.suggested_filename), d.value.suggested_filename


def test_nome_proposto_per_il_pdf_e_lo_stesso_e_poi_il_titolo_torna(pagina):
    p = pagina
    p.fill("#nome", "ARPA FVG"); p.fill("#anno", "2025")
    vai(p, "Report")
    prima = p.title()
    p.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    assert re.fullmatch(r"uni-pdr-125-arpa-fvg-2025-\d{14}", p.title()), p.title()
    p.evaluate("window.dispatchEvent(new Event('afterprint'))")
    assert p.title() == prima
