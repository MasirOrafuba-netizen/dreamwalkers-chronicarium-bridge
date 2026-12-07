# -*- coding: utf-8 -*-
"""Moteur La Donne v11 : traduction ligne a ligne de dreamwalkers/laDonneEngine.js (v11).
SOURCE DE VERITE : REGLES.md (v11, 4 decembre 2026). Chaque regle renvoie a sa section (§).
Decisions de Samir du 4/12/2026 : 6 enseignes, donne 3+3, 6 paliers, mains classees par probabilite,
le Fou hors mecanique, progression 1-20 calee sur le SRD 5.2.1.
L'ancien moteur v7.1 (celui du GSM v2.5) est garde dans ladonne_v7.py comme reserve de pieces."""
import time

# §1 : 6 enseignes = 6 caracteristiques
ENSEIGNES = ['Epees', 'Batons', 'Boucliers', 'Deniers', 'Parchemins', 'Coupes']
STAT_ENSEIGNE = {'FOR': 'Epees', 'DEX': 'Batons', 'CON': 'Boucliers', 'INT': 'Deniers', 'SAG': 'Parchemins', 'CHA': 'Coupes'}
NOM_ENSEIGNE = {'Epees': 'Épées', 'Batons': 'Bâtons', 'Boucliers': 'Boucliers', 'Deniers': 'Deniers',
                'Parchemins': 'Parchemins', 'Coupes': 'Coupes', 'Terrain': 'Terrain', 'Totem': 'Totem'}

# §4 : rangs par probabilite reelle
RANGS = {0: 'Aucune carte', 1: 'Hauteur seule', 2: 'Paire', 3: 'Double paire', 4: 'Brelan',
         5: 'Quinte', 6: 'Full', 7: 'Carre', 8: 'Quinte flush'}

# §5 : 6 paliers de l'Atout. rang = main minimum. Le palier facile exige en plus paire >= SR.
PALIERS = [
    {'max': 4, 'nom': 'facile', 'rang': 2, 'req': 'Paire >= SR'},
    {'max': 8, 'nom': 'normale', 'rang': 3, 'req': 'Double paire'},
    {'max': 12, 'nom': 'complexe', 'rang': 4, 'req': 'Brelan'},
    {'max': 16, 'nom': 'difficile', 'rang': 5, 'req': 'Quinte'},
    {'max': 20, 'nom': 'heroique', 'rang': 6, 'req': 'Full'},
    {'max': 21, 'nom': 'impossible', 'rang': 8, 'req': 'Quinte flush 6-10'},
]

# §3
MAX_PROPRES, MAX_SOUTIEN, TAILLE_MAIN = 3, 3, 5

# §2 : niveau d'arrivee de chaque enseigne, dans l'ordre majeure, mineure, 3e... 6e
ARRIVEE = [1, 1, 5, 11, 17, 19]


