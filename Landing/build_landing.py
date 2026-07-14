# -*- coding: utf-8 -*-
"""Génère la landing page immersive Dunamis HolyDays 2026 (Voyage Chromatique).
Auto-contenu : le logo est embarqué en data URI -> un seul index.html portable
(fonctionne sur disque ET comme artifact Open Design unique)."""
import base64, json, os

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
# Clé de site reCAPTCHA v3 pour App Check (anti-spam). Vide = App Check désactivé
# (le formulaire fonctionne quand même). Voir DEPLOY.md pour l'activer.
APPCHECK_SITE_KEY = os.environ.get("APPCHECK_SITE_KEY", "")

# Réseaux sociaux + contact (remplacer '#'/valeurs par les vrais liens).
SOCIALS = {
    "Instagram": "#",
    "Facebook":  "#",
    "YouTube":   "#",
    "TikTok":    "#",
}
CONTACT_LINE = "Organisé par l'Église Vases d'Honneur Dakar · Août 2026"

with open(os.path.join(ROOT, "assets", "logo.png"), "rb") as f:
    LOGO = "data:image/png;base64," + base64.b64encode(f.read()).decode()

HTML = r'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Dunamis HolyDays 2026 — Un été de puissance</title>
<meta name="description" content="Dunamis HolyDays 2026 : 4 rendez-vous en août à Dakar. Soirée de Wow, Fit & Faith, ResHo Konnexion, BBQ Géant. Organisé par l'Église Vases d'Honneur Dakar.">
<link rel="canonical" href="__SITE__/">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%E2%9C%9D%EF%B8%8F%3C/text%3E%3C/svg%3E">
<!-- Open Graph / partage réseaux sociaux (WhatsApp, Facebook…) -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Dunamis HolyDays 2026">
<meta property="og:title" content="Dunamis HolyDays 2026 — Un été de puissance">
<meta property="og:description" content="4 rendez-vous en août à Dakar : Soirée de Wow, Fit & Faith, ResHo Konnexion, BBQ Géant. Église Vases d'Honneur Dakar.">
<meta property="og:url" content="__SITE__/">
<meta property="og:image" content="__SITE__/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Dunamis HolyDays 2026 — Un été de puissance">
<meta name="twitter:description" content="4 rendez-vous en août à Dakar. Un été de puissance ✝️">
<meta name="twitter:image" content="__SITE__/og.png">
<meta name="theme-color" content="#0C2C7C">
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
}
.logoimg{background:var(--logo) center/contain no-repeat}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:var(--fb);color:#fff;background:var(--navy-deep);overflow-x:hidden;
  -webkit-font-smoothing:antialiased;line-height:1.5}
img{max-width:100%;display:block}
a{color:inherit;text-decoration:none}
::selection{background:var(--gold);color:var(--ink)}

/* ---------- fixed layers ---------- */
#bg{position:fixed;inset:0;z-index:-3;
  background:radial-gradient(120% 100% at 50% 0%,#14329a 0%,var(--navy) 48%,var(--navy-deep) 100%);
  transition:background 1.1s cubic-bezier(.6,0,.2,1)}
#grain{position:fixed;inset:0;z-index:-2;opacity:.05;pointer-events:none;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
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
nav .brand .logoimg{width:36px;height:34px}
nav .dots{display:flex;gap:14px;align-items:center}
nav .dots a{width:11px;height:11px;border-radius:50%;background:rgba(255,255,255,.32);
  transition:transform .3s,background .3s;position:relative}
nav .dots a.active{transform:scale(1.5)}
nav .dots a::after{content:attr(data-l);position:absolute;top:18px;left:50%;transform:translateX(-50%);
  font-family:var(--fb);font-size:10px;white-space:nowrap;opacity:0;transition:opacity .3s;
  text-transform:uppercase;letter-spacing:.08em}
nav .dots a:hover::after{opacity:.9}
nav .cta-nav{font-family:var(--fh);font-weight:800;font-size:13px;background:var(--gold);color:var(--ink);
  padding:9px 18px;border-radius:40px;transition:transform .25s}
