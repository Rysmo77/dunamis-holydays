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
- **App Check (anti-spam, recommandé)** — le `create` est public : App Check est la
  seule vraie parade au spam. **L'ordre compte** : déployer la clé AVANT d'activer
  l'enforcement, sinon le site et l'admin cessent d'écrire/lire d'un coup.

  1. Console → **App Check** → enregistrer l'app Web avec **reCAPTCHA v3** → copier
     la **clé de site** (publique, commence par `6L…`).
  2. Coller cette clé aux **DEUX** endroits (le site et l'admin tapent la même base,
     et l'enforcement s'applique aussi aux lectures de `/admin`) :
     - `Landing/build_landing.py` → `APPCHECK_SITE_KEY`
     - `Landing/dist/admin.html` → `APPCHECK_SITE_KEY`
  3. Régénérer + déployer :
     ```bash
     cd Landing && python3 build_landing.py && cd ..
     npx -y firebase-tools@latest deploy --only hosting
     ```
  4. **Vérifier d'abord** : faire une inscription de test + ouvrir `/admin`. Dans la
     Console → App Check → Firestore, les requêtes doivent apparaître comme
     *vérifiées*.
  5. Seulement ensuite : passer Firestore en **Enforced**.

  Sans clé, le formulaire fonctionne mais sans protection anti-robot.
  > Rollback : repasser Firestore en *Unenforced* dans la Console — effet immédiat,
  > sans redéploiement.

## 5. Consulter les inscrits
`https://dunamis-holydays.web.app/admin` → se connecter avec le compte Google
autorisé → liste + compteurs par événement + **export CSV**.
(Alternative : Console Firebase → Firestore → collection `registrations`.)

