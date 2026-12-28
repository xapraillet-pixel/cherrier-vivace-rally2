# Tuyau souple fixe a l'ecope du porte-moyeu avant, qui vient chercher l'air a la sortie du conduit du pare-chocs (demande du pilote d'essai, 27/12/2026).   python Outils/ext_tuyau.py -> 3D/ext_tuyau.npz, 3D/textures_tuyau/, distances dans tous les mouvements de roue
# Budget ecrit avant le dessin : 320 triangles les deux cotes compris, aucun point physique, une planche 512 px qui se repete (les anneaux sont en relief dans l'image).
# Pourquoi il ne rejoint pas le pare-chocs : relie des deux bouts, le pneu braque a fond l'ecrase (essaye : jusqu'a 120 mm dedans). Il tourne donc avec la roue. Suppose : tuyau noir en toile enduite sur ressort.
import os, sys, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_rampe as W
R = I + '/../3D/'; NOM = 'cherrier_rally2_brake_hose'; TX = R + 'textures_tuyau/'; uni = W.uni; NC = 12
D1 = np.array((.6550, -1.734, .334)); B0 = np.array((.694, -1.520, .283)); LONG, ANGLE, MONTE = .120, 8, .12      # sortie du conduit, bouche de l'ecope
def base(d): a = uni(np.cross((0, 0, 1.), d)); a = a*np.sign(a[0]); b = np.cross(a, d); return a, b*np.sign(b[2])
def bague(o, d, l, h, p=1., n=NC): a, b = base(d); t = np.linspace(0, 2*np.pi, n, False) + np.pi/n; f = lambda c: np.sign(c)*abs(c)**p; return np.array(o) + f(np.cos(t))[:, None]*a*l/2 + f(np.sin(t))[:, None]*b*h/2
def nappe(L):
    n = NC; P, N, U = [], [], []; C = L.mean(1); T = np.gradient(C, axis=0); rad = L - C[:, None]; nn = uni(rad - (rad*uni(T)[:, None]).sum(-1, keepdims=True)*uni(T)[:, None]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for i in range(len(L) - 1):
        for j in range(n):
            k = (j + 1) % n; q = [(L[a, b % n], nn[a, b % n], (b/n*3, s[a]/.112)) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            for t in ((0, 1, 2), (0, 2, 3)): P.append([q[x][0] for x in t]); N.append([q[x][1] for x in t]); U.append([q[x][2] for x in t])
    P, N, U = map(np.array, (P, N, U)); m = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])*N.mean(1)).sum(1) < 0; [a.__setitem__(m, a[m][:, ::-1]) for a in (P, N, U)]; return P, N, U
def forme():                                                                              # manche sur 12 mm de l'ecope, s'evase un peu vers le conduit ; dehors, levre, dedans
    o = [B0 + [0, .012, 0]]
    for i in range(1, 4): a = np.radians(ANGLE)*min(1, i/2); o.append(o[-1] + uni(np.array((-np.sin(a), -np.cos(a), MONTE)))*(LONG + .012)/3)
    o = np.array(o); T = uni(np.gradient(o, axis=0)); t = np.linspace(0, 1, 4); L = lambda e: np.array([bague(o[i], T[i], .077 + .018*t[i] - e, .095 + .005*t[i] - e, .88 + .12*t[i]) for i in range(4)])
    D, F = L(0), L(.007); a = nappe(D); b = nappe(F[1:]); b = [b[0][:, ::-1], -b[1][:, ::-1], b[2][:, ::-1]]; P, N, U = nappe(np.array([D[-1], F[-1]])); N[:] = T[-1]; m = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) @ T[-1]) < 0; P[m], U[m] = P[m][:, ::-1], U[m][:, ::-1]; return [np.concatenate(q) for q in zip(a, b, (P, N, U))]
