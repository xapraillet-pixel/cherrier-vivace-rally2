# Variantes detaillees de la proposition 1.   python Outils/livree_variantes.py [1A 1B 1C 1D]   -> Rendus/livree/croquis_1A.jpg ...
import sys, os, numpy as np
from PIL import Image, ImageFilter
import livree_propositions as Q
from livree_propositions import EMB, PART, NOIR, BLANC, VERT, cot, des, fac, embleme, ferme, distance, deux, T, SOR
EMER, GRA, ORANGE, PALE, SOMB = (0, 104, 78), (40, 44, 50), (255, 96, 24), (217, 221, 219), (52, 122, 12)
SP = {f[:-4]: np.asarray(Image.open(T + 'sponsors/' + f), np.float32)/255 for f in os.listdir(T + 'sponsors') if f.endswith('.png')}
def spon(t, n, x, z, l, c): m = SP[n]; embleme(t, x, z, l*m.shape[0]/m.shape[1], c, M=m)   # largeur l en metres, centre
def grand(t, cx, cz, h, coul, etire=1.25, ombre=None, tours=(), coul2=None):              # embleme entier et droit ; ombre = (dx, dz, couleur) ; tours = (distance, epaisseur, couleur)
    r, mg = 500, .16; hh = int(h*r); ww = int(h*EMB.shape[1]/EMB.shape[0]*etire*r); g = int(mg*r); L = [Image.fromarray((EMB*p*255).astype(np.uint8)).resize((ww, hh), Image.LANCZOS) for p in PART]; C = []
    for l in L: q = Image.new('L', (ww + 2*g, hh + 2*g)); q.paste(l, (g, g)); C.append(np.asarray(q, np.float32)/255)
    M = np.maximum(*C); k = t.r/r; taille = (int(M.shape[1]*k), int(M.shape[0]*k)); X, Y = t.px([(cx, cz)])[0]
    def poser(m, c, dx=0, dz=0): i = Image.fromarray((np.clip(m, 0, 1)*255).astype(np.uint8)).resize(taille, Image.BICUBIC); t.im.paste(Image.new('RGB', taille, c), (int(X - taille[0]/2 + dx*t.r), int(Y - taille[1]/2 - dz*t.r)), i)
    if ombre: poser(M, ombre[2], ombre[0], ombre[1])
    if tours:
        d = distance(M > .5)/r
        for a, e, c in tours: poser(np.clip((e/2 - abs(d - a))*r + .5, 0, 1), c)
    poser(C[0], coul); poser(C[1], coul2 or coul)
P = .60                                                                                   # pente commune de tous les bords, celle de la jambe du logo
def bloc(t, f, k, c, traits=()):                                                          # tout ce qui est derriere le bord incline partant de k au sol ; traits = (debut, epaisseur, couleur) devant le bord
    t.forme(f([(k, 0), (k + 1.7*P, 1.7), (4, 1.7), (4, 0)]), c)
    for a, e, q in traits: t.forme(f([(k - a, 0), (k - a + 1.7*P, 1.7), (k - a - e + 1.7*P, 1.7), (k - a - e, 0)]), q)
def bas(t, f, c, filet): t.forme(f([(-3, 0), (3, 0), (3, .285), (-3, .285)]), c); t.forme(f([(-3, .297), (3, .297), (3, .309), (-3, .309)]), filet)
def bouts(base, coin, filet, pare, logo, spc, spb, ar=None, logo2=None, ombre=None, tail=None, tours=()):   # face et dos
    f, b = fac(base), fac(ar or base)
    for t, z1, z2 in ((f, .60, .425), (b, .66, .40)):
        for s in (1, -1): t.forme([(s*1.1, z1), (s*.50, z2), (s*.72, 0), (s*1.1, 0)], coin); t.forme([(s*1.1, z1 + .055), (s*.50, z2 + .035), (s*1.1, z1 + .027)], filet)
    f.forme([(-2, 0), (2, 0), (2, .235), (-2, .235)], NOIR); b.forme([(-2, 0), (2, 0), (2, .30), (-2, .30)], NOIR); spc and spon(f, 'selecta', 0, .478, .44, spc)
    grand(b, 0, .755, .46, logo, 1.12, ombre, tours, logo2); [spon(b, n, x, .470, .22, tail or spb) for n, x in (('gripall', -.56), ('gripall', .56))]; return f, b
