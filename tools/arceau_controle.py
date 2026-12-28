# Espace libre entre chaque piece de l'arceau et ce qui l'entoure, sans Blender.   python Outils/arceau_controle.py
import os, sys, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); import arceau_modele as M
SCENE = 'D:/rallye2_hab/scene.npz'; EXCLU = ('vivace_rollcage', 'racing_seat', 'vivace_dash', 'steer', 'grp_extinguisher', 'grp_footplate', 'digidash', 'vivace_display', 'vivace_gauges')
def voisins():
    V = np.load(SCENE); o = {}
    for k in V.files:
        if k.endswith('|p') and not k.split('|')[1].startswith(EXCLU): o.setdefault('jeu ' + k.split('|')[1], []).append(V[k].reshape(-1, 3, 3))
    Z = np.load(os.path.join(M.D3, 'dash_final.npz'))
    for k in Z.files:
        if k.endswith('|p'): o.setdefault('dash ' + k.split('|')[1], []).append(Z[k].reshape(-1, 3, 3))
    try:
        import hab_modele as H
        for p in H.tout(): o.setdefault('hab ' + p.nom, []).append(np.concatenate([q.t[0] for q in p.L]))
    except Exception as e: print('pieces interieur illisibles :', repr(e)[:200])
    return {k: np.concatenate(v) for k, v in o.items()}
def points(T, pas=.006):                                                                  # surface -> nuage de points serre
    T = T[(T.min(1)[:, 1] < 1.6) & (T.max(1)[:, 1] > -1.1)]; l = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); o = []
    for n in np.unique(np.minimum(np.ceil(l/pas).astype(int), 120)):
        t = T[np.minimum(np.ceil(l/pas).astype(int), 120) == n]; n = max(n, 1); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = i + j <= n; a, b = i[k]/n, j[k]/n; o.append((t[:, None, 0]*(1 - a - b)[None, :, None] + t[:, None, 1]*a[None, :, None] + t[:, None, 2]*b[None, :, None]).reshape(-1, 3))
    return np.concatenate(o) if o else np.zeros((0, 3))
if __name__ == '__main__':
    V = {k: points(v) for k, v in voisins().items()}; sortie = {}
    for n, C, r in M.tubes():
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; C = C[(L > .045) & (L < L[-1] - .045)]                       # les bouts sont soudes : pas comptes
        for k, P in V.items():
            q = P[np.all((P > C.min(0) - .06) & (P < C.max(0) + .06), 1)]
            if not len(q): continue
            d = np.full(len(q), 9.)
            for a in range(0, len(C), 8): S = C[a:a+9]; u = S[-1] - S[0]; t = np.clip((q - S[0]) @ u/(u @ u), 0, 1); d = np.minimum(d, np.linalg.norm(q - S[0] - t[:, None]*u, axis=1))
            i = d.argmin(); j = (d[i] - r)*1000
            if j < 15: print('%-18s %-34s %6.1f mm  %s' % (n, k, j, q[i].round(3)))
