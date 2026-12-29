# Reservoir reglementaire dans l'habitacle -> 3D/montage_reservoir/     python Outils/reservoir.py
# Reglement : FIA annexe J, art. 261 (2025, publie le 18/12/2024), 401-a1 : caisson etanche fixe au plancher (paroi 10 mm), ecran acier 1,2 mm entre reservoir et habitacle, ensemble de 600 mm de haut au plus,
#   deux raccords rapides DANS la voiture, trappe etanche pour lire la date de validite, un ou deux reniflards. Art. 253-14 : FT3-1999, FT3.5-1999 ou FT5-1999.
# Forme d'apres References/skoda_coffre_roue_secours.jpg et skoda_sieges.jpg : tole grise nervuree derriere les baquets, support rouge et raccords a bouchon jaune cote gauche. Cotes supposees.
# Repris le 29/12/2026 (le pilote d'essai : reglement incomplet, piece mal finie) : caisson aramide visible autour de l'ecran, sangles acier, platine de pompes, depart et retour aviation vers le tunnel, filtre, reniflard qui sort de la coque.
# Budget ecrit avant : 2 300 triangles (1 500 avant la reprise), une planche 2 048, aucun point ni poutre de plus. La coque du dessous (cherrier_rally2_underbody_tank) reste.
import os, sys, json, copy, uuid, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_export as X, jb
R = os.path.join(I, '..'); OUT = R + '/3D/montage_reservoir/'; os.makedirs(OUT, exist_ok=True); N = 'cherrier_rally2_fuel_cell'; A = '/vehicles/vivace/'; S = 2048; PX = 1700.
SOL, HAUT = .434, .515; XB, XH = .528, .515; Y0, Y1, Y2, Y3 = .532, .548, 1.056, 1.068      # bas et haut de la face avant, fin du dessus, retour sur la marche du plancher
DZ = HAUT - .4325                                                                         # les outils montent d'autant
uni = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-12)
T = [[], [], []]
def tri(p, u, n=None):
    p = np.asarray(p, float); f = np.cross(p[1] - p[0], p[2] - p[0]); n = np.array([uni(f)]*3) if n is None else np.asarray(n, float); u = np.asarray(u, float)
    if f @ n.sum(0) < 0: p, u, n = p[::-1], u[::-1], n[::-1]
    T[0].append(p); T[1].append(n); T[2].append(np.stack((u[:, 0]/S, 1 - u[:, 1]/S), 1))
def quad(p, u, n): n = np.broadcast_to(np.asarray(n, float), (4, 3)) if np.ndim(n[0]) == 0 else np.asarray(n, float); [tri([p[i] for i in k], [u[i] for i in k], [n[i] for i in k]) for k in ((0, 1, 2), (0, 2, 3))]
# ---------------------------------------------------------------- ecran acier : plis arrondis en 2 facettes, deplie sur la planche
PROF = [(Y0 - .016, SOL + .0015), (Y0, SOL + .0015), (Y1 - .004, HAUT - .010), (Y1 + .006, HAUT), (Y2, HAUT), (Y3, HAUT + .0075), (Y3 + .0155, HAUT + .045)]
s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PROF, axis=0), axis=1))]; U0, V0 = 100, 30; long = s_*PX
def lar(z): return XB + (XH - XB)*np.clip((z - SOL)/(HAUT - SOL), 0, 1)
nor = []
for i in range(len(PROF)):
    d = [uni((-(PROF[j+1][1] - PROF[j][1]), PROF[j+1][0] - PROF[j][0])) for j in (i - 1, i) if 0 <= j < len(PROF) - 1]; nor.append(uni(np.mean(d, 0)))
for i in range(len(PROF) - 1):
    (ya, za), (yb, zb) = PROF[i], PROF[i+1]; la, lb = [min(lar(z), .505 if y > Y3 - .001 else 9) for y, z in (PROF[i], PROF[i+1])]; ua = lambda x, k: (U0 + (.55 + x)*PX, V0 + long[k]); n = [(0, *nor[i])]*2 + [(0, *nor[i+1])]*2
    quad([(-la, ya, za), (la, ya, za), (lb, yb, zb), (-lb, yb, zb)], [ua(-la, i), ua(la, i), ua(lb, i+1), ua(-lb, i+1)], n)
