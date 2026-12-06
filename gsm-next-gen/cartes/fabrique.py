"""Cartes de La Donne pour la TV (Unreal). Faces et terrain : gabarits vierges de Samir (« Planche 1 a 9 » et « Planche 10 »),
ronds remplis par l'enseigne, contenu du « deck a imprimer A4 ». Ancienne mise en page d'apres le gabarit de Samir « la-donne-deck-a-imprimer-a4.html » (Drive) :
coins valeur + enseigne (4 lettres), cadre, grande valeur, art d'enseigne, nom, legende du domaine, 2 « MAUDIT ».
Briques reprises : dos Kenney Boardgame Pack (CC0), icones game-icons.net (CC-BY 3.0 : Lorc, Delapouite), police Cinzel (OFL).
Couleurs par enseigne : ajout pour l'ecran (le deck papier est a colorier a la main)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
sys.path.insert(0, '/home/claude/gsmng/Content/Python')
from gsm.ladonne import ENSEIGNES, PALIERS
W, H = 256, 372                      # format poker 63,5 x 92,5 mm
MM = W / 63.5
F = '/home/claude/moisson/gfonts/ofl/cinzel/Cinzel[wght].ttf'
KEN = '/home/claude/moisson/kenney/2d/Boardgame Pack/Cards/'
OUT = '/mnt/user-data/outputs/cartes/'
# repris tels quels du deck a imprimer (Drive)
DECK = {'Epees': ('ÉPÉES', 'Violence, contrainte, tranchant'), 'Batons': ('BÂTONS', 'Célérité, discrétion, esquive'),
        'Boucliers': ('BOUCLIERS', 'Protection, endurance, ancrage'), 'Deniers': ('DENIERS', 'Logique, analyse, structures'),
        'Parchemins': ('PARCHEMINS', "Perception, érudition, liens d'âme"), 'Coupes': ('COUPES', 'Charme, présence, illusions')}
TERRAIN = {'position': ('POSITION AVANTAGEUSE', 9, 'PERMANENTE', 'CIBLÉE'), 'couverture': ('COUVERTURE', 8, 'PERMANENTE', 'AoE'),
           'fetiche': ('FÉTICHE DE FORTUNE', 7, 'ÉPHÉMÈRE', 'CIBLÉE'), 'instable': ('TERRAIN INSTABLE', 5, 'ÉPHÉMÈRE', 'AoE'),
           'relais': ("RELAIS D'ALLIÉ", 6, 'ÉPHÉMÈRE', 'CIBLÉE'), 'camp': ('CAMP RETRANCHÉ', 10, 'PERMANENTE', 'CIBLÉE'),
           'marque': ('MARQUE DU PLAN', 4, 'ÉPHÉMÈRE', 'AoE'), 'barricade': ('BARRICADE', 8, 'PERMANENTE', 'AoE')}
ROMAIN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']
TAROT_NOMS = ['Le Bateleur', 'La Papesse', "L'Impératrice", "L'Empereur", 'Le Pape', "L'Amoureux", 'Le Chariot', 'La Justice', "L'Ermite",
              'La Roue', 'La Force', 'Le Pendu', "L'Arcane sans nom", 'Tempérance', 'Le Diable', 'La Maison Dieu', "L'Étoile", 'La Lune',
              'Le Soleil', 'Le Jugement']
# legendes des paliers : REGLES.md v11 (4/12, plus recent que le deck papier du 16/10)
LEGENDE = {'facile': 'FACILE · PAIRE ≥ SR', 'normale': 'NORMALE · DOUBLE PAIRE', 'complexe': 'COMPLEXE · BRELAN',
           'difficile': 'DIFFICILE · QUINTE', 'heroique': 'HÉROÏQUE · FULL', 'impossible': 'IMPOSSIBLE · QUINTE FLUSH 6-10'}
COUL = {'Epees': (45, 79, 138), 'Batons': (47, 107, 47), 'Boucliers': (138, 90, 34), 'Deniers': (154, 122, 0),
        'Parchemins': (106, 61, 143), 'Coupes': (160, 40, 40), 'Terrain': (70, 96, 60), 'Atout': (150, 110, 20)}
NOIR = (20, 20, 20)


def police(t, sans=False):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if sans else F, t)
    if not sans:
        try:
            f.set_variation_by_axes([800])
        except Exception:
            pass
    return f


def icone(nom, taille, coul):
    ic = Image.open('icones/%s.png' % nom).convert('RGBA').resize((taille, taille), Image.LANCZOS)
    m = ImageChops.multiply(ic.split()[3], ic.convert('L'))
    p = Image.new('RGBA', ic.size, coul + (255,))
    p.putalpha(m)
    return p


def centre(d, y, t, f, c):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c)


def base(coul, double=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, W - 2, H - 2), 16, fill=(252, 250, 244, 255), outline=NOIR, width=3)
    x0, y0, x1, y1 = 4 * MM, 12 * MM, W - 4 * MM, H - 12 * MM          # .frame { inset: 12mm 4mm }
    d.rounded_rectangle((x0, y0, x1, y1), int(2 * MM), outline=coul, width=6 if double else 2)
    if double:
        d.rounded_rectangle((x0 + 7, y0 + 7, x1 - 7, y1 - 7), int(2 * MM), outline=coul, width=2)
    return im, d


def coins(im, d, v, code, coul):
    """coins haut-gauche et bas-droite, dans la marge au-dessus / au-dessous du cadre"""
    for rot in (False, True):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dc = ImageDraw.Draw(c)
        fv, fs = police(30), police(13, sans=True)
        dc.text((12, 6), str(v), font=fv, fill=coul)
        dc.text((14 + dc.textlength(str(v), font=fv) + 6, 18), code, font=fs, fill=coul)
        im.alpha_composite(c.rotate(180) if rot else c)


GAB_X, GAB_Y = [57, 320, 585, 848], [62, 427, 793, 1160]


def gabarit(v):
    """Case vierge du gabarit de Samir (« Planche 1 a 9 » / « Planche 10 », Drive Squall/Prototype) pour la valeur v."""
    from PIL import ImageOps
    if v == 10:
        src, i = 'src/gabarit_10.jpg', 0
    else:
        src, i = 'src/gabarit_1-9.jpg', v - 1
    im = Image.open(src).convert('L')
    r, c = divmod(i, 3)
    cell = im.crop((GAB_X[c], GAB_Y[r], GAB_X[c + 1], GAB_Y[r + 1]))
    cell = ImageOps.autocontrast(cell, cutoff=2)                 # papier photographie -> blanc net
    cell = cell.point(lambda x: 255 if x > 200 else x)
    out = cell.convert('RGBA').resize((W, H), Image.LANCZOS)
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((6, 4, W - 7, H - 5), 16, fill=255)   # bords de la photo retires
    out.putalpha(m)
    return out


def rond(im, cx, cy, r, ens, c):
    """Remplit un rond vide du gabarit avec l'enseigne."""
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255), outline=c + (255,), width=3)
    t = int(r * 1.4)
    im.alpha_composite(icone(ens, t, c), (int(cx - t / 2), int(cy - t / 2)))


