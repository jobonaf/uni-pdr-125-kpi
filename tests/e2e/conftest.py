# tests/e2e/conftest.py — test end-to-end del frontend statico in un browser reale (Chromium).
# Richiedono: pip install playwright && python -m playwright install chromium
# Se Playwright o il browser mancano i test vengono saltati (in CI girano sempre).
import functools
import json
import http.server
import pathlib
import threading

import os

import pytest

# In CI (E2E_OBBLIGATORI=1) l'assenza di Playwright o del browser è un errore, non un "skip".
OBBLIGATORI = bool(os.environ.get("E2E_OBBLIGATORI"))
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    if OBBLIGATORI:
        raise
    pytest.skip("Playwright non installato", allow_module_level=True)

FRONTEND = pathlib.Path(__file__).resolve().parents[2] / "frontend"
VISTE = ["Presentazione", "Organizzazione", "Compilazione", "Dashboard", "Confronto", "Report", "Salva / carica"]
# chiavi stabili usate dai test -> etichette mostrate nell'interfaccia
ETICHETTE = {"Presentazione": "Presentazione", "Organizzazione": "Dati dell'organizzazione", "Compilazione": "Compila gli indicatori", "Dashboard": "Il tuo punteggio",
             "Confronto": "Confronto tra anni", "Report": "Rapporto stampabile", "Salva / carica": "Salva e riprendi"}


_CATALOGO = json.loads((FRONTEND / "static" / "data" / "kpi-catalog.json").read_text(encoding="utf-8"))
NOMI_AREE = {a["id"]: a["nome"] for a in _CATALOGO["aree"]}


def area(pagina, id_area):
    """Apre un'area nella pagina di compilazione (ogni indicatore sta nella sua area) e attende lo spostamento del focus."""
    pagina.click(f'nav[aria-label="Aree di compilazione"] button:has-text("{NOMI_AREE[id_area]}")')
    pagina.wait_for_function("document.activeElement && document.activeElement.id === 'titolo-area'")


def tab(nome):
    return f'button.nav-link:has-text("{ETICHETTE[nome]}")'


@pytest.fixture(scope="session")
def url():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(FRONTEND))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/index.html"
    server.shutdown()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception as e:  # browser non installato
            if OBBLIGATORI:
                raise
            pytest.skip(f"Chromium non disponibile: {str(e)[:80]}")
        yield b
        b.close()


@pytest.fixture
def contesto(browser):
    c = browser.new_context(viewport={"width": 1024, "height": 800}, accept_downloads=True)
    yield c
    c.close()


@pytest.fixture
def pagina(pagina_iniziale):
    """Come arriva chi usa lo strumento già dalla scheda dei dati: la presentazione si vede solo alla prima visita."""
    vai(pagina_iniziale, "Organizzazione")
    return pagina_iniziale


@pytest.fixture
def pagina_iniziale(contesto, url):
    """Prima visita, senza dati salvati: si apre la presentazione."""
    p = contesto.new_page()
    p.errori = []
    p.on("pageerror", lambda e: p.errori.append(str(e)))
    p.on("console", lambda m: m.type == "error" and p.errori.append(m.text))
    p.on("response", lambda r: r.status >= 400 and p.errori.append(f"{r.status} {r.url}"))
    p.goto(url)
    p.wait_for_selector("h1")
    yield p
    # in ogni test: nessun errore JavaScript in console né richiesta fallita (un errore a metà del disegno lascia la pagina rotta)
    assert not p.errori, f"errori nella pagina: {p.errori[:3]}"


def vai(pagina, nome):
    pagina.click(tab(nome))
    pagina.wait_for_selector("h1")
