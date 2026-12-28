# Textes et pictogrammes (dessines par nous, aucun logo) -> 3D/hab_signes.npz, relus par les modeles, y compris dans Blender.   python Outils/hab_signes.py
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); D = {}; G = {}; N = 320      # D : formes pleines (signes cuits sur les cylindres) ; G : meme signe en gris, fin, dessine tout droit dans la planche
def texte(cle, t, gras=True):
    f = ImageFont.truetype('C:/Windows/Fonts/' + ('arialbd.ttf' if gras else 'arial.ttf'), 60); b = f.getbbox(t); im = Image.new('L', (b[2] - b[0] + 2, b[3] - b[1] + 2)); ImageDraw.Draw(im).text((1 - b[0], 1 - b[1]), t, 255, f); G[cle] = np.asarray(im.resize((im.width*2, im.height*2), Image.LANCZOS)); D[cle] = np.asarray(im.resize((im.width*2//3, im.height*2//3))) > 120
def picto(cle, f):
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); f(d); G[cle] = np.asarray(im.resize((N*2, N*2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))); D[cle] = np.asarray(im.resize((56, 56), Image.BOX)) > 110
W = 22; L = lambda d, *p: d.line(p, 255, W, 'curve')
def flash(d): d.pieslice((110, 60, 310, 260), 270, 90, 255); d.rectangle((150, 60, 212, 260), 255); [L(d, (30, y), (120, y)) for y in (75, 130, 190, 245)]
def lamp(d): d.pieslice((110, 60, 310, 260), 270, 90, 255); d.rectangle((150, 60, 212, 260), 255); [L(d, (30, y + 28), (120, y)) for y in (75, 130, 190, 245)]
def hazard(d): d.polygon([(160, 25), (300, 280), (20, 280)], 255); d.polygon([(160, 85), (248, 248), (72, 248)], 0); d.polygon([(160, 135), (207, 224), (113, 224)], 255)
def als(d): d.polygon([(170, 20), (250, 150), (245, 235), (165, 300), (80, 240), (75, 160), (125, 175)], 255); d.polygon([(165, 170), (200, 225), (165, 275), (125, 225)], 0)
def stage(d): d.ellipse((60, 80, 260, 280), outline=255, width=W); L(d, (160, 180), (160, 120)); L(d, (160, 180), (205, 205)); L(d, (160, 80), (160, 40)); L(d, (125, 36), (195, 36))
def start(d): d.arc((50, 60, 270, 280), 305, 235, 255, W + 6); L(d, (160, 30), (160, 160))
def bulle(d): d.rounded_rectangle((20, 40, 300, 215), 40, 255); d.polygon([(70, 200), (150, 200), (70, 290)], 255)
def notes_tot(d): bulle(d); d.polygon([(75, 128), (150, 75), (150, 180)], 0); d.polygon([(155, 128), (230, 75), (230, 180)], 0)
def notes_tard(d): bulle(d); d.polygon([(245, 128), (170, 75), (170, 180)], 0); d.polygon([(165, 128), (90, 75), (90, 180)], 0)
def left(d): d.polygon([(30, 160), (150, 50), (150, 115), (290, 115), (290, 205), (150, 205), (150, 270)], 255)
def right(d): d.polygon([(290, 160), (170, 50), (170, 115), (30, 115), (30, 205), (170, 205), (170, 270)], 255)
def horn(d): d.polygon([(40, 130), (110, 130), (220, 50), (220, 270), (110, 190), (40, 190)], 255); d.arc((200, 90, 300, 230), 300, 60, 255, W)
def croix(d): d.rectangle((115, 20, 205, 300), 255); d.rectangle((20, 115, 300, 205), 255)
for f in (flash, lamp, hazard, als, stage, start, notes_tot, notes_tard, left, right, horn, croix): picto(f.__name__, f)
for k in ('FLASH', 'HORN', 'HAZARD', 'DISP', 'LAUNCH', 'FIRE EXTINGUISHER', 'FIRST AID', 'ENGINE OIL', 'BRAKE FLUID', 'PRESS', 'TOOLS', 'WARNING TRIANGLE', 'AUTOMATIC SYSTEM', 'PULL', 'CUT', '2 kg', '3 kg', 'ALS', '18V', 'PACE NOTES', 'ROAD BOOK', 'HYDRAULIC JACK', 'MAX 700 kg', 'RELEASE', 'SOS'): texte(k, k)
def main(cle, t):                                                                        # ecriture au marqueur : traits epais, lettres de travers
    f = ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', 150); rg = np.random.default_rng(7 if t == 'NEVER' else 12); x = 20; im = Image.new('L', (900, 260))
    for c in t: g = Image.new('L', (220, 240)); ImageDraw.Draw(g).text((40, 25), c, 255, f, stroke_width=5, stroke_fill=255); g = g.rotate(rg.uniform(-6, 6), Image.BICUBIC); im.paste(255, (int(x) - 40, int(rg.uniform(-6, 8))), g); x += f.getlength(c) + 12
    M = np.asarray(im); i, j = np.nonzero(M.max(1) > 99)[0], np.nonzero(M.max(0) > 99)[0]; im = im.crop((j[0], i[0], j[-1] + 1, i[-1] + 1)); G[cle] = np.asarray(im); D[cle] = np.asarray(im.resize((im.width//2, im.height//2), Image.LANCZOS)) > 110
BC = lambda t, w=b'Bold Condensed': (lambda f: (f.set_variation_by_name(w), f)[1])(ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', t))
def plaque(cle, d, w=1280, h=1100): im = Image.new('L', (w, h)); d(ImageDraw.Draw(im)); G[cle] = np.asarray(im.filter(ImageFilter.GaussianBlur(1))); D[cle] = np.asarray(im.resize((w//5, h//5), Image.BOX)) > 110
def cric_noir(d):                                                                        # petite plaque gravee, une seule encre ; aucune marque reelle
    d.rounded_rectangle((8, 8, 1271, 691), 44, outline=255, width=9); d.text((640, 112), 'HYDRAULIC JACK', 255, BC(150), anchor='mm'); d.line((40, 200, 1239, 200), 255, 7)
    for i, (a, b) in enumerate((('W.L.L.', '700 kg'), ('LIFT', '410 mm'), ('SERIAL', '26-0427'))): y = 278 + i*110; d.text((60, y), a, 255, BC(96, b'Condensed'), anchor='lm'); d.text((760, y), b, 255, BC(100), anchor='rm'); d.line((60, y + 55, 760, y + 55), 255, 4) if i < 2 else None
    d.polygon([(1010, 235), (1175, 520), (845, 520)], 255); d.polygon([(1010, 298), (1122, 490), (898, 490)], 0); d.rounded_rectangle((997, 350, 1023, 436), 12, 255); d.ellipse((995, 450, 1025, 480), 255); d.line((40, 580, 1239, 580), 255, 7); d.text((640, 638), 'SILL TUBE ONLY', 255, BC(80), anchor='mm')
plaque('cric_noir', cric_noir, 1280, 700)
CD = b'Condensed'; T_ = lambda d, x, y, t, k, g=b'Bold Condensed', a='mm': d.text((x, y), t, 255, BC(k, g), anchor=a)
def viss(d): T_(d, 640, 120, 'BRUSHLESS', 210); d.line((60, 245, 1220, 245), 255, 10); T_(d, 60, 330, '1/2"  SQUARE DRIVE', 92, CD, 'lm'); T_(d, 1220, 330, '750 Nm', 104, a='rm')
def pile(d): d.rounded_rectangle((8, 8, 1271, 591), 50, outline=255, width=12); T_(d, 330, 220, '18V', 330); T_(d, 900, 160, '5.0 Ah', 190); T_(d, 900, 300, 'LITHIUM-ION  90 Wh', 74, CD); d.line((60, 400, 1220, 400), 255, 8); [d.rounded_rectangle((90 + i*130, 450, 180 + i*130, 520), 16, 255) for i in range(4)]; T_(d, 1190, 485, 'CHARGE LEVEL', 80, CD, 'rm')
def sac(d):                                                                              # fiche glissee dans la fenetre du sac
    T_(d, 640, 100, 'TOOL KIT', 170); d.line((60, 200, 1220, 200), 255, 10)
    for i, t in enumerate(('SPANNERS 8-19', 'PLIERS + CUTTERS', 'BRAKE HOSE', 'DRIVE BELT', 'CO2 x3', 'TAPE + TIES')): x, y = 70 + 610*(i % 2), 285 + 125*(i//2); d.rectangle((x, y - 32, x + 64, y + 32), outline=255, width=8); T_(d, x + 90, y, t, 74, CD, 'lm'); (d.line([(x + 10, y), (x + 28, y + 22), (x + 74, y - 44)], 255, 12))
def tri_(d): d.polygon([(190, 40), (350, 320), (30, 320)], 255); d.polygon([(190, 125), (278, 280), (102, 280)], 0); T_(d, 440, 130, 'WARNING TRIANGLE', 150, a='lm'); T_(d, 440, 265, 'ECE R27  -  KEEP CLEAN', 90, CD, 'lm')
def douille(d): T_(d, 320, 70, '19', 130); T_(d, 320, 170, '1/2" IMPACT', 60, CD)
def co2(d): T_(d, 260, 130, 'CO2', 230); T_(d, 260, 290, '16 g', 120); d.line((40, 370, 480, 370), 255, 8); T_(d, 260, 430, 'NOT REFILLABLE', 62, CD); T_(d, 260, 510, 'BELOW 50 C', 62, CD)
def ext_noir(d):                                                                         # etiquette d'extincteur : 95 x 117 mm, dix points par mm ; texte a nous
    d.rectangle((0, 0, 949, 14), 255); T_(d, 475, 330, '2 kg  AFFF FOAM', 92); T_(d, 475, 405, 'EN 3-7     8A  55B', 74, CD); d.line((40, 455, 910, 455), 255, 6)
    for i, (t, u) in enumerate((('1', 'PULL THE PIN'), ('2', 'AIM AT THE BASE'), ('3', 'SQUEEZE'))): x = 40 + i*300; d.rounded_rectangle((x, 480, x + 270, 760), 20, outline=255, width=7); T_(d, x + 40, 520, t, 74); T_(d, x + 135, 735, u, 38, CD)
    d.ellipse((130, 560, 220, 650), outline=255, width=16); d.line((210, 605, 285, 605), 255, 14); d.line((390, 560, 470, 640), 255, 26); [d.line((480, 650, 480 + a, 700), 255, 8) for a in (0, 40, 80)]; d.line([(700, 590), (850, 560)], 255, 20); d.line([(700, 610), (850, 660)], 255, 20)
    for i, t in enumerate(('DO NOT USE ON LIVE ELECTRICAL EQUIPMENT', 'CHECK PRESSURE BEFORE EVERY EVENT', 'STORE BETWEEN -30 C AND +60 C')): T_(d, 475, 815 + 52*i, t, 48, CD)
    d.rectangle((40, 970, 910, 1130), outline=255, width=7); T_(d, 60, 1010, 'LAST CHECK', 56, CD, 'lm'); T_(d, 60, 1085, 'NEXT CHECK', 56, CD, 'lm'); [d.line((x, 970, x, 1130), 255, 5) for x in (330, 475, 620, 765)]; d.line((40, 1050, 910, 1050), 255, 5)
def ext_rouge(d): d.rectangle((0, 40, 949, 260), 255); T_ = lambda x, y, t, k: d.text((x, y), t, 0, BC(k), anchor='mm'); T_(475, 118, 'FIRE', 130); T_(475, 212, 'EXTINGUISHER', 96)
def auto_noir(d):                                                                        # systeme automatique : 130 x 70 mm
    T_(d, 650, 80, 'AUTOMATIC FIRE SYSTEM', 118); d.line((30, 150, 1270, 150), 255, 10); T_(d, 40, 250, '3 kg', 190, a='lm'); T_(d, 480, 215, 'ELECTRIC FIRING  12 V', 78, CD, 'lm'); T_(d, 480, 295, 'COCKPIT + ENGINE BAY', 78, CD, 'lm'); d.line((30, 370, 1270, 370), 255, 6)
    for i, t in enumerate(('ARM BEFORE EVERY STAGE', 'DISARM BEFORE SERVICE WORK', 'PRESSURE 14 bar AT 20 C')): T_(d, 40, 430 + 72*i, t, 66, CD, 'lm')
    d.polygon([(1110, 400), (1240, 630), (980, 630)], 255); d.polygon([(1110, 455), (1195, 605), (1025, 605)], 0); T_(d, 1110, 560, '!', 110)
plaque('viss', viss, 1280, 400); plaque('pile', pile, 1280, 600); plaque('sac', sac, 1280, 640); plaque('tri', tri_, 1500, 360); plaque('douille', douille, 640, 220); plaque('co2', co2, 520, 560); plaque('ext_noir', ext_noir, 950, 1170); plaque('ext_rouge', ext_rouge, 950, 1170); plaque('auto_noir', auto_noir, 1300, 700)
main('huile', 'OIL 0.5'); main('frein', 'BRAKE 0.5')
main('never', 'NEVER'); main('touch', 'TOUCH')
# logo Cherrier : lu dans la texture du jeu (marque de BeamNG, demande par le pilote d'essai le 26/12/2026)
q = Image.open(os.path.join(I, '..', 'Voiture du jeu', 'vehicles', 'vivace', 'vivace_logo_b.color.dds')).convert('L').crop((0, 0, 240, 256)); q = q.resize((q.width*3//4, q.height*3//4), Image.LANCZOS); M = np.asarray(q) > 110; i, j = np.nonzero(M.any(1))[0], np.nonzero(M.any(0))[0]; D['cherrier'] = M[i[0]:i[-1] + 1, j[0]:j[-1] + 1]
k = 6; q = q.crop((j[0] - 3, i[0] - 3, j[-1] + 4, i[-1] + 4)); q = q.resize((q.width*k, q.height*k), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k)); G['cherrier'] = (np.clip((np.asarray(q, float) - 110)/40 + .5, 0, 1)*255).astype(np.uint8)      # bord refait lisse
im = Image.new('L', (780, 720)); ImageDraw.Draw(im).rounded_rectangle((14, 14, 765, 705), 118, outline=255, width=34); G['cadre'] = np.asarray(im)      # cadre des pictogrammes du volant : 13 x 12 mm
np.savez_compressed(os.path.join(I, '..', '3D', 'hab_signes.npz'), **D, **{'gris_' + k: v for k, v in G.items()}); print(len(D), 'signes')
