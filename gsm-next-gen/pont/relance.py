import gc, unreal, sys
for o in gc.get_objects():
    if isinstance(o, dict) and 'tic' in o and 'scene' in o and 'moteur' in o and o.get('tic') is not None:
        try: unreal.unregister_slate_post_tick_callback(o['tic'])
        except Exception: pass
        o['tic'] = None
        if o.get('serveur'): o['serveur'].arreter(); o['serveur'] = None
for k in [k for k in list(sys.modules) if k == 'gsm' or k.startswith('gsm.')]:
    del sys.modules[k]
import gsm.lanceur as L
m = L.demarrer(reconstruire=RECONSTRUIRE) if 'RECONSTRUIRE' in globals() else L.demarrer()
