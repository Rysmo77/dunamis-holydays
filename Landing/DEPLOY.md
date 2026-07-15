# Déploiement — Landing Dunamis HolyDays 2026 (Firebase)

Site statique (**Firebase Hosting**) + formulaire d'inscription qui écrit dans
**Firestore** (collection `registrations`), règles de sécurité, page admin.

## Structure
```
racine du repo/
  firebase.json          # Hosting (public=Landing/dist) + Firestore rules
  .firebaserc            # projet par défaut : dunamis-holydays
  firestore.rules        # règles (create public validé, read admin)
  firestore.indexes.json
Landing/
  build_landing.py       # génère index.html (+ module Firebase intégré)
  make_og.py             # génère dist/og.png (aperçu de partage)
  dist/                  # ← déployé par Firebase Hosting
    index.html           # landing + formulaire → Firestore
    admin.html           # /admin : Google sign-in + liste + export CSV
    og.png
```

## 0. Prérequis (une fois)
```bash
npx -y firebase-tools@latest login
```
Le projet `dunamis-holydays` existe déjà (config dans `build_landing.py`).

## 1. Générer les fichiers
```bash
cd Landing
python3 build_landing.py       # index.html (racine + dist/)
python3 make_og.py             # dist/og.png
```
Réseaux sociaux / contact : constantes `SOCIALS` / `CONTACT_LINE` en tête de
`build_landing.py`. Anti-spam (facultatif) : voir §4.

## 2. Déployer les règles Firestore
```bash
# depuis la racine du repo
npx -y firebase-tools@latest deploy --only firestore:rules
```

## 3. Déployer le site
```bash
npx -y firebase-tools@latest deploy --only hosting
```
URL : https://dunamis-holydays.web.app (et .firebaseapp.com).
Domaine custom : Console Firebase → Hosting → Ajouter un domaine.

## 4. Autoriser l'admin + activer l'anti-spam
- **Admin** : la page `/admin` lit Firestore via **connexion Google**. Active le
  fournisseur Google dans Console → Authentication → Sign-in method. Seuls les emails
  autorisés peuvent lire (définis dans `firestore.rules` → `isAdmin()`, actuellement
  `rys.digi@gmail.com` et `ametchi.ntifafa@gmail.com`). Pour changer/ajouter un admin,
  éditer cette fonction et redéployer les règles (§2).
- **App Check (anti-spam, recommandé)** : Console → App Check → enregistrer l'app
  web avec **reCAPTCHA v3**, récupérer la *clé de site*, puis régénérer avec :
  ```bash
  APPCHECK_SITE_KEY="6Lc…" python3 build_landing.py && \
    npx -y firebase-tools@latest deploy --only hosting
  ```
  Enfin, dans App Check, passer Firestore en *Enforced*. Sans clé, le formulaire
  fonctionne mais sans protection anti-robot.

## 5. Consulter les inscrits
`https://dunamis-holydays.web.app/admin` → se connecter avec le compte Google
autorisé → liste + compteurs par événement + **export CSV**.
(Alternative : Console Firebase → Firestore → collection `registrations`.)

---

## Développement / test local
```bash
export JAVA_HOME="/opt/homebrew/opt/openjdk@21"    # émulateur Firestore = JDK 21+
export PATH="$JAVA_HOME/bin:$PATH"

# Servir le site (émulateur Hosting, port 5055 configuré dans firebase.json)
npx -y firebase-tools@latest emulators:start --only hosting
# → http://localhost:5055  et  http://localhost:5055/admin

# Valider la syntaxe des règles
npx -y firebase-tools@latest deploy --only firestore:rules --dry-run
```
> Note macOS : le port 5000 par défaut est capté par l'AirPlay Receiver ; on
> utilise 5055 (voir bloc `emulators` de `firebase.json`).