@media(max-width:720px){nav .dots{display:none}}

/* ---------- sections ---------- */
section{position:relative;min-height:100vh;display:flex;flex-direction:column;justify-content:center;
  padding:12vh clamp(20px,6vw,110px);overflow:hidden}
.kicker{font-family:var(--fh);font-weight:800;text-transform:uppercase;letter-spacing:.28em;
  font-size:13px;opacity:.9;margin-bottom:18px}
h1,h2{font-family:var(--fh);font-weight:900;line-height:.98;letter-spacing:-.02em}
.reveal{opacity:0;transform:translateY(40px);transition:opacity .9s cubic-bezier(.2,.7,.2,1),transform .9s cubic-bezier(.2,.7,.2,1)}
.reveal.in{opacity:1;transform:none}
.reveal.d1{transition-delay:.12s}.reveal.d2{transition-delay:.24s}.reveal.d3{transition-delay:.36s}.reveal.d4{transition-delay:.48s}

/* ---------- preloader ---------- */
#pre{position:fixed;inset:0;z-index:100;background:var(--navy-deep);display:flex;
  flex-direction:column;align-items:center;justify-content:center;gap:24px;transition:opacity .8s,visibility .8s}
#pre.done{opacity:0;visibility:hidden}
#pre .logoimg{width:min(60vw,320px);aspect-ratio:1063/1009;animation:floaty 3s ease-in-out infinite}
#pre .load{width:180px;height:4px;background:rgba(255,255,255,.15);border-radius:4px;overflow:hidden}
#pre .load i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--gold),var(--rose));
  animation:fill 1.8s ease forwards}
#pre .t{font-family:var(--fs);font-size:30px;color:var(--gold)}
@keyframes fill{to{width:100%}}
@keyframes floaty{50%{transform:translateY(-14px)}}

/* ---------- hero ---------- */
#hero{align-items:center;text-align:center}
#hero .logo{width:min(78vw,560px);aspect-ratio:1063/1009;filter:drop-shadow(0 20px 50px rgba(0,0,0,.45));
  animation:floaty 6s ease-in-out infinite}
#hero .sun{position:absolute;top:8%;left:50%;transform:translateX(-50%);width:min(90vw,720px);
  height:min(90vw,720px);border-radius:50%;z-index:-1;
  background:radial-gradient(circle,rgba(247,181,0,.28),transparent 62%);animation:pulse 7s ease-in-out infinite}
@keyframes pulse{50%{transform:translateX(-50%) scale(1.12);opacity:.7}}
#hero .tag{font-family:var(--fs);font-size:clamp(30px,6vw,58px);color:var(--gold);margin-top:6px;line-height:1}
#hero .sub{max-width:640px;margin:22px auto 0;font-size:clamp(15px,2vw,19px);opacity:.9}
.scrollcue{position:absolute;bottom:26px;left:50%;transform:translateX(-50%);display:flex;
  flex-direction:column;align-items:center;gap:8px;font-size:11px;letter-spacing:.2em;text-transform:uppercase;opacity:.75}
.scrollcue .m{width:22px;height:36px;border:2px solid rgba(255,255,255,.6);border-radius:14px;position:relative}
.scrollcue .m::after{content:"";position:absolute;top:7px;left:50%;transform:translateX(-50%);
  width:4px;height:8px;border-radius:3px;background:#fff;animation:wheel 1.6s ease infinite}
@keyframes wheel{0%{opacity:0;transform:translate(-50%,0)}30%{opacity:1}100%{opacity:0;transform:translate(-50%,14px)}}

/* countdown */
.count{display:flex;gap:14px;justify-content:center;margin-top:30px}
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

/* ---------- event worlds ---------- */
.world{justify-content:center}
.world .wnum{font-family:var(--fh);font-weight:900;font-size:clamp(90px,20vw,240px);
  position:absolute;top:-4%;right:2%;opacity:.09;line-height:1;z-index:0;pointer-events:none}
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
.world .panel{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2);border-radius:24px;
  padding:26px;backdrop-filter:blur(8px)}
