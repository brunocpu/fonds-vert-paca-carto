// Tests de la logique pure de la carte (logique.js) sur les vraies données (data.js).
// Lancé par tests/test_logique_js.py (node requis).
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');
const L = require(path.join(ROOT, 'logique.js'));

// data.js déclare des const : on les récupère via un contexte vm
const ctx = {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(ROOT, 'data.js'), 'utf8') +
  ';this.__D={DATA_2023,DATA_2024,DATA_2025,COMMUNES_PACA,EPCI_NOMS,META};', ctx);
const D = ctx.__D;
const YEARS = { 2023: D.DATA_2023, 2024: D.DATA_2024, 2025: D.DATA_2025 };
Object.values(YEARS).forEach(L.indexData);

let n = 0;
function test(name, fn) { fn(); n++; console.log('ok -', name); }

test('norm : sans accents, minuscules, tirets et apostrophes unifiés', () => {
  assert.strictEqual(L.norm('Gréoux-les-Bains'), 'greoux les bains');
  assert.strictEqual(L.norm('Villages d’avenir'), "villages d'avenir");
  assert.strictEqual(L.norm('Châteauvieux').length, 'Châteauvieux'.length); // longueur conservée (surlignage)
});

test('recherche « Tout » : la saisie du nom d’une commune trouve ses projets (non-régression, v2.0)', () => {
  const echecs = [];
  for (const [y, ds] of Object.entries(YEARS)) {
    for (const d of ds) {
      const q = L.norm(d.commune);
      const ok = d.projets.filter(p => L.projMatches(p, d, q, 'all')).length;
      if (ok !== d.projets.length) echecs.push(`${y} ${d.commune}`);
    }
  }
  assert.deepStrictEqual(echecs, [], `${echecs.length} commune(s) introuvable(s) par leur nom`);
});

test('recherche sans accent : « chateauvieux » trouve Châteauvieux (2023)', () => {
  const d = YEARS[2023].find(x => x.code === '05037');
  assert.ok(d, 'Châteauvieux absente des données 2023');
  assert.ok(d.projets.some(p => L.projMatches(p, d, L.norm('chateauvieux'), 'all')));
});

test('portées : « commune » ne regarde que le nom de commune', () => {
  const d = YEARS[2024][0], p = d.projets[0];
  assert.strictEqual(L.projMatches(p, d, L.norm(d.commune), 'commune'), true);
  assert.strictEqual(L.projMatches(p, d, 'zzzz-introuvable', 'commune'), false);
});

test('summarize : dossiers distincts et mesure la plus dotée', () => {
  const s = L.summarize([
    { dossier: 'a', montant: 10, demarche_short: 'X' },
    { dossier: 'a', montant: 5, demarche_short: 'Y' },
    { dossier: 'b', montant: 1, demarche_short: 'Y' },
  ]);
  assert.deepStrictEqual(s, { count: 2, montant: 16, demarche_short: 'X' });
});

test('filtre des mesures : seules les mesures du millésime sont proposées', () => {
  const m23 = L.mesuresPresentes(YEARS[2023]), m25 = L.mesuresPresentes(YEARS[2025]);
  assert.ok(m23.has('Biodiversité') && !m25.has('Biodiversité'));
  assert.ok(m23.has("Rénovation des parcs de luminaires d'éclairage public") && !m25.has("Rénovation des parcs de luminaires d'éclairage public"));
  assert.ok(m25.has('Aide aux maires bâtisseurs') && !m23.has('Aide aux maires bâtisseurs'));
});

test('médiane', () => {
  assert.strictEqual(L.median([1, 2, 3, 10]), 2.5);
  assert.strictEqual(L.median([5, 1, 3]), 3);
  assert.strictEqual(L.median([]), 0);
});

test('échelle des cercles fixe : surface proportionnelle au montant, rayon minimal', () => {
  const r = L.makeRadius(100);
  assert.strictEqual(r(100), L.R_MAX);
  assert.strictEqual(r(0), L.R_MIN);
  const aire = m => r(m) ** 2;
  assert.ok(Math.abs(aire(100) / aire(10) - 10) < 1e-9); // montant ×10 → surface ×10
  assert.ok(Math.abs(aire(80) / aire(20) - 4) < 1e-9);
});

test('fmt : arrondis et unités (non-régression « 1000 k€ »)', () => {
  assert.strictEqual(L.fmt(999600), '1,0 M€');
  assert.strictEqual(L.fmt(999499), '999 k€');
  assert.strictEqual(L.fmt(999.6), '1 k€');
  assert.strictEqual(L.fmt(364.9e6), '364,9 M€');
  assert.strictEqual(L.fmtPct(0.29), '29 %');
});

test('échelle des cercles : rayon maximal réduit sur petit écran, surface toujours proportionnelle', () => {
  const r = L.makeRadius(100, 20);
  assert.strictEqual(r(100), 20);
  assert.ok(Math.abs(r(100) ** 2 / r(25) ** 2 - 4) < 1e-9);
});

test('référentiel des communes : toutes les communes de la carte y figurent, avec leur intercommunalité', () => {
  const codes = new Set(D.COMMUNES_PACA.map(c => c[0]));
  const manquantes = [];
  Object.values(YEARS).forEach(ds => ds.forEach(d => { if (!codes.has(d.code)) manquantes.push(d.code); }));
  assert.deepStrictEqual(manquantes, []);
  assert.strictEqual(D.COMMUNES_PACA.length, 946);
  assert.ok(D.COMMUNES_PACA.every(c => c[6] && D.EPCI_NOMS[c[6]]));
});

console.log(`${n} tests ok`);
