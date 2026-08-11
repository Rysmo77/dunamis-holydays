# -*- coding: utf-8 -*-
"""Génère la landing page immersive Dunamis HolyDays 2026 (Voyage Chromatique).

Les assets (logo, favicon, polices, filigranes) sont des FICHIERS servis à côté du
HTML, pas des data URI. Historique : tout était embarqué en base64 « pour la
portabilité », ce qui donnait un HTML de ~966 Ko (703 Ko gzip) — rien ne s'affichait
avant le téléchargement intégral, aucun chargement parallèle, aucun cache entre
visites. En fichiers : le HTML tombe à ~65 Ko et le reste arrive en parallèle.

Open Design continue de fonctionner : il résout les fichiers voisins référencés, et
`assets/` est à côté de `index.html` (à la racine comme dans dist/).

Cache : chaque URL d'asset porte `?v=<hash8>` du contenu. Les fichiers gardent un nom
stable sur le disque, mais l'URL change dès que le contenu change -> on peut servir
/assets/** en `immutable` (cf. firebase.json) sans jamais servir une version périmée.
"""
import base64, hashlib, html, json, os, re, shutil
from datetime import datetime, timedelta

ROOT = "/Users/macbookair/Dunamis HolyDays 2026/Landing"
DIST = os.path.join(ROOT, "dist")          # répertoire déployé sur Firebase Hosting

# ---- Config de mise en prod (à ajuster avant le déploiement) -----------------
# URL publique finale (sert aux balises Open Graph : og:url / og:image en absolu).
SITE_URL = os.environ.get("SITE_URL", "https://dunamis-holydays.web.app").rstrip("/")

# Config Firebase (projet dunamis-holydays) — publique, injectée dans la page.
FIREBASE_CONFIG = {
    "apiKey": "AIzaSyCi1Jszo9KCyh0-sbvdbbawfindH_rmBO0",
    "authDomain": "dunamis-holydays.firebaseapp.com",
    "projectId": "dunamis-holydays",
    "storageBucket": "dunamis-holydays.firebasestorage.app",
    "messagingSenderId": "834007983439",
    "appId": "1:834007983439:web:0e4722554f9c3fbb5b113a",
    "measurementId": "G-E6G98QQNQC",
}
FIREBASE_SDK = "12.0.0"                     # version du SDK Web (CDN gstatic)
# Clé de site reCAPTCHA v3 pour App Check (anti-spam). Publique : elle finit dans la
# page, donc on la code en dur — si elle ne venait que d'une variable d'env, un build
# lancé sans elle retirerait App Check de la page alors que l'enforcement resterait
# actif côté Firestore, et le formulaire cesserait d'enregistrer sans prévenir.
# Doit rester identique à APPCHECK_SITE_KEY dans dist/admin.html. Vide = désactivé.
APPCHECK_SITE_KEY = os.environ.get(
    "APPCHECK_SITE_KEY",
    "",   # ← coller ici la clé de site reCAPTCHA v3 (voir DEPLOY.md §4)
)

# Réseaux sociaux + contact (remplacer '#'/valeurs par les vrais liens).
CHURCH_URL = "https://vasesdhonneursenegal.com"
CONTACT_LINE = (f'Organisé par <a href="{CHURCH_URL}" target="_blank" rel="noopener" '
                f'class="footlink">l\'Église Vases d\'Honneur Dakar</a> · Été 2026')

# ---- Assets servis en fichiers (voir le docstring pour le pourquoi) ----------
ASSETS = os.path.join(ROOT, "assets")

def asset(rel):
    """URL relative + ?v=<hash8> du contenu. `rel` est relatif à Landing/assets/."""
    path = os.path.join(ASSETS, rel)
    with open(path, "rb") as f:
        h8 = hashlib.sha256(f.read()).hexdigest()[:8]
    return "assets/%s?v=%s" % (rel.replace(os.sep, "/"), h8)

LOGO = asset("logo.png")
# Favicon = logo recadré serré (cf. make_logo_hd.py).
FAVICON = asset("favicon.png")

# Aperçu de partage : og.png est généré par make_og.py à la racine de dist/ (URL
# courte et stable, cf. la règle /og.png de firebase.json) — il n'est donc pas
# versionné par asset(). On lui ajoute quand même un ?v=<hash> : WhatsApp et
# Facebook mettent l'aperçu en cache très agressivement et, à URL inchangée,
# continueraient d'afficher l'ancien visuel après une refonte du logo.
def og_image_url():
    path = os.path.join(DIST, "og.png")
    if not os.path.exists(path):        # make_og.py pas encore lancé
        return SITE_URL + "/og.png"
    with open(path, "rb") as f:
        h8 = hashlib.sha256(f.read()).hexdigest()[:8]
    return "%s/og.png?v=%s" % (SITE_URL, h8)

OG_IMAGE = og_image_url()
OG_ALT = "Logo Dunamis HolyDays 2026 — 4 événements cet été à Dakar"

# Fonds « filigrane » par event (niveaux de gris, luminance centrée sur 128 =
# neutre pour le mix-blend-mode:soft-light appliqué côté CSS). Générés par
# make_event_bg.py — voir ce fichier pour les prompts sources.
EVENT_BG = {eid: asset("bg_%s.jpg" % eid) for eid in ("wow", "fit", "resho", "bbq")}

HTML = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Dunamis HolyDays 2026 — Un été de puissance</title>
<meta name="description" content="Dunamis HolyDays 2026 : 4 rendez-vous cet été à Dakar. __EVENTLIST__. Organisé par l'Église Vases d'Honneur Dakar.">
<link rel="canonical" href="__SITE__/">
<link rel="icon" type="image/png" href="__FAVICON__">
__PRELOADS__
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<!-- Open Graph / partage réseaux sociaux (WhatsApp, Facebook…) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Dunamis HolyDays 2026">
<meta property="og:title" content="Dunamis HolyDays 2026 — Un été de puissance">
<meta property="og:description" content="4 rendez-vous cet été à Dakar : __EVENTLIST__. Église Vases d'Honneur Dakar.">
<meta property="og:url" content="__SITE__/">
<meta property="og:image" content="__OGIMG__">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="__OGALT__">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Dunamis HolyDays 2026 — Un été de puissance">
<meta name="twitter:description" content="4 rendez-vous cet été à Dakar. Un été de puissance ✝️">
<meta name="twitter:image" content="__OGIMG__">
<meta name="twitter:image:alt" content="__OGALT__">
<meta name="theme-color" content="#0C2C7C">
__JSONLD__
<style>
__FONTS__
:root{
  --navy:#0C2C7C; --navy-deep:#071B52; --gold:#F7B500; --rose:#ED1B76;
  --orange:#EF5A28; --green:#53A832; --blue:#1CA0E3; --violet:#8E3B9A;
  --brown:#4A3728; --cream:#FAF6EF; --ink:#12102A;
  --fh:'Montserrat','Avenir Next','Helvetica Neue',Arial,sans-serif;
  --fb:'Open Sans','Helvetica Neue',Arial,sans-serif;
  --fs:'Caveat','Segoe Script',cursive;
  --logo:url("__LOGO__");
  /* couleurs des orbes aurora (pilotées par section via JS) */
  --o1:#F7B500; --o2:#ED1B76; --o3:#1CA0E3;
  /* position du spotlight curseur */
  --mx:50%; --my:32%;
  --glass:rgba(255,255,255,.07);
  --glass-brd:rgba(255,255,255,.16);
  --r:22px;
}
/* transition douce de la teinte des orbes d'une section à l'autre */
@property --o1{syntax:'<color>';inherits:true;initial-value:#F7B500}
@property --o2{syntax:'<color>';inherits:true;initial-value:#ED1B76}
@property --o3{syntax:'<color>';inherits:true;initial-value:#1CA0E3}
:root{transition:--o1 1.1s ease,--o2 1.1s ease,--o3 1.1s ease}
.logoimg{background:var(--logo) center/contain no-repeat}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:var(--fb);color:#fff;background:var(--navy-deep);overflow-x:hidden;
  -webkit-font-smoothing:antialiased;line-height:1.5}
img{max-width:100%;display:block}
a{color:inherit;text-decoration:none}
::selection{background:var(--gold);color:var(--ink)}

/* ---------- fixed layers (fond en profondeur) ---------- */
/* -5 socle radial · -4 aurores · -3 mesh conique · -2 grain+vignette · -1 confettis */
#bg{position:fixed;inset:0;z-index:-5;
  background:radial-gradient(120% 100% at 50% 0%,#14329a 0%,var(--navy) 48%,var(--navy-deep) 100%);
  transition:background 1.1s cubic-bezier(.6,0,.2,1)}
/* PERF : surtout ne PAS remettre de filter:blur() ici. Les orbes sont déjà des
   radial-gradient à falloff doux (transparent 62%) : le flou n'ajoutait quasi rien
   visuellement (vérifié par diff de pixels) mais forçait le GPU à recalculer un
   flou gaussien plein écran à CHAQUE image, en continu, puisque les orbes sont
   animées en boucle infinie. `saturate` seul est peu coûteux et garde les teintes. */
#aurora{position:fixed;inset:-10%;z-index:-4;pointer-events:none;filter:saturate(1.25);
  contain:strict}
#aurora .orb{position:absolute;border-radius:50%;mix-blend-mode:screen;opacity:.55;
  will-change:transform}
#aurora .o1{width:62vmax;height:62vmax;left:-8vmax;top:-14vmax;
  background:radial-gradient(circle at 50% 50%,var(--o1),transparent 62%);
  animation:drift1 26s ease-in-out infinite}
#aurora .o2{width:54vmax;height:54vmax;right:-12vmax;top:8vmax;
  background:radial-gradient(circle at 50% 50%,var(--o2),transparent 60%);
  animation:drift2 32s ease-in-out infinite}
#aurora .o3{width:50vmax;height:50vmax;left:20vmax;bottom:-18vmax;
  background:radial-gradient(circle at 50% 50%,var(--o3),transparent 60%);
  animation:drift3 22s ease-in-out infinite}
@keyframes drift1{50%{transform:translate(14vmax,10vmax) scale(1.18)}}
@keyframes drift2{50%{transform:translate(-12vmax,14vmax) scale(1.12) rotate(20deg)}}
@keyframes drift3{50%{transform:translate(10vmax,-12vmax) scale(1.22)}}
/* overlay « mesh » conique très diffus + vignette + bloom central */
#mesh{position:fixed;inset:0;z-index:-3;pointer-events:none;opacity:.4;mix-blend-mode:overlay;
  background:conic-gradient(from 210deg at 30% 20%,var(--o2),transparent 30%,var(--o3) 55%,transparent 75%,var(--o1))}
#grain{position:fixed;inset:0;z-index:-2;opacity:.05;pointer-events:none;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
#vignette{position:fixed;inset:0;z-index:-2;pointer-events:none;
  background:radial-gradient(120% 90% at 50% 40%,transparent 55%,rgba(3,8,26,.55) 100%)}
/* spotlight qui suit le curseur (halo doux) */
#spot{position:fixed;inset:0;z-index:-2;pointer-events:none;opacity:.5;mix-blend-mode:soft-light;
  background:radial-gradient(340px 340px at var(--mx) var(--my),rgba(255,255,255,.9),transparent 70%);
  transition:opacity .4s}
#fx{position:fixed;inset:0;z-index:-1;pointer-events:none}

