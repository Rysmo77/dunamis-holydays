# -*- coding: utf-8 -*-
"""Génère la charte graphique + plan marketing en HTML (A4 paysage), prêt à
imprimer en PDF via Chrome headless."""
import base64, os, html
import content as C

ROOT = "/Users/macbookair/Dunamis HolyDays 2026"
ASSETS = os.path.join(ROOT, "Brand-Kit", "assets")
OUT = os.path.join(ROOT, "Brand-Kit", "build", "charte.html")

def b64(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()

LOGO_T = b64(os.path.join(ASSETS, "logo_transparent.png"))
LOGO_F = b64(os.path.join(ASSETS, "logo_full.png"))

def esc(s): return html.escape(str(s))

# --------------------------------------------------------------- CSS
CSS = """
:root{
  --navy:#0C2C7C; --gold:#F7B500; --rose:#ED1B76; --orange:#EF5A28;
  --green:#53A832; --blue:#1CA0E3; --violet:#8E3B9A; --brown:#4A3728;
  --cream:#FAF6EF; --ink:#1E1A2E;
}
@page{ size:A4 landscape; margin:0; }
*{ box-sizing:border-box; margin:0; padding:0; }
html{ -webkit-print-color-adjust:exact; print-color-adjust:exact; }
body{ font-family:'Montserrat','Avenir Next','Helvetica Neue',Arial,sans-serif; color:var(--ink); }
.page{
  width:297mm; height:210mm; position:relative; overflow:hidden;
  background:var(--cream); page-break-after:always; padding:16mm 18mm;
}
.page:last-child{ page-break-after:auto; }
h1,h2,h3,.display{ font-weight:800; letter-spacing:-.01em; line-height:1.02; }
.kicker{ font-weight:800; text-transform:uppercase; letter-spacing:.22em; font-size:10pt; }
.sec-num{ position:absolute; top:14mm; right:18mm; font-weight:800; font-size:11pt; color:#b9b2a6; letter-spacing:.1em;}
.sec-title{ font-size:30pt; color:var(--navy); margin:2mm 0 5mm; }
.rule{ height:4px; width:70mm; background:var(--gold); border-radius:3px; margin-bottom:7mm; }
.body{ font-family:'Open Sans','Helvetica Neue',Arial,sans-serif; font-size:11.5pt; line-height:1.5; color:#3a3550; }
.small{ font-size:9.5pt; color:#6a6478; }
.foot{ position:absolute; bottom:9mm; left:18mm; right:18mm; display:flex; justify-content:space-between;
  font-family:'Open Sans',Arial,sans-serif; font-size:8pt; color:#9a93a6; text-transform:uppercase; letter-spacing:.14em;}
.foot .b{ font-weight:700; color:var(--navy); }

/* cover */
.cover{ background:radial-gradient(120% 120% at 50% 0%, #14329a 0%, var(--navy) 55%, #071b52 100%);
  color:#fff; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.cover .halo{ position:absolute; inset:0; background:
  radial-gradient(50% 40% at 50% 30%, rgba(247,181,0,.22), transparent 70%); }
.cover img{ width:150mm; filter:drop-shadow(0 8px 24px rgba(0,0,0,.35)); position:relative; z-index:2;}
.cover .sub{ margin-top:6mm; font-size:15pt; font-weight:600; letter-spacing:.02em; position:relative; z-index:2;}
.cover .base{ margin-top:2mm; font-family:'Caveat','Segoe Script',cursive; font-size:26pt; color:var(--gold); position:relative; z-index:2;}
.cover .kit{ position:absolute; top:16mm; left:18mm; letter-spacing:.3em; font-size:10pt; opacity:.8; z-index:2;}
.cover .org{ position:absolute; bottom:14mm; font-size:10pt; opacity:.8; letter-spacing:.2em; z-index:2;}
.confetti{ position:absolute; border-radius:2px; }

/* generic layout helpers */
.grid2{ display:grid; grid-template-columns:1fr 1fr; gap:8mm; }
.grid3{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:6mm; }
.grid4{ display:grid; grid-template-columns:repeat(4,1fr); gap:5mm; }
.card{ background:#fff; border-radius:5mm; padding:6mm; box-shadow:0 2mm 6mm rgba(20,10,40,.06); }
.card h3{ font-size:14pt; color:var(--navy); margin-bottom:2mm; }
.card p{ font-family:'Open Sans',Arial,sans-serif; font-size:10pt; line-height:1.45; color:#4a4560; }
.pill{ display:inline-block; padding:2mm 5mm; border-radius:20mm; font-weight:700; font-size:9.5pt; color:#fff;}

/* palette swatches */
.swatch{ border-radius:4mm; overflow:hidden; box-shadow:0 2mm 5mm rgba(0,0,0,.08); background:#fff;}
.swatch .chip{ height:30mm; }
.swatch .meta{ padding:3mm 4mm; }
.swatch .nm{ font-weight:800; font-size:11pt; color:var(--navy); }
.swatch .hx{ font-family:'Open Sans',monospace; font-size:9pt; color:#555; margin-top:1mm;}
.swatch .us{ font-family:'Open Sans',Arial,sans-serif; font-size:8pt; color:#777; margin-top:2mm; line-height:1.35;}

/* typography specimen */
.spec{ background:#fff; border-radius:4mm; padding:5mm 6mm; margin-bottom:4mm;}
.scale-row{ display:flex; align-items:baseline; gap:6mm; border-bottom:1px solid #eee; padding:2.5mm 0;}
.scale-row .lbl{ width:34mm; font-family:'Open Sans',Arial,sans-serif; font-size:9pt; color:#888;}
.scale-row .sz{ width:20mm; font-family:'Open Sans',Arial,sans-serif; font-size:9pt; color:#bbb;}

/* do / dont */
.do{ border-left:5px solid var(--green); }
.dont{ border-left:5px solid var(--rose); }
.lst{ font-family:'Open Sans',Arial,sans-serif; font-size:10.5pt; line-height:1.7; color:#3a3550; }
.lst li{ margin-left:5mm; }

/* event page */
.evt{ color:#fff; }
.evt .evtnum{ color:rgba(255,255,255,.5); }
.evt .sec-title{ color:#fff; }
.evt .rule{ background:rgba(255,255,255,.85); }
.evt .body{ color:rgba(255,255,255,.92); }
.evt .card{ background:rgba(255,255,255,.12); backdrop-filter:blur(2px); }
.evt .card h3{ color:#fff; } .evt .card p{ color:rgba(255,255,255,.9);}
.evt .logo-badge{ position:absolute; right:16mm; bottom:14mm; width:70mm; }
.datechip{ display:inline-block; background:#fff; color:var(--ink); font-weight:800; padding:2.5mm 6mm; border-radius:20mm; font-size:12pt;}

/* marketing timeline */
.tl{ position:relative; }
.tl-row{ display:grid; grid-template-columns:34mm 1fr; gap:6mm; padding:3mm 0; border-bottom:1px dashed #d8d1c4;}
.tl-row .when{ font-weight:800; color:var(--navy); font-size:12pt;}
.tl-row .what{ font-weight:800; color:var(--orange); font-size:11pt; text-transform:uppercase; letter-spacing:.04em;}
.tl-row .desc{ font-family:'Open Sans',Arial,sans-serif; font-size:9.5pt; color:#4a4560; margin-top:1mm;}
.chan{ background:#fff; border-radius:4mm; padding:5mm; border-top:5px solid var(--navy);}
.num-badge{ display:inline-flex; width:9mm; height:9mm; border-radius:50%; background:var(--navy); color:#fff;
  align-items:center; justify-content:center; font-weight:800; font-size:11pt; margin-right:3mm;}
"""

def foot(section):
    return f'<div class="foot"><span><span class="b">Dunamis HolyDays</span> 2026 · Charte Graphique</span><span>{esc(section)}</span></div>'

def header(num, kicker, title, dark=False):
    return f'''
      <div class="sec-num">{esc(num)}</div>
      <div class="kicker" style="color:{'#fff' if dark else 'var(--orange)'}">{esc(kicker)}</div>
      <div class="sec-title">{esc(title)}</div>
      <div class="rule"></div>'''

pages = []

# --------------------------------------------------------------- 0 COVER
conf = ""
cols = ["--gold","--rose","--green","--blue","--violet","--orange"]
spots = [(8,20,7),(20,70,5),(85,15,6),(90,60,7),(14,84,5),(78,84,6),(46,10,5),(60,88,6),(33,26,4),(70,30,5)]
import math
for i,(x,y,s) in enumerate(spots):
    conf += f'<div class="confetti" style="left:{x}%;top:{y}%;width:{s}mm;height:{s}mm;background:var({cols[i%len(cols)]});opacity:.8;transform:rotate({i*35}deg)"></div>'
pages.append(f'''<div class="page cover">
  <div class="halo"></div>{conf}
  <div class="kit">BRAND KIT · CHARTE GRAPHIQUE</div>
  <img src="{LOGO_T}"/>
  <div class="sub">Brand Kit · Charte Graphique · Plan Marketing</div>
  <div class="base">{esc(C.VISION["baseline"])}</div>
  <div class="org">{esc(C.VISION["organisateur"]).upper()} · AOÛT 2026</div>
</div>''')

# --------------------------------------------------------------- 1 CONCEPT
piliers = "".join(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t,d in C.VISION["piliers"])
pages.append(f'''<div class="page">
  {header("01","Notre ADN","Concept & Vision")}
  <div class="grid2" style="align-items:start">
    <div>
      <div class="body" style="font-size:13pt"><b>{esc(C.VISION["baseline"])}</b></div>
      <div class="body" style="margin-top:4mm">{esc(C.VISION["essence"])}</div>
      <div class="body" style="margin-top:4mm"><b>Organisé par&nbsp;:</b> {esc(C.VISION["organisateur"])}.</div>
    </div>
    <div class="grid2">{piliers}</div>
  </div>
  {foot("01 — Concept & Vision")}
</div>''')

# --------------------------------------------------------------- 2 LOGO anatomie
anat = "".join(f'<div class="tl-row"><div class="when" style="font-size:11pt;color:var(--navy)">{esc(t)}</div><div class="desc" style="font-size:10pt">{esc(d)}</div></div>' for t,d in C.LOGO_RULES["anatomie"])
pages.append(f'''<div class="page">
  {header("02","Le logo maître","Anatomie & Signification")}
  <div class="grid2" style="align-items:center">
    <div class="card" style="text-align:center;padding:8mm"><img src="{LOGO_F}" style="width:100%"/></div>
    <div>{anat}</div>
  </div>
  {foot("02 — Logo maître")}
</div>''')

# --------------------------------------------------------------- 3 LOGO usage / protection
vers = "".join(f'<li>{esc(v)}</li>' for v in C.LOGO_RULES["versions"])
pages.append(f'''<div class="page">
  {header("03","Usage du logo","Versions, Protection & Tailles")}
  <div class="grid2">
    <div>
      <div class="card"><h3>Versions officielles</h3><ul class="lst">{vers}</ul></div>
      <div class="card" style="margin-top:5mm"><h3>Zone de protection</h3><p>{esc(C.LOGO_RULES["protection"])}</p></div>
      <div class="card" style="margin-top:5mm"><h3>Taille minimale</h3><p>{esc(C.LOGO_RULES["min_size"])}</p></div>
    </div>
    <div>
      <div class="grid2">
        <div class="card" style="background:var(--cream);text-align:center"><img src="{LOGO_F}" style="width:100%"/><p style="margin-top:2mm">Sur fond clair</p></div>
        <div class="card" style="background:var(--navy);text-align:center"><img src="{LOGO_T}" style="width:100%"/><p style="color:#fff;margin-top:2mm">Transparent / fond foncé</p></div>
        <div class="card" style="background:var(--violet);text-align:center"><img src="{LOGO_T}" style="width:100%"/><p style="color:#fff;margin-top:2mm">Sur couleur d'événement</p></div>
        <div class="card" style="background:var(--orange);text-align:center"><img src="{LOGO_T}" style="width:100%"/><p style="color:#fff;margin-top:2mm">Sur couleur d'événement</p></div>
      </div>
    </div>
  </div>
  {foot("03 — Usage du logo")}
</div>''')

# --------------------------------------------------------------- 4 DO / DONT
dos = "".join(f'<li>{esc(x)}</li>' for x in C.LOGO_RULES["dos"])
donts = "".join(f'<li>{esc(x)}</li>' for x in C.LOGO_RULES["donts"])
pages.append(f'''<div class="page">
  {header("04","Bonnes pratiques","Do's & Don'ts")}
  <div class="grid2">
    <div class="card do"><h3 style="color:var(--green)">✓ À FAIRE</h3><ul class="lst">{dos}</ul></div>
    <div class="card dont"><h3 style="color:var(--rose)">✗ À ÉVITER</h3><ul class="lst">{donts}</ul></div>
  </div>
  {foot("04 — Do's & Don'ts")}
</div>''')

# --------------------------------------------------------------- 5 PALETTE maître
def swatch(name, hexv, usage):
    sp = C.specs(hexv)
    darktext = name in ("Or Sacré","Crème","Blanc")
    return f'''<div class="swatch"><div class="chip" style="background:{hexv}"></div>
      <div class="meta"><div class="nm">{esc(name)}</div>
      <div class="hx">{sp["hex"]} · RGB {sp["rgb"]} · {sp["cmyk"]}</div>
      <div class="us">{esc(usage)}</div></div></div>'''
sw_main = "".join(swatch(n,h,u) for n,h,u in C.PALETTE[:4])
sw_main2 = "".join(swatch(n,h,u) for n,h,u in C.PALETTE[4:])
pages.append(f'''<div class="page">
  {header("05","Couleurs","Palette Maître")}
  <div class="grid4">{sw_main}</div>
  <div class="grid4" style="margin-top:5mm">{sw_main2}</div>
  {foot("05 — Palette maître")}
</div>''')

# --------------------------------------------------------------- 5b NEUTRES + accents
sw_neu = "".join(swatch(n,h,u) for n,h,u in C.NEUTRALS)
acc = " · ".join(C.SHARED_ACCENTS)
pages.append(f'''<div class="page">
  {header("06","Couleurs","Neutres & Accents partagés")}
  <div class="grid3">{sw_neu}</div>
  <div class="card" style="margin-top:6mm"><h3>Accents pan-marque</h3>
    <p>Partagés par tous les événements pour garder l'unité de la marque&nbsp;: <b>{esc(acc)}</b>.
    Chaque événement possède SA couleur signature, mais puise dans ces accents communs (filets, boutons, confettis).</p></div>
  {foot("06 — Neutres & accents")}
</div>''')

# --------------------------------------------------------------- 7 système couleur événements
def evtchip(e):
    return f'''<div class="card" style="border-top:6px solid {e['sig']}">
      <span class="pill" style="background:{e['sig']}">{esc(e['sig_name'])}</span>
      <h3 style="margin-top:3mm">{esc(e['name'])}</h3>
      <p><b>{esc(e['kicker'])}</b> · {esc(e['date'])}<br>{esc(e['sig'])}</p></div>'''
evtcards = "".join(evtchip(e) for e in C.EVENTS)
pages.append(f'''<div class="page">
  {header("07","Système couleur","Une couleur par événement")}
  <div class="body" style="margin-bottom:5mm">Le logo maître contient toutes les couleurs. Chaque événement en <b>extrait une</b> comme signature — le tout reste une seule famille visuelle.</div>
  <div class="grid4">{evtcards}</div>
  {foot("07 — Système couleur")}
</div>''')

# --------------------------------------------------------------- 8 TYPOGRAPHIE
scale = "".join(f'<div class="scale-row"><div class="lbl">{esc(l)}</div><div class="sz">{esc(s)}</div><div style="font-weight:800;color:var(--navy)">{esc(u)}</div></div>' for l,s,u in C.TYPO["scale"])
fonts = ""
for k in ("display","heading","body","script"):
    n,d = C.TYPO[k]
    fonts += f'<div class="spec"><div style="font-weight:800;font-size:16pt;color:var(--navy)">{esc(n)}</div><p class="body" style="font-size:10pt;margin-top:1mm">{esc(d)}</p></div>'
pages.append(f'''<div class="page">
  {header("08","Typographie","Polices & Échelle")}
  <div class="grid2" style="align-items:start">
    <div>{fonts}</div>
    <div class="card"><h3>Échelle typographique</h3>{scale}</div>
  </div>
  {foot("08 — Typographie")}
</div>''')

# --------------------------------------------------------------- 9 éléments graphiques + voix
grafx = ["Rayons de soleil dorés (issus du logo) — halos, arrière-plans.",
         "Confettis colorés — dynamisme, fête, en semis léger.",
         "Silhouettes bras levés — louange, énergie, humain.",
         "Croix dorée — signe de foi, en filigrane ou accent."]
gl = "".join(f'<li>{esc(x)}</li>' for x in grafx)
va = " · ".join(C.VOICE["attributs"])
dit = "".join(f'<li>{esc(x)}</li>' for x in C.VOICE["on_dit"])
evi = "".join(f'<li>{esc(x)}</li>' for x in C.VOICE["on_evite"])
pages.append(f'''<div class="page">
  {header("09","Système visuel","Éléments graphiques & Voix")}
  <div class="grid2" style="align-items:start">
    <div class="card"><h3>Éléments graphiques</h3><ul class="lst">{gl}</ul>
      <p style="margin-top:3mm"><b>Style photo&nbsp;:</b> lumineux, humain, spontané, couleurs saturées, sourires, mouvement.</p></div>
    <div class="card"><h3>Ton & voix de marque</h3>
      <p><b>Attributs&nbsp;:</b> {esc(va)}.</p>
      <p style="margin-top:2mm"><b>On dit&nbsp;:</b></p><ul class="lst">{dit}</ul>
      <p style="margin-top:2mm"><b>On évite&nbsp;:</b></p><ul class="lst">{evi}</ul></div>
  </div>
  {foot("09 — Système visuel")}
</div>''')

# --------------------------------------------------------------- 10-13 EVENTS
for i,e in enumerate(C.EVENTS):
    num = f"{10+i:02d}"
    cues = "".join(f'<li>{esc(c)}</li>' for c in e["cues"])
    extra = f'<div class="datechip" style="margin-top:4mm;background:var(--gold)">{esc(e["extra"])}</div>' if e.get("extra") else ""
    bg = f"linear-gradient(135deg, {e['sig']} 0%, #000 260%)"
    kicker_col = "#FFFFFF" if e["key"] == "bbq" else "#FFD34D"  # gold reads on violet/green/blue; white on orange
    pages.append(f'''<div class="page evt" style="background:{bg}">
      <div class="sec-num evtnum">{num}</div>
      <div class="kicker" style="color:{kicker_col}">{esc(e["kicker"])}</div>
      <div class="sec-title">{esc(e["name"])}</div>
      <div class="rule"></div>
      <div class="datechip">{esc(e["date"])}</div>
      <div class="grid2" style="margin-top:7mm;align-items:start">
        <div>
          <div class="body" style="font-size:13pt"><b>{esc(e["promise"])}</b></div>
          <div class="body" style="margin-top:4mm"><b>Ambiance&nbsp;:</b> {esc(e["mood"])}</div>
          {extra}
        </div>
        <div class="card"><h3>Pistes visuelles</h3><ul class="lst" style="color:rgba(255,255,255,.92)">{cues}</ul>
          <p style="margin-top:3mm"><b>Signature&nbsp;:</b> {esc(e["sig_name"])} {esc(e["sig"])} · <b>Accent&nbsp;:</b> {esc(e["accent"])}</p></div>
      </div>
      <img class="logo-badge" src="{LOGO_T}"/>
      <div class="foot" style="color:rgba(255,255,255,.7)"><span><span class="b" style="color:#fff">Dunamis HolyDays</span> 2026</span><span>{num} — {esc(e["name"])}</span></div>
    </div>''')

# --------------------------------------------------------------- 14 APPLICATIONS
apps = "".join(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t,d in C.APPLICATIONS)
pages.append(f'''<div class="page">
  {header("14","Déploiement","Applications & Supports")}
  <div class="grid3">{apps}</div>
  {foot("14 — Applications")}
</div>''')

# --------------------------------------------------------------- 15 MKT objectifs+audiences
obj = "".join(f'<li>{esc(x)}</li>' for x in C.MKT_OBJECTIFS)
aud = "".join(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t,d in C.MKT_AUDIENCES)
pages.append(f'''<div class="page" style="background:#fff">
  {header("15","Plan Marketing","Objectifs & Audiences")}
  <div class="grid2" style="align-items:start">
    <div class="card do"><h3 style="color:var(--green)">Objectifs</h3><ul class="lst">{obj}</ul></div>
    <div class="grid2">{aud}</div>
  </div>
  {foot("15 — Plan marketing")}
</div>''')

# --------------------------------------------------------------- 16 CANAUX
chans = ""
for i,(t,d) in enumerate(C.MKT_CANAUX,1):
    chans += f'<div class="chan"><span class="num-badge">{i}</span><b style="color:var(--navy);font-size:12pt">{esc(t)}</b><p class="body" style="font-size:10pt;margin-top:2mm">{esc(d)}</p></div>'
pages.append(f'''<div class="page" style="background:#fff">
  {header("16","Plan Marketing","Les 4 canaux")}
  <div class="grid2" style="gap:6mm">{chans}</div>
  {foot("16 — Canaux")}
</div>''')

# --------------------------------------------------------------- 17 PHASES
phases = ""
for t,d in C.MKT_PHASES:
    phases += f'<div class="card" style="border-left:6px solid var(--orange);margin-bottom:4mm"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>'
pages.append(f'''<div class="page" style="background:#fff">
  {header("17","Plan Marketing","Stratégie en 3 phases")}
  {phases}
  {foot("17 — Phases")}
</div>''')

# --------------------------------------------------------------- 18 PLANNING dominical
rows = ""
for when,what,desc in C.MKT_SUNDAYS:
    rows += f'<div class="tl-row"><div class="when">{esc(when)}</div><div><div class="what">{esc(what)}</div><div class="desc">{esc(desc)}</div></div></div>'
pages.append(f'''<div class="page" style="background:#fff">
  {header("18","Plan Marketing","Planning dominical (annonces culte TV)")}
  <div class="tl">{rows}</div>
  {foot("18 — Planning dominical")}
</div>''')

# --------------------------------------------------------------- 19 CADENCE + KPIs
cad = ""
for when,what in C.MKT_CADENCE:
    cad += f'<div class="tl-row"><div class="when">{esc(when)}</div><div class="desc" style="font-size:10pt">{esc(what)}</div></div>'
kpis = "".join(f'<li>{esc(x)}</li>' for x in C.MKT_KPIS)
pages.append(f'''<div class="page" style="background:#fff">
  {header("19","Plan Marketing","Cadence par événement & KPIs")}
  <div class="grid2" style="align-items:start">
    <div class="card"><h3>Cadence type (chaque événement)</h3>{cad}</div>
    <div class="card do"><h3 style="color:var(--green)">Indicateurs de succès</h3><ul class="lst">{kpis}</ul></div>
  </div>
  {foot("19 — Cadence & KPIs")}
</div>''')

# --------------------------------------------------------------- 20 CLOSING
pages.append(f'''<div class="page cover" style="background:radial-gradient(120% 120% at 50% 100%, #14329a 0%, var(--navy) 55%, #071b52 100%)">
  <div class="halo"></div>
  <img src="{LOGO_T}" style="width:120mm"/>
  <div class="sub" style="margin-top:6mm">Un été de puissance. Une famille en fête.</div>
  <div class="base" style="font-size:30pt">{esc(C.CLOSING)}</div>
  <div class="org">{esc(C.VISION["organisateur"]).upper()}</div>
</div>''')

doc = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
with open(OUT, "w") as f:
    f.write(doc)
print("Wrote", OUT, "·", len(pages), "pages")
