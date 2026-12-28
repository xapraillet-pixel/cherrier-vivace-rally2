# blender -b -P Outils/dash_contacts.py : planche et electronique contre la voiture, capot et portes fermes (les ouvrants s'ouvrent vers l'exterieur), et contre les pieces d'habitacle de l'autre session si presentes
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from mathutils.bvhtree import BVHTree; from dash_liste import OTE
V = np.load('D:/rallye2_hab/scene.npz'); D = np.load(os.path.join(ICI, '..', '3D', 'dash_final.npz')); G, M = {}, {}
RET = tuple(OTE) + ('vivace_dash', 'vivace_display_frame_b', 'digidash', 'grp_extinguisher', 'vavace_signalstalk', 'vivace_wiperstalk')       # remplaces ou retires par notre piece
for k in V.files:
    if k.endswith('|p') and not k.split('|')[1].startswith(RET): G.setdefault(k.split('|')[1], []).append(V[k].reshape(-1, 3, 3))
for k in D.files:
    if k.endswith('|p'): M.setdefault(k.split('|')[1], []).append(np.asarray(D[k], float).reshape(-1, 3, 3))
arb = lambda T: BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(3*len(T)).reshape(-1, 3).tolist())
M = {n: np.concatenate(L) for n, L in M.items()}; A = {n: arb(T) for n, T in M.items()}; G = {n: np.concatenate(L) for n, L in G.items()}; lo = np.min([T.reshape(-1, 3).min(0) for T in M.values()], 0) - .05; hi = np.max([T.reshape(-1, 3).max(0) for T in M.values()], 0) + .05
G = {n: T[((T.max(1) > lo) & (T.min(1) < hi)).all(1)] for n, T in G.items()}; G = {n: T for n, T in G.items() if len(T)}
def dit(a, T, b, B_):
    o = A[a].overlap(B_)
    if o: m = T[sorted({i for i, _ in o})].reshape(-1, 3); print('TRAVERSE  %-18s / %-26s %3d faces  x %.3f/%.3f  y %.3f/%.3f  z %.3f/%.3f' % (a, b, len(m)//3, m[:, 0].min(), m[:, 0].max(), m[:, 1].min(), m[:, 1].max(), m[:, 2].min(), m[:, 2].max()))
    else:
        P = np.unique(np.round(T.reshape(-1, 3), 4), axis=0); d = [(B_.find_nearest(p.tolist())[3] if B_.find_nearest(p.tolist())[3] is not None else 9, tuple(p)) for p in P]; e = min(d)
        if e[0] < .012: print('proche    %-18s / %-26s %4.1f mm  en %s' % (a, b, e[0]*1000, np.round(e[1], 3)))
print('voisins :', len(G))
for n, T in G.items():
    b = arb(T)
    for a in M: dit(a, M[a], n, b)
print('--- nos pieces entre elles'); K = list(M)
for i, a in enumerate(K):
    for b in K[i+1:]: dit(a, M[a], b, A[b])