/* ---------- progress + nav ---------- */
#progress{position:fixed;top:0;left:0;height:4px;width:0;z-index:60;
  background:linear-gradient(90deg,var(--gold),var(--rose));transition:background .8s}
nav{position:fixed;top:0;left:0;right:0;z-index:50;display:flex;align-items:center;
  justify-content:space-between;padding:16px clamp(16px,4vw,48px);
  transition:background .5s,padding .5s;backdrop-filter:blur(0px)}
nav.scrolled{background:rgba(7,20,55,.55);backdrop-filter:blur(12px);padding-top:10px;padding-bottom:10px}
nav .brand{display:flex;align-items:center;gap:10px;font-family:var(--fh);font-weight:900;
  letter-spacing:.02em;font-size:15px}
nav .brand .logoimg{width:36px;height:36px}
/* rail vertical latéral (progression + labels) */
.dots{position:fixed;right:26px;top:50%;transform:translateY(-50%);z-index:52;
  display:flex;flex-direction:column;gap:20px;align-items:flex-end}
.dots a{width:11px;height:11px;border-radius:50%;background:rgba(255,255,255,.3);
  transition:transform .3s,background .3s;position:relative;display:block}
.dots a.active{transform:scale(1.55);background:var(--gold);box-shadow:0 0 14px rgba(247,181,0,.7)}
.dots a::after{content:attr(data-l);position:absolute;right:24px;top:50%;transform:translateY(-50%) translateX(6px);
  font-family:var(--fh);font-weight:700;font-size:10px;white-space:nowrap;opacity:0;
  transition:opacity .3s,transform .3s;text-transform:uppercase;letter-spacing:.1em;
  background:rgba(7,20,55,.7);backdrop-filter:blur(6px);padding:5px 9px;border-radius:20px}
.dots a:hover::after,.dots a.active::after{opacity:.95;transform:translateY(-50%) translateX(0)}
nav .cta-nav{font-family:var(--fh);font-weight:800;font-size:13px;background:var(--gold);color:var(--ink);
  padding:9px 18px;border-radius:40px;transition:transform .25s}
@media(max-width:860px){.dots{display:none}}

/* ---------- sections ---------- */
section{position:relative;min-height:100vh;display:flex;flex-direction:column;justify-content:center;
  padding:12vh clamp(20px,6vw,110px);overflow:hidden}
.kicker{font-family:var(--fh);font-weight:800;text-transform:uppercase;letter-spacing:.28em;
  font-size:13px;opacity:.9;margin-bottom:18px}
h1,h2{font-family:var(--fh);font-weight:900;line-height:.98;letter-spacing:-.02em}
.reveal{opacity:0;transform:translateY(40px);transition:opacity .9s cubic-bezier(.2,.7,.2,1),transform .9s cubic-bezier(.2,.7,.2,1)}
.reveal.in{opacity:1;transform:none}
.reveal.d1{transition-delay:.12s}.reveal.d2{transition-delay:.24s}.reveal.d3{transition-delay:.36s}.reveal.d4{transition-delay:.48s}

/* ---------- typographie cinétique ---------- */
.gradient-text{--g1:var(--gold);--g2:var(--rose);
  background:linear-gradient(100deg,var(--g1),var(--g2),var(--g1));
  background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;
  animation:shimmer 7s linear infinite}
@keyframes shimmer{to{background-position:-220% 0}}
.word{display:inline-block;opacity:0;transform:translateY(.5em) rotate(2deg);
  transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1)}
.in .word,.word.in{opacity:1;transform:none}
h1,h2{text-wrap:balance}

/* bandeau marquee (ruban défilant) */
.ticker{position:relative;overflow:hidden;padding:18px 0;
  border-top:1px solid rgba(255,255,255,.12);border-bottom:1px solid rgba(255,255,255,.12);
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);
          mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.ticker .track{display:inline-flex;gap:0;white-space:nowrap;will-change:transform;
  animation:marquee 34s linear infinite}
.ticker:hover .track{animation-play-state:paused}
.ticker .track span{font-family:var(--fh);font-weight:900;font-size:clamp(22px,4.4vw,46px);
  letter-spacing:-.01em;padding:0 26px;opacity:.92;display:inline-flex;align-items:center;gap:26px}
.ticker .track span::after{content:"✦";color:var(--gold);font-size:.6em}
.ticker .out{color:transparent;-webkit-text-stroke:1.4px rgba(255,255,255,.45)}
@keyframes marquee{to{transform:translateX(-50%)}}
.ticker.rev .track{animation-direction:reverse;animation-duration:40s}

/* ---------- glassmorphism raffiné ---------- */
.glass{position:relative;background:var(--glass);border-radius:var(--r);
  backdrop-filter:blur(14px) saturate(1.4);-webkit-backdrop-filter:blur(14px) saturate(1.4);
  box-shadow:0 18px 44px rgba(3,8,26,.34),inset 0 1px 0 rgba(255,255,255,.18)}
.glass::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(135deg,rgba(255,255,255,.55),rgba(255,255,255,.05) 40%,transparent 70%);
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
          mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
  -webkit-mask-composite:xor;mask-composite:exclude}

/* ---------- tilt 3D (parent perspective + carte inclinable) ---------- */
.tilt{perspective:900px}
.tilt>*{transition:transform .3s cubic-bezier(.2,.7,.2,1)}
.tilt-el{transform-style:preserve-3d;will-change:transform}

/* ---------- bento manifeste ---------- */
.bento{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:44px}
.bento .cell{padding:24px;border-radius:var(--r)}
.bento .big{grid-column:span 2;grid-row:span 2;display:flex;flex-direction:column;justify-content:space-between;
  background:linear-gradient(150deg,rgba(247,181,0,.16),rgba(237,27,118,.14))}
.bento .big .num{font-family:var(--fh);font-weight:900;font-size:clamp(72px,12vw,148px);line-height:.85;
  letter-spacing:-.04em}
.bento .big .lbl{font-size:15px;opacity:.9;max-width:22ch}
.bento .p h3{font-family:var(--fh);font-weight:800;font-size:19px;margin-bottom:6px}
.bento .p p{font-size:13.5px;opacity:.82;line-height:1.5}
.bento .p .ic{font-size:26px;display:block;margin-bottom:10px}
.bento .live{grid-column:span 2;display:flex;align-items:center;gap:18px;
  background:linear-gradient(120deg,rgba(28,160,227,.16),rgba(142,59,154,.14))}
.bento .live b{font-family:var(--fh);font-weight:900;font-size:clamp(30px,5vw,52px);line-height:1}
.bento .live span{font-size:13px;opacity:.85;text-transform:uppercase;letter-spacing:.1em}
.bento .verse{grid-column:span 2;font-family:var(--fs);font-size:clamp(24px,3.6vw,38px);color:var(--gold);
  display:flex;align-items:center;line-height:1.15}
@media(max-width:820px){.bento{grid-template-columns:repeat(2,1fr)}
  .bento .big,.bento .live,.bento .verse{grid-column:span 2}.bento .big{grid-row:auto}}
@media(max-width:520px){.bento{grid-template-columns:1fr}.bento .big,.bento .live,.bento .verse,.bento .cell{grid-column:auto}}

/* ---------- preloader ---------- */
#pre{position:fixed;inset:0;z-index:100;background:var(--navy-deep);display:flex;
  flex-direction:column;align-items:center;justify-content:center;gap:24px;transition:opacity .8s,visibility .8s}
#pre.done{opacity:0;visibility:hidden}
#pre .logoimg{width:min(60vw,320px);aspect-ratio:1/1;animation:floaty 3s ease-in-out infinite}
#pre .load{width:180px;height:4px;background:rgba(255,255,255,.15);border-radius:4px;overflow:hidden}
/* la barre n'a plus de durée fixe : sa largeur est pilotée par la progression
   réelle du chargement (cf. le bloc « preloader » dans le script). */
#pre .load i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--gold),var(--rose));
  transition:width .2s ease-out}
#pre .pct{font-family:var(--fh);font-weight:900;font-size:13px;letter-spacing:.24em;opacity:.75}
#pre .t{font-family:var(--fs);font-size:30px;color:var(--gold)}
@keyframes floaty{50%{transform:translateY(-14px)}}

/* ---------- hero ---------- */
#hero{align-items:center;text-align:center}
#hero .logo{width:min(78vw,560px);aspect-ratio:1/1;filter:drop-shadow(0 20px 50px rgba(0,0,0,.45));
  animation:floaty 6s ease-in-out infinite}
#hero .sun{position:absolute;top:8%;left:50%;transform:translateX(-50%);width:min(90vw,720px);
  height:min(90vw,720px);border-radius:50%;z-index:-1;
  background:radial-gradient(circle,rgba(247,181,0,.28),transparent 62%);animation:pulse 7s ease-in-out infinite}
@keyframes pulse{50%{transform:translateX(-50%) scale(1.12);opacity:.7}}
#hero .hero-h{font-family:var(--fh);font-weight:900;letter-spacing:-.03em;line-height:.92;
  font-size:clamp(40px,10vw,120px);margin-top:22px;text-transform:uppercase}
#hero .hero-h [data-split]{display:inline-block;opacity:0;transform:translateY(.6em) rotate(3deg);
  animation:wordin .75s cubic-bezier(.2,.7,.2,1) forwards}
#hero .hero-h [data-split]:nth-child(1){animation-delay:1.85s}
#hero .hero-h [data-split]:nth-child(2){animation-delay:1.97s}
#hero .hero-h [data-split]:nth-child(3){animation-delay:2.09s}
#hero .hero-h [data-split]:nth-child(4){animation-delay:2.21s}
@keyframes wordin{to{opacity:1;transform:none}}
#hero .tag{font-family:var(--fs);font-size:clamp(28px,5.4vw,52px);color:var(--gold);margin-top:8px;line-height:1}
#hero .sub{max-width:640px;margin:22px auto 0;font-size:clamp(15px,2vw,19px);opacity:.9}
.scrollcue{position:absolute;bottom:26px;left:50%;transform:translateX(-50%);display:flex;
  flex-direction:column;align-items:center;gap:8px;font-size:11px;letter-spacing:.2em;text-transform:uppercase;opacity:.75}
.scrollcue .m{width:22px;height:36px;border:2px solid rgba(255,255,255,.6);border-radius:14px;position:relative}
.scrollcue .m::after{content:"";position:absolute;top:7px;left:50%;transform:translateX(-50%);
  width:4px;height:8px;border-radius:3px;background:#fff;animation:wheel 1.6s ease infinite}
@keyframes wheel{0%{opacity:0;transform:translate(-50%,0)}30%{opacity:1}100%{opacity:0;transform:translate(-50%,14px)}}

/* countdown */
.count{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;margin-top:30px}
.count .c{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:16px;
  padding:14px 18px;min-width:76px;backdrop-filter:blur(6px)}
.count .c b{font-family:var(--fh);font-weight:900;font-size:clamp(24px,4vw,40px);display:block;line-height:1}
.count .c span{font-size:11px;text-transform:uppercase;letter-spacing:.12em;opacity:.75}
.count-lbl{margin-top:16px;font-size:13px;opacity:.85;letter-spacing:.05em}

/* ---------- manifesto ---------- */
#manifesto h2{font-size:clamp(34px,7vw,88px);max-width:14ch}
#manifesto .em{color:var(--gold)}
.stats{display:flex;flex-wrap:wrap;gap:34px;margin-top:44px}
.stats .s b{font-family:var(--fh);font-weight:900;font-size:clamp(34px,6vw,64px);color:var(--gold);line-height:1}
.stats .s span{display:block;font-size:14px;opacity:.85;margin-top:4px;max-width:15ch}
.pillars{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:16px;margin-top:46px}
.pillars .p{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:22px}
.pillars .p h3{font-family:var(--fh);font-weight:800;font-size:19px;margin-bottom:6px}
.pillars .p p{font-size:13.5px;opacity:.82}

/* ---------- intro chromatique pinnée ---------- */
#journey{padding:0;min-height:230vh;display:block;overflow:visible}
#journey .pin{position:sticky;top:0;height:100vh;display:flex;flex-direction:column;
  align-items:center;justify-content:center;text-align:center;gap:26px;padding:0 6vw;overflow:hidden}
