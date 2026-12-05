# -*- coding: utf-8 -*-
"""RESERVE : ancien moteur La Donne v7.1 (celui du GSM v2.5). Remplace par ladonne.py (v11, REGLES.md). Garde comme reserve de pieces."""
import random

ENSEIGNES = ['Epees', 'Batons', 'Boucliers', 'Deniers', 'Parchemins', 'Coupes']
RANGS = {0: 'Aucune carte', 1: 'Hauteur seule', 2: 'Paire', 3: 'Double paire', 4: 'Brelan', 5: 'Quinte', 6: 'Full', 7: 'Carre', 8: 'Quinte flush'}
PALIERS = [
    {'max': 4, 'nom': 'facile', 'req': 'Paire >= SR', 'ok': lambda e, sr: e['rang'] > 2 or (e['rang'] == 2 and e['paire'] >= sr)},
    {'max': 8, 'nom': 'normale', 'req': 'Double paire', 'ok': lambda e, sr: e['rang'] >= 3},
    {'max': 12, 'nom': 'complexe', 'req': 'Brelan ou mieux', 'ok': lambda e, sr: e['rang'] >= 4},
    {'max': 16, 'nom': 'difficile', 'req': 'Carre', 'ok': lambda e, sr: e['rang'] >= 7},
    {'max': 20, 'nom': 'heroique', 'req': 'Full / Quinte', 'ok': lambda e, sr: e['rang'] >= 5},
    {'max': 21, 'nom': 'impossible', 'req': 'Quinte flush 6-10', 'ok': lambda e, sr: e['qf610']},
]
INTRO = [1, 1, 5, 11, 17, 19]


def tier(n):
    return 4 if n >= 17 else 3 if n >= 11 else 2 if n >= 5 else 1


