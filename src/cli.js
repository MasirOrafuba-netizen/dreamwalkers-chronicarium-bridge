#!/usr/bin/env node
'use strict';
const fs = require('fs'), path = require('path');
const B = require('./bridge');
const [, , cmd, entree, sortie, ...flags] = process.argv;
const mapPath = (flags.find(f => f.startsWith('--mapping=')) || '').slice(10) || path.join(__dirname, '..', 'mapping', 'chronicarium.mapping.json');
if (!['vers-chronicarium', 'depuis-chronicarium'].includes(cmd) || !entree || !sortie) {
  console.log('Usage: node src/cli.js vers-chronicarium|depuis-chronicarium <entree.json> <sortie.json> [--include-secret] [--mapping=fichier]');
  process.exit(1);
}
const lire = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const mapping = lire(mapPath);
let res;
if (cmd === 'vers-chronicarium') res = B.versChronicarium(lire(entree), mapping, { includeSecret: flags.includes('--include-secret') });
else res = B.depuisChronicarium(lire(entree), mapping, fs.existsSync(sortie) ? lire(sortie) : null);
fs.writeFileSync(sortie, JSON.stringify(res, null, 2));
console.log(cmd, '->', sortie, JSON.stringify(res._rapport));
