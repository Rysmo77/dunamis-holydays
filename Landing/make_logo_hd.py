#!/usr/bin/env python3
"""Prepare les declinaisons du logo Dunamis HolyDays pour la Landing.

Source : assets/logo_src.png = master transparent HD 1024x1024 (glow blanc
integre dans l'alpha). Aucun detourage n'est necessaire : le fond est deja
a alpha 0.

Genere :
  assets/logo.png            logo recadre sur l'alpha (glow conserve) -> embarque en base64
  assets/favicon.png         icone carree, recadrage serre sur le sticker (glow exclu)
  dist/apple-touch-icon.png  icone iOS 180x180 sur fond navy (iOS ne gere pas la transparence)

Pur Pillow. Lancer avant build_landing.py si le logo change.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
DIST = os.path.join(HERE, "dist")

SRC = os.path.join(ASSETS, "logo_src.png")
OUT_LOGO = os.path.join(ASSETS, "logo.png")
OUT_FAVICON = os.path.join(ASSETS, "favicon.png")
OUT_APPLE = os.path.join(DIST, "apple-touch-icon.png")

NAVY = (12, 44, 124, 255)   # #0C2C7C - fond des icones opaques
FAVICON_PX = 256            # le navigateur redimensionne ; 256 couvre 16->128
APPLE_PX = 180

# Le glow du master est un degrade doux : en RGBA il compresse tres mal
# (1.2 Mo pour le seul logo, embarque en base64 dans index.html). Une palette
# de 256 couleurs le ramene a ~110 Ko sans difference visible (ecart moyen
# 2/255 sur fond clair comme sur fond sombre, aucune bande dans le glow).
PALETTE = 256

def save_png(im, path):
    """Enregistre en PNG palettise (alpha conserve) + optimize."""
    im.quantize(colors=PALETTE, method=Image.FASTOCTREE).save(path, optimize=True)
    return os.path.getsize(path) / 1024

def bbox_at(im, thresh):
    """bbox des pixels dont alpha >= thresh."""
    mask = im.getchannel("A").point(lambda v: 255 if v >= thresh else 0)
    return mask.getbbox()

def square(im):
    """Colle im au centre d'un carre transparent (cote = max dimension)."""
    s = max(im.size)
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    canvas.paste(im, ((s - im.width) // 2, (s - im.height) // 2), im)
    return canvas

def main():
    src = Image.open(SRC).convert("RGBA")
    print(f"source        : {src.size[0]}x{src.size[1]}")

    # ---- logo.png : recadrage sur tout ce qui est visible (glow inclus)
    logo = src.crop(src.getbbox())
    kb = save_png(logo, OUT_LOGO)
    print(f"logo.png      : {logo.size[0]}x{logo.size[1]}  ({kb:.0f} KB)")
    print(f"ASPECT_RATIO  : {logo.size[0]}/{logo.size[1]}")

    # ---- favicon : recadrage serre sur le sticker opaque, le glow ne sert a
    #      rien a 16px et ne ferait que rapetisser le logo.
    tight = square(src.crop(bbox_at(src, 32)))
    fav = tight.resize((FAVICON_PX, FAVICON_PX), Image.LANCZOS)
    kb = save_png(fav, OUT_FAVICON)
    print(f"favicon.png   : {FAVICON_PX}x{FAVICON_PX}  ({kb:.0f} KB)")

    # ---- apple-touch-icon : iOS composite sur noir -> on impose le navy,
    #      avec une marge de securite (iOS arrondit les coins).
    pad = int(APPLE_PX * 0.08)
    inner = tight.resize((APPLE_PX - 2 * pad, APPLE_PX - 2 * pad), Image.LANCZOS)
    apple = Image.new("RGBA", (APPLE_PX, APPLE_PX), NAVY)
    apple.paste(inner, (pad, pad), inner)
    os.makedirs(DIST, exist_ok=True)
    apple.convert("RGB").save(OUT_APPLE, optimize=True)
    print(f"apple-touch   : {APPLE_PX}x{APPLE_PX}  ({os.path.getsize(OUT_APPLE)/1024:.0f} KB)")

if __name__ == "__main__":
    main()