#journey .jk{font-family:var(--fh);font-weight:800;text-transform:uppercase;letter-spacing:.28em;font-size:13px;opacity:.9}
#journey h2{font-size:clamp(40px,9vw,110px);line-height:.95;max-width:16ch}
#journey .jbar{width:min(80vw,560px);height:8px;border-radius:8px;background:rgba(255,255,255,.14);overflow:hidden}
#journey .jbar i{display:block;height:100%;width:0;border-radius:8px;
  background:linear-gradient(90deg,var(--violet),var(--green),var(--blue),var(--orange));transition:width .2s linear}
#journey .wc{display:flex;gap:12px;flex-wrap:wrap;justify-content:center}
#journey .wc b{font-family:var(--fh);font-weight:800;font-size:14px;padding:9px 16px;border-radius:30px;
  border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);opacity:.4;
  transition:opacity .35s,transform .35s,background .35s,box-shadow .35s}
#journey .wc b.on{opacity:1;transform:translateY(-4px) scale(1.04);color:#fff;
  background:var(--c);box-shadow:0 12px 30px rgba(0,0,0,.35)}

/* ---------- event worlds ---------- */
.world{justify-content:center}
/* image illustrative en filigrane : grayscale + soft-light + faible opacité
   -> texture le fond sans jamais concurrencer la couleur de l'event.
   Le masque radial concentre l'image en haut/droite (autour du panneau) et
   l'estompe côté texte pour préserver la lisibilité. */
.world .wbg{position:absolute;inset:0;z-index:0;pointer-events:none;
  background-position:center;background-size:cover;background-repeat:no-repeat;
  opacity:.34;mix-blend-mode:soft-light;
  -webkit-mask-image:radial-gradient(115% 105% at 74% 45%,#000 0%,rgba(0,0,0,.75) 45%,transparent 82%);
          mask-image:radial-gradient(115% 105% at 74% 45%,#000 0%,rgba(0,0,0,.75) 45%,transparent 82%)}
@media(max-width:820px){
  /* mobile : le texte occupe toute la largeur -> filigrane plus discret, poussé vers le haut */
  .world .wbg{opacity:.22;
    -webkit-mask-image:radial-gradient(125% 70% at 62% 10%,#000 0%,transparent 80%);
            mask-image:radial-gradient(125% 70% at 62% 10%,#000 0%,transparent 80%)}
}
.world .wnum{font-family:var(--fh);font-weight:900;font-size:clamp(140px,26vw,340px);
  position:absolute;top:-8%;right:1%;line-height:.8;z-index:0;pointer-events:none;
  color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.16);letter-spacing:-.04em;
  will-change:transform}
.world .inner{position:relative;z-index:2;max-width:1100px;width:100%;margin:0 auto;
  display:grid;grid-template-columns:1.1fr .9fr;gap:clamp(24px,5vw,64px);align-items:center}
.world .date-badge{display:inline-flex;align-items:center;gap:8px;background:#fff;color:var(--ink);
  font-family:var(--fh);font-weight:800;font-size:14px;padding:9px 16px;border-radius:40px}
.world h2{font-size:clamp(44px,9vw,104px);margin:18px 0}
.world .promise{font-size:clamp(16px,2.2vw,22px);font-weight:600;max-width:22ch}
.world .mood{margin-top:14px;opacity:.85;font-size:15px;max-width:34ch}
.world .cues{list-style:none;margin-top:22px;display:flex;flex-wrap:wrap;gap:8px}
.world .cues li{font-size:12.5px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.2);
  padding:6px 12px;border-radius:30px}
.world .panel{padding:26px;display:grid;gap:16px}
.world .panel .info{font-size:14px;line-height:1.9}
.world .panel .info b{font-family:var(--fh)}
.world .panel .ptile{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);
  border-radius:16px;padding:16px 18px}
.world .panel .ptile .k{font-family:var(--fh);font-weight:800;font-size:12px;text-transform:uppercase;
  letter-spacing:.1em;opacity:.7;margin-bottom:8px}
.world .panel .cd{font-family:var(--fh);font-weight:900;font-size:clamp(18px,2.6vw,26px);line-height:1;
  color:var(--gold);letter-spacing:.01em}
.world .real{display:inline-block;font-size:12px;background:var(--gold);color:var(--ink);font-weight:800;
  padding:4px 10px;border-radius:20px;margin-bottom:12px;font-family:var(--fh)}
.world .todo{display:inline-block;font-size:11px;background:rgba(255,255,255,.16);border:1px dashed rgba(255,255,255,.5);
  padding:3px 9px;border-radius:20px;letter-spacing:.04em}
.btnrow{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.btn{position:relative;overflow:hidden;font-family:var(--fh);font-weight:800;font-size:14px;padding:13px 24px;
  border-radius:44px;cursor:pointer;border:none;transition:transform .25s,box-shadow .25s;
  display:inline-flex;align-items:center;gap:8px;isolation:isolate}
.btn::after{content:"";position:absolute;inset:0;z-index:-1;
  background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.55) 50%,transparent 70%);
  transform:translateX(-120%);transition:transform .6s ease}
.btn:hover::after{transform:translateX(120%)}
.btn:active{transform:translateY(1px) scale(.98)}
.btn.solid{background:#fff;color:var(--ink)}
.btn.solid:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(0,0,0,.3)}
.btn.ghost{background:transparent;border:2px solid rgba(255,255,255,.6);color:#fff}
.btn.ghost:hover{background:rgba(255,255,255,.14)}
.mini-count{margin-top:18px;font-size:13px;opacity:.9;font-family:var(--fh);font-weight:700;letter-spacing:.03em}
@media(max-width:820px){.world .inner{grid-template-columns:1fr;gap:26px}.world .wnum{font-size:130px}}
/* scroll-snap doux « par activité » (desktop pointeur fin uniquement) */
@media(hover:hover) and (min-width:861px){
  html{scroll-snap-type:y proximity}
  .world{scroll-snap-align:center}
}

/* ---------- programme ---------- */
#programme h2{font-size:clamp(34px,6vw,64px);margin-bottom:36px}
.timeline{display:grid;gap:14px;max-width:900px}
.tl{display:grid;grid-template-columns:120px 1fr auto;gap:18px;align-items:center;
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-left-width:5px;
  border-radius:16px;padding:16px 22px;transition:transform .25s cubic-bezier(.2,.7,.2,1),background .25s,box-shadow .25s}
.tl:hover{transform:translateX(8px);background:rgba(255,255,255,.1);box-shadow:0 12px 30px rgba(3,8,26,.3)}
.tl .d{font-family:var(--fh);font-weight:900;font-size:15px}
.tl .n{font-family:var(--fh);font-weight:800;font-size:18px}
.tl .n small{display:block;font-weight:600;font-size:12.5px;opacity:.72;font-family:var(--fb)}
.tl .meta{font-size:12.5px;opacity:.8;text-align:right}
@media(max-width:680px){.tl{grid-template-columns:1fr;gap:6px}.tl .meta{text-align:left}}

/* ---------- invite ---------- */
#invite{align-items:center;text-align:center}
#invite h2{font-size:clamp(36px,7vw,86px);max-width:16ch}
#invite p{max-width:520px;margin:18px auto 0;opacity:.9;font-size:17px}
.share{display:flex;gap:14px;justify-content:center;flex-wrap:wrap;margin-top:34px}
.share .wa{background:#25D366;color:#053}
.share .btn svg{width:18px;height:18px}

/* ---------- footer ---------- */
footer{text-align:center;padding:70px 20px 46px;background:rgba(0,0,0,.28)}
footer .logoimg{width:190px;aspect-ratio:1/1;margin:0 auto 20px}
footer .bless{font-family:var(--fs);font-size:34px;color:var(--gold);margin-bottom:14px}
footer small{opacity:.6;font-size:12px}
footer .footlink{color:inherit;text-decoration:underline;text-underline-offset:2px;
  text-decoration-color:rgba(255,255,255,.4);transition:color .25s,text-decoration-color .25s}
footer .footlink:hover{color:var(--gold);text-decoration-color:var(--gold)}
#top{position:fixed;right:20px;bottom:20px;z-index:55;width:46px;height:46px;border-radius:50%;
  background:var(--gold);color:var(--ink);border:none;cursor:pointer;font-size:20px;font-weight:900;
  opacity:0;transform:translateY(20px);transition:opacity .4s,transform .4s;display:grid;place-items:center}
#top.show{opacity:1;transform:none}

/* ---------- registration modal ---------- */
#reg{position:fixed;inset:0;z-index:95;display:none;place-items:center;padding:20px;
  background:rgba(5,12,35,.72);backdrop-filter:blur(6px)}
#reg.open{display:grid}
#reg .card{background:#0f1f4d;border:1px solid rgba(255,255,255,.16);border-radius:24px;
  width:min(100%,460px);max-height:92vh;overflow-y:auto;padding:30px clamp(22px,4vw,34px);
  box-shadow:0 30px 80px rgba(0,0,0,.5)}
#reg h3{font-family:var(--fh);font-weight:900;font-size:26px;line-height:1.05}
#reg .sub2{opacity:.82;font-size:14px;margin-top:8px}
#reg label{display:block;font-size:12.5px;font-family:var(--fh);font-weight:700;
  letter-spacing:.03em;margin:16px 0 6px;text-transform:uppercase;opacity:.9}
#reg input,#reg select,#reg textarea{width:100%;font:inherit;font-size:15px;color:#fff;
  background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.22);border-radius:12px;
  padding:12px 14px;outline:none;transition:border-color .2s}
#reg input:focus,#reg select:focus,#reg textarea:focus{border-color:var(--gold)}
#reg select option{color:#111}
/* ---- sélecteur multi-activités (cases à cocher) ---- */
#reg .lbl-row{display:flex;align-items:flex-end;justify-content:space-between;gap:12px}
#reg .lbl-row label{margin-bottom:6px}
#reg .link-btn{background:none;border:none;color:var(--gold);font-family:var(--fh);font-weight:700;
  font-size:12px;text-transform:uppercase;letter-spacing:.06em;cursor:pointer;padding:0 0 6px;
  text-decoration:underline;text-underline-offset:2px}
#reg .link-btn:hover{opacity:.8}
/* NB : tout ce bloc est préfixé #reg à dessein. Les règles génériques de la modale
   — `#reg label{display:block;text-transform:uppercase;margin:16px 0 6px}` et
   `#reg input{width:100%;padding:12px 14px}` — portent un ID (spécificité 1-0-1)
   et écraseraient sinon ces règles (0-2-0), empilant la case au-dessus du texte
   et l'étirant sur toute la largeur. Même parade que `#reg .consent input`. */
