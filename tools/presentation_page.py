# Textes sur les images 4K, puis miniatures du menu.   python Outils/presentation_page.py -> Rendus/presentation/
import os; from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Rendus', 'presentation'); os.makedirs(R, exist_ok=True); T = 'D:/rallye2_pres/'
def F(t, v): q = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', t); q.set_variation_by_name(v); return q
def ecrit(d, x, y, t, q, c, esp=0, droite=0):
    if droite: x -= sum(q.getlength(k) + esp for k in t) - esp
    for k in t: d.text((x, y), k, font=q, fill=c); x += q.getlength(k) + esp
BL, GR, VE = (255, 255, 255), (205, 211, 214), (150, 215, 30)
def titre(d, bas): ecrit(d, 192, 168, 'CHERRIER VIVACE', F(68, 'SemiBold'), GR, 14); ecrit(d, 180, 240, 'RALLY2', F(300, 'Bold Condensed'), BL, 4); ecrit(d, 192, 1945, bas, F(84, 'SemiBold'), VE, 14) if bas else None
def fiche(d, L):
    y = 2010 - 74*len(L)
    for a, b in L: ecrit(d, 3648, y, b, F(50, 'SemiBold'), BL, 2, 1); ecrit(d, 3200 if 0 else 3648 - int(sum(F(50, 'SemiBold').getlength(k) + 2 for k in b)) - 40, y, a, F(50, 'Light'), GR, 2, 1); y += 74
for f, o, bas, L in (('f_g.png', 'rally2_gravel_4k', 'GRAVEL', [('Wheels', '15 x 7'), ('Front discs', '300 mm')]), ('f_a.png', 'rally2_tarmac_4k', 'TARMAC', [('Wheels', '18 x 8'), ('Front discs', '355 mm')]), ('f_d.png', 'rally2_duo_4k', '', [])):
    if not os.path.exists(T + f): print('manque', f); continue
    im = Image.open(T + f).convert('RGB'); m = im.copy(); d = ImageDraw.Draw(im); titre(d, bas); fiche(d, L)
    if not bas: ecrit(d, 1050, 1840, 'GRAVEL', F(84, 'SemiBold'), VE, 14); ecrit(d, 2480, 1840, 'TARMAC', F(84, 'SemiBold'), VE, 14)
    im.save(R + '/%s.jpg' % o, quality=94); print(o, im.size)
    if bas: m.crop((450, 160, 3450, 1846)).resize((800, 448), Image.LANCZOS).save(R + '/rally2_%s.jpg' % ('gravel' if bas == 'GRAVEL' else 'asphalt'), quality=92)
