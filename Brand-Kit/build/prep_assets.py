#!/usr/bin/env python3
"""Prepare brand assets from the master logo:
   - sample dominant colors (to sanity-check our hex choices)
   - produce a transparent-background version of the logo
   - render color swatches and per-event gradient banners
"""
import os
from collections import Counter
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/Users/macbookair/Dunamis HolyDays 2026"
LOGO = os.path.join(ROOT, "ChatGPT Image 10 juil. 2026, 16_03_50.png")
ASSETS = os.path.join(ROOT, "Brand-Kit", "assets")
os.makedirs(ASSETS, exist_ok=True)

# ---------------------------------------------------------------- load logo
src = Image.open(LOGO).convert("RGBA")
print("Logo size:", src.size)

# ---------------------------------------------------------------- sample palette
# Quantize to find the strong ink colors (skip near-white background).
rgb = src.convert("RGB")
small = rgb.resize((200, 200))
pal = small.quantize(colors=32, method=Image.FASTOCTREE).convert("RGB")
counts = Counter(pal.getdata())
print("\nTop sampled colors (ignoring near-white):")
shown = 0
for (r, g, b), n in counts.most_common(60):
    if r > 240 and g > 240 and b > 240:
        continue  # background
    if abs(r-g) < 12 and abs(g-b) < 12 and r > 200:
        continue  # light grey
    print(f"  #{r:02X}{g:02X}{b:02X}  ({n})")
    shown += 1
    if shown >= 22:
        break

# ---------------------------------------------------------------- transparent logo
# The artwork sits on a white sticker on white bg. Make pure/near-white transparent
# but preserve the white cross + white sticker outline by only clearing the OUTER
# background via flood-fill-like corner sampling.
def make_transparent(img, thresh=238):
    img = img.convert("RGBA")
    px = img.load()
    w, h = img.size
    # flood fill from the 4 corners over near-white connected region
    from collections import deque
    visited = bytearray(w*h)
    dq = deque()
    for sx, sy in [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]:
        dq.append((sx,sy))
    def is_white(p):
        return p[0] >= thresh and p[1] >= thresh and p[2] >= thresh
    while dq:
        x, y = dq.popleft()
        if x < 0 or y < 0 or x >= w or y >= h:
            continue
        idx = y*w + x
        if visited[idx]:
            continue
        r,g,b,a = px[x,y]
        if not is_white((r,g,b)):
            continue
        visited[idx] = 1
        px[x,y] = (r,g,b,0)
        dq.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
    return img

trans = make_transparent(src)
# crop to content bbox
bbox = trans.getbbox()
trans = trans.crop(bbox)
trans.save(os.path.join(ASSETS, "logo_transparent.png"))
print("\nSaved logo_transparent.png", trans.size)

# also a tightly cropped white-bg version (for light layouts)
white_crop = rgb.crop(rgb.getbbox() if rgb.getbbox() else (0,0,*rgb.size))
# recompute crop from transparent bbox on original coords
src.crop(bbox).save(os.path.join(ASSETS, "logo_full.png"))
print("Saved logo_full.png")

# ---------------------------------------------------------------- brand colors (final)
COLORS = {
    "Bleu Dunamis":   "#1A2A6C",
    "Or Sacre":       "#F7B500",
    "Rose Vibrant":   "#EC008C",
    "Orange Feu":     "#EF5A28",
    "Vert Louange":   "#4CB748",
    "Bleu Konnexion": "#1CA0E3",
    "Violet Gloire":  "#8E44AD",
    "Brun BBQ":       "#4A3728",
    "Creme":          "#FAF6EF",
    "Blanc":          "#FFFFFF",
}

def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2],16) for i in (0,2,4))

# swatch strip preview
sw = Image.new("RGB", (len(COLORS)*160, 200), "#FFFFFF")
d = ImageDraw.Draw(sw)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
except Exception:
    font = ImageFont.load_default()
for i,(name,h) in enumerate(COLORS.items()):
    d.rectangle([i*160,0,(i+1)*160,140], fill=hx(h))
    d.text((i*160+10,150), name, fill="#222", font=font)
    d.text((i*160+10,172), h, fill="#666", font=font)
sw.save(os.path.join(ASSETS, "palette_strip.png"))
print("Saved palette_strip.png")

# ---------------------------------------------------------------- event gradients
def gradient(w, h, c1, c2, diagonal=True):
    base = Image.new("RGB", (w, h), c1)
    top = Image.new("RGB", (w, h), c2)
    mask = Image.new("L", (w, h))
    md = mask.load()
    for y in range(h):
        for x in range(0, w, 2):
            t = ((x/w)+(y/h))/2 if diagonal else x/w
            v = int(t*255)
            md[x,y] = v
            if x+1 < w: md[x+1,y] = v
    return Image.composite(top, base, mask)

def darken(rgb, f=0.55):
    return tuple(int(c*f) for c in rgb)

EVENTS = {
    "cine":  ("#8E44AD", "Soiree de Wow"),
    "fit":   ("#4CB748", "Fit & Faith"),
    "resho": ("#1CA0E3", "ResHo Konnexion"),
    "bbq":   ("#EF5A28", "BBQ Geant"),
}
for key,(h,label) in EVENTS.items():
    c = hx(h)
    g = gradient(1600, 500, darken(c,0.5), c)
    g.save(os.path.join(ASSETS, f"grad_{key}.png"))
print("Saved event gradients.")
print("\nDONE.")
