'use strict';
const test = require('node:test'), assert = require('node:assert');
const B = require('../src/bridge'), mapping = require('../mapping/chronicarium.mapping.json'), ex = require('../examples/exemple.dreamwalkers.json');

test('les secrets MJ ne sortent pas par defaut', () => {
  const out = B.versChronicarium(ex, mapping);
  assert.strictEqual(out._rapport.secret, 1);
  assert.strictEqual(Object.values(out).flat().length, 2);
});
test('--include-secret les laisse sortir', () => {
  assert.strictEqual(Object.values(B.versChronicarium(ex, mapping, { includeSecret: true })).flat().length, 3);
});
test('aller-retour sans perte ni doublon', () => {
  const out = B.versChronicarium(ex, mapping, { includeSecret: true });
  const retour = B.depuisChronicarium(out, mapping, { entrees: ex.entrees.map(e => ({ ...e, empreinte: B.hash(e) })) });
  assert.strictEqual(retour._rapport.ajoutes, 0);
  assert.strictEqual(retour.entrees.length, 3);
});
test('une entree creee dans Chronicarium est ajoutee, jamais ecrasee', () => {
  const nouveau = { pnj: [{ nom: 'Nouveau', description: 'cree cote Chronicarium', id: 'c-1' }] };
  const r = B.depuisChronicarium(nouveau, mapping, { entrees: [] });
  assert.strictEqual(r._rapport.ajoutes, 1);
  assert.strictEqual(r.entrees[0].source, 'chronicarium');
});

test('la categorie est trouvee n\'importe ou dans le chemin, defaut = lore', () => {
  const mapping = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, '..', 'mapping', 'chronicarium.mapping.json'), 'utf8'));
  const B = require('../src/bridge.js');
  const out = B.versChronicarium({ entrees: [
    { id: 'a', chemin: 'Categories/00 - Lore/06 - X/Y.md', titre: 'Y', texte: 't' },
    { id: 'b', chemin: 'Dreamwalkers Full Lore/20 - Lieux / Z.md', titre: 'Z', texte: 't' },
    { id: 'c', chemin: 'lore_fichier.md', titre: 'F', texte: 't' }
  ] }, mapping);
  assert.strictEqual(out.documents_lore.length, 2);
  assert.strictEqual(out.lieux.length, 1);
});

test('les documents pragmatiques ne sortent pas vers Chronicarium', () => {
  const mapping = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, '..', 'mapping', 'chronicarium.mapping.json'), 'utf8'));
  const out = require('../src/bridge.js').versChronicarium({ entrees: [{ id: 'r', chemin: 'Categories/00 - Lore/06 - X/Repères archipel.md', titre: 'Repères archipel', texte: 't' }] }, mapping);
  assert.strictEqual(Object.values(out).flat().length, 0);
});
