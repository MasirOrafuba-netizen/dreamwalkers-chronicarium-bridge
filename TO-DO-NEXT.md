# TO-DO-NEXT (Dreamwalkers / La Donne / G.S.M.)

Mis a jour : 2026-12-05 15:05 (Europe/Paris). Regle permanente : a chaque etape, ce fichier est remis a jour sur Drive et sur Git.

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

## Bilan 15:10
- Marche (verifie 15:08) : serveur local, jeu (/), manette (/pad), hub (/hub) repondent. Assimilateur JSON en place.
- Pas branche (volontairement reporte avant mise en ligne) : securite parentale (/parent donne 404), mode 18+ public, Ombres, generateur de personnage, plot armor.
- Docs : Herboristerie/magitek/chaudron-doodle ecrits en "Propose". Depot GitHub a jour (TO-DO-NEXT.md). Depot toujours public.

## Prochaine version : v2.2 "demo maison jouable" (corrigee 15:05)
Decision Samir : la beta se joue entre adultes. Les barrieres (securite parentale, QR, alarmes, kawaii force pour enfants) sont posees AVANT toute mise en ligne, pas avant la beta.
But : une partie complete de 20 min, sur ton PC + manettes telephone, noms officiels D&D, palette adulte disponible.
1. Generateur de personnage simple (race + classe officielles, edition au choix).
2. Boucle complete : hub, creation, exploration, combat sur grille, KO ou mort/Ombre selon le palier.
3. Un mini-scenario : Gouffre des Racines, etage 1.
4. Test reel manette telephone + corrections.
5. Ombres et mode Cauchemar si le temps le permet, sinon v2.3.
Avant mise en ligne (pas avant) : securite parentale branchee (/compte, /parent, QR, alarmes), mature18 reorganise pour le public, depot en prive, relecture des paliers.

## Demo jouable : reponse honnete
- Aujourd'hui : on peut lancer le jeu et la manette, mais pas encore une partie complete.
- Estimation (un peu plus courte sans la securite parentale) : 1 a 2 grosses sessions de travail de ma part pour v2.2, si Samir teste sur son PC entre les deux. Pas de date ferme tant que l'etape 3 n'est pas testee.

## Points ouverts
- Le depot GitHub a ete presente a Antoine comme "prive" alors qu'il est public : a corriger.
- Push GitHub : regle (app installee, push par git direct OK, 15:02).
- Limite honnete a rappeler : la securite parentale est une aide familiale, pas une securite dure.