.world .panel .info{font-size:14px;line-height:1.9}
.world .panel .info b{font-family:var(--fh)}
.world .real{display:inline-block;font-size:12px;background:var(--gold);color:var(--ink);font-weight:800;
  padding:4px 10px;border-radius:20px;margin-bottom:12px;font-family:var(--fh)}
.world .todo{display:inline-block;font-size:11px;background:rgba(255,255,255,.16);border:1px dashed rgba(255,255,255,.5);
  padding:3px 9px;border-radius:20px;letter-spacing:.04em}
.btnrow{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.btn{font-family:var(--fh);font-weight:800;font-size:14px;padding:13px 24px;border-radius:44px;
  cursor:pointer;border:none;transition:transform .25s,box-shadow .25s;display:inline-flex;align-items:center;gap:8px}
.btn.solid{background:#fff;color:var(--ink)}
.btn.solid:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(0,0,0,.3)}
.btn.ghost{background:transparent;border:2px solid rgba(255,255,255,.6);color:#fff}
.btn.ghost:hover{background:rgba(255,255,255,.14)}
.mini-count{margin-top:18px;font-size:13px;opacity:.9;font-family:var(--fh);font-weight:700;letter-spacing:.03em}
@media(max-width:820px){.world .inner{grid-template-columns:1fr;gap:26px}.world .wnum{font-size:120px;opacity:.08}}

/* ---------- programme ---------- */
#programme h2{font-size:clamp(34px,6vw,64px);margin-bottom:36px}
.timeline{display:grid;gap:14px;max-width:900px}
.tl{display:grid;grid-template-columns:120px 1fr auto;gap:18px;align-items:center;
  background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);border-left-width:5px;
  border-radius:16px;padding:16px 22px}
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
footer .logoimg{width:190px;aspect-ratio:1063/1009;margin:0 auto 20px}
footer .bless{font-family:var(--fs);font-size:34px;color:var(--gold);margin-bottom:14px}
footer .soc{display:flex;gap:20px;justify-content:center;margin:20px 0;opacity:.85}
footer .soc a{font-size:13px;letter-spacing:.06em;text-transform:uppercase}
footer small{opacity:.6;font-size:12px}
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
#reg textarea{resize:vertical;min-height:66px}
#reg .consent{display:flex;gap:10px;align-items:flex-start;margin-top:16px;font-size:12.5px;opacity:.9}
#reg .consent input{width:18px;height:18px;flex:0 0 auto;margin-top:1px}
#reg .cf-turnstile{margin-top:16px}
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
  .reveal{opacity:1;transform:none}
}
/* deterministic capture mode */
.flat *{animation:none!important;transition:none!important}
.flat #pre{display:none!important}
.flat .reveal{opacity:1!important;transform:none!important}
</style>
</head>
<body>
<div id="bg"></div><div id="grain"></div><canvas id="fx"></canvas>
<div id="progress"></div>
<div id="cur"></div><div id="curd"></div>

<!-- preloader -->
<div id="pre">
  <div class="logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <div class="load"><i></i></div>
  <div class="t">Un été de puissance…</div>
</div>

<!-- nav -->
<nav id="nav">
  <a class="brand" href="#hero"><span class="logoimg" aria-hidden="true"></span>Dunamis HolyDays</a>
  <div class="dots">
    <a href="#hero" data-l="Accueil" data-sec="hero" class="active"></a>
    <a href="#wow" data-l="Soirée de Wow" data-sec="wow"></a>
    <a href="#fit" data-l="Fit & Faith" data-sec="fit"></a>
    <a href="#resho" data-l="ResHo" data-sec="resho"></a>
    <a href="#bbq" data-l="BBQ Géant" data-sec="bbq"></a>
    <a href="#programme" data-l="Programme" data-sec="programme"></a>
  </div>
  <a class="cta-nav magnetic" href="#invite" data-reg="">Je participe</a>
</nav>

