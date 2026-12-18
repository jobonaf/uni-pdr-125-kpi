# tests/test_logo.py — il logo è un PNG trasparente (niente rettangolo bianco), compare solo su sfondi chiari
# e rispetta i requisiti di publiccode.yml per i loghi raster (PNG trasparente, almeno 1000 px di larghezza).
import pathlib
import re
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
SITO = FRONTEND / "static" / "img" / "logo.png"
MASTER = ROOT / "docs" / "logo" / "logo.png"


def _ihdr(percorso):
    dati = percorso.read_bytes()
    assert dati[:8] == b"\x89PNG\r\n\x1a\n", f"{percorso.name} non è un PNG"
    larghezza, altezza, profondita, tipo_colore = struct.unpack(">IIBB", dati[16:26])
    return larghezza, altezza, tipo_colore


def test_loghi_png_con_canale_di_trasparenza():
    for p in (SITO, MASTER):
        _, _, tipo_colore = _ihdr(p)
        assert tipo_colore == 6, f"{p.relative_to(ROOT)}: serve un PNG RGBA (trasparente), non uno sfondo bianco"


def test_logo_di_publiccode_yml_rispetta_lo_standard():
    percorso = re.search(r"^logo:\s*(\S+)\s*$", (ROOT / "publiccode.yml").read_text(encoding="utf-8"), re.M).group(1)
    larghezza, _, tipo_colore = _ihdr(ROOT / percorso)
    assert percorso.endswith(".png") and tipo_colore == 6
    assert larghezza >= 1000, "per i loghi raster publiccode.yml chiede almeno 1000 px di larghezza"


def test_logo_del_sito_esiste_ed_e_nella_presentazione_e_nell_informativa():
    assert 'src: "static/img/logo.png"' in (FRONTEND / "static" / "js" / "app.js").read_text(encoding="utf-8")
    informativa = (FRONTEND / "informativa-privacy.html").read_text(encoding="utf-8")
    assert 'src="static/img/logo.png"' in informativa and re.search(r'<img class="logo[^>]*alt="[^"]{10,}"', informativa)


def test_il_logo_non_e_nell_intestazione_blu():
    # il blu notte del segno «=» e il verde acqua si perdono sul blu di Bootstrap Italia: il logo va solo su sfondo chiaro
    for nome in ("index.html", "informativa-privacy.html"):
        html = (FRONTEND / nome).read_text(encoding="utf-8")
        intestazione = html[html.index("<header"):html.index("</header>")]
        assert "logo" not in intestazione.lower(), nome


def test_script_logo_senza_argomenti_spiega_come_si_usa():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "prepara_logo.py")], capture_output=True, text=True)
    assert r.returncode != 0 and "Uso: python scripts/prepara_logo.py ORIGINALE.jpg" in r.stderr and "Traceback" not in r.stderr
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "prepara_logo.py"), "non-esiste.jpg"], capture_output=True, text=True)
    assert r.returncode != 0 and "File non trovato" in r.stderr
