/**
 * Dunamis HolyDays 2026 — synchronisation Firestore → Google Sheet
 * =================================================================
 * Copie la collection `registrations` vers l'onglet SHEET_NAME, à raison d'UNE
 * LIGNE PAR PERSONNE (liste d'émargement), en miroir exact de l'export CSV de
 * Landing/dist/admin.html — qui reste la spec de référence.
 *
 * Ce fichier est la copie versionnée. Le code qui tourne vit dans l'éditeur
 * Apps Script du Sheet (Extensions → Apps Script). Toute modification ici doit
 * être recollée là-bas, et inversement. Voir Landing/DEPLOY.md §6.
 *
 * AUTHENTIFICATION — le point contre-intuitif :
 * Firestore route l'autorisation sur le TYPE de jeton, pas sur l'identité :
 *   - jeton Firebase Auth  → les security rules s'appliquent ;
 *   - jeton Google OAuth2  → les rules sont IGNORÉES, c'est l'IAM qui décide.
 * ScriptApp.getOAuthToken() renvoie un jeton du second type. La règle
 * `allow read: if isAdmin()` de firestore.rules n'est donc JAMAIS évaluée ici —
 * ce n'est pas elle qui nous autorise. Ce qui nous autorise, c'est que le compte
 * exécutant soit Owner du projet GCP (roles/owner ⊃ datastore.entities.list).
 *
 * Deux corollaires :
 *   - aucune clé de service account, aucun secret à stocker ;
 *   - activer App Check ne cassera pas cette sync (il ne filtre que le chemin client).
 *
 * PRÉREQUIS : le projet Apps Script doit être lié au projet GCP standard
 * `dunamis-holydays`. Avec le projet par défaut, l'API Firestore ne peut pas y
 * être activée → 403. Voir DEPLOY.md.
 *
 * POURQUOI LE SCOPE `spreadsheets` (LARGE) ET NON `spreadsheets.currentonly` :
 * `.currentonly` serait le moindre privilège (accès au seul classeur porteur),
 * mais c'est un mécanisme INTERNE à Apps Script : il n'est pas accordable via
 * l'écran de consentement d'un projet GCP standard — auquel on est obligés de
 * lier le script pour l'API Firestore. Les deux exigences sont incompatibles.
 * Symptôme si on tente quand même : « You do not have permission to call
 * SpreadsheetApp.getActiveSpreadsheet ». Le script reste malgré tout lié au
 * Sheet et n'ouvre jamais d'autre classeur (aucun openById/openByUrl ici).
 */

const PROJECT_ID = 'dunamis-holydays';
const COLLECTION = 'registrations';
const SHEET_NAME = 'Inscriptions';
const TZ         = 'Africa/Dakar';   // l'événement est à Dakar
const PAGE_SIZE  = 300;

// Miroir des colonnes du CSV (admin.html), plus `id` en tête : l'ID du document
// Firestore, qui n'existe pas dans le CSV et sert ici de clé de déduplication.
const HEADERS = ['id', 'createdAt', 'nom', 'telephone', 'activites', 'message', 'role', 'contact'];
const COL_ID  = 1;  // colonne A (1-indexé, convention Sheets)
const COL_TEL = 4;  // colonne D

/** ================= POINT D'ENTRÉE (appelé par le déclencheur) ================= */
function syncRegistrations() {
  const t0 = Date.now();

  // Deux exécutions concurrentes liraient le même état avant que l'une n'écrive
  // → doublons. tryLock(0) : on abandonne tout de suite, le run suivant rattrapera.
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(0)) {
    console.log('Exécution déjà en cours, on passe notre tour.');
    return;
  }

  try {
    const feuille = obtenirFeuille_();
    const dejaVus = idsDejaSynchronises_(feuille);
    const docs = listerTousLesDocuments_();
    const nouveaux = docs.filter(d => !dejaVus.has(d.id));

    if (!nouveaux.length) {
      console.log('Rien à ajouter (' + docs.length + ' doc(s) Firestore, tous déjà présents). '
                  + (Date.now() - t0) + ' ms');
      return;
    }

    // Tri côté script, jamais via orderBy= (cf. listerTousLesDocuments_).
    nouveaux.sort(function (a, b) { return dateDe_(a) - dateDe_(b); });

    const lignes = [];
    nouveaux.forEach(function (d) { Array.prototype.push.apply(lignes, lignesPourInscription_(d)); });

    ecrireEnBas_(feuille, lignes);
    console.log('+' + nouveaux.length + ' inscription(s), ' + lignes.length + ' ligne(s). '
                + (Date.now() - t0) + ' ms');
  } finally {
    lock.releaseLock();
  }
}

