# -*- coding: utf-8 -*-
"""Tests sans Unreal : python -m gsm.tests  (joue des parties completes automatiquement)."""
import random, tempfile, sys
from . import moteur as M, donnees as D
from .ladonne import LaDonne

def avancer(m, sec, dt=0.05):
    for _ in range(int(sec / dt)):
        m.tick(dt)

def choisir(m, mots=('Attaquer', 'Continuer', 'Descendre', 'Combattre', 'Fouiller', 'Ressortir')):
    for i, (l, f) in enumerate(m.MENU):
        if any(l.startswith(x) for x in mots):
            m.entree('mj', {'t': 'pick', 'i': i, 'title': m.MENUTITLE}); m.tick(0.01); return l
    if m.MENU and m.mode in ('battle',):
        m.entree('mj', {'t': 'pick', 'i': 0, 'title': m.MENUTITLE}); m.tick(0.01); return m.MENU and m.MENU[0][0]
    return None

def jouer_donne(m):
    """Joueur automatique de La Donne : 1 a 3 cartes, parfois un soutien, puis abattre."""
    titre = m.MENUTITLE
    labels = [l for l, _ in m.MENU]
    D_ = m.DONNE
    if D_['phase'] == 'propres' and len(D_['propres']) < random.randint(1, 3):
        libres = [i for i, l in enumerate(labels) if l.startswith('[ ] ')]
        if libres:
            m.entree('mj', {'t': 'pick', 'i': random.choice(libres), 'title': titre}); m.tick(0.01); return
    if D_['phase'] == 'propres' and random.random() < .5 and 'Soutien des alliés' in labels:
        m.entree('mj', {'t': 'pick', 'i': labels.index('Soutien des alliés'), 'title': titre}); m.tick(0.01)
        titre = m.MENUTITLE; labels = [l for l, _ in m.MENU]
        libres = [i for i, l in enumerate(labels) if l.startswith('[ ] ')]
        if libres:
            m.entree('mj', {'t': 'pick', 'i': random.choice(libres), 'title': titre}); m.tick(0.01)
            titre = m.MENUTITLE; labels = [l for l, _ in m.MENU]
    m.entree('mj', {'t': 'pick', 'i': labels.index('Abattre les cartes'), 'title': titre}); m.tick(0.01)

def combat_auto(m, limite=4000):
    n = 0
    while m.mode == 'battle' and n < limite:
        n += 1
        if m.MENU:
            titre = m.MENUTITLE
            if m.DONNE:
                jouer_donne(m)
            elif titre == 'Déplacement':
                m.entree('mj', {'t': 'pick', 'i': 0, 'title': titre})
            elif titre.startswith('Tour de') and m.B and m.B.get('grid'):
                c = m.B['cur']
                if any(m.gd(c, e) <= 1 for e in m.B['en'] if e['hp'] > 0):
                    m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Attaquer'), 'title': titre})
                else:
                    m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Attendre'), 'title': titre})
            else:
                choisir(m)
        avancer(m, 0.6)
    return n < limite

def test_ladonne():
    from . import tests_ladonne  # noqa: F401  (toutes les regles de REGLES.md)
    print('La Donne : OK')

