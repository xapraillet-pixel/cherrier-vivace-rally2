# Coupes de l'habitacle : python Outils/dash_coupes.py [avec nos pieces : 1]  -> D:/rallye2_tmp_dash/coupes.png
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); TMP = 'D:/rallye2_tmp_dash/'
V = np.load('D:/rallye2_tmp/voiture.npz'); C = {'vivace_windshield': 'c', 'vivace_int_stripped': '.55', 'vivace_dash': 'g', 'vivace_display_frame_b': 'g', 'vivace_rollcage': 'r', 'vivace_door_stpanel_FL.': 'm', 'vivace_body': 'k', 'vivace_pillarpanel': 'orange', 'vivace_door_FL': 'y', 'vivace_hood_b': 'b'}
def coupe(T, ax, v):
    d = T[:, :, ax] - v; S = []
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        m = (np.sign(d[:, a]) != np.sign(d[:, b])) & (np.sign(d[:, a]) != np.sign(d[:, c]))
        if m.any(): t = lambda i, j: T[m, i] + (T[m, j] - T[m, i])*(d[m, i]/(d[m, i] - d[m, j]))[:, None]; S.append(np.stack((t(a, b), t(a, c)), 1))
    return np.concatenate(S) if S else np.zeros((0, 2, 3))
from matplotlib.collections import LineCollection
G = {}
for k in V.files:
    n = k.split('|')[1]
    if k.endswith('|p') and n in C: G.setdefault(n, []).append(V[k].reshape(-1, 3, 3))
G = {n: np.concatenate(L) for n, L in G.items()}; N = {}
if len(sys.argv) > 1:
    import dash_modele as B
    for p in B.tout(): N[p.nom] = np.concatenate([q.t[0] for q in p.L])
f, A = plt.subplots(3, 3, figsize=(27, 24)); CO = [(0, .66), (0, .5), (0, .37), (0, .2), (0, 0), (0, -.37), (0, -.6), (1, -.65), (1, -.85)]
for (ax, v), a in zip(CO, A.ravel()):
    for D, w in ((G, .9), (N, 1.8)):
        for n, T in D.items():
            S = coupe(T, ax, v)[:, :, [i for i in range(3) if i != ax]]; a.add_collection(LineCollection(S, colors=C.get(n, 'purple'), linewidths=w, label=n))
    a.set_xlim((-1.25, -.1) if ax == 0 else (-.8, .8)); a.set_ylim(.25, 1.25) if ax == 0 else a.set_ylim(.25, 1.35); a.set_aspect('equal'); a.grid(alpha=.35); a.set_title('%s = %.2f' % ('xyz'[ax], v)); a.set_xticks(np.arange(-1.2, -.05, .1) if ax == 0 else np.arange(-.8, .85, .1)); a.set_yticks(np.arange(.3, 1.3, .1))
A[0, 0].legend(fontsize=7); plt.tight_layout(); plt.savefig(TMP + 'coupes.png', dpi=60)
