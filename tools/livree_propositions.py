# 4 propositions de livree autour de l'embleme, coloriees sur le gabarit a plat.   python Outils/livree_propositions.py [1 2 3 4]   -> Rendus/livree/croquis_*.jpg
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); import livree_dessin as L; from livree_dessin import Toile, ferme, logo
T = L.T; SOR = os.path.join(I_, '..', 'Rendus', 'livree'); VERT, NOIR, BLANC = (134, 204, 10), (15, 16, 18), (238, 240, 239); FONCE = (38, 98, 16)
EMB = logo(1000)                                                                          # masque 0-1, 1 000 points de haut
def embleme(t, cx, cz, h, coul, rot=0, partie=None, M=None):                              # centre, hauteur en metres, rotation en degres ; partie 0 / 1 = l'un des deux crochets
    A = EMB if M is None else M
    if partie is not None: A = A*PART[partie]
    k = h*t.r/A.shape[0]; m = Image.fromarray((A*255).astype(np.uint8)).resize((max(2, int(A.shape[1]*k)), max(2, int(A.shape[0]*k))), Image.LANCZOS)
    if rot: m = m.rotate(rot, expand=True, resample=Image.BICUBIC)
    X, Y = t.px([(cx, cz)])[0]; t.im.paste(Image.new('RGB', m.size, coul), (int(X - m.width/2), int(Y - m.height/2)), m)
def distance(m):                                                                          # distance (en points) au masque, par sauts successifs
    h, w = m.shape; Y, X = np.mgrid[0:h, 0:w].astype(np.int32); sy = np.where(m, Y, -99999); sx = np.where(m, X, -99999); d = np.hypot((Y - sy).astype(np.float32), (X - sx).astype(np.float32)); k = 1 << int(np.log2(max(h, w)))
    while k:
        for dy in (-k, 0, k):
            for dx in (-k, 0, k):
                if not (dy or dx): continue
                a = (slice(max(dy, 0), h + min(dy, 0)), slice(max(dx, 0), w + min(dx, 0))); b = (slice(max(-dy, 0), h + min(-dy, 0)), slice(max(-dx, 0), w + min(-dx, 0)))
                if a[0].stop <= a[0].start or a[1].stop <= a[1].start: continue
                ny, nx = sy[b].copy(), sx[b].copy(); e = np.hypot((Y[a] - ny).astype(np.float32), (X[a] - nx).astype(np.float32)); q = e < d[a]; d[a] = np.where(q, e, d[a]); sy[a] = np.where(q, ny, sy[a]); sx[a] = np.where(q, nx, sx[a])
        k //= 2
    return d
grossit = lambda m, n=3: np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(n))) > 127
_i = Image.fromarray(((EMB > .5)*255).astype(np.uint8)); _k = np.argwhere(EMB > .5); _y, _x = _k[_k[:, 1].argmin()]; ImageDraw.floodfill(_i, (int(_x), int(_y)), 128); _q = np.asarray(_i); _d = [distance(_q == 128), distance(_q == 255)]; PART = [(_d[0] <= _d[1]).astype(np.float32), (_d[1] < _d[0]).astype(np.float32)]   # 0 = crochet du haut
cot = lambda c: Toile(-2.35, 2.35, 0, 1.62, c, 1000); des = lambda c: Toile(-1.05, 1.05, -2.35, 2.35, c, 1000); fac = lambda c: Toile(-1.1, 1.1, 0, 1.62, c, 1000)
def deux(f): return f(1), f(-1)
# ------------------------------------------------ 1. GEANT : base blanche, un embleme immense qui deborde de la voiture
def p1():
    def c(s):
        t = cot(BLANC); t.forme([(-3, 0), (3, 0), (3, .27), (-3, .20)], NOIR); embleme(t, s*.20, .60, 1.72, VERT, -76 if s > 0 else 104 - 180); return t
    d = des(BLANC); embleme(d, 0, 1.45, 1.15, VERT); r = des(BLANC); embleme(r, 0, -.55, 1.45, VERT)
    f = fac(BLANC); f.forme([(-2, 0), (2, 0), (2, .24), (-2, .24)], NOIR)
    for s in (1, -1): f.forme([(s*1.1, .62), (s*.42, .40), (s*1.1, .40)], VERT)
    b = fac(BLANC); b.forme([(-2, 0), (2, 0), (2, .30), (-2, .30)], NOIR); embleme(b, 0, .63, .62, VERT); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=BLANC, jante=BLANC, prise=NOIR)