def test_partie(regime, grille=False, ld=False, graine=1):
    random.seed(graine)
    m = M.Moteur(tempfile.mkdtemp())
    m.REGSEL = regime
    m.LD['on'] = ld
    # partie rapide
    i = [l for l, _ in m.MENU].index('Partie rapide (groupe par défaut)')
    m.entree('mj', {'t': 'pick', 'i': i, 'title': m.MENUTITLE}); m.tick(0.01)
    assert m.mode == 'map' and len(m.G['party']) == 6
    # deux telephones
    m.entree('pad', {'t': 'join', 'id': 'A', 'n': 1}); m.entree('pad', {'t': 'join', 'id': 'B', 'n': 2}); m.tick(0.01)
    assert m.PADS['A']['u'] == 0 and m.PADS['B']['u'] == 1
    v = m.vue_pad('A'); assert v['unit']['n'] == m.G['party'][0]['name']
    # mini-jeux envoyes aux telephones (Recolte a tous, Timing au heros 1)
    m.entree('mj', {'t': 'gm', 'a': 'mini_recolte'}); m.tick(0.01)
    assert set(m.MINIJEUX) == {0, 1} and m.vue_pad('A')['minijeu']['jeu'] == 'recolte'
    k = m.vue_pad('A')['minijeu']['id']
    m.entree('pad', {'t': 'minijeu', 'id': 'A', 'k': 'faux', 'r': {'ok': True}}); m.tick(0.01)
    assert 0 in m.MINIJEUX, 'un mauvais identifiant ne doit rien valider'
    m.entree('pad', {'t': 'minijeu', 'id': 'A', 'k': k, 'r': {'ok': True, 'score': 150, 'palier': 9}}); m.tick(0.01)
    assert 0 not in m.MINIJEUX and m.MJ_RESULTATS[-1]['palier'] == 3 and m.vue_mj()['mini_res']
    m.entree('mj', {'t': 'gm', 'a': 'mini_timing', 'u': 1}); m.tick(0.01)
    assert m.vue_pad('B')['minijeu']['jeu'] == 'timing'
    m.entree('mj', {'t': 'gm', 'a': 'mini_stop'}); m.tick(0.01)
    assert not m.MINIJEUX and m.vue_pad('B')['minijeu'] is None
    # combat force par le MJ
    m.entree('mj', {'t': 'gm', 'a': 'grille' if grille else 'tpt'}); m.tick(0.01)
    assert m.mode == 'battle'
    assert combat_auto(m), 'combat bloque'
    while m.mode == 'result':
        choisir(m); avancer(m, 0.1)
    if m.mode == 'scene' and m.MENUTITLE.startswith('Un nouveau'):
        m.MENU[0][1](); m.MENU[0][1](); m.MENU[0][1](); avancer(m, 0.1)
    # marcher jusqu'au village avec le joystick du telephone A
    m.entree('mj', {'t': 'gm', 'a': 'familier'}); m.tick(0.01)
    G = m.G
    G['party'][0]['px'], G['party'][0]['py'] = D.VX + 2.5, D.VY + .5
    m.G['x'], m.G['y'] = D.VX + 2, D.VY
    for _ in range(80):
        m.entree('pad', {'t': 'move', 'id': 'A', 'dx': -1, 'dy': 0}); m.tick(0.05)
        if m.mode != 'map': break
    if m.mode == 'battle':
        assert combat_auto(m)
        while m.mode == 'result': choisir(m); avancer(m, 0.1)
    if m.mode == 'map':
        m.enter_town()
    assert m.mode == 'town', m.mode
    labels = [l for l, _ in m.MENU]
    for nom in ('Auberge', 'Boutique', 'Forge', 'Chaudron'):
        assert any(l.startswith(nom) for l in labels), labels
    G['gold'] = 500; G['ing'] = {'sauge': 2, 'menthe': 1, 'eclat': 1}
    m.chaudron(); m.chaudron_pick(None)
    m.MENU[[l for l, _ in m.MENU].index([l for l, _ in m.MENU if 'Sauge' in l][0])][1]()
    m.MENU[[l for l, _ in m.MENU].index([l for l, _ in m.MENU if 'Menthe' in l][0])][1]()
    assert G['inv'].get('elixir', 0) >= 1, G['inv']
    m.town_menu(); m.MENU[0][1]()  # auberge
    assert all(c['hp'] == c['mhp'] for c in G['party'])
    m.forge(); m.MENU[0][1](); assert G['party'][0]['wa'] == 1
    m.consignes(m.town_menu); m.MENU[0][1](); m.MENU[1][1]()  # compagnon 1 -> offensif
    # Gouffre des Racines complet
    m.to_map(); m.enter_gouffre()
    salles = 0
    for _ in range(40):
        if m.mode == 'battle':
            assert combat_auto(m); salles += 1
        elif m.mode in ('scene', 'result'):
            if m.MENUTITLE == 'Étage 1 terminé': break
            if not choisir(m): m.MENU[0][1]()
        elif m.mode in ('map', 'town', 'title'):
            break
        avancer(m, 0.2)
    m.save()
    return m, salles

if __name__ == '__main__':
    test_ladonne()
    ok = 0
    for regime in ('ko', 'adulte', 'cauchemar'):
        for grille in (False, True):
            for ld in (False, True):
                for g in range(3):
                    m, salles = test_partie(regime, grille, ld, g)
                    ok += 1
                    print('%-9s grille=%-5s donne=%-5s graine=%d -> mode=%-6s gouffre:%s salles=%d heros=%d or=%d' % (regime, grille, ld, g, m.mode, m.MENUTITLE or '-', salles, len(m.G['party']) if m.G else 0, m.G['gold'] if m.G else 0))
    print('PARTIES JOUEES SANS ERREUR :', ok)

