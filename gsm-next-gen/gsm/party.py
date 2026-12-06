# -*- coding: utf-8 -*-
"""Mode Party du G.S.M. Next Gen (facon « Mario Party ») : mode a part, hors ligne, dans le pack de base.

Regles reprises du principe Mario Party ; tout reste « Propose » tant que Samir n'a pas valide :
- un plateau en boucle de 24 cases : bleue (+3 pieces), rouge (-3 pieces), une etoile placee sur une case ;
- chaque joueur, a son tour, lance le de (1 a 10) depuis son telephone et avance case par case ;
- passer sur l'etoile avec 20 pieces ou plus l'achete (20 pieces), puis l'etoile change de case ;
- quand tout le monde a joue, mini-jeu pour tous sur les telephones (Recolte, Timing) : le meilleur score gagne 10 pieces ;
- apres le dernier tour : classement par etoiles, puis par pieces.
Le moteur fait autorite ; l'ecran (TV) et les telephones ne font qu'afficher."""
import random

NB_CASES = 24
PIECES_DEPART = 10
PRIX_ETOILE = 20
GAIN_BLEUE, PERTE_ROUGE, GAIN_MINIJEU = 3, 3, 10
DE_MAX = 10
TOURS = 10
DUREE_MINIJEU = 75.0       # au-dela, les telephones qui n'ont pas repondu comptent pour 0
MINIJEUX = ['recolte', 'timing']


def plateau(graine=0):
    """24 cases : une sur quatre rouge, le reste bleu (proportion des plateaux Mario Party)."""
    r = random.Random(graine)
    cases = ['bleue'] * NB_CASES
    for i in r.sample(range(1, NB_CASES), 6):
        cases[i] = 'rouge'
    return cases


