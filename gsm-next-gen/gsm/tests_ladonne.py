# -*- coding: utf-8 -*-
"""Tests du moteur La Donne v11 : une ligne = une regle de REGLES.md (le § est indique).
Traduction de dreamwalkers/test.js (partie moteur). Lancer : python -m gsm.tests_ladonne"""
import random
from . import ladonne as E

e = E.LaDonne(42)
_n = [0]


def C(v, ens='Epees'):
    _n[0] += 1
    return {'id': '%s%s%d' % (v, ens, _n[0]), 'valeur': v, 'enseigne': ens}


def T(type_='REGULATOR'):
    return {'id': 'tot', 'valeur': 0, 'enseigne': 'Totem', 'totem': True, 'nom': 'Trixelle', 'type': type_}


def rang(cs):
    return e.evaluer(cs)['nom']


def ok(propres, soutien, atout, sr=2):
    return e.resoudre(propres, soutien, atout=atout, sr=sr)


def leve(f, mot):
    try:
        f()
    except ValueError as x:
        assert mot in str(x), x
        return
    raise AssertionError('devait refuser : ' + mot)


# §1 : 6 enseignes, ordre par stats (egalites : FOR DEX CON INT SAG CHA)
assert len(E.ENSEIGNES) == 6
assert E.ordre_enseignes({'FOR': 10, 'DEX': 16, 'CON': 12, 'INT': 10, 'SAG': 14, 'CHA': 12})[:4] == ['Batons', 'Parchemins', 'Boucliers', 'Coupes']

# §2 : progression du deck
taille = lambda n: len(e.creer_deck(n, E.ENSEIGNES))
assert taille(1) == 12, 'niv 1 : 2 enseignes de 2 a 7'
assert taille(4) == 18, 'niv 4 : 2 enseignes de 2 a 10'
assert taille(5) == 24, 'niv 5 : 3e enseigne de 2 a 7'
assert taille(8) == 27
assert taille(10) == 27, 'niv 9-10 : rien de plus (pas de figures)'
assert taille(11) == 33, 'niv 11 : 4e enseigne'
assert taille(17) == 45, 'niv 17 : 5e enseigne complete'
assert taille(20) == 54, 'niv 20 : deck integral'
assert all(2 <= c['valeur'] <= 10 for c in e.creer_deck(20)), 'jamais de figure dans un deck joueur (§8)'
deck1 = e.creer_deck(1, ['Coupes', 'Deniers'], 'milo', {'nom': 'Mitch', 'type': 'BUFFER_DECK'})
assert len(deck1) == 13, 'deck + Totem'
assert sorted(set(c['enseigne'] for c in deck1 if not c.get('totem'))) == ['Coupes', 'Deniers']
assert [c['id'] for c in E.LaDonne(7).creer_deck(5)] == [c['id'] for c in E.LaDonne(7).creer_deck(5)], 'deterministe'

# §4 : mains jusqu'a 6 cartes, classees par probabilite
assert rang([C(5), C(5, 'Coupes')]) == 'Paire'
assert rang([C(5), C(5, 'Coupes'), C(8), C(8, 'Coupes')]) == 'Double paire'
assert rang([C(5), C(5, 'Coupes'), C(5, 'Deniers')]) == 'Brelan'
assert rang([C(3), C(4, 'Coupes'), C(5), C(6, 'Deniers'), C(7)]) == 'Quinte'
assert rang([C(3), C(4, 'Coupes'), C(5), C(6, 'Deniers'), C(7), C(9)]) == 'Quinte', 'quinte dans 6 cartes'
assert rang([C(5), C(5, 'Coupes'), C(5, 'Deniers'), C(8), C(8, 'Coupes')]) == 'Full'
assert rang([C(5), C(5, 'Coupes'), C(5, 'Deniers'), C(8), C(8, 'Coupes'), C(8, 'Deniers')]) == 'Full', 'deux brelans = Full'
assert rang([C(5), C(5, 'Coupes'), C(5, 'Deniers'), C(5, 'Batons')]) == 'Carre'
assert rang([C(3), C(4), C(5), C(6), C(7)]) == 'Quinte flush'
assert rang([C(3), C(4), C(5)]) == 'Hauteur seule', 'pas de quinte a 3 cartes'
assert rang([C(9), C(9, 'Coupes'), T()]) == 'Paire', 'le Totem ne compte pas'
assert E.RANGS[7] == 'Carre' and E.RANGS[6] == 'Full', 'Carre plus fort que Full (plus rare)'
assert e.evaluer([C(2, 'Coupes'), C(4, 'Coupes'), C(6, 'Coupes')])['enseigne3'], 'bonus 3 cartes meme enseigne'

# §3 : 3 + 3
leve(lambda: ok([C(2), C(3), C(4), C(5)], [], 3, 2), '1 a 3')
leve(lambda: ok([], [C(5)], 3, 2), '1 a 3')
leve(lambda: ok([C(5)], [C(5), C(6), C(7), C(8)], 3, 2), 'au plus 3')
terr = {'id': 'camp', 'valeur': 10, 'enseigne': 'Terrain', 'terrain': True}
assert ok([C(10), C(4), C(5, 'Coupes')], [terr], 3, 6)['succes'], 'une carte terrain complete la paire'
assert e.evaluer([C(6, 'Terrain'), C(7, 'Terrain'), C(8, 'Terrain'), C(9, 'Terrain'), C(10, 'Terrain')])['nom'] == 'Quinte', 'le terrain ne fait pas de quinte flush'