def trouver_rond(cell, x0, y0, x1, y1):
    """Cherche le rond vide du gabarit dans une zone : centre et rayon ou l'anneau d'encre est le plus net."""
    import math
    g = cell.convert('L')
    best = (0, None)
    for r in range(14, 26, 2):
        pts = [(math.cos(k / 40 * 6.2832), math.sin(k / 40 * 6.2832)) for k in range(40)]
        for cy in range(y0, y1, 2):
            for cx in range(x0, x1, 2):
                encre = sum(1 for dx, dy in pts if 0 <= int(cx + r * dx) < W and 0 <= int(cy + r * dy) < H and g.getpixel((int(cx + r * dx), int(cy + r * dy))) < 150)
                dedans = g.getpixel((cx, cy)) > 200
                if dedans and encre > best[0]:
                    best = (encre, (cx, cy, r))
    return best[1] if best[0] >= 30 else None


def face(v, ens):
    c = COUL[ens]
    code, dom = DECK[ens]
    im = gabarit(v)
    d = ImageDraw.Draw(im)
    for zone in ((14, 60, 70, 130), (186, 240, 246, 330)):
        t = trouver_rond(im, *zone)
        if t:
            rond(im, t[0], t[1], t[2], ens, c)
    ic = 96
    im.alpha_composite(icone(ens, ic, c), ((W - ic) // 2, 118))
    centre(d, 222, code, police(17, sans=True), c)
    leg = 'MAUDIT · +1 REJET · À CRU = FIASCO' if v == 2 else dom
    lignes, cur = [], ''
    for mot in leg.split(' '):
        if len(cur) + len(mot) > 20 and cur:
            lignes.append(cur); cur = mot
        else:
            cur = (cur + ' ' + mot).strip()
    lignes.append(cur)
    for i, l in enumerate(lignes):
        centre(d, 246 + 14 * i, l, police(10, sans=True), (60, 60, 60))
    if v == 2:
        centre(d, 92, 'MAUDIT', police(13, sans=True), (20, 20, 20))
    return im


def atout(n):
    """Atout du tarot A JOUER (Tarot Nouveau : chiffres arabes en coin, dessin reversible tete-beche),
    pas du tarot divinatoire : ni nom ni symbole d'arcane. Carte du MJ (REGLES §3 et §5)."""
    bleu, or_ = (40, 60, 120), (150, 110, 20)
    p = next(x for x in PALIERS if n <= x['max'])
    tache, main = LEGENDE[p['nom']].split(' · ')
    moitie = Image.new('RGBA', (W, H // 2), (0, 0, 0, 0))
    dm = ImageDraw.Draw(moitie)
    f = police(26)
    dm.text((22, 18), str(n), font=police(20), fill=bleu)                # index de coin
    dm.text((W / 2 - dm.textlength(str(n), font=police(92)) / 2, 24), str(n), font=police(92), fill=bleu)
    dm.text((W / 2 - dm.textlength('ATOUT', font=police(15, sans=True)) / 2, 132), 'ATOUT', font=police(15, sans=True), fill=or_)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, W - 2, H - 2), 16, fill=(252, 248, 236, 255), outline=(30, 30, 30, 255), width=3)
    d.rounded_rectangle((10, 10, W - 11, H - 11), 10, outline=bleu, width=3)
    d.rounded_rectangle((15, 15, W - 16, H - 16), 8, outline=bleu, width=1)
    im.alpha_composite(moitie, (0, 0))
    im.alpha_composite(moitie.rotate(180), (0, H - H // 2))               # tete-beche, comme le tarot a jouer
    d.rectangle((18, H / 2 - 20, W - 19, H / 2 + 20), fill=(40, 60, 120, 255))
    centre(d, H / 2 - 17, 'TÂCHE ' + tache, police(12, sans=True), (245, 197, 66))
    centre(d, H / 2 + 1, 'IL FAUT : ' + main, police(11, sans=True), (255, 255, 255))
    return im


def terrain(cle):
    nom, val, duree, portee = TERRAIN[cle]
    c = COUL['Terrain']
    im = gabarit(val)
    d = ImageDraw.Draw(im)
    for zone in ((14, 60, 70, 130), (186, 240, 246, 330)):
        t = trouver_rond(im, *zone)
        if t:
            rond(im, t[0], t[1], t[2], 'Terrain', c)
    ic = 84
    im.alpha_composite(icone('Terrain', ic, c), ((W - ic) // 2, 122))
    centre(d, 218, nom if len(nom) < 18 else nom[:nom.rfind(' ', 0, 18)], police(13, sans=True), c)
    if len(nom) >= 18:
        centre(d, 236, nom[nom.rfind(' ', 0, 18) + 1:], police(13, sans=True), c)
    centre(d, 256, 'TERRAIN · %s' % duree, police(9, sans=True), (60, 60, 60))
    centre(d, 270, 'PORTÉE %s' % portee, police(9, sans=True), (60, 60, 60))
    return im


def dos():
    k = Image.open(KEN + 'cardBack_green3.png').convert('RGBA').resize((W, H), Image.LANCZOS)   # brique Kenney (CC0)
    r, g, b, a = k.split()
    k = Image.merge('RGBA', (ImageChops.multiply(g, Image.new('L', k.size, 120)), ImageChops.multiply(g, Image.new('L', k.size, 90)),
                             ImageChops.multiply(g, Image.new('L', k.size, 200)), a))   # teinte violette
    d = ImageDraw.Draw(k)
    d.ellipse((W / 2 - 86, H / 2 - 62, W / 2 + 86, H / 2 + 62), fill=(52, 40, 92, 255), outline=(245, 197, 66, 255), width=4)
    centre(d, H / 2 - 18, 'LA DONNE', police(28), (245, 197, 66))
    return k


if __name__ == '__main__':
    n = 0
    for e in ENSEIGNES:
        for v in range(2, 11):
            face(v, e).save(OUT + 'C_%s_%d.png' % (e, v)); n += 1
    dos().save(OUT + 'C_Dos.png'); n += 1
    for a in range(1, 22):
        atout(a).save(OUT + 'C_Atout_%d.png' % a); n += 1
    for k in TERRAIN:
        terrain(k).save(OUT + 'C_Terrain_%s.png' % k); n += 1
    print(n, 'cartes')