CV = (1290, 1500)                                                                          # rangees des deux flancs
for s, v0 in zip((1, -1), CV):
    q = [(Y0, SOL + .0015), (Y1 - .004, HAUT - .010), (Y1 + .006, HAUT), (Y2, HAUT), (Y3, HAUT + .004), (Y3 - .040, SOL + .0015)]; uv = lambda y, z: (U0 + (y - .5)*PX, v0 + (HAUT + .01 - z)*PX); c = (.80, .48)
    for a, b in zip(q, q[1:] + q[:1]): tri([(s*lar(z), y, z) for y, z in (a, b, c)], [uv(*a), uv(*b), uv(*c)], [uni((s, 0, .13))]*3)
    a = [(s*XB, Y0 - .016, SOL + .0015), (s*(XB + .016), Y0 - .016, SOL + .0015), (s*(XB + .016), Y3 - .042, SOL + .0015), (s*XB, Y3 - .042, SOL + .0015)]; quad(a, [(U0 + (p[1] - .5)*PX, v0 + 172 + (abs(p[0]) - XB)*PX) for p in a], (0, 0, 1))      # rebord visse au plancher
# ---------------------------------------------------------------- pastilles de matiere : (x, y, largeur, hauteur) sur la planche
P = {'rouge': (1240, 1290, 300, 180), 'jaune': (1560, 1290, 220, 120), 'bleu': (1800, 1290, 220, 120), 'inox': (1560, 1430, 220, 120), 'noir': (1800, 1430, 220, 120), 'tresse': (1240, 1570, 780, 60), 'couvercle': (1240, 1650, 330, 210), 'plaque': (1590, 1650, 430, 250), 'bouchon': (1240, 1870, 160, 160), 'caout': (1420, 1920, 150, 100), 'aramide': (20, 1740, 700, 130), 'sangle': (20, 1890, 700, 60), 'platine': (740, 1740, 290, 290), 'rougeano': (1050, 1740, 150, 60), 'fil': (1050, 1820, 150, 60)}
def dans(k, a, b): x, y, w, h = P[k]; return (x + 6 + a*(w - 12), y + 6 + b*(h - 12))
def tour(o, L, n, m, dessus=None, axe=(0, 0, 1)):                                          # L : (hauteur, rayon, matiere de la bande qui suit)
    axe = uni(axe); e = uni(np.cross(axe, (1, 0, 0) if abs(axe[0]) < .8 else (0, 1, 0))); g = np.cross(axe, e); o = np.asarray(o, float); an = np.arange(n + 1)*2*np.pi/n; c = np.cos(an)[:, None]*e + np.sin(an)[:, None]*g
    for (ha, ra, ma), (hb, rb, _) in zip(L, L[1:]):
        k = uni((hb - ha, ra - rb)); q = [uni(v*k[0] + axe*k[1]) for v in c]
        for i in range(n): quad([o + axe*ha + c[i]*ra, o + axe*ha + c[i+1]*ra, o + axe*hb + c[i+1]*rb, o + axe*hb + c[i]*rb], [dans(ma or m, *t) for t in ((i/n, 0), ((i+1)/n, 0), ((i+1)/n, 1), (i/n, 1))], [q[i], q[i+1], q[i+1], q[i]])
    h, r = L[-1][:2]; d = dessus or m
    for i in range(1, n - 1): tri([o + axe*h + c[j]*r for j in (0, i, i+1)], [dans(d, .5 + .5*np.cos(an[j]), .5 + .5*np.sin(an[j])) for j in (0, i, i+1)], [axe]*3)
def boite(c, d, m, sans=()):
    c, d = np.array(c, float), np.array(d, float)/2
    for a in range(3):
        for s in (1, -1):
            if (a, s) in sans: continue
            i, j = [k for k in range(3) if k != a]; n = np.zeros(3); n[a] = s; q = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = c.copy(); p[a] += s*d[a]; p[i] += u*d[i]; p[j] += v*d[j]; q.append(p)
            quad(q, [dans(m, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))], n)
