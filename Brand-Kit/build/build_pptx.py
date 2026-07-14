# -*- coding: utf-8 -*-
"""Génère la charte graphique + plan marketing en PPTX (16:9, éditable),
à partir du même module content.py que le PDF."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import content as C

ROOT = "/Users/macbookair/Dunamis HolyDays 2026"
ASSETS = os.path.join(ROOT, "Brand-Kit", "assets")
OUT = os.path.join(ROOT, "Brand-Kit", "Dunamis-HolyDays-2026-Charte-Graphique.pptx")
LOGO_T = os.path.join(ASSETS, "logo_transparent.png")
LOGO_F = os.path.join(ASSETS, "logo_full.png")

def C_(h): return RGBColor.from_string(h.lstrip("#").upper())
NAVY=C_("#0C2C7C"); GOLD=C_("#F7B500"); ROSE=C_("#ED1B76"); ORANGE=C_("#EF5A28")
GREEN=C_("#53A832"); BLUE=C_("#1CA0E3"); VIOLET=C_("#8E3B9A"); BROWN=C_("#4A3728")
CREAM=C_("#FAF6EF"); WHITE=C_("#FFFFFF"); INK=C_("#1E1A2E"); GREY=C_("#6A6478")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
FONT_H = "Montserrat"       # tombera sur police système si absente
FONT_B = "Open Sans"

def slide(bg=CREAM):
    s = prs.slides.add_slide(BLANK)
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    r.fill.solid(); r.fill.fore_color.rgb = bg
    r.line.fill.background()
    r.shadow.inherit = False
    return s

def grad_fill(shape, c1, c2, angle=45):
    """applique un dégradé linéaire c1->c2 sur une forme."""
    sp = shape.fill._xPr  # spPr
    # remove existing fill
    for tag in ("a:noFill","a:solidFill","a:gradFill","a:blipFill","a:pattFill","a:grpFill"):
        for el in sp.findall(qn(tag)):
            sp.remove(el)
    grad = sp.makeelement(qn("a:gradFill"), {})
    lst = grad.makeelement(qn("a:gsLst"), {})
    for pos, col in ((0, c1), (100000, c2)):
        gs = grad.makeelement(qn("a:gs"), {"pos": str(pos)})
        clr = grad.makeelement(qn("a:srgbClr"), {"val": "%02X%02X%02X" % (col[0],col[1],col[2])})
        gs.append(clr); lst.append(gs)
    grad.append(lst)
    lin = grad.makeelement(qn("a:lin"), {"ang": str(int(angle*60000)), "scaled": "1"})
    grad.append(lin)
    # insert before a:ln if present
    ln = sp.find(qn("a:ln"))
    if ln is not None: sp.insert(list(sp).index(ln), grad)
    else: sp.append(grad)

def _set_alpha(shape, alpha=22000):
    """Rend le remplissage solide semi-transparent (alpha en 1/1000 de %)."""
    sp = shape.fill._xPr
    solid = sp.find(qn("a:solidFill"))
    if solid is None: return
    clr = solid.find(qn("a:srgbClr"))
    if clr is None: return
    a = clr.makeelement(qn("a:alpha"), {"val": str(alpha)})
    clr.append(a)

def txt(s, x, y, w, h, text, size=14, color=INK, bold=False, font=FONT_B,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, italic=False):
    tb = s.shapes.add_textbox(x, y, w, h); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left=0; tf.margin_right=0; tf.margin_top=0; tf.margin_bottom=0
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
        r.font.name = font; r.font.color.rgb = color
    return tb

def rect(s, x, y, w, h, fill=None, line=None, line_w=None, radius=False):
    shp = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    if fill is None: shp.fill.background()
    else: shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None: shp.line.fill.background()
    else:
        shp.line.color.rgb = line; shp.line.width = line_w or Pt(1)
    shp.shadow.inherit = False
    return shp

def header(s, num, kicker, title, dark=False):
    kc = WHITE if dark else ORANGE
    tc = WHITE if dark else NAVY
    txt(s, Inches(0.7), Inches(0.55), Inches(9), Inches(0.3), kicker.upper(), 11, kc, True, FONT_H, spacing=1.0)
    txt(s, Inches(0.7), Inches(0.85), Inches(11), Inches(0.9), title, 34, tc, True, FONT_H)
    txt(s, Inches(12.1), Inches(0.5), Inches(0.8), Inches(0.3), num, 12, C_("#B9B2A6"), True, FONT_H)
    rect(s, Inches(0.72), Inches(1.7), Inches(2.6), Pt(4), fill=GOLD, radius=True)

def footer(s, label, dark=False):
    col = RGBColor(255,255,255) if dark else C_("#9A93A6")
    txt(s, Inches(0.7), Inches(7.05), Inches(6), Inches(0.3), "DUNAMIS HOLYDAYS 2026 · CHARTE GRAPHIQUE", 8, col, False, FONT_B)
    txt(s, Inches(7), Inches(7.05), Inches(5.6), Inches(0.3), label.upper(), 8, col, False, FONT_B, align=PP_ALIGN.RIGHT)

def card(s, x, y, w, h, title, body, accent=NAVY, fillc=WHITE, titlec=None, bodyc=None, side=False, top=False):
    r = rect(s, x, y, w, h, fill=fillc, radius=True)
    if side: rect(s, x, y, Pt(6), h, fill=accent, radius=True)
    if top: rect(s, x, y, w, Pt(6), fill=accent, radius=True)
    pad = Inches(0.28)
    if title:
        txt(s, x+pad, y+Inches(0.18), w-2*pad, Inches(0.4), title, 14, titlec or NAVY, True, FONT_H)
    if body:
        txt(s, x+pad, y+Inches(0.72), w-2*pad, h-Inches(0.85), body, 10.5, bodyc or C_("#4A4560"), False, FONT_B, spacing=1.05)
    return r

def img_contain(s, path, x, y, w, h):
    from PIL import Image
    iw, ih = Image.open(path).size
    ar = iw/ih; box_ar = w/h
    if ar > box_ar:
        nw = w; nh = int(w/ar)
    else:
        nh = h; nw = int(h*ar)
    s.shapes.add_picture(path, x+(w-nw)//2, y+(h-nh)//2, nw, nh)

# =============================================================== 0 COVER
s = slide(NAVY)
r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,SW,SH); r.line.fill.background(); r.shadow.inherit=False
grad_fill(r, (12,44,124), (7,27,82), 90)
# confetti
conf = [(GOLD,1.0,1.5),(ROSE,2.5,5.2),(GREEN,11.5,1.2),(BLUE,11.8,4.6),(VIOLET,2.0,6.4),(ORANGE,10.6,6.3)]
for col,xi,yi in conf:
    c = rect(s, Inches(xi), Inches(yi), Inches(0.32), Inches(0.32), fill=col, radius=True)
    c.rotation = 40
txt(s, Inches(0.7), Inches(0.5), Inches(8), Inches(0.3), "BRAND KIT · CHARTE GRAPHIQUE", 11, WHITE, True, FONT_H)
img_contain(s, LOGO_T, Inches(3.4), Inches(1.15), Inches(6.5), Inches(3.9))
txt(s, Inches(1.5), Inches(5.25), Inches(10.3), Inches(0.4), "Brand Kit · Charte Graphique · Plan Marketing", 16, WHITE, True, FONT_H, align=PP_ALIGN.CENTER)
txt(s, Inches(1.5), Inches(5.75), Inches(10.3), Inches(0.5), C.VISION["baseline"], 22, GOLD, True, FONT_H, align=PP_ALIGN.CENTER, italic=True)
txt(s, Inches(1.5), Inches(6.7), Inches(10.3), Inches(0.3), (C.VISION["organisateur"]+" · AOÛT 2026").upper(), 10, C_("#B9C2E0"), False, FONT_B, align=PP_ALIGN.CENTER)

# =============================================================== 1 CONCEPT
s = slide()
header(s, "01", "Notre ADN", "Concept & Vision")
txt(s, Inches(0.7), Inches(2.1), Inches(5.6), Inches(0.4), C.VISION["baseline"], 15, NAVY, True, FONT_H)
txt(s, Inches(0.7), Inches(2.7), Inches(5.6), Inches(2.2), C.VISION["essence"], 12, C_("#3A3550"), False, FONT_B, spacing=1.15)
txt(s, Inches(0.7), Inches(4.9), Inches(5.6), Inches(0.5), "Organisé par : "+C.VISION["organisateur"], 12, NAVY, True, FONT_B)
# 4 piliers 2x2
px, py, pw, ph = Inches(6.7), Inches(2.1), Inches(2.85), Inches(2.1)
for i,(t,d) in enumerate(C.VISION["piliers"]):
    x = px + (pw+Inches(0.25))*(i%2)
    y = py + (ph+Inches(0.25))*(i//2)
    card(s, x, y, pw, ph, t, d, top=True, accent=[ROSE,BLUE,GREEN,GOLD][i])
footer(s, "01 — Concept & Vision")

# =============================================================== 2 LOGO anatomie
s = slide()
header(s, "02", "Le logo maître", "Anatomie & Signification")
c = card(s, Inches(0.7), Inches(2.05), Inches(5.3), Inches(4.6), "", "")
img_contain(s, LOGO_F, Inches(0.95), Inches(2.35), Inches(4.8), Inches(4.0))
y = Inches(2.2)
for t,d in C.LOGO_RULES["anatomie"]:
    txt(s, Inches(6.4), y, Inches(2.4), Inches(0.6), t, 11, NAVY, True, FONT_H, spacing=1.0)
    txt(s, Inches(9.0), y, Inches(3.6), Inches(0.7), d, 10, C_("#4A4560"), False, FONT_B, spacing=1.0)
    y += Inches(0.9)
footer(s, "02 — Logo maître")

# =============================================================== 3 LOGO usage
s = slide()
header(s, "03", "Usage du logo", "Versions, Protection & Tailles")
card(s, Inches(0.7), Inches(2.05), Inches(5.4), Inches(2.4), "Versions officielles",
     "\n".join("•  "+v for v in C.LOGO_RULES["versions"]))
card(s, Inches(0.7), Inches(4.6), Inches(5.4), Inches(1.0), "Zone de protection", C.LOGO_RULES["protection"])
card(s, Inches(0.7), Inches(5.75), Inches(5.4), Inches(0.95), "Taille minimale", C.LOGO_RULES["min_size"])
# 4 logo demos
demos = [("Sur fond clair", CREAM, LOGO_F, INK),("Transparent / fond foncé", NAVY, LOGO_T, WHITE),
         ("Sur couleur d'événement", VIOLET, LOGO_T, WHITE),("Sur couleur d'événement", ORANGE, LOGO_T, WHITE)]
dx, dy, dw, dh = Inches(6.4), Inches(2.05), Inches(2.9), Inches(2.2)
for i,(lab,bg,img,tc) in enumerate(demos):
    x = dx + (dw+Inches(0.25))*(i%2); y = dy + (dh+Inches(0.3))*(i//2)
    rect(s, x, y, dw, dh, fill=bg, radius=True)
    img_contain(s, img, x+Inches(0.2), y+Inches(0.15), dw-Inches(0.4), dh-Inches(0.7))
    txt(s, x, y+dh-Inches(0.45), dw, Inches(0.35), lab, 9, tc, False, FONT_B, align=PP_ALIGN.CENTER)
footer(s, "03 — Usage du logo")

# =============================================================== 4 DO/DONT
s = slide()
header(s, "04", "Bonnes pratiques", "Do's & Don'ts")
card(s, Inches(0.7), Inches(2.1), Inches(5.7), Inches(3.2), "✓  À FAIRE",
     "\n".join("•  "+x for x in C.LOGO_RULES["dos"]), accent=GREEN, side=True, titlec=GREEN)
card(s, Inches(6.9), Inches(2.1), Inches(5.7), Inches(3.2), "✗  À ÉVITER",
     "\n".join("•  "+x for x in C.LOGO_RULES["donts"]), accent=ROSE, side=True, titlec=ROSE)
footer(s, "04 — Do's & Don'ts")

# =============================================================== 5 PALETTE
def palette_slide(num, title, items, cols=4):
    s = slide()
    header(s, num, "Couleurs", title)
    n = len(items); rows = (n + cols - 1)//cols
    gw = Inches(2.85); gh = Inches(2.0); gx0 = Inches(0.7); gy0 = Inches(2.15)
    gapx = Inches(0.13); gapy = Inches(0.25)
    for i,(name,hexv,usage) in enumerate(items):
        col = i % cols; row = i // cols
        x = gx0 + (gw+gapx)*col; y = gy0 + (gh+gapy)*row
        rect(s, x, y, gw, gh, fill=WHITE, radius=True)
        rect(s, x, y, gw, Inches(0.95), fill=C_(hexv), radius=True)
        rect(s, x, y+Inches(0.75), gw, Inches(0.2), fill=WHITE)  # square off bottom of chip
        sp = C.specs(hexv)
        txt(s, x+Inches(0.2), y+Inches(1.0), gw-Inches(0.3), Inches(0.3), name, 11.5, NAVY, True, FONT_H)
        txt(s, x+Inches(0.2), y+Inches(1.32), gw-Inches(0.3), Inches(0.3),
            "%s · RGB %s\n%s" % (sp["hex"], sp["rgb"], sp["cmyk"]), 7.5, C_("#666666"), False, FONT_B, spacing=1.0)
        txt(s, x+Inches(0.2), y+Inches(1.72), gw-Inches(0.3), Inches(0.3), usage, 7, C_("#888888"), False, FONT_B, spacing=0.95)
    return s
s = palette_slide("05", "Palette Maître", C.PALETTE, 4)
footer(s, "05 — Palette maître")

# =============================================================== 6 neutres + accents
s = palette_slide("06", "Neutres & Accents partagés", C.NEUTRALS, 3)
card(s, Inches(0.7), Inches(4.6), Inches(11.9), Inches(1.6), "Accents pan-marque",
     "Partagés par tous les événements pour garder l'unité de la marque : " + " · ".join(C.SHARED_ACCENTS) +
     ".\nChaque événement possède SA couleur signature, mais puise dans ces accents communs (filets, boutons, confettis).",
     top=True, accent=GOLD)
footer(s, "06 — Neutres & accents")

# =============================================================== 7 système couleur
s = slide()
header(s, "07", "Système couleur", "Une couleur par événement")
txt(s, Inches(0.7), Inches(2.0), Inches(11.9), Inches(0.6),
    "Le logo maître contient toutes les couleurs. Chaque événement en extrait une comme signature — le tout reste une seule famille visuelle.",
    12, C_("#3A3550"), False, FONT_B, spacing=1.1)
ex = {"cine":VIOLET,"fit":GREEN,"resho":BLUE,"bbq":ORANGE}
cw = Inches(2.85); cx0=Inches(0.7); cy=Inches(2.9)
for i,e in enumerate(C.EVENTS):
    x = cx0 + (cw+Inches(0.13))*i
    rect(s, x, cy, cw, Inches(3.0), fill=WHITE, radius=True)
    rect(s, x, cy, cw, Pt(7), fill=C_(e["sig"]), radius=True)
    pill = rect(s, x+Inches(0.25), cy+Inches(0.35), Inches(2.0), Inches(0.42), fill=C_(e["sig"]), radius=True)
    txt(s, x+Inches(0.25), cy+Inches(0.4), Inches(2.0), Inches(0.32), e["sig_name"], 9.5, WHITE, True, FONT_H, align=PP_ALIGN.CENTER)
    txt(s, x+Inches(0.25), cy+Inches(1.0), cw-Inches(0.4), Inches(0.5), e["name"], 15, NAVY, True, FONT_H)
    txt(s, x+Inches(0.25), cy+Inches(1.55), cw-Inches(0.4), Inches(1.2),
        e["kicker"]+"\n"+e["date"]+"\n"+e["sig"], 10, C_("#4A4560"), False, FONT_B, spacing=1.15)
footer(s, "07 — Système couleur")

# =============================================================== 8 TYPO
s = slide()
header(s, "08", "Typographie", "Polices & Échelle")
y = Inches(2.1)
for k in ("display","heading","body","script"):
    n,d = C.TYPO[k]
    card(s, Inches(0.7), y, Inches(5.7), Inches(0.95), n, d, titlec=NAVY)
    y += Inches(1.08)
card(s, Inches(6.9), Inches(2.1), Inches(5.7), Inches(4.0), "Échelle typographique", "")
yy = Inches(2.75)
for l,sz,u in C.TYPO["scale"]:
    txt(s, Inches(7.15), yy, Inches(1.9), Inches(0.3), l, 9, C_("#888888"), False, FONT_B)
    txt(s, Inches(9.0), yy, Inches(1.1), Inches(0.3), sz, 9, C_("#BBBBBB"), False, FONT_B)
    txt(s, Inches(10.0), yy, Inches(2.4), Inches(0.3), u, 11, NAVY, True, FONT_H)
    yy += Inches(0.52)
footer(s, "08 — Typographie")

# =============================================================== 9 éléments + voix
s = slide()
header(s, "09", "Système visuel", "Éléments graphiques & Voix")
grafx = ["Rayons de soleil dorés (issus du logo) — halos, arrière-plans.",
         "Confettis colorés — dynamisme, fête, en semis léger.",
         "Silhouettes bras levés — louange, énergie, humain.",
         "Croix dorée — signe de foi, en filigrane ou accent."]
card(s, Inches(0.7), Inches(2.1), Inches(5.7), Inches(4.0), "Éléments graphiques",
     "\n".join("•  "+x for x in grafx) +
     "\n\nStyle photo : lumineux, humain, spontané, couleurs saturées, sourires, mouvement.")
voice = ("Attributs : " + " · ".join(C.VOICE["attributs"]) + ".\n\nOn dit :\n" +
         "\n".join("•  "+x for x in C.VOICE["on_dit"]) + "\n\nOn évite :\n" +
         "\n".join("•  "+x for x in C.VOICE["on_evite"]))
card(s, Inches(6.9), Inches(2.1), Inches(5.7), Inches(4.0), "Ton & voix de marque", voice)
footer(s, "09 — Système visuel")

# =============================================================== 10-13 EVENTS
for i,e in enumerate(C.EVENTS):
    num = "%02d" % (10+i)
    s = slide()
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,SW,SH); r.line.fill.background(); r.shadow.inherit=False
    sig = C.hex_to_rgb(e["sig"])
    dark = tuple(int(c*0.35) for c in sig)
    grad_fill(r, sig, dark, 135)
    kc = WHITE if e["key"]=="bbq" else C_("#FFD34D")
    txt(s, Inches(0.7), Inches(0.55), Inches(9), Inches(0.3), e["kicker"].upper(), 11, kc, True, FONT_H)
    txt(s, Inches(0.7), Inches(0.85), Inches(11), Inches(0.9), e["name"], 34, WHITE, True, FONT_H)
    txt(s, Inches(12.1), Inches(0.5), Inches(0.8), Inches(0.3), num, 12, RGBColor(255,255,255), True, FONT_H)
    rect(s, Inches(0.72), Inches(1.7), Inches(2.6), Pt(4), fill=WHITE, radius=True)
    # datechip
    dc = rect(s, Inches(0.7), Inches(2.0), Inches(3.0), Inches(0.55), fill=WHITE, radius=True)
    txt(s, Inches(0.7), Inches(2.08), Inches(3.0), Inches(0.4), e["date"], 13, INK, True, FONT_H, align=PP_ALIGN.CENTER)
    txt(s, Inches(0.7), Inches(2.9), Inches(5.6), Inches(0.9), e["promise"], 13, WHITE, True, FONT_H, spacing=1.1)
    txt(s, Inches(0.7), Inches(3.9), Inches(5.6), Inches(0.9), "Ambiance : "+e["mood"], 11.5, RGBColor(255,255,255), False, FONT_B, spacing=1.1)
    if e.get("extra"):
        rect(s, Inches(0.7), Inches(4.9), Inches(5.7), Inches(0.7), fill=GOLD, radius=True)
        txt(s, Inches(0.9), Inches(5.0), Inches(5.3), Inches(0.5), e["extra"], 11, INK, True, FONT_H, spacing=1.0)
    # pistes card (translucent white)
    pc = rect(s, Inches(6.9), Inches(2.9), Inches(5.7), Inches(2.9), fill=WHITE, radius=True)
    pc.fill.fore_color.rgb = WHITE
    _set_alpha(pc, 22000)
    txt(s, Inches(7.2), Inches(3.1), Inches(5.2), Inches(0.4), "Pistes visuelles", 14, WHITE, True, FONT_H)
    txt(s, Inches(7.2), Inches(3.6), Inches(5.2), Inches(1.6), "\n".join("•  "+c for c in e["cues"]), 11, WHITE, False, FONT_B, spacing=1.15)
    txt(s, Inches(7.2), Inches(5.25), Inches(5.2), Inches(0.4), "Signature : %s %s · Accent : %s" % (e["sig_name"], e["sig"], e["accent"]), 9.5, WHITE, True, FONT_B)
    img_contain(s, LOGO_T, Inches(9.1), Inches(5.4), Inches(3.6), Inches(1.9))
    footer(s, num+" — "+e["name"], dark=True)

# =============================================================== 14 APPLICATIONS
s = slide()
header(s, "14", "Déploiement", "Applications & Supports")
aw = Inches(3.85); ax0=Inches(0.7); ay0=Inches(2.15); agx=Inches(0.2); agy=Inches(0.3); ah=Inches(2.0)
for i,(t,d) in enumerate(C.APPLICATIONS):
    x = ax0 + (aw+agx)*(i%3); y = ay0 + (ah+agy)*(i//3)
    card(s, x, y, aw, ah, t, d, top=True, accent=[VIOLET,GREEN,BLUE,ORANGE,ROSE,GOLD][i])
footer(s, "14 — Applications")

# =============================================================== 15 objectifs + audiences
s = slide()
header(s, "15", "Plan Marketing", "Objectifs & Audiences")
card(s, Inches(0.7), Inches(2.1), Inches(5.7), Inches(4.2), "Objectifs",
     "\n".join("•  "+x for x in C.MKT_OBJECTIFS), accent=GREEN, side=True, titlec=GREEN)
aw2=Inches(2.75); ax=Inches(6.9); ay=Inches(2.1); ah2=Inches(2.0)
for i,(t,d) in enumerate(C.MKT_AUDIENCES):
    x = ax + (aw2+Inches(0.2))*(i%2); y = ay + (ah2+Inches(0.2))*(i//2)
    card(s, x, y, aw2, ah2, t, d, top=True, accent=[NAVY,ROSE,BLUE,ORANGE][i])
footer(s, "15 — Plan marketing")

# =============================================================== 16 CANAUX
s = slide()
header(s, "16", "Plan Marketing", "Les 4 canaux")
cw=Inches(5.7); ch=Inches(1.9); cx0=Inches(0.7); cy0=Inches(2.15)
for i,(t,d) in enumerate(C.MKT_CANAUX):
    x = cx0 + (cw+Inches(0.5))*(i%2); y = cy0 + (ch+Inches(0.35))*(i//2)
    rect(s, x, y, cw, ch, fill=WHITE, radius=True); rect(s, x, y, cw, Pt(6), fill=NAVY, radius=True)
    bd = rect(s, x+Inches(0.25), y+Inches(0.3), Inches(0.55), Inches(0.55), fill=NAVY)
    bd.adjustments  # noop
    txt(s, x+Inches(0.25), y+Inches(0.35), Inches(0.55), Inches(0.45), str(i+1), 16, WHITE, True, FONT_H, align=PP_ALIGN.CENTER)
    txt(s, x+Inches(1.0), y+Inches(0.32), cw-Inches(1.2), Inches(0.5), t, 12.5, NAVY, True, FONT_H)
    txt(s, x+Inches(1.0), y+Inches(0.85), cw-Inches(1.2), Inches(0.9), d, 10, C_("#4A4560"), False, FONT_B, spacing=1.05)
footer(s, "16 — Canaux")

# =============================================================== 17 PHASES
s = slide()
header(s, "17", "Plan Marketing", "Stratégie en 3 phases")
y = Inches(2.15)
for t,d in C.MKT_PHASES:
    card(s, Inches(0.7), y, Inches(11.9), Inches(1.35), t, d, accent=ORANGE, side=True)
    y += Inches(1.55)
footer(s, "17 — Phases")

# =============================================================== 18 PLANNING dominical
s = slide()
header(s, "18", "Plan Marketing", "Planning dominical (annonces culte TV)")
y = Inches(2.05)
for when,what,desc in C.MKT_SUNDAYS:
    txt(s, Inches(0.7), y, Inches(2.2), Inches(0.4), when, 12, NAVY, True, FONT_H)
    txt(s, Inches(3.0), y, Inches(9.5), Inches(0.3), what, 11, ORANGE, True, FONT_H)
    txt(s, Inches(3.0), y+Inches(0.3), Inches(9.5), Inches(0.3), desc, 9.5, C_("#4A4560"), False, FONT_B)
    rect(s, Inches(0.7), y+Inches(0.62), Inches(11.9), Pt(1), fill=C_("#E0D9CC"))
    y += Inches(0.63)
footer(s, "18 — Planning dominical")

# =============================================================== 19 CADENCE + KPIs
s = slide()
header(s, "19", "Plan Marketing", "Cadence par événement & KPIs")
card(s, Inches(0.7), Inches(2.1), Inches(5.7), Inches(4.4), "Cadence type (chaque événement)", "")
yy = Inches(2.85)
for when,what in C.MKT_CADENCE:
    txt(s, Inches(0.95), yy, Inches(1.2), Inches(0.3), when, 11, ORANGE, True, FONT_H)
    txt(s, Inches(2.2), yy, Inches(4.0), Inches(0.55), what, 10, C_("#4A4560"), False, FONT_B, spacing=1.0)
    yy += Inches(0.62)
card(s, Inches(6.9), Inches(2.1), Inches(5.7), Inches(3.0), "Indicateurs de succès",
     "\n".join("•  "+x for x in C.MKT_KPIS), accent=GREEN, side=True, titlec=GREEN)
footer(s, "19 — Cadence & KPIs")

# =============================================================== 20 CLOSING
s = slide(NAVY)
r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,SW,SH); r.line.fill.background(); r.shadow.inherit=False
grad_fill(r, (7,27,82), (20,50,154), 90)
img_contain(s, LOGO_T, Inches(3.9), Inches(1.0), Inches(5.5), Inches(3.5))
txt(s, Inches(1.5), Inches(4.7), Inches(10.3), Inches(0.4), "Un été de puissance. Une famille en fête.", 15, WHITE, True, FONT_H, align=PP_ALIGN.CENTER)
txt(s, Inches(1.5), Inches(5.2), Inches(10.3), Inches(0.6), C.CLOSING, 26, GOLD, True, FONT_H, align=PP_ALIGN.CENTER, italic=True)
txt(s, Inches(1.5), Inches(6.5), Inches(10.3), Inches(0.3), C.VISION["organisateur"].upper(), 10, C_("#B9C2E0"), False, FONT_B, align=PP_ALIGN.CENTER)

prs.save(OUT)
print("Wrote", OUT, "·", len(prs.slides._sldIdLst), "slides")