<!-- hero -->
<section id="hero" data-theme="hero">
  <div class="sun"></div>
  <div class="logo logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <div class="tag">Un été de puissance. Une famille en fête.</div>
  <p class="sub">Quatre rendez-vous en août à Dakar pour s'amuser ensemble, rassembler le corps de Christ et vivre la bonne nouvelle dans la joie.</p>
  <div class="count" id="countdown" aria-live="polite">
    <div class="c"><b id="cd-d">--</b><span>jours</span></div>
    <div class="c"><b id="cd-h">--</b><span>heures</span></div>
    <div class="c"><b id="cd-m">--</b><span>min</span></div>
    <div class="c"><b id="cd-s">--</b><span>sec</span></div>
  </div>
  <div class="count-lbl" id="cd-lbl">avant le prochain événement</div>
  <div class="scrollcue"><div class="m"></div><span>Défilez pour explorer</span></div>
</section>

<!-- manifesto -->
<section id="manifesto" data-theme="navy">
  <div class="kicker reveal">Le concept</div>
  <h2 class="reveal d1">4 rendez-vous.<br>1 été. <span class="em">Le corps de Christ en fête.</span></h2>
  <div class="stats">
    <div class="s reveal d1"><b data-count="4">0</b><span>événements en août</span></div>
    <div class="s reveal d2"><b data-count="500">0</b><span>personnes attendues</span></div>
    <div class="s reveal d3"><b data-count="1">0</b><span>mois de fête</span></div>
    <div class="s reveal d4"><b data-count="12">0</b><span>tribus mobilisées</span></div>
  </div>
  <div class="pillars">
    <div class="p reveal d1"><h3>Joie</h3><p>La fête comme langage : couleurs, énergie, sourires.</p></div>
    <div class="p reveal d2"><h3>Communion</h3><p>Rassembler le corps de Christ, toutes tribus confondues.</p></div>
    <div class="p reveal d3"><h3>Mission</h3><p>Chaque événement, une porte ouverte pour évangéliser.</p></div>
    <div class="p reveal d4"><h3>Excellence</h3><p>Servir Dieu avec soin et une qualité irréprochable.</p></div>
  </div>
</section>

<!-- WORLDS injected here -->
__WORLDS__

<!-- programme -->
<section id="programme" data-theme="navy">
  <div class="kicker reveal">Le cahier de charge</div>
  <h2 class="reveal d1">Programme & infos pratiques</h2>
  <div class="timeline">
    <div class="tl reveal d1" style="border-left-color:var(--violet)">
      <div class="d">Sam 8 août</div><div class="n">Soirée de Wow<small>Soirée ciné</small></div>
      <div class="meta"><span class="todo">Lieu &amp; heure à confirmer</span></div></div>
    <div class="tl reveal d1" style="border-left-color:var(--green)">
      <div class="d">Sam 15 août</div><div class="n">Fit &amp; Faith<small>Journée sportive</small></div>
      <div class="meta"><span class="todo">Lieu &amp; heure à confirmer</span></div></div>
    <div class="tl reveal d2" style="border-left-color:var(--blue)">
      <div class="d">Sam 22 août</div><div class="n">ResHo Konnexion<small>Journée business</small></div>
      <div class="meta"><span class="todo">Lieu &amp; heure à confirmer</span></div></div>
    <div class="tl reveal d2" style="border-left-color:var(--orange)">
      <div class="d">Sam 29 août</div><div class="n">BBQ Géant<small>Gospel BBQ</small></div>
      <div class="meta">Centre Culturel Blaise Senghor<br>14h–20h · Ticket 2 000 F · T-shirt 5 000 F</div></div>
  </div>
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

