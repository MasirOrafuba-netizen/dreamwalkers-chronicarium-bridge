# Audit : hauteur, nage, vol, tailles et créatures intangibles (tout par tags)

G.S.M. Next Gen V1 · 5 décembre 2026 · statut : **Proposé** (veto de Samir, ligne par ligne)

Principe gardé : une seule mécanique. Un terrain porte des tags, une unité porte des tags, une fonction décide (`gsm/deplacement.py`). Le MJ bascule entre « Déplacement : v2.5 » (règles actuelles, à l'identique) et « Déplacement : tags (Proposé) ». Un second bouton active « Hauteur au combat ».

## 1. Ce que font les quatre références

| Jeu | Hauteur | Eau | Vol / flottement | Ce qu'on garde |
|---|---|---|---|---|
| Final Fantasy Tactics | Chaque case a une hauteur ; la stat **Saut** dit quelle marche on peut franchir ; « Ignorer la hauteur » lève la limite | Profondeur par case : à 2 on ne peut plus agir, à 4 on ne peut pas entrer ; « Nage » traite toute eau comme profondeur 1 ; « Marche sur l'eau » la traite comme du sol | « Vol » passe au-dessus des obstacles et des ennemis ; « Flottement » plane à 1h du sol | Saut comme tag (`saut:N`), profondeur, nage, marche sur l'eau, vol, flottement |
| Vandal Hearts | Cartes 3D à marches et murs ; d'en haut, on frappe plus fort et on tire plus loin | Cases d'eau souvent infranchissables | Unités volantes (Hawknight) ; les arcs sont forts contre elles | Bonus de dégâts en hauteur, portée des arcs en hauteur |
| Shining Force | Pas de hauteur | Unités aquatiques rapides dans l'eau | Types de déplacement : sol, vol (ignore le terrain et son bonus de défense), flottement (ignore le terrain mais garde son bonus) | Le *type de déplacement* comme tag, distinct du bonus de terrain |
| Fire Emblem | Pas de hauteur (sauf Radiant Dawn) | Mer franchissable par certains seulement | Volants : coût 1 partout, mais **arcs efficaces** (×1,5) contre eux | Table de coûts par groupe de déplacement, efficacités |

## 2. Ce qu'on a pillé (open source, licences vérifiées)

| Source | Licence | Repris |
|---|---|---|
| **Lex Talionis** (moteur Fire Emblem en Python, rainlash) | MIT | La table `mcost.txt` : coût de chaque terrain pour 9 groupes (pied léger, blindé, cavalerie lourde/légère, régulier, mage, volant, agile, aquatique). Recopiée colonne par colonne dans `LT_MCOST`. |
| **godot-tactical-rpg** (Rodrigo Maureira Contreras) | MIT | Le principe : une case voisine n'est atteignable que si l'écart de hauteur ≤ Saut. |
| **D&D 5e SRD** | CC-BY-4.0 | Tailles (minuscule → gigantesque) et place occupée (grand = 2×2, énorme = 3×3) ; seules des tailles très différentes partagent une case ; l'intangible traverse créatures et obstacles comme un terrain difficile sans pouvoir s'y arrêter. |
| **Battle for Wesnoth** | GPL | Rien copié (licence incompatible avec un projet fermé) ; idée seulement : un « type de déplacement » partagé par beaucoup d'unités évite de tout régler unité par unité. |
| Déjà en place | | Personnages et décors **KayKit** (CC0), moteur **La Donne** (le tien). |

## 3. Les tags

**Terrain** (dans `TERRAIN`) : `sol`, `normal`, `route`, `foret`, `couvert`, `colline`, `eau`, `profonde`, `montagne`, `falaise`, `abri` + une hauteur `h`.
Carte actuelle : prairie, chemin, village, forêt à 0 ; colline du Gouffre à 2 ; eau à -1 ; montagne à 6.

**Unité** :

| Tag | Effet |
|---|---|
| `marche` (défaut) | Coûts du groupe « régulier » |
| `monte`, `blinde`, `mage`, `agile`, `aquatique` | Choisit la colonne Lex Talionis correspondante |
| `vol` | Coût 1 partout, ignore la hauteur, peut finir sur l'eau |
| `flotte` | Survole l'eau (hauteur 0, coût 1), respecte la hauteur et les falaises |
| `nage` | Eau profonde à 2 points, peut s'y arrêter |
| `marche_eau` | Eau à 1 point comme du sol |
| `intangible` | Traverse créatures et obstacles (2 points), jamais les falaises, ne s'arrête pas dedans |
| `saut:N` | Écart de hauteur franchissable (défaut 3) ; `ignore_hauteur` lève la limite |
| `minuscule`, `petit`, `moyen` (défaut), `grand`, `enorme`, `gigantesque` | Place occupée 1×1, 2×2, 3×3, 4×4 ; le minuscule peut partager la case d'un allié |

Règle d'arrêt : on ne finit pas son déplacement dans l'eau profonde sans `vol`, `flotte`, `nage`, `aquatique` ou `marche_eau` (FFT : en profondeur 2, plus d'action).

## 4. Hauteur au combat (bouton séparé, désactivé par défaut)

- Frapper d'en haut : **+10 % de dégâts par niveau d'avance**, plafonné à +30 % ; vers le haut, -10 % par niveau (Vandal Hearts / Tactics Ogre).
- Tir courbe (portée > 1) : **+1 case de portée par 2 niveaux d'avance** (arc de FFT).
- Efficacité : le tir précis (`pierce`) fait **×1,5 contre `vol`** (arcs de Fire Emblem).

Les chiffres sont des propositions à trancher : rien n'est figé.

## 5. Tags proposés par défaut (seulement en mode tags)

Classes : paladin, pilote, associé `blinde` ; moine, roublard, voleur `agile` + `saut:4` ; barbare `saut:4` ; mages `mage` ; druide `mage` + `nage` ; familier `minuscule` + `agile` ; invocation `flotte` + `intangible` + `petit`.
Ennemis : gelée `petit` `saut:1` ; loup `agile` `saut:4` ; gobelin `petit` `agile` ; squelette `nage` (ne respire pas) ; ogre `grand` `saut:2`.

## 6. État et vérifications

- Fait dans le code : `gsm/deplacement.py`, branché sur le combat en grille (déplacement des héros, trajet des ennemis, portée, dégâts). Rien ne change tant que le MJ n'active pas les boutons.
- Testé : 17 vérifications unitaires (eau, vol, nage, flottement, forêt, mage, intangible, falaise, saut, grand, ennemi, minuscule, bonus) + 6 parties complètes en grille avec tags et hauteur + les 36 parties v2.5 inchangées.
- Reste à faire : hauteurs visibles dans la carte 3D (relief), éditeur de tags dans la régie, cartes de combat dédiées avec vraie verticalité (falaises, escaliers, toits).

## 7. Moisson open source et angles morts (5 décembre 2026, soir)

### Déjà branché dans le jeu
| Ressource | Licence | Où ça sert |
|---|---|---|
| KayKit Adventurers + Skeletons + Dungeon (Kay Lousberg) | CC0 | Héros, squelettes, décor, 79 animations communes |
| Quaternius (monstres animés : gelée, loup, gobelin, squelette, chauve-souris, dragon, grenouille, rat, serpent, araignée, guêpe) | CC0 | Ennemis ; leur taille est maintenant mesurée et corrigée automatiquement à l'écran |
| Kenney Fantasy UI Borders | CC0 | Fenêtres façon Final Fantasy (bleu dégradé, cadre clair) |
| game-icons.net | CC-BY 3.0 (créditer les auteurs) | Icônes du menu de combat |
| **Kenney Particle Pack** (nouveau) | CC0 | Éclats de coup, étoile de coup critique, tourbillon de soin, cercle magique, fumée de K.O., lumière de niveau |
| **D&D 5e SRD 5.1** via 5e-database (nouveau) | CC-BY 4.0 (contenu) + MIT (base) | `gsm/bestiaire_srd.py` : 334 monstres traduits en tags (taille, vol, flottement, nage, aquatique, intangible). Exemples : Fantôme = moyen + flotte + intangible ; Requin = grand + aquatique ; Aigle géant = grand + vol |

### Récolté, prêt, pas encore branché
| Ressource | Licence | Usage prévu | Pourquoi pas encore |
|---|---|---|---|
| Cartes à jouer domaine public / CC0 | CC0 | Afficher les mains de La Donne en vraies cartes à l'écran | La correspondance enseignes ↔ cartes est une règle : à Samir de la valider (REGLES.md fait foi) |
| Polices Cinzel, MedievalSharp, Almendra, Press Start 2P | OFL | Textes du jeu | Unreal demande une conversion de police hors ligne : à faire à la prochaine étape |
| Quaternius Universal Animation Library, packs nature et donjon | CC0 | Plus d'animations, décors | Taille du téléchargement |

### Angles morts repérés
1. **Le son** : aucun bruitage ni musique dans la version Unreal. Le CLAUDE.md de Dreamwalkers prévoit bruitages + musique Suno à la régie. Sources CC0 repérées : Kenney Audio (RPG Audio, Impact Sounds, Interface Sounds).
2. **Les cartes de La Donne** ne s'affichent qu'en texte flottant (« 7C 7P … ») : il manque de vraies cartes à l'écran.
3. **Aucun .exe autonome** : sans Visual Studio, le jeu tourne dans l'éditeur Unreal (mode Simuler). Fabriquer un exécutable demande d'installer Visual Studio (gratuit).
4. **Correspondance ennemis GSM ↔ fiches SRD** (`CORRESPONDANCE_GSM`) : Gelée = vase grise, Chef gobelin = hobgobelin… **Proposé**, veto ligne par ligne.
5. Le tag `mv:N` (vitesse SRD en cases) est seulement affiché : il ne change aucune règle tant que Samir ne l'a pas validé.
