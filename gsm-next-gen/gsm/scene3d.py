# -*- coding: utf-8 -*-
"""Scene 3D Unreal du G.S.M. Next Gen V1 (affichage seul, aucune regle ici).

Fonctionnement : Unreal n'anime les personnages que dans un monde "simule". Aucune fonction Python ne peut
creer d'objet dans ce monde simule : on prepare donc a l'avance, dans le niveau, des reserves d'objets
(personnages, textes, blocs, panneaux d'interface), puis on lance la simulation et on les pilote.

Interface facon Final Fantasy : fenetres bleues a double liseré (cadres Kenney CC0, generes en dégradé),
icones game-icons.net (CC-BY 3.0, auteurs Lorc, Delapouite, Skoll, Darkzaitzev, Caro Asercion, Quoting, Badges).
Personnages KayKit (CC0), monstres Quaternius (CC0)."""
import math
import random
import unreal

from . import donnees as D

T = 200.0
ECHELLE_KAYKIT = 70.0
ARENES = {'dehors': unreal.Vector(2400.0, -5200.0, 0.0), 'foret': unreal.Vector(7400.0, -5200.0, 0.0), 'donjon': unreal.Vector(12400.0, -5200.0, 0.0)}
PERSOS, MONSTRES, DONJON, UI, MATS = '/Game/GSM/Persos', '/Game/GSM/Monstres', '/Game/GSM/Donjon', '/Game/GSM/UI', '/Game/GSM/Materiaux'
FORMES = '/Engine/BasicShapes/'
CACHE = unreal.Vector(0.0, 0.0, -20000.0)
ROT_UI = 1.0          # sens de la texture des fenetres (1 ou -1)
POOL = {'perso': 22, 'txt': 170, 'bloc': 70, 'ui': 70}

# ----- modeles (affichage seulement, modifiable librement) -----
MODELE_CLASSE = {
    'guerrier': 'Knight', 'paladin': 'Knight', 'pilote': 'Knight', 'artificier': 'Knight', 'associe': 'Knight',
    'barbare': 'Barbarian', 'moine': 'Barbarian',
    'mage': 'Mage', 'magicien': 'Mage', 'ensorceleur': 'Mage', 'occultiste': 'Mage', 'clerc': 'Mage', 'druide': 'Mage',
    'barde': 'Mage', 'runes': 'Mage', 'chaudronnier': 'Mage', 'invocation': 'Mage',
    'voleur': 'Rogue', 'roublard': 'Rogue', 'rodeur': 'RogueHooded', 'familier': 'RogueHooded',
}
TAILLE_CLASSE = {'familier': .6, 'invocation': .75}
MODELE_ENNEMI = {   # Quaternius (CC0) ; echelle relative a la taille importee
    'Gelée': ('Slime', .45), 'Loup': ('Wolf', .26), 'Loup noir': ('Wolf', .3), 'Gobelin': ('Goblin', .27),
    'Squelette': ('Skeleton', .34), 'Ogre': ('Barbarian', 1.55), 'Chef gobelin': ('Goblin', .45), 'Brok (rival)': ('Goblin', .3),
}
# Hauteur visee a l'ecran (cm) pour les monstres Quaternius : leurs fichiers n'ont pas tous la meme unite,
# on mesure donc le modele une fois affiche et on corrige l'echelle.
HAUTEUR_MONSTRE = {'Gelée': 95, 'Loup': 115, 'Loup noir': 125, 'Gobelin': 120, 'Squelette': 175,
                   'Chef gobelin': 165, 'Brok (rival)': 140, 'Mitch': 45,
                   'Maître Pustule': 120, 'Sir Osseux': 175}
# Effets visuels : Kenney Particle Pack (CC0), versions fond noir, affichees en mode additif (M_FX).
FX = '/Game/GSM/FX'
CARTES = '/Game/GSM/Cartes'   # cartes de La Donne (fabriquees : 6 enseignes x 2-10, Atouts 1-21, terrain, dos)
DEGRE_TXT = {'fiasco': 'FIASCO', 'partiel': 'SUCCES PARTIEL', 'echec': 'ECHEC', 'net': 'SUCCES NET', 'majeur': 'SUCCES MAJEUR', 'critique': 'SUCCES CRITIQUE', 'triomphe': 'TRIOMPHE'}
FX_TEX = {'phys': 'slash_02', 'pierce': 'trace_04', 'multi': 'slash_03', 'mag': 'magic_03', 'all': 'magic_05',
          'heal': 'twirl_02', 'ombre': 'smoke_04', 'touche': 'star_06', 'crit': 'flare_01', 'ko': 'smoke_07',
          'niveau': 'light_02', 'pm': 'circle_03', 'lance': 'magic_02'}
FX_COULEUR = {'phys': '#ffffff', 'pierce': '#e8f4ff', 'multi': '#ffd27a', 'mag': '#7ab8ff', 'all': '#c07aff',
              'heal': '#7be0a0', 'ombre': '#b06cff', 'touche': '#ffe7a1', 'crit': '#ffb040', 'ko': '#9a9a9a',
              'niveau': '#f5c542', 'pm': '#8fb8ff', 'lance': '#7ab8ff'}
NB_FX = 10
# Mode Party : plateau facon Rogue Legend (20 cases en serpentin de 5 x 4), pose dans l'arene du donjon
PARTY_PAS = 360.0
PARTY_COUL = {'etape': '#f5c542', 'defi': '#d84a3a', 'loot': '#4caf50', 'destin': '#8a5ad8', 'pnj': '#3a6fd8',
              'quete': '#e0902e', 'repos': '#e8e8e8', 'cachee': '#4a4a55'}


def party_cases(n=20):
    out = []
    for k in range(n):
        ligne, col = k // 5, k % 5
        if ligne % 2:
            col = 4 - col
        out.append(ARENES['donjon'] + V((col - 2) * PARTY_PAS, 450 - ligne * PARTY_PAS, 0))
    return out


TEXTURE_KAYKIT = {'Knight': 'knight', 'Barbarian': 'barbarian', 'Mage': 'mage', 'Rogue': 'rogue', 'RogueHooded': 'rogue'}
ANIM_KAYKIT = {
    'idle': 'Idle', 'combat': 'Idle_Combat', 'course': 'Running_A',
    'phys': '1H_Melee_Attack_Slice_Diagonal', 'pierce': '1H_Melee_Attack_Stab', 'multi': 'Dualwield_Melee_Attack_Slice',
    'mag': 'Spellcast_Shoot', 'heal': 'Spellcast_Raise', 'all': 'Spellcast_Long', 'ombre': 'Spellcast_Summon',
    'touche': 'Hit_A', 'ko': 'Death_A', 'victoire': 'Cheer', 'niveau': 'Cheer',
}
MOTS_MONSTRE = {'idle': ['Idle', 'Flying', 'Walk'], 'combat': ['Idle', 'Flying'], 'course': ['Run', 'Walk', 'Flying'],
                'phys': ['Attack'], 'pierce': ['Attack'], 'multi': ['Attack2', 'Attack'], 'mag': ['Attack2', 'Attack'], 'heal': ['Idle'],
                'all': ['Attack2', 'Attack'], 'ombre': ['Attack'], 'touche': ['Hit', 'Jump', 'Idle'], 'ko': ['Death'], 'victoire': ['Jump', 'Idle'], 'niveau': ['Idle']}