# ------------------------------------------------ 2. DEUX MOITIES : l'embleme est la couture entre l'avant blanc et l'arriere vert, un crochet de chaque couleur
def p2():
    def c(s):
        t = cot(BLANC); f = lambda P: [(s*y, z) for y, z in P]
        def couture(e, bas=0): return [(.99 + e, 2.0), (.115 + e, .70), (.40 + e, .565), (.02 + e + bas, 0)]                       # meme zigzag que l'embleme : deux longues jambes, genoux arrondis
        ray = [0, .085, .060, 0]
        t.forme(f(ferme(couture(0) + [(3, 0), (3, 2)], ray + [0, 0])), VERT)
        t.forme(f(ferme(couture(-.050, -.09) + couture(-.012)[::-1], ray + ray[::-1])), NOIR)
        t.forme(f(ferme(couture(.050) + couture(.072, .05)[::-1], ray + ray[::-1])), FONCE)
        embleme(t, s*-.36, .59, .46, NOIR)
        t.forme(f([(-3, 0), (-3, .16), (-.02, .235), (-.10, 0)]), NOIR); return t
    d = des(BLANC); embleme(d, 0, 1.47, .46, NOIR)
    for s in (1, -1): d.forme([(s*.80, .75), (s*.40, .75), (s*.33, 1.17), (s*.42, 1.95), (s*.49, 1.17)], VERT)
    q = lambda e: [(-2, -.30 + e), (.16, -.66 + e), (-.16, -.50 + e), (2, -.86 + e)]; r = des(BLANC); r.forme(ferme([(2, -3), (-2, -3)] + q(0), [0, 0, 0, .06, .06, 0]), VERT); r.forme(ferme(q(.012) + q(.050)[::-1], [0, .06, .06, 0]*2), NOIR)
    f = fac(BLANC); f.forme([(-2, 0), (2, 0), (2, .24), (-2, .24)], NOIR)
    for s in (1, -1): f.forme([(s*1.1, .60), (s*.44, .425), (s*.80, .30), (s*1.1, .30)], VERT)
    b = fac(VERT); embleme(b, 0, .74, .36, BLANC); b.forme([(-2, 0), (2, 0), (2, .30), (-2, .30)], NOIR); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant='cote', jante=NOIR, prise=NOIR)
# ------------------------------------------------ 3. ONDE : voiture graphite, l'embleme allume et ses contours qui se propagent comme une onde
GRA = (46, 50, 56)
def onde(t, cx, cz, h, rot=0, n=9, pas=.062, ep=.0095, plein=VERT, trait=VERT, etire=1.):
    a = np.zeros((t.im.height, t.im.width), np.float32); q = Toile(0, 1, 0, 1, (0, 0, 0), t.r); q.x0, q.z1 = t.x0, t.z1; q.im = Image.new('RGB', t.im.size); embleme(q, cx, cz, h, (255, 255, 255), rot); m = np.asarray(q.im)[..., 0] > 127; d = distance(m)/t.r; im = np.asarray(t.im).astype(np.float32)
    for i in range(1, n + 1):
        r = pas*i*(1 + .13*(i - 1)); e = ep*(1 - .07*(i - 1)); k = np.clip((e/2 - abs(d - r))*t.r + .5, 0, 1)*(1 - (i - 1)/(n + .6)); im += k[..., None]*(np.array(trait) - im)
    im[m] = plein; t.im = Image.fromarray(im.astype(np.uint8)); t.d = ImageDraw.Draw(t.im)
