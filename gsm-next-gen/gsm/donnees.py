# -*- coding: utf-8 -*-
"""Donnees du G.S.M. Next Gen V1 : copie fidele du G.S.M. v2.5 (gsm.html + generateur.js).
Aucun chiffre n'a ete change. Noms officiels D&D 5e conserves (beta maison, base SRD CC-BY-4.0)."""

# ---------- Carte (gsm.html) ----------
CARTE_TXT = [
    "########################",
    "#..f...........~~~.....#",
    "#.ff..p.......~~~~..ff.#",
    "#.....p...f....~~...fff#",
    "#.##..pppppp.........ff#",
    "#.##.....pV..f.........#",
    "#........p...ff..###...#",
    "#..~~....p........#D#..#",
    "#.~~~~...pppppppp.#.#..#",
    "#..~~..f......p........#",
    "#.....ff.....pp...f....#",
    "#....fff....p....ff....#",
    "#.........pppp..fff..~.#",
    "#..f.....p......ff..~~~#",
    "#........p..........~~~#",
    "########################",
]
CARTE = [list(r) for r in CARTE_TXT]
H = len(CARTE)
W = max(len(r) for r in CARTE)
for _r in CARTE:
    while len(_r) < W:
        _r.append('#')
VX = VY = DX = DY = 0
for _y in range(H):
    for _x in range(W):
        if CARTE[_y][_x] == 'V':
            VX, VY = _x, _y
        if CARTE[_y][_x] == 'D':
            DX, DY = _x, _y

# c = couleur, g = glyphe d'origine, w = praticable, e = chance de rencontre
TUILES = {
    '.': {'c': '#4f8a3c', 'w': 1, 'e': .08, 'n': 'Prairie'},
    'f': {'c': '#2f6a2e', 'g': '🌲', 'w': 1, 'e': .13, 'n': 'Foret'},
    '~': {'c': '#2f66ad', 'w': 0, 'n': 'Eau'},
    '#': {'c': '#6e6e73', 'g': '⛰️', 'w': 0, 'n': 'Montagne'},
    'p': {'c': '#b99d68', 'w': 1, 'e': 0, 'n': 'Chemin'},
    'V': {'c': '#4f8a3c', 'g': '🏘️', 'w': 1, 'e': 0, 'n': 'Village'},
    'D': {'c': '#4a2c5c', 'g': '🏚️', 'w': 1, 'e': .22, 'n': 'Gouffre des Racines'},
}

# ---------- Competences (gsm.html SK + generateur.js NEWSK) ----------
SK = {
    'frappe': {'n': 'Frappe puissante', 'mp': 3, 'lv': 1, 't': 'one', 'k': 'phys', 'm': 1.8},
    'tourbillon': {'n': 'Tourbillon', 'mp': 6, 'lv': 3, 't': 'all', 'k': 'phys', 'm': 1.0},
    'feu': {'n': 'Feu', 'mp': 4, 'lv': 1, 't': 'one', 'k': 'mag', 'm': 1.6},
    'soin': {'n': 'Soin', 'mp': 4, 'lv': 1, 't': 'ally', 'k': 'heal', 'm': 2},
    'foudre': {'n': 'Foudre', 'mp': 8, 'lv': 4, 't': 'all', 'k': 'mag', 'm': 1.2},
    'double': {'n': 'Double lame', 'mp': 3, 'lv': 1, 't': 'one', 'k': 'multi', 'm': .8},
    'estoc': {'n': 'Estoc', 'mp': 5, 'lv': 3, 't': 'one', 'k': 'pierce', 'm': 2.2},
}
NEWSK = {
    'rage': {'n': 'Rage', 'mp': 2, 'lv': 1, 't': 'one', 'k': 'phys', 'm': 1.7},
    'chant': {'n': 'Chant inspirant', 'mp': 3, 'lv': 1, 't': 'ally', 'k': 'heal', 'm': 1.6},
    'lumiere': {'n': 'Flamme sacrée', 'mp': 3, 'lv': 2, 't': 'one', 'k': 'mag', 'm': 1.5},
    'epine': {'n': 'Ronces', 'mp': 3, 'lv': 1, 't': 'one', 'k': 'mag', 'm': 1.4},
    'poing': {'n': 'Rafale de coups', 'mp': 3, 'lv': 1, 't': 'one', 'k': 'multi', 'm': .75},
    'coupsacre': {'n': 'Châtiment divin', 'mp': 4, 'lv': 1, 't': 'one', 'k': 'phys', 'm': 1.8},
    'fleche': {'n': 'Tir précis', 'mp': 3, 'lv': 1, 't': 'one', 'k': 'pierce', 'm': 1.9},
    'bricolage': {'n': 'Bricolage magique', 'mp': 2, 'lv': 1, 't': 'one', 'k': 'mag', 'm': 1.5},
    'elixir': {'n': 'Élixir expérimental', 'mp': 4, 'lv': 1, 't': 'ally', 'k': 'heal', 'm': 1.8},
    'canon': {'n': 'Canon occulte', 'mp': 5, 'lv': 3, 't': 'one', 'k': 'mag', 'm': 2.1},
    'poingacier': {'n': "Poing d'acier", 'mp': 3, 'lv': 1, 't': 'one', 'k': 'phys', 'm': 1.9},
    'rempart': {'n': 'Salve de rempart', 'mp': 6, 'lv': 3, 't': 'all', 'k': 'phys', 'm': 1.0},
    'runefeu': {'n': 'Rune de feu', 'mp': 4, 'lv': 1, 't': 'one', 'k': 'mag', 'm': 1.7},
    'fiole': {'n': 'Fiole explosive', 'mp': 4, 'lv': 1, 't': 'all', 'k': 'mag', 'm': 1.0},
    'sortnoir': {'n': 'Décharge occulte', 'mp': 4, 'lv': 1, 't': 'one', 'k': 'mag', 'm': 1.7},
}
for _k, _v in NEWSK.items():
    SK.setdefault(_k, _v)

