#!/usr/bin/env python3
"""Detoure le master HD Dunamis HolyDays (fond blanc -> transparent) pour la Landing.

Flood-fill depuis les 4 coins : ne retire que le blanc du fond connecte au bord,
en preservant le contour blanc du sticker + les details blancs interieurs
(croix, coups de pinceau) qui, eux, ne touchent pas le bord.
Pur Pillow (aucune dependance externe).
"""
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "ChatGPT Image 10 juil. 2026, 16_03_50.png")
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(ASSETS, "logo.png")
BAK = os.path.join(ASSETS, "logo_820.png.bak")

SENTINEL = (255, 0, 255)   # magenta pur : absent du logo -> marqueur de fond
THRESH = 32                # tolerance flood-fill (blanc casse / ombre douce)
FEATHER = True             # lisse legerement le bord de l'alpha

def main():
    im = Image.open(SRC).convert("RGB")
    w, h = im.size
    print(f"source        : {w}x{h}")

    # copie de travail : on peint le fond en magenta depuis les 4 coins
    work = im.copy()
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        ImageDraw.floodfill(work, seed, SENTINEL, thresh=THRESH)

    # alpha : 0 la ou c'est devenu sentinelle, 255 ailleurs
    wpx = work.load()
    alpha = Image.new("L", (w, h), 255)
    apx = alpha.load()
    removed = 0
    for y in range(h):
        for x in range(w):
            if wpx[x, y] == SENTINEL:
                apx[x, y] = 0
                removed += 1
    print(f"fond retire   : {removed/(w*h)*100:.1f}% des pixels")

    if FEATHER:
        alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))

    out = im.convert("RGBA")
    out.putalpha(alpha)

    # recadrage sur le contenu visible
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    print(f"recadre       : {out.size[0]}x{out.size[1]}  ratio {out.size[0]}/{out.size[1]}")

    if os.path.exists(OUT) and not os.path.exists(BAK):
        os.replace(OUT, BAK)
        print(f"sauvegarde    : {os.path.basename(BAK)}")

    out.save(OUT, optimize=True)
    kb = os.path.getsize(OUT) / 1024
    print(f"ecrit         : {os.path.relpath(OUT, HERE)}  ({kb:.0f} KB)")
    # ratio a reporter dans build_landing.py (aspect-ratio)
    print(f"ASPECT_RATIO  : {out.size[0]}/{out.size[1]}")

if __name__ == "__main__":
    main()
