# Matieres usees de la planche commune des pieces non peintes : plastique grene, carbone, acier, verrou ; vis et bavures en relief, poussiere, eclats de gravier.   python Outils/ext_planche.py -> 3D/textures_trim/
import os, sys, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); R = I + '/../3D/'; T = 'D:/rallye2_ext/planche_'; OUT = R + 'textures_trim/'; os.makedirs(OUT, exist_ok=True); U = np.load(R + 'ext_uv_planche.npz'); Z = {}
for f in ('ext_pieces.npz', 'ext_elargisseur.npz'): z = np.load(R + f); Z.update({k[:-2]: (z[k].astype(float), z[k[:-1] + 'n'].astype(float)) for k in z.files if k.endswith('|p') and k[:-2] in U.files})
AO, CR, AR = [np.clip(np.load(T + n + '.npy')[::-1], 0, 1) for n in ('ao', 'creux', 'arete')]; N = len(AO); st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))      # tableaux : v vers le haut
POS, NOR, MAT, ECH = np.zeros((N, N, 3), np.float32), np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.uint8), np.zeros((N, N, 2), np.float32); PCE = np.zeros((N, N), np.uint8); NOMS = [k for k in U.files if k != 'verrou' and not (k.split('|')[0].endswith('_R') and not k.startswith('retros'))]
def trace(uv, cb, marge=.6):
    for i, q in enumerate(uv*N):
        x0, y0 = np.maximum(np.floor(q.min(0) - 2).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + 2).astype(int), N); e, f = q[1] - q[0], q[2] - q[0]; d = e[0]*f[1] - e[1]*f[0]
        if abs(d) < 1e-6: continue
        y, x = np.mgrid[y0:y1, x0:x1]; a, b = x + .5 - q[0, 0], y + .5 - q[0, 1]; s, t = (a*f[1] - b*f[0])/d, (b*e[0] - a*e[1])/d; h = marge/np.sqrt(abs(d)); m = (s > -h) & (t > -h) & (s + t < 1 + h); cb(i, y[m], x[m], np.stack((1 - s - t, s, t), -1)[m])
for j, k in enumerate(NOMS):
    P, n = Z[k]; m = {'noir': 1, 'carbon': 2, 'metal': 3}[k.split('|')[1]]
    def cb(i, y, x, b): POS[y, x] = b @ P[i]; NOR[y, x] = b @ n[i]; MAT[y, x] = m; PCE[y, x] = j + 1
    trace(U[k], cb)