# ---------- Modeles de base (gsm.html CL) ----------
CL_BASE = {
    'guerrier': {'n': 'Aldric', 'g': '⚔️', 'b': {'hp': 42, 'mp': 6, 'atk': 9, 'def': 6, 'mag': 2, 'spd': 5}, 'gr': {'hp': 8, 'mp': 1, 'atk': 2.2, 'def': 1.6, 'mag': .3, 'spd': .6}, 'sk': ['frappe', 'tourbillon']},
    'mage': {'n': 'Lyra', 'g': '🔮', 'b': {'hp': 26, 'mp': 20, 'atk': 3, 'def': 3, 'mag': 10, 'spd': 6}, 'gr': {'hp': 4.5, 'mp': 4, 'atk': .6, 'def': .8, 'mag': 2.4, 'spd': .8}, 'sk': ['feu', 'soin', 'foudre']},
    'voleur': {'n': 'Kiri', 'g': '🗡️', 'b': {'hp': 30, 'mp': 10, 'atk': 7, 'def': 4, 'mag': 3, 'spd': 9}, 'gr': {'hp': 6, 'mp': 2, 'atk': 1.8, 'def': 1, 'mag': .6, 'spd': 1.4}, 'sk': ['double', 'estoc']},
    'familier': {'n': 'Familier', 'kind': 'familier', 'g': '🦊', 'b': {'hp': 22, 'mp': 4, 'atk': 6, 'def': 3, 'mag': 2, 'spd': 9}, 'gr': {'hp': 4, 'mp': 1, 'atk': 1.2, 'def': .8, 'mag': .3, 'spd': 1}, 'sk': []},
    'invocation': {'n': 'Esprit', 'kind': 'invocation', 'g': '🔥', 'b': {'hp': 20, 'mp': 12, 'atk': 3, 'def': 2, 'mag': 9, 'spd': 6}, 'gr': {'hp': 3.5, 'mp': 3, 'atk': .5, 'def': .5, 'mag': 2, 'spd': .7}, 'sk': ['feu']},
    'associe': {'n': 'Associé', 'kind': 'associe', 'g': '🛡️', 'b': {'hp': 34, 'mp': 6, 'atk': 8, 'def': 6, 'mag': 2, 'spd': 5}, 'gr': {'hp': 6, 'mp': 1, 'atk': 1.8, 'def': 1.4, 'mag': .3, 'spd': .6}, 'sk': ['frappe']},
}
KIND = {'assist': 'Compagnon', 'pj': 'Personnage', 'familier': 'Familier', 'invocation': 'Invocation', 'associe': 'Associé'}