def p3():
    def c(s): t = cot(GRA); onde(t, s*.36, .60, .56, 0, 13); t.forme([(-3, 0), (3, 0), (3, .185), (-3, .185)], NOIR); t.forme([(-3, .185), (3, .185), (3, .197), (-3, .197)], VERT); return t
    d = des(GRA); onde(d, 0, 1.52, .30, 0, 9, .055); r = des(GRA); onde(r, 0, -.62, .56, 0, 10); f = fac(GRA); b = fac(GRA); onde(b, 0, .74, .26, 0, 9, .055)
    for s in (1, -1): f.forme([(s*1.1, .56), (s*.50, .43), (s*1.1, .535)], VERT)
    f.forme([(-2, .215), (2, .215), (2, .235), (-2, .235)], VERT); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=GRA, jante=NOIR, prise=NOIR)
# ------------------------------------------------ 4. TRAME : voiture verte, l'embleme repete en trame, minuscule a l'avant, qui grossit jusqu'a remplir l'arriere de noir
def trame(t, dens, pas=.112, fond=NOIR, rot=0):                                           # dens(x, z) 0..1
    x0, x1, z1 = t.x0, t.x0 + t.im.width/t.r, t.z1; z0 = z1 - t.im.height/t.r; j = 0; z = z0
    while z < z1 + pas:
        x = x0 + (pas/2 if j % 2 else 0)
        while x < x1 + pas:
            k = dens(x, z)
            if k > .10: embleme(t, x, z, pas*1.04*min(k, 1.0), fond, rot)
            x += pas
        z += pas*.86; j += 1
def p4():
    def c(s):
        t = cot(VERT); g = lambda x, z: np.clip((s*x + .42*(z - .6) + .75)/1.95, 0, 1)**.85; trame(t, g)
        t.forme([(s*3, 2), (s*1.62, 2), (s*1.18, 0), (s*3, 0)], NOIR); embleme(t, s*1.62, .74, .40, VERT) if 0 else None
        t.forme([(s*y, z) for y, z in ((1.18, 0), (1.62, 2), (1.655, 2), (1.215, 0))], BLANC); t.forme([(-3, 0), (3, 0), (3, .185), (-3, .185)], NOIR); return t
    d = des(VERT); trame(d, lambda x, y: np.clip((1.62 - y)/.95, 0, 1)*.95); r = des(NOIR); embleme(r, 0, -.62, .74, VERT)
    f = fac(VERT); f.forme([(-2, 0), (2, 0), (2, .24), (-2, .24)], NOIR); b = fac(NOIR); embleme(b, 0, .70, .44, VERT); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=NOIR, jante=BLANC, prise=NOIR)
# ------------------------------------------------ 5. LAME : un seul motif, l'angle du logo, toujours dans le meme ordre : noir, filet blanc, trois echos vert fonce. Il part des vitres et pointe vers l'avant (flancs, capot) ou vers le bas (hayon)
ECHO = ((.110, .052), (.205, .034), (.280, .018))                                          # distance a la lame, epaisseur
def vé(t, y0, pointe, demi, bout, sens):                                                  # triangle noir + filet + echos ; pointe a y = pointe, base a y0, demi-largeur demi
    p = (pointe - y0)/demi; q = lambda e, l: ferme([(-2, pointe + e - 2*p), (0, pointe + e), (2, pointe + e - 2*p), (2, pointe + e - l - 2*p), (0, pointe + e - l), (-2, pointe + e - l - 2*p)], [0, bout, 0, 0, bout, 0])
    for e, l in ECHO: t.forme(q(sens*(e + l), sens*l), FONCE)
    t.forme(q(sens*.060, sens*.028), BLANC); t.forme(ferme([(-2, pointe - 2*p), (0, pointe), (2, pointe - 2*p)], [0, bout, 0]), NOIR)