class LaDonne:
    def __init__(self, graine=None):
        self.rand = random.Random(graine).random

    def melanger(self, c):
        p = list(c)
        for i in range(len(p) - 1, 0, -1):
            j = int(self.rand() * (i + 1))
            p[i], p[j] = p[j], p[i]
        return p

    def creer_deck(self, niveau=1, ordre=ENSEIGNES, proprio='x', joker=None):
        o = []
        for e in ordre:
            if e in ENSEIGNES and e not in o:
                o.append(e)
        for e in ENSEIGNES:
            if e not in o:
                o.append(e)
        deck = []

        def add(ens, v, tete=None):
            c = {'id': proprio + ':' + ens[:3] + str(tete or v), 'valeur': v, 'couleur': ens}
            if tete:
                c['tete'] = tete
            deck.append(c)
        for i, ens in enumerate(o):
            if niveau < INTRO[i]:
                continue
            vmax = min(10, 6 + niveau) if i < 2 else (min(10, 7 + niveau - INTRO[i]) if i < 4 else 10)
            for v in range(2, vmax + 1):
                add(ens, v)
            if niveau >= (10 if i else 9):
                add(ens, 11, 'Valet')
            if niveau >= (16 if i else 15):
                add(ens, 12, 'Dame')
            if not i and niveau >= 18:
                add(ens, 13, 'Roi')
        if joker:
            deck.append({'id': proprio + ':joker', 'valeur': 0, 'couleur': 'Totem', 'joker': True, 'nom': joker.get('nom'), 'sfx': joker.get('sfx'), 'ens': joker.get('ens')})
        return self.melanger(deck)

    def piocher(self, p):
        if not p['pioche']:
            p['pioche'] = self.melanger(p['defausse'])
            p['defausse'] = []
        return p['pioche'].pop() if p['pioche'] else None

    def _base(self, std):
        cnt, col = {}, {}
        for c in std:
            cnt[c['valeur']] = cnt.get(c['valeur'], 0) + 1
            col[c['couleur']] = col.get(c['couleur'], 0) + 1
        occ = sorted(cnt.values(), reverse=True) + [0, 0]
        vals = sorted(cnt.keys())
        suite = len(vals) >= 3 and len(vals) == len(std) and all(i == 0 or v == vals[i - 1] + 1 for i, v in enumerate(vals))
        flush = len(std) >= 3 and any(n == len(std) for n in col.values())
        rang = 1
        if suite and flush:
            rang = 8
        elif occ[0] == 4:
            rang = 7
        elif occ[0] == 3 and occ[1] == 2:
            rang = 6
        elif suite:
            rang = 5
        elif occ[0] == 3:
            rang = 4
        elif occ[0] == 2 and occ[1] == 2:
            rang = 3
        elif occ[0] == 2:
            rang = 2
        pr = [v for v in vals if cnt[v] >= 2]
        return {'rang': rang, 'paire': pr[-1] if pr else 0, 'valeurMax': vals[-1] if vals else 0,
                'couleur3': any(n >= 3 for n in col.values()),
                'qf610': rang == 8 and len(std) == 5 and vals[0] == 6}

    def evaluer(self, cartes, niveau=1):
        cs = list(cartes or [])[:5]
        jokers = [c for c in cs if c.get('joker')]
        std = [c for c in cs if not c.get('joker')]
        if not cs:
            return {'rang': 0, 'nom': RANGS[0], 'contientDeux': False, 'deuxACru': False, 'paire': 0, 'valeurMax': 0, 'qf610': False, 'apotheose': False, 'totem': False, 'couleur3': False}
        best = [self._base(std)]
        apo = False

        def essayer(arr):
            r = self._base(arr)
            if r['rang'] > best[0]['rang'] or (r['rang'] == best[0]['rang'] and r['valeurMax'] > best[0]['valeurMax']):
                best[0] = r
                return True
            return False
        j = next((x for x in jokers if x.get('ens')), None)
        if j:
            for v in range(2, 14):
                essayer(std + [{'valeur': v, 'couleur': j['ens']}])
        if niveau >= 17:
            tetes = sorted(set(c['valeur'] for c in std if c['valeur'] > 10))
            for i, c in enumerate(std):
                if c['valeur'] == 2:
                    for v in tetes:
                        if essayer([dict(x, valeur=v) if k == i else x for k, x in enumerate(std)]):
                            apo = True
        contient_deux = any(c['valeur'] == 2 for c in std)
        r = dict(best[0])
        r.update({'nom': RANGS[r['rang']], 'contientDeux': contient_deux, 'deuxACru': contient_deux and r['rang'] == 1, 'apotheose': apo, 'totem': bool(jokers)})
        return r

    def tirer_atout(self):
        return 1 + int(self.rand() * 21)

    def palier(self, atout):
        for p in PALIERS:
            if atout <= p['max']:
                return p
        return PALIERS[5]

    def resoudre(self, cartes, atout, sr=2, bonus_arme=0, niveau=1):
        e = self.evaluer(cartes, niveau)
        p = self.palier(atout)
        ok, effet = False, None
        if e['deuxACru']:
            t = tier(niveau)
            degre = 'fiasco' if t == 1 else 'deux_inverse' if t == 3 else 'echec_tactique'
            effet = ("attaque d'opportunite ou perte d'action bonus" if t == 1 else
                     "le MJ relance la main d'un PNJ ou annule une capacite legendaire mineure" if t == 3 else 'pas de riposte ennemie')
        else:
            ok = p['ok'](e, sr)
            degre = (('triomphe' if e['rang'] >= 8 else 'critique' if e['rang'] >= 6 else 'majeur' if e['rang'] >= 3 else 'net') if ok
                     else ('partiel' if e['rang'] == 1 else 'echec'))
        return {'degre': degre, 'succes': ok, 'effet': effet, 'main': e['nom'], 'rang': e['rang'], 'palier': p['nom'], 'requis': p['req'], 'atout': atout,
                'degats': (e['rang'] + bonus_arme) if ok else (1 if degre == 'partiel' else 0),
                'rejet': 1 if e['contientDeux'] else 0, 'bonusCouleur': e['couleur3'], 'totem': e['totem'], 'apotheose': e['apotheose']}
