# -*- coding: utf-8 -*-
"""Tactiques des compagnons (patron "gambit") : copie de tactiques.js v2.5.
Une consigne = liste de regles ordonnees ; la premiere regle faisable donne l'action."""


def R(si, v, fais, cible=None):
    return {'si': si, 'v': v, 'fais': fais, 'cible': cible}


PRESETS = {
    'equilibre': {'n': 'Équilibré', 'd': 'Soigne si un allié est en danger, sinon frappe fort.', 'rules': [
        R('allie_pv_sous', .35, 'soigner'), R('allie_pv_sous', .2, 'potion'), R('allie_pm_sous', .15, 'ether'),
        R('ennemis_au_moins', 3, 'zone'), R('pm_au_dessus', .4, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
    'offensif': {'n': 'Offensif', 'd': 'Compétence la plus forte dès que possible, vise le plus blessé.', 'rules': [
        R('ennemis_au_moins', 2, 'zone'), R('pm_au_dessus', .15, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
    'soutien': {'n': 'Soutien', 'd': 'Soigne et ravitaille en premier, attaque en dernier.', 'rules': [
        R('allie_pv_sous', .6, 'soigner'), R('allie_pv_sous', .3, 'elixir'), R('allie_pv_sous', .25, 'potion'),
        R('allie_pm_sous', .2, 'ether'), R('pm_au_dessus', .5, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
    'protecteur': {'n': 'Protecteur', 'd': 'Garde le groupe en vie, frappe le plus costaud pour le ralentir.', 'rules': [
        R('allie_pv_sous', .5, 'soigner'), R('allie_pv_sous', .25, 'potion'), R('moi_pv_sous', .3, 'potion'),
        R('pm_au_dessus', .5, 'competence', 'fort'), R(None, 0, 'attaque', 'fort')]},
    'prudent': {'n': 'Prudent', 'd': 'Économise ses PM : attaque simple, soigne seulement en urgence.', 'rules': [
        R('allie_pv_sous', .25, 'soigner'), R('allie_pv_sous', .2, 'potion'), R('pm_au_dessus', .8, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
    'focus': {'n': 'Focus', 'd': 'Achève le plus faible, puis le plus blessé.', 'rules': [
        R('ennemi_achevable', 0, 'attaque', 'achevable'), R('allie_pv_sous', .2, 'potion'), R('pm_au_dessus', .3, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
    'bombardier': {'n': 'Bombardier', 'd': 'Utilise les bombes de poudre dès que 2 ennemis ou plus sont là.', 'rules': [
        R('ennemis_au_moins', 2, 'bombe'), R('allie_pv_sous', .3, 'soigner'), R('pm_au_dessus', .4, 'competence', 'faible'), R(None, 0, 'attaque', 'faible')]},
}

ratio = lambda u: u['hp'] / max(1, u['mhp'])
pm_ratio = lambda u: u['mp'] / max(1, u['mmp'])


def _min(l, f):
    return min(l, key=f) if l else None


def _max(l, f):
    return max(l, key=f) if l else None


COND = {
    'allie_pv_sous': lambda u, c, v: any(ratio(a) < v for a in c['allies']),
    'allie_pm_sous': lambda u, c, v: any(a['mmp'] > 5 and pm_ratio(a) < v for a in c['allies']),
    'moi_pv_sous': lambda u, c, v: ratio(u) < v,
    'pm_au_dessus': lambda u, c, v: pm_ratio(u) > v,
    'ennemis_au_moins': lambda u, c, v: len(c['enemies']) >= v,
    'ennemi_achevable': lambda u, c, v: any(e['hp'] <= max(1, u['atk'] * 1.6) for e in c['enemies']),
}


def cible_ennemi(u, c, mode):
    if mode == 'fort':
        return _max(c['enemies'], lambda e: e['hp'])
    if mode == 'achevable':
        l = [e for e in c['enemies'] if e['hp'] <= max(1, u['atk'] * 1.6)]
        return _min(l, lambda e: e['hp']) if l else _min(c['enemies'], lambda e: e['hp'])
    return _min(c['enemies'], lambda e: e['hp'])


def _soigner(u, c, r):
    k = next((k for k in c['skills'] if c['SK'][k]['k'] == 'heal' and c['SK'][k]['t'] == 'ally'), None)
    return {'act': 'skill', 'k': k, 't': _min(c['allies'], ratio)} if k else None


def _zone(u, c, r):
    k = next((k for k in c['skills'] if c['SK'][k]['t'] == 'all' and c['SK'][k]['k'] != 'heal'), None)
    return {'act': 'skill', 'k': k} if k else None


def _competence(u, c, r):
    l = [k for k in c['skills'] if c['SK'][k]['k'] != 'heal' and c['SK'][k]['t'] == 'one']
    if not l:
        return None
    k = _max(l, lambda k: c['SK'][k]['m'])
    return {'act': 'skill', 'k': k, 't': cible_ennemi(u, c, r['cible'])}


DO = {
    'soigner': _soigner,
    'potion': lambda u, c, r: {'act': 'item', 'item': 'potion', 't': _min(c['allies'], ratio)} if c['inv'].get('potion', 0) > 0 else None,
    'elixir': lambda u, c, r: {'act': 'item', 'item': 'elixir', 't': _min(c['allies'], ratio)} if c['inv'].get('elixir', 0) > 0 else None,
    'ether': lambda u, c, r: {'act': 'item', 'item': 'ether', 't': _min([a for a in c['allies'] if a['mmp'] > 5], pm_ratio)} if c['inv'].get('ether', 0) > 0 else None,
    'bombe': lambda u, c, r: {'act': 'item', 'item': 'bombe'} if c['inv'].get('bombe', 0) > 0 else None,
    'zone': _zone,
    'competence': _competence,
    'attaque': lambda u, c, r: {'act': 'attack', 't': cible_ennemi(u, c, r['cible'])},
}


def decide(u, preset_id, ctx):
    p = PRESETS.get(preset_id) or PRESETS['equilibre']
    if not ctx['enemies']:
        return None
    for r in p['rules']:
        if r['si'] and not (r['si'] in COND and COND[r['si']](u, ctx, r['v'])):
            continue
        a = DO[r['fais']](u, ctx, r) if r['fais'] in DO else None
        if a and (a.get('t') or (a['act'] == 'item' and a.get('item') == 'bombe') or (a['act'] == 'skill' and not a.get('t'))):
            return a
    return {'act': 'attack', 't': cible_ennemi(u, ctx, 'faible')}