<!-- footer -->
<footer data-theme="navy">
  <div class="logoimg" role="img" aria-label="Dunamis HolyDays 2026"></div>
  <div class="bless">Que Dieu nous bénisse !</div>
  <div class="soc">__SOCIALS__</div>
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
      <div class="sub2">Laisse tes coordonnées : on te tient au courant des infos pratiques (lieu, horaire) de l'événement choisi.</div>
      <form id="reg-form" novalidate>
        <label for="f-nom">Nom &amp; prénom</label>
        <input id="f-nom" name="nom" type="text" autocomplete="name" maxlength="80" required placeholder="Ton nom">
        <label for="f-tel">Téléphone (WhatsApp de préférence)</label>
        <input id="f-tel" name="telephone" type="tel" autocomplete="tel" maxlength="30" required placeholder="+221 …">
        <label for="f-event">Quel événement ?</label>
        <select id="f-event" name="event" required>
          <option value="">— Choisis —</option>
          <option value="Soirée de Wow">Soirée de Wow · 8 août</option>
          <option value="Fit & Faith">Fit &amp; Faith · 15 août</option>
          <option value="ResHo Konnexion">ResHo Konnexion · 22 août</option>
          <option value="BBQ Géant">BBQ Géant · 29 août</option>
          <option value="Tous les événements">Tous les événements</option>
          <option value="Je ne sais pas encore">Je ne sais pas encore</option>
        </select>
        <label for="f-msg">Un mot (facultatif)</label>
        <textarea id="f-msg" name="message" maxlength="500" placeholder="Combien de personnes, une question…"></textarea>
        <label class="consent"><input id="f-consent" type="checkbox" required>
          <span>J'accepte d'être recontacté(e) par l'Église Vases d'Honneur au sujet de cet événement. Mes coordonnées ne servent qu'à l'organisation.</span></label>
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
const bg=document.getElementById('bg'), prog=document.getElementById('progress');
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const qs=new URLSearchParams(location.search);
const flat=!!qs.get('flat');const still=reduce||flat;
if(flat)document.documentElement.classList.add('flat');

/* preloader */
window.addEventListener('load',()=>{ if(qs.get('nopreload'))return;
  setTimeout(()=>document.getElementById('pre').classList.add('done'),1700); });
if(qs.get('nopreload'))document.getElementById('pre').classList.add('done');