def test_defaites():
    for regime in ('ko', 'adulte', 'cauchemar'):
        random.seed(7)
        m = M.Moteur(tempfile.mkdtemp()); m.REGSEL = regime
        m.new_game(); m.begin()
        m.start_battle(False, {'list': [{'name': 'Dragon', 'g': 'D', 'hp': 9999, 'atk': 400, 'def': 50, 'spd': 30, 'xp': 1, 'gold': 1}]})
        for c in m.G['party']: c['assist'] = True
        assert combat_auto(m)
        etat = m.mode
        ombres = [c['name'] for c in (m.G or {}).get('party', []) if c.get('ombre')]
        if m.MENU: m.MENU[0][1](); avancer(m, 0.2)
        print('defaite %-9s -> %s puis %s | ombres=%s vacants=%s' % (regime, etat, m.mode + ':' + (m.MENUTITLE or ''), ombres, (m.G or {}).get('vacant')))

def test_party(graine=1):
    """Mode Party : chaque plateau d'ile se joue jusqu'au bout (cartes tirees depuis les telephones, epreuves, quetes)."""
    from . import party as PA
    from .plateaux import PLATEAUX
    for pl in PLATEAUX:
        random.seed(graine)
        m = M.Moteur(tempfile.mkdtemp())
        m.entree('pad', {'t': 'join', 'id': 'A', 'n': 1}); m.entree('pad', {'t': 'join', 'id': 'B', 'n': 2}); m.tick(0.01)
        m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Donjon en 5 cases (jeu de plateau, Proposé)'), 'title': m.MENUTITLE}); m.tick(0.01)
        m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('%s (île %d)' % (pl['theme'], pl['repere'])), 'title': m.MENUTITLE}); m.tick(0.01)
        P = m.PARTY
        assert m.mode == 'party' and P.P['id'] == pl['id'] and [j['i'] for j in P.j] == [0, 1]
        assert len(P.chemin) == 20 and [c['type'] for c in P.chemin].count('etape') == 5
        m.entree('pad', {'t': 'tirer', 'id': 'B'}); m.tick(0.01)
        assert P.phase == 'tirer', 'pas de tirage hors de son tour'
        n = 0
        while P.phase != 'fin' and n < 20000:
            n += 1
            for k in m.PADS:
                m.PADS[k]['vu'] = m.horloge
            if P.phase == 'tirer':
                m.entree('pad', {'t': 'tirer', 'id': [k for k, p in m.PADS.items() if p['u'] == P.joueur()['i']][0]})
            elif P.phase == 'defi':
                for k, p in m.PADS.items():
                    e = m.MINIJEUX.get(p['u'])
                    if e:
                        m.entree('pad', {'t': 'minijeu', 'id': k, 'k': e['id'], 'r': {'ok': True, 'score': 50, 'palier': random.randint(0, 3)}})
            m.tick(0.05)
        assert P.phase == 'fin' and P.etape_faite == 5 and P.pos == 19 and m.MENUTITLE == 'Fin du plateau', (pl['id'], P.phase, P.pos)
        v = m.vue_pad('A')['donjon5']; assert v['cases'][19]['vu']
        print('plateau %-14s OK : %d Loot, %d Destin, quetes %d/%d, Rejet %d' % (pl['id'], len(P.butin), len(P.destins), len(P.finies), len(pl['secondaires']), m.G.get('rejet', 0)))
    assert PA.lire({'pile': 'defi', 'c': 'trefle', 'v': 9}) == 'Défi 9 de trèfle : agilité, DD 18'

def test_beta_solo():
    """Beta solo : chaque joueur prend son heros (fiches du Drive, niveau 1) ; les autres et les compagnons jouent seuls."""
    for k, d in enumerate(D.PERSOS_JOUEURS):
        for ld in (False, True):
            random.seed(k)
            m = M.Moteur(tempfile.mkdtemp()); m.LD['on'] = ld
            m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Bêta solo : mes joueurs'), 'title': m.MENUTITLE}); m.tick(0.01)
            m.entree('mj', {'t': 'pick', 'i': k, 'title': m.MENUTITLE}); m.tick(0.01)
            P = m.G['party']
            assert m.mode == 'map' and len(P) == 6 and P[0]['name'] == d['n'] and not P[0].get('assist') and all(u.get('assist') for u in P[1:])
            assert all(u['lv'] == 1 for u in P) and D.caracs(P[0]) == d['caracs']
            m.entree('pad', {'t': 'join', 'id': 'A', 'n': 1}); m.tick(0.01)
            assert m.PADS['A']['u'] == 0
            m.entree('mj', {'t': 'gm', 'a': 'tpt'}); m.tick(0.01)
            assert combat_auto(m), 'combat bloque'
            print('beta solo %-7s donne=%-5s -> %s' % (d['n'], ld, m.mode))

