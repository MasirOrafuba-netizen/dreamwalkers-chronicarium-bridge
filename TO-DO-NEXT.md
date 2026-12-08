# TO-DO-NEXT (Dreamwalkers / La Donne / G.S.M.)

Mis a jour : 2026-12-08 01h30 (Europe/Paris). Regle permanente : a chaque etape, ce fichier est remis a jour sur Drive et sur Git.

## Dreamwalkers Épisode 1 « Wicked Road » : bêta rendu PS1/PS2 (2026-12-07, 06h15 → en cours)
Demande de Samir (06h15, avant de partir au travail) : épisode 1 jouable, rendu PS1 voire PS2, sons, effets, mini-jeux, quêtes secondaires et principale, lore des Hoods ; tuto + bac à sable épique, taverne, Route 66, cycle local, France, Blackman et Houdine, Stade de France qui dégénère, internement = fin. Branches compatibles, antagonismes de circonstance seulement.
- FAIT : jeu navigateur en un seul fichier (`dist/Dreamwalkers-Ep1.html`, 645 Ko, hors ligne). Dépôt GitHub privé `dreamwalkers-ep1`, copie sur le PC dans Projects\dreamwalkers-ep1, copie Drive.
- FAIT : rendu PS1 (320×240, sommets tremblants, textures affines, éclairage par sommet, brouillard, 15 bits tramés) et mode PS2 (640×480) dans Options.
- FAIT : 10 lieux, 6 Hoods modélisés, ~35 PNJ, combat JRPG (3 commandés + 3 en autonomie, solos liés aux instruments, Accord parfait / Final collectif), arène bac à sable, 10 mini-jeux, 11 musiques synthétisées + bruitages, sauvegardes (3 cartes mémoire + auto), manette et tactile.
- FAIT : prologue épique (niveau 40, objets officiels), chute = niveau 1 dans chaque classe + 6 instruments perdus (cohérent avec la Bêta 2.1 et « Ballad of the Dead West »).
- FAIT : joute Blackman & Houdine dont les bonnes réponses sont les vers de Samir (La Macronie · Round 2.5), mot pour mot.
- Tests : 10 lieux, 3 combats, 10 mini-jeux, tous les PNJ joués au hasard, parcours de bout en bout : aucune erreur.
- À VALIDER PAR SAMIR (tout est Proposé) : noms et lieux inventés (liste dans DOCS/SCENARIO-EP1.md) ; textes des PNJ ; difficulté ; critères de la fin idéale ; nom de la psychiatre ; le choix « Grosse caisse locomotive » / « Mille fantômes ».
- À FAIRE ENSUITE (enchaîné sans attendre) : 1) déposer ses morceaux Suno dans `music/` (le jeu les prend seul) ; 2) skins des Hoods d'après ses planches du Drive ; 3) La Donne en combat (main de 5, Atout) à la place des talents seuls ; 4) portage Unreal (GSMNextGen) du shader PS1 ; 5) Épisode 2 « The Day the Asylum Lost Its Mind » (évasion, les 7 Ombres).
- FAIT (08/12, 00h30, demande de Samir « les PNJ font cheap ») : graphismes des personnages refaits façon modèles de terrain PS1 : visages peints (yeux, sourcils, nez, bouche, barbes, moustaches, lunettes, rouge à lèvres), 9 coiffures (court, long, queue, chignon, afro, crête, rasé...), tenues détaillées (chemise, veste, costume-cravate, blouse, robe, tablier, sweat, uniforme, débardeur, armure, survêtement, fourrure), pantalons et jeans, cou, avant-bras, semelles, ombre au sol sous chaque personnage. Chaque PNJ nommé a sa tête (Dolores, Big Lou, la shérif, Blackman, Houdine...), les anonymes ont un visage tiré au sort mais toujours le même. Les Hoods : Robyn (bouc, cheveux longs, manteau de fourrure), Brakk'til (visage de construct, œil de forge), Pustule (visage de gobelin), Sire Osseux (crâne peint), les sept silhouettes aux yeux rouges. Testé : aucune erreur, tous les combats et mini-jeux repassés.
- FAIT (08/12, 01h30, Samir : « trop FF7 SD, moins de cubisme ») : corps refaits aux proportions réalistes façon FF8 / Resident Evil / Metal Gear Solid : volumes arrondis à peu de faces (torse galbé épaules-taille-hanches, bras et jambes en capsules, genoux et coudes articulés qui plient à la marche, tête ronde avec visage peint tout autour, nez, coiffures en volume, casquettes arrondies). Hoods refaits : Robyn en manteau de fourrure à revers, Brakk'til construct carré avec casque et barbe de nain, la Sirène à tête de poisson ronde avec ouïes et crête, Pustule à grosse tête et oreilles de gobelin, Sire Osseux squelette élancé avec mâchoire, Jean-Claude dragon rond avec vraies ailes, cornes et chaîne en or. Testé : aucune erreur.
- FAIT (08/12, matin, Samir : « va chercher de plus jolies briques partout, fais ton meilleur job ») : les personnages sont maintenant de vrais modèles animés avec squelette (briques libres Quaternius) : 26 mouvements (attente, marche, course, parler, attaque à l'épée, coup de poing, sort, encaisser un coup, mort, danse, bras croisés...). Les PNJ marchent, parlent, frappent et tombent pour de vrai en combat. Tenues peintes sur le corps (haut, bas, manches longues ou courtes, robe, gants, chaussures), coiffures, barbes, chapeaux et instruments accrochés à la tête et aux mains. Têtes maison gardées pour la Sirène (poisson), Pustule (gobelin), Sire Osseux (crâne), Brakk'til (construct) ; Jean-Claude reste le dragon. Décors : 102 objets libres KayKit posés dans les 10 scènes et les 6 arènes de combat (maisons médiévales à Porte de Baldur, étagères, tonneaux, chaises et torches dans la taverne, rochers et arbres morts sur la Route 66, voitures, lampadaires et feux à Dead Rock et Saint-Denis, immeubles parisiens, autel, tombes et bougies à San Jagón, piliers et cercueils dans la crypte, bureaux et armoires à Bercy). Rien de l'ancien n'est supprimé : si les briques ne chargent pas, le jeu repasse tout seul aux personnages faits main. Testé : aucune erreur (systèmes, histoire complète, partie de bout en bout). Fichier : 4,8 Mo.
- FAIT (08/12, 02h-04h, Samir : « affranchis-toi de la PS1, la tête de la Sirène, le bassin de Brakk'til, le chapeau et les cheveux de Robyn, le corps de Jean-Claude ne vont pas ») : nouveau rendu MODERNE par défaut (haute définition, vraies ombres du soleil, lumière douce calculée point par point, reflets, halo lumineux, couleurs façon cinéma, contours lissés) ; PS1 et PS2 restent au choix dans Options > Rendu. Personnages : vrais vêtements en volume (le tissu recouvre le corps et efface les muscles, ourlets, coutures, ceintures), entrejambe aplati partout, vraies coiffures et sourcils (Quaternius CC0 : cheveux longs, raie, rasés, chignon, barbe), formes plus lisses. Robyn : chapeau de mousquetaire à bord relevé et plume, cheveux longs, long manteau violet. Brakk'til : armure complète de construct (cuirasse, épaulières, ceinture, braconnière à lames sur le bassin, jambières, rune lumineuse), casque à cimier, œil de forge, oreilles d'elfe, barbe tressée. La Sirène : vraie tête de poisson sculptée (museau, lèvres, grands yeux, ouïes, nageoires, crête violette, lunettes noires), veste de survêtement et pantalon. Jean-Claude : vrai dragon animé (Quaternius, CC0) repeint en rouge et or, avec lunettes de soleil et chaîne en or. Testé : aucune erreur. Fichier : 6 Mo.
- FAIT (08/12, 05h-06h, Samir : « revérifie sur Suno, dans mon Drive et dans mes téléchargements la charte graphique et les inspirations de chaque élément et ajuste ») : relevé des visuels (PDF Bonus traxx, images taverne/aztèque, Freak'Band, pochettes Sword Coast, Fools Unleashed, Injustice League, Circus Azylum, et surtout « Diinn à la taverne » du 05/12, le plus récent, qui fait foi), consigné dans DOCS/CHARTE-GRAPHIQUE.md. Ajustements : Robyn (elfe, chapeau sarcelle à plumes sarcelle/violet/orange, manteau de brocart rouge, jabot crème, gants et bottes de cuir), Brakk'til (demi-elfe demi-nain, cheveux et barbe en bataille, armure de cuir et pièces de métal, batterie métallique), la Sirène (tête et buste de poisson, bras et jambes à écailles irisées, corset et jupe de cuir, harpe dorée, sans lunettes), Maître Pustule (gobelin vert, masque à bec de médecin de peste aux verres verts lumineux, capuche, fioles), Sire Osseux (chevalier squelette en armure d'acier cabossée, cape rouge déchirée, violon en côtes), Jean-Claude (petit dragon rouge au ventre orangé, chapeau de magicien, flûte). Instruments refaits (luth, harpe dorée, violon en os, tambour de métal, cornet, flûte).
- FAIT (08/12, 06h30, Samir : « à part Jean-Claude et Sire Osseux, nickel » ; « Sire Osseux serait l'équivalent de Lancelot », « le vœu de Lancelot, chevalier lyrique : chanter partout les louanges de la Vertu (à sa sauce, bien sûr) » ; « Pardon, Sire Osseux » ; « les proportions du dragon sont grotesques ») :
  - « Sire Osseux » est renommé « Sire Osseux » partout (jeu, scénario, charte).
  - Son vœu figure sur sa fiche, avec le modèle Lancelot.
  - Nouveau visuel de chevalier : armure, tabard aux armes de Lancelot, bassinet à plumet, cape rouge, épée longue.
  - Jean-Claude est refait en petit dragon sculpté aux vraies proportions (méthode des gabarits de proportions que tu as collée : ratios fixés d'abord, puis forme).
  - Contrôle rapide : aucune erreur.
- FAIT (08/12, 06h40-07h30, Samir : « revois toutes les images depuis novembre 2026 » ; « je ne te demande pas UN jeu, mais la retranscription la plus fidèle et aboutie possible de MON jeu, pour toujours et à jamais » ; « TOUT mon Drive, TOUT mon lore, fichiers partagés compris, Nocelum étant un plan à part ») :
  - Règle gravée (mémoire et notes du projet).
  - Bible commencée dans DOCS/BIBLE : index du Drive (1 469 fichiers), lore exporté repéré dans les Téléchargements, canon de l'épisode 1 relevé.
  - La fin de la taverne suit maintenant le storyboard de Samir (05/12) :
    - la lampe ;
    - le djinn bleu ;
    - le vœu « Fais-nous connaître dans TOUS les mondes ! » et la réponse « Accordé. À la lettre près… » ;
    - le vortex et le cri « NOS INSTRUMENTS ! ».
    - Elle remplace la « chute du ciel en feu », qui n'était pas de lui.
  - L'arrivée se fait sous une pluie de pièces : « Et bien sûr, personne n'a pris de monnaie. » La voiture est violette.
  - Le Circus Azylum suit la pochette « Unplugged Patients » : chapiteaux usés, guirlandes d'ampoules, stand de Madame Zora, automate de bonne aventure, lits d'hôpital, chamboule-tout, crépuscule cuivré.
  - L'Atelier des gabarits (proportions des Hoods), fait d'après les deux textes collés par Samir, est gardé : Proposé.
- EN COURS (priorité absolue, plusieurs séances) :
  - lire TOUT le Drive et TOUT le lore, dans l'ordre de DOCS/BIBLE/README.md ;
  - pour chaque scène, personnage, quête et dialogue du jeu, noter sa source ou « Proposé (invention de Claude) » ;
  - remplacer ce qui n'est pas de Samir par ce qui l'est.
- À TRANCHER (Samir) : Brakk'til en construct de métal (PDF 25/11, pochette Gangsta) ou en chair et cuir (taverne du djinn 05/12, retenu pour l'instant) ; le masque à bec est-il à Pustule (taverne) ou au Bourreau des Réclamations (pochettes à 7 portraits) ?
- PROPOSÉ : djinn bleu et portail vers la Route 66 dans la scène de téléportation de la taverne (d'après « Diinn à la taverne »).
- À FAIRE ENSUITE (technique, sans arbitrage) : alléger le fichier (décors à 2,5 Mo), mains encore un peu « crochues » de près, animations de sorts propres à chaque Hood.
- Désactiver les fonctions inutiles de Claude : depuis l'atelier je ne peux pas toucher aux réglages de ton appli ; c'est dans Réglages > Connecteurs / Extensions (à faire de ton côté si tu veux, rien d'urgent).
- Projet X : toujours en pause ; briques repérées (Ren'Py / Monogatari + Ink) dans DOCS/BRIQUES-OPEN-SOURCE.md.

## Decisions de Samir du 07/12 (01h00), appliquees
- La Donne D&D : les figures sont des PNJ, jamais dans les decks des joueurs ; la figure est le rang (le niveau) du PNJ. REGLES.md §8 et §9.1 (tranche).
- FAIT : Carre et Quinte (et Quinte flush) font baisser le Rejet de 1 (valeur par defaut), jamais sous 0 ; avec un 2 dans la meme donne, ils s'annulent. REGLES.md §6, moteur JS + moteur Unreal, tests OK, Unreal relance sans erreur.
- DECIDE (02h01) : factions de la Cour = les 6 enseignes, chacune avec son domaine (REGLES §1). REGLES §8, §9.4 tranche.
- FAIT (Unreal) : generateur de rencontres de la Cour (gsm/cour.py, Propose). Ecran titre > "Rencontres : classiques / la Cour (Propose)". Source : 334 monstres SRD. Faction = meilleure caracteristique du monstre (§1) ; figure = rang selon le Facteur de puissance (Valet <=1, Cavalier <=3, Dame <=6, Roi <=10, As au-dela) ; 1 a 3 monstres d'une meme faction, parfois une figure en tete. Meme difficulte que les rencontres classiques (30/30 victoires sur les deux). Teste dans Unreal : erreurs 0.
- A VALIDER PAR SAMIR : seuils des figures ; ordre des figures (REGLES dit Valet, Cavalier, Dame, Roi, As ; une note du 20/10 disait valet < cavalier < as < dames, sans Roi) ; noms des monstres en anglais (SRD) a traduire.
- DECIDE (02h06-02h07) : les Deniers sont les PNJ neutres, les commercants. REGLES §8. Le generateur ne tire jamais de Deniers comme ennemis (Unreal a jour, erreurs 0). CORRIGE (02h30) : les PNJ de la Cour sont ranges selon le DOMAINE de chaque enseigne (REGLES §1), pas par correspondance de couleurs : Garde de fer, Maitre Puisatier, Ancien de l'atelier -> Boucliers ; Egorgeur de brouillard, Briseur d'atelier, Avatar corrompu -> Epees ; Veuve noire -> Batons ; Tisseur de reve, Chantreuse -> Coupes (Propose, veto PNJ par PNJ).
- FAIT (03h00, Unreal) : generateur de donjons de la Marchereve (gsm/donjon.py, Propose). Village > "Donjon de la Marchereve (genere, Propose)". Sources de Samir (Resonance Onirique) : 5 salles de Johnn Four, salles tirees carte par carte, piles Salle/Defi/Loot/Destin 2 a 10 en 4 couleurs, couleur = quoi, valeur = ampleur, un 2 = Rejet. Propose : entree et climax = combats de la Cour (figure en tete au climax) ; defi resolu par une carte du Deck de la fortune (reussite -> Loot, echec -> Destin) ; piege = carte Destin (pique = embuscade, sinon degats selon la gravite) ; recompense = carte Loot. Le Gouffre des Racines (etage 1 ecrit par Samir) n'est pas touche. Tests : 12 donjons complets ; Unreal erreurs 0.
- A FAIRE : PNJ allies a invoquer (figure = rang ; ordre des figures a confirmer) ; carte du monde generee ; seuil du Rejet -> reaction immunitaire.
- PROJET X : mis en pause a la demande de Samir (07/12 02h42). Travail en cours garde sur la branche en-pause-plans-2-3 du depot projet-x (plans 2 et 3, chapitre final, New Game Plus, jauges et paliers ; Propose, prototype non teste dans le navigateur).
- A FAIRE ensuite : seuil du Rejet -> reaction immunitaire du plan contre les PJ (corps etrangers) ; generateurs de mobs, donjons, carte du monde.

## Beta 2.1 solo : Robyn & the Hoods (2026-12-07 00h55)
- FAIT (code) : ecran titre > "Beta 2.1 solo : Robyn & the Hoods" > choisir son Hood (joue au telephone), les 5 autres jouent seuls selon leur consigne. La beta des joueurs (Kael, Milo, Skipp, Squall) reste intacte, au chaud.
- Les 6 Hoods, niveau 1 dans chacune de leurs classes (consigne de Samir), classes prises dans le doc Drive "Bonus traxx... (+visuel)" (28/11) et la mise a jour de la Sirene (Soeurs de la Mer) :
  Robyn = Barde (Epees) / Roublard (Bretteur) / Guerrier (Maitre de bataille) ; Brakk'til = Barde (Creation) / Artificier (Artilleur) / Guerrier ; La Sirene a l'envers (iel) = Clerc (Soeurs de la Mer) / Barde (Esprits) / Occultiste (patronnes : les Soeurs) ; Maitre Pustule = Barde (Savoir) / Artificier (Alchimiste) / Clerc (Tombe), consigne soutien (soigneur) ; Sire Osseux = Barde (Esprits) / Paladin (Vengeance) / Guerrier ; Jean-Claude = Barde (Creation) / Ensorceleur (draconique) / Occultiste (Fielon).
- Silhouettes 3D : Robyn voleur, Brakk'til chevalier, Sirene mage, Pustule gobelin, Osseux squelette, Jean-Claude mage en petit (pas encore de modele de dragon).
- A VALIDER PAR SAMIR : 1) leurs caracteristiques (aucune fiche chiffree dans le Drive : tableau standard SRD du Barde en attendant) ; 2) leurs races en jeu ; 3) un modele 3D de petit dragon pour Jean-Claude et une silhouette poisson pour la Sirene.
- Tests : 6 Hoods x (La Donne oui/non) passent, plus toute la batterie existante.
- Unreal : fichiers copies dans GSMNextGen ; arret + relance deposes dans le pont. Le pont ne repond plus depuis 6/12 05h58 (Unreal ferme ?) : FAIT 00h54 : Unreal rouvert, partie Hoods testee (Robyn au telephone, combat lance), erreurs 0.

## Principe de fond
Rester bienveillant et DOCUMENTE (tout est grave dans les docs). Le joueur se joue lui-meme dans un corps local, ses savoir-faire sont permanents. Deux couches : tag invisible = effet reel, tag visible = habillage local (tisane, pierre, tarot, blason, rune, poupee...). Tout ce qui est nouveau reste "Propose" tant que Samir n'a pas valide (veto nom par nom).

## Cadre actuel (2026-12-05 14:50)
Beta test maison : serveur prive et local, noms officiels D&D conserves. Version commerciale (noms originaux, base SRD CC-BY-4.0, Artificier hors SRD donc non reutilisable tel quel) = plus tard. Depot GitHub a passer en prive.

## Decide (a ne pas rediscuter)
- LORE POUR LA COMMUNICATION (Samir, 6/12 05h44) : un Dreamwalker (Marchereve) est celui qui marche contre son destin. Son grimoire = le "Grimoire de Marchereve". Ses cartes = le "Deck de la fortune" : il reprend les renes de son destin en rejetant les des pour passer aux cartes. Usage : communication uniquement (pas un renommage du jeu ni du code).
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

## Bilan 16:50
- FAIT v2.2 : generateur (9 races, classes officielles), Gouffre des Racines etage 1, sauvegarde du groupe, manette.
- FAIT v2.3 : regimes de mort (ko, adulte avec Ombres, cauchemar), Ombre jouable en combat, perte d'Ombre = relève (nouveau heros), armure de scenario, sanctuaire, Artificier officiel + 3 classes magitek "Propose". Tout teste en navigateur sans erreur. Zip : GSM-v2.3.zip.
- FAIT v2.4 : chaudron et doodle (Propose), cueillette en marchant, Elixir et Bombe. Teste, aucune erreur. Zip : GSM-v2.4.zip.
- FAIT v2.5 (decision Samir 16:35) : 3 heros actifs (1 par joueur, JRPG tour par tour) + 3 compagnons geres par le moteur, 7 comportements preenregistres (regles en donnees, patron gambit). Teste. Zip : GSM-v2.5.zip.
- Samir a Unreal et Node sur sa machine : piste version 3D plus tard (a cadrer apres validation du test solo).
- Reporte avant mise en ligne : securite parentale. Pas encore fait : etage 2, objets de classe, Ombres en mode grille, test reel de Samir (en attente de ses retours).
- Docs : Herboristerie/magitek/chaudron-doodle en "Propose". Depot GitHub public (a passer en prive par Samir).

## Prochaine version : v2.6
1. Test reel par Samir sur son PC + manettes, retours (priorite absolue des retours).
   - Editeur de comportements des compagnons (creer ses propres regles dans le jeu), et IA d'ennemis par les memes regles.
2. Etendre chaudron : plus de plantes/melanges (liste de la doc Herboristerie), qualite des objets.
3. Etage 2 du Gouffre, butin et objets de classe.
4. Ombres en mode grille (tactique).
5. Generateur : choix d'edition, nom propre et tags visibles/invisibles.
Avant mise en ligne (pas avant) : securite parentale (/compte, /parent, QR, alarmes), mature18 pour le public, depot prive, relecture des paliers.

## Demo jouable : livree (v2.2)
- Une partie de 20 min existe : creer le groupe, explorer, combattre, village, donjon, chef. A tester par Samir.

## Points ouverts
- Le depot GitHub a ete presente a Antoine comme "prive" alors qu'il est public : a corriger.
- Push GitHub : regle (app installee, push par git direct OK, 15:02).
- Limite honnete a rappeler : la securite parentale est une aide familiale, pas une securite dure.

## Unreal (Samir a Unreal et Node sur sa machine)
- 16:39 : Samir veut voir tout de suite. Acces au dossier d'installation Unreal (C:\Program Files\Epic Games) et a C:\Users\samir\Projects refuse par la validation automatique : a debloquer (Samir : "Add folder" dans l'appli Claude de son PC, ou autoriser la demande).
- Pret : export-unreal/gsm-data.json (races, classes, comportements, alchimie) pour une DataTable Unreal.
- Piste d'architecture : Unreal = affichage 3D ; le serveur Node actuel reste le moteur de regles (Unreal lui parle en HTTP/WebSocket), donc rien n'est perdu.

## G.S.M. Next Gen V1 (Unreal) - etat 19:41
Code et audit dans `gsm-next-gen/` (ce depot). Le moteur v2.5 est porte en Python (fidele ligne a ligne) et tourne dans l'editeur Unreal 5.2 de Samir.
- FAIT : pont Claude <-> Unreal ; moteur complet (36 parties automatiques sans erreur) ; serveur des manettes (regie http://localhost:8090, telephones http://192.168.1.48:8090/pad) ; monde 3D (carte, village, colline du Gouffre, 3 arenes) ; HUD facon Final Fantasy avec icones ; heros KayKit et monstres Quaternius animes ; deplacement par tags + hauteur (boutons MJ, "Propose").
- FAIT 19:40 : animations qui jouent (prechargement avant la simulation) ; heros tournes vers l'ennemi ; taille des monstres mesuree et corrigee automatiquement ; camera de combat recadree (le menu ne cache plus les heros) ; effets lumineux Kenney (coups, critiques, soins, magie, K.O., niveau) ; bestiaire D&D SRD (334 monstres) traduit en tags de deplacement (`bestiaire_srd.py`, "Propose").
- Audit : `gsm-next-gen/AUDIT-HAUTEUR-DEPLACEMENT.md` (FFT, Vandal Hearts, Shining Force, Fire Emblem ; sources et licences ; section 7 moisson et angles morts).
- A VALIDER par Samir (veto ligne par ligne) : tags par defaut, correspondance ennemis GSM <-> fiches SRD, tag mv:N (affiche, sans effet).

### Prochaines etapes Unreal (enchainees sans attendre)
1. Verifier un combat complet en grille tactique (mode tags + hauteur) a l'ecran.
2. Sons : bruitages Kenney Audio (CC0) a la place du silence ; musique Suno de Samir.
3. Vraies cartes a l'ecran pour La Donne (cartes CC0 recoltees) : correspondance enseignes a faire valider par Samir avant.
4. Polices (Cinzel / Press Start 2P) converties pour Unreal.
5. Ennemis supplementaires (chauve-souris, araignee, serpent...) deja importes : a relier au bestiaire quand Samir ajoute des rencontres.
6. Exe autonome : seulement si Samir installe Visual Studio (gratuit).
- A savoir : autoriser Unreal dans le pare-feu Windows pour les telephones ; deux fenetres Unreal ouvertes (MyProject et GSMNextGen), seule GSMNextGen sert.

## G.S.M. Next Gen V1 - etat 20:35 : La Donne, skins, mini-jeux
Details : `gsm-next-gen/LA-DONNE-SKINS-MINIJEUX.md`.
- FAIT : La Donne au coeur du combat, selon REGLES.md v11 (moteur v11 traduit ligne a ligne, memes tirages que le JavaScript, regles de test.js passees). Main de 5, 1 a 3 cartes posees, jusqu'a 3 soutiens pretes depuis les telephones des autres, cartes terrain du MJ, Atout + SR, Rejet, fiasco, defausse et repioche. Enseignes ordonnees par les 6 caracteristiques D&D (tableau officiel SRD 5.2.1 par classe + bonus de race).
- FAIT : cartes a l'ecran (TV : Atout, tapis, dos de la main ; telephone : sa main en images ; regie : tout). Deck de base d'apres le "deck a imprimer A4" du Drive. Skins des decks d'apres le Drive (modele : planche couleur de Squall) : Squall, Kael Vent des Cimes, Milo, Trixelle finalises ; Mitch au trait. Le MJ choisit la skin de chaque heros a la regie.
- CORRIGE : evenements du meme instant ignores par la 3D (coups, soins, effets) : numerotes un par un.
- A VALIDER par Samir : ordre des enseignes pour Artificier et classes magitek (pas de tableau officiel) ; compagnons qui jouent seuls leur meilleure combinaison ; ennemis en resolution classique (Cour pas encore ecrite) ; portee des cartes terrain ; Squall couleur ou Squall 2.0.
- CORRIGE (6/12, demande de Samir) : deck de base refait sur SES gabarits (Planche 1 a 9 / Planche 10) ; Atout rendu bien distinct des cartes de joueurs.
- CORRIGE (6/12, 05h) : Atouts = tarot A JOUER (chiffre arabe, tete-beche, tache + main exigee), aucun nom d'arcane ni symbole divinatoire. Importes dans Unreal (21/21).
- CORRIGE (6/12, 06h10) : Mitch sur ses cartes = SA grenouille monture du handout (visible par le groupe), selle VIDE pour Milo, seulement l'excedent derriere la selle ; Milo garde sur lui vielle a roue, epee, dague. 54 cartes S_mitch reimportees dans Unreal, jeu relance. Regle : tout personnage represente = celui de Samir d'apres son image du Drive, jamais un generique.
- MANQUE dans le Drive : planche de deck de Skipp, dos Squall Parchemins et Coupes, gabarit d'Atout et dos de base de Samir (si existants).
- MINI-JEUX (mode "Mario Party", a part, hors ligne, pack de base) : garder Recolte et Timing ; ameliorer Alignement, Fusion, Pieges ; refaire dans Unreal Sequence, Memoire, Brute ; Alchimie et Quete personnelle restent en campagne. Reste a faire : le plateau (cases, des, pieces, etoiles), l'ordre des tours, le choix du mini-jeu, le classement.

- FAIT (6/12, 06h18) : mini-jeux Recolte et Timing (code du v2.5, inchange) servis aux telephones par le serveur Unreal. A la regie : bouton "Mini-jeu ... : envoyer aux telephones" (tous) ou un bouton par heros tenu par un telephone ; le jeu s'ouvre sur le telephone, le resultat (reussi/rate, score, palier 0-3) revient a la regie et au journal. Aucun effet automatique sur la partie : le MJ decide. Teste (36 parties + navigateur).

- ABANDONNE (6/12, 06h27, Samir) : le mode Party facon vrai Mario Party (plateau en boucle, pieces, etoiles, de). Ce n'est pas un vrai Mario Party.
- FAIT (6/12, 06h50) : MODE PARTY = "donjon en 5 cases" en jeu de plateau facon Rogue Legend (jeu mobile cite par Samir). 1 plateau = 1 quete principale (les 5 etapes de Johnn Four) + quetes secondaires + PNJ ; une thematique par ile (reperes 1 Naufrage, 2 Gobelins, 3 Skavens, 4 Gobenains, 5 draco-vegetal, 7 Fourmis Draconiques). PNJ tires du lore de Samir ; ce qui manque est invente et marque Propose (accord de Samir 06h39 : son lore + ressources open source). Piles Salle / Defi / Loot / Destin en 4 couleurs classiques, telles que dans "Resonance Onirique" ; un 2 fait monter le Rejet. Code : gsm/plateaux.py (contenu), gsm/party.py (regles), scene3d.py (plateau 20 cases sur la TV), pad.html (bouton "Tirer une carte"), mj.html (suivi). Teste : les 6 plateaux joues jusqu'au bout + 36 parties de campagne ; lance dans Unreal sans erreur.
- CORRIGE (6/12, 06h50) : un ancien serveur de manettes restait a l'ecoute sur le port 8090 apres certains redemarrages (Windows laisse deux serveurs sur le meme port) : les telephones et la regie pouvaient parler a un moteur arrete. Les anciens serveurs sont maintenant fermes a chaque lancement.
- A VALIDER par Samir (plateaux, tout est Propose) : deplacement par carte du Deck de la fortune (valeur divisee par 2, un 2 ne fait pas avancer) ; chemin de 20 cases (5 etapes + Defi x4, Loot x3, Destin x3, PNJ x2, Quete x2, Repos x1) ; epreuve en mini-jeu sur les telephones selon le profil du Defi ; quete secondaire accomplie par un Loot de sa couleur ; textes des quetes principales et secondaires ; PNJ des Skavens (aucun lore encore) ; etape ratee = on avance quand meme avec une carte Destin. A faire ensuite : combat reel (boss de l'etape 4) avec La Donne, au lieu du mini-jeu.

- MIS DE COTE (6/12, 06h55, Samir) : le mode Party (plateaux). Le code reste en place, rien n'est efface.
- FAIT (6/12, 07h05) : BETA SOLO JOUABLE avec les personnages des joueurs, fiches du Drive, tous niveau 1 dans leur classe (Samir) : Kael Vent-des-Cimes (Antoine, rodeur demi-elfe), Milo (Oscar, barde halfelin), Skipp (Ewan, occultiste Lame maudite, goliath), Squall Maelstrom (Eric, druide genasi de l'eau) + compagnons Trixelle (pixie, liee a Kael) et Mitch (grenouille, lie a Milo, modele Frog). Ecran titre : "Beta solo : mes joueurs", puis "quel heros joues-tu ?". Le heros choisi se joue au telephone ; les 3 autres et les 2 compagnons jouent seuls selon leurs consignes (le MJ peut les reprendre). Caracteristiques des fiches gardees telles quelles (elles ordonnent aussi les 6 enseignes de La Donne) ; skins de deck automatiques (Skipp : deck de base, sa planche manque). Teste : les 4 heros, avec et sans La Donne, + toutes les parties ; lance dans Unreal sans erreur.
- A VALIDER par Samir (beta solo, Propose) : conversion des fiches vers l'echelle du G.S.M. (PV, attaque, magie calcules depuis les modificateurs) ; consignes des compagnons ; Trixelle en petit mage (pas de modele de pixie) ; le Lien Eternel (barre de PV commune Kael/Trixelle) n'est pas encore branche ; la fiche de Kael indique un bonus de maitrise +3, mais niveau 1 selon Samir.

### Prochaines etapes (enchainees sans attendre)
1. Lien Eternel de Kael et Trixelle (barre de PV commune), puis capacites propres des fiches (Inspiration bardique, Decharge occulte, Appeler la vague, Maitre des betes).
2. Memoire en 3D avec les vraies cartes et skins.
3. Combat en grille tactique avec La Donne, a l'ecran.
4. Mini-jeux Party a ameliorer (Alignement, Fusion, Pieges) puis Sequence et Brute dans Unreal.