def p5():
    def c(s):
        t = cot(VERT); f = lambda P: [(s*y, z) for y, z in P]; ph, pb = 1.205, .757; h, b, g = 1.30, .16, .665
        def bande(k, l, bas): return ferme([(k + (h - g)*ph, h), (k, g), (k + (g - bas)/pb, bas), (k + l, g), (k + l + (h - g)*ph, h)], [0, .10, 0, .08, 0])
        for e, l in ECHO: t.forme(f(bande(.06 - e - l, l, .235 + e*.9)), FONCE)
        t.forme(f(bande(.06 - .062, .032, .235)), BLANC)
        t.forme(f(ferme([(1.62, 1.60), (1.187, 1.60), (.06, g), (.93, .0), (.47, g), (1.62, 1.215)], [0, 0, .10, 0, .07, 0])), NOIR)
        t.forme([(-3, 0), (3, 0), (3, .235), (-3, .235)], NOIR)
        for e, u in ((-1, .53), (1, .60)): t.forme(f([(e*1.52, .10), (e*2.4, .10), (e*2.4, u + .02), (e*1.87, u), (e*1.52, .30)]), NOIR); t.forme(f([(e*1.52, .330), (e*1.87, u + .030), (e*2.4, u + .050), (e*2.4, u + .074), (e*1.87, u + .054)]), BLANC)
        return t
    d = des(VERT); vé(d, .80, 1.73, .74, .06, 1); embleme(d, 0, 1.415, .27, VERT)
    r = des(NOIR); embleme(r, 0, -.62, .74, VERT); f, b = fac(VERT), fac(VERT); f.forme([(-2, 0), (2, 0), (2, .235), (-2, .235)], NOIR)
    for s in (1, -1): f.forme([(s*1.1, .60), (s*.44, .425), (s*.60, .10), (s*1.1, .10)], NOIR); f.forme([(s*1.1, .654), (s*.47, .463), (s*1.1, .630)], BLANC)
    vé(b, 1.03, .575, .74, .06, -1); embleme(b, 0, .815, .30, VERT)
    for s in (1, -1): b.forme([(s*1.1, .66), (s*.44, .34), (s*.44, 0), (s*1.1, 0)], NOIR); b.forme([(s*1.1, .714), (s*.46, .380), (s*1.1, .690)], BLANC)
    b.forme([(-2, 0), (2, 0), (2, .30), (-2, .30)], NOIR); g, dr = deux(c)
    return dict(G=g, D=dr, dessus=d, toit=r, face=f, dos=b, montant=NOIR, jante=NOIR, prise=NOIR)
PROP = {1: ('GÉANT', 'Base blanche, le logo immense qui déborde de la voiture', p1), 2: ('DEUX MOITIÉS', 'Avant blanc, arrière vert, coupés par le zigzag du logo', p2), 3: ('ONDE', 'Voiture graphite, le logo allumé et ses contours qui se propagent', p3), 4: ('TRAME', 'Voiture verte, le logo répété qui grossit vers l’arrière', p4), 5: ('LAME', 'Un seul motif partout : noir, filet blanc, échos vert foncé, à l’angle du logo', p5)}
def couleur(nom, p, V):                                                                   # meme regle que la planche du jeu
    x, y, z = p.T; c = np.empty((len(p), 3), np.uint8); g = x > 0
    def flanc():
        if g.any(): c[g] = V['G'].lit(y[g], z[g])
        if (~g).any(): c[~g] = V['D'].lit(-y[~g], z[~g])
    if nom in ('vivace_roof', 'vivace_tailgate_spoiler'): c[:] = V['toit'].lit(-x, -y)
    elif nom in ('vivace_pillarpanel', 'vivace_roof_rack'):
        if V['montant'] == 'cote': flanc()
        else: c[:] = V['montant']
    elif 'hood' in nom: c[:] = V['dessus'].lit(-x, -y)
    elif 'tailgate' in nom or 'bumper_race_R' in nom: c[:] = V['dos'].lit(-x, z)
    elif 'bumper_race_F' in nom or 'bumperskirt' in nom or 'headlight' in nom: c[:] = V['face'].lit(x, z)
    else: flanc()
    return c
