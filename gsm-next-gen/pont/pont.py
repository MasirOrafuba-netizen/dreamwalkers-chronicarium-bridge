# Pont Claude <-> Unreal Editor (sans C++, sans plugin).
# Unreal surveille le dossier inbox : chaque fichier .py depose y est execute,
# le resultat (sortie + erreurs) est ecrit dans outbox/<nom>.log.
import unreal, os, io, sys, time, traceback, contextlib, shutil

RACINE = os.path.dirname(os.path.abspath(__file__))
INBOX, OUTBOX, FAIT = (os.path.join(RACINE, d) for d in ("inbox", "outbox", "fait"))
for d in (INBOX, OUTBOX, FAIT):
    os.makedirs(d, exist_ok=True)

_etat = {"dernier": 0.0}
CONTEXTE = {"unreal": unreal, "__name__": "__pont__"}

def _executer(chemin):
    nom = os.path.basename(chemin)
    # on retire d'abord le fichier de la boite : une fenetre de progression d'Unreal
    # relance le tic pendant l'execution, il ne faut jamais rejouer le meme script.
    en_cours = os.path.join(FAIT, "%d_%s" % (int(time.time()), nom))
    shutil.move(chemin, en_cours)
    chemin = en_cours
    tampon = io.StringIO()
    debut = time.time()
    with open(chemin, "r", encoding="utf-8") as f:
        code = f.read()
    ok = True
    with contextlib.redirect_stdout(tampon), contextlib.redirect_stderr(tampon):
        try:
            exec(compile(code, chemin, "exec"), CONTEXTE)
        except Exception:
            ok = False
            traceback.print_exc()
    entete = "OK" if ok else "ERREUR"
    with open(os.path.join(OUTBOX, nom + ".log"), "w", encoding="utf-8") as f:
        f.write("%s %.2fs\n%s" % (entete, time.time() - debut, tampon.getvalue()))

def _tic(dt):
    if _etat.get("occupe"):
        return
    maintenant = time.time()
    if maintenant - _etat["dernier"] < 0.5:
        return
    _etat["dernier"] = maintenant
    try:
        for nom in sorted(os.listdir(INBOX)):
            if nom.endswith(".py"):
                _etat["occupe"] = True
                try:
                    _executer(os.path.join(INBOX, nom))
                finally:
                    _etat["occupe"] = False
    except Exception:
        _etat["occupe"] = False
        unreal.log_error(traceback.format_exc())

if "_PONT_CLAUDE" in globals() or hasattr(unreal, "_pont_claude_handle"):
    try:
        unreal.unregister_slate_post_tick_callback(unreal._pont_claude_handle)
    except Exception:
        pass
unreal._pont_claude_handle = unreal.register_slate_post_tick_callback(_tic)
with open(os.path.join(OUTBOX, "pont_actif.txt"), "w", encoding="utf-8") as f:
    f.write("Pont actif %s\n" % time.ctime())
unreal.log("Pont Claude actif : " + INBOX)