def dessus(base, tone, logo, ombre, tours, bande, filet, toitc, logot, ombret, tourst, logo2=None, logot2=None, spc=NOIR):
    d, r = des(base), des(toitc); embleme(d, .10, 1.55, 2.1, tone, 24)
    for s in (1, -1): d.forme([(s*1.05, .7), (s*.62, .7), (s*.50, 1.30), (s*.66, 2.3), (s*1.05, 2.3)], bande); d.forme([(s*.585, .7), (s*.465, 1.30), (s*.625, 2.3), (s*.495, 1.30), (s*.61, .7)], filet)
    for s in (1, -1): r.forme([(s*1.05, .5), (s*.50, .5), (s*.44, -.55), (s*.50, -2), (s*1.05, -2)], bande) ; r.forme([(s*.475, .5), (s*.415, -.55), (s*.475, -2), (s*.495, -2), (s*.425, -.55), (s*.49, .5)], filet)
    grand(d, 0, 1.625, .62, logo, 1.08, ombre, tours, logo2); grand(r, 0, -.70, .88, logot, 1.0, ombret, tourst, logot2); return d, r
# ---- 1A : la 1 d'origine, blanche, corrigee et completee
def a():
    def c(s):
        t = cot(BLANC); f = lambda q: [(s*y, z) for y, z in q]; embleme(t, s*-.10, .75, 2.5, PALE, s*-24); bloc(t, f, .80, VERT, ((.030, .030, SOMB), (.085, .014, NOIR)))
        bas(t, f, NOIR, VERT); grand(t, s*.17, .645, .60, VERT, 1.45, (.022*s, -.020, SOMB), ((.045, .009, NOIR),))
        for n, z, l in (('clockwise', .765, .40), ('oilex', .605, .30), ('dreid', .465, .30)): spon(t, n, s*-.575, z, l, NOIR)
        spon(t, 'gripall', s*1.52, .925, .22, NOIR); [spon(t, n, s*y, .250, .17, BLANC) for n, y in (('eshock', -.62), ('selecta', -.25), ('nomi', .12), ('eshock', .49))]; return t
    d, r = dessus(BLANC, PALE, VERT, (.014, -.014, SOMB), ((.034, .007, NOIR),), VERT, NOIR, BLANC, VERT, (.018, -.018, SOMB), ((.045, .009, NOIR),)); f, b = bouts(BLANC, VERT, NOIR, NOIR, BLANC, NOIR, NOIR, VERT, None, (.012, -.012, SOMB), BLANC); g, dr = deux(c)
    for q in (b,): pass
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=BLANC, jante=BLANC, prise=NOIR)
# ---- 1B, validee le 27/12/2026 : verte, logo blanc sans contour sur la porte arriere, porte avant libre pour le numero du mode rallye
RANG = ('clockwise', 'oilex', 'dreid', 'gripall', 'eshock', 'nomi')                       # toujours le meme ordre, partout
HAUT = {'clockwise': 1.05, 'oilex': 1.25, 'dreid': .92, 'gripall': 1.50, 'eshock': 1.10, 'nomi': .95}      # meme taille a l'oeil : hauteur relative
def rangee(t, x0, x1, z, h, c, noms=RANG, sens=1):                                        # sur une ligne, intervalles egaux ; sens -1 = de droite a gauche dans le plan
    L = [h*HAUT[n]*SP[n].shape[1]/SP[n].shape[0] for n in noms]; e = (x1 - x0 - sum(L))/(len(L) - 1); assert e > .02, ('sponsors trop serres', e); x = x0
    for n, l in zip(noms, L): spon(t, n, sens*(x + l/2), z, l, c); x += l + e
def fondu(t, g, c1, c2):                                                                  # degrade c1 -> c2 ; g(x, z) = 0..1, par bandes pour la memoire
    W, H = t.im.size; X = t.x0 + np.arange(W, dtype=np.float32)/t.r; A = np.asarray(t.im).copy()
    for y in range(0, H, 200):
        Z = t.z1 - np.arange(y, min(H, y + 200), dtype=np.float32)[:, None]/t.r; k = np.clip(g(X[None, :], Z), 0, 1)[..., None]; k = k*k*(3 - 2*k); k = COURBE(k) if COURBE else k; B = A[y:y + 200].astype(np.float32); C2 = np.array(c2, np.float32); A[y:y + 200] = (B*(1 - k) + C2*k + .5).astype(np.uint8)
    t.im = Image.fromarray(A); t.d = Q.ImageDraw.Draw(t.im)
def degage(t, avant, *a):                                                                 # enleve la trame autour du logo : on remet l'image d'avant la trame
    u = cot((0, 0, 0)) if t.im.width > t.im.height*1.5 else des((0, 0, 0)); assert u.im.size == t.im.size
    grand(u, *a, (255,)*3, 1.35 if t.im.width > t.im.height*1.5 else 1.08, None, ((.020, .050, (255,)*3),)); t.im.paste(avant, (0, 0), u.im.convert('L').point(lambda v: 255*(v > 60)))
    t.d = Q.ImageDraw.Draw(t.im)
