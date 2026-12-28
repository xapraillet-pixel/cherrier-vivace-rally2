# Coupes de l'habitacle, avec nos pieces en noir s'il y en a : python Outils/hab_coupes.py x=.368 y=-.3 ...  -> D:/rallye2_hab/coupes.png
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.collections import LineCollection
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); TMP = 'D:/rallye2_hab/'; D = np.load(TMP + 'scene.npz')
def coupe(T, ax, v):
    d = T[:, :, ax] - v; S = []
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        m = (np.sign(d[:, a]) != np.sign(d[:, b])) & (np.sign(d[:, a]) != np.sign(d[:, c]))
        if m.any(): t = lambda i, j: T[m, i] + (T[m, j] - T[m, i])*(d[m, i]/(d[m, i] - d[m, j]))[:, None]; S.append(np.stack((t(a, b), t(a, c)), 1))
    return np.concatenate(S) if S else np.zeros((0, 2, 3))
C = {'vivace_int_stripped': '.45', 'rollcage': 'r', 'vivace_body': 'c', 'door': 'm', 'racing_seat': 'g', 'dash': 'orange', 'wheel_27a': 'b', 'tire': 'b', 'windshield': 'c', 'grp_': 'y', 'steer': 'b', 'fueltank': 'brown', 'tailgate': 'c', 'quarter': 'c'}
G = [(next((c for s, c in C.items() if s in k), None), D[k].reshape(-1, 3, 3)) for k in D.files if k.endswith('|p')]; G = [g for g in G if g[0]]
import arceau_modele as AM; G = [g for g in G if g[0] != "r"] + [("r", q.t[0]) for p in AM.tout() for q in p.L]
if '-n' in sys.argv:
    import hab_modele as M
    for p in M.tout(): G += [('k', q.t[0]) for q in p.L]
A = [a for a in sys.argv[1:] if '=' in a]; n = len(A); f, X = plt.subplots((n + 1)//2, 2, figsize=(26, 11*((n + 1)//2))); X = np.atleast_1d(X).ravel()
for a, s in zip(X, A):
    ax = 'xyz'.index(s[0]); v = float(s[2:]); i, j = [k for k in range(3) if k != ax]
    for c, T in G: L = coupe(T, ax, v)[:, :, [i, j]]; a.add_collection(LineCollection(L, colors=c, linewidths=1.4 if c == 'k' else .9))
    a.set_aspect('equal'); a.autoscale(); a.set_title(s); a.grid(alpha=.35)
    if ax == 0: a.set_xlim(-1.15, 1.95); a.set_ylim(.2, 1.45); a.set_xticks(np.arange(-1.1, 2, .1)); a.set_yticks(np.arange(.2, 1.5, .1))
    if ax == 1: a.set_xlim(-.85, .85); a.set_ylim(.2, 1.45); a.set_xticks(np.arange(-.8, .9, .1)); a.set_yticks(np.arange(.2, 1.5, .1))
    if ax == 2: a.set_xlim(-.85, .85); a.set_ylim(-1.1, 1.95)
plt.tight_layout(); plt.savefig(TMP + 'coupes.png', dpi=55)
