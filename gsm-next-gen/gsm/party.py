# -*- coding: utf-8 -*-
"""Mode Party du G.S.M. Next Gen : le « donjon en 5 cases » en jeu de plateau facon Rogue Legend (mode a part, hors ligne, pack de base).

1 plateau = 1 quete principale (les 5 etapes de Johnn Four) + quetes secondaires + PNJ, une thematique par ile (plateaux.py).

Sources de Samir (Drive) :
- « Resonance Onirique » : chaque session suit le donjon en 5 salles de Johnn Four ; les donjons se revelent carte par carte ;
  quatre piles Salle / Defi / Loot / Destin, cartes 2 a 10 des 4 couleurs classiques (pique, coeur, carreau, trefle) :
  la couleur dit de quoi il s'agit, le chiffre l'ampleur ; un 2 fait monter le Rejet.
- systeme de jeu : le donjon en 5 salles decline en 5 a 10 « cases » ; les salles ne sont pas ordonnees, on les tire (cartes Salle).
Ce qui n'est pas ecrit dans ces sources reste « Propose » (bloc PROPOSE ci-dessous) et attend la validation de Samir.
Le moteur fait autorite ; la TV et les telephones ne font qu'afficher."""
import random

COULEURS = ['pique', 'coeur', 'carreau', 'trefle']
SYMBOLE = {'pique': 'pique', 'coeur': 'coeur', 'carreau': 'carreau', 'trefle': 'trèfle'}

# Les 5 salles de Johnn Four (etapes du donjon)
ETAPES = ["L'entrée et le gardien", 'Énigme ou défi de jeu de rôle', 'Piège, surprise ou contretemps',
          'Le climax, conflit ou bataille', 'Récompense, révélation ou retournement']

# Tableau « Les quatre piles » (Resonance Onirique), tel quel
SENS = {
    'salle': {'pique': 'arène, ossuaire', 'coeur': 'sanctuaire, salle des miroirs', 'carreau': 'atelier, bibliothèque', 'trefle': 'pont, escalier, repaire'},
    'defi': {'pique': 'force', 'coeur': 'présence', 'carreau': 'logique', 'trefle': 'agilité'},
    'loot': {'pique': 'arme ou armure', 'coeur': 'potion ou objet magique', 'carreau': 'or, matériaux, savoir', 'trefle': 'outil, clé'},
    'destin': {'pique': 'menace armée', 'coeur': 'présence féerique', 'carreau': 'mécanisme, effondrement', 'trefle': 'terrain instable, piège'},
}
DEUX = {'salle': 'salle instable', 'defi': 'Défi piégé par le Rejet', 'loot': 'objet maudit', 'destin': 'sursaut du Rejet'}
NOM_PILE = {'salle': 'Salle', 'defi': 'Défi', 'loot': 'Loot', 'destin': 'Destin'}


def dd(v):
    return {3: 10, 4: 10, 5: 13, 6: 13, 7: 15, 8: 15, 9: 18, 10: 20}.get(v)


def rarete(v):
    return {3: 'commun', 4: 'commun', 5: 'peu commun', 6: 'peu commun', 7: 'rare', 8: 'rare', 9: 'très rare', 10: 'légendaire'}.get(v)


def gravite(v):
    return {3: 'mineur', 4: 'mineur', 5: 'notable', 6: 'notable', 7: 'sérieux', 8: 'sérieux', 9: 'bouleversement', 10: 'bouleversement'}.get(v)


# ----- PROPOSE (pas dans les sources de Samir) -----
# Deplacement facon Rogue Legend, mais sans de (le Marchereve rejette les des) : on tire une carte du Deck de la fortune,
# on avance de valeur // 2 cases (1 a 5), un 2 ne fait pas avancer et fait monter le Rejet ; on s'arrete sur chaque etape.
# Chemin de 20 cases : 5 etapes (cases 4, 8, 12, 16, 20) + Defi x4, Loot x3, Destin x3, PNJ x2, Quete x2, Repos x1.
# Quete secondaire : acceptee sur une case Quete, accomplie quand le groupe tire un Loot de sa couleur (Loot bonus).
# Repos : chaque heros reprend 25 % de ses PV.
# Le Defi se joue en mini-jeu sur tous les telephones, choisi par le profil de la carte (force, presence : Recolte ;
# logique, agilite : Timing, en attendant Memoire et Sequence) ; palier exige selon le chiffre ;
# l'equipe reussit si au moins un joueur l'atteint ; reussite : carte Loot ; echec : carte Destin ;
# le MJ decide des effets du Loot et du Destin.
MINIJEU_PROFIL = {'force': 'recolte', 'présence': 'recolte', 'logique': 'timing', 'agilité': 'timing', 'piège': 'timing'}
DUREE_MINIJEU = 75.0