# ---------- Ennemis (gsm.html ED, POOL, GOB) ----------
ED = [
    {'name': 'Gelée', 'g': '🟢', 'hp': 18, 'atk': 6, 'def': 1, 'spd': 3, 'xp': 6, 'gold': 5},
    {'name': 'Loup', 'g': '🐺', 'hp': 26, 'atk': 8, 'def': 2, 'spd': 7, 'xp': 9, 'gold': 7},
    {'name': 'Gobelin', 'g': '👺', 'hp': 32, 'atk': 9, 'def': 3, 'spd': 5, 'xp': 12, 'gold': 11},
    {'name': 'Squelette', 'g': '💀', 'hp': 42, 'atk': 12, 'def': 4, 'spd': 4, 'xp': 17, 'gold': 15},
    {'name': 'Ogre', 'g': '👹', 'hp': 85, 'atk': 16, 'def': 6, 'spd': 3, 'xp': 38, 'gold': 32},
]
POOL = [[0, 1], [1, 2], [2, 3], [3, 4]]
GOB = {'name': 'Gobelin', 'g': '👺', 'hp': 32, 'atk': 9, 'def': 3, 'spd': 5, 'xp': 14, 'gold': 10}

# ---------- Generateur (generateur.js) ----------
RACES = [
    {'id': 'humain', 'n': 'Humain', 'asi': {'all': 1}, 'noms': ['Aldric', 'Mara', 'Joran', 'Elise', 'Bastien', 'Sibylle']},
    {'id': 'nain', 'n': 'Nain', 'asi': {'con': 2, 'wis': 1}, 'noms': ['Hodrik', 'Brunna', 'Thorin', 'Gerda', 'Durgan', 'Helga']},
    {'id': 'elfe', 'n': 'Elfe', 'asi': {'dex': 2, 'int': 1}, 'noms': ['Lysa', 'Thalion', 'Aelwen', 'Erevan', 'Sylvar', 'Naivara']},
    {'id': 'goliath', 'n': 'Goliath', 'asi': {'str': 2, 'con': 1}, 'noms': ['Skipp', 'Kavaki', 'Thalai', 'Gauthak']},
    {'id': 'genasi_eau', 'n': "Génasi de l'eau", 'asi': {'con': 2, 'wis': 1}, 'noms': ['Squall', 'Maris', 'Nerida', 'Coral']},
    {'id': 'halfelin', 'n': 'Halfelin', 'asi': {'dex': 2, 'cha': 1}, 'noms': ['Pip', 'Rosalie', 'Merry', 'Tobin', 'Linnet', 'Corrin']},
    {'id': 'drakeide', 'n': 'Drakéide', 'asi': {'str': 2, 'cha': 1}, 'noms': ['Kriv', 'Sora', 'Rhogar', 'Daar', 'Mehen', 'Jheri']},
    {'id': 'gnome', 'n': 'Gnome', 'asi': {'int': 2, 'con': 1}, 'noms': ['Zerin', 'Fibi', 'Nim', 'Orla', 'Bimpnottin', 'Wren']},
    {'id': 'demielfe', 'n': 'Demi-elfe', 'asi': {'cha': 2, 'dex': 1, 'con': 1}, 'noms': ['Kiri', 'Lyra', 'Soren', 'Maelis', 'Taren', 'Vael']},
    {'id': 'demiorc', 'n': 'Demi-orc', 'asi': {'str': 2, 'con': 1}, 'noms': ['Kael', 'Grosh', 'Ulra', 'Baagh', 'Shara', 'Dench']},
    {'id': 'tieffelin', 'n': 'Tieffelin', 'asi': {'int': 1, 'cha': 2}, 'noms': ['Nyx', 'Zariel', 'Mordai', 'Akta', 'Rieta', 'Ember']},
]
CLASSES = [
    {'id': 'barbare', 'n': 'Barbare', 'g': '🪓', 'b': {'hp': 48, 'mp': 4, 'atk': 10, 'def': 5, 'mag': 1, 'spd': 5}, 'gr': {'hp': 9, 'mp': .6, 'atk': 2.4, 'def': 1.2, 'mag': .2, 'spd': .6}, 'sk': ['rage', 'tourbillon']},
    {'id': 'barde', 'n': 'Barde', 'g': '🎻', 'b': {'hp': 28, 'mp': 18, 'atk': 4, 'def': 3, 'mag': 7, 'spd': 7}, 'gr': {'hp': 5, 'mp': 3.4, 'atk': .8, 'def': .8, 'mag': 1.8, 'spd': 1}, 'sk': ['chant', 'soin', 'foudre']},
    {'id': 'clerc', 'n': 'Clerc', 'g': '✝️', 'b': {'hp': 34, 'mp': 16, 'atk': 6, 'def': 6, 'mag': 8, 'spd': 4}, 'gr': {'hp': 6, 'mp': 3.2, 'atk': 1.2, 'def': 1.4, 'mag': 2, 'spd': .5}, 'sk': ['soin', 'lumiere', 'foudre']},
    {'id': 'druide', 'n': 'Druide', 'g': '🌿', 'b': {'hp': 30, 'mp': 18, 'atk': 4, 'def': 4, 'mag': 9, 'spd': 5}, 'gr': {'hp': 5.5, 'mp': 3.6, 'atk': .8, 'def': 1, 'mag': 2.2, 'spd': .7}, 'sk': ['epine', 'soin', 'foudre']},
    {'id': 'guerrier', 'n': 'Guerrier', 'g': '⚔️', 'b': {'hp': 42, 'mp': 6, 'atk': 9, 'def': 6, 'mag': 2, 'spd': 5}, 'gr': {'hp': 8, 'mp': 1, 'atk': 2.2, 'def': 1.6, 'mag': .3, 'spd': .6}, 'sk': ['frappe', 'tourbillon']},
    {'id': 'moine', 'n': 'Moine', 'g': '👊', 'b': {'hp': 32, 'mp': 10, 'atk': 8, 'def': 4, 'mag': 3, 'spd': 9}, 'gr': {'hp': 6, 'mp': 2, 'atk': 1.8, 'def': 1, 'mag': .6, 'spd': 1.4}, 'sk': ['poing', 'estoc']},
    {'id': 'paladin', 'n': 'Paladin', 'g': '🛡️', 'b': {'hp': 42, 'mp': 10, 'atk': 8, 'def': 7, 'mag': 4, 'spd': 4}, 'gr': {'hp': 8, 'mp': 2, 'atk': 1.9, 'def': 1.7, 'mag': .8, 'spd': .5}, 'sk': ['coupsacre', 'soin', 'tourbillon']},
    {'id': 'rodeur', 'n': 'Rôdeur', 'g': '🏹', 'b': {'hp': 34, 'mp': 10, 'atk': 8, 'def': 4, 'mag': 3, 'spd': 8}, 'gr': {'hp': 6.5, 'mp': 2, 'atk': 1.9, 'def': 1, 'mag': .6, 'spd': 1.2}, 'sk': ['fleche', 'double', 'soin']},
    {'id': 'roublard', 'n': 'Roublard', 'g': '🗡️', 'b': {'hp': 30, 'mp': 10, 'atk': 7, 'def': 4, 'mag': 3, 'spd': 9}, 'gr': {'hp': 6, 'mp': 2, 'atk': 1.8, 'def': 1, 'mag': .6, 'spd': 1.4}, 'sk': ['double', 'estoc']},
    {'id': 'ensorceleur', 'n': 'Ensorceleur', 'g': '✨', 'b': {'hp': 24, 'mp': 22, 'atk': 3, 'def': 3, 'mag': 11, 'spd': 6}, 'gr': {'hp': 4.2, 'mp': 4.2, 'atk': .5, 'def': .7, 'mag': 2.6, 'spd': .8}, 'sk': ['feu', 'foudre']},
    {'id': 'occultiste', 'n': 'Occultiste', 'g': '🌑', 'b': {'hp': 28, 'mp': 18, 'atk': 4, 'def': 4, 'mag': 10, 'spd': 5}, 'gr': {'hp': 5, 'mp': 3.6, 'atk': .8, 'def': 1, 'mag': 2.4, 'spd': .7}, 'sk': ['sortnoir', 'feu', 'foudre']},
    {'id': 'artificier', 'n': 'Artificier', 'g': '⚙️', 'b': {'hp': 34, 'mp': 16, 'atk': 5, 'def': 6, 'mag': 8, 'spd': 5}, 'gr': {'hp': 6.2, 'mp': 3, 'atk': 1, 'def': 1.4, 'mag': 1.9, 'spd': .7}, 'sk': ['bricolage', 'elixir', 'canon']},
    {'id': 'pilote', 'n': "Pilote d'armure", 'lab': "Pilote d'armure (Proposé)", 'propose': True, 'g': '🤖', 'b': {'hp': 44, 'mp': 8, 'atk': 8, 'def': 8, 'mag': 3, 'spd': 3}, 'gr': {'hp': 8.4, 'mp': 1.4, 'atk': 1.9, 'def': 1.9, 'mag': .5, 'spd': .4}, 'sk': ['poingacier', 'rempart']},
    {'id': 'runes', 'n': 'Ingénieur de runes', 'lab': 'Ingénieur de runes (Proposé)', 'propose': True, 'g': '🔣', 'b': {'hp': 28, 'mp': 20, 'atk': 3, 'def': 4, 'mag': 10, 'spd': 6}, 'gr': {'hp': 5, 'mp': 3.8, 'atk': .6, 'def': .9, 'mag': 2.4, 'spd': .8}, 'sk': ['runefeu', 'elixir', 'foudre']},
    {'id': 'chaudronnier', 'n': 'Chaudronnier', 'lab': 'Chaudronnier (Proposé)', 'propose': True, 'g': '⚗️', 'b': {'hp': 32, 'mp': 16, 'atk': 5, 'def': 5, 'mag': 8, 'spd': 6}, 'gr': {'hp': 6, 'mp': 3.2, 'atk': 1, 'def': 1.2, 'mag': 1.9, 'spd': .8}, 'sk': ['fiole', 'elixir', 'bricolage']},
    {'id': 'magicien', 'n': 'Magicien', 'g': '🔮', 'b': {'hp': 26, 'mp': 20, 'atk': 3, 'def': 3, 'mag': 10, 'spd': 6}, 'gr': {'hp': 4.5, 'mp': 4, 'atk': .6, 'def': .8, 'mag': 2.4, 'spd': .8}, 'sk': ['feu', 'soin', 'foudre']},
]