#reg .evpick{display:grid;grid-template-columns:1fr 1fr;gap:8px}
#reg .evpick .ev{display:flex;align-items:center;gap:10px;cursor:pointer;
  font-family:var(--fb);font-size:13.5px;font-weight:400;text-transform:none;
  letter-spacing:0;margin:0;opacity:1;
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.18);border-radius:12px;
  padding:12px;transition:background .2s,border-color .2s}
#reg .evpick .ev:hover{background:rgba(255,255,255,.11)}
/* la case cochée se teinte de la couleur de son activité (--c posé en inline) */
#reg .evpick .ev:has(input:checked){background:color-mix(in srgb,var(--c) 32%,transparent);
  border-color:var(--c)}
#reg .evpick .ev input{width:18px;height:18px;flex:0 0 auto;accent-color:var(--c);
  margin:0;padding:0;border-radius:0}
#reg .evpick .ev:focus-within{outline:2px solid var(--gold);outline-offset:2px}
#reg .evpick .ev b{font-family:var(--fh);font-weight:800;font-size:13.5px;display:block;line-height:1.2}
#reg .evpick .ev small{opacity:.72;font-size:11.5px}
@media(max-width:460px){#reg .evpick{grid-template-columns:1fr}}
#reg textarea{resize:vertical;min-height:66px}
#reg .consent{display:flex;gap:10px;align-items:flex-start;margin-top:16px;font-size:12.5px;opacity:.9}
#reg .consent input{width:18px;height:18px;flex:0 0 auto;margin-top:1px}
#reg .acc-row{display:flex;gap:8px;align-items:center;margin-top:8px}
#reg .acc-row input{flex:1}
#reg .acc-row .rm{flex:0 0 auto;width:40px;height:40px;display:grid;place-items:center;
  background:none;border:1px solid rgba(255,255,255,.22);border-radius:12px;color:#fff;
  font-size:20px;line-height:1;cursor:pointer;opacity:.7;transition:opacity .2s,border-color .2s}
#reg .acc-row .rm:hover,#reg .acc-row .rm:focus-visible{opacity:1;border-color:var(--gold)}
#reg .add-person{margin-top:10px;padding:6px 0;background:none;border:none;color:var(--gold);
  font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;opacity:.9}
#reg .add-person:hover,#reg .add-person:focus-visible{opacity:1;text-decoration:underline}
#reg .acc-total{margin-top:10px;font-size:13px;opacity:.8}
#reg [hidden]{display:none}
#reg .actions{display:flex;gap:12px;margin-top:22px}
#reg .actions .btn{flex:1;justify-content:center}
#reg .btn[disabled]{opacity:.55;cursor:not-allowed}
#reg .close{position:sticky;top:0;float:right;background:none;border:none;color:#fff;font-size:26px;
  line-height:1;cursor:pointer;opacity:.7;margin:-8px -6px 0 0}
#reg .msg{margin-top:14px;font-size:13.5px;border-radius:10px;padding:10px 12px;display:none}
#reg .msg.err{display:block;background:rgba(237,27,118,.18);border:1px solid rgba(237,27,118,.5)}
#reg .msg.ok{display:block;background:rgba(83,168,50,.18);border:1px solid rgba(83,168,50,.55)}
#reg .done-box{display:none;text-align:center}
#reg.sent .form-box{display:none}
#reg.sent .done-box{display:block}
#reg .done-box .big{font-size:46px}
#reg .done-box h3{margin:10px 0}

/* ---------- custom cursor ---------- */
#cur,#curd{position:fixed;top:0;left:0;z-index:90;pointer-events:none;border-radius:50%;
  mix-blend-mode:difference;translate:-50% -50%}
