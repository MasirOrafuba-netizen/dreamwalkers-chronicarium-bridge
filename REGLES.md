# La Donne — règles de référence (v11, 4 décembre 2026)

**Ce document est la seule source de vérité.** Le moteur (`laDonneEngine.js`) l'applique, et `test.js` le vérifie règle par règle.
Toute nouvelle règle passe d'abord ici ; un assistant qui change le code sans changer ce document fait échouer les tests.

Les décisions de Samir sont marquées ✅ (date). Les choix faits par défaut et à confirmer sont marqués ❓.

---

## 1. Les 6 enseignes ✅ (4/12)

| Enseigne | Caractéristique | Domaine |
|---|---|---|
| ⚔️ Épées | FOR | violence, contrainte, tranchant |
| 🦯 Bâtons | DEX | célérité, discrétion, esquive, précision |
| 🛡️ Boucliers | CON | protection, endurance, ancrage, résistance au Rejet |
| 🪙 Deniers | INT | logique du plan, analyse, structures |
| 📜 Parchemins | SAG | perception onirique, érudition, liens d'âme |
| 🍷 Coupes | CHA | charme, présence, illusions |

L'enseigne **majeure** est celle de la meilleure caractéristique, la **mineure** celle de la deuxième. L'ordre des suivantes est fixé à la création du personnage : gagner une enseigne est un choix et un moment de roleplay.

## 2. Le deck et la progression (niveaux 1 à 20) ✅ (4/12)

Les niveaux suivent la dernière version officielle de D&D, le **SRD 5.2.1** (règles 2024, appelées « 5.5e » depuis mars 2026). Les nouvelles enseignes arrivent au début de chaque tier D&D (niveaux 5, 11 et 17).
La progression du deck vient du document « Symbiose orientée Dreamwalkers ».

| Niveau | Enseignes | Contenu ajouté | Bonus de maîtrise D&D |
|---|---|---|---|
| 1 | 2 (majeure + mineure) | cartes 2 à 7 dans les deux (12 cartes) | +2 |
| 2 / 3 / 4 | 2 | les 8, puis les 9, puis les 10 | +2 |
| 5 | 3 | 3ᵉ enseigne, 2 à 7 | +3 |
| 6 / 7 / 8 | 3 | ses 8, 9, 10 | +3 |
| 9 – 10 | 3 | ❓ rien (voir §9) | +4 |
| 11 | 4 | 4ᵉ enseigne, 2 à 7 | +4 |
| 12 / 13 / 14 | 4 | ses 8, 9, 10 | +4 / +5 / +5 |
| 15 – 16 | 4 | ❓ rien (voir §9) | +5 |
| 17 | 5 | 5ᵉ enseigne, 2 à 10 | +6 |
| 18 | 5 | ❓ rien (voir §9) | +6 |
| 19 – 20 | 6 | 6ᵉ enseigne, 2 à 10 : deck intégral, 54 cartes | +6 |

Chaque deck contient en plus **1 carte Totem** (§6). La main est **toujours de 5 cartes**. Quand la pioche est vide, la défausse est mélangée et devient la nouvelle pioche.

**Coïncidence utile :** les paliers du bonus de maîtrise D&D (niveaux 1-4, 5-8, 9-12, 13-16, 17-20) ont les mêmes bornes que les paliers de l'Atout (§4).

## 3. La donne : 3 + 3 ✅ (4/12)

1. Le MJ retourne un **Atout** (1 à 21) et fixe un **SR** (2 à 10).
2. Le joueur pose **1 à 3 cartes de sa main** sur **son tapis**.
3. Les autres peuvent y ajouter **jusqu'à 3 cartes de soutien** (« j'assure tes arrières ») :
   - **carte d'un allié** : il la prend dans sa propre main (et repioche aussitôt pour revenir à 5). Elle est **éphémère** et ciblée, et retourne dans **la défausse de celui qui l'a donnée** après la donne. Un Totem ne se donne pas : il reste lié à son porteur ;
   - **carte terrain** (deck commun du MJ) : elle a sa propre **durée** et sa propre **portée**. Permanente, elle reste sur le tapis et compte à chaque donne jusqu'à ce qu'on la retire ; éphémère, elle part avec la donne. Si sa portée est une zone, le MJ la pose sur chaque tapis concerné.
