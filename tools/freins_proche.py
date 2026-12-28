# Distance la plus courte entre deux nuages de points, sans scipy.
import numpy as np
def proche(a, b, lim=.05):
    """distance la plus courte, cherchee par cases de 10 mm qui s'elargissent (au-dela de lim : non mesure)"""
    G = {}
    for i, k in enumerate(map(tuple, np.floor(b/.01).astype(int))): G.setdefault(k, []).append(i)
    ka = np.floor(a/.01).astype(int); occ = np.array(list(G)); best = (lim, None); U_, inv = np.unique(ka, axis=0, return_inverse=True); inv = inv.ravel(); mn = np.array([np.linalg.norm(np.maximum(np.abs(occ - u) - 1, 0), axis=1).min()*.01 for u in U_])
    for j in np.argsort(mn):
        if mn[j] >= best[0]: break
        o = occ[np.linalg.norm(np.maximum(np.abs(occ - U_[j]) - 1, 0), axis=1)*.01 < best[0]]; q = b[np.concatenate([G[tuple(x)] for x in o])]; w = a[inv == j]; d = np.linalg.norm(w[:, None] - q[None], axis=2); k = np.unravel_index(d.argmin(), d.shape)
        if d[k] < best[0]: best = (d[k], tuple(int(x) for x in (w[k[0]]*1000).round()))
    return best
