# Lance automatiquement le pont Claude a l'ouverture du projet.
import os, unreal
_pont = os.path.join(os.path.dirname(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()).rstrip("/")), "_pont_claude", "pont.py")
if os.path.exists(_pont):
    exec(compile(open(_pont, encoding="utf-8").read(), _pont, "exec"), {"__file__": _pont, "__name__": "__pont__"})
else:
    unreal.log_warning("Pont Claude introuvable : " + _pont)
