# -*- coding: utf-8 -*-
"""Génère dist/og.png (1200×630) — l'aperçu de partage réseaux sociaux.
Fond dégradé navy + halo doré, logo de la marque, et bandeau d'accroche."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))   # Landing/
DIST = os.path.join(HERE, "dist")
os.makedirs(DIST, exist_ok=True)

W, H = 1200, 630
NAVY, NAVY_DEEP, GOLD, ROSE = (12, 44, 124), (7, 27, 82), (247, 181, 0), (237, 27, 118)

# Fond : dégradé vertical navy -> navy profond
img = Image.new("RGB", (W, H), NAVY_DEEP)
top, bot = (20, 50, 150), NAVY_DEEP
for y in range(H):
    t = y / H
    img.paste(tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)), (0, y, W, y + 1))

# Halo doré en haut (glow radial)
glow = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(glow)
cx, cy, r = W // 2, 40, 520
for rr in range(r, 0, -4):
    a = int(70 * (1 - rr / r))
    gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=a)
img.paste(Image.new("RGB", (W, H), GOLD), (0, 0), glow)

draw = ImageDraw.Draw(img)

# Logo de la marque : on part du même master transparent que la landing
# (cf. make_logo_hd.py) — surtout pas de celui du Brand-Kit, qui est l'ancienne
# version : l'aperçu de partage doit montrer le logo actuel.
logo_path = os.path.join(HERE, "assets", "logo_src.png")
if not os.path.exists(logo_path):
    logo_path = os.path.join(HERE, "assets", "logo.png")
logo = Image.open(logo_path).convert("RGBA")
logo = logo.crop(logo.getbbox())      # retire les marges transparentes
lw = 430
lh = int(logo.height * lw / logo.width)
logo = logo.resize((lw, lh), Image.LANCZOS)
logo_y = 48
img.paste(logo, ((W - lw) // 2, logo_y), logo)


def font(size, bold=True):
    for p in [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def centered(text, y, f, fill):
    w = draw.textbbox((0, 0), text, font=f)[2]
    draw.text(((W - w) // 2, y), text, font=f, fill=fill)


# Accroche + infos
ty = logo_y + lh + 8
centered("UN ÉTÉ DE PUISSANCE", ty, font(40), GOLD)
centered("4 événements · Août 2026 · Dakar", ty + 54, font(28, bold=False), (235, 240, 255))

# Bandeau des 4 couleurs d'events en bas
strip_colors = [(142, 59, 154), (83, 168, 50), (28, 160, 227), (239, 90, 40)]
sw = W // len(strip_colors)
for i, c in enumerate(strip_colors):
    draw.rectangle([i * sw, H - 12, (i + 1) * sw, H], fill=c)

out = os.path.join(DIST, "og.png")
img.save(out, "PNG")
print("Wrote", out, os.path.getsize(out) // 1024, "KB")
