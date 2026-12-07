"""Generateur de donjons de la Marcherêve (mode jeu de role, hors plateau).

Sources de Samir (Drive « Resonance Onirique », reprises dans party.py) :
- chaque donjon suit le donjon en 5 salles de Johnn Four ; il se revele carte par carte ;
- quatre piles Salle / Defi / Loot / Destin, cartes 2 a 10 des 4 couleurs classiques ;
  la couleur dit de quoi il s'agit, le chiffre l'ampleur ; un 2 fait monter le Rejet ;
- les salles ne sont pas ordonnees : on les tire (cartes Salle).
Ennemis : generateur de la Cour (cour.py : faction = enseigne, figure = rang, Deniers neutres).

PROPOSE (a valider par Samir) :
- etape 1 (entree et gardien) = combat ; etape 2 (defi) = carte Defi, resolue en tirant une carte du Deck de la fortune
  (reussite si sa valeur atteint celle du Defi ; un 2 = echec et Rejet) ; reussite -> carte Loot, echec -> carte Destin ;
- etape 3 (piege, contretemps) = carte Destin : menace armee (pique) = combat, sinon degats selon la gravite ;
- etape 4 (climax) = combat mene par une figure de la Cour ; etape 5 (recompense) = carte Loot ;
- effets du Loot : pique = +1 arme, coeur = potions ou ether, carreau = or, trefle = potions (outil, cle).
"""
import random

from . import cour as COUR
from .party import Pile, lire, ETAPES

DEGATS_GRAVITE = {'mineur': .1, 'notable': .2, 'sérieux': .3, 'bouleversement': .4}


class Donjon:
    def __init__(self, zone=1, graine=None):
        self.r = random.Random(graine)
        self.zone = zone
        self.piles = {k: Pile(k, self.r) for k in ('fortune', 'salle', 'defi', 'loot', 'destin')}
        # 5 salles tirees, une par etape de Johnn Four
        self.salles = [self.piles['salle'].piocher() for _ in ETAPES]
        self.etape = 0
        self.journal = []

    def nom_salle(self, i):
        return lire(self.salles[i])

    def titre(self):
        return 'Donjon de la Marcherêve, salle %d/5' % (self.etape + 1)

    def rencontre(self, chef=False):
        en = COUR.rencontre(min(3, self.zone + (1 if chef else 0)), self.r)
        if chef and not any(e.get('figure') for e in en):
            tous = list(COUR.srd().values())
            ens = en[0]['enseigne']
            fp_max = COUR.FP_ZONE[min(3, self.zone)] * 2
            chefs = [f for f in tous if COUR.enseigne(f) == ens and 0 < float(f.get('challenge_rating') or 0) <= fp_max]
            if chefs:
                en = [COUR.vers_gsm(max(chefs, key=lambda f: float(f['challenge_rating'])), chef=True)] + en[:2]
        return en

    def defi(self):
        """Carte Defi resolue par le Deck de la fortune. Renvoie (carte defi, carte tiree, reussite, rejet)."""
        d = self.piles['defi'].piocher()
        f = self.piles['fortune'].piocher()
        rejet = (d['v'] == 2) + (f['v'] == 2)
        ok = f['v'] != 2 and d['v'] != 2 and f['v'] >= d['v']
        return d, f, ok, rejet

    def loot(self):
        return self.piles['loot'].piocher()

    def destin(self):
        return self.piles['destin'].piocher()


def appliquer_loot(G, carte):
    """Effet d'une carte Loot sur la partie. Renvoie le texte."""
    c, v = carte['c'], carte['v']
    if v == 2:
        return 'Objet maudit : il se dissout entre vos doigts.'
    q = 1 + v // 4
    if c == 'pique':
        h = max(G['party'], key=lambda u: u['atk'])
        h['wa'] = min(5, h.get('wa', 0) + 1)
        h['atk'] += 1
        return '%s gagne +1 à son arme.' % h['name']
    if c == 'coeur':
        if v >= 7:
            G['inv']['ether'] = G['inv'].get('ether', 0) + 1
            return '1 éther.'
        G['inv']['potion'] = G['inv'].get('potion', 0) + q
        return '%d potion(s).' % q
    if c == 'carreau':
        G['gold'] += v * 10
        return '%d or.' % (v * 10)
    G['inv']['potion'] = G['inv'].get('potion', 0) + q
    return 'Un outil utile : %d potion(s).' % q