def test_beta_hoods():
    """Beta 2.1 solo : chaque Hood peut etre pris au telephone ; niveau 1 dans chacune de ses classes."""
    for k, d in enumerate(D.HOODS):
        for ld in (False, True):
            random.seed(k)
            m = M.Moteur(tempfile.mkdtemp()); m.LD['on'] = ld
            m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Bêta 2.1 solo : Robyn & the Hoods'), 'title': m.MENUTITLE}); m.tick(0.01)
            m.entree('mj', {'t': 'pick', 'i': k, 'title': m.MENUTITLE}); m.tick(0.01)
            P = m.G['party']
            assert m.mode == 'map' and len(P) == 6 and P[0]['name'] == d['n'] and not P[0].get('assist') and all(u.get('assist') for u in P[1:])
            assert all(set(u['niveaux'].values()) == {1} and len(u['niveaux']) == 3 for u in P)
            m.entree('pad', {'t': 'join', 'id': 'A', 'n': 1}); m.tick(0.01)
            assert m.PADS['A']['u'] == 0
            m.entree('mj', {'t': 'gm', 'a': 'tpt'}); m.tick(0.01)
            assert combat_auto(m), 'combat bloque'
            print('beta 2.1 %-14s donne=%-5s -> %s' % (d['n'], ld, m.mode))

def test_cour():
    """Generateur de la Cour : 6 enseignes, figure = rang, combats jouables dans chaque zone."""
    from gsm import cour as COUR
    vu, figures = set(), set()
    for z in range(4):
        for k in range(40):
            random.seed(100 * z + k)
            en = COUR.rencontre(z)
            assert 1 <= len(en) <= 3 and len({e['enseigne'] for e in en}) == 1
            vu |= {e['enseigne'] for e in en}
            figures |= {e['figure'] for e in en if e.get('figure')}
    assert vu <= set(COUR.HOSTILES) and 'Deniers' not in vu and len(vu) >= 4, vu
    assert COUR.rang(0.25) == 'Valet' and COUR.rang(2) == 'Cavalier' and COUR.rang(5) == 'Dame' and COUR.rang(9) == 'Roi' and COUR.rang(17) == 'As'
    for ld in (False, True):
        random.seed(7)
        m = M.Moteur(tempfile.mkdtemp()); m.LD['on'] = ld; m.RENC = 'cour'
        m.new_game(); m.begin()
        m.entree('mj', {'t': 'gm', 'a': 'tpt'}); m.tick(0.01)
        assert all(e.get('srd') for e in m.B['en'])
        assert combat_auto(m), 'combat bloque'
    print('cour : enseignes %s, figures vues %s' % (sorted(vu), sorted(figures)))

def test_donjon():
    """Donjon genere : 5 salles de Johnn Four, combats de la Cour, defi, destin, loot, retour au village."""
    for k in range(12):
        random.seed(k)
        m = M.Moteur(tempfile.mkdtemp()); m.LD['on'] = bool(k % 2)
        m.new_game(); m.begin(); m.enter_town(); m.tick(0.01)
        m.entree('mj', {'t': 'pick', 'i': [l for l, _ in m.MENU].index('Donjon de la Marcherêve (généré, Proposé)'), 'title': m.MENUTITLE}); m.tick(0.01)
        n = 0
        while n < 60:
            n += 1
            if m.mode == 'battle':
                assert combat_auto(m), 'combat bloque'
                m.tick(0.01)
                continue
            if not m.MENU:
                m.tick(0.01); continue
            if m.mode == 'result':
                choisir(m); m.tick(0.1); continue
            if m.MENUTITLE == 'Donjon terminé' or m.mode != 'scene':
                break
            m.entree('mj', {'t': 'pick', 'i': 0, 'title': m.MENUTITLE}); m.tick(0.01)
        assert m.DJ and (m.DJ.etape >= 5 or m.mode != 'scene'), (m.DJ.etape, m.mode, m.MENUTITLE)
        print('donjon %2d : etape %d, mode %s, rejet %d, or %d' % (k, m.DJ.etape, m.mode, m.G.get('rejet', 0), m.G['gold']))

test_party()
test_beta_solo()
test_beta_hoods()
test_cour()
test_donjon()
test_defaites()