# Les 6 caracteristiques D&D -> les 6 enseignes de La Donne (REGLES.md §1).
# Tableau « Standard Array by Class » du SRD 5.2.1 (CC-BY 4.0) : FOR DEX CON INT SAG CHA.
CARACS_CLASSE = {
    'barbare': (15, 13, 14, 10, 12, 8), 'barde': (8, 14, 12, 13, 10, 15), 'clerc': (14, 8, 13, 10, 15, 12),
    'druide': (8, 12, 14, 13, 15, 10), 'guerrier': (15, 14, 13, 8, 10, 12), 'moine': (12, 15, 13, 10, 14, 8),
    'paladin': (15, 10, 13, 8, 12, 14), 'rodeur': (12, 15, 13, 8, 14, 10), 'roublard': (12, 15, 13, 14, 10, 8),
    'ensorceleur': (10, 13, 14, 8, 12, 15), 'occultiste': (8, 14, 13, 12, 10, 15), 'magicien': (8, 12, 13, 15, 14, 10),
}
# Artificier (hors SRD) et classes magitek (Proposé) : pas de tableau officiel, a fixer par Samir.
CARAC_ASI = (('FOR', 'str'), ('DEX', 'dex'), ('CON', 'con'), ('INT', 'int'), ('SAG', 'wis'), ('CHA', 'cha'))


