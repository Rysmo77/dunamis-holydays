# Déploiement — Landing Dunamis HolyDays 2026 (Cloudflare Pages)

Site statique auto-contenu + formulaire d'inscription (Pages Functions + D1 + Turnstile).

## Structure
```
Landing/
  build_landing.py     # génère index.html (racine + dist/)
  make_og.py           # génère dist/og.png (aperçu de partage)
  schema.sql           # schéma de la base D1
  wrangler.toml        # config Pages + binding D1 (pages_build_output_dir = dist)
  .dev.vars.example    # secrets locaux (à copier en .dev.vars)
  functions/           # Pages Functions (convention wrangler.toml : à la racine)
    api/register.js    # POST inscription
    admin/index.js     # GET /admin (liste + CSV)
  dist/                # ← sortie statique déployée
    index.html
    og.png
    _headers
```

## 0. Prérequis
```bash
cd "Landing"
npx wrangler login          # connexion au compte Cloudflare
```

## 1. Base de données D1
```bash
npx wrangler d1 create dunamis-inscriptions
# → copier database_id dans wrangler.toml
npx wrangler d1 execute dunamis-inscriptions --remote --file=schema.sql
```

## 2. Turnstile (anti-spam)
Dashboard Cloudflare → Turnstile → Add site (domaine du site).
- **Site key** (publique) → dans `build_landing.py` :
  `TURNSTILE_SITE_KEY=…  python3 build_landing.py` (ou éditer la constante).
- **Secret key** → secret Pages (étape 4).

## 3. Générer les fichiers
```bash
SITE_URL="https://<ton-domaine>" \
TURNSTILE_SITE_KEY="0x…" \
CF_ANALYTICS_TOKEN="" \
python3 build_landing.py
python3 make_og.py
```
(Les liens réseaux sociaux et le contact se règlent via les constantes `SOCIALS` /
`CONTACT_LINE` en haut de `build_landing.py`.)

## 4. Secrets de production
```bash
npx wrangler pages secret put TURNSTILE_SECRET   # secret Turnstile
npx wrangler pages secret put ADMIN_TOKEN        # longue chaîne aléatoire pour /admin
```

## 5. Déployer
```bash
npx wrangler pages deploy   # lit wrangler.toml (dist + functions/)
```
Puis, dans le dashboard Pages → Settings :
- **Functions → D1 bindings** : `DB` → `dunamis-inscriptions`.
- **Custom domains** : brancher le domaine souhaité (sinon URL `*.pages.dev`).

## 6. Consulter les inscrits
`https://<domaine>/admin?token=<ADMIN_TOKEN>` → liste + bouton export CSV.

---

## Développement local
`wrangler pages dev` ne lit pas le binding D1 du `wrangler.toml` : on le passe en
CLI avec le **database_id** (même clé que le schéma), pour que la table soit visible.
```bash
cp .dev.vars.example .dev.vars          # secrets de test
DBID=$(grep database_id wrangler.toml | cut -d'"' -f2)
npx wrangler d1 execute dunamis-inscriptions --local --file=schema.sql
npx wrangler pages dev --d1 DB=$DBID    # dist + functions/ + D1 local
```
La **clé de test** Turnstile (déjà par défaut) valide toujours. Soumets le formulaire,
puis vérifie :
```bash
npx wrangler d1 execute dunamis-inscriptions --local \
  --command "SELECT * FROM registrations"
```
Et ouvre `http://localhost:8788/admin?token=change-moi-en-local`.

> En **production**, le binding D1 est bien pris en compte : soit via `wrangler.toml`
> (`wrangler pages deploy`), soit dans le dashboard Pages → Settings → Functions → D1.