ICONE_MENU = [('Attaquer', 'attaquer'), ('Compétence', 'competence'), ('Objet', 'objet'), ('Consignes', 'consignes'), ('Fuir', 'fuir'),
              ('Se déplacer', 'deplacer'), ('Attendre', 'attendre'), ('Retour', 'retour'), ('Annuler', 'retour'), ('Potion', 'potion'),
              ('Éther', 'ether'), ('Élixir', 'elixir'), ('Bombe', 'bombe'), ('Auberge', 'auberge'), ('Boutique', 'boutique'), ('Forge', 'forge'),
              ('Chaudron', 'chaudron'), ('Mélanger', 'chaudron'), ('Carnet', 'grimoire'), ('Indice', 'magie'), ('Sauvegarder', 'sauver'),
              ('Sanctuaire', 'ombre'), ('Quitter', 'retour'), ('Continuer', 'retour'), ('Ressortir', 'retour'), ('Descendre', 'deplacer'),
              ('Rebrousser', 'retour'), ('Fouiller', 'coffre'), ('Combattre', 'attaquer'), ('Reprendre', 'soin'), ('Créer', 'grimoire'),
              ('Partie rapide', 'attaquer'), ('Donjon en 5 cases', 'deplacer'), ('Rejouer', 'attaquer'), ('Naufrage', 'deplacer'), ('Gobelins', 'attaquer'), ('Skavens', 'attaquer'), ('Gobenains', 'forge'), ('Peuple', 'magie'), ('Fourmis', 'attaquer'), ('Retour au titre', 'retour'), ('Régime', 'mort'), ("Drain", 'ombre'), ('Souffle', 'soin'), ('Hanter', 'ombre')]
COUL_TUILE = {'.': '#4f8a3c', 'f': '#3f7a35', '~': '#2f66ad', '#': '#7a7a80', 'p': '#c2a66f', 'V': '#4f8a3c', 'D': '#3a2448'}