#cur{width:8px;height:8px;background:#fff}
#curd{width:38px;height:38px;border:1.5px solid #fff;transition:width .25s,height .25s,background .25s}
#curd.big{width:64px;height:64px;background:rgba(255,255,255,.15)}
@media(hover:none),(pointer:coarse){#cur,#curd{display:none}}

@media(prefers-reduced-motion:reduce){
  *{animation:none!important;transition:none!important;scroll-behavior:auto!important}
  .reveal,.word,#hero .hero-h [data-split]{opacity:1!important;transform:none!important}
  section{scroll-snap-align:none!important}
}
/* deterministic capture mode */
.flat *{animation:none!important;transition:none!important}
.flat #pre{display:none!important}
.flat .reveal,.flat .word,.flat #hero .hero-h [data-split]{opacity:1!important;transform:none!important}
</style>
</head>
<body>
<div id="bg"></div>
<div id="aurora" aria-hidden="true"><span class="orb o1"></span><span class="orb o2"></span><span class="orb o3"></span></div>
<div id="mesh" aria-hidden="true"></div><div id="grain"></div><div id="vignette" aria-hidden="true"></div>
<div id="spot" aria-hidden="true"></div><canvas id="fx"></canvas>
<div id="progress"></div>
<div id="cur"></div><div id="curd"></div>

<!-- preloader -->
<div id="pre">
  <div class="logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <div class="load"><i></i></div>
  <div class="pct" id="pre-pct">0%</div>
  <div class="t">Un été de puissance…</div>
</div>

<!-- nav -->
<nav id="nav">
  <a class="brand" href="#hero"><span class="logoimg" aria-hidden="true"></span>Dunamis HolyDays</a>
  <a class="cta-nav magnetic" href="#invite" data-reg="">Je participe</a>
</nav>

<!-- rail de progression latéral : hors de <nav> (dont le backdrop-filter
     créerait un bloc conteneur et casserait le position:fixed du rail) -->
<div class="dots" id="rail">
  <a href="#hero" data-l="Accueil" data-sec="hero" class="active"></a>
  __RAIL__
  <a href="#programme" data-l="Programme" data-sec="programme"></a>
</div>

<!-- hero -->
<section id="hero" data-theme="hero">
  <div class="sun"></div>
  <div class="logo logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <h1 class="hero-h" aria-label="Un été de puissance."><span data-split>Un</span> <span data-split>été</span> <span data-split>de</span> <span data-split class="gradient-text">puissance.</span></h1>
  <div class="tag">Une famille en fête.</div>
  <p class="sub">Quatre rendez-vous cet été à Dakar pour s'amuser ensemble, rassembler l'Église et vivre la bonne nouvelle dans la joie.</p>
  <div class="count" id="countdown" aria-live="polite">
    <div class="c"><b id="cd-d">--</b><span>jours</span></div>
    <div class="c"><b id="cd-h">--</b><span>heures</span></div>
    <div class="c"><b id="cd-m">--</b><span>min</span></div>
    <div class="c"><b id="cd-s">--</b><span>sec</span></div>
  </div>
  <div class="count-lbl" id="cd-lbl">avant le prochain événement</div>
  <div class="scrollcue"><div class="m"></div><span>Défilez pour explorer</span></div>
</section>

<!-- ticker (piste émise deux fois : la boucle du marquee doit être sans couture) -->
<div class="ticker" aria-hidden="true"><div class="track">
  __TICKER__
  __TICKER__
</div></div>

<!-- manifesto -->
<section id="manifesto" data-theme="navy">
  <div class="kicker reveal">Le concept</div>
  <h2 class="reveal d1">4 rendez-vous.<br>1 été. <span class="gradient-text">Une Église en fête.</span></h2>
  <div class="bento tilt">
    <div class="cell big glass reveal d1 tilt-el">
      <div class="num gradient-text">4</div>
      <div class="lbl">événements cet été à Dakar — une famille qui se rassemble, s'amuse et évangélise dans la joie.</div>
    </div>
    <div class="cell p glass reveal d1 tilt-el"><span class="ic">🎉</span><h3>Joie</h3><p>La fête comme langage : couleurs, énergie, sourires.</p></div>
    <div class="cell p glass reveal d2 tilt-el"><span class="ic">🤝</span><h3>Communion</h3><p>Rassembler le corps de Christ, toutes tribus confondues.</p></div>
    <div class="cell p glass reveal d2 tilt-el"><span class="ic">✝️</span><h3>Mission</h3><p>Chaque événement, une porte ouverte pour évangéliser.</p></div>
    <div class="cell p glass reveal d3 tilt-el"><span class="ic">✨</span><h3>Excellence</h3><p>Servir Dieu avec soin et une qualité irréprochable.</p></div>
    <div class="cell live glass reveal d3 tilt-el">
      <div><b data-count="200">0</b><span> personnes attendues</span></div>
      <div><b data-count="12">0</b><span> tribus mobilisées</span></div>
    </div>
    <div class="cell verse glass reveal d4 tilt-el">« Là où deux ou trois sont assemblés en mon nom, je suis au milieu d'eux. »</div>
  </div>
</section>

<!-- intro chromatique pinnée -->
<section id="journey" data-theme="navy">
  <div class="pin">
    <div class="jk reveal">Le voyage chromatique</div>
    <h2 class="reveal d1">Quatre activités.<br>Une seule <span class="gradient-text">famille</span>.</h2>
    <div class="jbar" aria-hidden="true"><i id="jbar-i"></i></div>
    <div class="wc" id="jchips" aria-hidden="true">__JCHIPS__</div>
  </div>
</section>

<!-- WORLDS injected here -->
__WORLDS__

<!-- programme -->
<section id="programme" data-theme="navy">
  <div class="kicker reveal">Le cahier de charge</div>
  <h2 class="reveal d1">Programme & infos pratiques</h2>
  <div class="timeline">__TIMELINE__</div>
</section>

<!-- invite -->
<section id="invite" data-theme="gold">
  <div class="kicker reveal">Passe le mot</div>
  <h2 class="reveal d1">Viens comme tu es.<br>Et ramène un ami.</h2>
  <p class="reveal d2">Un simple message peut changer une vie. Invite quelqu'un à vivre Dunamis HolyDays 2026 avec toi.</p>
  <div class="share reveal d3">
    <button class="btn wa magnetic" id="share-wa"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15l-1.3 4.7 4.8-1.3A10 10 0 1 0 12 2zm0 18a8 8 0 0 1-4.1-1.1l-.3-.2-2.9.8.8-2.8-.2-.3A8 8 0 1 1 12 20zm4.5-6c-.2-.1-1.4-.7-1.6-.8s-.4-.1-.5.1-.6.8-.7.9-.3.2-.5.1a6.5 6.5 0 0 1-1.9-1.2 7.2 7.2 0 0 1-1.3-1.7c-.1-.2 0-.4.1-.5l.4-.4.2-.4a.5.5 0 0 0 0-.4l-.7-1.7c-.2-.4-.4-.4-.5-.4h-.5a.9.9 0 0 0-.7.3 2.8 2.8 0 0 0-.9 2.1 4.9 4.9 0 0 0 1 2.6 11 11 0 0 0 4.3 3.8c2 .8 2 .5 2.4.5a2.5 2.5 0 0 0 1.6-1.1 2 2 0 0 0 .2-1.1c-.1-.1-.3-.2-.5-.3z"/></svg>Partager sur WhatsApp</button>
    <button class="btn solid magnetic" id="share-native">Partager le lien</button>
  </div>
</section>

<!-- ticker -->
<div class="ticker rev" aria-hidden="true"><div class="track">
  <span class="out">Joie</span><span>Communion</span><span class="out">Mission</span><span>Excellence</span><span class="out">Été 2026 · Dakar</span>
  <span class="out">Joie</span><span>Communion</span><span class="out">Mission</span><span>Excellence</span><span class="out">Été 2026 · Dakar</span>
</div></div>

<!-- footer -->
<footer data-theme="navy">
  <div class="logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <div class="bless">Que Dieu nous bénisse !</div>
  <small>__CONTACT__<br>
    Vos coordonnées ne sont utilisées que pour l'organisation des événements et ne sont jamais revendues.</small>
</footer>
<button id="top" aria-label="Retour en haut">↑</button>

<!-- registration modal -->
<div id="reg" role="dialog" aria-modal="true" aria-labelledby="reg-title">
  <div class="card">
    <button class="close" id="reg-close" aria-label="Fermer">×</button>
    <div class="form-box">
      <h3 id="reg-title">Je réserve ma place</h3>
      <div class="sub2">Laisse tes coordonnées : on te tient au courant des infos pratiques (lieu, horaire) des activités choisies.</div>
      <form id="reg-form" novalidate>
        <label for="f-nom">Nom &amp; prénom</label>
        <input id="f-nom" name="nom" type="text" autocomplete="name" maxlength="80" required placeholder="Ton nom">
        <div id="acc-list"></div>
        <button type="button" class="add-person" id="acc-add">+ J'ajoute une personne</button>
        <div class="acc-total" id="acc-total" hidden></div>
        <label for="f-tel">Téléphone (WhatsApp de préférence)</label>
        <input id="f-tel" name="telephone" type="tel" autocomplete="tel" maxlength="30" required placeholder="+221 …">
        <div class="lbl-row">
          <label id="f-events-lbl">Quelle(s) activité(s) ?</label>
          <button type="button" class="link-btn" id="f-all">Tout cocher</button>
        </div>
        <div class="evpick" id="f-events" role="group" aria-labelledby="f-events-lbl">__EVENTPICK__</div>
        <label for="f-msg">Un mot (facultatif)</label>
        <textarea id="f-msg" name="message" maxlength="500" placeholder="Une question, une précision…"></textarea>
        <label class="consent"><input id="f-consent" type="checkbox" required>
          <span>J'accepte d'être recontacté(e) par l'Église Vases d'Honneur au sujet de ces activités. Mes coordonnées ne servent qu'à l'organisation.</span></label>
        <div class="msg" id="reg-msg"></div>
        <div class="actions">
          <button type="button" class="btn ghost" id="reg-cancel">Annuler</button>
          <button type="submit" class="btn solid" id="reg-submit">Envoyer</button>
        </div>
      </form>
    </div>
    <div class="done-box">
      <div class="big">🎉</div>
      <h3>C'est noté&nbsp;!</h3>
      <div class="sub2">Merci, ton inscription est bien enregistrée. On revient vers toi très vite avec les détails.</div>
      <div class="actions" style="margin-top:22px">
        <button type="button" class="btn ghost" id="reg-share">Inviter un ami</button>
        <button type="button" class="btn solid" id="reg-done">Fermer</button>
      </div>
    </div>
  </div>
</div>

<script>
const THEMES={
  hero:'radial-gradient(120% 100% at 50% 0%,#14329a 0%,#0C2C7C 48%,#071B52 100%)',
  navy:'radial-gradient(120% 100% at 50% 10%,#123099 0%,#0C2C7C 55%,#071B52 100%)',
  wow:'radial-gradient(120% 100% at 50% 15%,#a94cb8 0%,#8E3B9A 45%,#3a1740 100%)',
  fit:'radial-gradient(120% 100% at 50% 15%,#6fc94a 0%,#53A832 45%,#173a12 100%)',
  resho:'radial-gradient(120% 100% at 50% 15%,#39b8f0 0%,#1CA0E3 45%,#083150 100%)',
  bbq:'radial-gradient(120% 100% at 50% 15%,#f5763f 0%,#EF5A28 42%,#3a1a0e 100%)',
  gold:'radial-gradient(120% 100% at 50% 12%,#f0a81e 0%,#bd780b 46%,#2c1c03 100%)'
};
const ACCENT={hero:['#F7B500','#ED1B76'],navy:['#F7B500','#ED1B76'],wow:['#F7B500','#ED1B76'],
  fit:['#F7B500','#1CA0E3'],resho:['#F7B500','#ED1B76'],bbq:['#F7B500','#EF5A28'],gold:['#fff','#ED1B76']};
/* triplet de teintes d'orbes aurora par thème de section */
const ORBS={
  hero:['#F7B500','#ED1B76','#1CA0E3'], navy:['#F7B500','#ED1B76','#1CA0E3'],
  wow:['#8E3B9A','#ED1B76','#5b1f7a'],  fit:['#53A832','#F7B500','#1CA0E3'],
  resho:['#1CA0E3','#F7B500','#0C2C7C'],bbq:['#EF5A28','#F7B500','#8a3b12'],
  gold:['#F7B500','#EF5A28','#ED1B76']
};
const rootEl=document.documentElement;
const bg=document.getElementById('bg'), prog=document.getElementById('progress');
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const qs=new URLSearchParams(location.search);
const flat=!!qs.get('flat');const still=reduce||flat;
if(flat)document.documentElement.classList.add('flat');

/* ---------- preloader ----------
   Avant : setTimeout(1700) déclenché APRÈS l'événement load = 1,7 s d'attente
   purement artificielle à chaque visite. Désormais il se ferme dès que la page est
   réellement prête (polices décodées + logo chargé), avec :
     - un PLANCHER (évite un flash sur cache chaud),
     - un PLAFOND (ne jamais retenir l'utilisateur si une ressource traîne).
   La barre et le compteur suivent la progression réelle : ils montent vers 92 %
   pendant l'attente, puis filent à 100 % une fois prêt. */
const PRE_MIN=400, PRE_MAX=2500;
const preEl=document.getElementById('pre');
if(preEl && qs.get('nopreload')) preEl.classList.add('done');
else if(preEl){
  const t0=performance.now();
  const pct=document.getElementById('pre-pct');
  const bar=preEl.querySelector('.load i');
  let preVal=0, preReady=false;
  (function step(){
    preVal = preReady ? Math.min(100, preVal+9) : Math.min(92, preVal+(92-preVal)*0.06+0.6);
    if(pct) pct.textContent=Math.round(preVal)+'%';
    if(bar) bar.style.width=preVal+'%';
    if(preVal<100) requestAnimationFrame(step);
  })();
  // l'URL du logo vient de --logo : marche aussi bien en data URI qu'en fichier
  const logoUrl=getComputedStyle(document.documentElement).getPropertyValue('--logo')
    .trim().replace(/^url\(["']?/,'').replace(/["']?\)$/,'');
  const logoReady=new Promise(r=>{const i=new Image();i.onload=i.onerror=r;i.src=logoUrl;});
  const fontsReady=document.fonts?document.fonts.ready:Promise.resolve();
  let closed=false;
  const close=()=>{ if(closed) return; closed=true; preReady=true;
    const wait=Math.max(0, PRE_MIN-(performance.now()-t0));
    setTimeout(()=>preEl.classList.add('done'), wait+160); };  // +160 : la barre finit sa course
  Promise.all([logoReady,fontsReady]).then(close);
  setTimeout(close, PRE_MAX);
}

/* active-section theme morph + nav */
const secs=[...document.querySelectorAll('[data-theme]')];
const io=new IntersectionObserver(es=>{es.forEach(e=>{ if(e.isIntersecting){
  const t=e.target.dataset.theme; bg.style.background=THEMES[t]||THEMES.navy;
  const a=ACCENT[t]||ACCENT.navy; prog.style.background='linear-gradient(90deg,'+a[0]+','+a[1]+')';
  const o=ORBS[t]||ORBS.navy;
  rootEl.style.setProperty('--o1',o[0]);rootEl.style.setProperty('--o2',o[1]);rootEl.style.setProperty('--o3',o[2]);
  const id=e.target.id;
  document.querySelectorAll('.dots a').forEach(d=>d.classList.toggle('active',d.dataset.sec===id));
}});},{threshold:.5});
secs.forEach(s=>io.observe(s));

/* reveals */
const rio=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');rio.unobserve(e.target);}}),{threshold:.18});
document.querySelectorAll('.reveal').forEach(r=>rio.observe(r));

/* count-up stats */
const cio=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){
  const el=e.target,to=+el.dataset.count;let n=0;const step=Math.max(1,to/40);
  const t=setInterval(()=>{n+=step;if(n>=to){n=to;clearInterval(t)}el.textContent=Math.floor(n);},28);
  cio.unobserve(el);}}),{threshold:.6});
document.querySelectorAll('[data-count]').forEach(el=>cio.observe(el));

/* scroll progress + nav bg + back-to-top + parallaxe + intro chromatique */
const nav=document.getElementById('nav'),btnTop=document.getElementById('top');
const heroSec=document.getElementById('hero');
const heroCue=heroSec&&heroSec.querySelector('.scrollcue');
const pars=[...document.querySelectorAll('[data-par]')];
const journey=document.getElementById('journey');
const jbarI=document.getElementById('jbar-i');
const jchips=journey?[...journey.querySelectorAll('[data-jc]')]:[];
let ticking=false;

/* PERF : on mesurait la position des numéros avec getBoundingClientRect() à CHAQUE
   frame -> layout synchrone forcé à chaque image (et lecture faussée, puisque le
   rect intègre la translation qu'on venait d'appliquer : boucle de rétroaction).
   On mesure donc la position de layout une fois, et on la recalcule au resize. */
let parCache=[];
function measurePars(){
  parCache=pars.map(el=>{let t=0,n=el;while(n){t+=n.offsetTop;n=n.offsetParent;}
    return {el,top:t,h:el.offsetHeight,f:(+el.dataset.par||.1)};});
}
measurePars();
addEventListener('resize',measurePars);
addEventListener('load',measurePars);   // les polices changent la hauteur des sections
function onScroll(){
  const h=document.documentElement, y=h.scrollTop;
  const p=y/(h.scrollHeight-h.clientHeight);
  prog.style.width=(p*100)+'%';
  nav.classList.toggle('scrolled',y>60);
  btnTop.classList.toggle('show',y>window.innerHeight);
  if(!still){
    // parallaxe hero : logo/soleil ont déjà une animation CSS (transform+opacity
    // ont priorité sur l'inline), on se limite au fondu du repère de scroll.
    if(y<window.innerHeight*1.2&&heroCue)heroCue.style.opacity=String(Math.max(0,1-y/300));
    // parallaxe des grands numéros d'events (positions en cache, zéro lecture de layout)
    const vh=window.innerHeight;
    parCache.forEach(p=>{const d=(p.top-y+p.h/2-vh/2)/vh;
      p.el.style.transform='translateY('+(d*90*p.f/.1*.14).toFixed(1)+'px)';});
    // intro chromatique : progression → jauge + chips actifs
    if(journey){const jt=journey.offsetTop, jh=journey.offsetHeight-vh;
      const lp=Math.min(1,Math.max(0,(y-jt)/(jh||1)));
      if(jbarI)jbarI.style.width=(lp*100)+'%';
      const active=Math.min(3,Math.floor(lp*4.001));
      jchips.forEach((c,i)=>c.classList.toggle('on',lp>0&&i<=active));
    }
  }
  ticking=false;
}
addEventListener('scroll',()=>{if(!ticking){ticking=true;requestAnimationFrame(onScroll);}},{passive:true});onScroll();
btnTop.onclick=()=>scrollTo({top:0,behavior:reduce?'auto':'smooth'});