def palier_requis(v):
    return 3 if v in (2, 9, 10) else 2 if v in (7, 8) else 1


class Pile:
    """Une pile de 36 cartes (2 a 10, 4 couleurs), melangee, avec defausse."""

    def __init__(self, nom, r):
        self.nom, self.r = nom, r
        self.defausse = []
        self.cartes = [{'c': c, 'v': v} for c in COULEURS for v in range(2, 11)]
        self.r.shuffle(self.cartes)

    def piocher(self):
        if not self.cartes:
            self.cartes, self.defausse = self.defausse, []
            self.r.shuffle(self.cartes)
        c = self.cartes.pop()
        self.defausse.append(c)
        return dict(c, pile=self.nom)


def lire(carte):
    """Texte d'une carte selon le tableau des quatre piles."""
    p, c, v = carte['pile'], carte['c'], carte['v']
    nom = '%s %d de %s' % (NOM_PILE[p], v, SYMBOLE[c])
    if v == 2:
        return '%s : %s' % (nom, DEUX[p])
    if p == 'salle':
        return '%s : %s, taille et population %d' % (nom, SENS[p][c], v)
    if p == 'defi':
        return '%s : %s, DD %d' % (nom, SENS[p][c], dd(v))
    if p == 'loot':
        return '%s : %s, %s' % (nom, SENS[p][c], rarete(v))
    return '%s : %s, %s' % (nom, SENS[p][c], gravite(v))