def vue(v, V):
    Z = np.load(T + 'gabarit_%s.npz' % v); G, I, P, N, D, noms = (Z[k] for k in ('G', 'I', 'P', 'N', 'D', 'noms')); G, I, P, N, D = (a[::2, ::2] for a in (G, I, P, N, D)); im = np.full(G.shape + (3,), 255., np.float32)
    im[G == 2] = (38, 42, 47); im[G == 3] = (24, 25, 27); im[G == 4] = V['jante']; im[G == 5] = (30, 30, 32); im[G == 6] = (56, 62, 68); im[G == 7] = (120, 16, 20); im[G == 8] = V['prise']; m = G == 1
    for i in np.unique(I[m]): q = m & (I == i); im[q] = couleur(str(noms[i - 1]), P[q], V)
    if 'bandeau' in V and v in ('face', 'dessus'): q = (G == 2) & (P[..., 2] > 1.2786) & (P[..., 1] < -.15) & (abs(P[..., 0]) < .575); im[q] = V['bandeau'].lit(P[q][:, 0], (P[q][:, 2] - 1.2786)*3.25)   # bandeau de pare-brise, deplie : 0 en bas, .22 m en haut
    if 'plaque' in V and v in ('face', 'dos'): zc = V['plaque'][v]; q = (G > 0) & (abs(P[..., 0]) < .26) & (abs(P[..., 2] - zc) < .055); im[q] = (222, 224, 226)                                    # plaque EU 52 x 11 cm, pour voir ce qu'elle cache
    lum = np.array({'profil': (.75, 0, .66), 'face': (0, -.8, .6), 'dos': (0, .8, .6), 'dessus': (0, 0, 1)}[v]); o = np.clip(abs(N) @ abs(lum), 0, 1.0); o = np.where(G > 0, .80 + .20*o, 1); im *= o[..., None]   # ombre legere, croquis a plat
    a = np.zeros(G.shape, bool)
    for ax in (0, 1): dI = np.diff(I.astype(int), axis=ax) != 0; dG = np.diff(G.astype(int), axis=ax) != 0; dz = abs(np.diff(D, axis=ax)) > .02; k = (dI & (dz | dG)) | dz | dG; s = [slice(None)]*2; s[ax] = slice(0, -1); a[tuple(s)] |= k
    port = np.isin(I, [i + 1 for i, n in enumerate(noms) if 'door_' in n or 'hood' in n or 'tailgate_a' in n])*I; a[:-1] |= port[1:] != port[:-1]; a[:, :-1] |= port[:, 1:] != port[:, :-1]; a &= grossit(G > 0, 5); tr = np.asarray(Image.fromarray((grossit(a)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), np.float32)/255*.62; im += tr[..., None]*(np.array((20, 21, 23)) - im)
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), G > 0
def fnt(t, b=700): f = ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf', t); f.set_variation_by_axes([b, 100]); return f
FOND = (214, 217, 220)
def page(i):
    nom, txt, f = PROP[i]; V = f(); W = Image.new('RGB', (3000, 2060), FOND); d = ImageDraw.Draw(W)
    def pose(v, x, y, l):
        im, m = vue(v, V); h = int(im.height*l/im.width); W.paste(im.resize((l, h), Image.LANCZOS), (x, y), Image.fromarray((m*255).astype(np.uint8)).resize((l, h), Image.LANCZOS)); return h
    e = 2050/4700; pose('profil', 60, 190, 2050); pose('dessus', 60, 1010, 2050); pose('face', 2130, 130, 820); pose('dos', 2130, 1090, 820)   # face et dos a la meme echelle que le profil : 2 160 mm = 942 ; reduits a 820 pour la page
    d.text((60, 50), '%s  %s' % (i, nom), font=fnt(76), fill=(20, 22, 24)); d.text((62, 138), txt, font=fnt(38, 400), fill=(70, 74, 78)); os.makedirs(SOR, exist_ok=True); W.save(os.path.join(SOR, 'croquis_%s.jpg' % i), quality=93); return W
if __name__ == '__main__':
    n = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]; [page(i) for i in n if i in PROP]; sys.exit() if n[0] > 4 else None; P = [Image.open(os.path.join(SOR, 'croquis_%d.jpg' % i)).resize((1500, 1030), Image.LANCZOS) for i in (1, 2, 3, 4)]; W = Image.new('RGB', (3000 + 12, 2060 + 12), (255, 255, 255)); [W.paste(p, (k % 2*1512, k//2*1042)) for k, p in enumerate(P)]; W.save(os.path.join(SOR, 'croquis_les_quatre.jpg'), quality=92)
