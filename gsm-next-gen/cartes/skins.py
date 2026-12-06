"""Skins de decks La Donne, d'apres le Drive de Samir (dossier « 06 - Sprite PJ / Atouts »).

Modele suivi : « Squall - Planche 1 a 9 - Couleur » / « Planche 10 - Couleur » (dossier Squall/Beta/Face) :
le cadre reste au trait (planche a colorier), le personnage est remplace par son sprite en couleur
sur un fond sombre, et les ronds vides servent a marquer l'enseigne.
On applique ce modele aux planches au trait de Kael Vent des Cimes, Milo et Trixelle (sprites colores du Drive).
Mitch : sa grenouille fournie par Samir, la forme monture sellee visible par le groupe (handout Mitch G Frog).
Squall : la planche couleur existe deja -> utilisee telle quelle ; dos par enseigne (Dos 1 a 4) quand il existe."""
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, '.')
import fabrique as FB
from fabrique import W, H, COUL, police, icone, ENSEIGNES

S = 'src/'
# Poses des sprites : feuilles 3 colonnes x 4 lignes (0 face, 1 dos, 2 profil gauche, 3 profil droit)
FACE, DOS, GAUCHE, DROITE = 0, 1, 2, 3
SKINS = {
    'squall': {'planches': [(S + 'squall_couleur_1-9.png', [1, 2, 3, 4, 5, 6, 7, 8, 9], (0.02, 0.985, 0.012, 0.99)),
                            (S + 'squall_couleur_10.png', [10] * 9, (0.02, 0.985, 0.012, 0.99))],
               'dos': {e: S + 'squall_dos_%s.png' % e for e in ('Epees', 'Batons', 'Boucliers', 'Deniers')},
               'dos_defaut': S + 'squall_dos.png'},
    'kael': {'planches': [(S + 'kael_1-9.jpg', [1, 2, 3, 4, 5, 6, 7, 8, 9], None)], 'sprite': S + 'sprite_kael.png',
             'poses': {1: DOS, 2: DOS, 3: GAUCHE, 4: GAUCHE, 5: FACE, 6: FACE, 7: FACE, 8: FACE, 9: DROITE},
             'dos_planche': S + 'kael_dos.jpg'},
    'milo': {'planches': [(S + 'milo_2-10.jpg', [2, 3, 4, 5, 6, 7, 8, 9, 10], None)], 'sprite': S + 'sprite_milo.png',
             'poses': {2: DOS, 3: DROITE, 4: FACE, 5: FACE, 6: DROITE, 7: FACE, 8: DOS, 9: FACE, 10: FACE}},
    'trixelle': {'planches': [(S + 'trixelle_2-10.jpg', [2, 3, 4, 5, 6, 7, 8, 9, 10], None)], 'sprite': S + 'sprite_trixelle.png',
                 'poses': {2: FACE, 3: DROITE, 4: FACE, 5: 2, 6: 1, 7: DROITE, 8: FACE, 9: 1, 10: FACE}},
    # Mitch : SA grenouille, « Forme monture (visible par le groupe) » du handout « Mitch G Frog - Handout » (Drive de Samir),
    # selle libre pour Milo, seulement l'excédent de bagages derrière la selle (Milo garde sur lui vielle, épée, dague)
    'mitch': {'planches': [(S + 'mitch_2-10.jpg', [2, 3, 4, 5, 6, 7, 8, 9, 10], None)], 'portrait': S + 'mitch_monture_excedent.png'},
}


def cases(planche, marges=None):
    im = Image.open(planche).convert('RGB')
    w, h = im.size
    x0, x1, y0, y1 = marges or (0.033, 0.967, 0.032, 0.970)
    x0, x1, y0, y1 = x0 * w, x1 * w, y0 * h, y1 * h
    cw, ch = (x1 - x0) / 3, (y1 - y0) / 3
    return [im.crop((int(x0 + c * cw + 4), int(y0 + r * ch + 4), int(x0 + (c + 1) * cw - 4), int(y0 + (r + 1) * ch - 4)))
            for r in range(3) for c in range(3)]


