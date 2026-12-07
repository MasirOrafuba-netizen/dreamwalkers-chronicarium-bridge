"""Generateur de rencontres par la Cour (REGLES.md §8, decisions de Samir du 07/12/2026).

Regles de Samir appliquees :
- les figures sont des PNJ, jamais dans les decks des joueurs ; la figure est le rang (le niveau) du PNJ ;
- les factions de la Cour suivent les 6 enseignes du §1 ;
- les Deniers sont les PNJ neutres, les commercants : jamais tires comme ennemis.

PROPOSE (a valider par Samir, tout est regle ici, en un seul endroit) :
- source : les 334 monstres du SRD 5.1 (CC-BY 4.0) deja dans le projet ;
- faction (enseigne) d'un monstre = sa meilleure caracteristique, selon le §1 (FOR Epees, DEX Batons, CON Boucliers,
  INT Deniers, SAG Parchemins, CHA Coupes) ;
- rang (figure) selon le Facteur de puissance SRD : Valet <= 1, Cavalier <= 3, Dame <= 6, Roi <= 10, As au-dela
  (ordre des figures repris de REGLES.md §8) ;
- une rencontre = 1 a 3 monstres de la meme faction, parfois menes par une figure plus forte de cette faction ;
- conversion des chiffres SRD vers l'echelle G.S.M. (formules ci-dessous).
"""
import random

from . import bestiaire_srd as SRD

STAT_ENSEIGNE = (('strength', 'Épées'), ('dexterity', 'Bâtons'), ('constitution', 'Boucliers'),
                 ('intelligence', 'Deniers'), ('wisdom', 'Parchemins'), ('charisma', 'Coupes'))
ENSEIGNES = [e for _, e in STAT_ENSEIGNE]
NEUTRES = {'Deniers'}          # decision de Samir (07/12/2026) : les Deniers sont les PNJ neutres
HOSTILES = [e for e in ENSEIGNES if e not in NEUTRES]
RANGS = (('Valet', 1), ('Cavalier', 3), ('Dame', 6), ('Roi', 10), ('As', 99))
ICONE = {'Épées': '⚔️', 'Bâtons': '🦯', 'Boucliers': '🛡️', 'Deniers': '🪙', 'Parchemins': '📜', 'Coupes': '🍷'}
# Puissance maximale des simples monstres par zone de la carte (la figure peut aller jusqu'au double)
FP_ZONE = [0.25, 0.5, 1, 2]
# Modele 3D selon le type SRD (sinon gobelin)
MODELE_TYPE = {'beast': 'Wolf', 'undead': 'Skeleton', 'ooze': 'Slime', 'giant': 'Barbarian'}

_SRD = None


def srd():
    global _SRD
    if _SRD is None:
        _SRD = SRD.charger()
    return _SRD


def mod(v):
    return (v - 10) // 2


def enseigne(f):
    """Faction d'un monstre = sa meilleure caracteristique (§1)."""
    return max(STAT_ENSEIGNE, key=lambda se: f.get(se[0], 0))[1]


def rang(fp):
    """Figure (rang) selon le Facteur de puissance."""
    for nom, maxi in RANGS:
        if fp <= maxi:
            return nom
    return 'As'


def _ca(f):
    ca = f.get('armor_class')
    if isinstance(ca, list) and ca:
        return ca[0].get('value', 10)
    return ca if isinstance(ca, int) else 10


def vers_gsm(f, chef=False):
    """Fiche SRD -> ennemi G.S.M."""
    fp = float(f.get('challenge_rating') or 0)
    m = max(mod(f.get('strength', 10)), mod(f.get('dexterity', 10)))
    hp = round(20 + 1.1 * (f.get('hit_points') or 10))
    e = {'name': f['name'], 'g': ICONE[enseigne(f)], 'hp': hp, 'mhp': hp, 'atk': max(3, round(6 + 2 * m + 2 * fp)),
         'def': max(1, (_ca(f) - 10) // 2 + int(fp)), 'spd': max(2, 3 + mod(f.get('dexterity', 10)) + SRD._pieds((f.get('speed') or {}).get('walk')) // 20),
         'xp': round(10 + 20 * fp), 'gold': round(8 + 15 * fp), 'srd': f['index'], 'enseigne': enseigne(f),
         'modele_srd': MODELE_TYPE.get(f.get('type'), 'Goblin')}
    if chef:
        e['figure'] = rang(fp)
        e['name'] = '%s de %s (%s)' % (e['figure'], e['enseigne'], f['name'])
    return e


def rencontre(zone, rng=None):
    """Liste d'ennemis G.S.M. pour une zone : une faction, 1 a 3 monstres, parfois une figure en tete."""
    rng = rng or random
    z = max(0, min(zone, len(FP_ZONE) - 1))
    plafond = FP_ZONE[z]
    tous = list(srd().values())
    troupe = [f for f in tous if 0 < float(f.get('challenge_rating') or 0) <= plafond]
    ens = rng.choice(sorted({enseigne(f) for f in troupe} - NEUTRES))
    troupe = [f for f in troupe if enseigne(f) == ens]
    n = rng.randint(1, min(3, 1 + z // 2 + (1 if rng.random() < .4 else 0)))
    en = [vers_gsm(rng.choice(troupe)) for _ in range(n)]
    chefs = [f for f in tous if enseigne(f) == ens and plafond < float(f.get('challenge_rating') or 0) <= plafond * 2]
    if chefs and rng.random() < .3:
        en = [vers_gsm(rng.choice(chefs), chef=True)] + en[:2]
    return en