4. Les cartes posées (au plus 6) se lisent comme **une seule main** (§4).
5. Le joueur repioche jusqu'à 5 cartes.

On ne fait **jamais** une grande combinaison seul : avec 3 cartes, le mieux possible est un Brelan, et à 2 enseignes (niveaux 1 à 4) un Brelan est impossible sans soutien. La table doit jouer ensemble.

## 4. Les mains, classées par probabilité ✅ (4/12)

L'ordre est celui de la **rareté réelle** dans les decks La Donne : une donne de 6 cartes tirée au hasard (simulation de 400 000 donnes par cas, refaite le 4/12).

| Rang | Main | Donne de 6 c., niveau 8 (3 enseignes) | niveau 20 (6 enseignes) |
|---|---|---|---|
| 1 | Hauteur seule | — | — |
| 2 | Paire | 79 % | 85 % |
| 3 | Double paire | 23 % | 28 % |
| 4 | Brelan | 6,1 % | 12,6 % |
| 5 | Quinte (5 valeurs qui se suivent) | 6,0 % | 4,8 % |
| 6 | Full (brelan + paire) | 1,6 % | 3,6 % |
| 7 | Carré | — | 0,6 % |
| 8 | Quinte flush (quinte de la même enseigne) | 0,1 % | ≈ 0 % |

Le Carré est donc **plus fort** que le Full. « 3 cartes ou plus de la même enseigne » n'est pas une main : c'est un **bonus thématique** que le MJ raconte.
Le Totem ne compte pas dans la combinaison.

## 5. L'Atout : 6 paliers ✅ (4/12)

| Atout | Tâche | Il faut au moins |
|---|---|---|
| 1 – 4 | facile | une Paire **de valeur ≥ SR** (ou toute main supérieure) |
| 5 – 8 | normale | Double paire |
| 9 – 12 | complexe | Brelan |
| 13 – 16 | difficile | Quinte |
| 17 – 20 | héroïque | Full |
| 21 | impossible | Quinte flush 6-7-8-9-10 |

« Au moins » se lit dans l'ordre du §4 : un Carré passe partout sauf au palier 21.
**Le Fou** n'a aucune mécanique ✅ (4/12) : c'est seulement une référence narrative.

### Degrés de réussite
| Résultat | Quand |
|---|---|
| **Fiasco** | un 2 posé « à cru » : la donne contient un 2 et aucune combinaison (hauteur seule) |
| **Succès partiel** | hauteur seule sans 2 : l'action passe avec une faille (1 dégât) |
| **Échec** | une combinaison, mais insuffisante pour le palier |
| **Succès net** | réussi avec une Paire |
| **Succès majeur** | réussi avec Double paire, Brelan ou Quinte |
| **Succès critique** | réussi avec Full ou Carré |
| **Triomphe** | réussi avec une Quinte flush |

**Dégâts en cas de succès :** le rang de la main (Paire 2 … Quinte flush 8) + le bonus d'arme.

## 6. Le 2 maudit et le Rejet

- Une donne qui contient au moins un 2, qu'il vienne de soi ou d'un soutien, ajoute **+1 au Rejet du plan**.
- Un 2 « à cru » déclenche un **fiasco** (§5).
- **Trixelle** (Totem de Kael, type *Régulateur*) : posée dans la donne, elle **annule le fiasco**. Le +1 Rejet reste.
- **Le Carré et la Quinte font baisser le Rejet** (décision de Samir, confirmée le 07/12/2026), comme un contournement du pare-feu du plan : une donne dont la main est une Quinte, un Carré ou une Quinte flush retire **1 au Rejet** (valeur par défaut). Le Rejet ne descend jamais sous 0. Si la même donne contient aussi un 2, les deux s'annulent.

