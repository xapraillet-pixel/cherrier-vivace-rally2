# Faces que le jeu n'affiche pas : pour chaque piece, part vue de dos, de tous les cotes, sur la voiture montee.   python Outils/ext_envers.py   apres ext_export.py
# Le jeu cache le dos des faces, Blender non : une piece a l'envers est invisible sur les rendus (lame avant, 27/12/2026).
import itertools, numpy as np
Z = np.load('D:/rallye2_livree/scene_ext.npz'); PAS = .004; r = np.random.default_rng(0); P, N, K, L = [], [], [], []
for k in Z.files:
    q = k.split('|')
    if q[4] != 'p' or 'roue' in q[0] or 'glass' in q[2] or q[2] in ('cherrier_rally2_window', 'cherrier_rally2_mesh'): continue
    t = Z[k].reshape(-1, 3, 3).astype(float); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(f, axis=1); ok = a > 1e-10; t, f, a = t[ok], f[ok], a[ok]; i = np.repeat(np.arange(len(t)), np.maximum(3, np.ceil(a/2/PAS**2*3)).astype(int))
    P.append((r.dirichlet((1, 1, 1), len(i))[:, :, None]*t[i]).sum(1)); N.append((f/a[:, None])[i]); K.append(np.full(len(i), len(L))); L.append(q[1] + ' / ' + q[2])
P, N, K = np.concatenate(P), np.concatenate(N), np.concatenate(K); vu, dos = np.zeros(len(L)), np.zeros(len(L)); D = [[] for _ in L]; VUE = {}
for v in itertools.product((-1, 0, 1), repeat=3):
    if v == (0, 0, 0): continue
    v = np.array(v, float); v /= np.linalg.norm(v); a = np.cross(v, (0, 0, 1) if abs(v[2]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(v, a); i, j = (P @ a/PAS).astype(int), (P @ b/PAS).astype(int); c = (i - i.min())*(j.max() - j.min() + 1) + j - j.min(); o = np.lexsort((-(P @ v), c)); p = o[np.r_[True, np.diff(c[o]) > 0]]; m = N[p] @ v < -.15
    vu += np.bincount(K[p], minlength=len(L)); dos += np.bincount(K[p][m], minlength=len(L))
    for k in np.unique(K[p][m]): D[k].append(P[p[m & (K[p] == k)]]); VUE.setdefault(k, []).append((int((m & (K[p] == k)).sum()), 'vu de ' + ' '.join(s for s in ({1: 'gauche', -1: 'droite'}.get(np.sign(round(v[0], 3))), {1: 'arriere', -1: 'avant'}.get(np.sign(round(v[1], 3))), {1: 'dessus', -1: 'dessous'}.get(np.sign(round(v[2], 3)))) if s)))
for k in np.argsort(-dos):
    if 'cherrier_rally2' in L[k] and dos[k] > 120 and dos[k]/vu[k] > .04: q = np.concatenate(D[k]); print('%6.0f points vus de dos, %3.0f %%  %-60s' % (dos[k], 100*dos[k]/vu[k], L[k]), 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % tuple(np.stack((np.percentile(q, 5, axis=0), np.percentile(q, 95, axis=0)), 1).ravel())); print('          ', sorted(VUE[k], reverse=True)[:6])
