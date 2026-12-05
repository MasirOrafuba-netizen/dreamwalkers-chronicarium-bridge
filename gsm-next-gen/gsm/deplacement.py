# -*- coding: utf-8 -*-
"""Deplacement par TAGS (hauteur, nage, vol, flottement, intangible, tailles) - PROPOSE, a valider par Samir.
Tout passe par des tags : un terrain a des tags, une unite a des tags, une seule fonction decide.

Sources pillees (voir AUDIT-HAUTEUR-DEPLACEMENT.md) :
- Couts de terrain par groupe de mouvement : table mcost.txt de Lex Talionis (moteur Fire Emblem, licence MIT, (c) rainlash).
- Saut vs difference de hauteur entre cases voisines : godot-tactical-rpg (licence MIT, (c) Rodrigo Maureira Contreras).
- Tailles, espace occupe, se faufiler, vol stationnaire : D&D 5e SRD (CC-BY-4.0).
- Hauteur, Saut, Vol, Flottement, Nage, Marche sur l'eau : Final Fantasy Tactics (mecaniques, aucun code).
- Hauteur qui renforce attaque et portee, eau infranchissable : Vandal Hearts (mecaniques, aucun code).
- Types de deplacement (sol, vol, flottement, aquatique) et effet de terrain : Shining Force (mecaniques, aucun code).

Mode 'v25' (par defaut) = regles du G.S.M. v2.5 a l'identique : 1 point par case praticable, rien d'autre.
Mode 'tags' = le systeme ci-dessous, active par le MJ."""
import heapq

INF = 99

# ---------- terrains : tags + hauteur (en "h", demi-niveaux facon FFT) ----------
TERRAIN = {
    '.': {'nom': 'Prairie', 'tags': ['sol', 'normal'], 'h': 0},
    'p': {'nom': 'Chemin', 'tags': ['sol', 'normal', 'route'], 'h': 0},
    'f': {'nom': 'Foret', 'tags': ['sol', 'foret', 'couvert'], 'h': 0},
    'V': {'nom': 'Village', 'tags': ['sol', 'normal', 'abri'], 'h': 0},
    'D': {'nom': 'Colline du Gouffre', 'tags': ['sol', 'colline'], 'h': 2},
    '~': {'nom': 'Eau profonde', 'tags': ['eau', 'profonde'], 'h': -1},
    '#': {'nom': 'Montagne', 'tags': ['montagne', 'falaise'], 'h': 6},
}

# ---------- groupes de mouvement : table Lex Talionis (MIT), colonnes reprises telles quelles ----------
# Normal / Foret / Colline / Montagne / Mer   ('-' = infranchissable)
GROUPES = ['pied_leger', 'blinde', 'cavalerie_lourde', 'cavalerie_legere', 'regulier', 'mage', 'volant', 'agile', 'aquatique']
LT_MCOST = {
    'normal':   [1, 1, 1, 1, 1, 1, 1, 1, 1],
    'foret':    [2, 2, 3, 3, 2, 2, 1, 1, 2],
    'colline':  [4, INF, INF, 6, 3, 4, 1, 2, 3],
    'montagne': [INF, INF, INF, INF, INF, INF, 1, 2, INF],
    'eau':      [INF, INF, INF, INF, INF, INF, 1, INF, 2],
}

TAILLES = {'minuscule': 0, 'petit': 1, 'moyen': 1, 'grand': 2, 'enorme': 3, 'gigantesque': 4}  # cote en cases (D&D)


def tags_unite(u):
    """Tags d'une unite : ses tags explicites, sinon des valeurs par defaut neutres (pas de nouvelle regle)."""
    t = set(u.get('tags') or [])
    if not t & set(TAILLES):
        t.add('moyen')
    if not t & {'vol', 'flotte', 'aquatique', 'marche', 'monte', 'blinde'}:
        t.add('marche')
    return t


def valeur_tag(tags, prefixe, defaut):
    for x in tags:
        if x.startswith(prefixe + ':'):
            try:
                return int(x.split(':', 1)[1])
            except ValueError:
                pass
    return defaut


def groupe(tags):
    if 'vol' in tags:
        return 'volant'
    if 'aquatique' in tags:
        return 'aquatique'
    if 'blinde' in tags:
        return 'blinde'
    if 'monte' in tags:
        return 'cavalerie_legere'
    if 'mage' in tags:
        return 'mage'
    if 'agile' in tags:
        return 'agile'
    return 'regulier'


def terrain_de(car):
    return TERRAIN.get(car, TERRAIN['.'])


def hauteur(car, tags=None):
    h = terrain_de(car)['h']
    if tags and 'flotte' in tags and h < 0:
        return 0          # FFT Flottement : on survole l'eau a la surface
    return h


def cout(car, tags):
    """Points de mouvement pour ENTRER dans la case. INF = interdit."""
    ter = terrain_de(car)
    tt = set(ter['tags'])
    g = GROUPES.index(groupe(tags))
    if 'eau' in tt:
        if 'vol' in tags or 'flotte' in tags or 'marche_eau' in tags:
            return 1                     # FFT Vol / Flottement / Marche sur l'eau
        if 'nage' in tags:
            return 2                     # FFT Nage : l'eau profonde se traite comme peu profonde
        return LT_MCOST['eau'][g]
    if 'montagne' in tt:
        return LT_MCOST['montagne'][g]
    if 'colline' in tt:
        return LT_MCOST['colline'][g]
    if 'foret' in tt:
        return LT_MCOST['foret'][g]
    return LT_MCOST['normal'][g]


