# Chandelle d'assistance, d'apres References/chandelles/qualitec_swagier_g07.jpg (tole d'acier S355 pliee, laquee noir, 570 x 395 mm, broche 21,3 mm, 4,66 kg). Quatre pieces identiques.
# Repere : origine sur l'axe de la broche, au nu de la face cote voiture ; broche vers x-, plis vers x+ (dehors), y = longueur de la voiture, z = haut. Sol a z = -SOL.
import numpy as np; from hab_outils import *
SOL = .55935; HT, HB, PR, EPT = .021, .1975, .060, .003; BR = .01065; ZT = -.002                                    # demi-largeurs haut et bas, profondeur des plis, epaisseur, rayon de broche, haut de tole ; largeur, hauteur et broche : fiche ; le reste : proportions relevees sur la photo
FE = ((-.150, -.322, .036), (-.385, -.492, .038))                                       # fenetres : haut, bas, largeur de bande
def h(z): return HT + (HB - HT)*(ZT - z)/(ZT + SOL)
def contour(r, n, e=0): return arrondi([(h(ZT) - e, ZT - e), (-h(ZT) + e, ZT - e), (-HB + e*1.3, -SOL + e), (HB - e*1.3, -SOL + e)], r, n)
def fen(k, r, n, e=0): a, b, w = FE[k]; return arrondi([(h(a) - w + e, a + e), (-h(a) + w - e, a + e), (-h(b) + w - e, b - e), (h(b) - w + e, b - e)], r, n)
def droite(P): P = np.asarray(P); i = P[:, 0] > 0; Q = P[i]; return Q[np.argsort(-Q[:, 1], kind='stable')]                                        # moitie y > 0, de haut en bas
def face(r, n, rf, e=0):                                                                # tole ajouree : deux moities sans trou
    C = droite(contour(r, n, e)); L = [(0, C[0][1])] + [tuple(c) for c in C] + [(0, C[-1][1])]
    for k in (1, 0): F = droite(fen(k, rf, n)); L += [(0, F[-1][1])] + [tuple(c) for c in F[::-1]] + [(0, F[0][1])]
    L = np.array(L); T_ = np.array(oreilles(L if np.sum(L[:, 0]*np.roll(L[:, 1], -1) - L[:, 1]*np.roll(L[:, 0], -1)) > 0 else L[::-1])).reshape(-1, 3); L = L if np.sum(L[:, 0]*np.roll(L[:, 1], -1) - L[:, 1]*np.roll(L[:, 0], -1)) > 0 else L[::-1]
    return np.vstack((L, L*[-1, 1])), np.vstack((T_, T_[:, ::-1] + len(L)))
V3 = lambda P, x: np.column_stack((np.full(len(P), float(x)), P))
def bande(q, m, G, sens, sg=0):                                                          # bande ouverte ou fermee, legere, tournee du bon cote ; G = (rangs, points, 3)
    G = np.asarray(G, float); G = np.concatenate((G, G[:, :1]), 1); c = G.reshape(-1, 3).mean(0); n = np.cross(G[0, 1:] - G[0, :-1], G[1, :-1] - G[0, :-1]); G = G if np.sum(n*(G[0, :-1] - c))*sens > 0 else G[:, ::-1]; q.bande(m, G, False, sg)
def creux(P2, c, R=.0155, r=.0068, d=.0036): t = np.clip((np.linalg.norm(P2 - c, axis=-1) - r)/(R - r), 0, 1); return -d*(1 - t*t*(3 - 2*t))      # cuvette emboutie autour de chaque trou
def pli(q, a, b, n_, trous, x0=0., x1=PR, cote=1):                                       # version detaillee d'un pli : grille de 1 mm, trous emboutis ; a, b dans le plan (y, z), n_ = normale
    a, b = A(0, *a), A(0, *b); L = np.linalg.norm(b - a); u = (b - a)/L; s = np.linspace(0, L, int(L/.0011)); x = np.linspace(x0, x1, int((x1 - x0)/.0011)); S, W_ = np.meshgrid(s, x, indexing='ij'); H = np.zeros_like(S); P2 = np.stack((S, W_), -1)
    for t in trous: H += creux(P2, np.array([t, (x0 + x1)/2]))
    G = a + S[..., None]*u + W_[..., None]*X + (H*cote)[..., None]*n_; q.dnappe('peint_noir', G, ferme=False)
    m_, V, F = q.H[-1]; w = np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]]) @ n_; q.H[-1] = (m_, V, F if w > 0 else F[:, ::-1])
    for t in trous: c = a + u*t + X*(x0 + x1)/2 + n_*(-.0033 if cote > 0 else .0037); q.dtour('noir_fond', c, n_, [(0, .0066), (.0002, 0)], 24, 0)
