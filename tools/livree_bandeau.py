# Bandeau de pare-brise : grille posee 2 mm au-dessus de la vitre (mesuree, pas copiee).   python Outils/livree_bandeau.py   -> scene.npz + D:/rallye2_livree/bandeau.npz
import numpy as np
T = 'D:/rallye2_livree/'; D = dict(np.load(T + 'scene.npz')); k = next(q for q in D if '|vivace_windshield|vivace_glass|' in q and q.endswith('|p')); P = D[k].reshape(-1, 3, 3).astype(float); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = P[n[:, 2] > .5*np.linalg.norm(n, axis=1)]
def haut(x, y):                                                                           # hauteur de la vitre, None hors de la vitre
    a, b, c = A[:, 0], A[:, 1], A[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1]) - (b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); d = np.where(abs(d) < 1e-12, 1e9, d); u = ((x-a[:, 0])*(c[:, 1]-a[:, 1]) - (y-a[:, 1])*(c[:, 0]-a[:, 0]))/d; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1]) - (b[:, 1]-a[:, 1])*(x-a[:, 0]))/d; m = (u > -1e-4) & (v > -1e-4) & (u + v < 1.0001); return (a[:, 2] + u*(b[:, 2]-a[:, 2]) + v*(c[:, 2]-a[:, 2]))[m].max() if m.any() else None
NX, NV, HT = 20, 3, .125; X = []
for i in range(NX + 1):
    x = .575*(1 - 2*i/NX); L = [(y, haut(x, y)) for y in np.arange(-.20, -.75, -.002)]; L = np.array([q for q in L if q[1] is not None]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; X.append([(x, np.interp(t, s, L[:, 0]), np.interp(t, s, L[:, 1])) for t in np.linspace(.010, .010 + HT, NV + 1)])
X = np.array(X); N = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); N /= np.linalg.norm(N, axis=2)[..., None]; N *= np.sign(N[..., 2:]); X = X + N*.002; p, m, u = [], [], []
for i in range(NX):
    for j in range(NV):
        for a, b in ((i, j), (i, j+1), (i+1, j+1), (i, j), (i+1, j+1), (i+1, j)): p.append(X[a, b]); m.append(N[a, b]); u.append((1 - a/NX if 0 else a/NX, 1 - b/NV))
p, m, u = map(np.array, (p, m, u)); f = np.cross(p[1::3]-p[::3], p[2::3]-p[::3]); s = np.sign((f*m[::3]).sum(1)); assert (s == s[0]).all()
if s[0] < 0: q = np.arange(len(p)).reshape(-1, 3)[:, [0, 2, 1]].ravel(); p, m, u = p[q], m[q], u[q]
u[:, 0] = 1 - u[:, 0]                                                                     # vu de l'avant, la gauche de la voiture est a droite
creux = max((haut(*c[:2]) or -9) - c[2] for c in p.reshape(-1, 3, 3).mean(1)); print(len(p)//3, 'triangles, la vitre reste', round(-creux*1000, 2), 'mm dessous'); np.savez(T + 'bandeau.npz', p=p, n=m, u=u)
for c, v in zip('pnuv', (p, m, u, u)): D['b0|cherrier_rally2_banner|cherrier_rally2_banner|vivace_skin|' + c] = v.astype(np.float32)
np.savez(T + 'scene.npz', **D)