TON = (112, 178, 4); COURBE = None                                                         # ton sur ton de la 1B ; courbe du fondu, changee par livree_skin.py
GEANT_AR = (0, .695, .60, (48, 52, 57), 2.2)                                                # grand logo gris du hayon : x, z, hauteur, couleur, etirement
def b_():
    def c(s):
        t = cot(VERT); f = lambda q: [(s*y, z) for y, z in q]; k = lambda x, z: s*x - z*P
        def noir(x, z):                                                                   # 0 = vert, 1 = noir : le plus fort des deux fondus
            y = s*x; haut = np.interp(y, (-1.95, -1.5, -1.15, -.84), (.79, .92, .98, 1.03)); capot = (.72 + .45*(1.45 + y) - .27)/.52      # meme valeur que le bord du capot, puis on descend sur l'aile
            aile = (np.minimum(capot, 1.15) - (haut - z)/.20)*np.clip((-.62 - y)/.30, 0, 1)
            return np.maximum((k(x, z) - .42)/.92, aile)
        embleme(t, s*-.02, .655, 1.80, TON, -76 if s > 0 else -76); fondu(t, noir, VERT, NOIR); av = t.im.copy()
        Q.trame(t, lambda x, z: np.clip(1.30 - (k(x, z) - .96)/.75, 0, .80)*((k(x, z) > .40) | ((s*x < -.62) & (z > .875) & (noir(x, z) > 0))), .088, VERT)   # une seule couleur : c'est le fond qui fonce, donc aucune ligne de bascule
        L = (s*.615, .660, .62); degage(t, av, *L); grand(t, *L, BLANC, 1.35)
        ligne = lambda a, e, x1: f([(-1.31, .455 + a), (-.62, .425 + a), (x1, .300 + a*.35), (x1, .300 + a*.35 - e*.5), (-.62, .425 + a - e), (-1.31, .455 + a - e)])      # lame effilee : haute derriere la roue avant, elle meurt sous le logo
        t.forme(ligne(.062, .008, .20), SOMB); t.forme(ligne(.040, .012, .30), SOMB); t.forme(f([(-1.31, 0), (1.31, 0), (1.31, .300), (.42, .300), (-.62, .425), (-1.31, .455)]), NOIR)
        t.forme(f([(-1.31, .469), (-.62, .439), (.42, .312), (1.31, .312), (1.31, .300), (.42, .300), (-.62, .425), (-1.31, .455)]), BLANC); t.forme(f([(1.31, 0), (3, 0), (3, .374), (1.31, .374)]), NOIR); t.forme(f([(1.31, .374), (3, .374), (3, .386), (1.31, .386)]), BLANC); t.forme(f([(-3, 0), (3, 0), (3, .285), (-3, .285)]), NOIR)
        for n, z, l in (('oilex', .735, .125), ('dreid', .676, .125), ('gripall', .614, .125)): spon(t, n, s*-.935, z, l, NOIR)
        return t
    d, r = des(VERT), des(VERT); embleme(d, .10, 1.55, 2.1, TON, 24); g = lambda x, v: (abs(x) + .45*(1.45 - v) - .27)/.52; fondu(d, g, VERT, NOIR)
    av = d.im.copy(); Q.trame(d, lambda x, v: .80*(g(x, v) > 0), .088, VERT); L = (0, 1.62, .69); degage(d, av, *L); grand(d, *L, BLANC, 1.08)
    for s in (1, -1): r.forme([(s*1.05, .5), (s*.50, .5), (s*.44, -.55), (s*.50, -2), (s*1.05, -2)], NOIR); r.forme([(s*.475, .5), (s*.415, -.55), (s*.475, -2), (s*.495, -2), (s*.425, -.55), (s*.49, .5)], BLANC)
    f, _ = bouts(VERT, NOIR, BLANC, NOIR, VERT, None, BLANC); spon(f, 'eshock', -.375, .474, .15, NOIR); spon(f, 'nomi', .375, .474, .13, NOIR)
    b = fac(NOIR); grand(b, *GEANT_AR); Q.trame(b, lambda x, z: np.clip((abs(x) - .36 - max(0, .62 - z)*1.15)/.42, 0, .78), .088, VERT); b.forme([(-2, 0), (2, 0), (2, .374), (-2, .374)], NOIR); b.forme([(-2, .374), (2, .374), (2, .386), (-2, .386)], BLANC)
    grand(b, 0, .787, .395, BLANC, 1.12)
    for n, x, z, l in (('selecta', -.395, .530, .18), ('oilex', -.395, .455, .15), ('dreid', .395, .530, .16), ('gripall', .395, .455, .17)): spon(b, n, x, z, l, BLANC)
    w = fac(NOIR); spon(w, 'clockwise', 0, .080, .56, BLANC); w.forme([(-2, 0), (2, 0), (2, .008), (-2, .008)], VERT); g_, dr = deux(c)
    return dict(G=g_, D=dr, dessus=d, toit=r, face=f, dos=b, montant=VERT, jante=BLANC, prise=NOIR, bandeau=w, plaque={'face': .48, 'dos': .503})
