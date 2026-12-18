#!/usr/bin/env python3
"""Prepara il logo: toglie lo sfondo bianco (PNG trasparente) e ne ricava due file.

Uso:  python scripts/prepara_logo.py ORIGINALE.jpg
Scrive:
  docs/logo/logo.png                     1024 px, trasparente, con margine (per publiccode.yml: min. 1000 px di larghezza)
  frontend/static/img/logo.png           ritagliato sul disegno, per il sito
Richiede Pillow e NumPy (strumenti di sola preparazione: non servono né all'app né ai test).

Come funziona: le tinte piene del logo (rosa, verde acqua, blu notte) si ricavano dall'immagine; ogni pixel
è letto come «tinta piena + bianco». La quota di tinta diventa la trasparenza: l'interno delle forme resta opaco
e i bordi sfumati restano morbidi su qualsiasi sfondo, senza alone bianco né rumore JPEG.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MASTER = ROOT / "docs" / "logo" / "logo.png"
SITO = ROOT / "frontend" / "static" / "img" / "logo.png"
SOGLIA_ALPHA = 0.04          # sotto questa quota di tinta il pixel è sfondo (rumore JPEG compreso)
MARGINE_SITO = 6             # px attorno al disegno nel file per il sito


def tinte_piene(rgb, n=3, iterazioni=30):
    import numpy as np
    px = rgb.reshape(-1, 3).astype(float)
    px = px[(255 - px).max(axis=1) > 150]                  # solo pixel ben saturi: interno delle forme
    centri = px[np.linspace(0, len(px) - 1, n).astype(int)]
    for _ in range(iterazioni):
        etichette = ((px[:, None, :] - centri[None]) ** 2).sum(axis=2).argmin(axis=1)
        centri = np.array([px[etichette == k].mean(axis=0) if (etichette == k).any() else centri[k] for k in range(n)])
    return centri


def togli_sfondo(rgb):
    import numpy as np
    tinte = tinte_piene(rgb)
    d = 255 - rgb.astype(float)                             # «quanto è lontano dal bianco», per canale
    migliore = None
    for c in tinte:
        v = 255 - c
        alpha = np.clip((d * v).sum(axis=2) / (v * v).sum(), 0, 1)
        errore = np.linalg.norm(d - alpha[..., None] * v, axis=2)
        if migliore is None:
            migliore = (alpha, errore, np.tile(c, rgb.shape[:2] + (1,)))
        else:
            meglio = errore < migliore[1]
            migliore = (np.where(meglio, alpha, migliore[0]), np.where(meglio, errore, migliore[1]),
                        np.where(meglio[..., None], c, migliore[2]))
    alpha, _, colore = migliore
    alpha = np.where(alpha < SOGLIA_ALPHA, 0, alpha)
    return np.dstack([np.round(colore), np.round(alpha * 255)]).astype(np.uint8), tinte


def main():
    if len(sys.argv) != 2:
        sys.exit("Uso: python scripts/prepara_logo.py ORIGINALE.jpg\n"
                 "ORIGINALE è l'immagine di partenza con lo sfondo bianco (non è nel repository): "
                 "i file in docs/logo e frontend/static/img sono già pronti e si rifanno solo se cambia il logo.")
    originale = pathlib.Path(sys.argv[1])
    if not originale.is_file():
        sys.exit(f"File non trovato: {originale}")
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        sys.exit("Servono Pillow e NumPy: conda install pillow numpy   (oppure: pip install pillow numpy)")
    rgba, tinte = togli_sfondo(np.asarray(Image.open(originale).convert("RGB")))
    img = Image.fromarray(rgba, "RGBA")
    MASTER.parent.mkdir(parents=True, exist_ok=True); SITO.parent.mkdir(parents=True, exist_ok=True)
    img.save(MASTER, optimize=True)
    x0, y0, x1, y1 = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    m = MARGINE_SITO
    img.crop((max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, img.width), min(y1 + m, img.height))).save(SITO, optimize=True)
    print("tinte:", [tuple(int(v) for v in c) for c in tinte])
    for p in (MASTER, SITO):
        i = Image.open(p); print(p.relative_to(ROOT), i.size, f"{p.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