def chandelle():
    p = Piece('chandelle', 1.); fi_ = lambda q, V, F, m='peint_noir': q.det(m, V, F)
    for s, x, e, k in ((-1, 0., 0., 'face'), (1, EPT, EPT, 'dos')):
        q = p._p(1.); P, T_ = face(.008, 2, .010, e); V = V3(P, x); T_ = T_ if (np.cross(V[T_[0, 1]] - V[T_[0, 0]], V[T_[0, 2]] - V[T_[0, 0]])[0]*s > 0) else T_[:, ::-1]; q.plan('peint_noir', V, T_, 0, Y, Z); P, T_ = face(.008, 6, .010, e); V = V3(P, x); T_ = T_ if (np.cross(V[T_[0, 1]] - V[T_[0, 0]], V[T_[0, 2]] - V[T_[0, 0]])[0]*s > 0) else T_[:, ::-1]; q.det('peint_noir', V, T_)
    C, Ci = contour(.008, 2), contour(.006, 2, EPT)
    for s, K, x0 in ((1, C, 0.), (-1, Ci, EPT)):                                          # grand pli, dehors puis dedans
        q = p._p(1.); bande(q, 'peint_noir', [V3(K, x0), V3(K, PR)], s); hd = contour(.008, 8) if s > 0 else contour(.006, 8, EPT)
        o = [(h(ZT), ZT), (HB, -SOL)] if s > 0 else [(h(ZT) - EPT, ZT - EPT), (HB - 1.3*EPT, -SOL + EPT)]
        for sy in (1, -1):
            a, b = [np.array((sy*y_, z_)) for y_, z_ in o]; u = unit(b - a); n_ = A(0, -u[1], u[0]); n_ = n_*np.sign(n_[1])*sy; L = np.linalg.norm(b - a); pli(q, a + u*.008, b - u*.008, n_*s, [.030 - .008 + i*(L - .060)/9 for i in range(10)], x0, PR, s)
        G = np.stack((V3(hd, x0), V3(hd, PR))); G = G - np.array([0., 0, 0]); q2 = [k for k in range(len(hd))]
        for i in q2:                                                                     # coins et base, en facettes fines
            j = (i + 1) % len(hd); l = np.linalg.norm(hd[j] - hd[i]); base_ = abs(hd[i][1] - hd[j][1]) < 1e-5
            if l < .1 or base_: V = np.array([G[0, i], G[0, j], G[1, j], G[1, i]]); f = np.array([(0, 1, 2), (0, 2, 3)]); c = np.array([0, *hd.mean(0)]); w = np.cross(V[1] - V[0], V[2] - V[0]) @ (V.mean(0) - c)*s; q.det('peint_noir', V, f if w > 0 else f[:, ::-1])
    q = p._p(1.); g = np.stack((V3(Ci, PR), V3(C, PR))); G = np.concatenate((g, g[:, :1]), 1); n = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0])[0]; q.bande('peint_noir', G if n > 0 else G[:, ::-1], False, 0); q.dnappe('peint_noir', G if n > 0 else G[:, ::-1], ferme=False)      # chant de la tole
    for k in (0, 1):                                                                     # bords des fenetres replies de 12 mm
        for s, e in ((-1, 0.), (1, EPT)): F1, F2 = fen(k, .010, 2, e), fen(k, .010, 8, e); q = p._p(1.); bande(q, 'peint_noir', [V3(F1, 0 if s < 0 else EPT), V3(F1, .014)], s); G = np.stack((V3(F2, 0 if s < 0 else EPT), V3(F2, .014))); G = np.concatenate((G, G[:, :1]), 1); n = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0]) @ (G[0, 0] - G[0].mean(0)); q.dnappe('peint_noir', G if n*s > 0 else G[:, ::-1], ferme=False)
    ze = FE[0][1] - .004; w = h(ze) - .004                                               # tablette percee entre les deux fenetres
    for s, z_ in ((1, ze), (-1, ze - EPT)): q = p._p(1.); V = np.array([(.014, -w, z_), (PR - .004, -w, z_), (PR - .004, w, z_), (.014, w, z_)]); q.plan('peint_noir', V, [(0, 1, 2), (0, 2, 3)][::1] if s > 0 else [(0, 2, 1), (0, 3, 2)], 0, Y, X); pli(q, (-w, z_), (w, z_), Z*s, [w + i*.036 for i in (-2, -1, 0, 1, 2)], .014, PR - .004, s)
    q = p.tour('peint_noir', A(PR + .001, 0, 0), -X, [(0, 0), (0, BR), (PR + .0165, BR)], 10, 40, .0012, dens=1.6); q = p.tour('usine', A(-.0155, 0, 0), -X, [(0, BR), (.0660, BR), (.0705, BR - .0045), (.0705, 0)], 10, 40, .0010, dens=1.8)      # broche : laque usee au metal la ou elle entre dans la voiture
    cordon(p.L[-2], 'peint_noir', A(-.0004, 0, 0), -X, BR + .0010, .0020, 30); return p
PIECES = (chandelle,)