def tuyau(C, r, m, n=8, pas=.03):
    C = np.asarray(C, float); t = np.linspace(0, 1, len(C)*2 - 1); k = np.linspace(0, 1, len(C)); from_ = np.stack([np.interp(t, k, C[:, a]) for a in range(3)], 1); B = from_.copy(); B[1:-1] = from_[:-2]*.25 + from_[1:-1]*.5 + from_[2:]*.25
    D = np.gradient(B, axis=0); w = uni(np.cross(D[0], (0, 1, 0))); G = []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]
    for b, d in zip(B, D): d = uni(d); w = uni(w - d*(w @ d)); z = np.cross(d, w); G.append([(b + r*(np.cos(a)*w + np.sin(a)*z), np.cos(a)*w + np.sin(a)*z) for a in np.arange(n + 1)*2*np.pi/n])
    for i in range(len(B) - 1):
        for j in range(n): q = (G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]); quad([a[0] for a in q], [dans(m, min(l/.45, 1), v/n) for l, v in ((L[i], j), (L[i], j+1), (L[i+1], j+1), (L[i+1], j))], [a[1] for a in q])
# ---------------------------------------------------------------- support rouge et deux raccords rapides, derriere le baquet du pilote
YR, ZP = 1.014, HAUT + .062
boite((.350, YR, ZP), (.236, .078, .004), 'rouge')
for x in (.2345, .4655): boite((x, YR, (HAUT + ZP)/2), (.004, .078, ZP - HAUT), 'rouge', ((2, 1), (2, -1)))
for x in (.293, .407):
    tour((x, YR, HAUT), [(.0005, .021, 'inox'), (.058, .021, 'inox')], 12, 'inox')
    tour((x, YR, ZP + .002), [(0, .033, 'bleu'), (.008, .033, 'bleu'), (.010, .028, 'inox'), (.024, .028, 'jaune'), (.0245, .031, 'jaune'), (.047, .031, 'jaune'), (.050, .027, 'jaune')], 16, 'jaune', 'bouchon')
# ---------------------------------------------------------------- trappe etanche (date de validite), plaque, reniflard avec clapet
def pose(k, x, y, w, h, e=.003):                                                          # plaque posee sur le dessus
    boite((x, y, HAUT + e/2), (w, h, e), k, ((2, -1),))
pose('couvercle', -.030, 1.012, .118, .075, .005); pose('plaque', -.270, 1.012, .118, .0686, .0012)
tour((-.400, YR, HAUT), [(.0005, .020, 'noir'), (.006, .020, 'inox'), (.0065, .013, 'inox'), (.030, .013, 'bleu'), (.036, .010, 'bleu')], 12, 'bleu', 'inox')
tuyau([(-.400, YR, HAUT + .034), (-.400, YR, HAUT + .075), (-.440, YR, HAUT + .100), (-.500, YR, HAUT + .098), (-.560, YR, HAUT + .100), (-.612, YR, HAUT + .104)], .0085, 'tresse')
tour((-.598, YR, HAUT + .1035), [(0, .0165, 'inox'), (.004, .0165, 'inox'), (.0045, .0135, 'bleu'), (.014, .0135, 'bleu')], 6, 'bleu', axe=(-1, 0, 0))      # passe-cloison : le reniflard sort dans le passage de roue
# ---------------------------------------------------------------- caisson etanche en aramide autour de l'ecran : parois de 10 mm, devant jusqu'au bas de la marche
ZC = HAUT - .032; YC, XC = Y0 - .0265, XB + .0175
def lame(a, b, z0a, z0b, ep, n):                                                          # paroi : dehors et chant du dessus ; dedans, seulement ce que l'on voit au-dessus du rebord
    a, b, n = np.array(a, float), np.array(b, float), np.array(n, float); L = np.linalg.norm(b - a); p = lambda q, z, d=0: (q[0] + n[0]*d, q[1] + n[1]*d, z); h = lambda z: min((ZC - z)/.13, 1)
    quad([p(a, z0a, ep), p(b, z0b, ep), p(b, ZC, ep), p(a, ZC, ep)], [dans('aramide', 0, h(z0a)), dans('aramide', min(L/.7, 1), h(z0b)), dans('aramide', min(L/.7, 1), 0), dans('aramide', 0, 0)], (*n, 0)); quad([p(a, ZC), p(b, ZC), p(b, ZC, ep), p(a, ZC, ep)], [dans('aramide', t, v) for t, v in ((0, 0), (min(L/.7, 1), 0), (min(L/.7, 1), .08), (0, .08))], (0, 0, 1)); quad([p(a, SOL + .002), p(b, SOL + .002), p(b, ZC), p(a, ZC)], [dans('aramide', 0, h(SOL)), dans('aramide', min(L/.7, 1), h(SOL)), dans('aramide', min(L/.7, 1), 0), dans('aramide', 0, 0)], (*-n, 0))
