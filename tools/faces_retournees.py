# Pieces a l'envers : ce que le jeu n'affiche pas (faces vues de dos), cherche sur la voiture montee de la page 3D, sous 26 angles.   python Outils/faces_retournees.py   apres vue3d_pieces.py
# Les images Blender montrent les deux cotes des faces : elles ne voient jamais ce defaut (lame avant du 27/12/2026).
import json, base64, itertools, numpy as np
E = 2.5/32767; d = lambda s, t: np.frombuffer(base64.b64decode(s), t); DEUX = ('plexi', 'maille', 'calandre', 'verre', 'verre_phare', 'grille_haut'); PAS = .004
A = [x for f in ('D:/rallye2_vue3d/page/pieces.json', 'D:/rallye2_vue3d/caisse.json') for x in json.load(open(f)) if x['z'] != 'roues']; r = np.random.default_rng(0); P, N, K = [], [], []
for k, x in enumerate(A):
    if x['m'] in ('verre', 'verre_phare', 'plexi', 'maille'): continue                       # on regarde a travers
    t = (d(x['p'], '<i2').reshape(-1, 3)*E)[d(x['i'], '<u4')].reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(f, axis=1); ok = a > 1e-10; t, f, a = t[ok], f[ok], a[ok]; n = np.maximum(3, np.ceil(a/2/PAS**2*3)).astype(int); i = np.repeat(np.arange(len(t)), n)
    P.append((r.dirichlet((1, 1, 1), len(i))[:, :, None]*t[i]).sum(1)); N.append((f/a[:, None])[i]); K.append(np.full(len(i), k))
P, N, K = np.concatenate(P), np.concatenate(N), np.concatenate(K); print(len(P), 'points'); vu, dos = np.zeros(len(A)), np.zeros(len(A))
for v in itertools.product((-1, 0, 1), repeat=3):
    if v == (0, 0, 0): continue
    v = np.array(v, float); v /= np.linalg.norm(v); a = np.cross(v, (0, 0, 1) if abs(v[2]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(v, a); i, j = (P@a/PAS).astype(int), (P@b/PAS).astype(int); c = (i - i.min())*(j.max() - j.min() + 1) + j - j.min(); o = np.lexsort((-(P@v), c)); p = o[np.r_[True, np.diff(c[o]) > 0]]
    s = N[p]@v; vu += np.bincount(K[p], minlength=len(A)); dos += np.bincount(K[p][s < -.15], minlength=len(A))
L = {}
for k, x in enumerate(A): q = L.setdefault((x['z'], x['n'], x['m']), [0, 0]); q[0] += vu[k]; q[1] += dos[k]
for k, (n, m) in sorted(L.items(), key=lambda q: -q[1][1]):
    if m > 150 and m/n > .06: print('%6.0f points vus de dos, %3.0f %%  %s' % (m, 100*m/n, ' / '.join(k)), '(matiere affichee des deux cotes)' if k[2] in DEUX else '')
