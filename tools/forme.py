# Formes de base en numpy : chaque forme ajoute (matiere, sommets, faces, uv ou None) a la piece. Normales calculees a la fin (arete vive au dela de 38 degres).
import numpy as np
A = lambda *a: np.array(a, float)
def unit(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-12)
def repere(d):
    d = unit(d); u = np.cross(d, A(0, 0, 1) if abs(d[2]) < .9 else A(0, 1, 0)); u = unit(u); return u, np.cross(d, u), d
def courbe(P, pas=.012):
    P = np.asarray(P, float); Q = np.vstack((2*P[0] - P[1], P, 2*P[-1] - P[-2])); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i-1:i+3]; n = max(2, int(np.linalg.norm(c - b)/pas))
        for t in np.arange(n)/n: out.append(.5*((2*b) + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out + [P[-1]])
class Piece:
    def __init__(s, nom): s.nom, s.L = nom, []
    def add(s, m, V, F, uv=None): s.L.append((m, np.asarray(V, float), np.asarray(F, int), uv)); return s
    def nappe(s, m, G, ferme=True, uv=None, bouts=False):      # G[i][j] : anneaux i de n points j
        G = np.asarray(G, float); a, n = G.shape[:2]; V = G.reshape(-1, 3); F = []; U = None
        J = range(n if ferme else n - 1)
        for i in range(a - 1):
            for j in J: k = (j + 1) % n; p, q, r, t = i*n + j, i*n + k, (i+1)*n + k, (i+1)*n + j; F += [(p, q, r), (p, r, t)]
        F = np.array(F)
        if uv is not None:
            su, sv = uv; du = np.linalg.norm(np.diff(np.concatenate((G, G[:, :1]), 1), axis=1), axis=2).mean(0); cu = np.r_[0, np.cumsum(du)]; cv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G.mean(1), axis=0), axis=1))]; U = np.zeros((len(F), 3, 2)); f = 0
            for i in range(a - 1):
                for j in J: U[f] = [(cu[j], cv[i]), (cu[j+1], cv[i]), (cu[j+1], cv[i+1])]; U[f+1] = [(cu[j], cv[i]), (cu[j+1], cv[i+1]), (cu[j], cv[i+1])]; f += 2
            U = U*[su, sv]
        s.add(m, V, F, U)
        if bouts:
            for g, sens in ((G[0], -1), (G[-1], 1)): W = np.vstack((g, g.mean(0))); s.add(m, W, [((j+1) % n, j, n) if sens < 0 else (j, (j+1) % n, n) for j in range(n)])
        return s
    def tube(s, m, P, r, n=12, lisse=True, bouts=True, plat=1., haut=None, uv=(1, 1), pas=.012, tor=0):
        P = courbe(P, pas) if lisse else np.asarray(P, float); T = np.gradient(P, axis=0); R = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else np.full(len(P), r); u = None; G = []
        for i, (p, t) in enumerate(zip(P, T)):
            t = unit(t)
            if u is None: u = unit(np.cross(t, haut)) if haut is not None else repere(t)[0]
            else: u = unit(u - t*(u @ t))
            w = np.cross(t, u); a = np.arange(n)/n*2*np.pi + tor*i; G.append(p + R[i]*(np.outer(np.cos(a), u) + plat*np.outer(np.sin(a), w)))
        return s.nappe(m, G, uv=uv, bouts=bouts)
    def tour(s, m, o, d, prof, n=24):                           # prof : [(avance, rayon)]
        u, w, d = repere(d); a = np.arange(n)/n*2*np.pi; C = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); return s.nappe(m, [np.asarray(o, float) + d*z + C*max(r, 1e-5) for z, r in prof])
    def prisme(s, m, o, x, y, poly, h, b=.002):                 # polygone convexe (sens direct) dans le plan x,y, epaisseur h selon x^y, chanfrein b
        x, y = unit(x), unit(y); z = np.cross(x, y); P = np.asarray(poly, float); n = len(P); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1)[:, None]; N = np.column_stack((e[:, 1], -e[:, 0])); M = N + np.roll(N, 1, 0); M /= np.maximum((M*M).sum(1)/2, .25)[:, None]
        I = P - M*b; b2 = min(b, h/2.01); G = [np.asarray(o, float) + np.outer(q[:, 0], x) + np.outer(q[:, 1], y) + z*k for q, k in ((I, 0), (P, b2), (P, h - b2), (I, h))]; return s.nappe(m, G, bouts=True)
    def boite(s, m, c, t, b=.002, x=(1, 0, 0), y=(0, 1, 0), coin=0, nc=3):
        a, d, h = t; a, d = a/2, d/2
        if coin: P = [(sx*(a - coin) + coin*np.cos(q), sy*(d - coin) + coin*np.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0 + 90, nc + 1))]
        else: P = [(a, -d), (a, d), (-a, d), (-a, -d)]
        z = np.cross(unit(x), unit(y)); return s.prisme(m, np.asarray(c, float) - z*h/2, x, y, P, h, b)
    def vis(s, m, o, d, r=.004, h=.004): return s.tour(m, o, d, [(0, r*1.5), (h*.3, r*1.5), (h*.3, r), (h, r), (h, 0)], 6)
    def collier(s, o, d, r, m='r2_inox', l=.009):
        u, w, d = repere(d); s.tour(m, np.asarray(o, float) - d*l/2, d, [(0, r), (0, r*1.05), (l, r*1.05), (l, r)], 24); return s.boite(m, np.asarray(o, float) + w*r*1.12, (l*1.5, r*.55, r*.2), .0008, d, u)
    def raccord(s, o, d, r, m='r2_bleu', m2='r2_rouge'):        # raccord vissé de durite tressee
        s.tour(m, o, d, [(0, r), (0, r*1.45), (r*1.6, r*1.45), (r*1.6, r*1.2)], 6); return s.tour(m2, np.asarray(o, float) + unit(d)*r*1.6, d, [(0, r*1.2), (0, r*1.4), (r*1.3, r*1.4), (r*1.3, r*.9), (r*2.2, r*.9)], 6)
    ECH = {'r2_carbone': 34, 'r2_ailettes': 31}
    def triangles(s):                                            # -> {matiere: (P, N, UV)} non indexes
        out = {}
        for m, V, F, U in s.L:
            T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); ok = ar > 1e-11; T, n, ar = T[ok], n[ok], ar[ok]
            if not len(T): continue
            u = n/ar[:, None]; q = np.round(T.reshape(-1, 3)*2e5).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.ravel(); f = np.repeat(np.arange(len(T)), 3); o = np.argsort(inv, kind='stable'); b = np.r_[0, np.nonzero(np.diff(inv[o]))[0] + 1, len(o)]; N = np.zeros((len(o), 3))
            for i, j in zip(b[:-1], b[1:]): k = o[i:j]; g = f[k]; C = (u[g] @ u[g].T) > .788; N[k] = C @ n[g]
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
            if U is None: ax = np.abs(u).argmax(1); W = np.stack([T[:, :, 1], T[:, :, 0], T[:, :, 0]], -1), np.stack([T[:, :, 2], T[:, :, 2], T[:, :, 1]], -1); r = np.arange(len(T)); UV = np.stack((W[0][r, :, ax], W[1][r, :, ax]), -1)*s.ECH.get(m, 10)
            else: UV = np.asarray(U)[ok]
            out.setdefault(m, []).append((T.reshape(-1, 3), N, UV.reshape(-1, 2)))
        return {m: tuple(np.concatenate(x) for x in zip(*L)) for m, L in out.items()}
