# blender -b -P Outils/hab_controle.py : l'habitacle et le coffre contre la voiture, la planche de bord Rally2 et entre pieces ; portes ouvertes ; leviers et volant en mouvement
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import hab_modele as B; from mathutils.bvhtree import BVHTree; from hab_liste import OTE, DASH
TMP = 'D:/rallye2_hab/'; G = {}; V = np.load(TMP + 'scene.npz'); W = np.load(TMP + 'roue.npz')
for S in (V, W):
    for k in S.files:
        n = k.split('|')[1]
        if k.endswith('|p') and not n.startswith(OTE + DASH + ('vivace_driveshaft', 'vivace_rollcage')) and 'character' not in k: G.setdefault(n, []).append(S[k].reshape(-1, 3, 3))
import arceau_modele as AM
for p in AM.tout(): G['arceau:' + p.nom] = [np.concatenate([q.t[0] for q in p.L])]
Z = np.load(os.path.join(ICI, '..', '3D', 'dash_final.npz'))
for k in Z.files:
    if k.endswith('|p'): G.setdefault('dash:' + k.split('|')[1], []).append(Z[k].reshape(-1, 3, 3))
arb = lambda T: BVHTree.FromPolygons(np.asarray(T).reshape(-1, 3).tolist(), np.arange(3*len(T)).reshape(-1, 3).tolist())
CAR = {n: arb(np.concatenate(L)) for n, L in G.items()}; L = B.tout(); PT = {}
for p in L: PT.setdefault(p.nom, []).extend(p.L)
T = {n: np.concatenate([q.t[0] for q in Q]) for n, Q in PT.items()}; AR = {n: arb(t) for n, t in T.items()}
def dit(a, b, t, o, x=''): m = t[sorted({i for i, _ in o})].reshape(-1, 3); print('%-17s x %-32s %3d faces  x %.2f/%.2f  y %.2f/%.2f  z %.2f/%.2f %s' % (a, b, len({i for i, _ in o}), m[:, 0].min(), m[:, 0].max(), m[:, 1].min(), m[:, 1].max(), m[:, 2].min(), m[:, 2].max(), x))
print('--- contre la voiture')
for n in T:
    for c, b in CAR.items():
        o = AR[n].overlap(b)
        if o: dit(n, c, T[n], o)
print('--- entre pieces'); N = list(T)
for i, a in enumerate(N):
    for b in N[i+1:]:
        o = AR[a].overlap(AR[b])
        if o: dit(a, b, T[a], o)
import hab_leviers as HL, hab_volant as HV, hab_pedales as HP
def rx(t, c, a): c = np.array(c); a = np.radians(a); M = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); return (t - c) @ M.T + c
print('--- en mouvement')
for nom, piv, A_ in (('levier_vitesses', HL.PIV_V, (-4.5, 4.5)), ('frein_main', HL.PIV_F, (-11, -5)), ('pedale_gaz', HP.PIV['gaz'], (4, 8)), ('pedale_frein', HP.PIV['frein'], (4, 8)), ('pedale_embrayage', HP.PIV['embrayage'], (4, 8))):
    for a in A_:
        t = rx(T[nom], piv, a); b = arb(t)
        for c, d in list(CAR.items()) + [(k, v) for k, v in AR.items() if k != nom]:
            o = b.overlap(d)
            if o: dit(nom + ' %+.1f' % a, c, t, o)
for a in range(0, 360, 30):
    n = np.array(HV.N); r = np.radians(a); K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); M = np.eye(3) + np.sin(r)*K + (1 - np.cos(r))*K@K; c0 = np.array(HV.HUB); t = (T['volant'] - c0) @ M.T + c0; b = arb(t)
    for c, d in list(CAR.items()) + [(k, v) for k, v in AR.items() if k not in ('volant', 'colonne')]:
        o = b.overlap(d)
        if o: dit('volant %d' % a, c, t, o)
