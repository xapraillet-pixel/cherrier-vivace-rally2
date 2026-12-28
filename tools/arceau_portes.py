# Portes ouvertes contre arceau, mousses, sieges et planche, sans Blender.   python Outils/arceau_portes.py
# Axe de charniere = noeuds fixes de la porte dans le jbeam du jeu ; ouverture maxi = butee du jeu (beamLongBound 0,6).
import os, sys, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); import arceau_modele as M, arceau_controle as C
def noeuds(f):
    import re; s = open(os.path.join(I_, '..', 'Voiture du jeu', 'vehicles', 'vivace', f), encoding='utf8').read()
    return {m[1]: np.array([float(m[i]) for i in (2, 3, 4)]) for m in re.finditer(r'\["(\w+)",\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+)', s)}
B = noeuds('vivace_body.jbeam'); DF = noeuds('vivace_doors_F.jbeam'); DR = noeuds('vivace_doors_R.jbeam')
def tourne(P, a, b, t):
    u = (b - a)/np.linalg.norm(b - a); q = P - a; return a + q*np.cos(t) + np.cross(u, q)*np.sin(t) + np.outer(q @ u, u)*(1 - np.cos(t))
def butee(D, h, p, f):
    a, b = D[h[0]], D[h[1]]; L0 = np.linalg.norm(D[p] - B[f]); T = np.radians(np.arange(0, 120, .5))
    L = [np.linalg.norm(tourne(D[p][None], a, b, -t)[0] - B[f]) for t in T]; k = [i for i, l in enumerate(L) if l > 1.6*L0]; return np.degrees(T[k[0]]) if k else 90.
class Grille:                                                                            # cherche les points voisins par cases de 15 mm : rapide, exact jusqu'a 15 mm
    def __init__(s, Q, c=.015):
        s.c = c; s.lo = Q.min(0) - 2*c; s.n = ((Q.max(0) - s.lo)/c).astype(int) + 3; k = s.cle(((Q - s.lo)/c).astype(int)); o = np.argsort(k); s.Q = Q[o]; s.k = k[o]
    def cle(s, i): return (i[:, 0]*s.n[1] + i[:, 1])*s.n[2] + i[:, 2]
    def proche(s, P):
        i = np.floor((P - s.lo)/s.c).astype(int); g = np.all((i >= 1) & (i < s.n - 1), 1); P = P[g]; i = i[g]; m, w = 9., None
        for d in np.ndindex(3, 3, 3):
            k = s.cle(i + np.array(d) - 1); a = np.searchsorted(s.k, k); b = np.searchsorted(s.k, k, 'right'); r = b - a
            if not r.sum(): continue
            u = np.repeat(np.arange(len(P)), r); v = np.arange(r.sum()) - np.repeat(np.cumsum(r) - r, r) + np.repeat(a, r); e = np.linalg.norm(P[u] - s.Q[v], axis=1); j = e.argmin()
            if e[j] < m: m, w = e[j], P[u[j]]
        return m, w
if __name__ == '__main__':
    V = {k: v for k, v in C.voisins().items()}; tubes = M.tubes(); Z = np.load(os.path.join(M.D3, 'arceau_final.npz'))
    fixe = {'arceau ' + k.split('|')[1]: C.points(Z[k].reshape(-1, 3, 3), .008) for k in Z.files if k.endswith('|p') and k.split('|')[1] in ('goussets', 'pieds', 'mousses', 'portes')}
    fixe.update({k: C.points(v, .008) for k, v in V.items() if k.startswith(('hab mousse', 'hab baquet', 'hab support', 'dash planche', 'hab extincteur', 'hab lave'))})
    fixe = {k: Grille(v) for k, v in fixe.items() if len(v)}
    for nom, D, h, lim, jeu, hab in (('AV', DF, ('d1l', 'd4l'), ('d5l', 'f2ll'), 'F', 'AV'), ('AR', DR, ('d15l', 'd17l'), ('d18l', 'f4ll'), 'R', 'AR')):
        mx = butee(D, h, *lim); a, b = D[h[0]], D[h[1]]; print('\nporte %s : axe %s -> %s, butee %.0f deg' % (nom, a, b, mx), flush=True)
        for c, s in (('G', 1), ('D', -1)):
            G = {k: C.points(v, .008) for k, v in V.items() if k.startswith('jeu vivace_door') and ('_' + jeu + ('L' if s > 0 else 'R')) in k or k == 'hab porte_' + hab + c}
            m = np.array([s, 1, 1]); pire = {}
            for ang in [0, 1, 2, 3, 5, 8, 12, 18, 25, 35, 45, 55, mx]:
                for k, P in G.items():
                    q = tourne(P*m, a, b, -np.radians(ang))*m
                    assert ang == 0 or (q*m)[:, 0].mean() > (P*m)[:, 0].mean(), 'sens de rotation faux'
                    for n, L, r in tubes:
                        z = q[np.all((q > L.min(0) - .06) & (q < L.max(0) + .06), 1)]
                        if len(z):
                            d = np.full(len(z), 9.)
                            for i in range(0, len(L) - 1, 8):
                                S = L[i:i+9]; u = S[-1] - S[0]; t = np.clip((z - S[0]) @ u/(u @ u), 0, 1); d = np.minimum(d, np.linalg.norm(z - S[0] - t[:, None]*u, axis=1))
                            j = d.argmin(); pire.setdefault((k, 'tube ' + n), []).append((ang, (d[j] - r)*1000, z[j]))
                    for n, Q in fixe.items():
                        e, w = Q.proche(q)
                        if w is not None: pire.setdefault((k, n), []).append((ang, e*1000, w))
            for (k, n), l in sorted(pire.items()):
                f = [x[1] for x in l if x[0] == 0]; w = min(l, key=lambda x: x[1])
                if w[1] < 12: print('  %-28s %-26s mini %6.1f mm a %3.0f deg %s   fermee %s' % (k, n, w[1], w[0], w[2].round(3), '%.1f' % f[0] if f else 'loin'))
