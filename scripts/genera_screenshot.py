"""Rigenera docs/screenshots/*.png dal frontend, con i dati di prova di docs/verifica-accessibilita-esempio.json.

Uso (richiede Playwright e Chromium):  python scripts/genera_screenshot.py
"""
import functools
import http.server
import pathlib
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONTEND, DATI, USCITA = ROOT / "frontend", ROOT / "docs" / "verifica-accessibilita-esempio.json", ROOT / "docs" / "screenshots"
# (file, scheda, altezza, con dati di prova) — la larghezza è sempre 1200 px; senza dati si vede la presentazione della prima visita
VISTE = [("presentazione", None, 1000, False), ("compilazione", "Compila gli indicatori", 860, True), ("dashboard", "Il tuo punteggio", 1120, True)]


def main():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(FRONTEND))
    handler.log_message = lambda *a, **k: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for nome, scheda, altezza, con_dati in VISTE:
            pagina = browser.new_context(viewport={"width": 1200, "height": altezza}).new_page()
            pagina.goto(f"http://127.0.0.1:{server.server_address[1]}/index.html"); pagina.wait_for_selector("h1")
            if con_dati:
                pagina.click("button.nav-link:has-text('Salva e riprendi')"); pagina.wait_for_selector("h1")
                pagina.set_input_files("#file-dati", str(DATI))
                pagina.click(f"button.nav-link:has-text('{scheda}')"); pagina.wait_for_selector("h1")
            pagina.screenshot(path=str(USCITA / f"{nome}.png"))
            print("scritto", USCITA / f"{nome}.png")
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
