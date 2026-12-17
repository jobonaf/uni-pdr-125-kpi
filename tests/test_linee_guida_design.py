# tests/test_linee_guida_design.py
# Coerenza con le Linee guida di design per i siti e i servizi digitali della PA (sezione 4):
# informativa sulla privacy (4.2), versione e data di aggiornamento (4.3), licenza (4.7).
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
PAGINE = [FRONTEND / "index.html", FRONTEND / "informativa-privacy.html"]
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
        "settembre", "ottobre", "novembre", "dicembre"]


def _publiccode(chiave):
    testo = (ROOT / "publiccode.yml").read_text(encoding="utf-8")
    return re.search(rf"^{chiave}:\s*\"?([^\"\n]+)\"?\s*$", testo, re.M).group(1).strip()


def test_licenza_eupl_12_nel_repository():
    testo = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "EUROPEAN UNION PUBLIC LICENCE v. 1.2" in testo
    assert _publiccode("  license") == "EUPL-1.2" or "license: EUPL-1.2" in (ROOT / "publiccode.yml").read_text(encoding="utf-8")


def test_footer_di_ogni_pagina_ha_privacy_licenza_e_versione():
    versione = _publiccode("softwareVersion")
    anno, mese, giorno = _publiccode("releaseDate").split("-")
    data = f"{int(giorno)} {MESI[int(mese) - 1]} {anno}"
    for pagina in PAGINE:
        html = pagina.read_text(encoding="utf-8")
        footer = html[html.index("<footer"):html.index("</footer>")]
        assert 'href="informativa-privacy.html"' in footer, f"{pagina.name}: manca il link all'informativa sulla privacy"
        assert "Informativa sulla privacy" in footer
        assert "EUPL-1.2" in footer and "eupl" in footer.lower(), f"{pagina.name}: manca il link alla licenza"
        assert 'href="mailto:jobonaf@proton.me"' in footer, f"{pagina.name}: manca il contatto email nel footer"
        assert f"Versione {versione} · aggiornato al {data}" in footer, (
            f"{pagina.name}: versione/data del footer diverse da publiccode.yml "
            f"(attese «Versione {versione} · aggiornato al {data}»). Aggiornare i footer a ogni rilascio.")


def test_informativa_privacy_e_una_pagina_completa():
    html = (FRONTEND / "informativa-privacy.html").read_text(encoding="utf-8")
    assert '<html lang="it">' in html and html.count("<h1>") == 1
    assert 'id="main"' in html and 'class="salta"' in html and "<footer" in html
    assert "<title>Informativa sulla privacy" in html
    for tema in ["localStorage", "cookie", "GitHub Pages", "Cancella tutti i dati"]:
        assert tema in html, f"l'informativa non cita: {tema}"
    assert f"versione {_publiccode('softwareVersion')}" in html


def test_contatto_email_coerente_in_tutto_il_repository():
    assert "jobonaf@proton.me" in (FRONTEND / "informativa-privacy.html").read_text(encoding="utf-8")
    assert re.search(r"email: jobonaf@proton\.me", (ROOT / "publiccode.yml").read_text(encoding="utf-8"))
    assert "jobonaf@proton.me" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")


def test_informativa_non_carica_risorse_esterne():
    html = (FRONTEND / "informativa-privacy.html").read_text(encoding="utf-8")
    assert not re.search(r'<(?:script|link|img|iframe)[^>]+(?:src|href)="https?://', html)


def test_ci_pubblica_la_pagina_informativa():
    w = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "frontend/informativa-privacy.html" in w and "test -f _site/informativa-privacy.html" in w


def test_link_alla_prassi_e_la_presentazione_nel_frontend():
    app = (FRONTEND / "static" / "js" / "app.js").read_text(encoding="utf-8")
    assert 'const URL_PRASSI = "https://www.pariopportunita.gov.it/media/2208/prassi-di-riferimento-unipdr-125-2022.pdf"' in app
    assert 'intro: "Presentazione"' in app and "function vistaIntro()" in app