# §5 : 6 paliers + SR
assert [p['max'] for p in E.PALIERS] == [4, 8, 12, 16, 20, 21]
assert not ok([C(4), C(4, 'Coupes')], [], 2, 6)['succes'], 'paire < SR echoue au palier facile'
assert ok([C(7), C(7, 'Coupes')], [], 2, 6)['succes'], 'paire >= SR passe'
assert not ok([C(9), C(9, 'Coupes')], [], 6)['succes'], 'normale : il faut une double paire'
assert ok([C(5), C(5, 'Coupes'), C(8)], [C(8, 'Deniers')], 6)['succes'], 'double paire grace au soutien'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [], 10)['succes'], 'complexe : brelan'
assert not ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [], 14)['succes'], 'difficile : un brelan ne suffit plus'
assert ok([C(3), C(4, 'Coupes'), C(5)], [C(6, 'Deniers'), C(7)], 14)['succes'], 'difficile : quinte'
assert not ok([C(3), C(4, 'Coupes'), C(5)], [C(6, 'Deniers'), C(7)], 18)['succes'], 'heroique : une quinte ne suffit pas'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [C(8), C(8, 'Coupes')], 18)['succes'], 'heroique : full'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [C(5, 'Batons')], 18)['succes'], 'un carre passe le palier heroique'
assert not ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [C(5, 'Batons')], 21)['succes'], 'impossible : le carre echoue'
assert not ok([C(3), C(4), C(5)], [C(6), C(7)], 21)['succes'], 'impossible : il faut 6-10'
qf = ok([C(6), C(7), C(8)], [C(9), C(10)], 21)
assert qf['succes'] and qf['degre'] == 'triomphe', 'impossible : quinte flush 6-10 = triomphe'
assert all(1 <= e.tirer_atout() <= 21 for _ in range(500)), 'le Fou (0) ne sort jamais'

# Degres et degats
assert ok([C(7), C(7, 'Coupes')], [], 2, 2)['degre'] == 'net'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [], 10)['degre'] == 'majeur'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [C(8), C(8, 'Coupes')], 18)['degre'] == 'critique'
assert ok([C(3), C(5, 'Coupes'), C(9)], [], 3)['degre'] == 'partiel'
assert ok([C(9), C(9, 'Coupes')], [], 6)['degre'] == 'echec'
assert e.resoudre([C(7), C(7, 'Coupes')], [], atout=2, sr=2, bonus_arme=2)['degats'] == 4, 'degats = rang + arme'

# §6 : 2 maudit, Rejet, Trixelle
f = ok([C(2), C(9, 'Coupes')], [], 3, 2)
assert f['degre'] == 'fiasco' and f['rejet'] == 1, '2 a cru = fiasco + 1 Rejet'
assert ok([C(9), C(4, 'Coupes')], [C(2, 'Deniers')], 3, 2)['degre'] == 'fiasco', 'un 2 de soutien compte pareil'
p2 = ok([C(2), C(2, 'Coupes')], [], 3, 2)
assert p2['succes'] and p2['rejet'] == 1, 'paire de 2 : pas de fiasco mais +1 Rejet'
reg = ok([C(2), C(9, 'Coupes'), T('REGULATOR')], [], 3, 2)
assert reg['degre'] != 'fiasco' and reg['regule'] and reg['rejet'] == 1, 'Trixelle annule le fiasco, pas le Rejet'
assert ok([C(2), C(9, 'Coupes'), T('EGO_DRAIN')], [], 3, 2)['degre'] == 'fiasco', "un autre Totem n'annule rien"
# §6 (Samir, 07/12/2026) : Carre et Quinte font baisser le Rejet
assert ok([C(4), C(5, 'Coupes'), C(6, 'Deniers')], [C(7), C(8, 'Coupes')], 14)['rejet'] == -1, 'Quinte : -1 Rejet'
assert ok([C(7), C(7, 'Coupes'), C(7, 'Deniers')], [C(7, 'Batons')], 14)['rejet'] == -1, 'Carre : -1 Rejet'
assert ok([C(2), C(3, 'Coupes'), C(4, 'Deniers')], [C(5), C(6, 'Coupes')], 14)['rejet'] == 0, 'Quinte avec un 2 : les deux s annulent'
assert ok([C(5), C(5, 'Coupes'), C(5, 'Deniers')], [], 10)['rejet'] == 0, 'Brelan : Rejet inchange'

# Meme tirage que le moteur JavaScript (mulberry32, graine 42)
assert [c['id'] for c in E.LaDonne(42).creer_deck(5)][:6] == ['x:Epe8', 'x:Bat2', 'x:Bou4', 'x:Bat9', 'x:Epe4', 'x:Epe2']
print('moteur La Donne v11 (REGLES.md) : OK')
