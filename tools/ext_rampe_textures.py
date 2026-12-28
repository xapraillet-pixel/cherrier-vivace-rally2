# Matieres usees de la planche de la rampe et des ecopes : carbone verni, aluminium anodise noir, reflecteurs ; vis, stries, ailettes en relief, poussiere, boue, eclats.   python Outils/ext_rampe_textures.py -> 3D/textures_rampe/
import os, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); R = I + '/../3D/'; T = 'D:/rallye2_rampe/planche_'; OUT = R + 'textures_rampe/'; os.makedirs(OUT, exist_ok=True); U = np.load(R + 'ext_rampe_uv.npz'); Q = np.load(R + 'ext_rampe.npz'); K = [k for k in U.files if '_R|' not in k]
AO, CR, AR = [np.clip(np.load(T + n + '.npy'), 0, 1) for n in ('ao', 'creux', 'arete')]; N = len(AO); st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))
POS, NOR, TU = [np.zeros((N, N, 3), np.float32) for _ in range(3)]; TV = TU.copy(); MAT, PCE = np.zeros((N, N), np.uint8), np.zeros((N, N), np.uint8)
for j, k in enumerate(K):
    P, n, uv = Q[k + '|p'].astype(float), Q[k + '|n'].astype(float), U[k].astype(float)*N; m = ('carbon', 'quinc', 'chrome').index(k.split('|')[1]) + 1
    for i, q in enumerate(uv):
        x0, y0 = np.maximum(np.floor(q.min(0) - 2).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + 2).astype(int), N); e, f = q[1] - q[0], q[2] - q[0]; d = e[0]*f[1] - e[1]*f[0]
        if abs(d) < 1e-6: continue
        y, x = np.mgrid[y0:y1, x0:x1]; a, b = x + .5 - q[0, 0], y + .5 - q[0, 1]; s, t = (a*f[1] - b*f[0])/d, (b*e[0] - a*e[1])/d; h = .6/np.sqrt(abs(d)); g = (s > -h) & (t > -h) & (s + t < 1 + h); B = np.stack((1 - s - t, s, t), -1)[g]; y, x = y[g], x[g]; POS[y, x] = B @ P[i]; NOR[y, x] = B @ n[i]; MAT[y, x] = m; PCE[y, x] = j + 1
NOR /= np.maximum(np.linalg.norm(NOR, axis=2), 1e-6)[..., None]; est = lambda p: np.isin(PCE, [i + 1 for i, k in enumerate(K) if k.startswith(p)]); DENS = np.sqrt(sum(abs(np.linalg.det(np.stack((U[k][:, 1] - U[k][:, 0], U[k][:, 2] - U[k][:, 0]), 1).astype(float))).sum() for k in K)/sum(np.linalg.norm(np.cross(Q[k + '|p'][:, 1] - Q[k + '|p'][:, 0], Q[k + '|p'][:, 2] - Q[k + '|p'][:, 0]), axis=1).sum() for k in K))*N/1000   # pixels par mm
def bruit3(q, pas, s):                                                                    # bruit pose dans l'espace, sans coupure entre morceaux
    g = np.random.default_rng(s).normal(size=(32, 32, 32)).astype(np.float32); p = q/pas; i = np.floor(p).astype(int); f = p - i; f = f*f*(3 - 2*f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + g[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]*(f[..., 0] if a else 1 - f[..., 0])*(f[..., 1] if b else 1 - f[..., 1])*(f[..., 2] if c else 1 - f[..., 2])
    return o
n1, n2, n3, n4 = bruit3(POS, .11, 1), bruit3(POS, .022, 2), bruit3(POS, .006, 3), bruit3(POS, .0016, 4); rg = np.random.default_rng(4); mel = lambda c, d, k: c*(1 - k[..., None]) + np.asarray(d, np.float32)*k[..., None]
ca, qu, ch = MAT == 1, MAT == 2, MAT == 3; H = np.zeros((N, N), np.float32); X, Y, Z = np.moveaxis(POS, -1, 0); pod, ang, con, moy = est(('pod', 'mount')), est('corner'), est('duct'), est('hub')
# --- vis quart de tour du flasque de la rampe : tete ronde, fente, rondelle
vis, fen = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32); carb = pod & ca & (NOR[..., 2] > .5)
for x, y in ((.095, -1.7265), (.228, -1.7185), (.345, -1.838), (.334, -1.905)):
    d = np.hypot(X - x, Y - y)*1000; m = carb & (d < 12); H = np.where(m, 1.1*st(7.4, 6.6, d) + 1.0*st(5.2, 4.4, d) - 1.1*st(.95, .6, abs((X - x)*.8 + (Y - y)*.6)*1000)*(d < 4), H); vis = np.where(m, np.maximum(vis, st(7.4, 6.9, d)), vis); fen = np.where(m, np.maximum(fen, st(.95, .6, abs((X - x)*.8 + (Y - y)*.6)*1000)*(d < 4)), fen)
