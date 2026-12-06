# La Donne à l'écran, skins des decks, mini-jeux (mode « Mario Party »)

G.S.M. Next Gen V1 · 5 décembre 2026, soir · tout ce qui est nouveau reste **Proposé** (veto de Samir)

## 1. La Donne dans le jeu

**Règles : REGLES.md v11 fait foi.** Le G.S.M. v2.5 utilisait un ancien moteur (La Donne v7.1) qui ne suivait plus les règles du 4/12. Exemples : palier 13-16 « Carré » au lieu de « Quinte », Valets et Dames dans les decks, 3 cartes tirées au hasard sans choix du joueur. Le moteur v11 de `dreamwalkers/laDonneEngine.js` est maintenant traduit ligne à ligne (`gsm/ladonne.py`). Il tire les mêmes cartes que la version JavaScript pour une même graine, et les règles de `test.js` passent (`gsm/tests_ladonne.py`). L'ancien moteur est gardé en réserve (`ladonne_v7.py`).

**Ce qui se passe en combat (La Donne activée par défaut, le MJ peut repasser en classique) :**
1. Le héros choisit « Attaquer » puis sa cible : un Atout (1 à 21) est retourné, le palier et la main exigée s'affichent, avec le SR (2 par défaut).
2. Le joueur choisit **1 à 3 cartes de sa main de 5** sur son téléphone (ou à la régie).
3. Les autres joueurs **prêtent jusqu'à 3 cartes** depuis leur propre téléphone (« j'assure tes arrières »).
4. Les cartes terrain posées par le MJ comptent dans le soutien. Les permanentes restent sur la table, les éphémères partent avec la donne.
5. « Abattre » : lecture de la main (§4), palier (§5), degré de réussite, dégâts = rang de la main + arme. Un 2 dans la donne fait monter le Rejet. Un 2 posé à cru donne un fiasco.
6. Défausse et repioche : chacun revient à 5 cartes, y compris celui qui a prêté.

**Enseignes (§1) selon D&D :** l'ordre des 6 enseignes suit les 6 caractéristiques du personnage. Ces caractéristiques viennent du tableau officiel « Standard Array by Class » du SRD 5.2.1, plus les bonus de race. Exemples : Guerrier humain = Épées puis Bâtons ; Magicien elfe = Deniers puis Bâtons ; Clerc nain = Parchemins puis Boucliers.

**Qui voit quoi (règle 5 du CLAUDE.md) :**
- **TV :** l'Atout, le tapis (cartes posées, soutiens, terrain) et le dos des cartes de la main, jamais leur face.
- **Téléphone :** le joueur ne voit que sa main.
- **Régie MJ :** elle voit tout.

**Boutons MJ :** SR, « Retourner un autre Atout », « Poser une carte terrain », « Retirer les cartes terrain », skin de chaque deck.