def pose(feuille, ligne):
    """Le personnage de la colonne du milieu, a la ligne demandee, decoupe au plus juste."""
    im = Image.open(feuille).convert('RGB')
    w, h = im.size
    case = im.crop((w // 3, ligne * h // 4, 2 * w // 3, (ligne + 1) * h // 4))
    fond = case.getpixel((1, 1))
    masque = case.convert('L').point(lambda v: 255 if v > sum(fond) / 3 + 30 else 0)
    bb = masque.getbbox() or (0, 0, case.size[0], case.size[1])
    return case.crop((max(0, bb[0] - 4), max(0, bb[1] - 4), min(case.size[0], bb[2] + 4), min(case.size[1], bb[3] + 4))), fond


def coloriser(cellule, sprite, fond, lisse=False):
    """Modele Squall : rectangle sombre au centre de la carte au trait, sprite colore dedans (pixels nets)."""
    c = cellule.convert('RGBA')
    cw, ch = c.size
    bx0, by0, bx1, by1 = int(cw * 0.17), int(ch * 0.12), int(cw * 0.83), int(ch * 0.86)
    ImageDraw.Draw(c).rectangle((bx0, by0, bx1, by1), fill=fond + (255,))
    k = min((bx1 - bx0 - 8) / sprite.size[0], (by1 - by0 - 8) / sprite.size[1])
    sp = sprite.resize((max(1, int(sprite.size[0] * k)), max(1, int(sprite.size[1] * k))), Image.LANCZOS if lisse else Image.NEAREST).convert('RGBA')
    c.alpha_composite(sp, (bx0 + (bx1 - bx0 - sp.size[0]) // 2, by0 + (by1 - by0 - sp.size[1]) // 2))
    return c


def remplir(cellule, img):
    """Image du personnage en entier dans le cadre central de la planche ; son propre fond est prolonge en haut et en bas."""
    c = cellule.convert('RGBA')
    cw, ch = c.size
    bx0, by0, bx1, by1 = int(cw * 0.17), int(ch * 0.12), int(cw * 0.83), int(ch * 0.86)
    bw, bh = bx1 - bx0, by1 - by0
    k = bw / img.size[0]
    r = img.convert('RGB').resize((bw, max(1, int(img.size[1] * k))), Image.LANCZOS)
    y = max(0, (bh - r.size[1]) // 2)
    fond = Image.new('RGB', (bw, bh))
    fond.paste(r.crop((0, 0, bw, 1)).resize((bw, y + 1)), (0, 0))                      # haut : ligne du haut etiree
    fond.paste(r.crop((0, r.size[1] - 1, bw, r.size[1])).resize((bw, bh - y - r.size[1] + 1)), (0, y + r.size[1] - 1))
    fond.paste(r, (0, y))
    c.paste(fond.convert('RGBA'), (bx0, by0))
    return c


def contenir(img, fond=(20, 20, 20)):
    """Met une image dans le format carte sans la deformer."""
    k = min(W / img.size[0], H / img.size[1])
    r = img.convert('RGBA').resize((int(img.size[0] * k), int(img.size[1] * k)), Image.LANCZOS)
    out = Image.new('RGBA', (W, H), fond + (255,))
    out.alpha_composite(r, ((W - r.size[0]) // 2, (H - r.size[1]) // 2))
    return out


def arrondir(img):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, H - 1), 16, fill=255)
    img = img.convert('RGBA')
    img.putalpha(m)
    return img


def carte_skin(art, v, ens):
    c = COUL[ens]
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, W - 2, H - 2), 16, fill=(255, 255, 255, 255), outline=c, width=6)
    im.alpha_composite(art.resize((W - 16, H - 16), Image.LANCZOS).convert('RGBA'), (8, 8))
    # enseigne : badge rond (comme les ronds vides de la planche Squall) ; valeur du jeu en bas a droite
    d.ellipse((10, H - 70, 70, H - 10), fill=(255, 255, 255, 240), outline=c, width=4)
    im.alpha_composite(icone(ens, 40, c), (20, H - 60))
    d.rounded_rectangle((W - 70, H - 58, W - 10, H - 12), 10, fill=c + (235,))
    f = police(30)
    t = str(v)
    d.text((W - 40 - d.textlength(t, font=f) / 2, H - 54), t, font=f, fill=(255, 255, 255))
    if v == 2:
        d.rounded_rectangle((W / 2 - 50, 14, W / 2 + 50, 38), 8, fill=(20, 20, 20, 230))
        FB.centre(d, 17, 'MAUDIT', police(14, sans=True), (255, 255, 255))
    return im


def construire(nom, cfg):
    arts = {}
    for planche, vals, marges in cfg['planches']:
        for v, cell in zip(vals, cases(planche, marges)):
            arts.setdefault(v, cell)
    if cfg.get('portrait'):
        img = Image.open(cfg['portrait']).convert('RGB')
        fond = img.getpixel((8, 8))
        for v in list(arts):
            arts[v] = remplir(arts[v], img)
    if cfg.get('vues'):
        for v in list(arts):
            sp = Image.open(cfg['vues'][cfg['poses_vues'].get(v, 3)]).convert('RGBA')
            arts[v] = coloriser(arts[v], sp, (24, 30, 46), lisse=True)
    if cfg.get('sprite'):
        for v in list(arts):
            sp, fond = pose(cfg['sprite'], cfg['poses'].get(v, FACE))
            arts[v] = coloriser(arts[v], sp, fond)
    n = 0
    for e in ENSEIGNES:
        for v in range(2, 11):
            art = arts.get(v) or arts[max(arts)]      # pas d'illustration pour ce chiffre : la plus haute de la planche
            carte_skin(art, v, e).save(FB.OUT + 'S_%s_%s_%d.png' % (nom, e, v)); n += 1
    dos_ens = cfg.get('dos', {})
    for e in ENSEIGNES:
        src = dos_ens.get(e)
        if src:
            img = Image.open(src).convert('RGB')
            w, h = img.size
            img = img.crop((int(w * 0.235), 0, int(w * 0.765), h))      # la carte est au centre de l'image
            arrondir(contenir(img)).save(FB.OUT + 'S_%s_Dos_%s.png' % (nom, e)); n += 1
    if cfg.get('dos_defaut'):
        src = Image.open(cfg['dos_defaut']).convert('RGB')
        w, h = src.size
        cw = int(h * W / H)
        arrondir(src.crop(((w - cw) // 2, 0, (w + cw) // 2, h)).resize((W, H), Image.LANCZOS)).save(FB.OUT + 'S_%s_Dos.png' % nom); n += 1
    if cfg.get('dos_planche'):
        arrondir(cases(cfg['dos_planche'])[4].resize((W, H), Image.LANCZOS)).save(FB.OUT + 'S_%s_Dos.png' % nom); n += 1
    return n


if __name__ == '__main__':
    import glob, os
    for f in glob.glob(FB.OUT + 'S_*.png'):
        os.remove(f)
    total = 0
    for nom, cfg in SKINS.items():
        total += construire(nom, cfg)
    print(total, 'cartes de skins :', ', '.join(SKINS))