class Party:
    def __init__(self, moteur, joueurs, tours=TOURS, graine=None):
        self.m = moteur
        self.r = random.Random(graine)
        self.cases = plateau(self.r.randrange(1 << 30))
        self.j = [{'i': i, 'nom': moteur.G['party'][i]['name'], 'pos': 0, 'pieces': PIECES_DEPART, 'etoiles': 0} for i in joueurs]
        self.tour, self.tours = 1, tours
        self.actif = 0
        self.phase = 'de'          # de, avance, minijeu, fin
        self.de = None
        self.etoile = self.nouvelle_etoile()
        self.reste = 0
        self.mini = None           # {'jeu', 'scores': {i: score}, 't0'}
        self.n_mini = 0

    # ----- outils -----
    def nouvelle_etoile(self):
        occupees = {j['pos'] for j in self.j}
        libres = [k for k in range(1, NB_CASES) if k not in occupees and k != getattr(self, 'etoile', -1)]
        return self.r.choice(libres)

    def joueur(self):
        return self.j[self.actif]

    def say(self, t):
        self.m.say(t)

    # ----- tour d'un joueur -----
    def lancer(self, i):
        """Le joueur i (index du heros) lance le de, depuis son telephone ou la regie."""
        if self.phase != 'de' or self.joueur()['i'] != i:
            return False
        self.de = self.r.randint(1, DE_MAX)
        self.reste = self.de
        self.phase = 'avance'
        self.m.evt(type='party_de', uid=self.m.G['party'][i].get('uid'), de=self.de)
        self.say('%s lance le dé : %d.' % (self.joueur()['nom'], self.de))
        self.m.plus_tard(0.6, self.pas)
        return True

    def pas(self):
        if self.phase != 'avance':
            return
        J = self.joueur()
        J['pos'] = (J['pos'] + 1) % NB_CASES
        self.reste -= 1
        if J['pos'] == self.etoile:
            if J['pieces'] >= PRIX_ETOILE:
                J['pieces'] -= PRIX_ETOILE
                J['etoiles'] += 1
                self.m.evt(type='party_etoile', uid=self.m.G['party'][J['i']].get('uid'))
                self.say('%s achète une étoile ! (%d étoile%s)' % (J['nom'], J['etoiles'], 's' if J['etoiles'] > 1 else ''))
                self.etoile = self.nouvelle_etoile()
            else:
                self.say("%s passe sur l'étoile mais n'a que %d pièces (il en faut %d)." % (J['nom'], J['pieces'], PRIX_ETOILE))
        self.m.touche()
        if self.reste > 0:
            self.m.plus_tard(0.35, self.pas)
        else:
            self.m.plus_tard(0.4, self.arrivee)

    def arrivee(self):
        J = self.joueur()
        c = self.cases[J['pos']]
        if c == 'bleue':
            J['pieces'] += GAIN_BLEUE
            self.say('%s : case bleue, +%d pièces.' % (J['nom'], GAIN_BLEUE))
        elif c == 'rouge':
            perte = min(PERTE_ROUGE, J['pieces'])
            J['pieces'] -= perte
            self.say('%s : case rouge, -%d pièces.' % (J['nom'], perte))
        self.m.evt(type='party_case', uid=self.m.G['party'][J['i']].get('uid'), case=c)
        self.de = None
        self.actif += 1
        if self.actif >= len(self.j):
            self.lancer_minijeu()
        else:
            self.phase = 'de'
            self.say("À %s de lancer le dé." % self.joueur()['nom'])
        self.m.touche()

    # ----- mini-jeu de fin de tour -----
    def lancer_minijeu(self):
        self.phase = 'minijeu'
        jeu = MINIJEUX[(self.tour - 1) % len(MINIJEUX)]
        self.n_mini += 1
        self.mini = {'jeu': jeu, 'scores': {}, 't0': self.m.horloge, 'n': self.n_mini}
        for J in self.j:
            self.m.MINIJEUX[J['i']] = {'id': 'p%d-%d' % (self.n_mini, J['i']), 'jeu': jeu, 'params': dict(self.m.MINIJEUX_PARAMS.get(jeu, {}))}
        self.say('Mini-jeu pour tous : %s ! Sur vos téléphones.' % self.m.MINIJEUX_TEL[jeu])
        n = self.n_mini
        self.m.plus_tard(DUREE_MINIJEU, lambda: self.fin_minijeu(n))

    def resultat(self, i, score):
        if self.phase != 'minijeu' or not self.mini:
            return
        self.mini['scores'][i] = score
        if all(J['i'] in self.mini['scores'] for J in self.j):
            self.fin_minijeu(self.mini['n'])

    def fin_minijeu(self, n):
        if self.phase != 'minijeu' or not self.mini or self.mini['n'] != n:
            return
        for J in self.j:
            self.mini['scores'].setdefault(J['i'], 0)
            self.m.MINIJEUX.pop(J['i'], None)
        meilleur = max(self.mini['scores'].values())
        gagnants = [J for J in self.j if meilleur > 0 and self.mini['scores'][J['i']] == meilleur]
        for J in gagnants:
            J['pieces'] += GAIN_MINIJEU
        if gagnants:
            self.say('Mini-jeu gagné par %s : +%d pièces.' % (', '.join(J['nom'] for J in gagnants), GAIN_MINIJEU))
        else:
            self.say('Mini-jeu : personne ne marque.')
        self.mini = None
        if self.tour >= self.tours:
            self.fin()
        else:
            self.tour += 1
            self.actif = 0
            self.phase = 'de'
            self.say('Tour %d/%d. À %s de lancer le dé.' % (self.tour, self.tours, self.joueur()['nom']))
        self.m.touche()

    # ----- fin -----
    def classement(self):
        return sorted(self.j, key=lambda J: (-J['etoiles'], -J['pieces']))

    def fin(self):
        self.phase = 'fin'
        c = self.classement()
        self.say('Fin de la partie ! Vainqueur : %s (%d étoile%s, %d pièces).' % (c[0]['nom'], c[0]['etoiles'], 's' if c[0]['etoiles'] > 1 else '', c[0]['pieces']))
        self.m.evt(type='party_fin', uid=self.m.G['party'][c[0]['i']].get('uid'))
        self.m.party_fin_menu()

    def vue(self, me=None):
        return {'cases': self.cases, 'etoile': self.etoile, 'tour': self.tour, 'tours': self.tours, 'phase': self.phase, 'de': self.de,
                'actif': self.joueur()['i'] if self.phase in ('de', 'avance') else None,
                'joueurs': [{'i': J['i'], 'nom': J['nom'], 'pos': J['pos'], 'pieces': J['pieces'], 'etoiles': J['etoiles']} for J in self.j],
                'a_moi': me is not None and self.phase == 'de' and self.joueur()['i'] == me,
                'classement': [J['nom'] for J in self.classement()] if self.phase == 'fin' else None,
                'jeu': self.mini['jeu'] if self.mini else None}
