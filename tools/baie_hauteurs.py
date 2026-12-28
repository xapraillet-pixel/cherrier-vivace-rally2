# Carte des hauteurs de la baie (mm) : dessus des pieces chaudes, dessous des durites qui passent au-dessus.   python Outils/baie_hauteurs.py x0 x1 y0 y1 pas_mm
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import baie_moteur as B
x0, x1, y0, y1, pas = [float(a) for a in sys.argv[1:6]]; pas /= 1000; H = {}; P = []
for p in B.tout():
    if p.nom in ('thermique', 'panneaux'): continue
    for i, q in enumerate(p.L):
        if p.nom == 'echappement' and q.mats[0] in ('ecran', 'gaufreor'): continue
        for m, V, F in q.H:
            T = V[F]; c = T.mean(1); s = (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < x1) & (T[:, :, 1].max(1) > y0) & (T[:, :, 1].min(1) < y1) & (T[:, :, 2].max(1) > .6)
            if s.any(): P.append((p.nom + str(i), np.concatenate((T[s].reshape(-1, 3), c[s]))))
X, Yy = np.arange(x0, x1 + 1e-6, pas), np.arange(y0, y1 + 1e-6, pas); haut = np.zeros((len(Yy), len(X))); bas = np.full(haut.shape, 9.)
for n, V in P:
    i, j = np.rint((V[:, 1] - y0)/pas).astype(int), np.rint((V[:, 0] - x0)/pas).astype(int); ok = (i >= 0) & (i < len(Yy)) & (j >= 0) & (j < len(X)); i, j, z = i[ok], j[ok], V[ok, 2]
    if n == 'bocaux18': np.minimum.at(bas, (i, j), z)
    else: np.maximum.at(haut, (i, j), z)
print('dessus   ', ' '.join('%4d' % round(x*1000) for x in X))
for k in range(len(Yy)): print('%8d ' % round(Yy[k]*1000), ' '.join('%4d' % round(h*1000) if h else '   .' for h in haut[k]))
print('dessous de la grosse durite')
for k in range(len(Yy)):
    if (bas[k] < 9).any(): print('%8d ' % round(Yy[k]*1000), ' '.join('%4d' % round(h*1000) if h < 9 else '   .' for h in bas[k]))
