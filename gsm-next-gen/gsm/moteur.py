# -*- coding: utf-8 -*-
"""Moteur du G.S.M. Next Gen V1 : portage fidele de gsm.html v2.5 (regles, chiffres et textes identiques).
Ce fichier ne depend PAS d'Unreal : il se teste seul (python -m gsm.tests).
Unreal ne fait que l'afficher en 3D (scene3d.py) ; les telephones et la regie passent par serveur.py."""
import json
import math
import os
import random
import time
import threading
from collections import deque

from . import donnees as D
from . import tactiques as TACT
from . import alchimie as ALC
from .party import Party
from .ladonne import LaDonne, ordre_enseignes, TERRAIN as LD_TERRAIN, NOM_ENSEIGNE as LD_NOMS, TAILLE_MAIN as LD_MAIN, MAX_PROPRES as LD_PROPRES, MAX_SOUTIEN as LD_SOUTIEN
from .profils import Profil, PROFILS
from . import deplacement as DEP

clamp = lambda v, a, b: max(a, min(b, v))
rnd = lambda a, b: a + int(random.random() * (b - a + 1))
vr = lambda: 0.9 + random.random() * 0.2
pick = lambda a: a[int(random.random() * len(a))]


def up(g):
    return int(math.floor(g)) + (1 if random.random() < g % 1 else 0)


def need(l):
    return 12 * l * l


atk_of = lambda s: s['atk'] + 2 * (s.get('wa') or 0)
def_of = lambda s: s['def'] + 2 * (s.get('wd') or 0)
ENS_STAT = {'Epees': 'atk', 'Batons': 'spd', 'Boucliers': 'def', 'Deniers': 'mag'}
# Skins de decks (planches du Drive de Samir, finalisees sur le modele de la planche couleur de Squall)
# Mini-jeux du v2.5 servis aux telephones (verdict LA-DONNE-SKINS-MINIJEUX : a garder tels quels)
MINIJEUX_TEL = {'recolte': 'Récolte', 'timing': 'Timing'}
MINIJEUX_PARAMS = {'recolte': {'objectif': 30, 'secondes': 15}, 'timing': {'manches': 3}}
SKINS_DECK = ['base', 'squall', 'kael', 'milo', 'trixelle', 'mitch']
SKINS_DOS = {'squall', 'kael'}
SKINS_DOS_ENSEIGNE = {'squall': ('Epees', 'Batons', 'Boucliers', 'Deniers')}
LD_DEGRES = {'net': 'net', 'majeur': 'majeur', 'critique': 'critique', 'triomphe': 'triomphal'}
MANA_REVEAL = 50
SPEED = 4.2
VW, VH = 15, 11


class Ordonnanceur:
    """Equivalent de ROT.Scheduler.Speed : le plus rapide rejoue plus souvent."""
    def __init__(self):
        self.l = []  # [temps, ordre, acteur]
        self.t = 0.0
        self.n = 0

    def add(self, a):
        self.n += 1
        self.l.append([self.t + 1.0 / max(0.1, a['u']['spd']), self.n, a])

    def remove(self, a):
        self.l = [x for x in self.l if x[2] is not a]

    def next(self):
        if not self.l:
            return None
        self.l.sort(key=lambda x: (x[0], x[1]))
        x = self.l[0]
        self.t = x[0]
        x[0] = self.t + 1.0 / max(0.1, x[2]['u']['spd'])
        self.n += 1
        x[1] = self.n
        return x[2]