def planche():                                                                            # se repete : 8 anneaux de ressort par carreau de 112 mm, toile entre eux, poussiere dans les creux
    os.makedirs(TX, exist_ok=True); n = 512; rg = np.random.default_rng(5); f = lambda s: (lambda a: (a - a.mean())/a.std())(np.fft.ifft2(np.fft.fft2(rg.normal(size=(n, n)))*np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(n)[:, None]**2 + np.fft.fftfreq(n)[None]**2))).real)
    y, x = np.mgrid[:n, :n]/n; ph = (y*8 + .010*f(40)) % 1; fil = np.exp(-((ph - .5)/.13)**2); creux = .5 - .5*np.cos(2*np.pi*(ph - .5)); plis = f(5)*creux; tr = np.sin(2*np.pi*x*128)*np.sin(2*np.pi*y*128); h = fil*1.0 + .10*plis + .03*tr; g = lambda a, k: (np.roll(a, -1, k) - np.roll(a, 1, k))/2; q = uni(np.stack((-g(h, 1)*5, g(h, 0)*5, np.ones_like(h)), -1))
    pou = np.clip(.05 + .24*creux + .10*f(28) + .05*f(3), 0, .8); us = np.clip(fil*1.3 - .72 + .12*f(6), 0, .5); c = np.array((.030, .030, .032))*(1 + .10*f(3) + .10*tr)[..., None]; c = c*(1 - us[..., None]) + np.array((.11, .11, .11))*us[..., None]; c = np.clip(c*(1 - pou[..., None]*.62) + np.array((.175, .145, .108))*.62*pou[..., None], 0, 1); s = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055)
    [Image.fromarray(np.uint8(np.clip(a, 0, 1)*255 + .5)).save(TX + NOM + e, optimize=True) for e, a in (('_b.color.png', s), ('_nm.normal.png', q*.5 + .5), ('_r.data.png', np.clip(.66 + .28*pou - .15*us, 0, 1)), ('_ao.data.png', .45 + .55*np.clip(fil + .35, 0, 1)))]
def distances():
    import ext_rampe_controle as V, ext_passage_marge as PM; S = np.load('D:/rallye2_livree/scene.npz'); F = {}
    for k in S.files:
        m = k.split('|')[1] if '|' in k else ''
        if k.endswith('|p') and S[k].size and any(q in m for q in ('body', 'guard', 'subframe', 'swaybar', 'engine', 'radiator', 'skid', 'bumperskirt', 'tierod', 'lowerarm', 'halfshaft', 'coilover_FL')): F.setdefault(m, []).append(S[k].reshape(-1, 3, 3).astype(float))
    F = {k: np.concatenate(v) for k, v in F.items()}; E = W.E; F['toles'] = np.concatenate([E[k].astype(float) for k in E.files if k.endswith('|p') and k.startswith(('tole', 'bas_caisse', 'lame', 'bouclier'))]); F['conduit'] = V.g('duct'); T = forme()[0]
    for f in ('poses_pneu', 'poses_pneu_asphalte'):
        D = np.load('D:/rallye2_ext/%s.npz' % f); C0, u0 = D['avant_C'][0], D['avant_u'][0]; r = []; print(f, ': pneu %.0f mm' % (PM.dedans(V.seme(T, .006), C0, u0, D['avant_prof']).min()*1000))
        for n, c, u in zip(D['avant_n'], D['avant_C'], D['avant_u']):
            v = np.cross(u0, u); w = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); A = np.eye(3) + w + w @ w/(1 + u0 @ u); t = (T - C0) @ A.T + c
            r += [(round(float(x[0])), str(n), k, x[1].tolist()) for k, q in F.items() if str(n) == 'repos' or not any(z in k for z in ('tierod', 'lowerarm', 'halfshaft', 'coilover', 'swaybar_link')) or (str(n) == 'braque' and 'link' in k) for x in [V.ecart(t, q, .04)] if x]      # train : pieces mobiles jugees a hauteur de repos seulement
        [print('   ', x) for x in sorted(r)[:5]]
if __name__ == '__main__':
    P, N, U = forme(); print(2*len(P), 'triangles les deux cotes (budget 320)'); assert 2*len(P) <= 320; np.savez(R + 'ext_tuyau.npz', p=P, n=N, u=U); planche(); distances()