def caracs(u):
    """6 caracteristiques D&D d'un personnage : tableau standard de sa classe + bonus de sa race. None si inconnu."""
    if u.get('caracs'):          # personnage de joueur : ses caracteristiques de fiche font foi
        return dict(u['caracs'])
    base = CARACS_CLASSE.get(u.get('classe_id'))
    if not base:
        return None
    r = next((x for x in RACES if x['n'] == u.get('race') or x['id'] == u.get('race')), None)
    a = (r or {}).get('asi', {})
    return {k: base[i] + a.get(cle, 0) + a.get('all', 0) for i, (k, cle) in enumerate(CARAC_ASI)}


def par_id(liste, ident):
    for x in liste:
        if x['id'] == ident:
            return x
    return None


def stats_race(b, asi):
    s = dict(b)
    a = asi or {}
    tout = a.get('all', 0)
    v = lambda k: a.get(k, 0) + tout
    s['atk'] += v('str'); s['spd'] += v('dex'); s['hp'] += 3 * v('con'); s['def'] += v('con') // 2
    s['mag'] += v('int') + v('wis') // 2; s['mp'] += 2 * v('wis') + v('cha')
    s['def'] += v('wis') // 2; s['atk'] += v('cha') // 2
    return s


def construire(race_id, classe_id, nom, ident):
    """Equivalent de GEN.build : renvoie (modele, unite)."""
    r, c = par_id(RACES, race_id), par_id(CLASSES, classe_id)
    if not r or not c:
        return None
    b = stats_race(c['b'], r['asi'])
    tpl = {'n': nom or r['noms'][0], 'g': c['g'], 'b': b, 'gr': c['gr'], 'sk': list(c['sk']), 'race': r['n'], 'classe': c['n'], 'classe_id': c['id']}
    unite = {'id': ident, 'kind': 'pj', 'name': tpl['n'], 'g': c['g'], 'lv': 1, 'xp': 0, 'hp': b['hp'], 'mhp': b['hp'], 'mp': b['mp'], 'mmp': b['mp'],
             'atk': b['atk'], 'def': b['def'], 'mag': b['mag'], 'spd': b['spd'], 'wa': 0, 'wd': 0, 'px': 0.0, 'py': 0.0,
             'race': r['n'], 'classe': c['n'], 'classe_id': c['id']}
    return tpl, unite