## 7. Les Totems

| PJ | Totem | Type | Effet dans le moteur |
|---|---|---|---|
| Kael | Trixelle | Régulateur | annule le fiasco (§6) |
| Milo | Mitch G. Frog | Tampon de deck | effet raconté par le MJ (échange de cartes) |
| Squall | Thousand Froggies | Ancre | effet raconté par le MJ |
| Skipp | Lame de Lang'pendu | Ego | effet raconté par le MJ ; avec un 2, l'arme prend le contrôle |

Les effets racontés seront automatisés plus tard, avec le système de **titres** et les bonus de roleplay.

## 8. La Cour (PNJ)

Les figures (Valet, Cavalier, Dame, Roi, As) **ne sont jamais dans le deck d'un joueur** : ce sont les PNJ. Couleur = faction, valeur = puissance.
**Décision de Samir (07/12/2026) : la figure est le rang (le niveau) du PNJ.**
**Décision de Samir (07/12/2026) : les factions de la Cour suivent les 6 enseignes du §1** (Épées, Bâtons, Boucliers, Parchemins, Deniers, Coupes).
*Les anciens PNJ à 4 couleurs sont rangés selon le **domaine** de chaque enseigne (§1), pas par une correspondance de couleurs (Proposé, veto PNJ par PNJ) : Garde de fer, Maître Puisatier, Ancien de l'atelier → Boucliers (protection, endurance, ancrage) ; Égorgeur de brouillard, Briseur d'atelier, Avatar corrompu → Épées (violence, contrainte, tranchant) ; La Veuve noire → Bâtons (discrétion, précision) ; Tisseur de rêve, Chantreuse du plan → Coupes (charme, présence, illusions). Parchemins : aucun PNJ pour l'instant.*
**Décision de Samir (07/12/2026, 02h06) : les Deniers sont les PNJ neutres, les commerçants** (jamais des ennemis de rencontre).

## 10. États des pions (repris de la V8)

Six états **cumulables** (un pion peut en avoir plusieurs) : En garde, Sonné, Caché, Blessé, Hiver, Engagé. Le MJ les pose et les retire.
Pour l'instant ce sont des **marqueurs** : ils n'ont aucun effet automatique, le MJ les applique de vive voix (voir §9).
Le MJ fait avancer les **tours** dans l'ordre des pions sur la scène ; quand le tour revient au premier pion, une nouvelle **manche** commence.

## 9. Points encore ouverts ❓

1. ~~**Figures dans les decks hauts niveaux.**~~ **Tranché par Samir le 07/12/2026** : les figures sont des PNJ, jamais dans les decks des joueurs ; la figure est le rang (le niveau) du PNJ. Les niveaux 9-10, 15-16 et 18 n'ajoutent pas de cartes et restent réservés aux **titres** homebrew.
2. **Évolution du 2** (fissure, ancre, matrice, résonance) : marquée « optionnelle » dans Symbiose. **Par défaut, seule la Fissure (fiasco) s'applique.**
3. **Un 2 isolé à côté d'une combinaison** (par exemple 2 + paire de 7) : le PDF parle de fiasco, le moteur actuel non. **Par défaut, pas de fiasco.**
4. ~~**Factions de la Cour** en 6 enseignes.~~ **Tranché par Samir le 07/12/2026** : 6 enseignes (voir §8).
5. **Système de titres** et bonus de roleplay : à concevoir.
6. **Effets des états** (§10) : par exemple, Sonné = une carte de moins dans la donne ? Caché = invisible sur la TV ? Pour l'instant, aucun effet automatique.

---
*Contient des éléments du System Reference Document 5.2.1 de Wizards of the Coast LLC, disponible sur https://dnd.wizards.com/resources/systems-reference-document, sous licence Creative Commons Attribution 4.0 International (https://creativecommons.org/licenses/by/4.0/legalcode).*
