# -*- coding: utf-8 -*-
"""Prépare les images de fond « filigrane » des 4 events.

Entrée  : 4 images sources (paysage 16:9) dans SRC_DIR, nommées <id>.png/.jpg
          (id ∈ wow, fit, resho, bbq).
Sortie  : Landing/assets/bg_<id>.jpg — niveaux de gris, luminance normalisée,
          ~1200px de large, JPEG compressé (~30-60 Ko). Embarquées en base64
          par build_landing.py.

Pourquoi ce traitement :
  - grayscale      : l'image ne doit jamais concurrencer la couleur de l'event
                     (le fond aurora coloré reste dominant).
  - luminance ~128 : 128 est le point NEUTRE du mix-blend-mode:soft-light utilisé
                     côté CSS. Centrer chaque image sur 128 garantit un filigrane
                     homogène entre les 4 mondes (sinon le monde « business »,
                     très clair, délaverait son fond et le « ciné », très sombre,
                     l'assombrirait).
  - contraste ACCRU : corollaire du point précédent — en soft-light, seuls les
                     écarts par rapport à 128 sont visibles. Un contraste faible
                     rendrait le filigrane quasi invisible. On accentue donc les
                     écarts ici, et on dose la discrétion via l'opacité CSS.
  - petite taille  : l'image est affichée à ~15% d'opacité et floutée par le
                     masque -> inutile d'embarquer de la haute définition.

Sources générées via le CLI Kling (kling-image-v2_1, 16:9, 1k), prompts en bas
de ce fichier (PROMPTS) pour pouvoir les régénérer à l'identique si besoin.

Usage : python3 Landing/make_event_bg.py [src_dir]
"""
import os
import sys

from PIL import Image, ImageEnhance, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "assets")
IDS = ["wow", "fit", "resho", "bbq"]

WIDTH = 1200          # largeur cible (16:9 -> 675px de haut)
TARGET_MEAN = 128     # point neutre du soft-light
CONTRAST = 1.25       # >1 : en soft-light seuls les écarts à 128 se voient
QUALITY = 55          # JPEG : filigrane, la netteté n'a aucune importance


def find_src(src_dir, eid):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        for name in (eid, "clean_" + eid, "raw_" + eid):
            p = os.path.join(src_dir, name + ext)
            if os.path.exists(p):
                return p
    return None


def process(src, dst):
    im = Image.open(src).convert("L")             # niveaux de gris
    im = ImageOps.autocontrast(im, cutoff=1)      # exploite toute la dynamique
    im = ImageEnhance.Contrast(im).enhance(CONTRAST)

    # recentre la luminance moyenne sur TARGET_MEAN (neutre pour soft-light)
    mean = sum(i * c for i, c in enumerate(im.histogram())) / (im.width * im.height)
    delta = TARGET_MEAN - mean
    im = im.point(lambda v: max(0, min(255, int(v + delta))))

    h = round(im.height * WIDTH / im.width)
    im = im.resize((WIDTH, h), Image.LANCZOS)
    im.save(dst, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return im.size, mean, os.path.getsize(dst)


def main():
    src_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "src_bg")
    os.makedirs(OUT_DIR, exist_ok=True)
    missing = []
    for eid in IDS:
        src = find_src(src_dir, eid)
        if not src:
            missing.append(eid)
            continue
        dst = os.path.join(OUT_DIR, "bg_%s.jpg" % eid)
        size, mean_before, nbytes = process(src, dst)
        print("bg_%-6s %s  moy. avant=%5.1f -> 128   %5.1f Ko"
              % (eid + ".jpg", size, mean_before, nbytes / 1024))
    if missing:
        print("MANQUANT (source introuvable dans %s) : %s" % (src_dir, ", ".join(missing)))
        sys.exit(1)


# Prompts Kling ayant servi à générer les sources (kling-image-v2_1, --aspect_ratio 16:9,
# --img_resolution 1k). Sujet volontairement à droite : le masque CSS estompe l'image
# du côté du texte. Récupérer l'URL `url_without_watermark` (pas `url`).
PROMPTS = {
    "wow": "Cinematic movie night atmosphere: a vintage film projector casting a light beam "
           "through darkness, film reel and film strips, silhouettes of empty cinema seats, "
           "popcorn, starry night mood. Dark moody cinematic lighting, wide landscape "
           "composition, main subject on the right side with large empty negative space on "
           "the left. Photographic, atmospheric, no text, no words, no letters.",
    "fit": "Energetic outdoor sports scene: silhouettes of athletic people running and "
           "training, dynamic motion, sports field, dumbbells and a football, sense of "
           "movement and energy at golden hour. Wide landscape composition, main subjects on "
           "the right side with large empty negative space on the left. Photographic, "
           "dynamic, no text, no words, no letters.",
    "resho": "Modern business networking scene: professionals in elegant attire shaking hands "
             "and talking, conference room, laptops and notebooks, city skyline through large "
             "windows, sober corporate elegance. Wide landscape composition, main subjects on "
             "the right side with large empty negative space on the left. Photographic, "
             "elegant, no text, no words, no letters.",
    "bbq": "Outdoor barbecue feast at dusk: a grill with flames and glowing embers, smoke "
           "rising, skewers and grilled food, a large communal table under warm string lights, "
           "festive gathering. Wide landscape composition, main subject on the right side with "
           "large empty negative space on the left. Photographic, warm, no text, no words, "
           "no letters.",
}

if __name__ == "__main__":
    main()