# ---------- Regimes de mort (v2.3) ----------
REGIMES = {
    'ko': {'n': 'KO seulement', 'd': 'Personne ne meurt. Défaite = retour au village.'},
    'adulte': {'n': 'Adulte (Ombres)', 'd': 'Mourir fait devenir Ombre. Les Ombres renaissent si un héros vit à la fin de la scène.'},
    'cauchemar': {'n': 'Cauchemar', 'd': 'Mort permanente. Les Ombres ne reviennent pas. Les PNJ meurent, sauf armure de scénario.'},
}

# Portees en mode grille
PORTEE = {'atk': 1, 'phys': 1, 'multi': 1, 'pierce': 2, 'mag': 3, 'heal': 3, 'all': 3}


# ---------- Les personnages des joueurs de Samir (fiches du Drive, niveau 1 dans leur classe) ----------
# caracs = valeurs des fiches ; pv et ca de la fiche gardes pour reference (le G.S.M. a sa propre echelle de PV).
# Compagnons : Trixelle et Mitch sont des « joueurs non humains » (pilotes par leur joueur ou par le MJ).
PERSOS_JOUEURS = [
    {'id': 'kael', 'n': 'Kael', 'nom_complet': 'Kael Vent-des-Cimes', 'joueur': 'Antoine', 'race': 'demielfe', 'classe': 'rodeur',
     'caracs': {'FOR': 14, 'DEX': 16, 'CON': 14, 'INT': 10, 'SAG': 18, 'CHA': 10}, 'skin': 'kael', 'fiche': 'feuille_perso_kael.pdf'},
    {'id': 'milo', 'n': 'Milo', 'nom_complet': 'Milo', 'joueur': 'Oscar', 'race': 'halfelin', 'classe': 'barde',
     'caracs': {'FOR': 10, 'DEX': 16, 'CON': 15, 'INT': 8, 'SAG': 8, 'CHA': 16}, 'ca': 14, 'skin': 'milo', 'fiche': 'Fiche_perso_Milo_ordi_portable.pdf'},
    {'id': 'skipp', 'n': 'Skipp', 'nom_complet': "Skipp, Lame de Lang'pendu", 'joueur': 'Ewan', 'race': 'goliath', 'classe': 'occultiste',
     'caracs': {'FOR': 10, 'DEX': 15, 'CON': 13, 'INT': 10, 'SAG': 10, 'CHA': 17}, 'pv': 9, 'ca': 13, 'skin': 'base', 'fiche': 'Skipp.pdf'},
    {'id': 'squall', 'n': 'Squall', 'nom_complet': 'Squall Maelstrom', 'joueur': 'Eric', 'race': 'genasi_eau', 'classe': 'druide',
     'caracs': {'FOR': 10, 'DEX': 14, 'CON': 16, 'INT': 10, 'SAG': 16, 'CHA': 8}, 'pv': 11, 'ca': 13, 'skin': 'squall', 'fiche': 'squall_maelstrom_new.pdf'},
]
COMPAGNONS_JOUEURS = [
    {'id': 'trixelle', 'n': 'Trixelle', 'lien': 'kael', 'race': 'Pixie (Cour d\'Été)', 'classe': 'druide', 'tact': 'soutien',
     'caracs': {'FOR': 2, 'DEX': 20, 'CON': 8, 'INT': 10, 'SAG': 14, 'CHA': 15}, 'pv': 20, 'ca': 18, 'skin': 'trixelle', 'taille': .45,
     'fiche': 'Fiche Trixelle .pdf'},
    {'id': 'mitch', 'n': 'Mitch', 'lien': 'milo', 'race': 'Grenouille céleste', 'classe': 'barde', 'tact': 'soutien',
     'caracs': {'FOR': 2, 'DEX': 20, 'CON': 8, 'INT': 14, 'SAG': 16, 'CHA': 18}, 'pv': 15, 'ca': 18, 'skin': 'mitch', 'modele': 'Frog',
     'fiche': 'Mitch G Frog - Handout.pdf'},
]


