# Place de la jante : ne jamais depasser vers l'interieur l'enveloppe de la jante officielle, rester devant le moyeu et dans le pneu.   python Outils/ext_jante_controle.py
import os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); J = np.load(I + '/../3D/ext_jante.npz'); G = np.load('D:/rallye2_ext/roue_jeu.npy'); w = np.random.default_rng(0).dirichlet((1, 1, 1), 60)
s = lambda T: np.concatenate(((T[:, None]*w[None, :, :, None]).sum(2).reshape(-1, 3), T.reshape(-1, 3))); a, b = s(J['p'])*1000, s(G)*1000; ra, rb = np.hypot(a[:, 1], a[:, 2]), np.hypot(b[:, 1], b[:, 2])
print('rayon max %.0f mm (jeu %.0f), largeur %.0f a %.0f (jeu %.0f a %.0f)' % (ra.max(), rb.max(), a[:, 0].min(), a[:, 0].max(), b[:, 0].min(), b[:, 0].max()))
for r in range(36, 164, 8): i, j = (ra >= r) & (ra < r + 8), (rb >= r) & (rb < r + 8); print('r %3d : dos %.0f (jeu %.0f)  %s' % (r, a[i, 0].min(), b[j, 0].min(), 'DEPASSE' if a[i, 0].min() < b[j, 0].min() - .5 else ''))
k = (abs(a[:, 0]) < 60); q = abs(b[:, 0]) < 60; print('fut : rayon interieur %.0f mm (jeu %.0f)' % (ra[k & (ra > 150)].min(), rb[q & (rb > 165)].min()))
X0 = .8595; F = np.load('D:/rallye2_ext/frein.npz'); Z = np.load('D:/rallye2_livree/scene.npz'); O = {k[:-2]: s(F[k])*1000 - (X0*1000, 0, 0) for k in F.files if k.endswith('|p')}      # centre de roue mesure (wheelOffset compris)
O.update({n.split('|')[1]: s(Z[n].reshape(-1, 3, 3))*1000 - (X0*1000, -1342, 320) for n in Z.files if n.endswith('|p') and any(q in n for q in ('hub_race_FL', 'lowerarm_race_FL', 'tierod_race_L', 'coilover_FL'))})
def dist(A, B, lim=60):
    k = np.all((B > A.min(0) - lim) & (B < A.max(0) + lim), 1); B = B[k]; m = lim
    if not len(B): return lim
    B = B[::max(1, len(B)//2500)]; A = A[np.all((A > B.min(0) - lim) & (A < B.max(0) + lim), 1)]; A = A[::max(1, len(A)//25000)]
    for c in np.array_split(B, max(1, len(B)//60)): m = min(m, np.sqrt(((A[:, None] - c[None])**2).sum(2)).min())
    return m
for n, v in O.items():
    r = np.hypot(v[:, 1], v[:, 2]); print('%-34s jeu jante %.0f mm (jante du jeu %.0f)' % (n, dist(a, v), dist(b*[1.115, 1, 1], v)))
