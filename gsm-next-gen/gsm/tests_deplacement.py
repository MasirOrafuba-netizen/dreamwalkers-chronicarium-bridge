# -*- coding: utf-8 -*-
"""python -m gsm.tests_deplacement : verifie chaque tag sur une petite carte."""
from . import deplacement as DEP
CARTE = ["....~~....",
         "..ff~~....",
         "....~~.DD.",
         "....~~.DD.",
         "....##....",
         "....##...."]
case = lambda x, y: CARTE[y][x]
dans = lambda x, y: 0 <= x < 10 and 0 <= y < 6
vide = lambda x, y: None
def fin(t, mv=6, depart=(2, 0), occ=vide):
    tg = DEP.tags_unite({'tags': t})
    d, p = DEP.atteignables(depart, mv, tg, case, occ, dans)
    return set(DEP.finissables(d, tg, case, occ, depart)), d
f, _ = fin([]);            assert not any(x >= 6 for x, y in f), 'a pied : l eau bloque'
f, _ = fin(['vol']);       assert (6, 0) in f and (4, 4) in f, 'vol : eau et montagne'
f, d = fin(['nage']);      assert (6, 0) in f and d[(4, 0)] == 3, 'nage : 1 + 2 points pour entrer dans l eau'
f, _ = fin(['flotte']);    assert (4, 0) in f and (4, 4) not in f, 'flotte : eau oui, montagne non'
f, d = fin([]);            assert d.get((2, 1)) == 2, 'foret : 2 points (Lex Talionis)'
f, _ = fin(['mage']);      assert (3, 1) in f
f, _ = fin(['intangible'], 8); assert (6, 0) in f or (7, 1) in f, 'intangible : traverse l eau comme terrain difficile'
f, _ = fin(['intangible'], 8); assert (4, 4) not in f, 'intangible : jamais dans une falaise'
f, _ = fin(['saut:1'], 8, (6, 3)); assert (7, 3) not in f, 'saut 1 : colline de 2 interdite'
f, _ = fin(['saut:3'], 8, (6, 3)); assert (7, 3) in f, 'saut 3 : colline de 2 ok'
f, _ = fin(['grand'], 6, (0, 2)); assert all(x + 1 < 4 or x >= 6 for x, y in f), 'grand (2x2) : ne tient pas pres de l eau'
occ = lambda x, y: 'ennemi' if (x, y) == (3, 0) else None
f, d = fin([], 6, (2, 0), occ); assert (3, 0) not in d, 'on ne traverse pas un ennemi'
f, d = fin(['intangible'], 6, (2, 0), occ); assert (3, 0) in d and (3, 0) not in f, 'intangible traverse mais ne s arrete pas sur lui'
occa = lambda x, y: 'allie' if (x, y) == (3, 0) else None
f, _ = fin(['minuscule'], 6, (2, 0), occa); assert (3, 0) in f, 'minuscule partage la case d un allie'
assert DEP.bonus_hauteur(4, 0) == 1.3 and DEP.bonus_hauteur(0, 2) == 0.8
assert DEP.portee_distance(3, 4, 0) == 5 and DEP.portee_distance(1, 4, 0) == 1
assert DEP.efficacite('pierce', {'vol'}) == 1.5
print('Deplacement par tags : 17 verifications OK')


def test_bestiaire_srd():
    from . import bestiaire_srd as b
    t = b.table()
    assert t['ghost']['tags'] == ['moyen', 'flotte', 'intangible']
    assert 'aquatique' in t['hunter-shark']['tags']
    assert 'vol' in t['giant-eagle']['tags']
    assert b.tags_gsm('Loup')[0] == 'moyen'
    print('ok bestiaire SRD ->', len(t), 'fiches')


test_bestiaire_srd()
