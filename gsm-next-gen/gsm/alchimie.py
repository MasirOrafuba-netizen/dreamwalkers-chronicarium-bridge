# -*- coding: utf-8 -*-
"""Chaudron et doodle (v2.4, PROPOSE : a valider par Samir nom par nom). Copie d'alchimie.js."""
import random

ELEM = {
    'feu': {'n': 'Feu', 'g': '🔥'}, 'eau': {'n': 'Eau', 'g': '💧'}, 'terre': {'n': 'Terre', 'g': '🪨'}, 'air': {'n': 'Air', 'g': '🌬️'},
    'vapeur': {'n': 'Vapeur', 'g': '♨️'}, 'boue': {'n': 'Boue', 'g': '🟤'}, 'lave': {'n': 'Lave', 'g': '🌋'}, 'fumee': {'n': 'Fumée', 'g': '💨'},
    'nuage': {'n': 'Nuage', 'g': '☁️'}, 'poussiere': {'n': 'Poussière', 'g': '✨'}, 'brique': {'n': 'Brique', 'g': '🧱'}, 'obsidienne': {'n': 'Obsidienne', 'g': '⚫'},
    'foudre': {'n': 'Foudre', 'g': '⚡'}, 'pluie': {'n': 'Pluie', 'g': '🌧️'}, 'tisane': {'n': 'Tisane', 'g': '🍵'}, 'infusion': {'n': 'Infusion fraîche', 'g': '🫖'},
    'onguent': {'n': 'Onguent', 'g': '🧴'}, 'bombe': {'n': 'Bombe de poudre', 'g': '💣'}, 'elixir': {'n': 'Élixir', 'g': '🧪'}, 'encens': {'n': 'Encens', 'g': '🪔'},
    'soupe': {'n': "Soupe d'ortie", 'g': '🍲'}, 'talisman': {'n': 'Talisman de foudre', 'g': '🔮'},
}
BASE = ['feu', 'eau', 'terre', 'air']
ING = {
    'sauge': {'n': 'Sauge', 'g': '🌿', 'tile': '.'}, 'menthe': {'n': 'Menthe', 'g': '🌱', 'tile': '.'}, 'achillee': {'n': 'Achillée', 'g': '🌼', 'tile': '.'},
    'lavande': {'n': 'Lavande', 'g': '💜', 'tile': '.'}, 'ortie': {'n': 'Ortie', 'g': '🍃', 'tile': 'f'}, 'ail': {'n': 'Ail des ours', 'g': '🧄', 'tile': 'f'},
    'eclat': {'n': 'Éclat de pierre', 'g': '💎', 'tile': 'p'},
}
RECIPES = [
    {'a': 'feu', 'b': 'eau', 'r': 'vapeur'}, {'a': 'terre', 'b': 'eau', 'r': 'boue'}, {'a': 'feu', 'b': 'terre', 'r': 'lave'},
    {'a': 'air', 'b': 'feu', 'r': 'fumee'}, {'a': 'air', 'b': 'eau', 'r': 'nuage'}, {'a': 'air', 'b': 'terre', 'r': 'poussiere'},
    {'a': 'boue', 'b': 'feu', 'r': 'brique'}, {'a': 'lave', 'b': 'eau', 'r': 'obsidienne'}, {'a': 'nuage', 'b': 'feu', 'r': 'foudre'},
    {'a': 'nuage', 'b': 'eau', 'r': 'pluie'},
    {'a': 'sauge', 'b': 'eau', 'r': 'tisane', 'item': {'k': 'potion', 'q': 1}},
    {'a': 'menthe', 'b': 'eau', 'r': 'infusion', 'item': {'k': 'ether', 'q': 1}},
    {'a': 'achillee', 'b': 'vapeur', 'r': 'onguent', 'item': {'k': 'potion', 'q': 2}},
    {'a': 'ortie', 'b': 'feu', 'r': 'soupe', 'item': {'k': 'potion', 'q': 1}},
    {'a': 'lavande', 'b': 'fumee', 'r': 'encens', 'item': {'k': 'ether', 'q': 2}},
    {'a': 'sauge', 'b': 'menthe', 'r': 'elixir', 'item': {'k': 'elixir', 'q': 1}},
    {'a': 'eclat', 'b': 'feu', 'r': 'bombe', 'item': {'k': 'bombe', 'q': 1}},
    {'a': 'eclat', 'b': 'foudre', 'r': 'talisman', 'item': {'k': 'bombe', 'q': 2}},
    {'a': 'ail', 'b': 'poussiere', 'r': 'bombe', 'item': {'k': 'bombe', 'q': 1}},
]
_cle = lambda a, b: a + '|' + b if a < b else b + '|' + a
IDX = {_cle(x['a'], x['b']): x for x in RECIPES}


def nom(i):
    return (ELEM.get(i) or ING.get(i) or {'n': i})['n']


def glyph(i):
    return (ELEM.get(i) or ING.get(i) or {'g': ''})['g']


def init(G):
    if not G.get('doodle'):
        G['doodle'] = {b: 1 for b in BASE}
    G.setdefault('ing', {})


def dispo(G):
    init(G)
    out = [{'id': i, 'kind': 'elem', 'label': glyph(i) + ' ' + nom(i)} for i in G['doodle']]
    for i, n in G['ing'].items():
        if n > 0:
            out.append({'id': i, 'kind': 'ing', 'label': '%s %s x%d' % (glyph(i), nom(i), n)})
    return out


def combine(G, a, b):
    init(G)
    rec = IDX.get(_cle(a, b))
    if not rec:
        return {'ok': False, 'text': "Le mélange fume, puis ne donne rien. (Rien n'est consommé.)"}
    cout = lambda i: not (i in ING and not G['ing'].get(i, 0) > 0)
    if not cout(a) or not cout(b):
        return {'ok': False, 'text': 'Il manque un ingrédient.'}
    if a == b and a in ING and G['ing'][a] < 2:
        return {'ok': False, 'text': 'Il en faut deux.'}
    for i in (a, b):
        if i in ING:
            G['ing'][i] -= 1
    neuf = rec['r'] not in G['doodle']
    G['doodle'][rec['r']] = 1
    t = ('DÉCOUVERTE : ' if neuf else '') + glyph(rec['r']) + ' ' + nom(rec['r']) + ' (' + nom(a) + ' + ' + nom(b) + ').'
    if rec.get('item'):
        G.setdefault('inv', {})
        G['inv'][rec['item']['k']] = G['inv'].get(rec['item']['k'], 0) + rec['item']['q']
        t += ' Objet obtenu : %s x%d.' % (rec['item']['k'], rec['item']['q'])
    return {'ok': True, 'text': t, 'res': rec['r'], 'neuf': neuf, 'item': rec.get('item')}


def indice(G):
    init(G)
    ok = lambda i: i in G['doodle'] or i in ING
    possibles = [x for x in RECIPES if x['r'] not in G['doodle'] and ok(x['a']) and ok(x['b'])]
    if not possibles:
        return "Tu as tout trouvé avec ce que tu connais. Cueille d'autres plantes ou explore."
    x = random.choice(possibles)
    return 'Indice : essaie %s %s avec quelque chose qui ressemble à %s...' % (glyph(x['a']), nom(x['a']), glyph(x['b']))


def cueillette(tuile):
    l = [k for k, v in ING.items() if v['tile'] == tuile]
    return random.choice(l) if l else None


def stats(G):
    init(G)
    tot = {x['r'] for x in RECIPES}
    return {'trouve': len([k for k in G['doodle'] if k in tot]), 'total': len(tot)}
