# G.S.M. Next Gen V1 (Unreal Engine 5.2)

Le G.S.M. v2.5 porte en Python, joue dans l'editeur Unreal (mode Simuler), avec manettes sur telephone.

- `gsm/` : a copier dans `GSMNextGen/Content/Python/gsm/`. `moteur.py` = regles (fidele au v2.5), `scene3d.py` = affichage 3D et HUD, `serveur.py` = regie et manettes, `lanceur.py` = demarrage.
- `pont/` : le pont qui permet a Claude de piloter Unreal (scripts deposes dans `_pont_claude/inbox`).
- Tests hors Unreal : `python -m gsm.tests` et `python -m gsm.tests_deplacement` depuis `Content/Python`.
- Audit hauteur / nage / vol / tailles / intangibles et moisson open source : `AUDIT-HAUTEUR-DEPLACEMENT.md`.

Ressources (licences) : KayKit, Quaternius, Kenney (CC0) ; game-icons.net (CC-BY 3.0) ; D&D SRD 5.1 (CC-BY 4.0) via 5e-database (MIT).
Tout ce qui est nouveau (tags, correspondances) reste "Propose" tant que Samir ne l'a pas valide.
