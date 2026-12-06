# -*- coding: utf-8 -*-
"""Plateaux du mode Party (« donjon en 5 cases », facon Rogue Legend) : 1 plateau = 1 quete principale + quetes secondaires + PNJ.

Une thematique par ile de l'archipel (reperes pragmatiques de Samir, 5/12/2026 ; dans le monde, les iles n'ont pas de nom).
Sources :
- PNJ : lore de Samir (lore_pirates_complet, lore_gobenains, lore_fourmis_draconiques, lore_ile_dragon_vegetal, Gouffre des Racines).
- Etapes de la quete principale : donjon en 5 salles de Johnn Four.
- Monstres : SRD 5.2.1 de D&D (CC-BY-4.0), via le bestiaire du G.S.M.
Tout texte de quete est « Propose » (Samir garde son veto, nom par nom) ; ce qui manque a son lore est comble ici et marque.
Couche lore (textes) et couche pragmatique (reperes, identifiants) restent separees : 'repere' et 'id' sont des etiquettes de travail."""

PROPOSE = True   # tous les textes ci-dessous attendent la validation de Samir

PLATEAUX = [
    {
        'id': 'naufrage', 'repere': 1, 'theme': 'Naufrage', 'couleur': '#2f66ad',
        'quete': {'titre': 'Rassembler les survivants du naufrage',
                  'etapes': ["La grève des épaves : un gardien garde le seul abri sûr",
                             "Négocier l'eau douce avec un équipage rival",
                             "La marée monte : la grève se referme derrière le groupe",
                             "L'épave du Rayon de l'Aube : affronter ce qui y a fait son nid",
                             "Le journal de bord révèle pourquoi les boussoles deviennent folles"]},
        'pnj': [{'nom': "Le Capitaine du Rayon de l'Aube", 'role': 'ancien capitaine de Squall (lore)'},
                {'nom': 'Maelis la Rouge', 'role': 'Capitaine Écarlate, la Reine Rouge (lore)'},
                {'nom': 'Le Roi des Brumes', 'role': 'Duc des Brumes, Doyen du Conseil (lore)'}],
        'secondaires': [{'titre': 'Les cartes marines perdues', 'pnj': 'Le Roi des Brumes', 'couleur': 'carreau'},
                        {'titre': 'La lame de la Reine Rouge', 'pnj': 'Maelis la Rouge', 'couleur': 'pique'},
                        {'titre': 'Des vivres pour le camp', 'pnj': "Le Capitaine du Rayon de l'Aube", 'couleur': 'coeur'}],
        'monstres': ['Crabe géant', 'Requin de récif', 'Noyé'],
    },
    {
        'id': 'gobelins', 'repere': 2, 'theme': 'Gobelins', 'couleur': '#5a7a2e',
        'quete': {'titre': 'Le Gouffre des Racines',
                  'etapes': ['La Gueule : la porte des gobelins, et un a priori à dépasser',
                             'Tenter le dialogue plutôt que la violence : une épreuve de rôle',
                             "Le Nid Cyclopéen : l'assaut se prépare, il faut renforcer le camp",
                             'Les Racines : le portail que Mitch peine à refermer',
                             'Le sceau : ce que les gobelins de l\'archipel protégeaient vraiment']},
        'pnj': [{'nom': 'Chef gobelin', 'role': "gobelins de l'archipel (lore, nom à définir)"},
                {'nom': 'Brok', 'role': 'rival gobelin (déjà dans le G.S.M.)'},
                {'nom': 'Un Chroniqueur', 'role': 'clan caché furtif (idée de révision de Samir)'}],
        'secondaires': [{'titre': 'Retrouver Mitch au 3e étage', 'pnj': 'Milo (rêve de fin de session 1)', 'couleur': 'trefle'},
                        {'titre': 'Les plans de défense du camp', 'pnj': 'Un Chroniqueur', 'couleur': 'carreau'},
                        {'titre': 'Le défi de Brok', 'pnj': 'Brok', 'couleur': 'pique'}],
        'monstres': ['Gobelin', 'Chef gobelin', 'Loup'],
    },
    {
        'id': 'skavens', 'repere': 3, 'theme': 'Skavens', 'couleur': '#6b5a45',
        'quete': {'titre': 'Les galeries qui grouillent (Proposé : lore à écrire)',
                  'etapes': ['Les égouts de pierre : une sentinelle et ses pièges',
                             'Un marché de troc souterrain : marchander sans se faire voler',
                             "L'effondrement : la galerie s'écroule et sépare le groupe",
                             'Le nid : la mère des rats et sa nuée',
                             'La pierre verte : un cristal de magie brute, et qui le convoite']},
        'pnj': [{'nom': 'Le Marchand Moustachu', 'role': 'Proposé : troqueur skaven'},
                {'nom': 'La Voix sous la pierre', 'role': 'Proposé : prophète de la nuée'}],
        'secondaires': [{'titre': 'Le troc du Marchand', 'pnj': 'Le Marchand Moustachu', 'couleur': 'carreau'},
                        {'titre': 'Le message de la Voix', 'pnj': 'La Voix sous la pierre', 'couleur': 'coeur'}],
        'monstres': ['Rat géant', 'Nuée de rats', 'Homme-rat'],
    },
    {
        'id': 'gobenains', 'repere': 4, 'theme': 'Gobenains', 'couleur': '#8a6a3a',
        'quete': {'titre': 'Trouver les Gobenains cachés',
                  'etapes': ["Les guetteurs de Veille-Pierre : on ne passe pas sans être vu",
                             'Convaincre la Grande Doyenne de vous recevoir',
                             "La galerie de Forge-Récif cède : « rien ne doit céder », et pourtant",
                             "L'épave piégée des Marcheurs des Fonds",
                             'Le Livre que Zerin traduit, seul survivant de la 4e génération']},
        'pnj': [{'nom': 'Zerin Marcheurs-des-Fonds', 'role': 'le premier Artificier (lore)'},
                {'nom': 'Hilda Forge-Récif', 'role': 'maîtresse-forge et cheffe de chantier (lore)'},
                {'nom': 'Dorga Brise-Ferraille', 'role': 'maître-réparatrice (lore)'},
                {'nom': 'Thorgrim Veille-Pierre', 'role': 'gardien principal, paladin (lore)'},
                {'nom': 'Shara Marcheurs-des-Fonds', 'role': 'fondatrice et conseillère (lore)'}],
        'secondaires': [{'titre': "La pièce que Dorga n'arrive pas à comprendre", 'pnj': 'Dorga Brise-Ferraille', 'couleur': 'trefle'},
                        {'titre': 'Une page du Livre', 'pnj': 'Zerin Marcheurs-des-Fonds', 'couleur': 'carreau'},
                        {'titre': 'La ronde de Thorgrim', 'pnj': 'Thorgrim Veille-Pierre', 'couleur': 'pique'}],
        'monstres': ['Gelée', 'Squelette', 'Ogre'],
    },
    {
        'id': 'draco_vegetal', 'repere': 5, 'theme': 'Peuple draco-végétal', 'couleur': '#3f7a35',
        'quete': {'titre': "Atteindre le Cœur de l'île",
                  'etapes': ['La canopée des Cimiers : la lumière se mérite',
                             "Comprendre un langage de parfum : l'hospitalité est une greffe",
                             'Le marais des Bouches-Closes : le piège se referme',
                             "L'Étrangleur des Héritiers garde la sève",
                             "Le Cœur, un Yggdrasil en donjon : ce que le dragon est devenu"]},
        'pnj': [{'nom': 'Un Cimier', 'role': 'clan de la canopée (lore)'},
                {'nom': 'Une Tige-Une', 'role': 'clan du clone et de la greffe (lore)'},
                {'nom': 'Un Hôte', 'role': 'clan de la cavité et du contrat (lore)'}],
        'secondaires': [{'titre': 'Une greffe offerte', 'pnj': 'Une Tige-Une', 'couleur': 'coeur'},
                        {'titre': 'Le contrat des Hôtes', 'pnj': 'Un Hôte', 'couleur': 'carreau'}],
        'monstres': ['Loup noir', 'Gelée', 'Ogre'],
    },
    {
        'id': 'fourmis', 'repere': 7, 'theme': 'Fourmis Draconiques', 'couleur': '#8a2e2e',
        'quete': {'titre': 'La faute de la Reine',
                  'etapes': ['Les sentinelles soldates de Kryss',
                             'Parler à Velrith, Parangon des Ouvrières',
                             'La magie brute cristallisée contracte le temps',
                             'La Reine Jeune, incarnation 3 de Drax\'Nieth',
                             'La Reine Morte et ce que les Parangons ne peuvent plus dire']},
        'pnj': [{'nom': 'Kryss', 'role': 'Parangon des Soldats, aîné (lore)'},
                {'nom': 'Velrith', 'role': 'Parangon des Ouvrières (lore)'},
                {'nom': "Zhar'Kal", 'role': 'Parangon des Crafters, benjamin (lore)'}],
        'secondaires': [{'titre': "Un outil pour Zhar'Kal", 'pnj': "Zhar'Kal", 'couleur': 'trefle'},
                        {'titre': 'Le jardin de Velrith', 'pnj': 'Velrith', 'couleur': 'coeur'},
                        {'titre': "L'épreuve de Kryss", 'pnj': 'Kryss', 'couleur': 'pique'}],
        'monstres': ['Loup', 'Squelette', 'Ogre'],
    },
]


def plateau(ident):
    return next((p for p in PLATEAUX if p['id'] == ident), PLATEAUX[0])