# ---------- Beta 2.1 solo : Robyn & the Hoods, les 6 bardes virtuels (2026-12-07) ----------
# Source : Drive « Bonus traxx, les autres échappé de l'asile…(+visuel) » (28/11) pour les classes et sous-classes ;
# mise a jour de la Sirene (Soeurs de la Mer : Clerc + Barde des Esprits + Occultiste) et « fiche canon (màj 27/11) ».
# Consigne de Samir : « ils sont niv 1 de chaque classe ». Les sous-classes sont notees pour plus tard.
# Caracteristiques : aucune fiche chiffree dans le Drive -> tableau standard SRD du Barde (A FIXER PAR SAMIR).
# Stats G.S.M. : moyenne des bases de leurs classes, competences de toutes leurs classes.
HOODS = [
    {'id': 'robyn', 'n': 'Robyn', 'nom_complet': 'Robyn, le Luthéran', 'race': 'Humain', 'role': 'Chant / Luth',
     'classes': [('barde', 'Collège des Épées'), ('roublard', 'Bretteur'), ('guerrier', 'Maître de bataille')],
     'tact': 'offensif', 'modele': 'Rogue', 'devise': "Je ne vole pas les riches. Je corrige une anomalie de répartition."},
    {'id': 'brakktil', 'n': "Brakk'til", 'nom_complet': "Brakk'til, demi-fer demi-folie", 'race': 'Mi-elfe mi-nain (construct animé)', 'role': 'Batterie métallique',
     'classes': [('barde', 'Collège de la Création'), ('artificier', 'Artilleur'), ('guerrier', 'Maître de bataille')],
     'tact': 'equilibre', 'modele': 'Knight', 'devise': "J'ai calculé les risques. J'ai juste oublié de compter les miens."},
    {'id': 'sirene', 'n': 'La Sirène', 'nom_complet': "La Sirène à l'envers", 'race': 'Sirène inversée', 'role': 'Basse / Harpe métallique', 'pronom': 'iel',
     'classes': [('clerc', 'Sœurs de la Mer'), ('barde', 'Collège des Esprits'), ('occultiste', 'Patronnes : les Sœurs de la Mer')],
     'tact': 'equilibre', 'modele': 'Mage', 'devise': "Je ne chante pas pour attirer les marins. Je chante pour leur faire regretter d'être venus."},
    {'id': 'pustule', 'n': 'Maître Pustule', 'nom_complet': 'Maître Pustule, médecin de campagne', 'race': 'Gobelin', 'role': 'Vents / Chœurs',
     'classes': [('barde', 'Collège du Savoir'), ('artificier', 'Alchimiste'), ('clerc', 'Domaine de la Tombe')],
     'tact': 'soutien', 'modele': 'Goblin', 'devise': "Bonne nouvelle : ce n'est probablement pas contagieux."},
    {'id': 'osseux', 'n': 'Sir Osseux', 'nom_complet': 'Sir Osseux, chevalier mort-vivant', 'race': 'Mort-vivant', 'role': 'Violon / Chœurs graves',
     'classes': [('barde', 'Collège des Esprits'), ('paladin', 'Serment de Vengeance'), ('guerrier', 'Maître de bataille')],
     'tact': 'equilibre', 'modele': 'Skeleton', 'devise': "Je suis mort pour mon roi. Je suis revenu pour les royalties."},
    {'id': 'jeanclaude', 'n': 'Jean-Claude', 'nom_complet': 'Jean-Claude, dragon fiscalement inexistant', 'race': 'Dragon (édition compacte)', 'role': 'Flûte / Effets',
     'classes': [('barde', 'Collège de la Création'), ('ensorceleur', 'Lignée draconique'), ('occultiste', 'Fiélon')],
     'tact': 'offensif', 'taille': .55, 'devise': "Je ne suis pas petit. Je suis en édition compacte."},
]
CARACS_HOODS = dict(zip(('FOR', 'DEX', 'CON', 'INT', 'SAG', 'CHA'), CARACS_CLASSE['barde']))