def rng(seed):
    """mulberry32 : deterministe, rejouable (memes tirages que la version JavaScript)."""
    a = [int(seed) & 0xFFFFFFFF]

    def imul(x, y):
        return (x * y) & 0xFFFFFFFF

    def suivant():
        a[0] = (a[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = a[0]
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return suivant


def rejet_de(e):
    """§6 : effet d'une main sur le Rejet : +1 avec un 2, -1 avec une Quinte, un Carre ou une Quinte flush (decision de Samir, 07/12/2026)."""
    return (1 if e['contientDeux'] else 0) - (1 if e['rang'] in (5, 7, 8) else 0)


def ordre_enseignes(stats=None):
    """Ordre des enseignes d'un personnage : stats decroissantes, egalites dans l'ordre FOR DEX CON INT SAG CHA."""
    stats = stats or {}
    st = []
    for i, k in enumerate(STAT_ENSEIGNE):
        try:
            v = float(stats[k])
        except (KeyError, TypeError, ValueError):
            v = 10
        st.append((k, i, v))
    st.sort(key=lambda x: (-x[2], x[1]))
    return [STAT_ENSEIGNE[k] for k, _, _ in st]


def valeur_max(rang_enseigne, niveau):
    """Plus haute valeur de chaque enseigne au niveau donne (0 = pas encore dans le deck). §2"""
    arrivee = ARRIVEE[rang_enseigne]
    if niveau < arrivee:
        return 0
    if arrivee >= 17:
        return 10                            # 5e et 6e enseignes arrivent completes
    return min(10, 7 + (niveau - arrivee))   # 2-7 a l'arrivee, +1 valeur par niveau jusqu'a 10


def _quinte(valeurs):
    """plus haute serie de 5 valeurs consecutives dans un ensemble (0 si aucune)"""
    v = sorted(valeurs)
    run, haut = 1, 0
    for i in range(1, len(v)):
        run = run + 1 if v[i] == v[i - 1] + 1 else 1
        if run >= 5:
            haut = v[i]
    return haut


class LaDonne:
    def __init__(self, graine=None):
        self.rand = rng(int(time.time() * 1000) if graine is None else graine)

    def melanger(self, cartes):
        p = list(cartes)
        for i in range(len(p) - 1, 0, -1):
            j = int(self.rand() * (i + 1))
            p[i], p[j] = p[j], p[i]
        return p

    def creer_deck(self, niveau=1, ordre=ENSEIGNES, proprio='x', totem=None):
        """§2 : deck d'un personnage. ordre = enseignes de la majeure a la 6e. totem = {nom, type, sfx}"""
        try:
            n = max(1, min(20, int(niveau)))
        except (TypeError, ValueError):
            n = 1
        o = []
        for e in ordre:
            if e in ENSEIGNES and e not in o:
                o.append(e)
        for e in ENSEIGNES:
            if e not in o:
                o.append(e)
        deck = []
        for i, ens in enumerate(o):
            for v in range(2, valeur_max(i, n) + 1):
                deck.append({'id': proprio + ':' + ens[:3] + str(v), 'valeur': v, 'enseigne': ens})
        if totem:
            deck.append({'id': proprio + ':totem', 'valeur': 0, 'enseigne': 'Totem', 'totem': True,
                         'nom': totem.get('nom'), 'type': totem.get('type'), 'sfx': totem.get('sfx')})
        return self.melanger(deck)

    def piocher(self, p):
        """p = {'pioche', 'defausse'}"""
        if not p['pioche']:
            p['pioche'] = self.melanger(p['defausse'])
            p['defausse'] = []
        return p['pioche'].pop() if p['pioche'] else None

    def evaluer(self, cartes):
        """§4 : meilleure main contenue dans la donne (jusqu'a 6 cartes). Le Totem ne compte pas."""
        tout = list(cartes or [])[:MAX_PROPRES + MAX_SOUTIEN]
        std = [c for c in tout if not c.get('totem') and isinstance(c.get('valeur'), int) and c['valeur'] >= 2]
        totems = [c for c in tout if c.get('totem')]
        base = {'rang': 0, 'nom': RANGS[0], 'paire': 0, 'contientDeux': False, 'deuxACru': False, 'totems': totems,
                'enseigne3': False, 'qf610': False}
        if not std:
            return base
        cnt, par_ens = {}, {}
        for c in std:
            cnt[c['valeur']] = cnt.get(c['valeur'], 0) + 1
            par_ens.setdefault(c['enseigne'], set()).add(c['valeur'])
        vals = sorted(cnt)
        occ = sorted(cnt.values(), reverse=True)
        nb_paires = len([x for x in occ if x >= 2])
        qf_haut = max([0] + [_quinte(s) for e, s in par_ens.items() if e != 'Terrain'])
        rang = 1
        if qf_haut:
            rang = 8
        elif occ[0] >= 4:
            rang = 7
        elif occ[0] >= 3 and nb_paires >= 2:
            rang = 6   # brelan + paire (ou deux brelans)
        elif _quinte(vals):
            rang = 5
        elif occ[0] >= 3:
            rang = 4
        elif nb_paires >= 2:
            rang = 3
        elif nb_paires == 1:
            rang = 2
        paires = [v for v in vals if cnt[v] >= 2]
        contient_deux = any(c['valeur'] == 2 for c in std)
        return {'rang': rang, 'nom': RANGS[rang], 'paire': paires[-1] if paires else 0, 'contientDeux': contient_deux,
                'deuxACru': contient_deux and rang == 1, 'totems': totems, 'qf610': qf_haut == 10,
                'enseigne3': any(e != 'Terrain' and len([c for c in std if c['enseigne'] == e]) >= 3 for e in par_ens)}

    def tirer_atout(self):
        """§5 : le Fou (0) n'existe pas mecaniquement, l'Atout va de 1 a 21"""
        return 1 + int(self.rand() * 21)

    def palier(self, atout):
        for p in PALIERS:
            if atout <= p['max']:
                return p
        return PALIERS[-1]

    def resoudre(self, propres, soutien=None, atout=None, sr=2, bonus_arme=0):
        """§3 + §5 + §6 : resout une donne. propres = 1 a 3 cartes du joueur ; soutien = 0 a 3 cartes posees par d'autres."""
        soutien = [] if soutien is None else soutien
        if not isinstance(propres, list) or len(propres) < 1 or len(propres) > MAX_PROPRES:
            raise ValueError('1 a %d cartes de sa main' % MAX_PROPRES)
        if not isinstance(soutien, list) or len(soutien) > MAX_SOUTIEN:
            raise ValueError('au plus %d cartes de soutien' % MAX_SOUTIEN)
        if not isinstance(atout, int) or atout < 1 or atout > 21:
            raise ValueError('Atout 1 a 21')
        e = self.evaluer(propres + soutien)
        p = self.palier(atout)
        regulateur = any(t.get('type') == 'REGULATOR' for t in e['totems'])
        ok, regule = False, False
        if e['deuxACru'] and not regulateur:
            degre = 'fiasco'
        else:
            regule = e['deuxACru'] and regulateur
            if p['rang'] == 8:
                ok = e['qf610']
            else:
                ok = e['rang'] >= p['rang'] and not (p['rang'] == 2 and e['rang'] == 2 and e['paire'] < sr)
            degre = (('triomphe' if e['rang'] >= 8 else 'critique' if e['rang'] >= 6 else 'majeur' if e['rang'] >= 3 else 'net') if ok
                     else ('partiel' if e['rang'] <= 1 else 'echec'))
        degats = e['rang'] + bonus_arme if ok else (1 if degre == 'partiel' else 0)
        return {'degre': degre, 'succes': ok, 'main': e['nom'], 'rang': e['rang'], 'palier': p['nom'], 'requis': p['req'],
                'atout': atout, 'sr': sr, 'degats': degats, 'rejet': rejet_de(e), 'regule': regule,
                'bonusEnseigne': e['enseigne3'], 'totems': [t.get('nom') for t in e['totems']]}

    def combat(self, cartes_a, cartes_d, bonus_arme=0):
        """Duel oppose (PNJ avec une main) : meme lecture que la donne."""
        a, d = self.evaluer(cartes_a), self.evaluer(cartes_d)
        rejet = rejet_de(a) + rejet_de(d)
        vainqueur, degats = None, 0
        if a['deuxACru'] and d['deuxACru']:
            vainqueur = None
        elif a['deuxACru']:
            vainqueur, degats = 'defenseur', d['rang']
        elif d['deuxACru']:
            vainqueur, degats = 'attaquant', a['rang'] + bonus_arme
        elif a['rang'] > d['rang']:
            vainqueur, degats = 'attaquant', a['rang'] + bonus_arme
        elif d['rang'] > a['rang']:
            vainqueur = 'defenseur'
        else:
            vainqueur, degats = 'attaquant', max(1, (a['rang'] + bonus_arme) // 2)
        return {'vainqueur': vainqueur, 'degats': degats, 'mainA': a['nom'], 'mainD': d['nom'],
                'fiascoA': a['deuxACru'], 'fiascoD': d['deuxACru'], 'rejet': rejet}


# §3 : deck terrain commun du MJ (repris de la v6.5 et du deck a imprimer). valeur 4-10, sans enseigne de joueur.
TERRAIN = [
    {'cle': 'position', 'nom': 'Position avantageuse', 'valeur': 9, 'duree': 'permanente', 'portee': 'ciblee'},
    {'cle': 'couverture', 'nom': 'Couverture', 'valeur': 8, 'duree': 'permanente', 'portee': 'zone'},
    {'cle': 'fetiche', 'nom': 'Fetiche de fortune', 'valeur': 7, 'duree': 'ephemere', 'portee': 'ciblee'},
    {'cle': 'instable', 'nom': 'Terrain instable', 'valeur': 5, 'duree': 'ephemere', 'portee': 'zone'},
    {'cle': 'relais', 'nom': "Relais d'allie", 'valeur': 6, 'duree': 'ephemere', 'portee': 'ciblee'},
    {'cle': 'camp', 'nom': 'Camp retranche', 'valeur': 10, 'duree': 'permanente', 'portee': 'ciblee'},
    {'cle': 'marque', 'nom': 'Marque du plan', 'valeur': 4, 'duree': 'ephemere', 'portee': 'zone'},
    {'cle': 'barricade', 'nom': 'Barricade', 'valeur': 8, 'duree': 'permanente', 'portee': 'zone'},
]