class Moteur:
    def __init__(self, dossier_sauvegarde=None):
        self.dossier = dossier_sauvegarde or os.path.join(os.path.expanduser('~'), 'GSMNextGen')
        self.verrou = threading.RLock()
        self.entrees = deque()
        self.CL = {k: dict(v) for k, v in D.CL_BASE.items()}
        self.SK = D.SK
        self.G = None
        self.B = None
        self.mode = 'title'
        self.LOG = []
        self.MENU = []
        self.MENUTITLE = ''
        self.VIEW = 'mj'
        self.PADS = {}
        self.padVec = {}
        self.keys = set()
        self.keys_ts = 0.0
        self.minuteries = []
        self.horloge = 0.0
        self.evenements = []   # pour la scene 3D : degats, soins, ko, sorts...
        self.version = 0       # change a chaque modification visible
        self.REGSEL = self._lire_reglage('regime', 'ko')
        self.RENC = self._lire_reglage('rencontres', 'classiques')
        self.profil = Profil(self._lire_reglage('profil', 'soft16'))
        self.LD = {'on': bool(self._lire_reglage('ld', True)), 'eng': None, 'decks': {}, 'sr': 2, 'table': []}
        self.DONNE = None      # donne en cours (La Donne, §3)
        self.MINIJEUX = {}     # mini-jeux envoyes aux telephones : index du heros -> {'id', 'jeu', 'params'}
        self.MJ_RESULTATS = [] # derniers resultats renvoyes par les telephones
        self.MINIJEUX_TEL, self.MINIJEUX_PARAMS = MINIJEUX_TEL, MINIJEUX_PARAMS
        self.PARTY = None      # mode Party (facon Mario Party), voir party.py
        self.DJ = None         # donjon genere de la Marchereve, voir donjon.py
        self.saisie = None     # (titre, callback) quand le MJ doit taper un texte
        self.uid_n = 0
        self.net_url = ''
        self.PADG = {}
        self.regles_terrain = self._lire_reglage('terrain', 'v25')   # 'v25' = identique au v2.5 ; 'tags' = PROPOSE
        self.regles_hauteur = bool(self._lire_reglage('hauteur', False))
        self.title()

    # ---------- utilitaires ----------
    def _uid(self, u):
        if not u.get('uid'):
            self.uid_n += 1
            u['uid'] = 'u%d_%d' % (int(time.time()) % 100000, self.uid_n)
        return u['uid']

    def _fichier(self, nom):
        os.makedirs(self.dossier, exist_ok=True)
        return os.path.join(self.dossier, nom)

    def _lire_reglage(self, k, defaut):
        try:
            with open(self._fichier('reglages.json'), encoding='utf-8') as f:
                return json.load(f).get(k, defaut)
        except Exception:
            return defaut

    def _ecrire_reglage(self, k, v):
        try:
            try:
                with open(self._fichier('reglages.json'), encoding='utf-8') as f:
                    r = json.load(f)
            except Exception:
                r = {}
            r[k] = v
            with open(self._fichier('reglages.json'), 'w', encoding='utf-8') as f:
                json.dump(r, f, ensure_ascii=False)
        except Exception:
            pass

    def plus_tard(self, delai, fn):
        self.minuteries.append((self.horloge + delai, fn))

    def evt(self, **e):
        e['t'] = self.horloge
        self.n_evt = getattr(self, 'n_evt', 0) + 1
        e['n'] = self.n_evt      # numero d'ordre : plusieurs evenements peuvent partager la meme heure
        self.evenements.append(e)
        if len(self.evenements) > 200:
            del self.evenements[:100]

    def touche(self):
        self.version += 1

    def reg(self):
        return (self.G and self.G.get('regime')) or 'ko'

    # ---------- journal et menus ----------
    def say(self, t):
        self.LOG.append(t)
        if len(self.LOG) > 60:
            self.LOG.pop(0)
        self.touche()

    def clear_menu(self):
        self.MENU = []
        self.MENUTITLE = ''
        self.touche()

    def menu(self, items, title=''):
        self.MENU = items
        self.MENUTITLE = title or ''
        self.touche()

    def render(self):
        self.touche()

    def draw(self):
        self.touche()

    # ---------- sauvegarde ----------
    def save(self):
        try:
            with open(self._fichier('partie.json'), 'w', encoding='utf-8') as f:
                json.dump({'G': self.G, 'custom': self.G.get('custom', {})}, f, ensure_ascii=False)
            self.say('Partie sauvegardée.')
        except Exception:
            self.say('Sauvegarde impossible ici.')

    def load(self):
        try:
            with open(self._fichier('partie.json'), encoding='utf-8') as f:
                return json.load(f)['G']
        except Exception:
            return None

    # ---------- jauge Ordre / Chaos ----------
    def mana_seen(self):
        return bool(self.G) and (self.VIEW == 'mj' or abs(self.G['mana']) >= MANA_REVEAL)

    def mana_shift(self, d):
        a = self.G['mana']
        self.G['mana'] = clamp(a + d, -100, 100)
        was, now = abs(a) >= MANA_REVEAL, abs(self.G['mana']) >= MANA_REVEAL
        if not was and now:
            self.say('Le Tissage se resserre : la Mana raffinée domine.' if self.G['mana'] > 0 else 'Le Tissage se déchire : la Mana brute afflue.')
        elif was and not now:
            self.say('Le Tissage retrouve son équilibre.')

    def mana_from_spell(self, s):
        if s['k'] == 'mag':
            self.mana_shift(-s['mp'])
        elif s['k'] == 'heal':
            self.mana_shift(s['mp'])

    # ---------- unites ----------
    def mk(self, ident):
        c = self.CL[ident]
        b = c['b']
        u = {'id': ident, 'kind': c.get('kind', 'pj'), 'name': c['n'], 'g': c['g'], 'lv': 1, 'xp': 0, 'hp': b['hp'], 'mhp': b['hp'], 'mp': b['mp'], 'mmp': b['mp'],
             'atk': b['atk'], 'def': b['def'], 'mag': b['mag'], 'spd': b['spd'], 'wa': 0, 'wd': 0, 'px': 0.0, 'py': 0.0, 'classe_id': ident}
        self._uid(u)
        return u

    def default_assists(self):
        defs = [['nain', 'paladin', 'protecteur'], ['elfe', 'clerc', 'soutien'], ['gnome', 'magicien', 'offensif']]
        out = []
        for i, d in enumerate(defs):
            r = D.par_id(D.RACES, d[0])
            ident = 'a%x%d' % (int(time.time() * 1000), i)
            tpl, u = D.construire(r['id'], d[1], pick(r['noms']), ident)
            tpl['assist'] = True
            self.CL[ident] = tpl
            u['kind'] = 'assist'
            u['assist'] = True
            u['tact'] = d[2]
            u['custom'] = True
            self._uid(u)
            out.append(u)
        return out

    def new_game_joueurs(self, heros):
        """Beta solo : la partie avec les personnages des joueurs (fiches du Drive, niveau 1).
        Le heros choisi est joue au telephone ; les trois autres et les compagnons Trixelle et Mitch
        sont joues par le moteur selon des consignes (le MJ peut les reprendre a tout moment)."""
        party = []
        for d in D.PERSOS_JOUEURS + D.COMPAGNONS_JOUEURS:
            compagnon = d['id'] != heros
            ident = 'j_' + d['id']
            tpl, u = D.perso_joueur(d, ident, compagnon)
            tpl['assist'] = compagnon
            self.CL[ident] = tpl
            u['custom'] = True
            if compagnon:
                u['assist'] = True
                u['tact'] = d.get('tact') or ('offensif' if d['classe'] in ('occultiste', 'rodeur') else 'soutien' if d['classe'] in ('druide', 'barde') else 'equilibre')
            self._uid(u)
            party.append(u)
        party.sort(key=lambda u: bool(u.get('assist')))
        self.G = {'regime': self.REGSEL, 'party': party, 'gold': 30, 'inv': {'potion': 3, 'ether': 1}, 'x': D.VX, 'y': D.VY, 'steps': 0, 'mana': 0,
                  'custom': {}, 'skins': {d['n']: d['skin'] for d in D.PERSOS_JOUEURS + D.COMPAGNONS_JOUEURS if d.get('skin') and d['skin'] != 'base'}}
        for u in party:
            u['px'] = D.VX + .5
            u['py'] = D.VY + .5
            self.G['custom'][u['id']] = self.CL[u['id']]

    def new_game_hoods(self, heros):
        """Beta 2.1 solo : Robyn & the Hoods, les 6 bardes virtuels de Samir (niveau 1 dans chacune de leurs classes).
        Le bardes choisi est joue au telephone ; les cinq autres sont joues par le moteur selon leurs consignes."""
        party = []
        for d in D.HOODS:
            compagnon = d['id'] != heros
            ident = 'h_' + d['id']
            tpl, u = D.perso_hood(d, ident, compagnon)
            tpl['assist'] = compagnon
            self.CL[ident] = tpl
            u['custom'] = True
            if compagnon:
                u['assist'] = True
                u['tact'] = d.get('tact') or 'equilibre'
            self._uid(u)
            party.append(u)
        party.sort(key=lambda u: bool(u.get('assist')))
        self.G = {'regime': self.REGSEL, 'party': party, 'gold': 30, 'inv': {'potion': 3, 'ether': 1}, 'x': D.VX, 'y': D.VY, 'steps': 0, 'mana': 0,
                  'custom': {}, 'beta': '2.1 solo Hoods'}
        for u in party:
            u['px'] = D.VX + .5
            u['py'] = D.VY + .5
            self.G['custom'][u['id']] = self.CL[u['id']]

    def new_game(self):
        self.G = {'regime': self.REGSEL, 'party': [self.mk(k) for k in ('guerrier', 'mage', 'voleur')] + self.default_assists(),
                  'gold': 30, 'inv': {'potion': 3, 'ether': 1}, 'x': D.VX, 'y': D.VY, 'steps': 0, 'mana': 0, 'custom': {}}
        for u in self.G['party']:
            u['px'] = D.VX + .5
            u['py'] = D.VY + .5
            if u.get('custom'):
                self.G['custom'][u['id']] = self.CL[u['id']]

    # ---------- manettes ----------
    def auto_assign(self):
        if not self.G:
            return
        for pid in list(self.PADS):
            if self.PADS[pid]['u'] is not None:
                continue
            used = [self.PADS[k]['u'] for k in self.PADS]
            for i, u in enumerate(self.G['party']):
                if i not in used and not u.get('assist'):
                    self.PADS[pid]['u'] = i
                    break

    def on_pad(self, m):
        t = m.get('t')
        pid = m.get('id')
        if t == 'join':
            if pid not in self.PADS:
                self.PADS[pid] = {'u': None, 'n': m.get('n', len(self.PADS) + 1), 'vu': self.horloge}
            self.PADS[pid]['vu'] = self.horloge
            self.auto_assign()
            self.render()
            return
        if t == 'leave':
            self.PADS.pop(pid, None)
            self.padVec.pop(pid, None)
            self.render()
            return
        p = self.PADS.get(pid)
        if not p:
            return
        p['vu'] = self.horloge
        cur_ok = self.mode == 'battle' and self.B and p['u'] is not None and p['u'] < len(self.G['party']) and self.G['party'][p['u']] is self.B.get('cur')
        if t == 'move':
            dx, dy = float(m.get('dx') or 0), float(m.get('dy') or 0)
            self.padVec[pid] = {'dx': dx, 'dy': dy, 'ts': self.horloge}
            if cur_ok and self.B.get('grid') and self.B.get('sel'):
                self.g_pad(pid, dx, dy)
        elif t == 'act':
            if cur_ok and self.B.get('grid') and self.B.get('sel'):
                self.g_confirm()
            elif self.mode == 'map' and p['u'] is not None and p['u'] < len(self.G['party']):
                u = self.G['party'][p['u']]
                if D.CARTE[int(u['py'])][int(u['px'])] == 'V':
                    self.enter_town()
        elif t == 'pick':
            i = int(m.get('i', -1))
            if cur_ok and m.get('title') == self.MENUTITLE and 0 <= i < len(self.MENU):
                self.MENU[i][1]()
        elif t == 'carte' and self.DONNE and p['u'] is not None and p['u'] < len(self.G['party']):
            # La Donne sur le telephone : le joueur actif choisit ses cartes, les autres pretent les leurs (§3)
            u = self.G['party'][p['u']]
            ident = m.get('c')
            if u is self.DONNE['c']:
                if any(k['id'] == ident for k in self.ld_deck(u)['main']):
                    self.ld_basculer(ident)
            elif u in self.ld_allies(self.DONNE['c']):
                self.ld_soutenir(u, ident)
        elif t == 'abattre' and cur_ok and self.DONNE:
            self.ld_abattre()
        elif t == 'tirer' and self.PARTY and self.mode == 'party' and p['u'] is not None:
            self.PARTY.tirer(p['u'])
        elif t == 'minijeu' and self.G and p['u'] is not None:
            self.mini_resultat(p['u'], m.get('k'), m.get('r'))

    def on_mj(self, m):
        """Ordres de la regie MJ (navigateur du PC)."""
        t = m.get('t')
        if t == 'pick':
            i = int(m.get('i', -1))
            if m.get('title', self.MENUTITLE) == self.MENUTITLE and 0 <= i < len(self.MENU):
                self.MENU[i][1]()
        elif t == 'keys':
            self.keys = set(k for k in m.get('k', []) if k in ('u', 'd', 'l', 'r'))
            self.keys_ts = self.horloge
            if self.mode == 'battle' and self.B and self.B.get('grid') and self.B.get('sel') and m.get('tap'):
                d = {'u': (0, -1), 'd': (0, 1), 'l': (-1, 0), 'r': (1, 0)}.get(m['tap'])
                if d:
                    self.g_cursor(*d)
        elif t == 'ok':
            if self.mode == 'battle' and self.B and self.B.get('grid') and self.B.get('sel'):
                self.g_confirm()
            elif self.mode == 'map' and self.G and D.CARTE[self.G['y']][self.G['x']] == 'V':
                self.enter_town()
        elif t == 'saisie' and self.saisie:
            cb = self.saisie[1]
            self.saisie = None
            cb(str(m.get('v') or '').strip()[:16])
        elif t == 'gm':
            self.gm_action(m.get('a'), m)

    # ---------- mini-jeux sur les telephones (v2.5, mode Party) ----------
    def mini_envoyer(self, jeu, u=None):
        """Le MJ envoie un mini-jeu a un heros (u) ou a tous les heros tenus par un telephone."""
        if not self.G:
            return
        tenus = sorted(set(p['u'] for p in self.PADS.values() if p['u'] is not None and p['u'] < len(self.G['party'])))
        try:
            cibles = [int(u)] if u not in (None, '', 'tous') else tenus
        except (TypeError, ValueError):
            cibles = tenus
        if not cibles:
            self.say('Aucun téléphone connecté pour le mini-jeu %s.' % MINIJEUX_TEL[jeu])
            return
        self.n_mini = getattr(self, 'n_mini', 0) + 1
        for i in cibles:
            if 0 <= i < len(self.G['party']):
                self.MINIJEUX[i] = {'id': '%d-%d' % (self.n_mini, i), 'jeu': jeu, 'params': dict(MINIJEUX_PARAMS.get(jeu, {}))}
        self.say('Mini-jeu %s envoyé à : %s.' % (MINIJEUX_TEL[jeu], ', '.join(self.G['party'][i]['name'] for i in cibles if 0 <= i < len(self.G['party']))))

    def mini_resultat(self, i, ident, r):
        en = self.MINIJEUX.get(i)
        if not en or en['id'] != ident or not isinstance(r, dict):
            return
        del self.MINIJEUX[i]
        u = self.G['party'][i]
        res = {'heros': u['name'], 'jeu': en['jeu'], 'ok': bool(r.get('ok')), 'score': int(r.get('score') or 0),
               'palier': max(0, min(3, int(r.get('palier') or 0)))}
        self.MJ_RESULTATS = (self.MJ_RESULTATS + [res])[-12:]
        self.evt(type='minijeu', uid=u.get('uid'), **{k: res[k] for k in ('jeu', 'ok', 'score', 'palier')})
        self.say('%s, mini-jeu %s : %s, score %d, palier %d.' % (u['name'], MINIJEUX_TEL[en['jeu']], 'réussi' if res['ok'] else 'raté', res['score'], res['palier']))
        if self.PARTY and self.mode == 'party':
            self.PARTY.resultat(i, res['palier'])

    # ---------- mode Party (mode a part, hors ligne, pack de base) ----------
    def party_debut(self, plateau=None):
        if not self.G:
            return
        plateau = plateau or getattr(self, 'party_plateau', 'naufrage')
        self.party_plateau = plateau
        tenus = sorted(set(p['u'] for p in self.PADS.values() if p['u'] is not None and p['u'] < len(self.G['party'])))
        joueurs = tenus or [i for i, u in enumerate(self.G['party']) if not u.get('assist')]
        self.MINIJEUX = {}
        self.PARTY = Party(self, joueurs, plateau)
        self.mode = 'party'
        self.LOG = []
        self.clear_menu()
        P = self.PARTY
        self.say('Plateau %s : %s. Quête principale en 5 étapes (Johnn Four), quêtes secondaires et PNJ en chemin.' % (P.P['theme'], P.P['quete']['titre']))
        self.say('À %s de tirer une carte (bouton sur son téléphone).' % P.joueur()['nom'])

    def party_fin_menu(self):
        def rejouer():
            self.party_debut()
        self.menu([('Rejouer ce plateau', rejouer), ('Retour au titre', self.title)], 'Fin du plateau')

    def gm_boutons(self):
        if not self.G or self.VIEW != 'mj':
            return []
        if self.mode == 'party' and self.PARTY:
            P = self.PARTY
            b = []
            if P.phase == 'tirer':
                b.append(('party_tirer', 'Tirer une carte pour %s' % P.joueur()['nom']))
            if P.phase == 'defi':
                b.append(('party_mini', "Clore l'épreuve (absents = palier 0)"))
            b.append(('party_quitter', 'Quitter le plateau'))
            return b
        b = [('ld', 'Résolution : ' + ('La Donne (cartes)' if self.LD['on'] else 'classique'))]
        if self.LD['on']:
            b.append(('ld_sr', 'SR de la donne : %d' % (self.DONNE['sr'] if self.DONNE else self.LD.get('sr', 2))))
            if self.DONNE:
                b.append(('ld_atout', "Retourner un autre Atout (%d)" % self.DONNE['atout']))
            b.append(('ld_terrain', 'Poser une carte terrain (%d sur la table)' % len(self.LD.get('table', []))))
            if self.LD.get('table'):
                b.append(('ld_retirer', 'Retirer les cartes terrain'))
        for k, n in MINIJEUX_TEL.items():
            b.append(('mini_' + k, 'Mini-jeu %s : envoyer aux téléphones' % n))
        if self.MINIJEUX:
            b.append(('mini_stop', 'Annuler les mini-jeux en cours (%d)' % len(self.MINIJEUX)))
        if self.mode == 'map':
            b += [('tpt', 'Tour par tour'), ('grille', 'Tactique (grille)')]
        if self.mode == 'battle':
            b.append(('tr', 'Temps réel'))
        if self.mode in ('map', 'town'):
            b += [('familier', '+ Familier'), ('invocation', '+ Invocation'), ('associe', '+ Associé')]
        b.append(('terrain', 'Déplacement : ' + ('tags (Proposé)' if self.regles_terrain == 'tags' else 'v2.5')))
        b.append(('hauteur', 'Hauteur au combat : ' + ('oui (Proposé)' if self.regles_hauteur else 'non')))
        return b

    def gm_action(self, a, m=None):
        if a and a.startswith('mini_') and a[5:] in MINIJEUX_TEL:
            self.mini_envoyer(a[5:], (m or {}).get('u'))
            return
        if a == 'party_tirer' and self.PARTY:
            self.PARTY.tirer()
            return
        if a == 'party_mini' and self.PARTY and self.PARTY.mini:
            self.PARTY.fin_minijeu(self.PARTY.mini['n'])
            return
        if a == 'party_quitter' and self.PARTY:
            self.title()
            return
        if a == 'mini_stop':
            self.MINIJEUX = {}
            self.say('Le MJ annule les mini-jeux en cours.')
            return
        if a == 'ld_sr':
            sr = (self.DONNE['sr'] if self.DONNE else self.LD.get('sr', 2)) % 10 + 1
            sr = max(2, sr)
            self.LD['sr'] = sr
            if self.DONNE:
                self.DONNE['sr'] = sr
                self.ld_menu()
            self.say('SR de la donne : %d.' % sr)
        elif a == 'ld_atout' and self.DONNE:
            self.DONNE['atout'] = self.ld_eng().tirer_atout()
            p = self.ld_eng().palier(self.DONNE['atout'])
            self.evt(type='atout', uid=self.DONNE['c']['uid'], atout=self.DONNE['atout'], palier=p['nom'])
            self.say("Le MJ retourne un autre Atout : %d, tâche %s (%s)." % (self.DONNE['atout'], p['nom'], p['req']))
            self.ld_menu()
        elif a == 'ld_skin' and m and self.G:
            try:
                u = self.G['party'][int(m.get('u'))]
            except (TypeError, ValueError, IndexError):
                u = None
            if u and m.get('v') in SKINS_DECK:
                self.G.setdefault('skins', {})[u['name']] = m.get('v')
                self.say('Deck de %s : skin %s.' % (u['name'], m.get('v')))
        elif a == 'ld_terrain':
            self.ld_poser_terrain()
        elif a == 'ld_retirer':
            self.LD['table'] = []
            self.say('Le MJ retire les cartes terrain de la table.')
            if self.DONNE:
                self.ld_menu()
        elif a == 'ld':
            self.LD['on'] = not self.LD['on']
            self._ecrire_reglage('ld', self.LD['on'])
            self.say('Résolution des attaques : ' + ('La Donne.' if self.LD['on'] else 'classique.'))
        elif a == 'tpt' and self.mode == 'map':
            self.start_battle()
        elif a == 'grille' and self.mode == 'map':
            self.start_battle(True)
        elif a == 'tr':
            self.end_battle_gm()
        elif a in ('familier', 'invocation', 'associe') and self.mode in ('map', 'town'):
            self.summon(a)
        elif a == 'terrain':
            self.regles_terrain = 'v25' if self.regles_terrain == 'tags' else 'tags'
            self._ecrire_reglage('terrain', self.regles_terrain)
            self.say('Déplacement en grille : ' + ('par tags (hauteur, nage, vol, tailles) - Proposé.' if self.regles_terrain == 'tags' else 'règles v2.5.'))
        elif a == 'hauteur':
            self.regles_hauteur = not self.regles_hauteur
            self._ecrire_reglage('hauteur', self.regles_hauteur)
            self.say('Hauteur et efficacités au combat : ' + ('activées (Proposé).' if self.regles_hauteur else 'désactivées.'))
        elif a == 'vue':
            self.VIEW = 'joueur' if self.VIEW == 'mj' else 'mj'
        elif a == 'profil':
            v = self.profil.choisir((m or {}).get('v', 'soft16'))
            self._ecrire_reglage('profil', v)
            self.say('Profil : ' + self.profil.p['label'] + ' (PEGI ' + self.profil.p['pegi'] + ').')
        elif a == 'assign' and m:
            pid = m.get('pad')
            if pid in self.PADS:
                v = m.get('u')
                self.PADS[pid]['u'] = None if v in (None, '') else int(v)
        self.render()

    # ---------- interface ----------
    def to_map(self):
        self.purge()
        if self.G and self.G.get('vacant', 0) > 0:
            self.B = None
            self.recruit()
            return
        self.mode = 'map'
        self.B = None
        if self.G:
            for u in self.G['party']:
                u.pop('gx', None)
                u.pop('gy', None)
        self.menu([('Sauvegarder', self.save)])
        self.render()

    def summon(self, k):
        if len(self.G['party']) >= 8:
            self.say("L'équipe est au complet.")
            return
        u = self.mk(k)
        u['px'] = self.G['party'][0]['px']
        u['py'] = self.G['party'][0]['py']
        self.G['party'].append(u)
        self.auto_assign()
        self.say("%s rejoint l'équipe (%s)." % (u['name'], D.KIND[u['kind']]))
        self.render()

    def end_battle_gm(self):
        if self.mode != 'battle':
            return
        self.say('Le MJ rend la main : retour au temps réel.')
        self.to_map()

    # ---------- exploration en temps reel ----------
    def walk(self, x, y):
        yi, xi = int(math.floor(y)), int(math.floor(x))
        if yi < 0 or yi >= D.H or xi < 0 or xi >= D.W:
            return False
        return D.TUILES[D.CARTE[yi][xi]]['w'] == 1

    def try_move(self, u, dx, dy):
        r = 0.28
        ok = lambda x, y: self.walk(x - r, y - r) and self.walk(x + r, y - r) and self.walk(x - r, y + r) and self.walk(x + r, y + r)
        if ok(u['px'] + dx, u['py']):
            u['px'] += dx
        if ok(u['px'], u['py'] + dy):
            u['py'] += dy

    @staticmethod
    def vec_of(x, y):
        m = math.hypot(x, y)
        return (x / m, y / m) if m > 1 else (x, y)

    def update(self, dt):
        G = self.G
        L = G['party'][0]
        if self.horloge - self.keys_ts > 0.6:
            self.keys = set()
        pv = [[0.0, 0.0] for _ in G['party']]
        k = self.keys
        pv[0] = list(self.vec_of((1 if 'r' in k else 0) - (1 if 'l' in k else 0), (1 if 'd' in k else 0) - (1 if 'u' in k else 0)))
        for pid, p in self.PADS.items():
            v = self.padVec.get(pid)
            if p['u'] is not None and v and self.horloge - v['ts'] < 0.4 and p['u'] < len(pv):
                a = self.vec_of(v['dx'], v['dy'])
                pv[p['u']][0] += a[0]
                pv[p['u']][1] += a[1]
        bouge = False
        for i, u in enumerate(G['party']):
            if u['hp'] <= 0:
                continue
            mx, my = pv[i]
            assigned = any(p['u'] == i for p in self.PADS.values())
            if i > 0 and not assigned and mx == 0 and my == 0:
                ax, ay = L['px'] - u['px'], L['py'] - u['py']
                d = math.hypot(ax, ay)
                if d > 1.2:
                    mx, my = ax / d * 0.9, ay / d * 0.9
            a = self.vec_of(mx, my)
            if a[0] or a[1]:
                self.try_move(u, a[0] * SPEED * dt, a[1] * SPEED * dt)
                u['dir'] = math.atan2(a[1], a[0])
                u['bouge'] = self.horloge
                bouge = True
        if bouge:
            self.touche()
        tx, ty = int(L['px']), int(L['py'])
        if tx != G['x'] or ty != G['y']:
            G['x'], G['y'] = tx, ty
            G['steps'] += 1
            t = D.CARTE[ty][tx]
            if t == 'V':
                self.enter_town()
                return
            if t == 'D':
                self.enter_gouffre()
                return
            if random.random() < .07:
                ident = ALC.cueillette(t)
                if ident:
                    ALC.init(G)
                    G['ing'][ident] = G['ing'].get(ident, 0) + 1
                    self.say('Tu cueilles : %s %s.' % (ALC.glyph(ident), ALC.nom(ident)))
                    self.evt(type='cueillette', id=ident)
                    self.render()
            if G['steps'] > 3 and random.random() < D.TUILES[t].get('e', 0):
                self.start_battle()

    def tick(self, dt):
        """Appele par Unreal (ou par les tests) a chaque image."""
        with self.verrou:
            dt = min(0.05, max(0.0, dt))
            self.horloge += dt
            while self.entrees:
                source, m = self.entrees.popleft()
                try:
                    (self.on_pad if source == 'pad' else self.on_mj)(m)
                except Exception as e:  # une entree invalide ne casse jamais la partie
                    self.say('(entrée ignorée : %s)' % e)
            if self.minuteries:
                pret = [x for x in self.minuteries if x[0] <= self.horloge]
                if pret:
                    self.minuteries = [x for x in self.minuteries if x[0] > self.horloge]
                    for _, fn in sorted(pret, key=lambda x: x[0]):
                        fn()
            for pid in [k for k, p in self.PADS.items() if self.horloge - p.get('vu', 0) > 8]:
                self.on_pad({'t': 'leave', 'id': pid})
            if self.mode == 'map' and self.G:
                self.update(dt)

    def zone_of(self):
        G = self.G
        z = (abs(G['x'] - D.VX) + abs(G['y'] - D.VY)) // 6
        if abs(G['x'] - D.DX) + abs(G['y'] - D.DY) <= 3:
            z = max(z, 3)
        return min(z, 3)

    # ---------- Gouffre des Racines, etage 1 ----------
    def scene(self, txt, items, title=None):
        self.mode = 'scene'
        self.keys = set()
        self.say(txt)
        self.render()
        self.menu(items, title or 'Gouffre des Racines')

    @staticmethod
    def gobm(n):
        g = dict(D.GOB)
        g['name'] = n
        return g

    def leave_gouffre(self):
        G = self.G
        G['x'], G['y'] = D.DX, D.DY + 1
        for u in G['party']:
            u['px'], u['py'] = D.DX + .5, D.DY + 1.5
        self.to_map()

    def enter_gouffre(self):
        self.G.setdefault('gouffre', {})
        if self.G['gouffre'].get('done'):
            self.scene("L'étage 1 est dégagé. Les racines se sont tues.", [('Ressortir', self.leave_gouffre)])
            return
        self.scene("Une faille s'ouvre dans la colline. Des racines pâles pendent dans l'ombre. Des voix gobelines, au loin.",
                   [('Descendre', self.salle1), ('Rebrousser chemin', self.leave_gouffre)], 'Le seuil')
        self.G['lieu'] = 'seuil'

    def salle1(self):
        self.G['lieu'] = 'salle1'
        self.scene("Deux gobelins gardent l'entrée de la salle des racines.",
                   [('Attaquer', lambda: self.start_battle(False, {'list': [self.gobm('Gobelin A'), self.gobm('Gobelin B')], 'after': self.salle2}))], 'Salle 1')

    def salle2(self):
        self.G['lieu'] = 'salle2'

        def fouiller():
            self.G['inv']['potion'] = self.G['inv'].get('potion', 0) + 2
            self.G['gold'] += 20
            self.say('Deux potions et 20 or.')
            self.evt(type='coffre')
            self.render()
            self.salle2b()
        self.scene("Entre les racines, un coffre rongé par la mousse. Au fond, une odeur de fumée.",
                   [('Fouiller le coffre', fouiller), ('Passer son chemin', self.salle2b)], 'Salle 2')

    def salle2b(self):
        self.G['lieu'] = 'salle2b'
        loup = {'name': 'Loup noir', 'g': '🐺', 'hp': 30, 'atk': 9, 'def': 2, 'spd': 7, 'xp': 12, 'gold': 8}
        self.scene("Trois gobelins se lèvent autour d'un feu de racines.",
                   [('Attaquer', lambda: self.start_battle(False, {'list': [self.gobm('Gobelin A'), self.gobm('Gobelin B'), loup], 'after': self.salle3}))], 'Salle 2')

    def salle3(self):
        self.G['lieu'] = 'salle3'

        def souffle():
            for c in self.G['party']:
                c['hp'] = min(c['mhp'], c['hp'] + c['mhp'] // 2)
                c['mp'] = min(c['mmp'], c['mp'] + c['mmp'] // 2)
            self.say('Vous reprenez des forces.')
            self.render()
            self.salle3()
        brok = self.gobm('Brok (rival)')
        brok['plot'] = True
        chef = {'name': 'Chef gobelin', 'g': '👹', 'hp': 110, 'atk': 14, 'def': 5, 'spd': 5, 'xp': 60, 'gold': 60}
        self.scene("Le trône de racines. Le chef gobelin se dresse, une hache d'os à la main.",
                   [('Combattre le chef', lambda: self.start_battle(False, {'list': [chef, brok], 'after': self.fin})),
                    ('Reprendre son souffle (soigne 50 %)', souffle)], 'Le trône')

    def fin(self):
        G = self.G
        G['gouffre']['done'] = True
        G['gold'] += 50
        G['inv']['ether'] = G['inv'].get('ether', 0) + 1
        G['lieu'] = 'trone'

        def sauver():
            self.save()
            self.fin2()
        self.scene("Le chef tombe. Un passage s'ouvre vers l'étage 2, encore noyé d'ombre. +50 or, 1 éther. À suivre.",
                   [('Ressortir', self.leave_gouffre), ('Sauvegarder', sauver)], 'Étage 1 terminé')

    def fin2(self):
        self.scene("Partie sauvegardée.", [('Ressortir', self.leave_gouffre)], 'Étage 1 terminé')

    # ---------- Donjon genere de la Marcherêve (donjon.py, Propose) ----------
    def _rejet(self, n):
        if n:
            self.G['rejet'] = self.G.get('rejet', 0) + n
            self.say('Un 2 : le Rejet du plan monte (%d).' % self.G['rejet'])

    def donjon_entrer(self):
        from .donjon import Donjon
        self.DJ = Donjon(zone=max(1, self.zone_of()))
        self.G['lieu'] = 'donjon'
        self.scene("Une faille de la Marcherêve s'ouvre. Cinq salles, tirées carte par carte.",
                   [('Entrer', self.donjon_salle), ('Rebrousser chemin', self.enter_town)], 'Donjon de la Marcherêve')

    def donjon_suite(self):
        self.DJ.etape += 1
        self.donjon_salle()

    def donjon_salle(self):
        from .donjon import ETAPES
        dj = self.DJ
        if dj.etape >= 5:
            self.scene('Le donjon se referme derrière vous. La Marcherêve vous rend au village.',
                       [('Rentrer au village', self.enter_town)], 'Donjon terminé')
            return
        i = dj.etape
        if dj.salles[i]['v'] == 2:
            self._rejet(1)
        txt = '%s. %s.' % (ETAPES[i], dj.nom_salle(i))
        if i in (0, 3):
            en = dj.rencontre(chef=(i == 3))
            self.scene(txt + ' Des ennemis vous barrent la route.',
                       [('Combattre', lambda: self.start_battle(False, {'list': en, 'after': self.donjon_suite}))], dj.titre())
        elif i == 1:
            self.scene(txt, [('Relever le défi (tirer une carte du Deck de la fortune)', self.donjon_defi)], dj.titre())
        elif i == 2:
            self.donjon_destin(txt)
        else:
            from .donjon import appliquer_loot
            from .party import lire
            c = dj.loot()
            self._rejet(c['v'] == 2)
            self.scene('%s %s. %s' % (txt, lire(c), appliquer_loot(self.G, c)), [('Continuer', self.donjon_suite)], dj.titre())
            self.evt(type='coffre')
        self.render()

    def donjon_defi(self):
        from .donjon import appliquer_loot
        from .party import lire
        dj = self.DJ
        d, f, ok, rejet = dj.defi()
        self._rejet(rejet)
        txt = '%s. Carte tirée : %d. ' % (lire(d), f['v'])
        if ok:
            c = dj.loot()
            self._rejet(c['v'] == 2)
            txt += 'Défi réussi ! %s. %s' % (lire(c), appliquer_loot(self.G, c))
        else:
            c = dj.destin()
            txt += 'Défi raté. ' + self._destin_effet(c)
        self.scene(txt, [('Continuer', self.donjon_suite)], dj.titre())
        self.render()

    def _destin_effet(self, c):
        from .donjon import DEGATS_GRAVITE
        from .party import lire, gravite
        self._rejet(c['v'] == 2)
        if c['v'] == 2:
            return lire(c) + '.'
        part = DEGATS_GRAVITE.get(gravite(c['v']), .1)
        for u in self.G['party']:
            if u['hp'] > 0:
                u['hp'] = max(1, u['hp'] - int(u['mhp'] * part))
        return '%s : chaque héros perd %d %% de ses PV.' % (lire(c), int(part * 100))

    def donjon_destin(self, txt):
        from .party import lire
        dj = self.DJ
        c = dj.destin()
        if c['c'] == 'pique' and c['v'] != 2:
            en = dj.rencontre()
            self.scene('%s %s : une embuscade !' % (txt, lire(c)),
                       [('Combattre', lambda: self.start_battle(False, {'list': en, 'after': self.donjon_suite}))], dj.titre())
        else:
            self.scene(txt + ' ' + self._destin_effet(c), [('Continuer', self.donjon_suite)], dj.titre())

    # ---------- Village ----------
    def enter_town(self):
        self.mode = 'town'
        self.render()
        self.say('Vous arrivez au village.')
        self.town_menu()

    def town_menu(self):
        G = self.G
        items = [('Auberge (15 or)', self.inn), ('Boutique', self.shop), ('Forge', self.forge), ('Chaudron (alchimie)', self.chaudron),
                 ('Compagnons : consignes', lambda: self.consignes(self.town_menu)),
                 ('Donjon de la Marcherêve (généré, Proposé)', self.donjon_entrer)]
        if self.reg() == 'adulte' and any(c.get('ombre') and not c.get('perdu') for c in G['party']):
            items.append(('Sanctuaire : ranimer les Ombres', self.sanctuaire))
        items += [('Sauvegarder', lambda: (self.save(), self.town_menu())), ('Quitter le village', self.to_map)]
        self.menu(items, 'Village | Or : %d' % G['gold'])

    def chaudron(self):
        G = self.G
        ALC.init(G)
        st = ALC.stats(G)

        def ind():
            self.say(ALC.indice(G))
            self.chaudron()
        self.menu([('Mélanger deux choses', lambda: self.chaudron_pick(None)),
                   ('Carnet de découvertes (%d/%d)' % (st['trouve'], st['total']), self.carnet),
                   ('Indice', ind), ('Retour', self.town_menu)], 'Chaudron | découvertes %d/%d' % (st['trouve'], st['total']))

    def chaudron_pick(self, first):
        G = self.G
        d = ALC.dispo(G)

        def choix(x):
            def f():
                if not first:
                    return self.chaudron_pick(x['id'])
                r = ALC.combine(G, first, x['id'])
                self.say(r['text'])
                if r.get('ok'):
                    self.evt(type='chaudron', res=r['res'], neuf=r['neuf'])
                self.render()
                self.chaudron()
            return f
        titre = ('Mélanger %s %s avec...' % (ALC.glyph(first), ALC.nom(first))) if first else 'Premier ingrédient'
        self.menu([(x['label'], choix(x)) for x in d] + [('Annuler', self.chaudron)], titre)

    def carnet(self):
        G = self.G
        k = ', '.join(ALC.glyph(i) + ' ' + ALC.nom(i) for i in G['doodle'])
        i = ', '.join('%s %s x%d' % (ALC.glyph(x), ALC.nom(x), n) for x, n in G['ing'].items() if n > 0) or 'aucun'
        self.say('Découvert : ' + k + '.')
        self.say('Ingrédients : ' + i + '.')
        self.render()
        self.chaudron()

    def inn(self):
        G = self.G
        if G['gold'] < 15:
            self.say("Pas assez d'or pour l'auberge.")
            return
        G['gold'] -= 15
        for c in G['party']:
            c['hp'], c['mp'] = c['mhp'], c['mmp']
        self.say('Une bonne nuit : PV et PM restaurés.')
        self.evt(type='soin_groupe')
        self.render()
        self.town_menu()

    def shop(self):
        G = self.G

        def buy(k, p, n):
            def f():
                if G['gold'] < p:
                    self.say("Pas assez d'or.")
                    return
                G['gold'] -= p
                G['inv'][k] = G['inv'].get(k, 0) + 1
                self.say(n + ' acheté.')
                self.render()
                self.shop()
            return f
        self.menu([('Potion (15 or)', buy('potion', 15, 'Potion')), ('Éther (30 or)', buy('ether', 30, 'Éther')), ('Retour', self.town_menu)],
                  'Boutique | Or : %d' % G['gold'])

    def forge(self):
        G = self.G
        it = []
        for c in G['party']:
            cw, cd = 40 * (c['wa'] + 1), 40 * (c['wd'] + 1)

            def arme(c=c, cw=cw):
                if c['wa'] >= 5 or G['gold'] < cw:
                    self.say('Déjà au maximum.' if c['wa'] >= 5 else "Pas assez d'or.")
                    return
                G['gold'] -= cw
                c['wa'] += 1
                self.say(c['name'] + ' : arme améliorée.')
                self.evt(type='forge', uid=c['uid'])
                self.forge()
                self.render()

            def armure(c=c, cd=cd):
                if c['wd'] >= 5 or G['gold'] < cd:
                    self.say('Déjà au maximum.' if c['wd'] >= 5 else "Pas assez d'or.")
                    return
                G['gold'] -= cd
                c['wd'] += 1
                self.say(c['name'] + ' : armure améliorée.')
                self.evt(type='forge', uid=c['uid'])
                self.forge()
                self.render()
            it.append(('%s arme +%d (%s)' % (c['name'], c['wa'], 'max' if c['wa'] >= 5 else '%d or' % cw), arme))
            it.append(('%s armure +%d (%s)' % (c['name'], c['wd'], 'max' if c['wd'] >= 5 else '%d or' % cd), armure))
        it.append(('Retour', self.town_menu))
        self.menu(it, 'Forge | Or : %d' % G['gold'])

    # ---------- Combat au tour par tour ----------
    def start_battle(self, grid=False, custom=None):
        self.DONNE = None
        z = self.zone_of()
        sc = 1 + 0.15 * z
        n = 0 if custom else rnd(1, clamp(1 + z // 2 + (1 if random.random() < .4 else 0), 1, 3))
        en = []
        if custom:
            for b in custom['list']:
                en.append({'name': b['name'], 'g': b['g'], 'hp': b['hp'], 'mhp': b['hp'], 'atk': b['atk'], 'def': b['def'], 'spd': b['spd'], 'xp': b['xp'], 'gold': b['gold'], 'plot': b.get('plot')})
        if n and self.RENC == 'cour':      # generateur de la Cour (REGLES §8, Propose)
            from . import cour as COUR
            for b in COUR.rencontre(z):
                en.append(dict(b, hp=round(b['hp'] * sc), mhp=round(b['hp'] * sc), atk=round(b['atk'] * sc)))
            n = 0
        for i in range(n):
            idx = pick(D.POOL[z])
            if idx == 4 and i > 0:
                idx = 3
            b = D.ED[idx]
            hp = round(b['hp'] * sc)
            en.append({'name': b['name'], 'g': b['g'], 'hp': hp, 'mhp': hp, 'atk': round(b['atk'] * sc), 'def': b['def'], 'spd': b['spd'],
                       'xp': round(b['xp'] * (1 + 0.3 * z)), 'gold': round(b['gold'] * (1 + 0.3 * z))})
            if idx == 4:
                break
        cnt = {}
        for e in en:
            cnt[e['name']] = cnt.get(e['name'], 0) + 1
        seen = {}
        for e in en:
            e['base'] = e['name']
            self._uid(e)
            if cnt[e['name']] > 1:
                seen[e['name']] = seen.get(e['name'], 0) + 1
                e['name'] += ' ' + 'ABC'[seen[e['name']] - 1]
        self.B = {'en': en, 'q': [], 'cur': None, 'after': custom.get('after') if custom else None, 'grid': None, 'sel': None, 'lieu': self.G.get('lieu') if custom else None}
        self.mode = 'battle'
        self.keys = set()
        self.say('Des ennemis surgissent : ' + ', '.join(e['name'] for e in en) + ' !')
        self.evt(type='combat')
        self.render()
        if grid:
            self.g_start()
            self.step()
        else:
            self.next_round()

    def next_round(self):
        G, B = self.G, self.B
        a = ([{'s': c, 'p': True} for c in G['party'] if c['hp'] > 0] +
             [{'s': c, 'p': True, 'o': True} for c in G['party'] if c.get('ombre') and not c.get('perdu') and c['hp'] <= 0] +
             [{'s': e, 'p': False} for e in B['en'] if e['hp'] > 0])
        for o in a:
            o['k'] = o['s']['spd'] * (0.8 + random.random() * 0.4)
        a.sort(key=lambda o: -o['k'])
        B['q'] = a
        self.step()

    def step(self):
        if self.mode != 'battle' or not self.B:
            return
        B = self.B
        if B.get('grid'):
            self.g_step()
            return
        if self.check_end():
            return
        if not B['q']:
            self.next_round()
            return
        o = B['q'].pop(0)
        if o.get('o'):
            self.ombre_turn(o['s'])
            return
        if o['s']['hp'] <= 0:
            self.step()
            return
        if o['p']:
            self.player_turn(o['s'])
        else:
            self.enemy_turn(o['s'])

    def check_end(self):
        if all(e['hp'] <= 0 for e in self.B['en']):
            self.victory()
            return True
        if all(c['hp'] <= 0 for c in self.G['party']):
            self.defeat()
            return True
        return False

    def calc(self, a, t, s=None):
        m = s['m'] if s else 1
        k = s['k'] if s else 'phys'
        if k == 'mag':
            d = a['mag'] * m * 1.2 * vr() - def_of(t) * 0.2
        elif k == 'pierce':
            d = atk_of(a) * m * vr() - def_of(t) * 0.25
        else:
            d = atk_of(a) * m * vr() - def_of(t) * 0.5
        if self.regles_hauteur and self.B and self.B.get('grid') and 'gx' in a and 'gx' in t:
            d *= DEP.bonus_hauteur(self.h_unite(a), self.h_unite(t)) * DEP.efficacite(k, self.tags_de(t))
        return max(1, round(d))

    # ---------- tags de deplacement ----------
    def tags_de(self, u):
        t = list(u.get('tags') or [])
        if self.regles_terrain == 'tags' and not u.get('tags'):
            if any(u is p for p in (self.G or {}).get('party', [])):
                cl = self.CL.get(u['id'], {})
                t = DEP.TAGS_PROPOSES_CLASSES.get(cl.get('classe_id') or u.get('classe_id') or u.get('id'), [])
            else:
                t = DEP.TAGS_PROPOSES_ENNEMIS.get(u.get('base') or u['name'], [])
        return DEP.tags_unite({'tags': t})

    def case_car(self, x, y):
        g = self.B['grid']
        return D.CARTE[g['y0'] + y][g['x0'] + x]

    def h_unite(self, u):
        return DEP.hauteur(self.case_car(u['gx'], u['gy']), self.tags_de(u))

    def _occupe_pour(self, moi):
        equipe = any(moi is p for p in self.G['party'])

        def occ(x, y):
            for u in self.g_all():
                if u is not moi and u['hp'] > 0 and u.get('gx') == x and u.get('gy') == y:
                    return 'allie' if any(u is p for p in self.G['party']) == equipe else 'ennemi'
            return None
        return occ

    def _dans(self, x, y):
        g = self.B['grid']
        return 0 <= x < g['w'] and 0 <= y < g['h']

    def _tags_reach(self, c, mv):
        tg = self.tags_de(c)
        occ = self._occupe_pour(c)
        dist, prec = DEP.atteignables((c['gx'], c['gy']), mv, tg, self.case_car, occ, self._dans)
        return dist, prec, DEP.finissables(dist, tg, self.case_car, occ, (c['gx'], c['gy']))

    # ---------- regimes de mort ----------
    def on_down(self, t):
        if self.reg() == 'ko':
            return
        if t.get('kind') == 'pj' and not t.get('ombre'):
            t['ombre'] = True
            t['omax'] = t['oh'] = round(t['mhp'] * 0.4) + 5
            self.say("%s tombe. Son Ombre se détache (%d PV d'Ombre)." % (t['name'], t['oh']))
            self.evt(type='ombre', uid=t['uid'])
        elif t.get('kind') != 'pj':
            if t.get('plot'):
                self.say("%s tombe, mais l'armure de scénario le garde en vie." % t['name'])
            elif self.reg() == 'cauchemar':
                t['mort'] = True
                self.say('%s est mort pour de bon.' % t['name'])

    def hit(self, t, d):
        was = t['hp']
        t['hp'] = max(0, t['hp'] - d)
        if was > 0 and t['hp'] <= 0:
            self.evt(type='ko', uid=t.get('uid'))
            if self.G and any(t is u for u in self.G['party']):
                self.on_down(t)
            elif t.get('plot') and self.reg() == 'cauchemar':
                self.say("%s s'effondre mais s'échappe : armure de scénario." % t['name'])

    def fx(self, t, d, soin=False):
        self.evt(type='soin' if soin else 'degats', uid=t.get('uid'), v=d, ratio=d / max(1, t['mhp']), ko=t['hp'] <= 0)

    def narr(self, a, t, d, comp=None):
        return self.profil.narr(a, t, d, comp)

    def ombre_turn(self, c):
        B = self.B
        B['cur'] = c
        self.draw()

        def strike(e):
            d = max(1, round(c['mag'] * 1.3 * vr()))
            self.evt(type='attaque', uid=c['uid'], cible=e['uid'], k='ombre')
            self.hit(e, d)
            c['oh'] = min(c['omax'], c['oh'] + 2)
            self.say("L'Ombre de %s draine %s : %d dégâts (+2 PV d'Ombre)." % (c['name'], e['name'], d))
            self.fx(e, d)
            self.after_act()

        def souffle(t):
            h = math.ceil(t['mhp'] * .25)
            t['hp'] = min(t['mhp'], t['hp'] + h)
            self.say("L'Ombre de %s souffle %d PV à %s." % (c['name'], h, t['name']))
            self.fx(t, h, True)
            self.after_act()

        def hanter(e):
            e['stun'] = True
            self.say("L'Ombre de %s hante %s : il hésite." % (c['name'], e['name']))
            self.after_act()
        self.menu([("Drain d'âme (ignore la défense)", lambda: self.target_enemy(strike)),
                   ('Souffle : rend 25 % PV à un allié', lambda: self.target_ally(souffle)),
                   ('Hanter : un ennemi perd son tour', lambda: self.target_enemy(hanter))],
                  'Ombre de %s (%d/%d)' % (c['name'], c['oh'], c['omax']))

    def lose_ombre(self, c):
        c['perdu'] = True
        self.say("L'Ombre de %s se dissipe. C'est la fin de %s." % (c['name'], c['name']))

    def purge(self):
        G = self.G
        if not G:
            return
        gone = [c for c in G['party'] if c.get('perdu') or c.get('mort')]
        if not gone:
            return
        G['vacant'] = G.get('vacant', 0) + len([c for c in gone if c.get('kind') == 'pj'])
        G['party'] = [c for c in G['party'] if not (c.get('perdu') or c.get('mort'))]
        for p in self.PADS.values():
            p['u'] = None
        self.auto_assign()

    def recruit(self):
        G = self.G

        def go(r, c, nom):
            ident = 'c%xr' % int(time.time() * 1000)
            tpl, u = D.construire(r['id'], c['id'], nom, ident)
            self.CL[ident] = tpl
            G.setdefault('custom', {})[ident] = tpl
            u['px'], u['py'] = G['x'] + .5, G['y'] + .5
            self._uid(u)
            G['party'].append(u)
            G['vacant'] = max(0, G.get('vacant', 0) - 1)
            self.say('%s (%s %s) rejoint le groupe.' % (nom, r['n'], c['n']))
            self.auto_assign()
            self.to_map()

        def name_step(r, c):
            n1 = pick(r['noms'])
            n2 = pick([x for x in r['noms'] if x != n1])
            self.menu([(n1, lambda: go(r, c, n1)), (n2, lambda: go(r, c, n2))], 'Nouveau héros : nom (%s %s)' % (r['n'], c['n']))

        def class_step(r):
            self.menu([(c.get('lab') or c['n'], (lambda c=c: name_step(r, c))) for c in D.CLASSES], 'Nouveau héros : classe (%s)' % r['n'])
        self.mode = 'scene'
        self.render()
        self.menu([(r['n'], (lambda r=r: class_step(r))) for r in D.RACES], 'Un nouveau héros prend la relève : race')

    def sanctuaire(self):
        G = self.G
        om = [c for c in G['party'] if c.get('ombre') and not c.get('perdu')]
        toutes = all(c['hp'] <= 0 for c in G['party'])
        first = True
        for c in om:
            free = toutes and first
            if free or G['gold'] >= 40:
                if not free:
                    G['gold'] -= 40
                c['ombre'] = False
                c['hp'] = max(1, c['mhp'] // 2)
                self.say("%s revient du royaume des Ombres%s." % (c['name'], " (gratuit : toute l'équipe était Ombre)" if free else ' (40 or)'))
                first = False
            else:
                self.say("Pas assez d'or pour ranimer %s (40 or)." % c['name'])
        self.render()
        self.town_menu()

    def scene_end(self):
        G = self.G
        if self.reg() == 'adulte' and any(c['hp'] > 0 for c in G['party']):
            for c in G['party']:
                if c.get('ombre') and not c.get('perdu'):
                    c['ombre'] = False
                    c['hp'] = max(1, int(c['mhp'] * .3))
                    self.say('%s renaît de son Ombre.' % c['name'])

    def after_act(self):
        self.clear_menu()
        if self.B:
            self.B['cur'] = None
        self.draw()
        self.render()
        self.plus_tard(0.5, self.step)

    def enemy_turn(self, e):
        G, B = self.G, self.B
        if e.get('stun'):
            e['stun'] = False
            self.say('%s est hanté et perd son tour.' % e['name'])
            B['cur'] = e
            self.draw()
            self.plus_tard(0.5, self._fin_tour_ennemi)
            return
        om = [c for c in G['party'] if c.get('ombre') and not c.get('perdu') and c['hp'] <= 0]
        if om and random.random() < .2:
            o = pick(om)
            d = max(1, round(e['atk'] * .6))
            o['oh'] -= d
            self.say("%s déchire l'Ombre de %s : %d." % (e['name'], o['name'], d))
            if o['oh'] <= 0:
                self.lose_ombre(o)
            B['cur'] = e
            self.render()
            self.plus_tard(0.6, self._fin_tour_ennemi)
            return
        t = pick([c for c in G['party'] if c['hp'] > 0])
        d = self.calc(e, t)
        self.evt(type='attaque', uid=e['uid'], cible=t['uid'], k='phys')
        self.hit(t, d)
        self.say(self.narr(e, t, d))
        self.fx(t, d)
        B['cur'] = e
        self.render()
        self.plus_tard(0.6, self._fin_tour_ennemi)

    def _fin_tour_ennemi(self):
        if not self.B:
            return
        self.B['cur'] = None
        self.step()

    def utiliser_objet(self, c, item, t=None):
        G = self.G
        if item == 'potion':
            G['inv']['potion'] -= 1
            t['hp'] = min(t['mhp'], t['hp'] + 35)
            self.say('%s utilise une Potion sur %s.' % (c['name'], t['name']))
            self.fx(t, 35, True)
        elif item == 'ether':
            G['inv']['ether'] -= 1
            t['mp'] = min(t['mmp'], t['mp'] + 12)
            self.say('%s utilise un Éther sur %s.' % (c['name'], t['name']))
            self.evt(type='pm', uid=t['uid'], v=12)
        elif item == 'elixir':
            G['inv']['elixir'] -= 1
            t['hp'] = t['mhp']
            self.say('%s utilise un Élixir sur %s.' % (c['name'], t['name']))
            self.fx(t, t['mhp'], True)
        elif item == 'bombe':
            G['inv']['bombe'] -= 1
            self.evt(type='bombe', uid=c['uid'])
            for e in [e for e in self.B['en'] if e['hp'] > 0]:
                self.hit(e, 30)
                self.fx(e, 30)
            self.say('%s lance une Bombe de poudre : 30 dégâts à tous.' % c['name'])

    def assist_turn(self, c):
        G, B = self.G, self.B
        B['cur'] = c
        self.draw()
        allies = [a for a in G['party'] if a['hp'] > 0]
        enemies = [e for e in B['en'] if e['hp'] > 0]
        cl = self.CL.get(c['id'])
        skills = [k for k in (cl['sk'] if cl else []) if k in self.SK and self.SK[k]['lv'] <= c['lv'] and self.SK[k]['mp'] <= c['mp']]
        d = TACT.decide(c, c.get('tact') or 'equilibre', {'allies': allies, 'enemies': enemies, 'skills': skills, 'SK': self.SK, 'inv': G['inv']})

        def agir():
            if not self.B or self.B['cur'] is not c:
                return
            if not d or (d.get('t') and d['t']['hp'] <= 0):
                self.after_act()
                return
            if d['act'] == 'skill':
                self.cast(c, d['k'], d.get('t'))
                return
            if d['act'] == 'item':
                self.utiliser_objet(c, d['item'], d.get('t'))
                self.after_act()
                return
            self.do_attack(c, d['t'])
        self.plus_tard(0.5, agir)

    def consignes(self, back):
        G = self.G
        a = [c for c in G['party'] if c.get('assist')]
        if not a:
            self.say('Aucun compagnon.')
            back()
            return
        self.menu([('%s : %s' % (c['name'], TACT.PRESETS[c.get('tact') or 'equilibre']['n']), (lambda c=c: self.consigne_choix(c, back))) for c in a] +
                  [('Retour', back)], 'Consignes des compagnons')

    def consigne_choix(self, c, back):
        def choisir(k):
            def f():
                c['tact'] = k
                self.say('%s suit maintenant la consigne « %s ».' % (c['name'], TACT.PRESETS[k]['n']))
                self.render()
                self.consignes(back)
            return f
        self.menu([('%s : %s' % (p['n'], p['d']), choisir(k)) for k, p in TACT.PRESETS.items()] + [('Retour', lambda: self.consignes(back))],
                  'Comportement de %s' % c['name'])

    def player_turn(self, c):
        if c.get('assist'):
            self.assist_turn(c)
            return
        if self.B.get('grid'):
            self.g_turn(c)
            return
        self.B['cur'] = c
        self.draw()
        self.menu([('Attaquer', lambda: self.target_enemy(lambda t: self.do_attack(c, t))),
                   ('Compétence', lambda: self.skill_menu(c)),
                   ('Objet', lambda: self.item_menu(c)),
                   ('Consignes des compagnons', lambda: self.consignes(lambda: self.player_turn(c))),
                   ('Fuir', lambda: self.flee(c))], 'Tour de ' + c['name'])

    def _retour_tour(self):
        if self.B and self.B.get('cur'):
            (self.g_turn if self.B.get('grid') else self.player_turn)(self.B['cur'])

    def target_enemy(self, cb):
        l = [e for e in self.B['en'] if e['hp'] > 0]
        if len(l) == 1:
            cb(l[0])
            return
        self.menu([('%s (%d/%d)' % (e['name'], e['hp'], e['mhp']), (lambda e=e: cb(e))) for e in l] + [('Retour', self._retour_tour)], 'Cible')

    def target_ally(self, cb):
        self.menu([('%s (%d/%d PV, %d PM)' % (c['name'], c['hp'], c['mhp'], c['mp']), (lambda c=c: cb(c))) for c in self.G['party'] if c['hp'] > 0] +
                  [('Retour', self._retour_tour)], 'Allié')

    def skill_menu(self, c):
        ls = []
        for k in self.CL[c['id']]['sk']:
            s = self.SK[k]
            if s['lv'] > c['lv']:
                continue

            def f(k=k, s=s):
                if c['mp'] < s['mp']:
                    self.say('PM insuffisants.')
                    return
                if s['t'] == 'all':
                    self.cast(c, k)
                elif s['t'] == 'ally':
                    self.target_ally(lambda t: self.cast(c, k, t))
                else:
                    self.target_enemy(lambda t: self.cast(c, k, t))
            ls.append(('%s (%d PM)' % (s['n'], s['mp']), f))
        ls.append(('Retour', lambda: self.player_turn(c)))
        self.menu(ls, 'Compétence')

    def cast(self, c, k, t=None):
        s = self.SK[k]
        B = self.B
        c['mp'] -= s['mp']
        self.evt(type='sort', uid=c['uid'], k=s['k'], cible=t['uid'] if t else None, nom=s['n'])
        if s['k'] == 'heal':
            h = round(c['mag'] * s['m'] * vr()) + 8
            t['hp'] = min(t['mhp'], t['hp'] + h)
            self.say('%s lance %s sur %s : +%d PV.' % (c['name'], s['n'], t['name'], h))
            self.fx(t, h, True)
        elif s['t'] == 'all':
            self.say('%s lance %s !' % (c['name'], s['n']))
            for e in [e for e in B['en'] if e['hp'] > 0 and (not B.get('grid') or self.gd(c, e) <= D.PORTEE['all'])]:
                d = self.calc(c, e, s)
                self.hit(e, d)
                self.say('• ' + self.narr(c, e, d))
                self.fx(e, d)
        elif s['k'] == 'multi':
            tot = 0
            for _ in range(2):
                if t['hp'] <= 0:
                    break
                d = self.calc(c, t, s)
                self.hit(t, d)
                tot += d
            self.say(self.narr(c, t, tot, s['n']))
            self.fx(t, tot)
        else:
            d = self.calc(c, t, s)
            self.hit(t, d)
            self.say(self.narr(c, t, d, s['n']))
            self.fx(t, d)
        self.mana_from_spell(s)
        self.after_act()

    def item_menu(self, c):
        G = self.G
        it = []

        def sur_allie(item):
            return lambda: self.target_ally(lambda t: (self.utiliser_objet(c, item, t), self.after_act()))
        if G['inv'].get('potion', 0) > 0:
            it.append(('Potion x%d (+35 PV)' % G['inv']['potion'], sur_allie('potion')))
        if G['inv'].get('ether', 0) > 0:
            it.append(('Éther x%d (+12 PM)' % G['inv']['ether'], sur_allie('ether')))
        if G['inv'].get('elixir', 0) > 0:
            it.append(('Élixir x%d (PV complets)' % G['inv']['elixir'], sur_allie('elixir')))
        if G['inv'].get('bombe', 0) > 0:
            it.append(('Bombe x%d (30 dégâts à tous)' % G['inv']['bombe'], lambda: (self.utiliser_objet(c, 'bombe'), self.after_act())))
        it.append(('Retour', self._retour_tour))
        self.menu(it, 'Objet')

    def flee(self, c):
        B = self.B
        avg = sum(e['spd'] for e in B['en']) / len(B['en'])
        ch = clamp(0.5 + 0.04 * (c['spd'] - avg), 0.2, 0.9)
        if random.random() < ch:
            self.say("L'équipe prend la fuite !")
            self.to_map()
        else:
            self.say(c['name'] + " n'arrive pas à fuir.")
            self.after_act()

    def gain(self, c, xp):
        c['xp'] += xp
        while c['xp'] >= need(c['lv']):
            c['xp'] -= need(c['lv'])
            c['lv'] += 1
            g = self.CL[c['id']]['gr']
            dh, dm = up(g['hp']), up(g['mp'])
            c['mhp'] += dh; c['hp'] += dh; c['mmp'] += dm; c['mp'] += dm
            c['atk'] += up(g['atk']); c['def'] += up(g['def']); c['mag'] += up(g['mag']); c['spd'] += up(g['spd'])
            self.say('%s passe au niveau %d !' % (c['name'], c['lv']))
            self.evt(type='niveau', uid=c['uid'])
            for k in self.CL[c['id']]['sk']:
                if self.SK[k]['lv'] == c['lv']:
                    self.say('%s apprend %s !' % (c['name'], self.SK[k]['n']))

    def victory(self):
        G, B = self.G, self.B
        xp = sum(e['xp'] for e in B['en'])
        gold = sum(e['gold'] for e in B['en'])
        G['gold'] += gold
        self.say('Victoire ! +%d XP, +%d or.' % (xp, gold))
        self.evt(type='victoire')
        for c in G['party']:
            if c['hp'] > 0:
                self.gain(c, xp)
            elif not c.get('ombre') and not c.get('mort'):
                c['hp'] = 1
        self.scene_end()
        af = B.get('after')
        self.mode = 'result'
        self.B = None
        self.render()
        self.menu([('Continuer', af or self.to_map)])

    def defeat(self):
        G = self.G
        self.evt(type='defaite')
        if self.reg() == 'cauchemar':
            self.say("Le Cauchemar vous a pris. Fin de l'aventure.")
            try:
                os.remove(self._fichier('partie.json'))
            except Exception:
                pass
            self.mode = 'result'
            self.B = None
            self.render()
            self.menu([('Retour au titre', self.title)])
            return
        if self.reg() == 'adulte':
            l = G['gold'] // 2
            G['gold'] -= l
            self.say("Défaite... il ne reste que des Ombres. Elles se traînent jusqu'au village. -%d or. Le sanctuaire peut les ranimer." % l)
            for c in G['party']:
                c['px'], c['py'] = D.VX + .5, D.VY + .5
            G['x'], G['y'] = D.VX, D.VY
            self.purge()
            self.mode = 'result'
            self.B = None
            self.render()
            self.menu([('Continuer', lambda: self.recruit() if G.get('vacant', 0) > 0 else self.enter_town())])
            return
        l = G['gold'] // 2
        G['gold'] -= l
        self.say("Défaite... l'équipe se réveille au village. -%d or." % l)
        for c in G['party']:
            c['hp'] = max(1, c['mhp'] // 2)
            c['px'], c['py'] = D.VX + .5, D.VY + .5
        G['x'], G['y'] = D.VX, D.VY
        self.mode = 'result'
        self.B = None
        self.render()
        self.menu([('Continuer', self.to_map)])

    # ---------- La Donne (v11, REGLES.md fait foi) ----------
    def ld_eng(self):
        if not self.LD['eng']:
            self.LD['eng'] = LaDonne()
        return self.LD['eng']

    def ld_deck(self, c):
        """§2 : deck du personnage (enseignes dans l'ordre de ses stats) + sa main de 5 cartes (§3)."""
        eng = self.ld_eng()
        d = self.LD['decks'].get(c['name'])
        if not d or d['lv'] != c['lv']:
            car = D.caracs(c)
            if car:   # §1 : majeure = meilleure caracteristique D&D, mineure = la deuxieme
                ordre = ordre_enseignes(car)
            else:     # classe sans tableau officiel (Artificier, magitek Proposé) : ancien ordre du v2.5, a valider
                ordre = sorted(ENS_STAT.keys(), key=lambda e: -c[ENS_STAT[e]])
            d = {'lv': c['lv'], 'pioche': eng.creer_deck(c['lv'], ordre, c['name']), 'defausse': [], 'main': []}
            self.LD['decks'][c['name']] = d
        while len(d['main']) < LD_MAIN:   # la main est toujours de 5 cartes
            k = eng.piocher(d)
            if not k:
                break
            d['main'].append(k)
        return d

    @staticmethod
    def carte_txt(k):
        if k.get('terrain'):
            return '%s (%d)' % (k['nom'], k['valeur'])
        return '%d %s' % (k['valeur'], LD_NOMS.get(k['enseigne'], k['enseigne']))

    def ld_allies(self, c):
        return [u for u in self.G['party'] if u is not c and u['hp'] > 0 and not u.get('perdu') and not u.get('ombre')]

    def ld_ouvrir(self, c, t):
        """§3 étape 1 : un Atout est retourné, le SR est fixé ; le joueur choisit ses cartes."""
        eng = self.ld_eng()
        self.ld_deck(c)
        for u in self.ld_allies(c):
            self.ld_deck(u)
        atout = eng.tirer_atout()
        self.DONNE = {'c': c, 't': t, 'atout': atout, 'sr': self.LD.get('sr', 2), 'propres': [], 'soutien': [], 'phase': 'propres'}
        p = eng.palier(atout)
        self.evt(type='atout', uid=c['uid'], atout=atout, palier=p['nom'])
        self.say("%s : l'Atout %d est retourné. Tâche %s, il faut %s (SR %d)." % (c['name'], atout, p['nom'], p['req'], self.DONNE['sr']))
        self.ld_menu()

    def ld_titre(self):
        D_ = self.DONNE
        p = self.ld_eng().palier(D_['atout'])
        return 'La Donne : Atout %d, %s (%s, SR %d) · tapis %d/3 + soutien %d/3' % (
            D_['atout'], p['nom'], p['req'], D_['sr'], len(D_['propres']), len(D_['soutien']) + len(self.ld_terrain_table()))

    def ld_menu(self):
        D_ = self.DONNE
        if not D_:
            return
        c = D_['c']
        d = self.ld_deck(c)
        it = []
        if D_['phase'] == 'propres':
            for k in d['main']:
                it.append((('[X] ' if k['id'] in D_['propres'] else '[ ] ') + self.carte_txt(k), (lambda k=k: self.ld_basculer(k['id']))))
            if D_['propres']:
                it.append(('Soutien des alliés', lambda: self.ld_phase('soutien')))
                it.append(('Abattre les cartes', self.ld_abattre))
        else:
            for u in self.ld_allies(c):
                for k in self.ld_deck(u)['main']:
                    pris = any(s['id'] == k['id'] for s in D_['soutien'])
                    it.append((('[X] ' if pris else '[ ] ') + u['name'] + ' : ' + self.carte_txt(k), (lambda u=u, k=k: self.ld_soutenir(u, k['id']))))
            it.append(('Abattre les cartes', self.ld_abattre))
            it.append(('Mes cartes', lambda: self.ld_phase('propres')))
        it.append(('Retour', self.ld_annuler))
        self.menu(it, self.ld_titre())

    def ld_phase(self, ph):
        self.DONNE['phase'] = ph
        self.ld_menu()

    def ld_basculer(self, ident):
        """§3 étape 2 : 1 à 3 cartes de sa main."""
        P = self.DONNE['propres']
        if ident in P:
            P.remove(ident)
        elif len(P) < LD_PROPRES:
            P.append(ident)
        self.ld_menu()

    def ld_place_soutien(self):
        return LD_SOUTIEN - len(self.ld_terrain_table())

    def ld_soutenir(self, u, ident):
        """§3 étape 3 : un allié prête une carte de sa propre main (au plus 3 soutiens en tout)."""
        S = self.DONNE['soutien']
        deja = next((s for s in S if s['id'] == ident), None)
        if deja:
            S.remove(deja)
        elif len(S) < self.ld_place_soutien() and any(k['id'] == ident for k in self.ld_deck(u)['main']):
            S.append({'id': ident, 'de': u['name']})
        self.ld_menu()

    def ld_terrain_table(self):
        return self.LD.setdefault('table', [])[:LD_SOUTIEN]

    def ld_annuler(self):
        self.DONNE = None
        self._retour_tour()

    def ld_auto(self, c):
        """Compagnon géré par le moteur : il pose la meilleure combinaison de 1 à 3 cartes de sa main."""
        eng = self.ld_eng()
        d = self.ld_deck(c)
        atout = eng.tirer_atout()
        terr = self.ld_terrain_table()
        meilleur = None
        from itertools import combinations
        for n in range(1, LD_PROPRES + 1):
            for combo in combinations(d['main'], n):
                r = eng.resoudre(list(combo), list(terr), atout=atout, sr=self.LD.get('sr', 2))
                note = (r['succes'], r['degre'] != 'fiasco', r['rang'], -r['rejet'], -n)
                if meilleur is None or note > meilleur[0]:
                    meilleur = (note, [k['id'] for k in combo])
        return atout, meilleur[1] if meilleur else []

    def ld_abattre(self):
        D_ = self.DONNE
        if not D_ or not D_['propres']:
            return
        self.DONNE = None
        self.ld_resoudre(D_['c'], D_['t'], D_['atout'], D_['sr'], D_['propres'], D_['soutien'])
        self.after_act()

    def ld_resoudre(self, c, t, atout, sr, propres_ids, soutien):
        """§3 étapes 4-5, §5, §6 : lecture de la donne, dégâts, Rejet, défausse et repioche."""
        eng = self.ld_eng()
        d = self.ld_deck(c)
        propres = [k for k in d['main'] if k['id'] in propres_ids]
        cartes_soutien, donneurs = [], []
        for s in soutien:
            u = next((x for x in self.G['party'] if x['name'] == s['de']), None)
            if not u:
                continue
            du = self.ld_deck(u)
            k = next((x for x in du['main'] if x['id'] == s['id']), None)
            if k:
                cartes_soutien.append(k)
                donneurs.append((u, du, k))
        terr = self.ld_terrain_table()
        r = eng.resoudre(propres, cartes_soutien + terr, atout=atout, sr=sr, bonus_arme=atk_of(c))
        self.evt(type='attaque', uid=c['uid'], cible=t['uid'], k='phys')
        # défausse : ses cartes vont dans sa défausse, les soutiens retournent chez celui qui les a donnés
        for k in propres:
            d['main'].remove(k)
            d['defausse'].append(k)
        for u, du, k in donneurs:
            du['main'].remove(k)
            du['defausse'].append(k)
            self.ld_deck(u)              # il repioche aussitôt pour revenir à 5
        self.LD['table'] = [k for k in self.LD.get('table', []) if k.get('duree') == 'permanente']   # l'éphémère part avec la donne
        self.ld_deck(c)                  # le joueur repioche jusqu'à 5
        txt = '%s abat %s' % (c['name'], ', '.join(self.carte_txt(k) for k in propres))
        if cartes_soutien or terr:
            txt += ' + soutien %s' % ', '.join(['%s (%s)' % (self.carte_txt(k), u['name']) for u, _, k in donneurs] + [self.carte_txt(k) for k in terr])
        txt += ' : %s. ' % r['main']
        dg = r['degats']
        if r['degre'] == 'fiasco':
            txt += 'Fiasco : un 2 posé à cru, aucun effet.'
        elif r['succes']:
            txt += 'Succès %s : %d dégâts sur %s.' % (LD_DEGRES.get(r['degre'], r['degre']), dg, t['name'])
        elif r['degre'] == 'partiel':
            txt += 'Succès partiel : ça passe avec une faille, 1 dégât.'
        else:
            txt += 'Échec : il fallait %s.' % r['requis']
        if r['regule']:
            txt += ' Le Totem régulateur annule le fiasco.'
        if r['bonusEnseigne']:
            txt += ' Trois cartes de la même enseigne : au MJ de raconter le bonus.'
        if r['rejet']:
            self.G['rejet'] = max(0, self.G.get('rejet', 0) + r['rejet'])
            if r['rejet'] > 0:
                txt += ' Un 2 dans la donne : le Rejet du plan monte (%d).' % self.G['rejet']
            else:
                txt += ' %s : le plan cède, le Rejet baisse (%d).' % (r['main'], self.G['rejet'])
        self.evt(type='donne', uid=c['uid'], imgs=[self.image_carte(k) for k in propres + cartes_soutien + terr],
                 cartes=[[k['valeur'], k['enseigne']] for k in propres],
                 soutien=[[k['valeur'], k['enseigne']] for k in cartes_soutien] + [[k['valeur'], 'Terrain'] for k in terr],
                 main=r['main'], atout=r['atout'], palier=r['palier'], degre=r['degre'], succes=r['succes'], cible=t['uid'])
        if dg:
            self.hit(t, dg)
        self.say(txt + ((' (' + self.profil.ko_txt() + ')') if t['hp'] <= 0 else ''))
        if dg:
            self.fx(t, dg)
        return r

    def ld_poser_terrain(self):
        """§3 : le MJ pose une carte de son deck terrain commun sur la table."""
        eng = self.ld_eng()
        pile = self.LD.get('pile_terrain')
        if not pile:
            pile = self.LD['pile_terrain'] = eng.melanger([dict(k, id='terrain:' + k['cle'], enseigne='Terrain', terrain=True) for k in LD_TERRAIN])
        k = pile.pop()
        self.LD.setdefault('table', []).append(k)
        self.say('Le MJ pose la carte terrain %s (%d, %s, portée %s).' % (k['nom'], k['valeur'], k['duree'], k['portee']))
        if self.DONNE:
            self.ld_menu()

    def do_attack(self, c, t):
        if self.LD['on']:
            if c.get('assist') or not self.B or self.B.get('cur') is not c:
                atout, ids = self.ld_auto(c)
                self.ld_resoudre(c, t, atout, self.LD.get('sr', 2), ids, [])
                self.after_act()
            else:
                self.ld_ouvrir(c, t)
            return
        self.evt(type='attaque', uid=c['uid'], cible=t['uid'], k='phys')
        d = self.calc(c, t)
        self.hit(t, d)
        self.say(self.narr(c, t, d))
        self.fx(t, d)
        self.after_act()

    # ---------- Combat sur grille ----------
    def g_all(self):
        return self.G['party'] + self.B['en']

    @staticmethod
    def gd(a, b):
        return abs(a['gx'] - b['gx']) + abs(a['gy'] - b['gy'])

    @staticmethod
    def mv_of(u):
        return 3 + int(u['spd'] // 4)

    def g_walk(self, x, y):
        g = self.B['grid']
        if x < 0 or y < 0 or x >= g['w'] or y >= g['h']:
            return False
        return D.TUILES[D.CARTE[g['y0'] + y][g['x0'] + x]]['w'] == 1

    def g_occ(self, x, y, except_=None):
        return any(u is not except_ and u['hp'] > 0 and u.get('gx') == x and u.get('gy') == y for u in self.g_all())

    def _bfs(self, sx, sy, passe):
        dist = {(sx, sy): 0}
        prec = {}
        q = deque([(sx, sy)])
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n not in dist and passe(*n):
                    dist[n] = dist[(x, y)] + 1
                    prec[n] = (x, y)
                    q.append(n)
        return dist, prec

    def g_start(self):
        G, B = self.G, self.B
        w, h = VW, VH
        L = G['party'][0]
        x0 = clamp(int(L['px']) - w // 2, 0, D.W - w)
        y0 = clamp(int(L['py']) - h // 2, 0, D.H - h)
        B['grid'] = {'w': w, 'h': h, 'x0': x0, 'y0': y0}
        B['sel'] = None
        B['busy'] = False
        B['moved'] = False
        lx = clamp(int(L['px']) - x0, 0, w - 1)
        ly = clamp(int(L['py']) - y0, 0, h - 1)
        dist, _ = self._bfs(lx, ly, self.g_walk)
        reg = [{'x': x, 'y': y, 'd': abs(x - lx) + abs(y - ly)} for (x, y) in dist]
        used = set()

        def take(l):
            for c in l:
                if (c['x'], c['y']) not in used:
                    used.add((c['x'], c['y']))
                    return c
            return {'x': lx, 'y': ly}
        near = sorted(reg, key=lambda c: c['d'])
        for u in G['party']:
            c = take(near)
            u['gx'], u['gy'] = c['x'], c['y']
        far = [c for c in reg if 5 <= c['d'] <= 9]
        if len(far) < len(B['en']):
            far = sorted(reg, key=lambda c: -c['d'])
        far = sorted(far, key=lambda c: random.random())
        for e in B['en']:
            c = take(far)
            e['gx'], e['gy'] = c['x'], c['y']
        B['sch'] = Ordonnanceur()
        B['act'] = {}
        for u in self.g_all():
            a = {'u': u}
            B['act'][id(u)] = a
            B['sch'].add(a)

    def g_step(self):
        if self.mode != 'battle' or not self.B or not self.B.get('grid'):
            return
        B = self.B
        if self.check_end():
            return
        B['sel'] = None
        a = B['sch'].next()
        n = 0
        while a and a['u']['hp'] <= 0 and n < 60:
            n += 1
            B['sch'].remove(a)
            a = B['sch'].next()
        if not a:
            return
        u = a['u']
        B['cur'] = u
        B['moved'] = False
        if any(u is p for p in self.G['party']):
            self.g_turn(u)
        else:
            self.g_enemy(u)

    def g_turn(self, c):
        B = self.B
        if c.get('assist'):
            self.assist_turn(c)
            return
        B['cur'] = c
        B['sel'] = None
        self.render()
        it = []
        if not B['moved']:
            it.append(('Se déplacer', lambda: self.g_move(c)))
        it.append(('Attaquer', lambda: self.g_targets(c, D.PORTEE['atk'], lambda t: self.do_attack(c, t))))
        it.append(('Compétence', lambda: self.g_skills(c)))
        it.append(('Objet', lambda: self.item_menu(c)))

        def attendre():
            self.say('%s attend.' % c['name'])
            self.after_act()
        it.append(('Attendre', attendre))
        it.append(('Fuir', lambda: self.flee(c)))
        self.menu(it, 'Tour de ' + c['name'])

    def g_targets(self, c, rng, cb):
        B = self.B
        if self.regles_hauteur and rng > 1:
            l = [e for e in B['en'] if e['hp'] > 0 and self.gd(c, e) <= DEP.portee_distance(rng, self.h_unite(c), self.h_unite(e))]
        else:
            l = [e for e in B['en'] if e['hp'] > 0 and self.gd(c, e) <= rng]
        if not l:
            self.say('Aucune cible à portée.')
            self.g_turn(c)
            return

        def pk(e):
            B['sel'] = None
            cb(e)
        B['sel'] = {'t': 'tgt', 'cells': set((e['gx'], e['gy']) for e in l), 'pick': pk}
        B['cx'], B['cy'] = l[0]['gx'], l[0]['gy']
        self.menu([('%s (%d/%d)' % (e['name'], e['hp'], e['mhp']), (lambda e=e: pk(e))) for e in l] + [('Retour', lambda: self.g_turn(c))], 'Cible')

    def g_allies(self, c, rng, cb):
        l = [a for a in self.G['party'] if a['hp'] > 0 and self.gd(c, a) <= rng]
        self.menu([('%s (%d/%d PV)' % (a['name'], a['hp'], a['mhp']), (lambda a=a: cb(a))) for a in l] + [('Retour', lambda: self.g_turn(c))], 'Allié')

    def g_skills(self, c):
        ls = []
        for k in self.CL[c['id']]['sk']:
            s = self.SK[k]
            if s['lv'] > c['lv']:
                continue

            def f(k=k, s=s):
                if c['mp'] < s['mp']:
                    self.say('PM insuffisants.')
                    return
                if s['t'] == 'all':
                    if not any(e['hp'] > 0 and self.gd(c, e) <= D.PORTEE['all'] for e in self.B['en']):
                        self.say('Aucune cible à portée.')
                        return
                    self.cast(c, k)
                elif s['t'] == 'ally':
                    self.g_allies(c, D.PORTEE['heal'], lambda t: self.cast(c, k, t))
                else:
                    self.g_targets(c, D.PORTEE.get(s['k'], 1), lambda t: self.cast(c, k, t))
            ls.append(('%s (%d PM)' % (s['n'], s['mp']), f))
        ls.append(('Retour', lambda: self.g_turn(c)))
        self.menu(ls, 'Compétence')

    def g_reach(self, c, mv):
        if self.regles_terrain == 'tags':
            _, _, fin = self._tags_reach(c, mv)
            return [{'x': x, 'y': y} for (x, y) in fin]
        passe = lambda x, y: self.g_walk(x, y) and not self.g_occ(x, y, c)
        dist, _ = self._bfs(c['gx'], c['gy'], passe)
        return [{'x': x, 'y': y} for (x, y), d in dist.items() if 0 < d <= mv]

    def g_move(self, c):
        B = self.B
        cells = self.g_reach(c, self.mv_of(c))
        B['sel'] = {'t': 'mv', 'cells': set((p['x'], p['y']) for p in cells)}
        B['cx'], B['cy'] = c['gx'], c['gy']
        self.say('Choisissez la case : flèches + Entrée (régie) ou joystick + A (téléphone).')
        self.menu([('Retour', lambda: self.g_turn(c))], 'Déplacement')

    def g_go(self, c, x, y):
        B = self.B
        if not B or not B.get('sel') or B['sel']['t'] != 'mv' or B.get('busy') or (x, y) not in B['sel']['cells']:
            return
        if self.regles_terrain == 'tags':
            _, prec, _ = self._tags_reach(c, self.mv_of(c))
        else:
            passe = lambda a, b: self.g_walk(a, b) and not self.g_occ(a, b, c)
            _, prec = self._bfs(c['gx'], c['gy'], passe)
        path = []
        p = (x, y)
        while p in prec:
            path.append(p)
            p = prec[p]
        path.reverse()
        B['sel'] = None
        B['busy'] = True
        self.clear_menu()

        def go():
            if not self.B or not self.B.get('grid'):
                return
            if not path:
                self.B['busy'] = False
                self.B['moved'] = True
                self.g_turn(c)
                return
            c['gx'], c['gy'] = path.pop(0)
            self.draw()
            self.plus_tard(0.11, go)
        go()

    def g_enemy(self, e):
        B = self.B
        B['cur'] = e
        B['sel'] = None
        self.render()
        hs = sorted([c for c in self.G['party'] if c['hp'] > 0], key=lambda c: self.gd(e, c))
        if not hs:
            self.after_act()
            return
        t = hs[0]

        def end():
            def f():
                if not self.B or not self.B.get('grid'):
                    return
                self.B['cur'] = None
                self.step()
            self.plus_tard(0.5, f)

        def strike():
            if not self.B or not self.B.get('grid'):
                return
            if self.gd(e, t) <= 1:
                d = self.calc(e, t)
                self.evt(type='attaque', uid=e['uid'], cible=t['uid'], k='phys')
                self.hit(t, d)
                self.say(self.narr(e, t, d))
                self.fx(t, d)
                self.render()
            end()
        if self.gd(e, t) <= 1:
            strike()
            return
        if self.regles_terrain == 'tags':
            dist, prec, fin = self._tags_reach(e, self.mv_of(e))
            if fin:
                but = min(fin, key=lambda p: (abs(p[0] - t['gx']) + abs(p[1] - t['gy']), dist[p]))
                if abs(but[0] - t['gx']) + abs(but[1] - t['gy']) < self.gd(e, t):
                    walk = []
                    p = but
                    while p in prec:
                        walk.append(p)
                        p = prec[p]
                    walk.reverse()

                    def go2():
                        if not self.B or not self.B.get('grid'):
                            return
                        if not walk:
                            strike()
                            return
                        e['gx'], e['gy'] = walk.pop(0)
                        self.draw()
                        self.plus_tard(0.11, go2)
                    go2()
                    return
            strike()
            return
        passe = lambda x, y: self.g_walk(x, y) and (not self.g_occ(x, y, e) or (x == t['gx'] and y == t['gy']))
        _, prec = self._bfs(e['gx'], e['gy'], passe)
        chemin = []
        p = (t['gx'], t['gy'])
        if p in prec:
            while p in prec:
                chemin.append(p)
                p = prec[p]
            chemin.reverse()
        walk = []
        for p in chemin[:self.mv_of(e)]:
            if p == (t['gx'], t['gy']):
                break
            walk.append(p)

        def go():
            if not self.B or not self.B.get('grid'):
                return
            if not walk:
                strike()
                return
            e['gx'], e['gy'] = walk.pop(0)
            self.draw()
            self.plus_tard(0.11, go)
        go()

    def g_cursor(self, dx, dy):
        B = self.B
        if not B or not B.get('grid') or not B.get('sel') or B.get('busy'):
            return
        B['cx'] = clamp(B['cx'] + dx, 0, B['grid']['w'] - 1)
        B['cy'] = clamp(B['cy'] + dy, 0, B['grid']['h'] - 1)
        self.draw()

    def g_confirm(self):
        B = self.B
        if not B or not B.get('grid') or not B.get('sel') or B.get('busy'):
            return
        if B['sel']['t'] == 'mv':
            self.g_go(B['cur'], B['cx'], B['cy'])
        elif B['sel']['t'] == 'tgt':
            e = next((e for e in B['en'] if e['hp'] > 0 and e['gx'] == B['cx'] and e['gy'] == B['cy'] and (e['gx'], e['gy']) in B['sel']['cells']), None)
            if e:
                B['sel']['pick'](e)

    def g_pad(self, pid, dx, dy):
        a, b = abs(dx), abs(dy)
        if max(a, b) < .5:
            self.PADG[pid] = 0
            return
        if self.horloge - self.PADG.get(pid, 0) < .22:
            return
        self.PADG[pid] = self.horloge
        if a > b:
            self.g_cursor(1 if dx > 0 else -1, 0)
        else:
            self.g_cursor(0, 1 if dy > 0 else -1)

    # ---------- creation du groupe et titre ----------
    def create_party(self):
        made, custom = [], {}

        def step_race(i):
            self.menu([(r['n'], (lambda r=r: step_class(i, r))) for r in D.RACES] + [('Au hasard', lambda: step_class(i, pick(D.RACES), True))],
                      'Héros %d/3 : race' % (i + 1))

        def step_class(i, r, hasard=False):
            if hasard:
                return step_name(i, r, pick(D.CLASSES))
            self.menu([(c.get('lab') or c['n'], (lambda c=c: step_name(i, r, c))) for c in D.CLASSES], 'Héros %d/3 : classe (%s)' % (i + 1, r['n']))

        def done(i, r, c, nom):
            ident = 'c%x%d' % (int(time.time() * 1000), i)
            tpl, u = D.construire(r['id'], c['id'], nom, ident)
            self._uid(u)
            self.CL[ident] = tpl
            custom[ident] = tpl
            made.append(u)
            self.say('%s : %s %s.' % (nom, r['n'], c['n']))
            if i < 2:
                step_race(i + 1)
            else:
                self.new_game()
                assists = [u for u in self.G['party'] if u.get('assist')]
                for u in assists:
                    r2 = next((x for x in D.RACES if x['n'] == u.get('race')), None)
                    n = 0
                    while r2 and any(m is not u and m['name'] == u['name'] for m in made + assists) and n < 12:
                        n += 1
                        u['name'] = pick(r2['noms'])
                        if u['id'] in self.CL:
                            self.CL[u['id']]['n'] = u['name']
                self.G['party'] = made + assists
                self.G['custom'] = custom
                for u in assists:
                    self.G['custom'][u['id']] = self.CL[u['id']]
                for u in self.G['party']:
                    u['px'], u['py'] = D.VX + .5, D.VY + .5
                self.begin()

        def step_name(i, r, c):
            n1 = pick(r['noms'])
            n2 = pick([x for x in r['noms'] if x != n1])

            def saisir():
                self.saisie = ('Nom du héros ?', lambda v: done(i, r, c, v or n1))
                self.touche()
            self.menu([(n1, lambda: done(i, r, c, n1)), (n2, lambda: done(i, r, c, n2)), ('Saisir un nom', saisir)],
                      'Héros %d/3 : nom (%s %s)' % (i + 1, r['n'], c['n']))
        self.LOG = []
        step_race(0)

    def begin(self):
        G = self.G
        ALC.init(G)
        for k, v in (G.get('custom') or {}).items():
            self.CL[k] = v
        if not isinstance(G.get('mana'), (int, float)):
            G['mana'] = 0
        for u in G['party']:
            if not isinstance(u.get('px'), (int, float)):
                u['px'], u['py'] = G['x'] + .5, G['y'] + .5
            u.setdefault('kind', 'pj')
            self._uid(u)
        self.auto_assign()
        self.LOG = []
        self.say('Explorez librement : joystick du téléphone ou flèches de la régie. Le village soigne et équipe. Aucune quête, à vous de choisir où aller.')
        self.to_map()

    def title(self):
        self.mode = 'title'
        self.G = None
        self.B = None
        self.LOG = []
        self.minuteries = []
        self.PARTY = None
        self.MINIJEUX = {}

        def changer_regime():
            k = list(D.REGIMES)
            self.REGSEL = k[(k.index(self.REGSEL) + 1) % len(k)] if self.REGSEL in k else 'ko'
            self._ecrire_reglage('regime', self.REGSEL)
            self.title()
            self.say(D.REGIMES[self.REGSEL]['d'])

        def rapide():
            self.new_game()
            self.begin()
        def party():
            from .plateaux import PLATEAUX

            def choisir(pid):
                def f():
                    self.new_game()
                    self.begin()
                    self.party_debut(pid)
                return f
            self.menu([('%s (île %d)' % (p['theme'], p['repere']), choisir(p['id'])) for p in PLATEAUX] + [('Retour', self.title)], 'Choisir un plateau')
        def joueurs():
            def choisir(hid):
                def f():
                    self.new_game_joueurs(hid)
                    self.begin()
                return f
            self.menu([('%s (%s, %s)' % (d['nom_complet'], d['joueur'], d['classe']), choisir(d['id'])) for d in D.PERSOS_JOUEURS] + [('Retour', self.title)],
                      'Bêta solo : quel héros joues-tu ?')
        def hoods():
            def choisir(hid):
                def f():
                    self.new_game_hoods(hid)
                    self.begin()
                return f
            self.menu([('%s (%s)' % (d['nom_complet'], ' / '.join(c for c, _ in d['classes'])), choisir(d['id'])) for d in D.HOODS] + [('Retour', self.title)],
                      'Bêta 2.1 solo : quel Hood joues-tu ?')
        def changer_rencontres():
            self.RENC = 'classiques' if self.RENC == 'cour' else 'cour'
            self._ecrire_reglage('rencontres', self.RENC)
            self.title()
            self.say('Rencontres générées par la Cour : faction = enseigne, figure = rang (Proposé).' if self.RENC == 'cour' else 'Rencontres classiques.')
        items = [('Régime : ' + D.REGIMES.get(self.REGSEL, D.REGIMES['ko'])['n'] + ' (changer)', changer_regime),
                 ('Rencontres : ' + ('la Cour (Proposé)' if self.RENC == 'cour' else 'classiques') + ' (changer)', changer_rencontres),
                 ('Bêta 2.1 solo : Robyn & the Hoods', hoods),
                 ('Bêta solo : mes joueurs', joueurs),
                 ('Créer mon groupe', self.create_party), ('Partie rapide (groupe par défaut)', rapide),
                 ('Donjon en 5 cases (jeu de plateau, Proposé)', party)]
        s = self.load()
        if s:
            def continuer():
                self.G = s
                self.begin()
            items.append(('Continuer', continuer))
        self.menu(items, 'Bienvenue')

    # ---------- vues (telephones, regie, scene 3D) ----------
    def _unite_vue(self, c, i=None):
        return {'uid': c.get('uid'), 'n': c['name'], 'k': c.get('kind'), 'g': c.get('g'), 'lv': c.get('lv', 1), 'hp': c['hp'], 'mhp': c['mhp'],
                'mp': c.get('mp', 0), 'mmp': c.get('mmp', 0), 'classe': c.get('classe') or D.CL_BASE.get(c.get('id'), {}).get('n'), 'race': c.get('race'),
                'assist': bool(c.get('assist')), 'tact': TACT.PRESETS[c.get('tact') or 'equilibre']['n'] if c.get('assist') else None,
                'ombre': bool(c.get('ombre')), 'oh': c.get('oh'), 'omax': c.get('omax'), 'wa': c.get('wa', 0), 'wd': c.get('wd', 0)}

    def vue_pad(self, pid):
        with self.verrou:
            p = self.PADS.get(pid)
            me = p['u'] if p else None
            bt = None
            if self.mode == 'battle' and self.B and self.B.get('cur') and self.G and any(self.B['cur'] is u for u in self.G['party']):
                cur = next(i for i, u in enumerate(self.G['party']) if u is self.B['cur'])
                bt = {'cur': cur, 'title': self.MENUTITLE, 'items': [i[0] for i in self.MENU], 'grille': bool(self.B.get('grid') and self.B.get('sel'))}
            u = self.G['party'][me] if (self.G and me is not None and me < len(self.G['party'])) else None
            return {'mode': self.mode, 'me': me, 'unit': self._unite_vue(u) if u else None, 'battle': bt, 'donne': self.vue_donne(u),
                    'minijeu': self.MINIJEUX.get(me) if me is not None else None,
                    'donjon5': self.PARTY.vue(me) if (self.PARTY and self.mode == 'party') else None,
                    'mana': self.G['mana'] if (self.G and abs(self.G['mana']) >= MANA_REVEAL) else None,
                    'log': self.LOG[-3:], 'v': self.version}

    def vue_donne(self, u=None, tout=False):
        """Ce qu'on montre de La Donne. Un joueur ne voit que SA main (CLAUDE.md, regle 5) ; la TV ne voit que le tapis."""
        if not self.G or not self.LD['on']:
            return None
        D_ = self.DONNE
        r = {'table': [self._carte_vue(k) for k in self.ld_terrain_table()], 'sr': self.LD.get('sr', 2)}
        if D_:
            p = self.ld_eng().palier(D_['atout'])
            c = D_['c']
            main_c = self.ld_deck(c)['main']
            r.update({'joueur': c['name'], 'atout': D_['atout'], 'palier': p['nom'], 'requis': p['req'], 'sr': D_['sr'], 'phase': D_['phase'],
                      'tapis': [self._carte_vue(k) for k in main_c if k['id'] in D_['propres']],
                      'soutien': [dict(self._carte_vue(k), de=s['de']) for s in D_['soutien'] for x in self.G['party'] if x['name'] == s['de']
                                  for k in self.ld_deck(x)['main'] if k['id'] == s['id']],
                      'nb_main': len(main_c), 'dos': self.image_dos(c['name'], (D.caracs(c) and ordre_enseignes(D.caracs(c))[0]))})
            r['moi_actif'] = u is c
            r['je_soutiens'] = bool(u is not None and u is not c and u in self.ld_allies(c))
        if u is not None and u['hp'] > 0:
            dk = self.ld_deck(u)
            pris = set(D_['propres']) | {s['id'] for s in D_['soutien']} if D_ else set()
            r['main'] = [dict(self._carte_vue(k), choisie=k['id'] in pris) for k in dk['main']]
            r['pioche'] = len(dk['pioche'])
        return r

    def skin_de(self, nom):
        return ((self.G or {}).get('skins') or {}).get(nom, 'base')

    def image_carte(self, k):
        """Nom de l'image d'une carte : terrain, ou face du deck avec la skin de son proprietaire."""
        if k.get('terrain') or k.get('enseigne') == 'Terrain':
            return 'C_Terrain_' + k['id'].split(':')[-1]
        if k.get('totem'):
            return 'C_Dos'
        skin = self.skin_de(k['id'].split(':')[0])
        if skin != 'base':
            return 'S_%s_%s_%d' % (skin, k['enseigne'], k['valeur'])
        return 'C_%s_%d' % (k['enseigne'], k['valeur'])

    def image_dos(self, nom, enseigne=None):
        skin = self.skin_de(nom)
        if skin == 'base':
            return 'C_Dos'
        if enseigne and skin in SKINS_DOS_ENSEIGNE and enseigne in SKINS_DOS_ENSEIGNE[skin]:
            return 'S_%s_Dos_%s' % (skin, enseigne)
        return 'S_%s_Dos' % skin if skin in SKINS_DOS else 'C_Dos'

    def _carte_vue(self, k):
        return {'id': k['id'], 'v': k['valeur'], 'e': k['enseigne'], 'nom': k.get('nom'), 'duree': k.get('duree'), 'img': self.image_carte(k)}

    def vue_mj(self):
        with self.verrou:
            G = self.G
            return {'mode': self.mode, 'v': self.version, 'log': self.LOG[-12:], 'title': self.MENUTITLE, 'menu': [i[0] for i in self.MENU],
                    'party': [self._unite_vue(c) for c in G['party']] if G else [],
                    'en': [self._unite_vue(e) for e in self.B['en']] if self.B else [],
                    'cur': self.B['cur'].get('uid') if self.B and self.B.get('cur') else None,
                    'gold': G['gold'] if G else 0, 'inv': G['inv'] if G else {}, 'ing': G.get('ing', {}) if G else {},
                    'mana': G['mana'] if (G and self.mana_seen()) else None, 'rejet': G.get('rejet', 0) if G else 0,
                    'regime': D.REGIMES.get(self.reg() if G else self.REGSEL, {}).get('n'), 'vue': self.VIEW,
                    'profil': self.profil.courant, 'profils': [[k, v['label'], v['pegi']] for k, v in PROFILS.items()],
                    'gm': self.gm_boutons(), 'ld': self.LD['on'],
                    'donne': self.vue_donne(self.DONNE['c'] if self.DONNE else None),
                    'minijeux': [[self.G['party'][i]['name'], e['jeu']] for i, e in self.MINIJEUX.items()] if G else [],
                    'mini_res': self.MJ_RESULTATS[-6:],
                    'donjon5': self.PARTY.vue() if (self.PARTY and self.mode == 'party') else None,
                    'skins': SKINS_DECK, 'skin_de': [self.skin_de(c['name']) for c in G['party']] if G else [],
                    'pads': [{'id': k, 'n': p['n'], 'u': p['u']} for k, p in self.PADS.items()],
                    'saisie': self.saisie[0] if self.saisie else None, 'url': self.net_url,
                    'grille': bool(self.B and self.B.get('grid') and self.B.get('sel')),
                    'lieu': (G or {}).get('lieu'), 'pos': [G['x'], G['y']] if G else None}

    def entree(self, source, m):
        """Appele depuis le fil du serveur : on met en file, le moteur traite au prochain tick."""
        self.entrees.append((source, m))
