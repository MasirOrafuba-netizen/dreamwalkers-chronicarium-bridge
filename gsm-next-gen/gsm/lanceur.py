# -*- coding: utf-8 -*-
"""Lancement du G.S.M. Next Gen V1 dans Unreal.
   import gsm.lanceur as L ; L.demarrer()   (console Unreal : py "gsm_demarrer.py")
   L.arreter()
Etapes : niveau /Game/GSM/Monde -> monde fixe + reserves d'objets -> simulation (les animations tournent)
-> moteur + serveur des manettes -> pilotage image par image."""
import os
import traceback
import unreal

from .moteur import Moteur
from .serveur import Serveur
from .scene3d import Scene, Atelier

ETAT = {'moteur': None, 'serveur': None, 'scene': None, 'tic': None, 'erreurs': 0}
NIVEAU = '/Game/GSM/Monde'
VERSION_MONDE = 'v3-reserves'


def _dossier_sauvegarde():
    return os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), 'GSM')


def _les():
    return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def preparer_niveau(reconstruire=False):
    les = _les()
    if unreal.EditorAssetLibrary.does_asset_exist(NIVEAU):
        lvl = les.get_current_level()
        if lvl is None or not lvl.get_path_name().startswith(NIVEAU):
            les.load_level(NIVEAU)
    else:
        les.new_level_from_template(NIVEAU, '/Engine/Maps/Templates/Template_Default')
        reconstruire = True
    acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    deja = any(a.actor_has_tag(VERSION_MONDE) for a in acteurs.get_all_level_actors())
    if reconstruire or not deja:
        for a in acteurs.get_all_level_actors():
            if a.get_actor_label() in ('Floor', 'SM_Template_Map_Floor'):
                acteurs.destroy_actor(a)
        at = Atelier()
        at.nettoyer()
        at.monde()
        at.reserves()
        rep = acteurs.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, -30000), unreal.Rotator(0, 0, 0))
        rep.set_actor_label('GSM_Version')
        rep.set_folder_path('GSM')
        rep.set_editor_property('tags', [unreal.Name(VERSION_MONDE)])
        les.save_current_level()


def _tic(dt):
    E = ETAT
    try:
        E['moteur'].tick(dt)
        if unreal.EditorLevelLibrary.get_game_world():
            E['scene'].maj(dt)
    except Exception:
        E['erreurs'] += 1
        if E['erreurs'] < 20:
            unreal.log_error('GSM : ' + traceback.format_exc())


def demarrer(reconstruire=False):
    arreter()
    try:
        unreal.get_default_object(unreal.EditorPerformanceSettings).set_editor_property('throttle_cpu_when_not_foreground', False)
    except Exception:
        pass
    if unreal.EditorLevelLibrary.get_game_world():
        # la simulation precedente se termine a l'image suivante : on reprend ensuite
        _les().editor_request_end_play()
        attente = {}

        def reprendre(dt):
            if unreal.EditorLevelLibrary.get_game_world():
                return
            unreal.unregister_slate_post_tick_callback(attente['h'])
            _suite(reconstruire)
        attente['h'] = unreal.register_slate_post_tick_callback(reprendre)
        return None
    return _suite(reconstruire)


def _fermer_anciens_serveurs():
    """Un ancien serveur de manettes (d'un lancement precedent) peut encore tenir le port 8090 :
    les telephones parleraient alors a un moteur arrete. On les ferme tous avant de relancer."""
    import gc
    from http.server import HTTPServer
    for o in gc.get_objects():
        try:
            if type(o).__name__ == 'Serveur' and getattr(o, 'http', None) is not None:
                o.arreter()
            elif isinstance(o, HTTPServer) and o.server_address[1] == 8090:
                o.shutdown()
                o.server_close()
        except Exception:
            pass


def _suite(reconstruire):
    preparer_niveau(reconstruire)
    m = Moteur(_dossier_sauvegarde())
    _fermer_anciens_serveurs()
    s = Serveur(m)
    try:
        s.demarrer()
    except OSError as e:
        unreal.log_error('Serveur manettes : port occupe (%s)' % e)
    sc = Scene(m)
    n = sc.precharger()
    unreal.log('GSM : %d modeles et animations precharges' % n)
    ETAT.update(moteur=m, serveur=s, scene=sc, erreurs=0)
    try:
        _les().editor_set_game_view(True)
    except Exception:
        pass
    _les().editor_play_simulate()
    ETAT['tic'] = unreal.register_slate_post_tick_callback(_tic)
    unreal.log('G.S.M. Next Gen V1 demarre. Regie : http://localhost:8090  Manettes : ' + (m.net_url or '?'))
    return m


def arreter(fin_simulation=False):
    ancien = getattr(unreal, '_gsm_etat', None)
    for E in (ancien, ETAT):
        if not E:
            continue
        try:
            if E.get('tic') is not None:
                unreal.unregister_slate_post_tick_callback(E['tic'])
            if E.get('serveur'):
                E['serveur'].arreter()
        except Exception:
            pass
        E['tic'] = None
        E['serveur'] = None
    unreal._gsm_etat = ETAT
    if fin_simulation and unreal.EditorLevelLibrary.get_game_world():
        _les().editor_request_end_play()