def peut_finir(car, tags):
    """On ne finit pas son tour dans l'eau profonde sans savoir nager, voler ou flotter (FFT : profondeur 2+ = pas d'action)."""
    tt = set(terrain_de(car)['tags'])
    if 'eau' in tt and not tags & {'vol', 'flotte', 'nage', 'aquatique', 'marche_eau'}:
        return False
    return True


def saut(tags):
    if 'vol' in tags or 'ignore_hauteur' in tags:
        return 99
    return valeur_tag(tags, 'saut', 3)   # FFT : Saut 3 pour la plupart des metiers de base


def empreinte(x, y, tags):
    n = max(1, TAILLES[next((k for k in TAILLES if k in tags), 'moyen')])
    return [(x + i, y + j) for i in range(n) for j in range(n)]


def atteignables(depart, mv, tags, carte_case, occupe, dans_grille):
    """Dijkstra (couts + hauteur + taille + intangible). Renvoie ({case: cout}, {case: precedent}).
    carte_case(x,y) -> caractere de terrain ; occupe(x,y) -> 'allie'|'ennemi'|None ; dans_grille(x,y) -> bool."""
    intangible = 'intangible' in tags
    sx, sy = depart
    dist = {depart: 0}
    prec = {}
    tas = [(0, sx, sy)]
    while tas:
        d, x, y = heapq.heappop(tas)
        if d > dist.get((x, y), INF) or d > mv:
            continue
        h0 = max(hauteur(carte_case(cx, cy), tags) for cx, cy in empreinte(x, y, tags))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            cases = empreinte(nx, ny, tags)
            if not all(dans_grille(cx, cy) for cx, cy in cases):
                continue
            c = 0
            ok = True
            for cx, cy in cases:
                k = cout(carte_case(cx, cy), tags)
                if k >= INF:
                    if intangible and 'falaise' not in terrain_de(carte_case(cx, cy))['tags']:
                        k = 2            # D&D : intangible traverse obstacles et creatures comme un terrain difficile
                    else:
                        ok = False
                        break
                o = occupe(cx, cy)
                if o == 'ennemi' and not intangible:
                    ok = False
                    break
                c = max(c, k)
            if not ok:
                continue
            h1 = max(hauteur(carte_case(cx, cy), tags) for cx, cy in cases)
            if abs(h1 - h0) > saut(tags):
                continue
            nd = d + c
            if nd <= mv and nd < dist.get((nx, ny), INF):
                dist[(nx, ny)] = nd
                prec[(nx, ny)] = (x, y)
                heapq.heappush(tas, (nd, nx, ny))
    return dist, prec


def finissables(dist, tags, carte_case, occupe, depart):
    """Cases ou l'unite peut s'arreter (pas sur quelqu'un, pas dans l'eau sans nager...)."""
    out = []
    for (x, y), d in dist.items():
        if (x, y) == depart:
            continue
        cases = empreinte(x, y, tags)
        if any(occupe(cx, cy) for cx, cy in cases):
            if not ('minuscule' in tags and all(occupe(cx, cy) == 'allie' for cx, cy in cases)):
                continue        # D&D : seules des tailles tres differentes partagent une case
        if all(peut_finir(carte_case(cx, cy), tags) for cx, cy in cases) and all(
                'falaise' not in terrain_de(carte_case(cx, cy))['tags'] or 'vol' in tags for cx, cy in cases):
            out.append((x, y))
    return out


# ---------- combat et hauteur (PROPOSE, desactive par defaut) ----------
def bonus_hauteur(h_att, h_cib):
    """Vandal Hearts / Tactics Ogre : frapper d'en haut fait plus mal. +10 % par niveau, plafonne a +30 % (et -30 % vers le haut)."""
    d = max(-3, min(3, h_att - h_cib))
    return 1.0 + 0.10 * d


def portee_distance(portee, h_att, h_cib, tir_courbe=True):
    """FFT : un arc (tir courbe) porte plus loin d'en haut : +1 case par 2 niveaux d'avance."""
    if not tir_courbe or portee <= 1:
        return portee
    return portee + max(0, (h_att - h_cib) // 2)


def efficacite(k_attaque, tags_cible):
    """Fire Emblem : arcs efficaces contre les volants (x1,5). Le tir precis ('pierce') joue le role de l'arc."""
    if k_attaque == 'pierce' and 'vol' in tags_cible:
        return 1.5
    return 1.0


# ---------- tags proposes par defaut (PROPOSE : veto de Samir, nom par nom) ----------
TAGS_PROPOSES_ENNEMIS = {
    'Gelée': ['petit', 'marche', 'saut:1'],
    'Loup': ['agile', 'saut:4'], 'Loup noir': ['agile', 'saut:4'],
    'Gobelin': ['petit', 'agile'],
    'Squelette': ['moyen', 'nage'],          # D&D : les morts-vivants ne respirent pas
    'Ogre': ['grand', 'saut:2'],
    'Chef gobelin': ['moyen'],
}
TAGS_PROPOSES_CLASSES = {
    'paladin': ['blinde'], 'pilote': ['blinde', 'saut:2'], 'guerrier': [], 'barbare': ['saut:4'],
    'moine': ['agile', 'saut:4'], 'roublard': ['agile', 'saut:4'], 'voleur': ['agile', 'saut:4'], 'rodeur': ['agile'],
    'mage': ['mage'], 'magicien': ['mage'], 'ensorceleur': ['mage'], 'occultiste': ['mage'], 'clerc': ['mage'],
    'druide': ['mage', 'nage'], 'barde': ['mage'], 'runes': ['mage'], 'chaudronnier': ['mage'], 'artificier': ['mage'],
    'familier': ['minuscule', 'agile'], 'invocation': ['flotte', 'intangible', 'petit'], 'associe': ['blinde'],
}
