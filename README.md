# Pont Dreamwalkers <-> Chronicarium

Echange de JSON dans les deux sens entre le lore Dreamwalkers (format local du G.S.M.) et l'import de Chronicarium. Les donnees converties restent utilisables des deux cotes : la version locale se reconstruit a partir du JSON extrait de Chronicarium, et inversement.

## Principe
- **Additif** : on ajoute, on ne remplace jamais. Une entree deja connue (meme empreinte) n'est pas dupliquee.
- **Rien n'est perdu** : ce que Chronicarium renvoie et qu'on ne sait pas lire est garde dans `brut`.
- **Provenance** : chaque entree garde son chemin, son document, sa date et son empreinte, dans les metadonnees cote Chronicarium.
- **Secrets MJ** : les entrees marquees secret ou "MJ Only" ne sortent pas, sauf `--include-secret`. Ce depot ne contient aucun lore reel (voir `.gitignore`, dossier `data/`).

## Utilisation
```
node src/cli.js vers-chronicarium  data/lore.json     sortie-chronicarium.json
node src/cli.js depuis-chronicarium reponse-chronicarium.json data/lore.json
npm test
```
Le second appel fusionne dans `data/lore.json` s'il existe deja.

## A faire (bloquant pour l'import reel)
`mapping/chronicarium.mapping.json` contient des noms de cles provisoires. Il faut y reporter les cles exactes du fichier de schema telecharge depuis la page Assistant IA de l'univers Chronicarium, puis passer `a_confirmer_avec_le_schema_officiel` a `false`.

## Contenu
- `src/bridge.js` : conversion (Node et navigateur)
- `src/cli.js` : ligne de commande
- `mapping/` : correspondance des categories et des champs
- `schemas/` : schema d'une entree Dreamwalkers
- `examples/` : exemple fictif
- `test/` : tests
# dreamwalkers-chronicarium-bridge