def _srgb(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _hex(h, a=1.0, lineaire=True):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    if lineaire:
        r, g, b = _srgb(r), _srgb(g), _srgb(b)
    return unreal.LinearColor(r, g, b, a)


def V(x, y, z=0.0):
    return unreal.Vector(float(x), float(y), float(z))


def acteurs_ed():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


# ====================== partie EDITEUR : monde fixe + reserves ======================
class Atelier:
    """Construit, dans le niveau, tout ce qui ne bouge pas et les reserves d'objets."""

    def __init__(self):
        self.mats = {}

    def mat(self, couleur, emissif=False):
        cle = ('E' if emissif else 'L') + couleur.lstrip('#')
        if cle in self.mats:
            return self.mats[cle]
        chemin = '%s/MI_%s' % (MATS, cle)
        mi = unreal.load_asset(chemin) if unreal.EditorAssetLibrary.does_asset_exist(chemin) else None
        if not mi:
            at = unreal.AssetToolsHelpers.get_asset_tools()
            mi = at.create_asset('MI_' + cle, MATS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
            parent = unreal.load_asset('/Engine/EngineMaterials/EmissiveMeshMaterial' if emissif else '/Engine/BasicShapes/BasicShapeMaterial')
            unreal.MaterialEditingLibrary.set_material_instance_parent(mi, parent)
            unreal.MaterialEditingLibrary.set_material_instance_vector_parameter_value(mi, 'Color', _hex(couleur))
            unreal.EditorAssetLibrary.save_loaded_asset(mi)
        self.mats[cle] = mi
        return mi

    def bloc(self, forme, loc, ech, couleur, label, rot=None, emissif=False, mobile=False, tags=None):
        a = acteurs_ed().spawn_actor_from_class(unreal.StaticMeshActor, loc, rot or unreal.Rotator(0, 0, 0))
        c = a.static_mesh_component
        if mobile:
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
        mesh = unreal.load_asset(FORMES + forme) if isinstance(forme, str) else forme
        c.set_static_mesh(mesh)
        if couleur:
            c.set_material(0, self.mat(couleur, emissif))
        elif not isinstance(forme, str):
            mi = unreal.load_asset(MATS + '/MI_KayKit_dungeon')
            if mi:
                for i in range(max(1, c.get_num_materials())):
                    c.set_material(i, mi)
        c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.set_editor_property('cast_shadow', not mobile)
        a.set_actor_scale3d(ech)
        a.set_actor_label(label)
        a.set_folder_path('GSM/Monde' if not tags else 'GSM/Reserves')
        if tags:
            a.set_editor_property('tags', [unreal.Name(t) for t in tags])
        return a

    def nettoyer(self):
        for a in acteurs_ed().get_all_level_actors():
            try:
                if a.get_actor_label().startswith('GSM_') or str(a.get_folder_path()).startswith('GSM'):
                    acteurs_ed().destroy_actor(a)
            except Exception:
                pass

    def monde(self):
        rnd = random.Random(7)
        for y in range(D.H):
            for x in range(D.W):
                t = D.CARTE[y][x]
                c = V(x * T + T / 2, y * T + T / 2, 0)
                if t == '~':
                    self.bloc('Cube', c + V(0, 0, -35), V(2, 2, .3), '#2f66ad', 'GSM_Eau')
                    continue
                self.bloc('Cube', c + V(0, 0, -10), V(2, 2, .2), COUL_TUILE.get(t, '#4f8a3c'), 'GSM_Sol')
                if t == '#':
                    h = 2.2 + rnd.random() * 1.6
                    self.bloc('Cone', c + V(0, 0, h * 50), V(2.3, 2.3, h), '#6e6e73', 'GSM_Montagne')
                    self.bloc('Cone', c + V(0, 0, h * 100 - 30), V(.9, .9, .7), '#f2f2f2', 'GSM_Neige')
                elif t == 'f':
                    for _ in range(2):
                        o = V(rnd.uniform(-55, 55), rnd.uniform(-55, 55), 0)
                        s = rnd.uniform(.8, 1.2)
                        self.bloc('Cylinder', c + o + V(0, 0, 35 * s), V(.22, .22, .7 * s), '#6b4a2b', 'GSM_Tronc')
                        self.bloc('Cone', c + o + V(0, 0, 120 * s), V(.9 * s, .9 * s, 1.4 * s), '#2f6a2e', 'GSM_Sapin')
                elif t == '.' and rnd.random() < .12:
                    self.bloc('Sphere', c + V(rnd.uniform(-60, 60), rnd.uniform(-60, 60), 12), V(.25, .25, .18), rnd.choice(['#e8d24a', '#d0a0e0', '#ffffff']), 'GSM_Fleur')
                elif t == 'V':
                    for i, (ox, oy) in enumerate([(-55, -55), (55, -50), (0, 60)]):
                        b = c + V(ox, oy, 0)
                        self.bloc('Cube', b + V(0, 0, 35), V(.7, .7, .7), '#d9c7a0', 'GSM_Maison')
                        self.bloc('Cone', b + V(0, 0, 100), V(.95, .95, .6), ['#9b3b2e', '#4a5f8a', '#7a4a2a'][i], 'GSM_Toit')
                elif t == 'D':
                    self.bloc('Cube', c + V(0, 0, 60), V(1.9, 1.9, 1.2), '#2a1d33', 'GSM_Colline')
                    self.bloc('Cube', c + V(0, 100, 45), V(.9, .1, .9), '#000000', 'GSM_Faille')
        for lieu in ARENES:
            self.arene(lieu)

    def arene(self, lieu):
        A = ARENES[lieu]
        if lieu == 'donjon':
            sol, mur, torche = (unreal.load_asset(DONJON + '/' + n) for n in ('floor_tile_large', 'wall', 'torch_lit'))
            for i in range(-4, 5):
                for j in range(-2, 3):
                    self.bloc(sol or 'Cube', A + V(i * 400, j * 400, 0 if sol else -10), V(1, 1, 1) if sol else V(4, 4, .2), None if sol else '#3b3540', 'GSM_ArenePave')
                self.bloc(mur or 'Cube', A + V(i * 400, -1000, 0 if mur else 200), V(1, 1, 1) if mur else V(4, .4, 4), None if mur else '#2b2530', 'GSM_AreneMur')
            for i in (-3, -1, 1, 3):
                if torche:
                    self.bloc(torche, A + V(i * 400, -940, 150), V(1, 1, 1), None, 'GSM_Torche')
                self.bloc('Sphere', A + V(i * 400, -930, 260), V(.25, .25, .35), '#ff9a2e', 'GSM_Flamme', emissif=True)
            for nom, o in (('rubble_large', (-1400, -600)), ('barrel_large', (1500, -650)), ('pillar', (-900, -800)), ('pillar', (900, -800)), ('table_medium_decorated_A', (1300, 300)), ('keg', (1600, 100))):
                p = unreal.load_asset(DONJON + '/' + nom)
                if p:
                    self.bloc(p, A + V(o[0], o[1], 0), V(1, 1, 1), None, 'GSM_Deco')
            r = random.Random(3)
            for _ in range(14):
                self.bloc('Cylinder', A + V(r.uniform(-1700, 1700), r.uniform(-950, -300), r.uniform(450, 700)), V(.08, .08, r.uniform(2, 4)), '#d8cfb0', 'GSM_Racine',
                          rot=unreal.Rotator(r.uniform(-15, 15), 0, r.uniform(-15, 15)))
        else:
            self.bloc('Cube', A + V(0, 0, -10), V(40, 22, .2), '#3f7a35' if lieu == 'foret' else '#4f8a3c', 'GSM_AreneSol')
            r = random.Random(5 if lieu == 'dehors' else 9)
            for _ in range(24 if lieu == 'foret' else 10):
                o = V(r.uniform(-2000, 2000), r.uniform(-1400, -700), 0)
                s = r.uniform(1.2, 2.2)
                self.bloc('Cylinder', A + o + V(0, 0, 35 * s), V(.25, .25, .7 * s), '#6b4a2b', 'GSM_Tronc')
                self.bloc('Cone', A + o + V(0, 0, 130 * s), V(1.1 * s, 1.1 * s, 1.6 * s), '#2f6a2e', 'GSM_Sapin')
            for _ in range(8):
                self.bloc('Sphere', A + V(r.uniform(-1800, 1800), r.uniform(-500, 600), 10), V(.6, .6, .3), '#6e6e73', 'GSM_Rocher')

    def reserves(self):
        """Objets prepares a l'avance (caches sous la carte), pilotes pendant la simulation."""
        ea = acteurs_ed()
        for a in ea.get_all_level_actors():
            if a.actor_has_tag('GSM_POOL'):
                ea.destroy_actor(a)
        for i in range(POOL['perso']):
            a = ea.spawn_actor_from_class(unreal.SkeletalMeshActor, CACHE, unreal.Rotator(0, 0, 0))
            c = a.skeletal_mesh_component
            c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
            c.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            a.set_editor_property('tags', [unreal.Name('GSM_POOL'), unreal.Name('GSM_P_perso')])
            a.set_actor_label('GSM_ReservePerso%02d' % i)
            a.set_folder_path('GSM/Reserves')
        for i in range(POOL['txt']):
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, CACHE, unreal.Rotator(0, 0, 0))
            a.text_render.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_LEFT)
            a.text_render.set_editor_property('vertical_alignment', unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            a.text_render.set_editor_property('cast_shadow', False)
            a.set_editor_property('tags', [unreal.Name('GSM_POOL'), unreal.Name('GSM_P_txt')])
            a.set_actor_label('GSM_ReserveTexte%03d' % i)
            a.set_folder_path('GSM/Reserves')
        for i in range(POOL['bloc']):
            self.bloc('Cube', CACHE, V(1, 1, 1), '#ffffff', 'GSM_ReserveBloc%02d' % i, emissif=True, mobile=True, tags=['GSM_POOL', 'GSM_P_bloc'])
        mui = unreal.load_asset(MATS + '/M_UI')
        for i in range(POOL['ui']):
            a = self.bloc('Plane', CACHE, V(1, 1, 1), None, 'GSM_ReserveUI%02d' % i, mobile=True, tags=['GSM_POOL', 'GSM_P_ui'])
            if mui:
                a.static_mesh_component.set_material(0, mui)
            a.static_mesh_component.set_editor_property('translucency_sort_priority', 10)


# ====================== partie SIMULATION : on pilote les reserves ======================
class Scene:
    def __init__(self, moteur):
        self.m = moteur
        self.editeur = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
        self.monde = None
        self.libres = {}
        self.unites = {}
        self.flottants = []
        self.cache_txt = {}
        self.cache_ui = {}
        self.dyn = {}
        self.textures = {}
        self.anims = {}
        self.immediat = {'txt': [], 'ui': [], 'bloc': []}
        self.utilises = {'txt': 0, 'ui': 0, 'bloc': 0}
        self.cam_loc = V(2400, 4200, 2400)
        self.cam_rot = unreal.Rotator(0, -45, -90)
        self.derniere_evt = 0.0
        self.t = 0.0
        self.mats = {}

    # ----- liaison avec le monde simule -----
    def lier(self):
        w = unreal.EditorLevelLibrary.get_game_world()
        if not w:
            return False
        if w == self.monde:
            return True
        self.monde = w
        GS = unreal.GameplayStatics
        for k in POOL:
            self.libres[k] = list(GS.get_all_actors_with_tag(w, unreal.Name('GSM_P_' + k)))
        self.immediat = {'txt': list(self.libres['txt'][100:]), 'ui': list(self.libres['ui']), 'bloc': list(self.libres['bloc'][40:])}
        self.libres['txt'] = self.libres['txt'][:100]
        self.libres['bloc'] = self.libres['bloc'][:40]
        self.libres['ui'] = []
        self.pool_fx = self.immediat['ui'][-NB_FX:]
        self.immediat['ui'] = self.immediat['ui'][:-NB_FX]
        self.effets = []
        self.dyn_fx = {}
        self.coup = {}
        self.unites = {}
        self.flottants = []
        self.cache_txt = {}
        self.cache_ui = {}
        self.dyn = {}
        return True

    def prendre(self, k):
        l = self.libres.get(k) or []
        return l.pop() if l else None

    def rendre(self, k, a):
        if a is None:
            return
        try:
            a.set_actor_location(CACHE, False, True)
            a.set_actor_hidden_in_game(True)
        except Exception:
            pass
        self.libres.setdefault(k, []).append(a)

    # ----- ressources -----
    def mat(self, couleur, emissif=True):
        cle = ('E' if emissif else 'L') + couleur.lstrip('#')
        if cle not in self.mats:
            self.mats[cle] = unreal.load_asset('%s/MI_%s' % (MATS, cle))
        return self.mats[cle]

    def texture(self, nom):
        if nom not in self.textures:
            if nom.startswith('C_') or nom.startswith('S_'):
                self.textures[nom] = unreal.load_asset('%s/%s' % (CARTES, nom))
            else:
                self.textures[nom] = unreal.load_asset('%s/T_%s' % (UI, nom))
        return self.textures[nom]

    def anim(self, modele, cle):
        k = (modele, cle)
        if k in self.anims:
            return self.anims[k]
        a = None
        if modele in TEXTURE_KAYKIT or modele.startswith('Skeleton_'):
            nom = ANIM_KAYKIT.get(cle, 'Idle')
            for dossier in (modele, 'Knight'):
                a = unreal.load_asset('%s/%s/%s_Anim_%s' % (PERSOS, dossier, dossier, nom))
                if a:
                    break
        else:
            liste = [p for p in unreal.EditorAssetLibrary.list_assets('%s/%s' % (MONSTRES, modele), recursive=True, include_folder=False) if '_Anim_' in p]
            principal = self.maillage(modele)
            for mot in MOTS_MONSTRE.get(cle, ['Idle']):
                for p in liste:
                    nom = p.split('.')[-1]
                    if nom.endswith('Armature_' + mot) or nom.endswith('_' + mot):
                        x = unreal.load_asset(p)
                        if principal and x.get_editor_property('skeleton') != principal.skeleton:
                            continue
                        a = x
                        break
                if a:
                    break
        self.anims[k] = a
        return a

    def maillage(self, modele):
        k = ('mesh', modele)
        if k not in self.anims:
            m = None
            if modele in TEXTURE_KAYKIT or modele.startswith('Skeleton_'):
                m = unreal.load_asset('%s/%s/%s' % (PERSOS, modele, modele))
            else:
                meilleurs = []
                for p in unreal.EditorAssetLibrary.list_assets('%s/%s' % (MONSTRES, modele), recursive=True, include_folder=False):
                    d = unreal.EditorAssetLibrary.find_asset_data(p)
                    if str(d.asset_class_path.asset_name) == 'SkeletalMesh':
                        x = unreal.load_asset(p)
                        meilleurs.append((x.get_bounds().box_extent.z, x))
                m = max(meilleurs, key=lambda t: t[0])[1] if meilleurs else None
            self.anims[k] = m
        return self.anims[k]

    def precharger(self):
        """A appeler AVANT la simulation : pendant la simulation, Unreal refuse de lister les fichiers."""
        modeles = set(MODELE_CLASSE.values()) | {v[0] for v in MODELE_ENNEMI.values()} | {'Frog'}
        for mo in modeles:
            self.maillage(mo)
            for cle in set(ANIM_KAYKIT) | set(MOTS_MONSTRE):
                self.anim(mo, cle)
        for t in ('Fenetre_Menu', 'Fenetre_Statut', 'Fenetre_Journal', 'Fenetre_Titre', 'Fenetre_Ennemi', 'Barre_PV', 'Barre_PM', 'Barre_Fond', 'Barre_Ombre', 'Selection', 'Curseur'):
            self.texture(t)
        for _, ic in ICONE_MENU:
            self.texture('Icone_' + ic)
        for e in ('Epees', 'Batons', 'Boucliers', 'Deniers', 'Parchemins', 'Coupes'):
            for v in range(2, 11):
                self.texture('C_%s_%d' % (e, v))
        for a in range(1, 22):
            self.texture('C_Atout_%d' % a)
        for k in ('position', 'couverture', 'fetiche', 'instable', 'relais', 'camp', 'marque', 'barricade'):
            self.texture('C_Terrain_' + k)
        self.texture('C_Dos')
        for skin in ('squall', 'kael', 'milo', 'trixelle', 'mitch'):
            for e in ('Epees', 'Batons', 'Boucliers', 'Deniers', 'Parchemins', 'Coupes'):
                for v in range(2, 11):
                    self.texture('S_%s_%s_%d' % (skin, e, v))
        for t in ('S_squall_Dos', 'S_kael_Dos', 'S_squall_Dos_Epees', 'S_squall_Dos_Batons', 'S_squall_Dos_Boucliers', 'S_squall_Dos_Deniers'):
            self.texture(t)
        for cle, nom in FX_TEX.items():
            self.textures['fx_' + cle] = unreal.load_asset('%s/%s' % (FX, nom))
        return sum(1 for k, v in self.anims.items() if v)

    # ----- unites (persistantes) -----
    def modele_de(self, u, ennemi):
        if ennemi:
            base = u.get('base') or u['name']
            if u.get('modele_srd') and not MODELE_ENNEMI.get(base):     # ennemi tire par le generateur de la Cour
                return next((v for v in MODELE_ENNEMI.values() if v[0] == u['modele_srd']), (u['modele_srd'], 1.0))
            return MODELE_ENNEMI.get(base) or MODELE_ENNEMI.get(u['name']) or ('Goblin', .27)
        if u.get('modele'):                     # modele propre au personnage (Mitch : la grenouille)
            return u['modele'], u.get('taille', 1.0)
        cl = self.m.CL.get(u.get('id'), {})
        cid = cl.get('classe_id') or u.get('classe_id') or u.get('id')
        return MODELE_CLASSE.get(cid, 'Knight'), u.get('taille') or TAILLE_CLASSE.get(cid, 1.0)

    def unite(self, u, ennemi=False):
        uid = u.get('uid')
        x = self.unites.get(uid)
        if x:
            return x
        corps = self.prendre('perso')
        if not corps:
            return None
        modele, ech = self.modele_de(u, ennemi)
        c = corps.skeletal_mesh_component
        mesh = self.maillage(modele)
        try:
            c.set_skeletal_mesh_asset(mesh)
        except Exception:
            c.set_skinned_asset_and_update(mesh, True)
        kay = modele in TEXTURE_KAYKIT or modele.startswith('Skeleton_')
        if kay:
            mi = unreal.load_asset(MATS + '/MI_KayKit_' + TEXTURE_KAYKIT.get(modele, 'skeleton'))
            for i in range(max(1, c.get_num_materials())):
                c.set_material(i, mi)
        k = ech * (ECHELLE_KAYKIT if kay else 1.0)
        corps.set_actor_scale3d(V(k, k, k))
        corps.set_actor_hidden_in_game(False)
        nom = self.prendre('txt')
        fond = self.prendre('bloc')
        barre = self.prendre('bloc')
        if nom:
            nom.text_render.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER)
            nom.text_render.set_world_size(24.0)
            nom.text_render.set_text_render_color(unreal.Color(255, 231, 161, 255) if not ennemi else unreal.Color(255, 176, 176, 255))
            nom.set_actor_hidden_in_game(False)
        for b, coul in ((fond, '#202020'), (barre, '#e05252' if ennemi else '#4caf50')):
            if b:
                b.static_mesh_component.set_material(0, self.mat(coul))
                b.set_actor_hidden_in_game(False)
        haut = 190.0 * ech if kay else float(HAUTEUR_MONSTRE.get(u.get('name'), 120))
        x = {'cible_h': None if kay else haut, 'corps': corps, 'comp': c, 'modele': modele, 'kay': kay, 'ech': ech, 'haut': haut, 'nom': nom, 'fond': fond, 'barre': barre,
             'anim': None, 'fin_anim': 0, 'loc': None, 'yaw': 0.0, 'ennemi': ennemi, 'ko': False}
        self.unites[uid] = x
        self.jouer(x, 'idle', True)
        return x

    def jouer(self, x, cle, boucle=True, force=False):
        if x['anim'] == cle and not force:
            return
        a = self.anim(x['modele'], cle)
        if not a:
            return
        try:
            x['comp'].play_animation(a, boucle)
            x['anim'] = cle
            x['fin_anim'] = 0 if boucle else self.t + max(.3, a.get_play_length())
        except Exception as e:
            unreal.log_warning('anim %s : %s' % (cle, e))

    def calibrer(self, x):
        """Met un monstre Quaternius a sa hauteur visee, d'apres sa taille reelle une fois anime."""
        try:
            ext = x['corps'].get_actor_bounds(False)[1]
            k = x['corps'].get_actor_scale3d().z
        except Exception:
            return
        if ext.z <= 0.0001 or k <= 0:
            return
        native = 2.0 * ext.z / k
        nk = x['cible_h'] / native
        if abs(nk - k) / nk > 0.05:
            x['corps'].set_actor_scale3d(V(nk, nk, nk))
        else:
            x['cible_h'] = None   # calibre

    def placer(self, u, loc, yaw, ennemi=False, lisse=True):
        x = self.unite(u, ennemi)
        if not x:
            return
        x['loc'] = loc if (x['loc'] is None or not lisse) else x['loc'] + (loc - x['loc']) * 0.25
        dy = (yaw - x['yaw'] + 180) % 360 - 180
        x['yaw'] += dy * 0.3
        if x.get('cible_h'):
            self.calibrer(x)
        mort = u['hp'] <= 0 and not u.get('ombre')
        yaw_modele = x['yaw'] - 90  # KayKit et Quaternius regardent +Y a yaw 0
        x['corps'].set_actor_location_and_rotation(x['loc'], unreal.Rotator(0, 0, yaw_modele), False, True)
        if mort and not x['ko']:
            x['ko'] = True
            self.jouer(x, 'ko', False, True)
        elif not mort and x['ko']:
            x['ko'] = False
            self.jouer(x, 'idle', True, True)
        elif not x['ko'] and x['fin_anim'] and self.t > x['fin_anim']:
            x['fin_anim'] = 0
            self.jouer(x, 'combat' if self.m.mode == 'battle' else 'idle', True, True)
        face = unreal.Rotator(0, -self.cam_rot.pitch, self.cam_rot.yaw + 180)
        h = x['haut']
        if x['nom']:
            x['nom'].set_actor_location_and_rotation(x['loc'] + V(0, 0, h + 45), face, False, True)
            txt = u['name'] + ('  (Ombre %s/%s)' % (u.get('oh'), u.get('omax')) if u.get('ombre') else '')
            if x.get('txt') != txt:
                x['txt'] = txt
                x['nom'].text_render.set_text(txt)
        r = max(0.0, min(1.0, u['hp'] / max(1, u['mhp'])))
        droite = unreal.MathLibrary.get_right_vector(face)
        if x['fond']:
            x['fond'].set_actor_location_and_rotation(x['loc'] + V(0, 0, h + 18), face, False, True)
            x['fond'].set_actor_scale3d(V(.02, .82, .08))
        if x['barre']:
            x['barre'].set_actor_location_and_rotation(x['loc'] + V(0, 0, h + 18) + droite * (-40 * (1 - r)) + unreal.MathLibrary.get_forward_vector(face) * 2, face, False, True)
            x['barre'].set_actor_scale3d(V(.02, max(.001, .8 * r), .065))

    def oublier_absents(self, presents):
        for uid in list(self.unites):
            if uid not in presents:
                x = self.unites.pop(uid)
                self.rendre('perso', x['corps'])
                self.rendre('txt', x['nom'])
                self.rendre('bloc', x['fond'])
                self.rendre('bloc', x['barre'])

    # ----- affichage immediat (refait a chaque image) -----
    def debut_image(self):
        self.utilises = {'txt': 0, 'ui': 0, 'bloc': 0}

    def fin_image(self):
        for k in ('txt', 'ui', 'bloc'):
            for a in self.immediat[k][self.utilises[k]:]:
                n = a.get_name()
                if self.cache_ui.get(n) != 'cache':
                    a.set_actor_location(CACHE, False, True)
                    self.cache_ui[n] = 'cache'

    def _ecran(self, dx, dy, d=300.0):
        fwd = unreal.MathLibrary.get_forward_vector(self.cam_rot)
        right = unreal.MathLibrary.get_right_vector(self.cam_rot)
        upv = unreal.MathLibrary.get_up_vector(self.cam_rot)
        return self.cam_loc + fwd * d + right * dx + upv * dy, fwd, upv

    def ecrire(self, txt, dx, dy, taille=7.0, couleur=(255, 255, 255), centre=False, d=299.0):
        if self.utilises['txt'] >= len(self.immediat['txt']):
            return
        a = self.immediat['txt'][self.utilises['txt']]
        self.utilises['txt'] += 1
        n = a.get_name()
        etat = (txt, taille, couleur, centre)
        if self.cache_txt.get(n) != etat:
            self.cache_txt[n] = etat
            tr = a.text_render
            tr.set_text(txt)
            tr.set_world_size(taille)
            tr.set_text_render_color(unreal.Color(couleur[0], couleur[1], couleur[2], 255))
            tr.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER if centre else unreal.HorizTextAligment.EHTA_LEFT)
            a.set_actor_hidden_in_game(False)
        loc, _, _ = self._ecran(dx, dy, d)
        a.set_actor_location_and_rotation(loc, unreal.Rotator(0, -self.cam_rot.pitch, self.cam_rot.yaw + 180), False, True)
        self.cache_ui[n] = 'vu'

    def panneau(self, tex, dx, dy, larg, haut, teinte=None, d=301.0):
        """Plan texture face a la camera ; larg/haut en unites ecran (300 = demi-largeur de l'ecran)."""
        if self.utilises['ui'] >= len(self.immediat['ui']):
            return
        a = self.immediat['ui'][self.utilises['ui']]
        self.utilises['ui'] += 1
        n = a.get_name()
        dyn = self.dyn.get(n)
        if dyn is None:
            dyn = a.static_mesh_component.create_dynamic_material_instance(0, unreal.load_asset(MATS + '/M_UI'))
            self.dyn[n] = dyn
            a.set_actor_hidden_in_game(False)
        etat = (tex, teinte)
        if self.cache_txt.get(n) != etat:
            self.cache_txt[n] = etat
            dyn.set_texture_parameter_value('Tex', self.texture(tex))
            c = teinte or (1, 1, 1)
            dyn.set_vector_parameter_value('Teinte', unreal.LinearColor(c[0], c[1], c[2], 1))
        loc, fwd, upv = self._ecran(dx, dy, d)
        droite = unreal.MathLibrary.get_right_vector(self.cam_rot)
        rot = unreal.MathLibrary.make_rot_from_zx(fwd * -1.0, droite * ROT_UI)
        a.set_actor_location_and_rotation(loc, rot, False, True)
        a.set_actor_scale3d(V(larg / 100.0, haut / 100.0, 1))
        self.cache_ui[n] = 'vu'

    # ----- interface facon Final Fantasy -----
    def icone_de(self, libelle):
        for mot, ic in ICONE_MENU:
            if libelle.startswith(mot):
                return ic
        return 'magie'

    def maj_hud(self):
        m, G, B = self.m, self.m.G, self.m.B
        lignes = m.LOG[-3:]
        if lignes:
            self.panneau('Fenetre_Journal', 0, 142, 572, 66)
            for i, l in enumerate(lignes):
                self.ecrire(l[:95], -268, 160 - i * 18, 9.5)
        donne = m.vue_donne(None) if (m.DONNE and m.mode == 'battle') else None
        abattue = getattr(self, 'donne_abattue', None)
        if abattue and self.t - abattue['t0'] > 5.0:
            abattue = self.donne_abattue = None
        if donne and donne.get('atout'):
            self.hud_donne(donne)
        elif abattue and m.mode == 'battle':
            self.hud_abattue(abattue)
        elif m.MENU and m.mode != 'map':
            items = [l for l, _ in m.MENU[:9]]
            h = 40 + 24 * len(items)
            x0, y0 = 196, 92
            self.panneau('Fenetre_Menu', x0, y0 - h / 2 + 22, 214, h)
            if m.MENUTITLE:
                self.ecrire(m.MENUTITLE[:30], x0 - 96, y0 + 8, 10.0, (245, 197, 66))
            for i, l in enumerate(items):
                y = y0 - 16 - i * 24
                self.panneau('Icone_' + self.icone_de(l), x0 - 86, y, 17, 17)
                self.ecrire(('%d  ' % (i + 1)) + l[:26], x0 - 72, y, 9.0)
        if m.mode == 'party' and m.PARTY:
            self.hud_party(m.PARTY.vue())
        elif G and G['party']:
            heros = G['party'][:8]
            self.panneau('Fenetre_Statut', 0, -136, 572, 84)
            for i, c in enumerate(heros):
                col, lig = i // 4, i % 4
                x, y = -262 + col * 280, -106 - lig * 18
                cur = B and B.get('cur') is c
                coul = (245, 197, 66) if cur else ((150, 150, 150) if c['hp'] <= 0 else (255, 255, 255))
                self.ecrire(('> ' if cur else '') + c['name'][:12] + ('  N%d' % c['lv']), x, y, 8.6, coul)
                r = max(0, c['hp']) / max(1, c['mhp'])
                self.panneau('Barre_Fond', x + 150, y, 70, 6)
                self.panneau('Barre_Ombre' if c.get('ombre') and c['hp'] <= 0 else 'Barre_PV', x + 115 + 35 * r, y, max(.5, 70 * r), 5, d=300.5)
                self.ecrire('%d/%d' % (c['hp'], c['mhp']), x + 190, y, 7.6, (200, 230, 200))
            self.ecrire('Or %d   Potions %d   Ethers %d%s' % (G['gold'], G['inv'].get('potion', 0), G['inv'].get('ether', 0),
                                                          ('   Mana %+d' % G['mana']) if abs(G['mana']) >= 50 else ''), -262, -166, 6.5, (158, 201, 255))
        if B and B.get('en'):
            vivants = [e for e in B['en'] if e['hp'] > 0][:5]
            if vivants:
                self.panneau('Fenetre_Ennemi', -196, 70 - (22 + 17 * len(vivants)) / 2 + 12, 200, 22 + 17 * len(vivants))
                for i, e in enumerate(vivants):
                    self.ecrire(e['name'][:16] + '   %d/%d' % (e['hp'], e['mhp']), -285, 70 - i * 17, 8.6, (255, 190, 190))
        if m.mode == 'title' or not G:
            self.panneau('Fenetre_Titre', 0, 60, 320, 80)
            self.ecrire('G.S.M. Next Gen V1', 0, 68, 22.0, (255, 231, 161), centre=True)
            self.ecrire('Grimoire - System - Manette', 0, 45, 8.0, (230, 210, 170), centre=True)
        if m.net_url:
            self.ecrire('Manette : ' + m.net_url, 120, -166, 6.0, (127, 209, 255))

    # ----- La Donne a l'ecran (TV) : l'Atout, le tapis ; jamais le contenu d'une main (CLAUDE.md, regle 5) -----
    @staticmethod
    def nom_carte(c):
        if c.get('img'):
            return c['img']
        if c.get('e') == 'Terrain':
            return 'C_Terrain_' + (c.get('id') or 'terrain:camp').split(':')[-1]
        return 'C_%s_%d' % (c['e'], c['v'])

    def cartes_en_ligne(self, cartes, y, larg=46, haut=64, x0=0.0):
        pas = larg + 6
        x = x0 - (len(cartes) - 1) * pas / 2.0
        for c in cartes:
            self.panneau(self.nom_carte(c), x, y, larg, haut, d=296.0)
            x += pas

    def hud_donne(self, d):
        # fenetre de l'Atout, a droite
        self.panneau('Fenetre_Menu', 196, 52, 214, 150, d=304.0)
        self.panneau('C_Atout_%d' % d['atout'], 255, 52, 70, 98, d=296.0)
        self.ecrire('LA DONNE', 96, 112, 11.0, (245, 197, 66))
        self.ecrire('Atout %d' % d['atout'], 96, 88, 14.0, (255, 231, 161))
        self.ecrire('Tache %s' % d['palier'], 96, 64, 9.0)
        self.ecrire('Il faut : %s' % d['requis'], 96, 46, 9.0)
        self.ecrire('SR %d' % d['sr'], 96, 28, 9.0)
        phase = ('%s choisit 1 a 3 cartes' % d['joueur']) if d['phase'] == 'propres' else 'Les allies pretent leurs cartes'
        self.ecrire(phase, 96, 6, 7.5, (180, 200, 255))
        # le tapis : cartes posees + soutiens + terrain, face visible
        tapis = d['tapis'] + d['soutien'] + d['table']
        self.panneau('Fenetre_Ennemi', 0, -52, 330, 84, d=304.0)
        self.ecrire('Tapis de %s   %d/3 + soutien %d/3' % (d['joueur'], len(d['tapis']), len(d['soutien']) + len(d['table'])), -155, -18, 7.5, (245, 197, 66))
        if tapis:
            self.cartes_en_ligne(tapis, -56)
        # la main : seulement le dos des cartes
        for i in range(d.get('nb_main', 0)):
            self.panneau(d.get('dos') or 'C_Dos', -268 + i * 13, -52, 28, 40, d=297.0 - i * 0.05)

    def hud_abattue(self, e):
        cartes = [{'img': n} for n in e.get('imgs', [])] or ([{'v': v, 'e': ens} for v, ens in e.get('cartes', [])] + [{'v': v, 'e': ens} for v, ens in e.get('soutien', []) if ens != 'Terrain'])
        self.panneau('Fenetre_Ennemi', 0, -40, 380, 108, d=304.0)
        self.cartes_en_ligne(cartes, -48)
        if e.get('atout'):
            self.panneau('C_Atout_%d' % e['atout'], 162, -48, 46, 64, d=296.0)
        ok = e.get('succes')
        self.ecrire('%s : %s' % ((e.get('main') or '').upper(), DEGRE_TXT.get(e.get('degre'), e.get('degre', ''))), 0, 0, 13.0,
                    (255, 220, 110) if ok else (255, 140, 140), centre=True)

    def grille(self, cellules, curseur):
        voulu = [(c, '#4a90e2') for c in cellules] + ([(curseur, '#f5c542')] if curseur else [])
        for (x, y), coul in voulu:
            if self.utilises['bloc'] >= len(self.immediat['bloc']):
                break
            a = self.immediat['bloc'][self.utilises['bloc']]
            self.utilises['bloc'] += 1
            n = a.get_name()
            if self.cache_txt.get(n) != coul:
                self.cache_txt[n] = coul
                a.static_mesh_component.set_material(0, self.mat(coul))
                a.set_actor_hidden_in_game(False)
            a.set_actor_location_and_rotation(V(x * T + T / 2, y * T + T / 2, 4 if coul != '#f5c542' else 6), unreal.Rotator(0, 0, 0), False, True)
            a.set_actor_scale3d(V(1.8, 1.8, .03) if coul != '#f5c542' else V(1.95, 1.95, .02))
            self.cache_ui[n] = 'vu'

    def plateau_party(self, P):
        cases = party_cases(P['n'])
        for k, c in enumerate(P['cases']):
            if self.utilises['bloc'] >= len(self.immediat['bloc']):
                break
            coul = PARTY_COUL.get(c['type'], PARTY_COUL['cachee'])
            self._bloc_immediat(coul, cases[k] + V(0, 0, 6 if c['vu'] or k == P['pos'] else 3), V(2.9, 2.9, .07 if c['type'] != 'etape' else .2))
        if P['pos'] >= 0 and self.utilises['bloc'] < len(self.immediat['bloc']):      # repere au-dessus du groupe
            self._bloc_immediat('#f5c542', cases[P['pos']] + V(0, 0, 230 + 15 * math.sin(self.t * 3)), V(.3, .3, .3), unreal.Rotator(45, self.t * 90 % 360, 45))

    def _bloc_immediat(self, coul, loc, ech, rot=None):
        a = self.immediat['bloc'][self.utilises['bloc']]
        self.utilises['bloc'] += 1
        n = a.get_name()
        if self.cache_txt.get(n) != coul:
            self.cache_txt[n] = coul
            m = self.mat(coul)
            if m:
                a.static_mesh_component.set_material(0, m)
            a.set_actor_hidden_in_game(False)
        a.set_actor_location_and_rotation(loc, rot or unreal.Rotator(0, 0, 0), False, True)
        a.set_actor_scale3d(ech)
        self.cache_ui[n] = 'vu'

    def hud_party(self, P):
        self.panneau('Fenetre_Statut', 0, -128, 572, 132, d=304.0)
        self.ecrire('%s : %s   case %d/%d   etape %d/5   Rejet %d' % (P['plateau'].upper(), P['titre'], max(0, P['pos'] + 1), P['n'], min(5, P['etape'] + 1), P.get('rejet', 0)),
                    -262, -76, 8.0, (245, 197, 66))
        lignes = []
        if P['prochaine_txt']:
            lignes.append('Etape %d, %s : %s' % (P['etape'] + 1, P['prochaine'], P['prochaine_txt']))
        if P['pos'] >= 0 and P['cases'][P['pos']]['vu']:
            lignes.append('Ici : ' + P['cases'][P['pos']]['vu'])
        if P['en_cours']:
            lignes.append('Quetes : ' + ' ; '.join(P['en_cours']))
        if P['phase'] == 'tirer':
            lignes.append('A %s de tirer une carte' % next((j['nom'] for j in P['joueurs'] if j['i'] == P['actif']), ''))
        for k, l in enumerate(lignes[:4]):
            self.ecrire(l[:96], -262, -98 - k * 18, 7.6, (255, 255, 255) if k else (180, 200, 255))
        if P['phase'] == 'avance' and P.get('carte'):
            self.panneau('Fenetre_Titre', -170, 50, 150, 80, d=304.0)
            self.ecrire('CARTE', -170, 70, 8.0, (230, 210, 170), centre=True)
            self.ecrire(P['carte'], -170, 46, 14.0, (255, 231, 161), centre=True)
        elif P['phase'] == 'defi':
            self.panneau('Fenetre_Titre', 0, 60, 380, 70, d=304.0)
            self.ecrire('EPREUVE : %s, palier %d' % ('RECOLTE' if P.get('jeu') == 'recolte' else 'TIMING', P.get('requis') or 1), 0, 68, 13.0, (255, 231, 161), centre=True)
            self.ecrire((P.get('defi') or '')[:60], 0, 46, 7.5, (230, 210, 170), centre=True)
        elif P['phase'] == 'fin':
            self.panneau('Fenetre_Titre', 0, 60, 380, 70, d=304.0)
            self.ecrire('QUETE TERMINEE', 0, 68, 16.0, (255, 231, 161), centre=True)
            self.ecrire('%d Loot   %d Destin   %d quete(s) secondaire(s)' % (len(P['butin']), len(P['destins']), len(P['finies'])), 0, 46, 8.0, (230, 210, 170), centre=True)

    def flottant(self, loc, txt, couleur, taille=60.0):
        a = self.prendre('txt')
        if not a:
            return
        tr = a.text_render
        tr.set_text(txt)
        tr.set_world_size(taille)
        k = _hex(couleur, lineaire=False)
        tr.set_text_render_color(unreal.Color(int(k.r * 255), int(k.g * 255), int(k.b * 255), 255))
        tr.set_editor_property('horizontal_alignment', unreal.HorizTextAligment.EHTA_CENTER)
        a.set_actor_hidden_in_game(False)
        self.flottants.append({'a': a, 't0': self.t, 'loc': loc})

    def maj_flottants(self):
        reste = []
        face = unreal.Rotator(0, -self.cam_rot.pitch, self.cam_rot.yaw + 180)
        for f in self.flottants:
            age = self.t - f['t0']
            if age > 1.2:
                self.rendre('txt', f['a'])
                continue
            f['a'].set_actor_location_and_rotation(f['loc'] + V(0, 0, 60 + age * 90), face, False, True)
            reste.append(f)
        self.flottants = reste

    def effet(self, loc, cle, taille=160.0, duree=0.45):
        """Petit effet lumineux (sprite Kenney) qui grossit et s'eteint."""
        if cle not in FX_TEX or not getattr(self, 'pool_fx', None):
            return
        self.effets = self.effets[-(NB_FX - 1):]
        self.effets.append({'loc': loc, 'cle': cle, 't0': self.t, 'taille': taille, 'duree': duree})

    def maj_effets(self):
        if not getattr(self, 'pool_fx', None):
            return
        self.effets = [e for e in self.effets if self.t - e['t0'] < e['duree']]
        cam = self.cam_loc
        for i, a in enumerate(self.pool_fx):
            if i >= len(self.effets):
                if self.dyn_fx.get(('vu', i)):
                    a.set_actor_location(CACHE, False, True)
                    self.dyn_fx[('vu', i)] = False
                continue
            e = self.effets[i]
            p = (self.t - e['t0']) / e['duree']
            n = a.get_name()
            dyn = self.dyn_fx.get(n)
            if dyn is None:
                mat = unreal.load_asset(MATS + '/M_FX')
                if not mat:
                    return
                dyn = a.static_mesh_component.create_dynamic_material_instance(0, mat)
                self.dyn_fx[n] = dyn
                a.set_actor_hidden_in_game(False)
            if self.dyn_fx.get(('tex', i)) != e['cle']:
                tex = self.textures.get('fx_' + e['cle']) or unreal.load_asset('%s/%s' % (FX, FX_TEX[e['cle']]))
                self.textures['fx_' + e['cle']] = tex
                dyn.set_texture_parameter_value('Tex', tex)
                self.dyn_fx[('tex', i)] = e['cle']
            k = _hex(FX_COULEUR.get(e['cle'], '#ffffff'))
            f = max(0.0, 1.0 - p) ** 1.3 * 4.0
            dyn.set_vector_parameter_value('Teinte', unreal.LinearColor(k.r * f, k.g * f, k.b * f, 1))
            vers_cam = unreal.MathLibrary.normal(cam - e['loc'])
            droite = unreal.MathLibrary.get_right_vector(self.cam_rot)
            rot = unreal.MathLibrary.make_rot_from_zx(vers_cam, droite)
            a.set_actor_location_and_rotation(e['loc'] + vers_cam * 40.0, rot, False, True)
            t = e['taille'] * 1.4 * (0.6 + 0.7 * p) / 100.0
            a.set_actor_scale3d(V(t, t, 1))
            self.dyn_fx[('vu', i)] = True

    def viser(self, loc, rot, k=0.08):
        self.cam_loc = self.cam_loc + (loc - self.cam_loc) * k
        dy = (rot.yaw - self.cam_rot.yaw + 180) % 360 - 180
        self.cam_rot = unreal.Rotator(0, self.cam_rot.pitch + (rot.pitch - self.cam_rot.pitch) * k, self.cam_rot.yaw + dy * k)
        try:
            self.editeur.set_level_viewport_camera_info(self.cam_loc, self.cam_rot)
        except Exception:
            pass

    def lire_evenements(self):
        for e in self.m.evenements:
            if e.get('n', 0) <= self.derniere_evt:
                continue
            self.derniere_evt = e.get('n', 0)
            x = self.unites.get(e.get('uid'))
            ty = e['type']
            if ty == 'attaque' and x:
                self.jouer(x, e.get('k') if e.get('k') in ANIM_KAYKIT else 'phys', False, True)
                self.coup[e.get('cible')] = e.get('k') or 'phys'
            elif ty == 'sort' and x:
                self.jouer(x, e.get('k') if e.get('k') in ANIM_KAYKIT else 'mag', False, True)
                if x['loc'] is not None:
                    self.effet(x['loc'] + V(0, 0, 20), 'lance', 260, 0.6)
                if e.get('cible'):
                    self.coup[e.get('cible')] = e.get('k') or 'mag'
            elif ty in ('degats', 'soin') and x and x['loc'] is not None:
                coul = '#7be0a0' if ty == 'soin' else '#ff5a4a'
                self.flottant(x['loc'] + V(0, 0, x['haut']), ('+%d' if ty == 'soin' else '%d') % e.get('v', 0), coul, 70 if e.get('ratio', 0) >= .35 else 55)
                centre = x['loc'] + V(0, 0, x['haut'] * 0.55)
                if ty == 'soin':
                    self.effet(centre, 'heal', 220, 0.7)
                else:
                    self.effet(centre, self.coup.pop(e.get('uid'), 'phys'), 200, 0.35)
                    self.effet(centre, 'crit' if e.get('ratio', 0) >= .35 else 'touche', 150, 0.4)
                if ty == 'degats' and not e.get('ko'):
                    self.jouer(x, 'touche', False, True)
                elif e.get('ko'):
                    self.effet(x['loc'] + V(0, 0, 40), 'ko', 260, 0.9)
            elif ty == 'pm' and x and x['loc'] is not None:
                self.flottant(x['loc'] + V(0, 0, x['haut']), '+%d PM' % e.get('v', 0), '#8fb8ff', 50)
                self.effet(x['loc'] + V(0, 0, x['haut'] * 0.5), 'pm', 200, 0.6)
            elif ty == 'niveau' and x and x['loc'] is not None:
                self.jouer(x, 'niveau', False, True)
                self.flottant(x['loc'] + V(0, 0, x['haut'] + 30), 'NIVEAU !', '#f5c542', 60)
                self.effet(x['loc'] + V(0, 0, x['haut'] * 0.5), 'niveau', 320, 0.9)
            elif ty == 'victoire':
                for y in self.unites.values():
                    if not y['ennemi'] and not y['ko']:
                        self.jouer(y, 'victoire', False, True)
            elif ty == 'd5_issue' and self.m.PARTY:
                for J in self.m.PARTY.j:
                    y = self.unites.get(self.m.G['party'][J['i']].get('uid'))
                    if y and y['loc'] is not None:
                        if e.get('ok'):
                            self.jouer(y, 'victoire', False, True)
                        self.effet(y['loc'] + V(0, 0, y['haut'] * 0.5), 'niveau' if e.get('ok') else 'ko', 260, 0.8)
            elif ty == 'donne':
                # on garde la donne abattue a l'ecran quelques secondes (tapis + resultat)
                self.donne_abattue = dict(e, t0=self.t, joueur=(self.m.G and next((u['name'] for u in self.m.G['party'] if u.get('uid') == e.get('uid')), '')) or '')
                if x and x['loc'] is not None:
                    self.effet(x['loc'] + V(0, 0, x['haut'] * 0.6), 'crit' if e.get('succes') else 'ko', 240, 0.7)

    def maj(self, dt):
        if not self.lier():
            return
        self.t += dt
        m = self.m
        self.debut_image()
        self.lire_evenements()
        presents = set()
        G, B = m.G, m.B
        mode = m.mode
        if mode == 'title' or not G:
            a = self.t * 0.05
            c = V(D.W * T / 2, D.H * T / 2, 0)
            self.viser(c + V(math.cos(a) * 3200, math.sin(a) * 3200, 2400), unreal.Rotator(0, -32, math.degrees(a) + 180), 0.05)
        elif mode == 'battle' and B and not B.get('grid'):
            tuile = D.CARTE[G['y']][G['x']]
            lieu = 'donjon' if (B.get('lieu') or tuile == 'D') else ('foret' if tuile == 'f' else 'dehors')
            A = ARENES[lieu]
            actifs = [c for c in G['party'] if not c.get('assist')]
            aides = [c for c in G['party'] if c.get('assist')]
            for i, c in enumerate(actifs):
                presents.add(c['uid'])
                self.placer(c, A + V(420, -260 + i * 240, 0), 180)
            for i, c in enumerate(aides):
                presents.add(c['uid'])
                self.placer(c, A + V(720, -190 + i * 240, 0), 180)
            for i, e in enumerate(B['en']):
                if e.get('mort'):
                    continue
                presents.add(e['uid'])
                self.placer(e, A + V(-380 - (i % 2) * 200, -280 + i * 220, 0), 0, True)
            cur = B.get('cur')
            cible = A
            if cur and cur.get('uid') in self.unites and self.unites[cur['uid']]['loc'] is not None:
                cible = A + (self.unites[cur['uid']]['loc'] - A) * 0.25
            self.viser(cible + V(560, 1250, 470), unreal.Rotator(0, -14, -90))
        elif mode == 'battle' and B and B.get('grid'):
            g = B['grid']
            for u in G['party'] + B['en']:
                if u.get('mort') or 'gx' not in u:
                    continue
                presents.add(u['uid'])
                ennemi = not any(u is p for p in G['party'])
                self.placer(u, V((g['x0'] + u['gx']) * T + T / 2, (g['y0'] + u['gy']) * T + T / 2, 0), 0 if ennemi else 180, ennemi)
            sel = B.get('sel')
            cells = [(g['x0'] + x, g['y0'] + y) for (x, y) in (sel['cells'] if sel else [])]
            cur = (g['x0'] + B.get('cx', 0), g['y0'] + B.get('cy', 0)) if sel else None
            self.grille(cells, cur)
            cx, cy = (g['x0'] + g['w'] / 2) * T, (g['y0'] + g['h'] / 2) * T
            self.viser(V(cx, cy + 2000, 2200), unreal.Rotator(0, -50, -90))
        elif mode == 'party' and m.PARTY:
            P = m.PARTY.vue()
            cases = party_cases(P['n'])
            self.plateau_party(P)
            ici = cases[P['pos']] if P['pos'] >= 0 else cases[0] + V(-PARTY_PAS, 0, 0)
            for k, j in enumerate(P['joueurs']):
                c = G['party'][j['i']]
                presents.add(c['uid'])
                x = self.unite(c)
                loc = ici + V(-80 + 80 * (k % 3), -60 + 100 * (k // 3), 0)
                if x and x['loc'] is not None:
                    loin = (x['loc'] - loc).length() > 40
                    if loin and x['anim'] != 'course':
                        self.jouer(x, 'course')
                    elif not loin and x['anim'] == 'course':
                        self.jouer(x, 'idle')
                self.placer(c, loc, 0)
            A = ARENES['donjon']
            self.viser(A + V(0, 2000, 1900), unreal.Rotator(0, -42, -90), 0.06)
        elif mode in ('scene', 'result') and G.get('lieu') and D.CARTE[G['y']][G['x']] == 'D':
            A = ARENES['donjon']
            for i, c in enumerate(G['party']):
                presents.add(c['uid'])
                self.placer(c, A + V(300 + (i % 3) * 260, -200 + (i // 3) * 300, 0), 180)
            self.viser(A + V(300, 1800, 700), unreal.Rotator(0, -16, -100))
        else:
            L = G['party'][0]
            for c in G['party']:
                if c.get('mort') or c.get('perdu'):
                    continue
                presents.add(c['uid'])
                x = self.unite(c)
                if x:
                    if mode == 'map' and m.horloge - c.get('bouge', -9) < .15:
                        self.jouer(x, 'course')
                    elif x['anim'] == 'course':
                        self.jouer(x, 'idle')
                self.placer(c, V(c['px'] * T, c['py'] * T, 0), math.degrees(c.get('dir', math.pi / 2)), lisse=False)
            if mode == 'town':
                self.viser(V(D.VX * T + T / 2, D.VY * T + 900, 700), unreal.Rotator(0, -26, -90))
            else:
                self.viser(V(L['px'] * T, L['py'] * T + 1300, 1300), unreal.Rotator(0, -42, -90), 0.12)
        self.oublier_absents(presents)
        self.maj_flottants()
        self.maj_effets()
        self.maj_hud()
        self.fin_image()