class Party:
    """Le groupe avance sur le plateau d'une ile, carte apres carte."""
    LONGUEUR = 20
    ETAPES_POS = [3, 7, 11, 15, 19]
    AUTRES = ['defi'] * 4 + ['loot'] * 3 + ['destin'] * 3 + ['pnj'] * 2 + ['quete'] * 2 + ['repos']

    def __init__(self, moteur, joueurs, plateau='naufrage', graine=None):
        from .plateaux import plateau as trouver
        self.m = moteur
        self.r = random.Random(graine)
        self.P = trouver(plateau)
        self.piles = {k: Pile(k, self.r) for k in ('fortune', 'salle', 'defi', 'loot', 'destin')}
        autres = list(self.AUTRES)
        self.r.shuffle(autres)
        self.chemin = []
        for k in range(self.LONGUEUR):
            self.chemin.append({'type': 'etape', 'etape': self.ETAPES_POS.index(k)} if k in self.ETAPES_POS else {'type': autres.pop()})
        self.j = [{'i': i, 'nom': moteur.G['party'][i]['name']} for i in joueurs]
        self.actif = 0
        self.pos = -1                   # -1 : devant la premiere case
        self.vu = [None] * self.LONGUEUR   # ce qui s'est passe sur chaque case (texte)
        self.etape_faite = 0
        self.phase = 'tirer'            # tirer, avance, defi, fin
        self.carte = None
        self.reste = 0
        self.butin, self.destins = [], []
        self.en_cours, self.finies = [], []
        self.pnj_k = self.quete_k = 0
        self.mini = None
        self.n_mini = 0

    # ----- outils -----
    @property
    def n(self):
        return self.LONGUEUR

    def joueur(self):
        return self.j[self.actif % len(self.j)]

    def say(self, t):
        self.m.say(t)

    def rejet(self):
        if self.m.G is not None:
            self.m.G['rejet'] = self.m.G.get('rejet', 0) + 1
            self.say('Le 2 fait monter le Rejet (%d).' % self.m.G['rejet'])

    def tour_suivant(self):
        self.actif = (self.actif + 1) % len(self.j)
        self.phase = 'tirer'
        self.say('À %s de tirer une carte.' % self.joueur()['nom'])
        self.m.touche()

    # ----- deplacement -----
    def tirer(self, i=None):
        if self.phase != 'tirer' or (i is not None and self.joueur()['i'] != i):
            return False
        c = self.piles['fortune'].piocher()
        self.carte = c
        self.m.evt(type='d5_carte', v=c['v'])
        if c['v'] == 2:
            self.say('%s tire un 2 de %s : on ne bouge pas.' % (self.joueur()['nom'], SYMBOLE[c['c']]))
            self.rejet()
            self.tour_suivant()
            return True
        prochaine = self.ETAPES_POS[self.etape_faite]
        self.reste = min(c['v'] // 2, prochaine - self.pos)
        self.say('%s tire un %d de %s : %d case%s.' % (self.joueur()['nom'], c['v'], SYMBOLE[c['c']], self.reste, 's' if self.reste > 1 else ''))
        self.phase = 'avance'
        self.m.plus_tard(0.6, self.pas)
        return True

    def pas(self):
        if self.phase != 'avance':
            return
        self.pos += 1
        self.reste -= 1
        self.m.touche()
        if self.reste > 0:
            self.m.plus_tard(0.45, self.pas)
        else:
            self.m.plus_tard(0.4, self.arrivee)

    # ----- effet de la case -----
    def arrivee(self):
        case = self.chemin[self.pos]
        t = case['type']
        if t == 'etape':
            k = case['etape']
            salle = self.piles['salle'].piocher()
            self.say('Quête principale, étape %d/5 (%s) : %s.' % (k + 1, ETAPES[k], self.P['quete']['etapes'][k]))
            self.say(lire(salle) + '.')
            if salle['v'] == 2:
                self.rejet()
            self.vu[self.pos] = self.P['quete']['etapes'][k]
            return self.lancer_defi()
        if t == 'defi':
            return self.lancer_defi()
        if t == 'loot':
            self.gagner_loot()
        elif t == 'destin':
            self.subir_destin()
        elif t == 'pnj':
            p = self.P['pnj'][self.pnj_k % len(self.P['pnj'])]
            self.pnj_k += 1
            self.vu[self.pos] = 'PNJ : ' + p['nom']
            self.m.evt(type='d5_pnj')
            self.say('Rencontre : %s, %s. Le MJ joue la scène.' % (p['nom'], p['role']))
        elif t == 'quete':
            if self.quete_k < len(self.P['secondaires']):
                q = dict(self.P['secondaires'][self.quete_k])
                self.quete_k += 1
                self.en_cours.append(q)
                self.vu[self.pos] = 'Quête : ' + q['titre']
                self.say('Quête secondaire de %s : %s (accomplie avec un Loot de %s).' % (q['pnj'], q['titre'], SYMBOLE[q['couleur']]))
            else:
                self.vu[self.pos] = 'Plus de quête ici'
                self.say("Plus de quête secondaire sur ce plateau.")
        elif t == 'repos':
            for J in self.j:
                u = self.m.G['party'][J['i']]
                u['hp'] = min(u['mhp'], u['hp'] + max(1, u['mhp'] // 4))
            self.vu[self.pos] = 'Repos'
            self.say('Repos : chacun reprend des forces (+25 % des PV).')
        self.tour_suivant()

    def gagner_loot(self):
        c = self.piles['loot'].piocher()
        self.butin.append(c)
        self.vu[self.pos] = lire(c)
        self.say(lire(c) + '.')
        if c['v'] == 2:
            self.rejet()
            return
        for q in list(self.en_cours):
            if q['couleur'] == c['c']:
                self.en_cours.remove(q)
                self.finies.append(q)
                bonus = self.piles['loot'].piocher()
                self.butin.append(bonus)
                self.say('Quête secondaire accomplie : %s ! Récompense de %s : %s.' % (q['titre'], q['pnj'], lire(bonus)))
                self.m.evt(type='d5_issue', ok=True)
                break

    def subir_destin(self):
        c = self.piles['destin'].piocher()
        self.destins.append(c)
        self.vu[self.pos] = lire(c)
        self.say(lire(c) + '. Le MJ en décide les effets.')
        if c['v'] == 2:
            self.rejet()

    # ----- epreuve (mini-jeu sur les telephones) -----
    def lancer_defi(self):
        defi = self.piles['defi'].piocher()
        self.say(lire(defi) + '.')
        if defi['v'] == 2:
            self.rejet()
        profil = 'piège' if defi['v'] == 2 else SENS['defi'][defi['c']]
        jeu = MINIJEU_PROFIL[profil]
        self.phase = 'defi'
        self.n_mini += 1
        self.mini = {'jeu': jeu, 'paliers': {}, 'n': self.n_mini, 'requis': palier_requis(defi['v']), 'defi': lire(defi)}
        for J in self.j:
            self.m.MINIJEUX[J['i']] = {'id': 'd%d-%d' % (self.n_mini, J['i']), 'jeu': jeu, 'params': dict(self.m.MINIJEUX_PARAMS.get(jeu, {}))}
        self.say("Épreuve sur vos téléphones : %s, palier %d exigé (il suffit qu'un joueur l'atteigne)." % (self.m.MINIJEUX_TEL[jeu], self.mini['requis']))
        n = self.n_mini
        self.m.plus_tard(DUREE_MINIJEU, lambda: self.fin_minijeu(n))
        self.m.touche()

    def resultat(self, i, palier):
        if self.phase != 'defi' or not self.mini:
            return
        self.mini['paliers'][i] = palier
        if all(J['i'] in self.mini['paliers'] for J in self.j):
            self.fin_minijeu(self.mini['n'])

    def fin_minijeu(self, n):
        if self.phase != 'defi' or not self.mini or self.mini['n'] != n:
            return
        for J in self.j:
            self.m.MINIJEUX.pop(J['i'], None)
        meilleur = max(self.mini['paliers'].values(), default=0)
        ok = meilleur >= self.mini['requis']
        self.say('Épreuve %s (palier %d sur %d).' % ('réussie' if ok else 'ratée', meilleur, self.mini['requis']))
        self.m.evt(type='d5_issue', ok=ok)
        etape = self.chemin[self.pos]['type'] == 'etape'
        if ok:
            self.gagner_loot()
        else:
            self.subir_destin()
        if etape:
            self.vu[self.pos] = self.P['quete']['etapes'][self.chemin[self.pos]['etape']] + (' : réussie' if ok else ' : ratée')
            self.etape_faite += 1
        self.mini = None
        if self.etape_faite >= 5:
            return self.fin()
        self.tour_suivant()

    def fin(self):
        self.phase = 'fin'
        self.say('%s : quête principale terminée ! %d Loot, %d Destin, %d quête%s secondaire%s accomplie%s.' % (
            self.P['quete']['titre'], len(self.butin), len(self.destins), len(self.finies), *(('s',) * 3 if len(self.finies) > 1 else ('',) * 3)))
        self.m.evt(type='d5_fin')
        self.m.touche()
        self.m.party_fin_menu()

    # ----- vue -----
    def vue(self, me=None):
        cases = [{'type': c['type'], 'etape': c.get('etape'), 'vu': self.vu[k]} for k, c in enumerate(self.chemin)]
        return {'plateau': self.P['theme'], 'titre': self.P['quete']['titre'], 'couleur': self.P['couleur'], 'n': self.n,
                'pos': self.pos, 'phase': self.phase, 'cases': cases, 'etape': self.etape_faite,
                'prochaine': ETAPES[self.etape_faite] if self.etape_faite < 5 else None,
                'prochaine_txt': self.P['quete']['etapes'][self.etape_faite] if self.etape_faite < 5 else None,
                'carte': ('%d de %s' % (self.carte['v'], SYMBOLE[self.carte['c']])) if self.carte else None,
                'joueurs': [{'i': J['i'], 'nom': J['nom']} for J in self.j],
                'actif': self.joueur()['i'] if self.phase == 'tirer' else None,
                'a_moi': me is not None and self.phase == 'tirer' and self.joueur()['i'] == me,
                'jeu': self.mini['jeu'] if self.mini else None, 'requis': self.mini['requis'] if self.mini else None,
                'defi': self.mini['defi'] if self.mini else None,
                'en_cours': [q['titre'] + ' (' + q['pnj'] + ', Loot de ' + SYMBOLE[q['couleur']] + ')' for q in self.en_cours],
                'finies': [q['titre'] for q in self.finies],
                'butin': [lire(c) for c in self.butin], 'destins': [lire(c) for c in self.destins],
                'rejet': (self.m.G or {}).get('rejet', 0)}