for s in (1, -1): lame((s*XC, YC - .010), (s*XC, .975), SOL - .004, SOL + .001, .010, (s, 0))
for a, b, za, zb in ((-XC, -.115, .357, .357), (-.115, -.062, .357, .421), (-.062, .062, .421, .421), (.062, .115, .421, .357), (.115, XC, .357, .357)): lame((a, YC), (b, YC), za, zb, .010, (0, -1))
# ---------------------------------------------------------------- deux sangles acier qui tiennent l'ensemble au plancher, tendeur a l'avant
for x in (-.185, .185):
    l = [0] + list(np.cumsum(np.linalg.norm(np.diff(PROF[1:6], axis=0), axis=1))); q = [(y + n[0]*.0022, z + n[1]*.0022, n) for (y, z), n in zip(PROF[1:6], nor[1:6])]
    for i in range(4): (ya, za, na), (yb, zb, nb) = q[i], q[i+1]; quad([(x - .019, ya, za), (x + .019, ya, za), (x + .019, yb, zb), (x - .019, yb, zb)], [dans('sangle', l[i]/l[4], 0), dans('sangle', l[i]/l[4], 1), dans('sangle', l[i+1]/l[4], 1), dans('sangle', l[i+1]/l[4], 0)], [(0, *na)]*2 + [(0, *nb)]*2)
    for e in (-1, 1): quad([(x + e*.019, q[2][0], q[2][1]), (x + e*.019, q[3][0], q[3][1]), (x + e*.019, q[3][0], HAUT), (x + e*.019, q[2][0], HAUT)], [dans('sangle', *t) for t in ((.1, .02), (.9, .02), (.9, .04), (.1, .04))], (e, 0, 0))
    boite((x, Y1 + .040, HAUT + .0075), (.030, .046, .011), 'inox', ((2, -1),)); tour((x, Y1 + .040, HAUT + .013), [(0, .0075, 'inox'), (.007, .0075, 'inox')], 6, 'inox')
# ---------------------------------------------------------------- platine des pompes (trappe etanche a 12 vis), depart, retour, prise electrique
PX_, PY_ = -.004, .800; tour((PX_, PY_, HAUT), [(.0004, .068, 'inox'), (.0065, .068, 'inox'), (.0075, .066, 'inox')], 24, 'inox', 'platine'); zp = HAUT + .0075
for x, c in ((-.024, 'bleu'), (.024, 'rougeano')):                                        # raccord coude sur la platine, durite aviation, passe-cloison dans le tunnel
    y = PY_ - .030; tour((x, y, zp), [(0, .0115, c), (.009, .0115, c), (.010, .0085, 'inox'), (.020, .0085, 'inox')], 6, 'inox'); f = x < 0; fy = (.640, .705)
    tuyau([(x, y, zp + .018), (x, y - .012, zp + .026), (x, y - .035, zp + .022), (x, fy[1] + .020 if f else .700, HAUT + .0215)] + ([(x, fy[1], HAUT + .0215)] if f else []), .0062, 'tresse', 6)
    if f: tour((x, fy[1] + .010, HAUT + .0215), [(0, .0095, c), (.012, .0095, c), (.013, .0175, 'inox'), (.062, .0175, 'inox'), (.063, .0095, c), (.077, .0095, c)], 12, c, axe=(0, -1, 0)); boite((x, .668, HAUT + .004), (.012, .016, .008), 'noir', ((2, -1),))
    tuyau([(x, fy[0] if f else .700, HAUT + .0215), (x, .590, HAUT + .018), (x, .545, HAUT + .014), (x, .512, HAUT + .004), (x, .484, HAUT - .022), (x, .468, HAUT - .055), (x, .462, .424)], .0062, 'tresse', 6); tour((x, .462, .4185), [(0, .014, 'inox'), (.004, .014, 'inox'), (.005, .0105, c), (.018, .0105, c)], 6, c)