/* countdown to next event — dérivé de EVENTS (build_landing.py) */
const EVENTS=__COUNTDOWN__;
function nextEvent(){const now=Date.now();return EVENTS.find(e=>new Date(e.date).getTime()>now)||EVENTS[EVENTS.length-1];}
function tick(){const e=nextEvent();let diff=new Date(e.date).getTime()-Date.now();if(diff<0)diff=0;
  const d=Math.floor(diff/864e5),h=Math.floor(diff/36e5)%24,m=Math.floor(diff/6e4)%60,s=Math.floor(diff/1e3)%60;
  const S=v=>String(v).padStart(2,'0');
  document.getElementById('cd-d').textContent=d;document.getElementById('cd-h').textContent=S(h);
  document.getElementById('cd-m').textContent=S(m);document.getElementById('cd-s').textContent=S(s);
  document.getElementById('cd-lbl').textContent='avant '+e.name;}
tick();setInterval(tick,1000);

/* add to calendar (.ics data uri) */
function pad(n){return String(n).padStart(2,'0');}
function icsDate(iso,h){const d=new Date(iso);return d.getUTCFullYear()+pad(d.getUTCMonth()+1)+pad(d.getUTCDate())+'T'+pad(d.getUTCHours())+pad(d.getUTCMinutes())+'00Z';}
function addCal(name,iso,hours){
  const end=new Date(new Date(iso).getTime()+hours*36e5).toISOString();
  const ics=['BEGIN:VCALENDAR','VERSION:2.0','BEGIN:VEVENT','SUMMARY:'+name+' — Dunamis HolyDays 2026',
    'DTSTART:'+icsDate(iso),'DTEND:'+icsDate(end),'DESCRIPTION:Dunamis HolyDays 2026 — Église Vases d\'Honneur Dakar',
    'END:VEVENT','END:VCALENDAR'].join('\n');
  const a=document.createElement('a');a.href='data:text/calendar;charset=utf-8,'+encodeURIComponent(ics);
  a.download=name.replace(/\s+/g,'-')+'.ics';a.click();}

/* share */
const shareURL=location.href.split('?')[0];
const shareTxt='🎉 Rejoins-moi à Dunamis HolyDays 2026 ! 4 événements cet été à Dakar. Un été de puissance ✝️';
const waShare=()=>open('https://wa.me/?text='+encodeURIComponent(shareTxt+' '+shareURL),'_blank');
document.getElementById('share-wa').onclick=waShare;
document.getElementById('reg-share').onclick=waShare;
document.getElementById('share-native').onclick=async()=>{
  if(navigator.share){try{await navigator.share({title:'Dunamis HolyDays 2026',text:shareTxt,url:shareURL});}catch(e){}}
  else{try{await navigator.clipboard.writeText(shareURL);document.getElementById('share-native').textContent='Lien copié ✓';}catch(e){}}
};
document.querySelectorAll('[data-cal]').forEach(b=>{const d=b.dataset.cal.split('|');
  b.onclick=()=>addCal(d[0],d[1],+d[2]);});

/* ---------- registration modal ---------- */
const reg=document.getElementById('reg');
let lastFocus=null;

/* sélecteur multi-activités : cases + bascule « Tout cocher / Tout décocher » */
const evBoxes=[...document.querySelectorAll('#f-events input[type=checkbox]')];
const allBtn=document.getElementById('f-all');
function syncAllBtn(){const every=evBoxes.length&&evBoxes.every(b=>b.checked);
  allBtn.textContent=every?'Tout décocher':'Tout cocher';}
allBtn.addEventListener('click',()=>{const every=evBoxes.every(b=>b.checked);
  evBoxes.forEach(b=>b.checked=!every);syncAllBtn();});
evBoxes.forEach(b=>b.addEventListener('change',syncAllBtn));
syncAllBtn();
function openReg(ev){lastFocus=document.activeElement;
  reg.classList.remove('sent');
  const m=document.getElementById('reg-msg');m.className='msg';m.textContent='';
  if(window.resetAcc)window.resetAcc(); // sinon « Inviter un ami » rouvre avec les accompagnants du précédent
  // même raison : on repart de cases vierges, puis on pré-coche l'activité d'où l'on vient
  evBoxes.forEach(b=>b.checked=false);
  if(ev){const b=evBoxes.find(x=>x.value===ev);if(b)b.checked=true;}
  syncAllBtn();
  reg.classList.add('open');document.body.style.overflow='hidden';
  setTimeout(()=>document.getElementById('f-nom').focus(),60);}
function closeReg(){reg.classList.remove('open');document.body.style.overflow='';
  if(lastFocus)try{lastFocus.focus();}catch(e){}}
document.querySelectorAll('[data-reg]').forEach(b=>b.addEventListener('click',e=>{e.preventDefault();openReg(b.dataset.reg);}));
document.getElementById('reg-close').onclick=closeReg;
document.getElementById('reg-cancel').onclick=closeReg;
document.getElementById('reg-done').onclick=closeReg;
reg.addEventListener('click',e=>{if(e.target===reg)closeReg();});
addEventListener('keydown',e=>{if(e.key==='Escape'&&reg.classList.contains('open'))closeReg();});

// La soumission du formulaire est gérée par le module Firebase (voir plus bas).

/* confetti + sun parallax (canvas) */
const cv=document.getElementById('fx'),ctx=cv.getContext('2d');let W,H,parts=[];
const COLORS=['#F7B500','#ED1B76','#EF5A28','#53A832','#1CA0E3','#8E3B9A','#ffffff'];
function resize(){W=cv.width=innerWidth;H=cv.height=innerHeight;}
resize();addEventListener('resize',resize);
function seed(n){for(let i=0;i<n;i++)parts.push({x:Math.random()*W,y:Math.random()*H,
  r:2+Math.random()*4,c:COLORS[i%COLORS.length],vy:.2+Math.random()*.6,vx:-.3+Math.random()*.6,
  a:Math.random()*Math.PI,va:-.04+Math.random()*.08,d:6+Math.random()*6});}
/* PERF : la boucle s'arrête quand l'onglet est masqué (elle tournait en continu)
   et redémarre au retour. Invisible : personne ne regarde un onglet caché. */
let fxRunning=false;
function fxLoop(){
  if(document.hidden){fxRunning=false;return;}
  ctx.clearRect(0,0,W,H);const sy=scrollY*.15;
  parts.forEach(p=>{p.y+=p.vy;p.x+=p.vx;p.a+=p.va;if(p.y>H+10){p.y=-10;p.x=Math.random()*W;}
    ctx.save();ctx.globalAlpha=.55;ctx.translate(p.x,(p.y+sy)%(H+20));ctx.rotate(p.a);
    ctx.fillStyle=p.c;ctx.fillRect(-p.d/2,-p.d/2,p.d,p.d*.6);ctx.restore();});
  requestAnimationFrame(fxLoop);
}
function fxStart(){if(!fxRunning&&!document.hidden&&!still){fxRunning=true;requestAnimationFrame(fxLoop);}}
if(!still){seed(70);fxStart();
  document.addEventListener('visibilitychange',fxStart);}

/* burst on CTA hover */
function burst(x,y){for(let i=0;i<16;i++){parts.push({x,y,r:2,c:COLORS[i%COLORS.length],
  vy:-2+Math.random()*4,vx:-2+Math.random()*4,a:0,va:.1,d:5+Math.random()*5});}
  if(parts.length>160)parts.splice(0,parts.length-160);}

/* spotlight ambiant qui suit le pointeur (indépendant du mode réduit).
   PERF : #spot est une couche plein écran en mix-blend-mode -> chaque écriture de
   --mx/--my la repeint entièrement. mousemove peut tirer >100 fois/s : on ne
   répercute donc la position qu'une fois par frame. Rendu identique. */
if(matchMedia('(hover:hover)').matches){
  let mx=0,my=0,spotQueued=false;
  addEventListener('mousemove',e=>{
    mx=e.clientX;my=e.clientY;
    if(spotQueued)return;
    spotQueued=true;
    requestAnimationFrame(()=>{spotQueued=false;
      rootEl.style.setProperty('--mx',mx+'px');
      rootEl.style.setProperty('--my',my+'px');});
  },{passive:true});
}

/* custom cursor + magnetic */
const cur=document.getElementById('cur'),curd=document.getElementById('curd');
if(matchMedia('(hover:hover)').matches&&!still){
  addEventListener('mousemove',e=>{cur.style.left=curd.style.left=e.clientX+'px';
    cur.style.top=curd.style.top=e.clientY+'px';});
  document.querySelectorAll('.magnetic,.btn,a.cta-nav,.dots a').forEach(el=>{
    el.addEventListener('mouseenter',e=>{curd.classList.add('big');
      const r=el.getBoundingClientRect();burst(r.left+r.width/2,r.top+r.height/2);});
    el.addEventListener('mouseleave',()=>curd.classList.remove('big'));
    el.addEventListener('mousemove',e=>{const r=el.getBoundingClientRect();
      el.style.transform='translate('+(e.clientX-r.left-r.width/2)*.25+'px,'+(e.clientY-r.top-r.height/2)*.35+'px)';});
    el.addEventListener('mouseleave',()=>el.style.transform='');
  });
}

/* tilt 3D : les .tilt-el s'inclinent selon le pointeur (dans un parent .tilt) */
if(matchMedia('(hover:hover)').matches&&!still){
  document.querySelectorAll('.tilt').forEach(zone=>{
    const cards=zone.querySelectorAll('.tilt-el');
    zone.addEventListener('mousemove',e=>{
      const r=zone.getBoundingClientRect();
      const px=(e.clientX-r.left)/r.width-.5, py=(e.clientY-r.top)/r.height-.5;
      cards.forEach(c=>{c.style.transform='rotateY('+(px*8).toFixed(2)+'deg) rotateX('+(-py*8).toFixed(2)+'deg)';});
    });
    zone.addEventListener('mouseleave',()=>cards.forEach(c=>c.style.transform=''));
  });
}

/* test hook: ?goto=<id> */
if(qs.get('goto')){const el=document.getElementById(qs.get('goto'));
  if(el){document.getElementById('pre').classList.add('done');
    el.scrollIntoView({behavior:'auto'});
    const t=THEMES[el.dataset.theme];if(t)bg.style.background=t;
    addEventListener('load',()=>el.scrollIntoView({behavior:'auto'}));}}