VQ = np.array([[(0, 0), (1, 0), (1, 1)], [(0, 0), (1, 1), (0, 1)]], float)
def cb(i, y, x, b): MAT[y, x] = 4; ECH[y, x] = b @ VQ[i]
trace(U['verrou'], cb, 1.5); NOR /= np.maximum(np.linalg.norm(NOR, axis=2), 1e-6)[..., None]
r_ = np.random.default_rng(5); br = lambda c, s: np.asarray(Image.fromarray(np.random.default_rng(s).normal(size=(N//c + 3,)*2).astype(np.float32)).resize((N, N), Image.BICUBIC)); flou = lambda a: (a*4 + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1))/8
f1, f2, f3, f4 = br(120, 1), br(24, 2), br(5, 3), br(2, 4)
def bruit3(q, pas, s):                                                                    # bruit pose dans l'espace : pas de coupure entre deux morceaux de la planche
    g = np.random.default_rng(s).normal(size=(32, 32, 32)).astype(np.float32); p = q/pas; i = np.floor(p).astype(int); f = p - i; f = f*f*(3 - 2*f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + g[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]*(f[..., 0] if a else 1 - f[..., 0])*(f[..., 1] if b else 1 - f[..., 1])*(f[..., 2] if c else 1 - f[..., 2])
    return o
n1, n2 = bruit3(POS, .16, 1), bruit3(POS, .030, 2); n3 = bruit3(POS, .008, 6)
# --- vis de fixation : a 16 mm du bord libre des tours de roue et du bas de pare-chocs, tous les 140 mm
VIS = []; H = np.zeros((N, N), np.float32); vis = np.zeros((N, N), np.float32); fente = vis.copy()
for j, k in enumerate(NOMS):
    if k.split('|')[1] != 'noir' or not k.startswith(('aile', 'parechocs', 'cadre', 'arriere', 'flanc', 'bas_arriere0', 'ecran')): continue
    P, nn = Z[k]; v, i = np.unique(P.reshape(-1, 3).round(5), axis=0, return_inverse=True); i = i.ravel().reshape(-1, 3); ar = {}
    for t, q in enumerate(i):
        for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)): ar.setdefault(tuple(sorted((q[a], q[b]))), []).append((t, q[c]))
    for (a, b), L in ar.items():
        if len(L) != 1 or np.linalg.norm(v[a] - v[b]) < 1e-4: continue
        t, c = L[0]; e = v[b] - v[a]; l = np.linalg.norm(e); e /= l; w = v[c] - v[a]; w -= (w @ e)*e; d = np.linalg.norm(w); n = nn[t].mean(0)
        if d < .030: continue
        for s in np.arange(.5, max(l/.02, 1))/max(l/.02, 1): VIS.append((j + 1, v[a] + e*l*s + w/d*.016, n))
garde = []
for j, p, n in VIS:
    if all(np.linalg.norm(p - q) > .14 for _, q, _ in garde): garde.append((j, p, n))
for j, p, n in garde:
    m = (PCE == j) & (abs(POS - p).max(2) < .012)
    if m.sum() < 60: continue
    d = np.linalg.norm(POS - p, axis=2)*1000; H = np.where(m, np.maximum(H, 1.5*st(6.6, 5.4, d)) - 1.2*st(2.4, 1.6, d), H); vis = np.where(m, np.maximum(vis, st(6.4, 5.6, d)), vis); fente = np.where(m, np.maximum(fente, st(2.6, 1.9, d)), fente)
print(len(garde), 'vis en relief')
nb = PCE*0; fr = POS[..., 1] < 0; lame = PCE == NOMS.index('lame0_C|noir') + 1; liner = np.isin(PCE, [NOMS.index(k) + 1 for k in NOMS if k.startswith(('aile', 'parechocs', 'bas_porte', 'porte', 'cadre', 'arriere', 'flanc', 'ecran'))])
bas = st(.75, .15, POS[..., 2]); haut = np.clip(NOR[..., 2], 0, 1); po = np.clip((.10 + .26*bas + .18*haut)*(1 + .55*n1 + .25*n2) + .30*(1 - CR)*(MAT == 1) + .06, 0, 1); po = np.where(liner, np.clip(po*1.35 + .10*st(.4, 1.6, n2 + .5*n3), 0, 1), po); po = np.where(MAT == 2, po*.30, po)      # poussiere : creux, bas de la voiture, passages de roue
ecl = np.zeros((N, N), np.float32)                                                       # eclats de gravier : face avant de la lame, arriere des passages de roue
for m, dens in ((lame & (NOR[..., 1] < -.3), 5200), (liner & (NOR[..., 1] < -.2), 1500), ((MAT == 1) & ~lame & ~liner, 500)):
    y, x = np.where(m); q = r_.integers(0, max(len(y), 1), int(len(y)/N/N*4.8*dens)) if len(y) else []
    for i in q:
        a, b, r = y[i], x[i], r_.exponential(.55) + .45; s = slice(max(a - 5, 0), a + 6), slice(max(b - 5, 0), b + 6); yy, xx = np.ogrid[s[0].start:min(s[0].stop, N), s[1].start:min(s[1].stop, N)]; ecl[s] = np.maximum(ecl[s], st(r + .7, r - .2, np.hypot(yy - a, (xx - b)*r_.uniform(.7, 1.4)))*r_.uniform(.4, 1)*m[s])
us = np.clip(st(.02, .16, AR)*(.55 + .5*n2 + .3*n3), 0, 1)*(MAT > 0)
def mel(c, d, k): return c*(1 - k[..., None]) + np.asarray(d, np.float32)*k[..., None]
C = np.zeros((N, N, 3), np.float32); C[:] = (.021, .021, .022); RU = np.full((N, N), .56, np.float32); ME = np.zeros((N, N), np.float32); nr = MAT == 1; cb_ = MAT == 2; mt = MAT == 3
C = np.where(nr[..., None], C*(1 + .16*n1 + .10*n2 + .08*f3)[..., None], C); RU = np.where(nr, .56 + .05*n1 + .035*n2 + .04*f4, RU); C = np.where(nr[..., None], mel(C, (.085, .083, .080), us*.55), C); RU = np.where(nr, RU - .10*us, RU)
C = np.where(cb_[..., None], np.array((.022, .022, .023))*(1 + .05*n1)[..., None], C); RU = np.where(cb_, .17 + .04*n1 + .03*n2, RU); C = np.where(cb_[..., None], mel(C, (.06, .06, .06), us*.18), C)
C = np.where(mt[..., None], np.array((.40, .40, .39))*(1 + .10*n2)[..., None], C); RU = np.where(mt, .38 + .06*n2, RU); ME = np.where(mt, 1., ME)
C = mel(C, (.115, .112, .108), ecl*.75*nr); RU = RU + .10*ecl; H = H - .35*ecl
C = mel(C, (.13, .13, .135), vis*(1 - fente)*.9); RU = np.where(vis > .5, .42, RU); C = mel(C, (.008, .008, .008), fente*.9); ME = np.maximum(ME, vis*(1 - fente)*.6)
k = np.clip(po*.40, 0, .55)*(MAT > 0); C = mel(C, (.175, .145, .108), k*.62); RU = np.clip(RU + k*.55, .05, .97); ME = ME*(1 - k*.8)
H += np.where(nr, .16*f4*(1 - vis) + .05*f3, 0)                                          # grain du plastique moule
gy, gx = np.gradient(flou(H)); n = np.stack((-gx, -gy, np.ones_like(gx)), -1)
L = {q: np.asarray(Image.open(R + 'textures_vitres/cherrier_rally2_latch_' + q + '.png').convert(c).resize((768, 384), Image.LANCZOS), np.float32)[::-1]/255 for q, c in (('b.color', 'RGB'), ('nm.normal', 'RGB'), ('r.data', 'L'))}
v = MAT == 4; e = np.clip(ECH[v], 0, .9999); i = (e[:, 1]*384).astype(int), (e[:, 0]*768).astype(int); s = L['b.color'][i]; C[v] = np.where(s <= .04045, s/12.92, ((s + .055)/1.055)**2.4); RU[v] = L['r.data'][i]; q = L['nm.normal'][i]*2 - 1; J = (U['verrou'][0][1] - U['verrou'][0][0]); J = J/np.linalg.norm(J); w = (U['verrou'][0][2] - U['verrou'][0][1]); w = w/np.linalg.norm(w); n[v] = np.stack((q[:, 0]*J[0] + q[:, 1]*w[0], q[:, 0]*J[1] + q[:, 1]*w[1], np.maximum(q[:, 2], .1)), 1)
n /= np.linalg.norm(n, axis=2)[..., None]; A = np.where(v, 1, np.clip(.30 + .70*AO**.8, 0, 1)*np.clip(.55 + .45*CR/.8, 0, 1)); A[MAT == 0] = 1
plein = MAT > 0; X = [C, n, RU[..., None], ME[..., None], A[..., None]]
for _ in range(8):                                                                        # debord autour des morceaux
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
        g = np.roll(plein, d, ax) & ~plein
        for a in X: a[g] = np.roll(a, d, ax)[g]
        plein = plein | g
C, n, RU, ME, A = X; s = np.clip(C, 0, 1); s = np.where(s <= .0031308, s*12.92, 1.055*np.maximum(s, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', s), ('nm.normal', n*.5 + .5), ('r.data', RU), ('m.data', ME), ('ao.data', A)): a = np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8); Image.fromarray(a[..., 0] if a.shape[2] == 1 else a).save(OUT + 'cherrier_rally2_trim_%s.png' % nom)
print({m: '%.0f %%' % ((MAT == i).mean()*100) for i, m in enumerate(('vide', 'noir', 'carbone', 'acier', 'verrou'))}, 'poussiere moyenne %.2f' % po[MAT > 0].mean())