tour((-.004, PY_ + .034, zp), [(0, .014, 'noir'), (.016, .014, 'noir'), (.018, .010, 'noir')], 8, 'noir'); tuyau([(-.004, PY_ + .034, zp + .016), (-.004, PY_ + .040, zp + .032), (-.004, PY_ + .070, zp + .030), (-.060, .930, HAUT + .008), (-.100, .962, HAUT + .006), (-.140, .985, HAUT + .006), (-.170, 1.030, HAUT + .007), (-.180, 1.052, HAUT + .004)], .0042, 'fil', 5)
P3, N3, UV = [np.array(a) for a in T]; g = np.linalg.norm(np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]), axis=1) > 1e-9; P3, N3, UV = P3[g], N3[g], UV[g]; print('reservoir : %d triangles / 2 300' % len(P3)); assert len(P3) <= 2300

# ================================================================ planche : couleur, rugosite, metal et relief dessines ensemble
rng = np.random.default_rng(4); Yg, Xg = np.mgrid[0:S, 0:S].astype(np.float32); H = np.zeros((S, S), np.float32); COL = np.zeros((S, S, 3), np.float32) + .1; RU = np.full((S, S), .5, np.float32); ME = np.zeros((S, S), np.float32)      # H en pixels
def bruit(f):
    b = np.zeros((S, S), np.float32)
    for k, a in f: b += a*np.asarray(Image.fromarray(rng.normal(size=(max(2, S//k),)*2).astype(np.float32)).resize((S, S), 3))
    return b
B1, B2, B3 = bruit(((256, 1), (64, .5), (16, .3))), bruit(((8, 1), (3, .6))), bruit(((420, 1), (130, .6)))
def zone(x0, y0, x1, y1): m = np.zeros((S, S), bool); m[int(y0):int(y1), int(x0):int(x1)] = 1; return m
def rr(x0, y0, x1, y1, r): qx, qy = np.abs(Xg - (x0 + x1)/2) - (x1 - x0)/2 + r, np.abs(Yg - (y0 + y1)/2) - (y1 - y0)/2 + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r      # distance signee
marche = lambda d, w: np.clip(.5 - d/w, 0, 1)
def vis(x, y, r=8.5, creux=True):                                                         # vis a six pans avec rondelle
    d = np.hypot(Xg - x, Yg - y); w = d < r*2.6
    if not w.any(): return
    H[:] += marche(d - r*1.55, 2)*1.5 + marche(d - r, 3)*4 - marche(d - r*.5, 2)*4*creux; m = d < r*1.6; COL[m] = (.42, .42, .43); ME[m] = .9; RU[m] = .36; COL[d < r*.5] *= .25; o = (d >= r*1.6) & (d < r*2.4); COL[o] *= (.62 + .38*(d[o] - r*1.6)/(r*.8))[:, None]
peint = zone(0, 0, S, 1262) | zone(0, 1262, 1215, 1720)
COL[peint] = np.array((.335, .345, .355))*(1 + .035*B1[peint] + .012*B2[peint])[:, None]; RU[peint] = np.clip(.47 + .05*B1[peint] + .02*B2[peint], .3, .8); H[peint] += .10*B2[peint]
yt = V0 + long[3]; yb = V0 + long[4]; ux = lambda x: U0 + (.55 + x)*PX; vy = lambda y: yt + (y - PROF[3][0])*PX
for x in (-.43, -.29, -.115, .115, .29, .43): d = rr(ux(x) - 15, yt + 12, ux(x) + 15, vy(.960), 15); H += 6*np.clip(-d/11, 0, 1)**.7*(d < 0); o = (d > 0) & (d < 12); COL[o] *= (.86 + .14*d[o]/12)[:, None]      # nervures embouties
for x in np.linspace(-.49, .49, 9): vis(ux(x), V0 + .008*PX)
for x in np.linspace(-.48, .48, 9): vis(ux(x), V0 + long[-1] - .012*PX, 7)
for x in (-.485, .485): [vis(ux(x), vy(y), 7) for y in (.60, .76, .92, 1.04)]
for v0 in CV:
    for y in np.linspace(.545, 1.02, 7): vis(U0 + (y - .5)*PX, v0 + 172 + 13, 7)
    d = rr(U0 + .10*PX, v0 + 50, U0 + .47*PX, v0 + 128, 26); H += 5*np.clip(-d/12, 0, 1)*(d < 0)
for k in long[1:-1]: m = peint & (np.abs(Yg - V0 - k) < 7) & (Yg < 1262); e = np.exp(-((Yg - V0 - k)/3.)**2)*(B2 > .1)*(rng.random((S, S)) > .25); COL[:] = np.where((m & (e > .35))[..., None], .47, COL); RU[m] += .05
for v0 in CV: pass
s = B3 + .35*B1; m = peint & (s > .9); k = np.clip((s - .9)*.9, 0, .55)*m; COL[:] = COL*(1 - k[..., None]) + np.array((.30, .255, .20))*k[..., None]; RU[:] = np.clip(RU + .35*k, 0, 1)      # poussiere
gr = Image.new('L', (S, S), 0); dr = ImageDraw.Draw(gr)
for _ in range(230):
    x, y, a, l = rng.uniform(0, S), rng.uniform(0, 1720), rng.normal(np.pi/2, .5), rng.exponential(70) + 10; dr.line((x, y, x + l*np.cos(a), y + l*np.sin(a)), fill=int(rng.uniform(60, 210)), width=1)
gr = np.asarray(gr.filter(ImageFilter.GaussianBlur(.5)), np.float32)/255*peint; COL[:] = COL*(1 - .45*gr[..., None]) + .55*.45*gr[..., None]; H -= .9*gr
def past(k, c, ru, me, v=.05): x, y, w, h = P[k]; m = zone(x - 6, y - 6, x + w + 6, y + h + 6); H[m] = 0; COL[m] = np.array(c)*(1 + v*B1[m] + .03*B2[m])[:, None]; RU[m] = np.clip(ru + .05*B1[m] + .03*B2[m], .1, .95); ME[m] = me; H[m] += .12*B2[m]; return x, y, w, h, m
past('rouge', (.42, .022, .020), .36, .55); x, y, w, h, m = past('jaune', (.62, .40, .012), .55, 0); H[m] += 2.2*np.maximum(np.sin(Xg[m]*2*np.pi/(w/36)), 0)
past('bleu', (.018, .085, .33), .30, .85); x, y, w, h, m = past('inox', (.50, .50, .50), .30, .95); H[m] += .5*np.sin(Yg[m]*1.4)
past('noir', (.02, .02, .021), .55, 0); past('caout', (.022, .022, .023), .8, 0)
x, y, w, h, m = past('tresse', (.30, .30, .31), .42, .85); q = np.sin((Xg + Yg)*2*np.pi/9)*np.sin((Xg - Yg)*2*np.pi/9); H[m] += 1.6*q[m]; COL[m] *= (.72 + .28*q[m])[:, None]
past('rougeano', (.36, .016, .016), .30, .85); past('fil', (.018, .018, .019), .62, 0)
x, y, w, h, m = past('aramide', (.30, .19, .028), .46, 0, .06); u_, v_ = (Xg - x)//7, (Yg - y)//7; ch = ((u_ + v_) % 4 < 2) & m; COL[ch] = (.028, .028, .030); H[m] += .9*np.where(ch, np.sin((Xg % 7)/7*np.pi), np.sin((Yg % 7)/7*np.pi))[m]; COL[m & (Yg < y + 13)] = (.03, .03, .031)      # serge aramide et carbone, chant noir
x, y, w, h, m = past('sangle', (.40, .40, .41), .36, .92, .03); k = m & ((Yg < y + 9) | (Yg > y + h - 9)); H[k] -= 1.5; COL[k] *= .6
x, y, w, h, m = past('platine', (.44, .445, .45), .32, .92, .03); cx, cy = x + w/2, y + h/2; d = np.hypot(Xg - cx, Yg - cy); H += m*(marche(d - 86, 4)*2.5 - np.exp(-((d - 100)/3)**2)*1.5); COL[m & (abs(d - 100) < 4)] *= .55; [vis(cx + 118*np.cos(a), cy + 118*np.sin(a), 6.5) for a in np.arange(12)*np.pi/6 + .26]
x, y, w, h, m = past('bouchon', (.62, .40, .012), .55, 0); d = np.hypot(Xg - x - w/2, Yg - y - h/2); H += (marche(d - 52, 4)*3 - marche(d - 44, 4)*3)*m
x, y, w, h, m = past('couvercle', (.40, .405, .41), .34, .9, .03); d = rr(x + 4, y + 4, x + w - 4, y + h - 4, 24); H += m*(marche(d, 6)*2 + marche(d + 34, 5)*2.5)
for a in np.linspace(24, w - 24, 5): [vis(x + a, y + b, 7) for b in (20, h - 20)]
[vis(x + a, y + h/2, 7) for a in (24, w - 24)]
x, y, w, h, m = past('plaque', (.80, .80, .78), .45, 0, .01); H[m] = 0
F = lambda t, b=1: ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf', t); pl = Image.new('RGB', (w*3, h*3), (228, 228, 224)); dp = ImageDraw.Draw(pl); dp.rectangle((0, 0, w*3, 150), fill=(196, 24, 22)); dp.text((36, 28), 'FUEL CELL', font=F(100), fill=(245, 245, 242))
for i, (a, b) in enumerate((('STANDARD', 'FT3-1999'), ('CAPACITY', '82.5 L'), ('MADE', '03.2026'), ('VALID UNTIL', '03.2031'))): dp.text((36, 180 + i*132), a, font=F(66, 0), fill=(30, 30, 32)); dp.text((620, 164 + i*132), b, font=F(96), fill=(18, 18, 20))
dp.text((w*3 - 36, 48), 'RACEWARE', font=F(64), fill=(245, 245, 242), anchor='ra'); q = (np.asarray(pl.resize((w, h), 1), np.float32)[:, ::-1]/255)**2.2      # lue depuis le coffre : x+ est a gauche
COL[y:y+h, x:x+w] = q*(1 + .03*B1[y:y+h, x:x+w, None])
for t, xx, yy, tl, c in (('NO SMOKING - FUEL', ux(-.36), vy(.580), 44, (.62, .40, .012)),):      # marquages au pochoir
    im = Image.new('L', (S, S), 0); ImageDraw.Draw(im).text((xx, yy), t, font=F(tl), fill=255); a = np.asarray(im, np.float32)[..., None]/255*(.72 + .28*(B2 > -.6))[..., None]; COL[:] = COL*(1 - a) + np.array(c)*a
def fl(a, r):                                                                              # flou carre
    for x in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if x == k else (0, 0) for k in (0, 1)], 'edge').astype(np.float64), axis=x); a = (np.take(c, range(2*r + 1, c.shape[x]), x) - np.take(c, range(0, c.shape[x] - 2*r - 1), x))/(2*r + 1)
    return a.astype(np.float32)
H2 = fl(H, 1); gy, gx = np.gradient(H2); n = np.stack((-gx*.55, gy*.55, np.ones_like(H2)), -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); AO = np.clip(1 - .055*np.maximum(fl(fl(H, 10), 10) - H, 0), .45, 1)      # vert vers le haut (OpenGL)
b8 = lambda a: Image.fromarray((np.clip(a, 0, 1)*255 + .5).astype(np.uint8)); srgb = lambda a: np.clip(a, 0, 1)**(1/2.2)
for k, a in {'b.color': srgb(COL), 'nm.normal': n*.5 + .5, 'r.data': RU, 'm.data': ME, 'ao.data': AO}.items(): b8(a).save(OUT + N + '_%s.png' % k)
t = lambda s: A + N + '_' + s + '.png'
json.dump({N: {'name': N, 'mapTo': N, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + N)), 'Stages': [{'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'metallicMap': t('m.data'), 'ambientOcclusionMap': t('ao.data')}, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5}}, open(OUT + N + '.materials.json', 'w', newline='\n'), indent=2)
X.dae({N: {N: [P3, N3, UV, UV]}}, OUT + N + '.dae'); np.savez('D:/rallye2_ext/reservoir.npz', p=P3, n=N3, u=UV)

# ================================================================ volume, masse, pieces du jeu
Rg = np.array([(.536, .250, .53), (.562, .214, .545), (.755, .214, .535), (.80, .214, .468), (.90, .214, .420), (.985, .214, .400), (1.024, .246, .388)]); e = .010; ys = np.linspace(.546, 1.014, 200); f = lambda k: np.interp(ys, Rg[:, 0], Rg[:, k]); zt = SOL - .008      # coque du dessous, paroi de 10 mm deduite, jusqu'au plancher
aire = 2*(f(2) - e - (.200 + e))*(zt - f(1) - e) + 2*(.200 - .150)*(zt - .30) + .30*(zt - .357)*(ys < .93); bas = np.trapezoid(aire, ys)*1000 if hasattr(np, 'trapezoid') else np.trapz(aire, ys)*1000; haut = 2*(XH - e - .004)*(Y2 - Y1 - 2*e)*(HAUT - .0012 - e - zt)*1000
print('volume interieur : %.0f L sous le plancher + %.0f L dans l habitacle = %.0f L, moins 3 %% de mousse = %.1f L (demande 82,5)' % (bas, haut, bas + haut, (bas + haut)*.97)); assert (bas + haut)*.97 >= 82.5
print('hauteur de l ensemble : %.0f mm (600 au plus)' % ((HAUT - .214)*1000)); ac = 2*XH*(Y3 - Y0) + 2*XB*.10 + 2*.53*.10 + .06; acier = ac*.0012*7850; box = 1.55*.010*350 + 0; masse = acier + box + 4.5 + 1.6; masse += .9; print('masse : ecran acier %.1f kg, caisson 10 mm %.1f, outre et mousse 4.5, raccords 1.6 = %.1f kg (densites supposees)' % (acier, box, masse))
V = R + '/3D/montage_ext/vivace_rally2_underbody.jbeam'; d = copy.deepcopy(jb.parse(open(V, encoding='utf8').read())['vivace_fueltank_works_rally2']); [d.pop(k, None) for k in ('_off', '_file')]; d['information'] = {'authors': 'Raceware (from BeamNG parts)', 'name': 'Rally2 FT3 Fuel Cell (Cockpit Box, 82.5 L)', 'value': 6900}
d['flexbodies'].append([N, ['vivace_body']]); [q.__setitem__('nodeWeight', round(masse/9, 2)) for q in d['nodes'] if isinstance(q, dict) and 'nodeWeight' in q]
c = copy.deepcopy(jb.parse(open(R + '/Mod/cherrier_rally2/vehicles/vivace/vivace_rally2_cockpit.jbeam', encoding='utf8').read())['cherrier_rally2_tools']); [c.pop(k, None) for k in ('_off', '_file')]; c['flexbodies'] = [q for q in c['flexbodies'] if 'jack' not in q[0]]; c['nodes'] = [q for q in c['nodes'] if not (isinstance(q, list) and q[0] == 'cr2tj')]; c['beams'] = [q for q in c['beams'] if not (isinstance(q, list) and 'cr2tj' in q)]; i = next(i for i, q in enumerate(c['nodes']) if q == {'nodeWeight': 3.5} or q == {'nodeWeight': 3.50}); c['nodes'].pop(i); c['information']['name'] = 'Rally2 Boot Tools (on Fuel Cell Cover)'
c['flexbodies'] = [c['flexbodies'][0]] + [[q[0], q[1], [], {'pos': {'x': 0, 'y': 0, 'z': round(DZ, 4)}, 'rot': {'x': 0, 'y': 0, 'z': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}] for q in c['flexbodies'][1:]]
for q in c['nodes']:
    if isinstance(q, list) and isinstance(q[3], (int, float)): q[3] = round(q[3] + DZ, 4)
def ecrit(o):
    o = {'vivace_fueltank_cell_rally2': d, 'cherrier_rally2_tools_on_cell': c}; L = ['{']
    for k, p in o.items():
        L.append('"%s": {' % k)
        for a, v in p.items(): L += ['    "%s": [' % a] + ['        ' + json.dumps(r) + ',' for r in v] + ['    ],'] if isinstance(v, list) else ['    "%s": %s,' % (a, json.dumps(v))]
        L.append('},')
    return '\n'.join(L + ['}']) + '\n'
open(OUT + 'vivace_rally2_fuel_cell.jbeam', 'w', encoding='utf8', newline='\n').write(ecrit(None)); json.dump({'vivace_fueltank': 'vivace_fueltank_cell_rally2', 'cherrier_rally2_tools': 'cherrier_rally2_tools_on_cell'}, open(OUT + 'configuration.json', 'w'), indent=1); print(sorted(os.listdir(OUT)))