/** ============================ FIRESTORE (API REST) ============================ */

/**
 * Récupère TOUS les documents de la collection, en suivant la pagination.
 *
 * On n'utilise volontairement PAS le paramètre `orderBy=` : dans Firestore,
 * ordonner sur un champ EXCLUT les documents qui ne le portent pas. Un vieux
 * document sans `createdAt` disparaîtrait silencieusement de la synchro. On
 * récupère tout, on trie ensuite en JS — le volume rend le coût nul.
 */
function listerTousLesDocuments_() {
  const base = 'https://firestore.googleapis.com/v1/projects/' + PROJECT_ID
             + '/databases/(default)/documents/' + COLLECTION;
  const jeton = ScriptApp.getOAuthToken();
  const resultat = [];
  let pageToken = '';

  do {
    let url = base + '?pageSize=' + PAGE_SIZE;
    if (pageToken) url += '&pageToken=' + encodeURIComponent(pageToken);

    const rep = UrlFetchApp.fetch(url, {
      method: 'get',
      headers: { Authorization: 'Bearer ' + jeton },
      muteHttpExceptions: true   // sinon on perd le corps de l'erreur, seul utile au diagnostic
    });

    const code = rep.getResponseCode();
    const corps = rep.getContentText();
    if (code !== 200) throw new Error(diagnostiquer_(code, corps));

    const data = JSON.parse(corps);
    // Proto3 JSON omet les champs répétés vides : sur une collection vide,
    // la clé `documents` est ABSENTE (et non []).
    (data.documents || []).forEach(function (doc) { resultat.push(decoderDocument_(doc)); });
    pageToken = data.nextPageToken || '';
  } while (pageToken);

  return resultat;
}

/** Transforme un Document REST en objet JS plat { id, ...champs }. */
function decoderDocument_(doc) {
  const objet = {};
  // `name` = projects/.../documents/registrations/<ID> → l'ID est le dernier segment.
  objet.id = String(doc.name || '').split('/').pop();
  const champs = doc.fields || {};   // `fields` est absent si le document n'a aucun champ
  Object.keys(champs).forEach(function (k) { objet[k] = decoderValeur_(champs[k]); });
  return objet;
}

/**
 * Décode une `Value` typée de l'API REST.
 *
 * `Value` est un oneof : le champ porté est toujours présent, même à sa valeur
 * par défaut (message vide → {"stringValue": ""}). Le test `in` est donc fiable.
 * En revanche `values` DANS un arrayValue est un champ répété, et proto3 JSON
 * l'omet quand la liste est vide : `accompagnants: []` arrive sous la forme
 * {"arrayValue": {}}, SANS clé `values`. D'où le double garde-fou.
 */
function decoderValeur_(v) {
  if (!v || typeof v !== 'object') return null;
  if ('stringValue'    in v) return v.stringValue;
  if ('booleanValue'   in v) return v.booleanValue;
  if ('integerValue'   in v) return Number(v.integerValue);     // int64 → sérialisé en CHAÎNE
  if ('doubleValue'    in v) return v.doubleValue;
  if ('timestampValue' in v) return new Date(v.timestampValue); // RFC3339 Z-normalisé
  if ('nullValue'      in v) return null;
  if ('arrayValue'     in v) return (((v.arrayValue || {}).values) || []).map(decoderValeur_);
  if ('mapValue'       in v) {
    const src = ((v.mapValue || {}).fields) || {};   // idem : `fields` omis si la map est vide
    const out = {};
    Object.keys(src).forEach(function (k) { out[k] = decoderValeur_(src[k]); });
    return out;
  }
  return null;   // type non géré (bytesValue, geoPointValue, referenceValue)
}

