"""Bestiaire D&D SRD 5.1 (CC-BY 4.0, Wizards of the Coast, via 5e-database MIT) -> tags de deplacement GSM.
PROPOSE, a valider par Samir : n'invente aucune regle, ne fait que traduire ce que dit la fiche SRD
vers les tags qui existent deja dans deplacement.py.

Correspondances (toutes visibles ici, modifiables d'un coup) :
- taille SRD : Tiny/Small/Medium/Large/Huge/Gargantuan -> minuscule/petit/moyen/grand/enorme/gigantesque
- vitesse de vol -> 'vol' ; vol avec 'hover' -> 'flotte'
- vitesse de nage -> 'nage' ; nage sans vraie marche (marche <= 10 pieds) -> 'aquatique'
- capacite 'Incorporeal Movement' -> 'intangible'
- marche en pieds / 5 -> 'mv:N' (information pour le MJ, aucun effet tant que Samir ne l'a pas valide)
"""
import json
import os
import re

TAILLE_SRD = {'Tiny': 'minuscule', 'Small': 'petit', 'Medium': 'moyen', 'Large': 'grand',
              'Huge': 'enorme', 'Gargantuan': 'gigantesque'}

# Ennemis du G.S.M. v2.5 -> fiche SRD la plus proche (PROPOSE)
CORRESPONDANCE_GSM = {
    'Gelée': 'gray-ooze', 'Loup': 'wolf', 'Loup noir': 'dire-wolf', 'Gobelin': 'goblin',
    'Squelette': 'skeleton', 'Ogre': 'ogre', 'Chef gobelin': 'hobgoblin',
    'Brok (rival)': 'goblin',
}

ICI = os.path.dirname(os.path.abspath(__file__))
FICHIER = os.path.join(ICI, 'donnees', '5e-SRD-Monsters.json')


def _pieds(v):
    m = re.match(r'\s*(\d+)', str(v or ''))
    return int(m.group(1)) if m else 0


def tags_srd(fiche):
    """Fiche SRD (dict) -> liste de tags GSM."""
    t = []
    taille = TAILLE_SRD.get(fiche.get('size'))
    if taille:
        t.append(taille)
    v = fiche.get('speed') or {}
    marche, vol, nage = _pieds(v.get('walk')), _pieds(v.get('fly')), _pieds(v.get('swim'))
    if vol:
        t.append('flotte' if v.get('hover') else 'vol')
    if nage:
        t.append('aquatique' if marche <= 10 else 'nage')
    capacites = {c.get('name', '') for c in fiche.get('special_abilities') or []}
    if 'Incorporeal Movement' in capacites:
        t.append('intangible')
    if marche:
        t.append('mv:%d' % (marche // 5))
    return t


def charger(chemin=FICHIER):
    with open(chemin, encoding='utf-8') as f:
        return {m['index']: m for m in json.load(f)}


def table(chemin=FICHIER):
    """Toutes les fiches SRD -> {index: {'nom', 'tags'}} pour la regie."""
    return {k: {'nom': m['name'], 'tags': tags_srd(m)} for k, m in charger(chemin).items()}


def tags_gsm(nom_ennemi, srd=None):
    srd = srd or charger()
    fiche = srd.get(CORRESPONDANCE_GSM.get(nom_ennemi, ''))
    return tags_srd(fiche) if fiche else []


if __name__ == '__main__':
    srd = charger()
    for n in CORRESPONDANCE_GSM:
        print(n, '->', CORRESPONDANCE_GSM[n], tags_gsm(n, srd))
    t = table()
    print(len(t), 'fiches SRD taggees ;', sum('vol' in x['tags'] or 'flotte' in x['tags'] for x in t.values()), 'volantes,',
          sum('intangible' in x['tags'] for x in t.values()), 'intangibles')