# --- ailettes de refroidissement au dos et sur les flancs des phares d'angle ; filets sur les tirants ; fines stries des reflecteurs
ail = ang & qu & (abs(Z - .400) < .080) & (NOR[..., 1] > -.55) & (Y > -2.0); H = np.where(ail, 1.6*st(.25, .55, abs(((Z*1000) % 7)/7 - .5)*2) - .8, H); cre = ail*st(.45, .25, abs(((Z*1000) % 7)/7 - .5)*2)
refl = ch & ~(ang & (abs(Z - .400) > .086)); tir = ch & ~refl; H = np.where(refl, .05*np.sin(X*1000*2.2), H)
# --- usure
us = np.clip(st(.05, .30, AR)*(.50 + .45*n2 + .30*n3), 0, 1); av = np.clip(-NOR[..., 1], 0, 1); ha = np.clip(NOR[..., 2], 0, 1)
po = np.clip((.09 + .20*ha + .26*st(.60, .25, Z) + .06*n1)*(1 + .45*n2 + .25*n3) + .45*(1 - CR), 0, 1); po = np.where(moy, np.clip(po + .16 + .05*n1, 0, 1), po); po = np.where(refl, .05 + .03*n2, po); po = np.where(pod & ca, .05 + .10*ha*(1 + .18*n1 + .10*n3) + .40*(1 - CR), po); po = np.where(con, np.clip(po + .08, 0, 1), po)
bo = np.clip(st(.2, 2.4, n4*.55 + n3*.55 + n2*.25 + (moy*.75 + con*.15 + ang*.10*(Z < .36)))*(moy*.42 + con*.16 + ang*.22) + moy*.16*st(.34, .20, Z), 0, .6)*(~refl)     # boue : fin mouchetis et voile, plus charge en bas ; pas de grandes taches
ecl = np.zeros((N, N), np.float32); f = (av > .35) & (ca | qu) & ~con; y, x = np.where(f); nb = int(len(y)/DENS**2/100*.55)             # un eclat pour 2 cm2 de face avant
for i in rg.integers(0, max(len(y), 1), nb):
    a, b, r = y[i], x[i], (rg.exponential(.28) + .25)*DENS; e = int(r + 3); s = slice(max(a - e, 0), a + e + 1), slice(max(b - e, 0), b + e + 1); yy, xx = np.ogrid[s[0].start:min(s[0].stop, N), s[1].start:min(s[1].stop, N)]; ecl[s] = np.maximum(ecl[s], st(r + .7, r - .5, np.hypot(yy - a, (xx - b)*rg.uniform(.7, 1.4)))*rg.uniform(.4, 1)*f[s])
C = np.zeros((N, N, 3), np.float32); C[:] = .02; RU = np.full((N, N), .5, np.float32); ME = np.zeros((N, N), np.float32)
C = np.where(ca[..., None], np.array((.021, .021, .022))*(1 + .08*n1)[..., None], C); RU = np.where(ca, .16 + .035*n1 + .03*n2, RU); C = np.where(ca[..., None], mel(C, (.060, .060, .061), us*.35), C); RU = np.where(ca, RU + .12*us, RU)
C = np.where(qu[..., None], np.array((.026, .026, .028))*(1 + .10*n1 + .05*n3)[..., None], C); RU = np.where(qu, .40 + .04*n2 + .03*n4, RU); ME = np.where(qu, .55, ME); k = np.where(qu, us*.55, 0); C = mel(C, (.36, .36, .37), k); ME = ME + k*.4; RU -= k*.10
C = np.where(refl[..., None], (.86, .86, .85), C); RU = np.where(refl, .09 + .02*n2, RU); C = np.where(tir[..., None], np.array((.46, .46, .45))*(1 + .08*n3)[..., None], C); RU = np.where(tir, .30 + .05*n3, RU); ME = np.where(ch, 1., ME)
C = mel(C, (.15, .15, .155), vis*.95); ME = np.where(vis > .5, 1, ME); RU = np.where(vis > .5, .34, RU); C = mel(C, (.02, .02, .02), fen*.85); C = mel(C, C*.45, cre*.8)
C = mel(C, np.array((.115, .112, .108)), ecl*.75*ca); C = mel(C, (.40, .40, .41), ecl*.6*qu); RU += .20*ecl; H -= .25*ecl
k = np.clip(po*.42, 0, .55)*(MAT > 0); C = mel(C, (.175, .145, .108), k*.62); RU += k*.55; ME *= 1 - k*.8; C = mel(C, np.array((.105, .080, .054))*(1 + .15*n3)[..., None], bo*.85); RU = RU*(1 - bo) + .93*bo; ME *= 1 - bo; H += .35*bo*(1 + .4*n3) + .03*n4*qu
fl = lambda a: (a*4 + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1))/8; gy, gx = np.gradient(fl(H)*DENS); n = np.stack((-gx, -gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; A = np.clip(.25 + .75*AO**.8, 0, 1)*np.clip(.5 + .5*CR/.8, 0, 1); A = np.where(refl, .5 + .5*A, A); A[MAT == 0] = 1
plein = MAT > 0; L = [C, n, RU[..., None], ME[..., None], A[..., None]]
for _ in range(8):
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
        g = np.roll(plein, d, ax) & ~plein
        for a in L: a[g] = np.roll(a, d, ax)[g]
        plein = plein | g
C, n, RU, ME, A = L; s = np.clip(C, 0, 1); s = np.where(s <= .0031308, s*12.92, 1.055*np.maximum(s, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', s), ('nm.normal', n*.5 + .5), ('r.data', np.clip(RU, .05, .97)), ('m.data', ME), ('ao.data', A)): a = np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8); Image.fromarray(a[..., 0] if a.shape[2] == 1 else a).save(OUT + 'cherrier_rally2_lamps_%s.png' % nom)
print('planche %d px, %.1f px par mm, vis %d px, ailettes %d px' % (N, DENS, (vis > .5).sum(), ail.sum())); open(R + 'ext_rampe_echelle.txt', 'w').write('%.4f' % (.040*31.25))
