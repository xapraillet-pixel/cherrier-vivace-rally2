# blender -b -P Outils/baie_controle.py : nos pieces contre la voiture (capot ferme compris), et tubes entre eux
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import baie_moteur as B; from mathutils.bvhtree import BVHTree; from baie_apercu_liste import OTE
V = np.load('D:/rallye2_tmp/voiture.npz'); G = {}
for k in V.files:
    n = k.split('|')[1]
    if k.endswith('|p') and not n.startswith(OTE) and V[k][:, 1].min() < -.9: G.setdefault(n, []).append(V[k].reshape(-1, 3, 3))
arb = lambda T: BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(3*len(T)).reshape(-1, 3).tolist())
CAR = {n: (np.concatenate(L),) for n, L in G.items()}; CAR = {n: (t[0], arb(t[0])) for n, t in CAR.items()}; L = B.tout()
print('--- contre la voiture')
for p in L:
    for i, q in enumerate(p.L):
        T = q.t[0]; b = arb(T)
        for n, (C, c) in CAR.items():
            o = b.overlap(c)
            if o: m = T[[a for a, _ in o]].reshape(-1, 3); print('%-20s n%d %-10s traverse %-26s x%.2f/%.2f y%.2f/%.2f z%.2f/%.2f' % (p.nom, i, q.mats[0], n, m[:, 0].min(), m[:, 0].max(), m[:, 1].min(), m[:, 1].max(), m[:, 2].min(), m[:, 2].max()))
print('--- jeu mini sous le capot'); h = CAR['vivace_hood_b'][1] if 'vivace_hood_b' in CAR else None
if h:
    R = sorted((min((h.ray_cast(v, (0, 0, 1))[3] or 9) for v in q.t[0].reshape(-1, 3).tolist()), p.nom, q.mats[0], i) for p in L for i, q in enumerate(p.L)); print([(round(a*1000), b, c, d) for a, b, c, d in R[:8]])
print('--- tubes trop proches'); TB = [(p.nom, i, q.mats[0], q.axe, q.ray) for p in L for i, q in enumerate(p.L) if hasattr(q, 'axe')]
for a in range(len(TB)):
    A = TB[a]
    d = np.linalg.norm(A[3][:, None] - A[3][None], axis=2); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A[3], axis=0), axis=1))]; loin = np.abs(s[:, None] - s[None]) > 5*A[4].mean()
    if loin.any() and (d[loin] < 1.95*A[4].mean()).any(): print('se touche lui-meme', A[:3])
    for b in range(a + 1, len(TB)):
        C = TB[b]; d = np.linalg.norm(A[3][:, None] - C[3][None], axis=2) - A[4][:, None] - C[4][None]; k = np.unravel_index(d.argmin(), d.shape)
        if d[k] < -.002: print('%s %d %s / %s %d %s : %.0f mm a %.0f%% et %.0f%% en %s' % (*A[:3], *C[:3], d[k]*1000, 100*k[0]/len(A[3]), 100*k[1]/len(C[3]), np.round(A[3][k[0]], 3)))
print('--- tubes dans une piece'); AR = [(p.nom, i, q, arb(q.t[0])) for p in L for i, q in enumerate(p.L)]
for n, i, m, C, R in TB:
    for n2, j, q, b in AR:
        if (n, i) == (n2, j) or hasattr(q, 'ray') and q.mats[0] != 'carbone': continue
        s = np.linspace(0, 1, len(C)); dd = [(b.find_nearest(c.tolist())[3] or 9) - r for c, r in zip(C, R)]; bad = [k for k in range(len(C)) if dd[k] < -.003 and .06 < s[k] < .94]
        if bad: print('%s %d %s dans %s %d %s : %.0f mm, %.0f-%.0f%% vers %s' % (n, i, m, n2, j, q.mats[0], 1000*min(dd[k] for k in bad), 100*s[bad[0]], 100*s[bad[-1]], np.round(C[bad[len(bad)//2]], 3)))