</script>
__FIREBASE__
</body>
</html>'''

# ---------------- WORLDS ----------------
TBC = "à confirmer"
# Sentinelle : c'est elle, et pas le texte affiché, qui déclenche la gratuité
# dans les données structurées (_event_ld).
GRATUIT = "Gratuit"

# Source unique des 4 événements, dans l'ordre chronologique (cf. l'assertion plus
# bas). Les infos pratiques (lieu / quartier / horaire / tarif) valent None tant
# qu'elles ne sont pas arrêtées : tout ce qui les affiche (tuile du monde, rail,
# ticker, puces #journey, timeline #programme, JSON-LD) en dérive, jamais de recopie.
# `cd` = libellé du compte à rebours du hero (« avant … »), avec son article.
# `court` = libellé abrégé de l'infobulle du rail, quand le nom complet est trop long.
EVENTS = [
    dict(id="wow", kicker="Projection & Pop-corn", name="Soirée Ciné", date="Samedi 15 Août 2026",
         iso="2026-08-15T17:00:00", dur=3, sig="var(--violet)", cd="la Soirée Ciné",
         lieu="Université du Sahel", quartier="Mermoz", horaire="17h00", tarif=GRATUIT,
         promise="Une projection événement, du pop-corn, de l'émotion et un message qui touche le cœur.",
         mood="Nuit étoilée, tapis rouge, projecteur, magie du grand écran.",
         cues=["🎬 Ciné", "🍿 Pop-corn", "✨ Émotion", "🌙 Nuit"]),
    dict(id="resho", kicker="Journée Business", name="ResHo Konnexion", court="ResHo", date="Samedi 22 Août 2026",
         iso="2026-08-22T09:00:00", dur=6, sig="var(--blue)", cd="ResHo Konnexion",
         lieu=None, quartier=None, horaire=None, tarif=None,
         promise="Networking chrétien, panels, pitchs et connexions d'affaires bénies.",
         mood="Réseau, ambition sanctifiée, échanges, opportunités, élégance sobre.",
         cues=["💼 Business", "🤝 Networking", "🎤 Panels", "🚀 Pitchs"]),
    dict(id="fit", kicker="Journée Sportive", name="Fit & Faith", date="Samedi 29 Août 2026",
         iso="2026-08-29T09:00:00", dur=6, sig="var(--green)", cd="Fit & Faith",
         lieu=None, quartier=None, horaire=None, tarif=GRATUIT,
         promise="Tournois, défis fitness, échauffement collectif — bouger son corps, fortifier sa foi.",
         mood="Énergie, sueur saine, dépassement de soi, corps & esprit alignés.",
         cues=["🏃 Sport", "💪 Fitness", "🏅 Tournois", "🤝 Équipe"]),
    dict(id="bbq", kicker="Gospel BBQ", name="BBQ Géant", date="Samedi 5 Septembre 2026",
         iso="2026-09-05T14:00:00", dur=6, sig="var(--orange)", cd="le BBQ Géant",
         lieu=None, quartier=None, horaire=None, tarif=None,
         promise="Grillades, concert gospel, stands, ambiance festive — annoncer la bonne nouvelle en fête.",
         mood="Feu, braises, fumée, partage, grande tablée sous les étoiles.",
         cues=["🔥 Grillades", "🎶 Gospel", "🍢 Stands", "🎉 Fête"]),
]

# Le compte à rebours du hero fait `EVENTS.find(e => e.date > now)` : il renvoie le
# premier élément futur du TABLEAU, pas le plus proche dans le temps. L'ordre des
# sections, la timeline et les numéros 01-04 supposent la même chose. Un garde-fou
# plutôt qu'un sort() silencieux : si les dates et l'ordre divergent, c'est un choix
# éditorial à trancher, pas quelque chose à corriger dans le dos de l'auteur.
assert [e["iso"] for e in EVENTS] == sorted(e["iso"] for e in EVENTS), \
    "EVENTS doit rester trié par date croissante (cf. nextEvent() côté page)"

# Filigrane 01-04 des sections : dérivé du rang, il ne peut donc pas mentir après
# une permutation.
for _i, _e in enumerate(EVENTS):
    _e["num"] = "%02d" % (_i + 1)

def lieu_txt(e):
    """« Université du Sahel, Mermoz » — ou « à confirmer »."""
    if not e["lieu"]:
        return TBC
    return e["lieu"] + (", " + e["quartier"] if e["quartier"] else "")

def confirme(e):
    """Badge doré « Infos confirmées » : le lieu et l'heure suffisent.

    Le tarif n'entre pas dans le calcul : c'est l'info qui se fige en dernier,
    l'attendre priverait du badge un événement dont la salle et l'horaire sont
    pourtant arrêtés.
    """
    return bool(e["lieu"] and e["horaire"])

def world_html(e):
    cues = "".join(f"<li>{c}</li>" for c in e["cues"])
    badge = ('<span class="real">Infos confirmées</span>' if confirme(e)
             else '<span class="todo">Infos à confirmer</span>')
    info_tile = (f'<div class="ptile">{badge}'
                 f'<div class="info" style="margin-top:10px">'
                 f'<b>📍 Lieu :</b> {html.escape(lieu_txt(e))}<br>'
                 f'<b>🕑 Horaire :</b> {html.escape(e["horaire"] or TBC)}<br>'
                 f'<b>🎟️ Tarif :</b> {html.escape(e["tarif"] or TBC)}</div></div>')
    # Les libellés passent par html.escape : « Fit & Faith » et « Projection &
    # Pop-corn » contiennent une esperluette. Dans un attribut, le navigateur la
    # redonne décodée à dataset.reg / dataset.cal — la valeur JS est intacte.
    name = html.escape(e["name"])
    return f'''
<section id="{e['id']}" class="world" data-theme="{e['id']}">
  <div class="wbg" aria-hidden="true" style="background-image:url('{EVENT_BG[e['id']]}')"></div>
  <div class="wnum" data-par="0.12">{e['num']}</div>
  <div class="inner tilt">
    <div>
      <div class="kicker reveal" style="color:var(--gold)">{html.escape(e['kicker'])}</div>
      <span class="date-badge reveal d1">📅 {e['date']}</span>
      <h2 class="reveal d1 gradient-text" style="--g2:#fff">{name}</h2>
      <p class="promise reveal d2">{e['promise']}</p>
      <p class="mood reveal d2">{e['mood']}</p>
      <ul class="cues reveal d3">{cues}</ul>
      <div class="btnrow reveal d3">
        <button class="btn solid magnetic" data-reg="{name}">🎟️ Réserver ma place</button>
        <button class="btn ghost magnetic" data-cal="{name}|{e['iso']}|{e['dur']}">＋ Ajouter au calendrier</button>
      </div>
    </div>
    <div class="panel glass reveal d2 tilt-el">
      {info_tile}
      <div class="ptile"><div class="k">Compte à rebours</div><div class="cd" data-mini="{e['iso']}">—</div></div>
    </div>
  </div>
</section>'''

worlds = "".join(world_html(e) for e in EVENTS)

# Les trois séquences d'événements du gabarit — rail latéral, ticker, puces
# #journey. Elles étaient écrites en dur : trois copies à réordonner à la main au
# moindre changement de calendrier, dont une (le ticker) en double exemplaire.
# Aucune n'est ordonnée par le JS : le rail apparie data-sec à l'id de section et
# les puces sont indexées en ordre DOM. C'est la lecture qui impose la
# chronologie — les puces s'allument de gauche à droite juste au-dessus des
# sections qu'elles annoncent.
rail = "\n  ".join(
    f'<a href="#{e["id"]}" data-l="{html.escape(e.get("court") or e["name"])}" data-sec="{e["id"]}"></a>'
    for e in EVENTS)

# 4 noms + la signature, la variante contour (.out) une position sur deux.
TICKER_ITEMS = [e["name"] for e in EVENTS] + ["Un été de puissance"]
ticker = "".join(
    '<span%s>%s</span>' % (' class="out"' if i % 2 else "", html.escape(t))
    for i, t in enumerate(TICKER_ITEMS))

# La couleur vient de `sig` : elle voyage avec l'événement, pas avec le rang.
jchips = "\n      ".join(
    f'<b style="--c:{e["sig"]}" data-jc="{i}">{html.escape(e["name"])}</b>'
    for i, e in enumerate(EVENTS))

eventlist = ", ".join(html.escape(e["name"]) for e in EVENTS)

# Timeline de la section #programme, dérivée de EVENTS. Elle répétait date, nom,
# surtitre, lieu, horaire et tarif en dur : quatrième copie à resynchroniser à
# chaque changement d'info pratique.
# « Samedi 5 Septembre 2026 » -> « Sam 5 sept. »
MOIS_COURT = {"septembre": "sept."}

def tl_date(d):
    jour, num, mois, _an = d.split()
    mois = mois.lower()
    return "%s %s %s" % (jour[:3], num, MOIS_COURT.get(mois, mois))

def timeline_html(i, e):
    # Apparition décalée par paires (d1, d1, d2, d2), comme avant la génération.
    delay = "d1" if i < 2 else "d2"
    if confirme(e):
        meta = "%s<br>%s" % (html.escape(lieu_txt(e)), html.escape(e["horaire"]))
        tarif = e["tarif"] or ("Tarif " + TBC)
    else:
        meta = '<span class="todo">Lieu &amp; heure à confirmer</span>'
        # Le tarif peut être arrêté avant le lieu (Fit & Faith est gratuit) :
        # on ne l'annonce alors que s'il est connu.
        tarif = e["tarif"]
    if tarif:
        meta += " · " + html.escape(tarif)
    return (f'<div class="tl reveal {delay}" style="border-left-color:{e["sig"]}">'
            f'<div class="d">{tl_date(e["date"])}</div>'
            f'<div class="n">{html.escape(e["name"])}<small>{html.escape(e["kicker"])}</small></div>'
            f'<div class="meta">{meta}</div></div>')

timeline = "".join(timeline_html(i, e) for i, e in enumerate(EVENTS))

# Cases à cocher du formulaire, dérivées de EVENTS (noms/dates/couleurs jamais dupliqués).
# « Samedi 15 Août 2026 » -> « 15 août »
def short_date(d):
    return " ".join(d.split()[1:3]).lower()

def event_pick_html(e):
    name = html.escape(e["name"])
    return (f'<label class="ev" style="--c:{e["sig"]}">'
            f'<input type="checkbox" value="{name}">'
            f'<span><b>{name}</b><small>{short_date(e["date"])}</small></span></label>')

eventpick = "".join(event_pick_html(e) for e in EVENTS)
# Liste blanche partagée avec la validation JS + les règles Firestore.
EVENT_NAMES = [e["name"] for e in EVENTS]
with open(os.path.join(ROOT, "fonts.css")) as f:
    FONTS = f.read()
# fonts.css (généré par fetch_fonts.py) référence assets/fonts/*.woff2 en relatif :
# on y injecte le ?v=<hash> pour rendre ces URLs cachables en immutable.
FONTS = re.sub(r"url\(assets/fonts/([^)?]+)\)",
               lambda m: "url(%s)" % asset("fonts/" + m.group(1)), FONTS)

# Le hero attend Montserrat 900 (titre) et Caveat (accroche) : on les précharge pour
# éviter que le texte ne bascule de la police de repli à la vraie (font-display:swap).
# Les autres graisses arrivent en parallèle sans bloquer.
PRELOADS = "\n".join(
    '<link rel="preload" as="font" type="font/woff2" href="%s" crossorigin>' % asset("fonts/" + f)
    for f in ("Montserrat-900.woff2", "Caveat-700.woff2")
) + '\n<link rel="preload" as="image" href="%s">' % LOGO

# Module Firebase : init + écriture de l'inscription dans Firestore (+ App Check
# et Analytics optionnels). SDK Web modulaire chargé depuis le CDN gstatic.
FIREBASE_MODULE = r'''<script type="module">
import { initializeApp } from "https://www.gstatic.com/firebasejs/__VER__/firebase-app.js";
import { getFirestore, collection, addDoc, serverTimestamp } from "https://www.gstatic.com/firebasejs/__VER__/firebase-firestore.js";

const CFG = __CFG__;
const APPCHECK_KEY = "__APPCHECK__";
const app = initializeApp(CFG);

// App Check (anti-spam) — activé seulement si une clé reCAPTCHA v3 est fournie.
if (APPCHECK_KEY) {
  try {
    const { initializeAppCheck, ReCaptchaV3Provider } =
      await import("https://www.gstatic.com/firebasejs/__VER__/firebase-app-check.js");
    initializeAppCheck(app, { provider: new ReCaptchaV3Provider(APPCHECK_KEY), isTokenAutoRefreshEnabled: true });
  } catch (e) { console.warn("App Check non initialisé", e); }
}
// Analytics (facultatif).
try {
  if (CFG.measurementId) {
    const { getAnalytics } = await import("https://www.gstatic.com/firebasejs/__VER__/firebase-analytics.js");
    getAnalytics(app);
  }
} catch (e) {}