**À valider par Samir :**
- **Ordre des enseignes sans tableau officiel :** l'Artificier (hors SRD) et les 3 classes magitek (Proposé) n'ont pas de tableau. Ces 4 classes gardent l'ancien ordre du v2.5.
- **Compagnons :** ceux joués par le moteur posent eux-mêmes leur meilleure combinaison, sans soutien.
- **Ennemis :** ils restent en résolution classique (la Cour en cartes n'est pas encore écrite, §8-§9).
- **Portée des cartes terrain :** « ciblée » ou « zone » n'est pas encore distinguée ; une carte terrain posée compte pour la donne suivante.

## 2. Les cartes

**Deck de base (corrigé le 6/12) :**
- Faces et cartes terrain sur **les gabarits vierges de Samir**, « Planche 1 à 9 » et « Planche 10 » (Drive, Squall/Prototype) : cadre marin, chiffre en coin, ronds vides.
- Les ronds sont remplis par l'enseigne (icône game-icons.net, CC-BY 3.0, à sa couleur).
- Au centre, le contenu du « deck à imprimer A4 » : enseigne, son domaine, « MAUDIT » sur les 2.
- **Atouts (corrigé le 6/12) :** tarot **à jouer** (Tarot Nouveau), pas le tarot divinatoire : ni nom d'arcane ni symbole. Chiffre arabe en coin et au centre, dessin tête-bêche comme les vrais atouts de tarot, bandeau avec la tâche et la main exigée (REGLES v11). Rendu bien distinct des cartes 2 à 10 des joueurs.
- **Dos :** Kenney Boardgame Pack (CC0) en attendant un dos de Samir.
- **Mitch (corrigé le 6/12, 06h10) :** ses cartes montrent **sa grenouille, celle fournie par Samir** (« Forme monture (visible par le groupe) », handout Mitch G Frog). Une monture, on monte dessus : **selle vide et libre pour Milo**, seulement **l'excédent** de bagages derrière la selle (couverture roulée, coffre, tapis, cor, poêle). Milo garde sur lui sa vielle à roue, son épée et sa dague. Ni la forme chapeau-canne (Milo seul), ni le Couatl.

**Skins (Drive de Samir)** : modèle = « Squall - Planche 1 à 9 - Couleur » : cadre au trait, sprite en couleur sur fond sombre, ronds pour l'enseigne.

| Deck | Source | État |
|---|---|---|
| Squall | planches couleur 1-9 et 10 ; dos par enseigne (Épées, Bâtons, Boucliers, Deniers) | utilisé tel quel ; **manquent** les dos Parchemins et Coupes (le tableau peint « Squall dos deck » sert en attendant) |
| Kael Vent des Cimes (Antoine) | planche au trait 1-9 + dos « Kael & Trixelle » + sprites couleur | finalisé sur le modèle Squall ; le 10 reprend le 9 (la planche va de 1 à 9) |
| Milo (Oscar) | planche au trait 2-10 + sprites couleur | finalisé sur le modèle Squall |
| Trixelle | planche « Deck Joker Trixelle » 2-10 + sprites « Mode Automne » | finalisé ; petites bavures d'ailes au découpage des sprites |
| Mitch G. Frog | planche au trait 2-10 + sa grenouille monture du handout, selle libre, excédent derrière la selle | finalisé |
| Skipp (Ewan) | sprites couleur | **pas de planche de deck dans le Drive** : à créer |
| Squall 2.0 | planche au trait 2-10 | non utilisée tant que tu n'as pas choisi entre Squall couleur et Squall 2.0 |

Les planches Valets / Valet (Jacks) / Cavaliers (dossier Squall/Prototype) sont des figures : REGLES §8 les réserve à la Cour (PNJ), donc pas dans un deck joueur.

**Inventaire complet des 6 personnages (Drive perso + partagé) :**
- **Squall (Eric) :** fiche D&D (xml, pdf, mht), grimoire druide, sprites, planches, dos, « Le Vogue Froggy - Joker Squall », vidéos Frog 1 à 4 (Thousand Froggies), lore connu.
- **Kael Vent des Cimes (Antoine) :** dossiers Antoine et Lore connu, `_Kael.docx`, feuille perso, « Création Kael », « Rêve kael », alphabet runique, illustrations Kael & Trixelle (4).
- **Trixelle :** fiche PNJ (+ secret MJ), `_Trixelle.docx`, feuille perso, « Arbre d'évolution du Lien Éternel », sprites Mode Automne.
- **Milo (Oscar) :** background, fiche PDF, illustration ChatGPT, sprites, deck.
- **Mitch :** « MITCH G », « Projet Mitch », « Deck Caché de Mitch G », handout, fiche secret MJ, portrait peint, deck.
- **Skipp (Ewan) :** Skipp.pdf, « La Lame de Lang'pendu », photo, sprites, lore connu.

## 3. Mini-jeux pour le mode « Mario Party »

Ce que demande le mode, d'après ta consigne : un mode à part, jouable hors ligne, inclus dans le pack de base.

Ce qu'est un mini-jeu de party game : une partie courte (30 à 60 s), tout le monde joue en même temps sur son téléphone, la TV montre le classement, avec des chances égales.

Les 10 mini-jeux du G.S.M. v2.5 (`assets/minijeux/minijeux.js`, contrat commun + déclenchement par tags) :

| Mini-jeu | Verdict pour le mode Party | Pourquoi / quoi faire |
|---|---|---|
| Récolte (clicker) | **Garder** | Le mini-jeu « tape le plus vite » classique ; tourne déjà sur téléphone. Ajouter la course des scores sur la TV. |
| Timing (jauge) | **Garder, petit ajout** | Simultané et juste ; le chrono tourne sur le téléphone, donc pas de souci de Wi-Fi. Ajouter un départ synchronisé et le classement par précision. |
| Alignement (match-3) | **À améliorer** | Bon en campagne (récolte, craft). Pour la Party : 45 s, même grille de départ pour tous, meilleur score. |
| Fusion (2048) | **À améliorer** | Trop long et trop de hasard. Pour la Party : 60 s, même graine pour tous. |
| Pièges (démineur) | **À améliorer** | Solo et long. Pour la Party : champ commun, chacun son tour, celui qui touche un piège perd (« patate chaude »). |
| Séquence (Simon) | **À revoir dans Unreal** | La suite doit s'afficher en grand sur la TV (lumières, sons) ; les téléphones servent de boutons. Élimination à la première erreur. |
| Mémoire (paires) | **À revoir dans Unreal** | Tour par tour sur la TV avec les vraies cartes 3D (deck La Donne et skins) ; on vole les paires des autres. |
| Brute (combat auto) | **À revoir dans Unreal** | Pas d'action du joueur : en Party, c'est un pari (« qui gagne ? ») et le duel se joue en 3D dans l'arène avec les modèles KayKit. |
| Alchimie (Doodle God) | **Garder en campagne, pas en Party** | Recherche sans chrono ni adversaire. |
| Quête personnelle (roguelike rot.js) | **Garder en campagne, pas en Party** | Quête longue en solo, base des DLC de PNJ (Skipp et la Lame). |

**Manque pour le mode Party lui-même :**
- le plateau (cases, dés, pièces, étoiles) ;
- l'ordre des tours ;
- le choix du mini-jeu ;
- le classement final.

Briques déjà récoltées : les dés du Kenney Boardgame Pack (CC0). Les mini-jeux « garder / améliorer » réutilisent tels quels le JavaScript du v2.5 sur les téléphones : le serveur n'a qu'à servir `minijeux.js` et recevoir le résultat.

## Mini-jeux sur les téléphones (6/12, 06h18)
- **Récolte** et **Timing** (code du v2.5, gardés tels quels) sont servis par le serveur Unreal (`/minijeux.js`).
- Régie : « Mini-jeu Récolte / Timing : envoyer aux téléphones » (à tous), ou un bouton par héros tenu par un téléphone ; « Annuler les mini-jeux en cours ».
- Le jeu s'ouvre sur le téléphone. Le résultat (réussi ou raté, score, palier 0 à 3) revient à la régie et au journal.
- Aucun effet automatique sur la partie : c'est le MJ qui décide quoi en faire.

## Mode Party : le donjon en 5 cases en jeu de plateau (6/12, 06h50, Proposé)
Le plateau façon vrai Mario Party (06h35) est **abandonné** : Samir veut un « donjon en 5 cases » en jeu de plateau, sur le modèle du jeu mobile Rogue Legend.
- **1 plateau = 1 quête principale + quêtes secondaires + PNJ**, une thématique par île de l'archipel (repères : 1 Naufrage, 2 Gobelins, 3 Skavens, 4 Gobenains, 5 draco-végétal, 7 Fourmis Draconiques). Écran titre : « Donjon en 5 cases (jeu de plateau, Proposé) », puis choix du plateau.
- **Quête principale :** les 5 étapes de Johnn Four (entrée et gardien, énigme ou rôle, piège ou contretemps, climax, récompense ou révélation), posées sur les cases 4, 8, 12, 16 et 20 ; on s'arrête sur chacune.
- **Déplacement :** pas de dé (le Marcherêve les rejette) : on tire une carte du Deck de la fortune et on avance de sa valeur divisée par deux. Un 2 ne fait pas avancer et fait monter le Rejet.
- **Les cases :** Défi (épreuve en mini-jeu sur les téléphones), Loot, Destin, PNJ (le MJ joue la scène), Quête (une quête secondaire du plateau), Repos (+25 % des PV).
- **Les piles :** Salle, Défi, Loot, Destin, cartes 2 à 10 des 4 couleurs classiques, avec le tableau de « Résonance Onirique » (couleur = de quoi il s'agit, chiffre = ampleur ; DD et rareté selon ses tranches).
- **Quête secondaire :** accomplie quand le groupe tire un Loot de sa couleur ; elle rapporte un Loot de plus.
- **PNJ :** pris dans le lore (Capitaine du Rayon de l'Aube, Maelis la Rouge, Roi des Brumes ; Zerin, Hilda, Dorga, Thorgrim, Shara ; Kryss, Velrith, Zhar'Kal ; clans draco-végétaux ; gobelins du Gouffre des Racines). Les Skavens n'ont pas encore de lore : PNJ inventés et marqués Proposé.
- **À valider par Samir :** tout le bloc ci-dessus est Proposé (voir TO-DO-NEXT).
