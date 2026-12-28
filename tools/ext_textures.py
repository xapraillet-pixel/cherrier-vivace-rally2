# Planche commune de l'exterieur (2 048 px) : aileron pour l'instant, le reste est libre.   python Outils/ext_textures.py -> 3D/textures_ext/
import os, sys, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_aileron as A
OUT = os.path.join(I, '..', '3D', 'textures_ext'); os.makedirs(OUT, exist_ok=True); PX, D = A.PX, A.D; r = np.random.default_rng(7)
def bruit(c, g, n=PX):                                                                    # bruit doux, taille c en pixels
    q = max(2, n//c + 3); a = np.random.default_rng(g).normal(size=(q, q)).astype(np.float32); return np.asarray(Image.fromarray(a, 'F').resize((n, n), Image.BICUBIC))
st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); mel = lambda a, b, t: a*(1 - t) + b*t
f1, f2, f3, f4 = bruit(170, 1), bruit(48, 2), bruit(13, 3), bruit(4, 4); yy, xx = np.mgrid[:PX, :PX].astype(np.float32)
col = np.ones((PX, PX, 3), np.float32)*.022*(1 + .10*f1 + .06*f2)[..., None]; rug = .27 + .035*f1 + .03*f2 + .015*f3; H = np.zeros((PX, PX), np.float32); ao = np.ones((PX, PX), np.float32); met = np.zeros((PX, PX), np.float32); pou = np.clip(.045 + .018*f1 + .012*f2, 0, 1)
# --- lame : v = longueur le long du profil depuis le bord de fuite dessus ; bord d'attaque au milieu
S = A.section(); L = np.r_[0, np.cumsum(np.hypot(*(np.diff(S, axis=0)*[A.CORDE, 1]).T))]; att = L[len(S)//2]; X = (xx - 20)/D; V = (yy - 20)/D; lam = (yy < 765) & (xx < 1480); d = np.abs(V - att)*1000     # mm depuis le bord d'attaque
def eclats(masque_p, nb, tmin, tmax, g, sx, sy):                                          # petits eclats de gravier anguleux
    q = np.random.default_rng(g); M = np.zeros((PX, PX), np.float32)
    for _ in range(nb):
        x, y = q.uniform(*sx), q.normal(*sy); t = tmin + (tmax - tmin)*q.random()**4; t *= D/1000; a0, a1, b0, b1 = int(x - t - 2), int(x + t + 3), int(y - t - 2), int(y + t + 3)
        if a0 < 0 or b0 < 0 or a1 >= PX or b1 >= PX: continue
        gy, gx = np.mgrid[b0:b1, a0:a1]; an = np.arctan2(gy - y, gx - x); k = q.uniform(0, 6.3, 3); ray = t*(.72 + .16*np.sin(2*an + k[0]) + .12*np.sin(5*an + k[1])); M[b0:b1, a0:a1] = np.maximum(M[b0:b1, a0:a1], np.clip(ray - np.hypot(gx - x, gy - y) + .5, 0, 1)*q.uniform(.45, 1))
    return M
e = eclats(None, 420, .5, 2.6, 5, (24, 1450), (20 + att*D, 13)); us = lam*st(16, 1, d + 5*f3 + 4*f2)*.30; ec = np.clip(e + us*st(.2, 1.2, f4), 0, 1); col = mel(col, np.array((.17, .165, .155)), (ec*.75)[..., None]); rug = mel(rug, .62, np.clip(ec + us, 0, 1)); H -= .10*e
pou = np.where(lam, pou + .20*st(.07, 0, V)*(1 + .25*f1) + .12*st(26, 4, d), pou)      # poussiere retenue dans le creux devant le becquet
# --- flasques (exterieur en haut, interieur dessous) et leur visserie
def vis(cx, cy, rt=5., rr=8.):
    q = np.hypot(xx - cx, yy - cy)/D*1000; R = q < rr + 14; g = np.zeros_like(q)
    rond = 1.4*st(rr + .35, rr - .35, q); dome = st(rt + .4, rt - .5, q)*(3.2 + 1.4*np.sqrt(np.clip(1 - (q/rt)**2, 0, 1))); an = np.arctan2(yy - cy, xx - cx); hexa = q*np.cos((an + .3) % (np.pi/3) - np.pi/6); emp = st(2.3, 1.9, hexa)*2.6; global H, col, rug, ao, met, pou
    H += rond + dome - emp; ac = st(rr + .3, rr - .3, q); te = st(rt + .3, rt - .3, q); col = mel(col, np.array((.034, .034, .036)), ac[..., None]); col = mel(col, np.array((.026, .026, .028)), te[..., None]); us_ = te*st(rt - 2.2, rt - .4, q)*st(-.8, .8, f3); col = mel(col, np.array((.42, .42, .42)), (us_*.22)[..., None])
(ux, uy), (px_, py_) = A.UV_BRAS, A.UV_PLAQUE
for u0, l in ((.02, .097), (.16, .100)):                                                  # pattes des bras : deux vis de chaque cote de la tole
    for a in (.2, .8):
        for b_ in (.009, .036): vis(ux + (u0 + a*l)*D, uy + (.40 + b_)*D)
bras = (yy > uy - 10) & (yy < uy + .47*D) & (xx > ux - 10) & (xx < ux + .60*D); col = np.where(bras[..., None], col*.8, col); rug = np.where(bras, rug + .14, rug)          # bras en tole noire satinee
plq = (yy > py_ - 10) & (yy < py_ + .345*D) & (xx > px_ - 10) & (xx < ux - 20); cb = (yy - py_)/D - .16; pou = np.where(plq, pou + .10*st(.10, .16, cb)*(1 + .25*f2), pou)
tr_ = (yy > uy + .362*D) & bras & (yy < uy + .372*D); col = np.where(tr_[..., None], col*1.8 + .01, col)
ra = np.zeros((PX, PX), np.float32)                                                      # rayures de nettoyage, tres legeres
for _ in range(900):
    x, y = r.uniform(0, 1480), r.uniform(0, 1300); a, l = r.normal(.1, .5), r.exponential(50); t = np.linspace(0, l, int(l*1.5) + 2); i, j = (y + np.sin(a)*t).astype(int), (x + np.cos(a)*t).astype(int); k = (i >= 0) & (j >= 0) & (i < PX) & (j < PX); ra[i[k], j[k]] = r.uniform(.2, 1)
rug += .10*ra; pou = np.clip(pou*(1 + .18*f3 + .14*f4), 0, .6); col = mel(col, np.array((.135, .108, .078))*(1 + .10*f3)[..., None], pou[..., None]*.85); rug = mel(rug, .84, pou); met *= 1 - pou*.8
gy, gx = np.gradient(H*D/1000); n = np.stack((-gx, -gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; c = np.clip(col, 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', c), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .06, 1))): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(OUT + '/cherrier_rally2_exterior_%s.png' % nom)
print('planche exterieure ecrite', PX)
