# -*- coding: utf-8 -*-
"""Télécharge les woff2 (sous-ensemble latin) depuis Google Fonts, les REDUIT au
jeu de caractères réellement utilisé par la page, et les écrit en FICHIERS dans
Landing/assets/fonts/ + un fonts.css qui les référence en relatif.

Historique : les polices étaient embarquées en base64 dans le HTML (374 Ko, soit
39 % de la page). Résultat : rien ne s'affichait avant leur téléchargement complet,
et aucune mise en cache entre visites. Désormais fichiers séparés + font-display:swap
-> le texte s'affiche immédiatement, les polices arrivent en parallèle et sont cachées.

Le sous-ensemblage (fontTools) fait tomber les 7 fichiers de 280 Ko à ~181 Ko.

/!\ CHARSET est volontairement explicite : si un jour la copie du site introduit un
caractère absent d'ici (langue étrangère, symbole exotique), il s'affichera dans la
police de repli. Dans ce cas, l'ajouter ci-dessous et relancer ce script.

Usage : python3 Landing/fetch_fonts.py   (puis python3 Landing/build_landing.py)
"""
import base64
import io
import os
import re
import string
import urllib.request

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")

CSS_URL = ("https://fonts.googleapis.com/css2?"
           "family=Montserrat:wght@600;800;900&"
           "family=Open+Sans:wght@400;600;700&"
           "family=Caveat:wght@700&display=swap")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

# Français complet + ponctuation + chiffres + les quelques symboles de la page.
CHARSET = (
    string.ascii_letters + string.digits +
    " !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"
    "àâäæçéèêëîïôöœùûüÿÀÂÄÆÇÉÈÊËÎÏÔÖŒÙÛÜŸ"
    "«»‘’“”…—–·×€°✝✦"
)


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read() if binary else r.read().decode()


def shrink(raw):
    """Réduit un woff2 au CHARSET et le réencode en woff2."""
    font = TTFont(io.BytesIO(raw))
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.desubroutinize = True
    opts.layout_features = ["*"]      # garde kerning/ligatures (Caveat en dépend)
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(text=CHARSET)
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return out.getvalue()


def main():
    os.makedirs(FONT_DIR, exist_ok=True)
    css = get(CSS_URL)
    faces, seen = [], set()
    before = after = 0

    for blk in re.split(r"(?=/\*)", css):
        if "/* latin */" not in blk:        # on ne garde que le sous-ensemble latin
            continue
        fam = re.search(r"font-family: '([^']+)'", blk).group(1)
        wght = re.search(r"font-weight: (\d+)", blk).group(1)
        style = re.search(r"font-style: (\w+)", blk).group(1)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", blk).group(1)
        key = (fam, wght, style)
        if key in seen:
            continue
        seen.add(key)

        raw = get(url, binary=True)
        small = shrink(raw)
        before += len(raw)
        after += len(small)

        name = "%s-%s.woff2" % (fam.replace(" ", ""), wght)
        with open(os.path.join(FONT_DIR, name), "wb") as f:
            f.write(small)
        # URL relative au document HTML (marche pour Landing/index.html ET dist/index.html)
        faces.append(
            "@font-face{font-family:'%s';font-style:%s;font-weight:%s;font-display:swap;"
            "src:url(assets/fonts/%s) format('woff2')}" % (fam, style, wght, name))
        print("  %-14s %s  %5.1f Ko -> %5.1f Ko" % (fam, wght, len(raw)/1024, len(small)/1024))

    with open(os.path.join(ROOT, "fonts.css"), "w") as f:
        f.write("\n".join(faces))
    print("%d polices · %.0f Ko -> %.0f Ko (-%.0f%%) · fichiers dans assets/fonts/"
          % (len(faces), before/1024, after/1024, (1-after/before)*100))


if __name__ == "__main__":
    main()
