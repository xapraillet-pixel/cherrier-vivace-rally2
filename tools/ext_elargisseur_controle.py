# Jeux des elargisseurs Rally2 : pneu (repos, comprime 80 mm, braque) et phare, feu, capot, portes ouvertes.   python Outils/ext_elargisseur_controle.py
import os, pickle, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); D = np.load(I + '/../3D/ext_elargisseur.npz'); G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb'))
def pts(T, pas=.006):
    o = []
    for t in T: n = max(1, int(np.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[0]), np.linalg.norm(t[2] - t[1]))/pas))); i, j = np.meshgrid(range(n + 1), range(n + 1)); k = i + j <= n; u, v = i[k]/n, j[k]/n; o.append(t[0] + u[:, None]*(t[1] - t[0]) + v[:, None]*(t[2] - t[0]))
    return np.concatenate(o)
def proche(A, B, lim=.10):                                                               # plus petite distance, seulement dans la zone commune ; au-dela de lim : lim
    for L in (.10, .03, .012):
        k = lambda P: np.unique(np.floor(P/L).astype(np.int64) @ (1, 4096, 4096**2)); o = np.array([(i, j, l) for i in (-1, 0, 1) for j in (-1, 0, 1) for l in (-1, 0, 1)]) @ (1, 4096, 4096**2)
        ka, kb = (np.floor(P/L).astype(np.int64) @ (1, 4096, 4096**2) for P in (A, B)); va = np.isin(ka, (k(B)[:, None] + o).ravel()); vb = np.isin(kb, (k(A)[:, None] + o).ravel())
        if not va.any() or not vb.any(): break
        A, B = A[va], B[vb]
    if L == .10 and not va.any(): return lim
    return min(lim, min(np.sqrt(((a[:, None] - B[None])**2).sum(2)).min() for a in np.array_split(A, max(1, len(A)*len(B)//2000000 + 1))))
P = {n: pts(D[n + '_L|peinture|p']) for n in ('aile', 'parechocs', 'porte', 'arriere')}; off = lambda *N: pts(np.concatenate([q[1].reshape(-1, 3, 3) for n in N for q in G[n]]), .012)
for n, o in (('parechocs', 'vivace_headlight_L'), ('aile', 'vivace_headlight_L'), ('aile', 'vivace_hood_a'), ('aile', 'vivace_door_FL'), ('arriere', 'vivace_taillight_L')): print('%-10s / %-20s jeu mini %.1f mm' % (n, o, 1000*proche(P[n], off(o))))
R, X1, L = .326, .966, .205                                                              # pneu : rayon, flanc exterieur, largeur
def pneu(Q, cy, dz, br, ar=.012):                                                        # distance signee au cylindre ; pivot de braquage 120 mm a l'interieur du flanc
    q = Q - (0, cy, .32 + dz); p = X1 - .12; c, s = np.cos(np.radians(br)), np.sin(np.radians(br)); x, y = q[:, 0] - p, q[:, 1]; x, y = c*x + s*y, -s*x + c*y; x += p; r = np.hypot(y, q[:, 2]) - R; e = np.maximum(x - X1, X1 - L - x); return np.where((r < 0) & (e < 0), np.maximum(r, e), np.hypot(np.maximum(r, 0), np.maximum(e, 0))).min()
for t, N, cy, B in (('avant', ('aile', 'parechocs'), -1.342, (-32, -16, 0, 16, 32)), ('arriere', ('porte', 'arriere'), 1.338, (0,))):
    Q = np.concatenate([P[n] for n in N])
    for dz in (0, .04, .08): print('pneu %-7s remonte de %2.0f mm :' % (t, dz*1000), '  '.join('%+d deg %.0f mm' % (b, 1000*pneu(Q, cy, dz, b)) for b in B))
def porte(a, piv, haut):                                                                 # porte ouverte : tourne autour de sa charniere avant
    c, s = np.cos(a), np.sin(a); return lambda q: np.stack((piv[0] + c*(q[:, 0] - piv[0]) + s*(q[:, 1] - piv[1]), piv[1] - s*(q[:, 0] - piv[0]) + c*(q[:, 1] - piv[1]), q[:, 2]), 1)
for a in (10, 30, 60): f = porte(np.radians(a), (.80, -.78), 0); g = porte(np.radians(a), (.80, .30), 0); print('ouvertes de %d deg : porte avant / elargisseur avant %.0f mm ; elargisseur porte / arriere %.0f mm ; elargisseur porte / porte avant fermee %.0f mm' % (a, 1000*proche(f(off('vivace_door_FL')), P['aile']), 1000*proche(g(P['porte']), P['arriere']), 1000*proche(g(P['porte']), off('vivace_door_FL'))))