def perso_hood(d, ident, compagnon=False):
    """Fabrique (modele, unite) G.S.M. d'un Hood : niveau 1 dans chacune de ses classes."""
    cs = [par_id(CLASSES, c) for c, _ in d['classes']]
    b = {x: max(1, int(round(sum(c['b'][x] for c in cs) / len(cs)))) for x in cs[0]['b']}
    gr = {x: round(sum(c['gr'][x] for c in cs) / len(cs), 2) for x in cs[0]['gr']}
    sk = []
    for c in cs:
        sk += [k for k in c['sk'] if k not in sk]
    lib = ' / '.join(c['n'] for c in cs)
    tpl = {'n': d['n'], 'g': cs[0]['g'], 'b': b, 'gr': gr, 'sk': sk, 'race': d['race'], 'classe': lib, 'classe_id': cs[0]['id']}
    u = {'id': ident, 'kind': 'assist' if compagnon else 'pj', 'name': d['n'], 'g': cs[0]['g'], 'lv': 1, 'xp': 0, 'hp': b['hp'], 'mhp': b['hp'],
         'mp': b['mp'], 'mmp': b['mp'], 'atk': b['atk'], 'def': b['def'], 'mag': b['mag'], 'spd': b['spd'], 'wa': 0, 'wd': 0, 'px': 0.0, 'py': 0.0,
         'race': d['race'], 'classe': lib, 'classe_id': cs[0]['id'], 'caracs': dict(CARACS_HOODS), 'hood': d['id'],
         'niveaux': {c: 1 for c, _ in d['classes']}, 'sous_classes': {c: sc for c, sc in d['classes']}}
    if d.get('modele'):
        u['modele'] = d['modele']
    if d.get('taille'):
        u['taille'] = d['taille']
    return tpl, u


def mod(v):
    return (v - 10) // 2


def perso_joueur(d, ident, compagnon=False):
    """Fabrique (modele, unite) G.S.M. a partir d'une fiche : base de la classe, ajustee par les modificateurs de la fiche."""
    c = par_id(CLASSES, d['classe'])
    k = d['caracs']
    m = {'str': mod(k['FOR']), 'dex': mod(k['DEX']), 'con': mod(k['CON']), 'int': mod(k['INT']), 'wis': mod(k['SAG']), 'cha': mod(k['CHA'])}
    b = stats_race(c['b'], m)
    b = {x: max(1, int(round(v))) for x, v in b.items()}
    r = par_id(RACES, d['race'])
    race = r['n'] if r else d['race']
    tpl = {'n': d['n'], 'g': c['g'], 'b': b, 'gr': c['gr'], 'sk': list(c['sk']), 'race': race, 'classe': c['n'], 'classe_id': c['id']}
    u = {'id': ident, 'kind': 'assist' if compagnon else 'pj', 'name': d['n'], 'g': c['g'], 'lv': 1, 'xp': 0, 'hp': b['hp'], 'mhp': b['hp'],
         'mp': b['mp'], 'mmp': b['mp'], 'atk': b['atk'], 'def': b['def'], 'mag': b['mag'], 'spd': b['spd'], 'wa': 0, 'wd': 0, 'px': 0.0, 'py': 0.0,
         'race': race, 'classe': c['n'], 'classe_id': c['id'], 'caracs': dict(k), 'joueur_perso': d['id']}
    if d.get('modele'):
        u['modele'] = d['modele']
    if d.get('taille'):
        u['taille'] = d['taille']
    return tpl, u
