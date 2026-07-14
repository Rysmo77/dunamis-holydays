# -*- coding: utf-8 -*-
"""Télécharge les woff2 (sous-ensemble latin) depuis Google Fonts et génère
un bloc @font-face auto-contenu (base64) -> zéro dépendance réseau."""
import re, base64, urllib.request, os

ROOT = "/Users/macbookair/Dunamis HolyDays 2026/Landing"
CSS_URL = ("https://fonts.googleapis.com/css2?"
           "family=Montserrat:wght@600;800;900&"
           "family=Open+Sans:wght@400;600;700&"
           "family=Caveat:wght@700&display=swap")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read() if binary else r.read().decode()

css = get(CSS_URL)
# split into @font-face blocks; keep only latin subset (the block preceding /* latin */ comment)
blocks = re.split(r'(?=/\*)', css)
out_faces = []
seen = set()
for blk in blocks:
    if '/* latin */' not in blk:
        continue
    fam = re.search(r"font-family: '([^']+)'", blk).group(1)
    wght = re.search(r"font-weight: (\d+)", blk).group(1)
    style = re.search(r"font-style: (\w+)", blk).group(1)
    url = re.search(r"url\((https://[^)]+\.woff2)\)", blk).group(1)
    key = (fam, wght, style)
    if key in seen:
        continue
    seen.add(key)
    data = get(url, binary=True)
    b64 = base64.b64encode(data).decode()
    out_faces.append(
        "@font-face{{font-family:'{f}';font-style:{s};font-weight:{w};font-display:swap;"
        "src:url(data:font/woff2;base64,{b}) format('woff2')}}".format(
            f=fam, s=style, w=wght, b=b64))
    print(f"  embedded {fam} {wght} {style} · {round(len(data)/1024)}KB")

open(os.path.join(ROOT, "fonts.css"), "w").write("\n".join(out_faces))
print("Total faces:", len(out_faces), "· fonts.css",
      round(os.path.getsize(os.path.join(ROOT, "fonts.css"))/1024), "KB")
