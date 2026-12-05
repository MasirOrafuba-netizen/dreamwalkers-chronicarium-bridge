"""Cartes de La Donne pour la TV (Unreal), d'apres le gabarit de Samir « la-donne-deck-a-imprimer-a4.html » (Drive) :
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


def face(v, ens):
    c = COUL[ens]
    code, dom = DECK[ens]
    maudit = v == 2
    im, d = base(c, maudit)
    coins(im, d, v, code[:4], c)
    if maudit:
        centre(d, 58, 'MAUDIT', police(13, sans=True), NOIR)
    centre(d, 80, str(v), police(84), c)
    ic = 78
    im.alpha_composite(icone(ens, ic, c), ((W - ic) // 2, 200))
    centre(d, 280, code, police(15, sans=True), c)
    centre(d, 302 + 0, '', police(10, sans=True), c)
    leg = 'MAUDIT · +1 REJET · À CRU = FIASCO' if maudit else dom
    centre(d, 299, leg, police(10 if len(leg) > 30 else 11, sans=True), (70, 70, 70))
    return im


def atout(n):
    c = COUL['Atout']
    im, d = base(c)
    coins(im, d, n, '★', c)
    centre(d, 80, str(n), police(84), c)
    ic = 70
    im.alpha_composite(icone('Atout', ic, c), ((W - ic) // 2, 204))
    p = next(x for x in PALIERS if n <= x['max'])
    centre(d, 280, (TAROT_NOMS[n - 1] if n <= len(TAROT_NOMS) else "L'INCONNU").upper(), police(14, sans=True), c)
    centre(d, 299, LEGENDE[p['nom']], police(10, sans=True), (70, 70, 70))
    return im


def terrain(cle):
    nom, val, duree, portee = TERRAIN[cle]
    c = COUL['Terrain']
    im, d = base(c)
    coins(im, d, val, 'TERR', c)
    centre(d, 80, str(val), police(84), c)
    ic = 74
    im.alpha_composite(icone('Terrain', ic, c), ((W - ic) // 2, 202))
    centre(d, 280, nom, police(13, sans=True), c)
    centre(d, 299, 'TERRAIN · %s · %s' % (duree, portee), police(10, sans=True), (70, 70, 70))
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
