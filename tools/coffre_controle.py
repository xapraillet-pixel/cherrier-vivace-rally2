# Coffre au choix : distances entre les pieces du coffre et la voiture hayon ferme, pour chaque choix.   python Outils/coffre_controle.py      apres coffre_options.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import arceau_modele as AM, coffre_options as K
O = {}; aj = lambda n, t: O.setdefault(n, []).append(np.asarray(t, float).reshape(-1, 3, 3)); z = np.load('D:/rallye2_hab/scene.npz'); PRE = K.PRE
for k in z.files:
    if k.endswith('|p') and z[k].size and not any(s in k for s in ('character', 'vivace_rollcage', 'driveshaft', 'seat', 'coilover', 'exhaust', 'strut', 'glass_int', 'windownet')): aj(k.split('|')[1], z[k])
for p in AM.tout(): [aj('arceau ' + p.nom, q.t[0]) for q in p.L]
h = np.load(I + '/../3D/hab_final.npz'); [aj('hab ' + k.split('|')[1], h[k]) for k in h.files if k.endswith('|p')]; t = np.load('D:/rallye2_hab/outil_leger.npz')
for i, n in enumerate(t['nom']):
    if str(n) not in ('cric', 'sangles_roue'): aj('outil ' + str(n), t['p'][t['k'] == i])
def dens(T, pas=.008):
    L = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); S = []; m_ = np.ceil(L/pas).clip(1, 90)
    for n in np.unique(m_).astype(int): i, j = np.meshgrid(range(n + 1), range(n + 1)); w = i + j <= n; a, b = i[w]/n, j[w]/n; q = T[m_ == n]; S.append((q[:, None, 0]*(1 - a - b)[None, :, None] + q[:, None, 1]*a[None, :, None] + q[:, None, 2]*b[None, :, None]).reshape(-1, 3))
    return np.concatenate(S)
def vox(p, s=.006): return p[np.unique(np.round(p/s).astype(int), axis=0, return_index=True)[1]]
def zone(T): return T[(T[..., 1].max(1) > .8) & (T[..., 1].min(1) < 2.15) & (T[..., 2].max(1) > .5)]
P = {}
for n, l in O.items():
    T = zone(np.concatenate(l))
    if len(T): p = dens(T); p = p[(p[:, 1] > .85) & (p[:, 1] < 2.1) & (p[:, 2] > .53)]; P[n] = vox(p) if len(p) else None
P = {n: p for n, p in P.items() if p is not None}
def proche(a, b, d=.06):                                                                  # distance mini entre deux nuages et l'endroit
    a, b = a[((a > b.min(0) - d) & (a < b.max(0) + d)).all(1)], b[((b > a.min(0) - d) & (b < a.max(0) + d)).all(1)]
    if not len(a) or not len(b): return d, None
    m, o = 9, None
    for q in np.array_split(a, max(1, len(a)//400)):
        g = b[((b > q.min(0) - d) & (b < q.max(0) + d)).all(1)]
        if len(g): e = ((q[:, None] - g)**2).sum(-1); i = np.unravel_index(e.argmin(), e.shape); m, o = min((m, o), (float(e[i])**.5, q[i[0]].round(3).tolist()), key=lambda x: x[0])
    return min(m, d), o
C = np.load('D:/rallye2_coffre/coffre.npz'); M = {}
for k in C.files:
    if k.endswith('|p'): M.setdefault(k.split('|')[0].replace(PRE, ''), []).append(C[k].astype(float))
M = {n: vox(dens(np.concatenate(l)), .005) for n, l in M.items()}
for n, s in (('tool_jack', 'cric'), ('spare_straps', 'sangles_roue')): M[n] = vox(dens(np.concatenate([q[1] for q in K.outils(s)])), .005)
W = np.load(I + '/../3D/roues_secours_profil.npz')
def roue(sol, i):
    L = []; a = np.linspace(0, 2*np.pi, 260, False)
    for k in {'gravel': ('tire_01j_15x7_26_L', 'wheel_27a_15x7'), 'asphalt': ('tire_rally_tarmac_235_40_18', 'wheel_11a_18x8')}[sol]:
        for r, h in W[k]:
            for s in ((1, -1) if 'tire' in k else (1,)): L.append(np.c_[r*np.cos(a), K.CY + K.DY*i + r*np.sin(a), np.full(260, K.ZR[sol] + K.DZ*i + s*h)])
    q = np.load(I + '/../3D/jante_%s.npz' % {'gravel': 'terre', 'asphalt': 'asphalte'}[sol])['p'].reshape(-1, 3, 3).astype(float); q = dens(np.stack([-q[..., 2], q[..., 1], q[..., 0]], -1)); L.append(q + [0, K.CY + K.DY*i, K.ZR[sol] + K.DZ*i])          # nouvelle jante, face vers le haut
    return vox(np.concatenate(L), .005)
SEUIL = .010
def controle(verbeux=True):
    pire = {}
    for sol in ('gravel', 'asphalt'):
        for n in (0, 1, 2):
            E = {'cric': M['tool_jack' if n < 2 else 'tool_jack_forward']}
            if n: E['sangles'] = M['spare_straps' if n == 1 else 'spare_straps_high']
            for i in range(n): E['roue %d' % (i + 1)] = roue(sol, i)
            y, z_ = K.POSE[n]; E['rampe'] = M['light_pod_stowed'] + [0, y, z_]; E['attaches'] = M['light_pod_ties_%d' % n]
            if sol == 'asphalt' and not n: continue
            print('==', sol, n, 'roue(s)'); L = []
            for a, p in E.items():
                for c, q in P.items(): d, o = proche(p, q); L.append((round(d*1000), a, c, o))
            N = list(E)
            for i, a in enumerate(N):
                for b in N[i+1:]: d, o = proche(E[a], E[b]); L.append((round(d*1000), a, b, o))
            for x in sorted(L, key=lambda x: x[0]):
                if x[0] < 25: print('  %3d mm  %-9s %-28s %s' % x)
if __name__ == '__main__': controle()