# ---- 1C : trois couleurs, avant blanc, corps emeraude, logo en deux verts
def c_():
    TON = (0, 88, 66)
    def c(s):
        t = cot(BLANC); f = lambda q: [(s*y, z) for y, z in q]; bloc(t, f, -.86, EMER, ((.035, .060, VERT), (.125, .026, EMER), (.180, .012, VERT))); u = cot(EMER); embleme(u, s*.10, .75, 2.5, TON, s*-24); A, B = np.asarray(t.im).copy(), np.asarray(u.im); m = (A == EMER).all(2); A[m] = B[m]; t.im = Image.fromarray(A); t.d = Q.ImageDraw.Draw(t.im)
        bloc(t, f, .88, VERT, ((.028, .022, BLANC),)); bas(t, f, NOIR, VERT); grand(t, s*.36, .645, .60, VERT, 1.45, None, ((.040, .010, BLANC),), BLANC)
        for n, z, l in (('clockwise', .775, .27), ('dreid', .665, .20), ('alder', .545, .23)): spon(t, n, s*-.215, z, l, BLANC)
        spon(t, 'oilex', s*1.58, .925, .22, NOIR); [spon(t, n, s*y, .250, .17, BLANC) for n, y in (('eshock', -.62), ('selecta', -.25), ('nomi', .12), ('eshock', .49))]; return t
    d, r = dessus(BLANC, PALE, VERT, None, ((.030, .008, EMER),), EMER, VERT, EMER, VERT, None, ((.045, .010, BLANC),), EMER, BLANC); f, b = bouts(BLANC, EMER, VERT, NOIR, NOIR, EMER, BLANC, VERT, BLANC, None, BLANC); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=EMER, jante=BLANC, prise=NOIR)
# ---- 1D : graphite, logo vert vif et contours, accents orange
def d_():
    TON = (29, 32, 37)
    def c(s):
        t = cot(GRA); f = lambda q: [(s*y, z) for y, z in q]; embleme(t, s*-.10, .75, 2.5, TON, s*-24); bloc(t, f, .84, VERT, ((.028, .040, ORANGE), (.095, .014, BLANC))); bas(t, f, NOIR, ORANGE)
        grand(t, s*.15, .645, .60, VERT, 1.45, None, ((.032, .008, VERT), (.062, .006, VERT), (.094, .004, VERT)))
        for n, z, l in (('clockwise', .765, .38), ('alder', .590, .32), ('dreid', .430, .28)): spon(t, n, s*-.62, z, l, BLANC)
        spon(t, 'oilex', s*1.55, .925, .23, NOIR); [spon(t, n, s*y, .250, .17, BLANC) for n, y in (('eshock', -.62), ('selecta', -.25), ('nomi', .12), ('eshock', .49))]; return t
    d, r = dessus(GRA, TON, VERT, None, ((.028, .007, VERT), (.052, .005, VERT)), VERT, ORANGE, GRA, VERT, None, ((.040, .009, VERT), (.075, .007, VERT), (.108, .005, VERT))); f, b = bouts(GRA, VERT, ORANGE, NOIR, VERT, BLANC, NOIR, GRA, None, None, BLANC, ((.024, .006, VERT), (.046, .005, VERT))); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=GRA, jante=GRA, prise=NOIR)
V4 = {'1A': ('BLANCHE', 'La 1 d’origine : logo entier sur les portes, géant en fond, arrière vert', a), '1B': ('VERTE', 'L’inverse : voiture verte, logo blanc, porte avant libre pour le numéro', b_), '1C': ('TROIS COULEURS', 'Avant blanc, corps émeraude, logo en vert et blanc', c_), '1D': ('GRAPHITE', 'Voiture sombre, logo vert vif, filets orange', d_)}
Q.PROP.clear(); Q.PROP.update(V4)
if __name__ == '__main__':
    [Q.page(i) for i in sys.argv[1:] or V4]
    if sys.argv[1:]: sys.exit()
    L = [Image.open(os.path.join(SOR, 'croquis_%s.jpg' % i)).resize((1500, 1030), Image.LANCZOS) for i in V4]; W = Image.new('RGB', (3012, 2072), (255, 255, 255)); [W.paste(p, (k % 2*1512, k//2*1042)) for k, p in enumerate(L)]; W.save(os.path.join(SOR, 'croquis_1_variantes.jpg'), quality=92)