/** ================== PIÈGES DE DONNÉES (miroir de admin.html) ================== */

// Les inscriptions antérieures aux accompagnants n'ont pas le champ ; et les règles
// Firestore ne savent pas valider le type des éléments d'une liste, d'où le String().
// (miroir de accOf, admin.html:106)
function accompagnantsDe_(r) {
  return Array.isArray(r.accompagnants) ? r.accompagnants.map(String).filter(Boolean) : [];
}

// `events` (liste) a remplacé `event` (chaîne unique) au passage au choix multiple :
// les inscriptions antérieures portent encore l'ancien champ, on gère les deux.
// (miroir de eventsOf, admin.html:110-111)
function evenementsDe_(r) {
  return Array.isArray(r.events) ? r.events.map(String).filter(Boolean)
                                 : (r.event ? [String(r.event)] : []);
}

// createdAt peut manquer sur un très vieux document : ne pas planter pour autant.
function dateDe_(r) {
  return (r.createdAt instanceof Date && !isNaN(r.createdAt.getTime())) ? r.createdAt : new Date(0);
}

function formaterDate_(r) {
  const d = dateDe_(r);
  if (d.getTime() === 0) return '';
  return Utilities.formatDate(d, TZ, 'dd/MM/yyyy HH:mm:ss');
}

/**
 * Déplie une inscription en N lignes : 1 contact + 1 par accompagnant.
 * Miroir de l'export CSV (admin.html:173-187).
 */
function lignesPourInscription_(r) {
  const quand = formaterDate_(r);
  const activites = evenementsDe_(r).join(' ; ');   // même séparateur que le CSV
  const tel = String(r.telephone || '');
  const nom = String(r.nom || '');

  // Le message ne va que sur la ligne du contact : le dupliquer laisserait croire
  // à autant de remarques distinctes.
  const lignes = [[r.id, quand, nom, tel, activites, String(r.message || ''), 'Contact', nom]];

  // Le téléphone du référent est répété sur chaque accompagnant : c'est le seul
  // moyen de les joindre.
  accompagnantsDe_(r).forEach(function (n) {
    lignes.push([r.id, quand, n, tel, activites, '', 'Accompagnant', nom]);
  });
  return lignes;
}

/** ============================= FEUILLE & DÉDUP ============================= */

function obtenirFeuille_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let f = ss.getSheetByName(SHEET_NAME);
  if (!f) {
    f = ss.insertSheet(SHEET_NAME);
    f.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]).setFontWeight('bold');
    f.setFrozenRows(1);
    // Téléphone et id en TEXTE BRUT : sinon Sheets lit "0612345678" comme un
    // nombre et mange le zéro initial.
    f.getRange(1, COL_TEL, f.getMaxRows(), 1).setNumberFormat('@');
    f.getRange(1, COL_ID,  f.getMaxRows(), 1).setNumberFormat('@');
  }
  return f;
}

/**
 * Ensemble des IDs Firestore déjà présents dans la feuille.
 *
 * On ne lit QUE la colonne `id`. Les lignes ajoutées à la main (id vide) sont
 * ignorées pour la dédup et jamais touchées. Aucune collision possible : un ID
 * Firestore est une chaîne aléatoire de 20 caractères.
 */
function idsDejaSynchronises_(feuille) {
  const n = feuille.getLastRow();
  const vus = new Set();
  if (n < 2) return vus;   // en-tête seul, ou feuille vide
  feuille.getRange(2, COL_ID, n - 1, 1).getValues().forEach(function (l) {
    const id = String(l[0] || '').trim();
    if (id) vus.add(id);
  });
  return vus;
}

/**
 * Écrit les lignes sous la dernière ligne remplie, en un seul setValues (bien
 * plus rapide que N appendRow — ce qui compte vu le quota de 90 min/jour de
 * temps de déclencheur).
 */
function ecrireEnBas_(feuille, lignes) {
  const depart = feuille.getLastRow() + 1;
  // setValues échoue si la plage dépasse la taille de la feuille : une feuille
  // neuve fait 1000 lignes, on peut la remplir.
  const manquantes = (depart + lignes.length - 1) - feuille.getMaxRows();
  if (manquantes > 0) feuille.insertRowsAfter(feuille.getMaxRows(), manquantes);
  feuille.getRange(depart, 1, lignes.length, HEADERS.length).setValues(lignes);
}

