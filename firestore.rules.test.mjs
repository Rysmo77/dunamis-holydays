// Tests des règles Firestore (collection `registrations`).
//
// Usage :
//   export JAVA_HOME=/opt/homebrew/opt/openjdk@21   # JDK 21 requis par l'émulateur
//   npx -y firebase-tools@latest emulators:start --only firestore --project dunamis-holydays
//   node firestore.rules.test.mjs
//
// Zéro dépendance (REST + fetch natif). Les cas d'ACCEPTATION sont essentiels :
// sans eux, les cas de refus passeraient pour la mauvaise raison (tout refusé).
// createdAt doit valoir request.time : on passe donc par :commit + un transform
// serveur REQUEST_TIME (équivalent du serverTimestamp() utilisé par le vrai client).
const HOST = '127.0.0.1:8080';
const PROJECT = 'dunamis-holydays';
const DB = `projects/${PROJECT}/databases/(default)`;
const COMMIT = `http://${HOST}/v1/${DB}/documents:commit`;

const V = {
  s: (v) => ({ stringValue: v }),
  b: (v) => ({ booleanValue: v }),
  arr: (a) => ({ arrayValue: { values: a.map(V.s) } }),
};

const base = (over = {}) => ({
  nom: V.s('Jean Dupont'),
  telephone: V.s('+221 77 123 45 67'),
  events: V.arr(['BBQ Géant']),
  message: V.s(''),
  accompagnants: { arrayValue: {} },
  consent: V.b(true),
  ...over,
});

let n = 0;
async function tryCreate(fields) {
  const id = `t${Date.now()}_${n++}`;
  const res = await fetch(COMMIT, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      writes: [{
        update: { name: `${DB}/documents/registrations/${id}`, fields },
        updateTransforms: [{ fieldPath: 'createdAt', setToServerValue: 'REQUEST_TIME' }],
        currentDocument: { exists: false },   // sémantique "create"
      }],
    }),
  });
  return res.status;
}

const noEvents = () => { const f = base(); delete f.events; return f; };

const CASES = [
  ['1 activité valide', base(), true],
  ['3 activités valides', base({ events: V.arr(['Soirée Ciné', 'Fit & Faith', 'BBQ Géant']) }), true],
  ['les 4 activités', base({ events: V.arr(['Soirée Ciné', 'Fit & Faith', 'ResHo Konnexion', 'BBQ Géant']) }), true],
  // « Soirée de Wow » est l'ancien nom de la Soirée Ciné : toléré le temps que les
  // pages ouvertes avant le renommage se rechargent, mais il ne fait pas une 5e
  // activité — la borne maxEvents doit tenir.
  ['ancien nom accepté (transition)', base({ events: V.arr(['Soirée de Wow']) }), true],
  ['5 activités (les 4 + alias) -> refus',
   base({ events: V.arr(['Soirée Ciné', 'Soirée de Wow', 'Fit & Faith', 'ResHo Konnexion', 'BBQ Géant']) }), false],
  ['accompagnants renseignés', base({ accompagnants: V.arr(['Awa', 'Moussa']) }), true],
  ['liste vide -> refus', base({ events: { arrayValue: {} } }), false],
  ['valeur hors liste -> refus', base({ events: V.arr(['Rave Party']) }), false],
  ['valeur hors liste mêlée -> refus', base({ events: V.arr(['BBQ Géant', 'Rave Party']) }), false],
  ['doublons -> refus', base({ events: V.arr(['BBQ Géant', 'BBQ Géant']) }), false],
  ['ancien champ event -> refus', (() => { const f = noEvents(); f.event = V.s('BBQ Géant'); return f; })(), false],
  ['events chaîne, pas liste -> refus', base({ events: V.s('BBQ Géant') }), false],
  ['events absent -> refus', noEvents(), false],
  ['consent false -> refus', base({ consent: V.b(false) }), false],
  ['champ inconnu -> refus', base({ hacker: V.s('x') }), false],
  ['nom trop court -> refus', base({ nom: V.s('A') }), false],
];

let pass = 0, fail = 0;
for (const [desc, fields, shouldPass] of CASES) {
  const status = await tryCreate(fields);
  const created = status === 200;
  const ok = created === shouldPass;
  console.log(`${ok ? '  ✓' : '  ✗'} ${desc.padEnd(38)} attendu=${shouldPass ? 'accepté' : 'refusé '} obtenu=${created ? 'accepté' : 'refusé '} (HTTP ${status})`);
  ok ? pass++ : fail++;
}
console.log(`\n${pass}/${pass + fail} tests OK`);
process.exit(fail ? 1 : 0);