/* active-section theme morph + nav */
const secs=[...document.querySelectorAll('[data-theme]')];
const io=new IntersectionObserver(es=>{es.forEach(e=>{ if(e.isIntersecting){
  const t=e.target.dataset.theme; bg.style.background=THEMES[t]||THEMES.navy;
  const a=ACCENT[t]||ACCENT.navy; prog.style.background='linear-gradient(90deg,'+a[0]+','+a[1]+')';
  const id=e.target.id;
  document.querySelectorAll('nav .dots a').forEach(d=>d.classList.toggle('active',d.dataset.sec===id));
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

/* scroll progress + nav bg + back-to-top */
const nav=document.getElementById('nav'),btnTop=document.getElementById('top');
function onScroll(){const h=document.documentElement;const p=h.scrollTop/(h.scrollHeight-h.clientHeight);
  prog.style.width=(p*100)+'%';nav.classList.toggle('scrolled',h.scrollTop>60);
  btnTop.classList.toggle('show',h.scrollTop>window.innerHeight);}
addEventListener('scroll',onScroll,{passive:true});onScroll();
btnTop.onclick=()=>scrollTo({top:0,behavior:reduce?'auto':'smooth'});

/* countdown to next event */
const EVENTS=[
  {name:'la Soirée de Wow',date:'2026-08-08T19:00:00'},
  {name:'Fit & Faith',date:'2026-08-15T09:00:00'},
  {name:'ResHo Konnexion',date:'2026-08-22T09:00:00'},
  {name:'le BBQ Géant',date:'2026-08-29T14:00:00'}
];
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
const shareTxt='🎉 Rejoins-moi à Dunamis HolyDays 2026 ! 4 événements en août à Dakar. Un été de puissance ✝️';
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
function openReg(ev){lastFocus=document.activeElement;
  reg.classList.remove('sent');
  const m=document.getElementById('reg-msg');m.className='msg';m.textContent='';
  if(ev){const sel=document.getElementById('f-event');
    if([...sel.options].some(o=>o.value===ev))sel.value=ev;}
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
if(!still){seed(70);
  (function loop(){ctx.clearRect(0,0,W,H);const sy=scrollY*.15;
    parts.forEach(p=>{p.y+=p.vy;p.x+=p.vx;p.a+=p.va;if(p.y>H+10){p.y=-10;p.x=Math.random()*W;}
      ctx.save();ctx.globalAlpha=.55;ctx.translate(p.x,(p.y+sy)%(H+20));ctx.rotate(p.a);
      ctx.fillStyle=p.c;ctx.fillRect(-p.d/2,-p.d/2,p.d,p.d*.6);ctx.restore();});
    requestAnimationFrame(loop);})();}

/* burst on CTA hover */
function burst(x,y){for(let i=0;i<16;i++){parts.push({x,y,r:2,c:COLORS[i%COLORS.length],
  vy:-2+Math.random()*4,vx:-2+Math.random()*4,a:0,va:.1,d:5+Math.random()*5});}
  if(parts.length>160)parts.splice(0,parts.length-160);}

/* custom cursor + magnetic */
const cur=document.getElementById('cur'),curd=document.getElementById('curd');
if(matchMedia('(hover:hover)').matches&&!still){
  addEventListener('mousemove',e=>{cur.style.left=curd.style.left=e.clientX+'px';
    cur.style.top=curd.style.top=e.clientY+'px';});
  document.querySelectorAll('.magnetic,.btn,a.cta-nav,nav .dots a').forEach(el=>{
    el.addEventListener('mouseenter',e=>{curd.classList.add('big');
      const r=el.getBoundingClientRect();burst(r.left+r.width/2,r.top+r.height/2);});
    el.addEventListener('mouseleave',()=>curd.classList.remove('big'));
    el.addEventListener('mousemove',e=>{const r=el.getBoundingClientRect();
      el.style.transform='translate('+(e.clientX-r.left-r.width/2)*.25+'px,'+(e.clientY-r.top-r.height/2)*.35+'px)';});
    el.addEventListener('mouseleave',()=>el.style.transform='');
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
EVENTS = [
    dict(id="wow", num="01", kicker="Soirée Ciné", name="Soirée de Wow", date="Samedi 8 Août 2026",
         iso="2026-08-08T19:00:00", dur=3, sig="var(--violet)",
         promise="Une projection événement, du pop-corn, de l'émotion et un message qui touche le cœur.",
         mood="Nuit étoilée, tapis rouge, projecteur, magie du grand écran.",
         cues=["🎬 Ciné", "🍿 Pop-corn", "✨ Émotion", "🌙 Nuit"],
         real=False),
    dict(id="fit", num="02", kicker="Journée Sportive", name="Fit & Faith", date="Samedi 15 Août 2026",
         iso="2026-08-15T09:00:00", dur=6, sig="var(--green)",
         promise="Tournois, défis fitness, échauffement collectif — bouger son corps, fortifier sa foi.",
         mood="Énergie, sueur saine, dépassement de soi, corps & esprit alignés.",
         cues=["🏃 Sport", "💪 Fitness", "🏅 Tournois", "🤝 Équipe"],
         real=False),
    dict(id="resho", num="03", kicker="Journée Business", name="ResHo Konnexion", date="Samedi 22 Août 2026",
         iso="2026-08-22T09:00:00", dur=6, sig="var(--blue)",
         promise="Networking chrétien, panels, pitchs et connexions d'affaires bénies.",
         mood="Réseau, ambition sanctifiée, échanges, opportunités, élégance sobre.",
         cues=["💼 Business", "🤝 Networking", "🎤 Panels", "🚀 Pitchs"],
         real=False),
    dict(id="bbq", num="04", kicker="Gospel BBQ", name="BBQ Géant", date="Samedi 29 Août 2026",
         iso="2026-08-29T14:00:00", dur=6, sig="var(--orange)",
         promise="Grillades, concert gospel, stands, ambiance festive — annoncer la bonne nouvelle en fête.",
         mood="Feu, braises, fumée, partage, grande tablée sous les étoiles.",
         cues=["🔥 Grillades", "🎶 Gospel", "🍢 Stands", "🎉 Fête"],
         real=True),
]

def world_html(e):
    cues = "".join(f"<li>{c}</li>" for c in e["cues"])
    if e["real"]:
        panel = ('<span class="real">Infos confirmées</span>'
                 '<div class="info"><b>📍 Lieu :</b> Centre Culturel Blaise Senghor<br>'
                 '<b>🕑 Horaire :</b> 14h – 20h<br>'
                 '<b>🎟️ Ticket :</b> 2 000 F · <b>👕 T-shirt :</b> 5 000 F</div>')
    else:
        panel = ('<span class="todo">Infos à confirmer</span>'
                 '<div class="info" style="margin-top:12px"><b>📍 Lieu :</b> à confirmer<br>'
                 '<b>🕑 Horaire :</b> à confirmer<br>'
                 '<b>🎟️ Tarif :</b> à confirmer</div>')
    return f'''
<section id="{e['id']}" class="world" data-theme="{e['id']}">
  <div class="wnum">{e['num']}</div>
  <div class="inner">
    <div>
      <div class="kicker reveal" style="color:var(--gold)">{e['kicker']}</div>
      <span class="date-badge reveal d1">📅 {e['date']}</span>
      <h2 class="reveal d1">{e['name']}</h2>
      <p class="promise reveal d2">{e['promise']}</p>
      <p class="mood reveal d2">{e['mood']}</p>
      <ul class="cues reveal d3">{cues}</ul>
      <div class="btnrow reveal d3">
        <button class="btn solid magnetic" data-reg="{e['name']}">🎟️ Réserver ma place</button>
        <button class="btn ghost magnetic" data-cal="{e['name']}|{e['iso']}|{e['dur']}">＋ Ajouter au calendrier</button>
      </div>
      <div class="mini-count" data-mini="{e['iso']}"></div>
    </div>
    <div class="panel reveal d2">{panel}</div>
  </div>
</section>'''

worlds = "".join(world_html(e) for e in EVENTS)
with open(os.path.join(ROOT, "fonts.css")) as f:
    FONTS = f.read()

# Liens réseaux sociaux (un <a> par entrée non vide/non '#')
socials_html = "".join(
    f'<a href="{url}" target="_blank" rel="noopener" aria-label="{name}">{name}</a>'
    for name, url in SOCIALS.items() if url and url != "#"
) or "".join(
    f'<a href="#" aria-label="{name}">{name}</a>' for name in SOCIALS
)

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
const EVENTS = ['Soirée de Wow','Fit & Faith','ResHo Konnexion','BBQ Géant','Tous les événements','Je ne sais pas encore'];
const form = document.getElementById('reg-form');
const msg = document.getElementById('reg-msg');
const submitBtn = document.getElementById('reg-submit');
const regEl = document.getElementById('reg');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  msg.className = 'msg';
  const nom = document.getElementById('f-nom').value.trim();
  const telephone = document.getElementById('f-tel').value.trim();
  const event = document.getElementById('f-event').value;
  const message = document.getElementById('f-msg').value.trim();
  const consent = document.getElementById('f-consent').checked;
  const digits = (telephone.match(/\d/g) || []).length;
  const fail = (t) => { msg.className = 'msg err'; msg.textContent = t; };
  if (nom.length < 2) return fail("Merci d'indiquer ton nom.");
  if (digits < 7) return fail("Numéro de téléphone invalide.");
  if (!EVENTS.includes(event)) return fail("Choisis un événement.");
  if (!consent) return fail("Merci d'accepter d'être recontacté(e).");
  submitBtn.disabled = true; submitBtn.textContent = 'Envoi…';
  try {
    await addDoc(collection(db, 'registrations'), {
      nom: nom.slice(0, 80),
      telephone: telephone.slice(0, 30),
      event,
      message: message.slice(0, 500),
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
                   .replace("__VER__", FIREBASE_SDK)
                   .replace("__CFG__", json.dumps(FIREBASE_CONFIG))
                   .replace("__APPCHECK__", APPCHECK_SITE_KEY))

out = (HTML
       .replace("__WORLDS__", worlds)
       .replace("__FONTS__", FONTS)
       .replace("__LOGO__", LOGO)
       .replace("__SITE__", SITE_URL)
       .replace("__FIREBASE__", firebase_module)
       .replace("__SOCIALS__", socials_html)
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
print("Wrote index.html ·", round(len(out)/1024), "KB · SITE_URL =", SITE_URL)