## 6. Synchronisation automatique vers Google Sheets
Un **Google Apps Script** copie les inscriptions dans un Sheet toutes les 5 min :
une **ligne par personne** (liste d'émargement), miroir exact de l'export CSV.
Code de référence versionné : [`Sheets/Code.gs`](../Sheets/Code.gs) et
[`Sheets/appsscript.json`](../Sheets/appsscript.json).

> ⚠️ Le code qui **tourne** vit dans le Sheet (Extensions → Apps Script), pas ici.
> Les deux copies ne sont pas synchronisées automatiquement : toute modification
> doit être reportée à la main dans les deux sens.

**Comment ça s'autorise** (contre-intuitif, et ça évite de chercher au mauvais
endroit quand ça casse) : Firestore choisit son mode d'autorisation selon le
**type de jeton**. Un jeton Firebase Auth déclenche les règles de sécurité ; un
jeton **Google OAuth2** — celui que renvoie `ScriptApp.getOAuthToken()` — les
**ignore**, et c'est l'**IAM** du projet qui décide. La règle `allow read: if
isAdmin()` n'est donc jamais évaluée par le script : ce qui l'autorise, c'est que
le compte exécutant soit **Owner** de `dunamis-holydays`. Deux conséquences :
aucune clé de service account à gérer, et **activer App Check (§4) ne cassera pas
la sync** (l'enforcement ne filtre que le chemin client).

### Installation (une seule fois, connecté en `rys.digi@gmail.com`)
**Tout doit être fait depuis `rys.digi@gmail.com`**, pas depuis `max.eyoum@eyone.net` :
le déclencheur s'exécute **toujours sous le compte qui l'a créé**, et c'est
`rys.digi@gmail.com` qui est **Owner** du projet `dunamis-holydays` — donc le seul
que l'IAM autorise à lire Firestore. Créer le Sheet depuis le mauvais compte mène
droit au `403 PERMISSION_DENIED` (le correctif serait alors de donner
`roles/datastore.viewer` à l'autre compte dans la console GCP → IAM).

1. **Créer un Google Sheet vierge depuis `rys.digi@gmail.com`** (le script écrira
   son propre onglet `Inscriptions`), puis → **Extensions → Apps Script**.
2. **⚙ Project Settings** → cocher *Show "appsscript.json" manifest file in editor*.
3. Coller le contenu de `Sheets/appsscript.json` et de `Sheets/Code.gs`. Enregistrer.
4. Relever le **project number** (pas l'ID) de `dunamis-holydays` :
   console GCP → **IAM & Admin → Settings**.
5. Vérifier que la **Cloud Firestore API** est activée sur ce projet.
6. **Écran de consentement OAuth** du projet : type **External**, puis ajouter
   `rys.digi@gmail.com` en **Test user**. ← systématiquement oublié ; sans ça
   l'autorisation de l'étape 8 échoue.
7. Apps Script → **Project Settings → Google Cloud Project → Change project** →
   coller le project number. Sans ça, le script reste sur son projet GCP *par
   défaut*, où l'API Firestore ne peut pas être activée → 403.
8. Sélectionner **`syncRegistrations`** → **Run**. Autoriser (l'app n'étant pas
   vérifiée : *Advanced → Go to… (unsafe)* — c'est votre propre script).
9. Vérifier l'onglet `Inscriptions`, puis lancer **`installerDeclencheur`**
   **une seule fois** (il est idempotent : il nettoie avant de recréer).

### Bon à savoir
- **Synchro additive** : le script n'ajoute que les inscriptions absentes
  (dédup sur la colonne `id`). C'est correct parce que les documents sont
  **immuables** (`allow update, delete: if false` dans `firestore.rules`) — il
  n'existe aucun cas « le document a changé ». Corollaire : une inscription
  supprimée en console **reste** dans le Sheet, à retirer à la main.
- **Vos annotations survivent** : le script ne lit que la colonne `id` et
  n'écrit qu'en bas. Une colonne « Présent ? » ajoutée à droite est préservée.
  Gardez les notes libres dans un **autre onglet**.
- **Fuseau** : le Sheet horodate en `Africa/Dakar` (constante `TZ`), là où le CSV
  de `/admin` utilise le fuseau du navigateur. Les deux peuvent donc différer si
  vous exportez depuis l'Europe — le Sheet, lui, est déterministe.
- **Quota** : le plafond réel n'est pas UrlFetch (20 000/j, on en utilise ~1 %)
  mais les **90 min/jour de temps cumulé de déclencheurs**, soit ~18 s par run à
  raison d'un poll toutes les 5 min. Si `Service invoked too many times`
  apparaît → passer à `everyMinutes(10)` (n'accepte que 1, 5, 10, 15 ou 30).

### Quand ça casse
| Symptôme | Cause | Correctif |
|---|---|---|
| `403 … API has not been used in project 123…` (numéro inconnu) | Script resté sur son projet GCP **par défaut** | Étape 7 |
| `403 PERMISSION_DENIED` | Le déclencheur tourne sous un **autre compte** que l'Owner | Le faire créer par `rys.digi@gmail.com` |
| `401 UNAUTHENTICATED` | Scope `datastore` absent, ou manifeste modifié **sans ré-autoriser** | Relancer à la main, ré-accepter |
| Écran « non validé » sans bouton *Advanced* | Compte absent des **Test users** | Étape 6 |
| `You do not have permission to call SpreadsheetApp.getActiveSpreadsheet` | Scope `spreadsheets.currentonly` : c'est un mécanisme **interne** à Apps Script, non accordable via l'écran de consentement d'un projet GCP **standard** — auquel on est obligés de se lier pour Firestore | Utiliser le scope large `…/auth/spreadsheets` (déjà le cas dans `appsscript.json`), puis **ré-autoriser** |
| `403 … ACCESS_TOKEN_SCOPE_INSUFFICIENT` | **Pas l'IAM** — le jeton ne porte pas `…/auth/datastore`. Google réutilise un consentement accordé quand le manifeste était incomplet : modifier `oauthScopes` ne redemande pas toujours l'autorisation | Lancer `verifierScopes()` pour le constater, puis révoquer l'accès sur [myaccount.google.com/permissions](https://myaccount.google.com/permissions) et relancer → consentement rejoué de zéro |
| `403 PERMISSION_DENIED` (sans mention de scope) | Le Sheet a été créé depuis `max.eyoum@eyone.net` : le script tourne sous un compte sans rôle IAM sur le projet | Refaire depuis `rys.digi@gmail.com`, ou donner `roles/datastore.viewer` à `max.eyoum@eyone.net` |
| Doublons | Deux déclencheurs installés, ou colonne `id` supprimée | Relancer `installerDeclencheur` |
| Téléphones amputés du `0` initial | Colonne D pas en format texte (onglet créé à la main) | `Format → Nombre → Texte brut` |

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
