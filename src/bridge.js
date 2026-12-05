'use strict';
/* Pont Dreamwalkers <-> Chronicarium. Sans dependance. Meme code Node et navigateur.
   Regles : on AJOUTE, on ne remplace jamais ; rien n'est perdu (champ inconnu garde dans `brut`) ;
   chaque entree garde sa provenance et son empreinte ; les secrets MJ ne sortent pas sans --include-secret. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Bridge = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  const SECRET_RE = /(mj only|secret|strictement non partag|🔐|🔒)/i;
  const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
  const hash = o => { const s = JSON.stringify(o); let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); };

  /* La categorie est le premier segment du chemin qui figure dans le mapping (le vault peut etre sous "Categories/", "Dreamwalkers Full Lore/", etc.).
     A defaut, mapping.categorie_par_defaut : le perimetre de lore_complet est du lore MJ. */
  function categorieDe(entry, mapping) {
    const segs = String(entry.chemin || '').split('/').map(x => x.trim());
    const cats = (mapping && mapping.categories) || {};
    const trouve = segs.find(x => Object.prototype.hasOwnProperty.call(cats, x));
    if (trouve) return trouve;
    return (mapping && mapping.categorie_par_defaut) || segs[0];
  }
  function estSecret(entry) { return !!entry.secret_mj || SECRET_RE.test(entry.chemin || '') || SECRET_RE.test(entry.titre || ''); }

  /* Dreamwalkers {entrees:[...]} ou {<categorie>:[...]} -> liste plate d'entrees */
  function aplatirDreamwalkers(json) {
    if (Array.isArray(json.entrees)) return json.entrees;
    const out = [];
    Object.keys(json).forEach(k => { if (Array.isArray(json[k])) json[k].forEach(e => out.push(e)); });
    return out;
  }

  /* Dreamwalkers -> Chronicarium : une cle par categorie Chronicarium, selon mapping/chronicarium.mapping.json */
  function versChronicarium(json, mapping, opts) {
    opts = opts || {};
    const res = {}, exclus = { secret: 0, sansCategorie: 0 };
    aplatirDreamwalkers(json).forEach(e => {
      if (estSecret(e) && !opts.includeSecret) { exclus.secret++; return; }
      if ((mapping.exclus_titres || []).indexOf(e.titre) !== -1) { exclus.pragmatique = (exclus.pragmatique || 0) + 1; return; }
      const cible = mapping.categories[categorieDe(e, mapping)];
      if (!cible) { exclus.sansCategorie++; return; }
      const champ = mapping.champs;
      const item = {};
      item[champ.nom] = e.titre;
      item[champ.texte] = e.texte;
      item[champ.id] = e.id;
      item[champ.origine] = { dreamwalkers: { chemin: e.chemin, document: e.document, date: e.date, empreinte: e.empreinte || hash(e) } };
      (res[cible] = res[cible] || []).push(item);
    });
    Object.defineProperty(res, '_rapport', { value: exclus, enumerable: false });
    return res;
  }

  /* Chronicarium -> Dreamwalkers (format local {entrees:[...]}), additif : fusionne dans `existant` sans rien ecraser */
  function depuisChronicarium(json, mapping, existant) {
    const inverse = {};
    Object.keys(mapping.categories).forEach(k => { inverse[mapping.categories[k]] = inverse[mapping.categories[k]] || k; });
    const base = existant && Array.isArray(existant.entrees) ? existant : { schema: 'dreamwalkers-entrees/1', entrees: [] };
    const vus = new Set(base.entrees.map(e => e.empreinte));
    const champ = mapping.champs;
    let ajoutes = 0, doublons = 0;
    Object.keys(json).forEach(cat => {
      if (!Array.isArray(json[cat])) return;
      json[cat].forEach(it => {
        if (!isObj(it)) return;
        const orig = it[champ.origine] && it[champ.origine].dreamwalkers;
        const titre = it[champ.nom] || '';
        const e = {
          id: it[champ.id] || 'chronicarium-' + hash([cat, titre]),
          chemin: orig ? orig.chemin : (inverse[cat] || cat) + ' / ' + titre,
          titre, source: 'chronicarium', document: orig ? orig.document : cat,
          date: orig ? orig.date : null, texte: it[champ.texte] || '', wikilinks: [],
          brut: it
        };
        e.empreinte = orig ? orig.empreinte : hash([e.chemin, e.texte]);
        if (vus.has(e.empreinte)) { doublons++; return; }
        vus.add(e.empreinte); base.entrees.push(e); ajoutes++;
      });
    });
    Object.defineProperty(base, '_rapport', { value: { ajoutes, doublons }, enumerable: false, configurable: true });
    return base;
  }

  return { versChronicarium, depuisChronicarium, aplatirDreamwalkers, estSecret, hash };
});
