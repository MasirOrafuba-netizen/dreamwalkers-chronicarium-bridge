# -*- coding: utf-8 -*-
"""Profils de contenu (profils.js v2.5) : memes regles, seule la mise en scene change.
Un profil ne touche JAMAIS aux chiffres. Le profil mature18 vit a part (branche privee) et n'est pas inclus."""
import random

PROFILS = {
    'kawaii': {
        'id': 'kawaii', 'label': 'Kawaii', 'pegi': '9-14',
        'verbes': {
            'normal': ['tape doucement', 'donne une pichenette a', 'fait un gros bisou-baffe a', 'bouscule'],
            'fort': ['envoie un super coup sur', 'fait voltiger', 'impressionne'],
            'critique': ['declenche une etoile filante sur', 'fait un coup magique sur'],
        },
        'ko': ['fait dodo', 'tourne en rond, tout etourdi', 'est trop fatigue pour continuer'],
        'degats': lambda d: ' (%d points)' % d,
        'couleur_fx': (1.0, 0.84, 0.94), 'sang': False,
        'ciel': (0.55, 0.45, 0.85),
    },
    'soft16': {
        'id': 'soft16', 'label': 'Realiste', 'pegi': '16',
        'verbes': {
            'normal': ['frappe', 'entaille', 'blesse', 'touche'],
            'fort': ['taille profondement', 'enfonce sa lame dans', 'fracasse'],
            'critique': ['porte un coup fatal a', 'perce la garde de'],
        },
        'ko': ["s'effondre", 'tombe, sonne', 'ne se releve pas'],
        'degats': lambda d: ' : %d degats' % d,
        'couleur_fx': (0.85, 0.1, 0.08), 'sang': True,
        'ciel': (0.35, 0.45, 0.65),
    },
}


class Profil:
    def __init__(self, ident='soft16'):
        self.courant = ident if ident in PROFILS else 'soft16'

    def choisir(self, ident):
        self.courant = ident if ident in PROFILS else 'soft16'
        return self.courant

    @property
    def p(self):
        return PROFILS[self.courant]

    def ko_txt(self):
        return random.choice(self.p['ko'])

    def narr(self, a, t, d, comp=None):
        p = self.p
        r = d / max(1, t['mhp'])
        cat = 'critique' if r >= 0.35 else 'fort' if r >= 0.18 else 'normal'
        v = random.choice(p['verbes'][cat])
        ko = ('. ' + t['name'] + ' ' + random.choice(p['ko']) + '.') if t['hp'] <= 0 else '.'
        return '%s%s %s %s%s%s' % (a['name'], (' (' + comp + ')') if comp else '', v, t['name'], p['degats'](d), ko)
