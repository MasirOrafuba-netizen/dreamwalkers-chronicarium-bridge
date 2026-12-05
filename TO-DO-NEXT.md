# TO-DO-NEXT (Dreamwalkers / La Donne / G.S.M.)

Mis a jour : 2026-12-05 15:12 (Europe/Paris). Regle permanente : a chaque etape, ce fichier est remis a jour sur Drive et sur Git.

## Principe de fond
Rester bienveillant et DOCUMENTE (tout est grave dans les docs). Le joueur se joue lui-meme dans un corps local, ses savoir-faire sont permanents. Deux couches : tag invisible = effet reel, tag visible = habillage local (tisane, pierre, tarot, blason, rune, poupee...). Tout ce qui est nouveau reste "Propose" tant que Samir n'a pas valide (veto nom par nom).

## Cadre actuel (2026-12-05 14:50)
Beta test maison : serveur prive et local, noms officiels D&D conserves. Version commerciale (noms originaux, base SRD CC-BY-4.0, Artificier hors SRD donc non reutilisable tel quel) = plus tard. Depot GitHub a passer en prive.

## Decide (a ne pas rediscuter)
- Paliers : kawaii 9-14, soft16 (gore/sang, KO seulement, aucune mort de PNJ), mature18 (violence), mode Cauchemar (mort permanente, PNJ meurent sauf tag public "plot armor").
- Aucun contenu sexuel ou pornographique, nulle part (limite de Claude).
- Mode adulte public. Adulte : on ressuscite tant qu'un membre est vivant a la fin de la scene. Cauchemar : mort permanente.
- Ombres : en adulte et cauchemar, mourir = devenir Ombre (non physique, pouvoirs deformes). Perdre l'Ombre = fin du personnage, nouveau personnage (generateur).
- Compte enfant : QR genere a la creation du compte du mineur, parents seuls ont l'acces complet + boutons d'alarme. MJ enfant verrouille en kawaii.
- Classes : tons d'hommage a Gintama (original, noms inedits). Deux registres : homebrew large / commercial dans les clous.

## Fait (doc Claude Docs)
"Herboristerie, plantes reelles et archetypes manquants - Propose" : toutes les sections remplies (principe, deja la, plantes, lore officiel, communaute + Breizh & Dragons, archetypes magitek, chaudron et doodle, seconde phase open source, sources). Reste a valider par Samir (veto nom par nom). A faire : lire en entier les documents vus seulement par leur titre (Scribd, Foundry, supplement 34 pages) et la fiche DMs Guild du compendium d'alchimie ; verifier la licence du Codex des Dragons ; lire Mode 4x.

## A faire (code G.S.M. v2.1)
1. (Avant mise en ligne seulement) Brancher la securite parentale : endpoints serveur (/compte, /compte/creer, /compte/verifier, /compte/liberer, /compte/verrouiller, /alarme, /parent), patchs moteur-profil.js et gsm.html, lien /parent dans le hub, puis test.
2. Rendre le mode 18+ public : mature18.js sur main, option cauchemar, retirer drapeaux explicites, retirer la ligne .gitignore et le blocage localhost du serveur.
3. Mecanique Ombre (crochet dans hit(), revive/drain), classes necromancie, generateur de personnage avec bascule d'edition.
4. Armure de scenario (plot armor) pour PNJ + menu Cauchemar.

## A faire (documentation / projet)
- Lire en entier : Artificier (PDF), Mode 4x.
- Tour des dossiers Drive partages et mails des joueurs.
- Collecte d'assets (Kenney, etc.), schema du Chronicarium, validation des noms (Orla, Lysa, Hodrik...), taches beta, prototype mini-jeu musou.
- Corriger "+-" en "±" dans le doc de donjon.

## Bilan 15:12
- FAIT v2.2 : generateur de personnage (9 races, 12 classes officielles), mini-scenario Gouffre des Racines etage 1, sauvegarde/rechargement du groupe, manette /pad connectee. Teste en navigateur, aucune erreur. Zip livre : GSM-v2.2.zip (LANCER-Windows.bat / LANCER-Mac.command).
- Reporte avant mise en ligne : securite parentale. Pas branche : Ombres, Cauchemar, plot armor, magitek.
- Docs : Herboristerie/magitek/chaudron-doodle en "Propose". Depot GitHub public (a passer en prive par Samir).

## Prochaine version : v2.3 "profondeur"
1. Test reel par Samir sur son PC + manettes, retours.
2. Ombres (mourir = devenir Ombre) et mode Cauchemar + plot armor PNJ.
3. Etage 2 du Gouffre, butin et objets de classe.
4. Magitek (Artificier officiel) comme classes jouables.
5. Chaudron et doodle (craft), herboristerie.
Avant mise en ligne (pas avant) : securite parentale (/compte, /parent, QR, alarmes), mature18 pour le public, depot prive, relecture des paliers.

## Demo jouable : livree (v2.2)
- Une partie de 20 min existe : creer le groupe, explorer, combattre, village, donjon, chef. A tester par Samir.

## Points ouverts
- Le depot GitHub a ete presente a Antoine comme "prive" alors qu'il est public : a corriger.
- Push GitHub : regle (app installee, push par git direct OK, 15:02).
- Limite honnete a rappeler : la securite parentale est une aide familiale, pas une securite dure.