/** ==================== INSTALLATION (à lancer UNE fois) ==================== */
function installerDeclencheur() {
  // Idempotent : sans ce nettoyage, relancer la fonction créerait un 2e
  // déclencheur → double exécution → risque de doublons.
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'syncRegistrations'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });

  // everyMinutes n'accepte QUE 1, 5, 10, 15 ou 30.
  ScriptApp.newTrigger('syncRegistrations').timeBased().everyMinutes(5).create();
  console.log('Déclencheur installé : toutes les 5 minutes.');
}

/**
 * Affiche les scopes RÉELLEMENT portés par le jeton, via l'endpoint tokeninfo.
 * À lancer quand Firestore répond ACCESS_TOKEN_SCOPE_INSUFFICIENT : ça tranche
 * en une seconde entre « le scope n'est pas accordé » et « c'est l'IAM ».
 */
function verifierScopes() {
  const rep = UrlFetchApp.fetch(
    'https://www.googleapis.com/oauth2/v3/tokeninfo?access_token=' + ScriptApp.getOAuthToken(),
    { muteHttpExceptions: true });
  const info = JSON.parse(rep.getContentText());
  const scopes = String(info.scope || '').split(' ').filter(Boolean);

  console.log('Compte      : ' + (info.email || '(inconnu)'));
  console.log('Scopes (' + scopes.length + ') :\n  ' + scopes.join('\n  '));
  console.log(scopes.indexOf('https://www.googleapis.com/auth/datastore') >= 0
    ? '✓ datastore PRÉSENT — si Firestore refuse quand même, c\'est l\'IAM.'
    : '✗ datastore ABSENT — le jeton n\'a pas ce scope : le manifeste n\'est pas pris en '
      + 'compte, ou l\'autorisation n\'a pas été rejouée. Révoquer l\'accès sur '
      + 'https://myaccount.google.com/permissions puis relancer syncRegistrations.');
  return scopes;
}

/** Traduit les erreurs HTTP en diagnostic actionnable. */
function diagnostiquer_(code, corps) {
  if (code === 401) {
    return '401 UNAUTHENTICATED — jeton refusé. Le scope "datastore" est-il bien dans '
         + 'appsscript.json, et avez-vous ré-autorisé le script APRÈS l\'avoir ajouté ?\n' + corps;
  }
  if (code === 403 && /has not been used in project|is disabled/i.test(corps)) {
    return '403 API DÉSACTIVÉE — le numéro de projet cité ci-dessous n\'est probablement pas '
         + 'celui de ' + PROJECT_ID + ' : le script est encore sur son projet GCP par DÉFAUT. '
         + 'Project Settings → Google Cloud Project → Change project.\n' + corps;
  }
  // À distinguer absolument du cas IAM ci-dessous : ici le compte A le droit, c'est le
  // JETON qui ne porte pas le scope datastore. Chercher du côté de l'IAM ferait perdre
  // un temps fou.
  if (code === 403 && /ACCESS_TOKEN_SCOPE_INSUFFICIENT|insufficient authentication scopes/i.test(corps)) {
    return '403 SCOPE INSUFFISANT — ce n\'est PAS un problème de rôle IAM : le jeton ne porte '
         + 'pas "…/auth/datastore". Lancer verifierScopes() pour le constater. Causes : le '
         + 'manifeste appsscript.json n\'a pas été enregistré, ou l\'autorisation n\'a pas été '
         + 'rejouée après sa modification (Google réutilise le jeton déjà consenti). Correctif : '
         + 'révoquer l\'accès sur https://myaccount.google.com/permissions, puis relancer.\n' + corps;
  }
  if (code === 403) {
    return '403 PERMISSION_DENIED — le compte qui exécute le script n\'a pas de rôle IAM '
         + 'Firestore sur ' + PROJECT_ID + '. Le déclencheur tourne-t-il bien sous le compte '
         + 'Owner ? (il s\'exécute toujours sous le compte qui l\'a créé)\n' + corps;
  }
  return 'Erreur Firestore ' + code + ' : ' + corps;
}