const db = getFirestore(app);
const EVENTS = __EVENT_NAMES__;   // liste blanche, dérivée de EVENTS (build_landing.py)
const form = document.getElementById('reg-form');
const msg = document.getElementById('reg-msg');
const submitBtn = document.getElementById('reg-submit');
const regEl = document.getElementById('reg');

// ---- accompagnants (le contact peut inscrire les personnes qui viennent avec lui) ----
// Zéro ligne = « je viens seul(e) » : c'est l'état par défaut, aucun clic requis.
const MAX_ACC = 12;
const accList = document.getElementById('acc-list');
const accAdd = document.getElementById('acc-add');
const accTotal = document.getElementById('acc-total');

function syncAcc() {
  const n = accList.children.length;
  const atCap = n >= MAX_ACC;
  accAdd.hidden = atCap;
  accTotal.hidden = n === 0;
  // Au plafond, on justifie la disparition du bouton d'ajout plutôt que de la laisser inexpliquée.
  accTotal.textContent = atCap
    ? 'Vous serez ' + (n + 1) + ' au total · pour un groupe plus grand, écris-nous directement.'
    : 'Vous serez ' + (n + 1) + ' au total';
}

function addAccRow() {
  if (accList.children.length >= MAX_ACC) return;
  const row = document.createElement('div');
  row.className = 'acc-row';
  const input = document.createElement('input');
  input.type = 'text';
  input.maxLength = 80;
  input.placeholder = 'Nom de la personne';
  input.setAttribute('aria-label', 'Nom de la personne qui vous accompagne');
  // Entrée = personne suivante, pas envoi du formulaire : on saisit une liste de noms.
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') { e.preventDefault(); if (input.value.trim()) addAccRow(); }
  });
  const rm = document.createElement('button');
  rm.type = 'button';
  rm.className = 'rm';
  rm.textContent = '×';
  rm.setAttribute('aria-label', 'Retirer cette personne');
  rm.addEventListener('click', () => {
    row.remove();
    syncAcc();               // ré-affiche le bouton d'ajout avant de lui donner le focus
    accAdd.focus();          // sinon le focus retombe sur <body>
  });
  row.append(input, rm);
  accList.append(row);
  input.focus();
  syncAcc();
}

accAdd.addEventListener('click', addAccRow);
// openReg() appelle ce hook pour repartir d'une liste vide (cf. « Inviter un ami »).
window.resetAcc = () => { accList.innerHTML = ''; syncAcc(); };
syncAcc();

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  msg.className = 'msg';
  const nom = document.getElementById('f-nom').value.trim();
  const telephone = document.getElementById('f-tel').value.trim();
  // Set() : une même activité ne peut compter qu'une fois (les règles refusent les doublons).
  const events = [...new Set([...document.querySelectorAll('#f-events input:checked')].map(i => i.value))];
  const message = document.getElementById('f-msg').value.trim();
  const consent = document.getElementById('f-consent').checked;
  // Une ligne laissée vide est un clic accidentel sur « + », pas une faute : on l'ignore.
  const accompagnants = [...accList.querySelectorAll('input')]
    .map(i => i.value.trim())
    .filter(Boolean)
    .slice(0, MAX_ACC)
    .map(n => n.slice(0, 80));
  const digits = (telephone.match(/\d/g) || []).length;
  const fail = (t) => { msg.className = 'msg err'; msg.textContent = t; };
  if (nom.length < 2) return fail("Merci d'indiquer ton nom.");
  if (digits < 7) return fail("Numéro de téléphone invalide.");
  if (!events.length) return fail("Choisis au moins une activité.");
  if (!events.every(e => EVENTS.includes(e))) return fail("Activité invalide.");
  if (!consent) return fail("Merci d'accepter d'être recontacté(e).");
  submitBtn.disabled = true; submitBtn.textContent = 'Envoi…';
  try {
    await addDoc(collection(db, 'registrations'), {
      nom: nom.slice(0, 80),
      telephone: telephone.slice(0, 30),
      events,
      message: message.slice(0, 500),
      accompagnants,
      consent: true,
      createdAt: serverTimestamp()
    });
    regEl.classList.add('sent');
  } catch (err) {
    console.error(err);
    fail("Envoi impossible. Réessaie dans un instant.");
  } finally {
    submitBtn.disabled = false; submitBtn.textContent = 'Envoyer';
  }
});
</script>'''
firebase_module = (FIREBASE_MODULE
                   .replace("__EVENT_NAMES__", json.dumps(EVENT_NAMES, ensure_ascii=False))
                   .replace("__VER__", FIREBASE_SDK)
                   .replace("__CFG__", json.dumps(FIREBASE_CONFIG))
                   .replace("__APPCHECK__", APPCHECK_SITE_KEY))

# ---- Données structurées (JSON-LD) ------------------------------------------
# Dérivées de EVENTS : les dates ne sont jamais ressaisies. Permet à Google
# d'afficher les 4 rendez-vous en résultat enrichi « Événements ».
# Le Sénégal est à UTC+0 toute l'année (pas d'heure d'été).
TZ = "+00:00"

# Lieu : dérivé du champ `lieu` de EVENTS, comme la page elle-même. Tant qu'une
# salle n'est pas arrêtée on ne déclare que la ville — inventer un lieu rendrait
# les données structurées fausses.
_DAKAR_ADDR = {"@type": "PostalAddress", "addressLocality": "Dakar", "addressCountry": "SN"}
CITY_ONLY = {"@type": "Place", "name": "Dakar, Sénégal", "address": _DAKAR_ADDR}

def _venue_ld(e):
    if not e["lieu"]:
        return CITY_ONLY
    addr = dict(_DAKAR_ADDR)
    if e["quartier"]:
        addr["streetAddress"] = e["quartier"]
    return {"@type": "Place", "name": e["lieu"], "address": addr}

ORG_ID = SITE_URL + "/#organization"

def _event_ld(e):
    start = datetime.fromisoformat(e["iso"])
    end = start + timedelta(hours=e["dur"])
    ld = {
        "@type": "Event",
        "@id": "%s/#event-%s" % (SITE_URL, e["id"]),
        "name": "%s — Dunamis HolyDays 2026" % e["name"],
        "description": e["promise"],
        "startDate": start.isoformat() + TZ,
        "endDate": end.isoformat() + TZ,
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": _venue_ld(e),
        "image": OG_IMAGE,
        "url": SITE_URL + "/",
        "inLanguage": "fr-FR",
        "organizer": {"@id": ORG_ID},
    }
    # On ne déclare un prix que là où il est arrêté. tarif=None (« à confirmer »)
    # n'émet ni offers ni isAccessibleForFree : « pas encore fixé » n'est pas
    # « gratuit », et l'affirmer serait faux.
    if e["tarif"] == GRATUIT:
        ld["isAccessibleForFree"] = True
        ld["offers"] = {"@type": "Offer", "price": "0", "priceCurrency": "XOF",
                        "url": SITE_URL + "/", "availability": "https://schema.org/InStock"}
    return ld

JSONLD = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "Organization", "@id": ORG_ID,
         "name": "Église Vases d'Honneur Dakar", "url": CHURCH_URL,
         # URL versionnée : /assets/** est servi en immutable, une URL nue y
         # resterait figée dans les caches après un changement de logo.
         "logo": "%s/%s" % (SITE_URL, LOGO)},
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/",
         "name": "Dunamis HolyDays 2026", "inLanguage": "fr-FR",
         "publisher": {"@id": ORG_ID}},
    ] + [_event_ld(e) for e in EVENTS],
}
jsonld_tag = ('<script type="application/ld+json">%s</script>'
              % json.dumps(JSONLD, ensure_ascii=False, separators=(",", ":")))

out = (HTML
       .replace("__WORLDS__", worlds)
       .replace("__RAIL__", rail)
       .replace("__TICKER__", ticker)
       .replace("__JCHIPS__", jchips)
       .replace("__EVENTLIST__", eventlist)
       .replace("__TIMELINE__", timeline)
       .replace("__COUNTDOWN__", json.dumps(
           [{"name": e["cd"], "date": e["iso"]} for e in EVENTS], ensure_ascii=False))
       .replace("__EVENTPICK__", eventpick)
       .replace("__FONTS__", FONTS)
       .replace("__PRELOADS__", PRELOADS)
       .replace("__LOGO__", LOGO)
       .replace("__FAVICON__", FAVICON)
       .replace("__JSONLD__", jsonld_tag)
       .replace("__OGIMG__", OG_IMAGE)
       .replace("__OGALT__", OG_ALT)
       .replace("__SITE__", SITE_URL)
       .replace("__FIREBASE__", firebase_module)
       .replace("__CONTACT__", CONTACT_LINE))

# per-world mini countdown script
mini = '''<script>
document.querySelectorAll('[data-mini]').forEach(el=>{
  function u(){let diff=new Date(el.dataset.mini).getTime()-Date.now();
    if(diff<=0){el.textContent='C\\'est le grand jour ! 🎉';return;}
    const d=Math.floor(diff/864e5),h=Math.floor(diff/36e5)%24,m=Math.floor(diff/6e4)%60;
    el.textContent='⏳ J-'+d+' · '+h+'h '+m+'min';}
  u();setInterval(u,60000);});
</script>'''
out = out.replace("</body>", mini + "\n</body>")

# index.html à la racine (import Open Design) + dans dist/ (Firebase Hosting)
os.makedirs(DIST, exist_ok=True)
for target in (os.path.join(ROOT, "index.html"), os.path.join(DIST, "index.html")):
    with open(target, "w") as f:
        f.write(out)

# Les assets doivent être servis à côté du HTML déployé : on recopie Landing/assets/
# dans dist/assets/ (la racine, elle, a déjà assets/ à côté de son index.html).
# src_bg/ = sources de production des filigranes, inutiles en ligne -> exclues.
dist_assets = os.path.join(DIST, "assets")
if os.path.isdir(dist_assets):
    shutil.rmtree(dist_assets)
shutil.copytree(ASSETS, dist_assets, ignore=shutil.ignore_patterns("src_bg", "*.bak", "logo_src.png"))

# robots.txt + sitemap.xml (dist/ uniquement : ils n'ont de sens qu'en ligne).
# /admin est une console privée (liste des inscrits) : elle n'a rien à faire dans
# l'index Google. cleanUrls sert admin.html sur /admin -> on exclut les deux.
robots = """User-agent: *
Allow: /
Disallow: /admin
Disallow: /admin.html

Sitemap: %s/sitemap.xml
""" % SITE_URL

sitemap = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>%s/</loc>
    <lastmod>%s</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
""" % (SITE_URL, datetime.now().strftime("%Y-%m-%d"))

for fname, body in (("robots.txt", robots), ("sitemap.xml", sitemap)):
    with open(os.path.join(DIST, fname), "w") as f:
        f.write(body)

copied = sum(os.path.getsize(os.path.join(dp, f))
             for dp, _, fs in os.walk(dist_assets) for f in fs)
print("Wrote index.html ·", round(len(out) / 1024), "KB"
      " · assets", round(copied / 1024), "KB · SITE_URL =", SITE_URL)
