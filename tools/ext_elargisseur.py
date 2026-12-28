# Elargisseurs Rally2 (dessin a nous) : caisson plat rapporte sur la tole de serie, sans aero. La tole officielle reste appelee par son nom, jamais copiee.
#   python Outils/ext_elargisseur.py   -> 3D/ext_elargisseur.npz (elargisseurs + pieces officielles, pour ext_image.py sil=...)
import os, sys, json, pickle, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); DAE = 'D:/rallye2_ext/vivace_dae.pkl'; LX = .9775
class PchipInterpolator:                                                                 # cubique monotone (Fritsch-Carlson), sans scipy
    def __init__(s, x, y): s.x, s.y = np.asarray(x, float), np.asarray(y, float); h = np.diff(s.x); d = np.diff(s.y)/h; m = np.zeros(len(s.x)); w1, w2 = 2*h[1:] + h[:-1], h[1:] + 2*h[:-1]; k = d[1:]*d[:-1] > 0; m[1:-1][k] = ((w1 + w2)[k]/(w1[k]/d[:-1][k] + w2[k]/d[1:][k])); m[0], m[-1] = d[0], d[-1]; s.m = m
    def __call__(s, q): q = np.asarray(q, float); i = np.clip(np.searchsorted(s.x, q, 'right') - 1, 0, len(s.x) - 2); h = s.x[i+1] - s.x[i]; t = (q - s.x[i])/h; return s.y[i]*(1 + 2*t)*(1 - t)**2 + s.m[i]*h*t*(1 - t)**2 + s.y[i+1]*t*t*(3 - 2*t) + s.m[i+1]*h*t*t*(t - 1)
class Peau:                                                                              # x exterieur (cote gauche) de la tole et sa normale, lus par rayon
    def __init__(s, G, noms): Q = [q for n in noms for q in G[n] if 'grille' not in q[0]]; s.bas = np.concatenate([np.full(len(np.asarray(q[1]).reshape(-1, 3, 3)), 'sideskirt' in n) for n in noms for q in G[n] if 'grille' not in q[0]]); T, N = [np.concatenate([np.asarray(q[k]).reshape(-1, 3, 3) for q in Q]) for k in (1, 2)]; k = T[:, :, 0].max(1) > .3; s.T, s.N, s.bas = T[k], N[k], s.bas[k]
    def lire(s, y, z):
        a = s.T[:, :, 1:]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; d = np.where(abs(d) < 1e-12, np.nan, d); o = np.array((y, z)) - a[:, 0]; u = (o[:, 0]*f[:, 1] - o[:, 1]*f[:, 0])/d; v = (e[:, 0]*o[:, 1] - e[:, 1]*o[:, 0])/d; k = np.where((u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & ~(s.bas & (z > .305) & (y > 0)))[0]
        if not len(k): return np.nan, np.array((1., 0, 0))
        w = np.stack((1 - u[k] - v[k], u[k], v[k]), 1); x = (s.T[k][:, :, 0]*w).sum(1); i = x.argmax(); n = (s.N[k[i]]*w[i][:, None]).sum(0); return x[i], n/np.linalg.norm(n)
    def x(s, y, z): return s.lire(y, z)[0]
def creuse(w, d):                                                                        # montee 0 -> 1 : tangente a la tole, se creuse, finit en arete arrondie de +- d
    w = np.clip(w, 0, 1 + d); c = lambda w: 1.25*w**2 - .25*w**3 + 0*w; m1 = 1.75; a = c(1 - d); k = (1 - a)/(m1*d); return np.where(w < 1 - d, c(w), 1 - k*m1*(1 + d - w)**2/(4*d))
def pan(w, m0, d):                                                                       # montee 0 -> 1 presque plane : part avec la pente m0 du bouclier, finit en arete arrondie
    m1 = 2.05 - m0; w = np.clip(w, 0, 1 + d); c = lambda w: m0*(w - 2*w**2 + w**3) + 3*w**2 - 2*w**3 + m1*(w**3 - w**2); a = c(1 - d); k = (1 - a)/(m1*d); return np.where(w < 1 - d, c(w), 1 - k*m1*(1 + d - w)**2/(4*d))
EB = .006                                                                                # arrondi du bord de roue
# --- place du pneu : rayon balaye autour du moyeu (ext_passage_marge.py : comprime a fond et braque a fond) + 20 mm ; la tole est decoupee sur cette ligne, le toit interieur aussi
PNEU = {'av': ((-1.342, .32), {-30: 373, -15: 360, 0: 347, 10: 357, 20: 383, 30: 408, 40: 432, 50: 451, 60: 468, 70: 469, 80: 474, 90: 483, 100: 493, 110: 494, 120: 480, 130: 468, 140: 449, 150: 426, 160: 399, 170: 378, 180: 372, 195: 390, 210: 410, 220: 420}),
        'ar': ((1.338, .32), {-30: 381, -15: 340, 0: 330, 10: 337, 20: 365, 30: 398, 40: 428, 50: 453, 60: 473, 70: 487, 80: 493, 90: 494, 100: 491, 110: 482, 120: 465, 130: 442, 140: 414, 150: 383, 160: 361, 170: 340, 180: 330, 195: 350, 210: 401})}
PNEU2 = {'av': {-30: 420, -15: 366, 0: 351, 15: 383, 30: 423, 45: 458, 60: 468, 75: 468, 90: 485, 105: 494, 120: 492, 135: 471, 150: 436, 165: 397, 180: 374, 195: 404, 210: 454},   # meme chose plus a l'interieur (x 640 a 840)
         'ar': {-30: 392, -15: 337, 0: 329, 15: 357, 30: 405, 45: 443, 60: 472, 75: 486, 90: 487, 105: 483, 120: 464, 135: 431, 150: 389, 165: 342, 180: 331, 195: 359, 210: 412}}
XB = .775                                                                                # le pare-boue s'arrete ici : l'amortisseur commence a x 760
def enveloppe(P):                                                                        # enveloppe convexe
    P = P[np.lexsort((P[:, 1], P[:, 0]))]; H = []
    for L in (P, P[::-1]):
        h = []
        for p in L:
            while len(h) > 1 and (h[-1][0] - h[-2][0])*(p[1] - h[-2][1]) - (h[-1][1] - h[-2][1])*(p[0] - h[-2][0]) <= 1e-12: h.pop()
            h.append(p)
        H += h[:-1]
    return np.array(H)
class Place:
    def __init__(s, bout, marge=.020, fond=False):
        s.m, d = PNEU[bout]; d = PNEU2[bout] if fond else d; s.f = None if fond else Place(bout, marge, True); a = np.radians(list(d)); q = np.array(list(d.values()))/1000 + marge; s.H = enveloppe(np.stack((q*np.cos(a), q*np.sin(a)), 1))
    def r(s, an):                                                                        # rayon de l'enveloppe dans une direction
        d = np.array((np.cos(an), np.sin(an))); a, b = s.H, np.roll(s.H, -1, 0); e = b - a; k = d[0]*e[:, 1] - d[1]*e[:, 0]; k = np.where(abs(k) < 1e-12, np.nan, k); u = (a[:, 0]*e[:, 1] - a[:, 1]*e[:, 0])/k; v = (a[:, 0]*d[1] - a[:, 1]*d[0])/k; return np.nanmax(np.where((v >= -1e-6) & (v <= 1 + 1e-6) & (u > 0), u, np.nan))
    def polygone(s):                                                                     # decoupe des toles : au dela des deux enveloppes et du pare-boue
        an = np.radians(np.arange(-40, 224, 12)); q = np.array([max(s.r(a), s.f.r(a))*1.006 for a in an]); B = (AV if s.m[0] < 0 else AR)['B'][::4, 1:]; B = B if s.m[0] < 0 else np.r_[B, [(.397, .428), (.410, -.075)]]; B = B*(1 + .016/np.hypot(*B.T))[:, None]; return enveloppe(np.r_[np.stack((q*np.cos(an), q*np.sin(an)), 1), B]) + s.m
def lignes(L, d): L = np.array(L, float); return [PchipInterpolator(L[:, 0], L[:, k]) for k in range(1, L.shape[1])]
class Elargisseur:
    # T : (t, y, z) du pied, pose sur la tole ; B : (t, y, z) du bord de roue depuis le moyeu, ou A : (t, angle, rayon) ; W : (t, largeur du pan incline en fraction) ; F : (t, retrait de la face)
    def __init__(s, peau, moy, T, W, F, A=None, B=None, place=None, h=None, M=None, V=None, X=None, D=None):
        s.y, s.z = lignes(T, 0); s.m, s.p, s.pl = moy, peau, place; s.M = lignes(M, 0) if M else None; s.V = lignes(V, 0)[0] if V else (lambda t: 0*np.asarray(t, float)); s.v = bool(V); s.D = lignes(D, 0)[0] if D else None; s.lx = lignes(X, 0)[0] if X else (lambda t: LX); s.W, s.F = lignes(W, 0)[0], lignes(F, 0)[0]
        if A is not None: a, r = lignes(A, 0); s.by, s.bz = lambda q: r(q)*np.cos(np.radians(a(q))), lambda q: r(q)*np.sin(np.radians(a(q)))
        else: s.by, s.bz = lignes(B, 0)
        t = np.linspace(T[0][0], T[-1][0], 121)
        def lit(y, z, nom, l): x = np.array([peau.x(a, b) for a, b in zip(y, z)]); k = ~np.isnan(x); print('  %s : %d points hors tole sur 121' % (nom, (~k).sum())); x = np.interp(t, t[k], x[k]); return PchipInterpolator(t, x + (0 if hasattr(peau, 'ps') else .0006) if not l else np.convolve(np.pad(x, l, mode='edge'), np.ones(2*l + 1)/(2*l + 1), 'valid'))
        s.x0, s.xi = lit(s.y(t), s.z(t), 'pied', 0), lit(moy[0] + s.by(t), moy[1] + s.bz(t), 'bord de roue', 3)
        s.tt, s.vv = np.linspace(T[0][0], T[-1][0], 161), np.linspace(0, 1, 21); s.X = np.zeros((161, 21))                                     # tole sous toute la surface : la piece s'appuie dessus et ne la traverse pas
        for i, q in enumerate(s.tt):
            a, b = np.array((s.y(q), s.z(q))), np.array((moy[0] + s.by(q), moy[1] + s.bz(q))); x = np.array([peau.x(*(a + (b - a)*v)) for v in s.vv]); x[0] = s.x0(q); k = ~np.isnan(x); x = np.interp(s.vv, s.vv[k], x[k]); p = a + (b - a)*s.vv[:, None]
            if a[0] > 0:                                                                 # creux du bas de porte arriere : comble en douceur en quittant le pied
                for j in np.where((p[:, 1] > .26) & (p[:, 1] < .43))[0]:
                    h, l = peau.x(p[j, 0], .43), peau.x(p[j, 0], .26); c = l + (h - l)*np.clip((p[j, 1] - .26)/.17, 0, 1); w = np.clip(s.vv[j]*3, 0, 1); x[j] += max(c - x[j], 0)*w*w*(3 - 2*w) if c == c else 0
            s.X[i] = x
        for _ in range(30 if a[0] > 0 else 8):                                                               # relief de la tole adouci sous la piece, sans toucher au pied
            Y = np.pad(s.X, 1, mode='edge'); Y[:, -1] = 2*Y[:, -2] - Y[:, -3]; Y[0], Y[-1] = 2*Y[1] - Y[2], 2*Y[-2] - Y[-3]; Z = (Y[:-2, 1:-1] + Y[2:, 1:-1] + Y[1:-1, :-2] + Y[1:-1, 2:] + 4*Y[1:-1, 1:-1])/8; Z[:, 0] = s.X[:, 0]; s.X = Z
    def tole(s, t, v): a = np.interp(t, s.tt, np.arange(161)); b = v*20; i, j = np.minimum(a.astype(int), 159), np.minimum(b.astype(int), 19); a, b = a - i, b - j; X = s.X; return X[i, j]*(1 - a)*(1 - b) + X[i+1, j]*a*(1 - b) + X[i, j+1]*(1 - a)*b + X[i+1, j+1]*a*b
    def pt(s, t, u):                                                                     # u 0..1 : pied -> bord ; 1..2 : arrondi ; 2..3 : retour jusqu'a la tole
        t, u = np.broadcast_arrays(np.asarray(t, float), np.asarray(u, float)); by, bz = s.by(t), s.bz(t); r = np.hypot(by, bz); c, si = by/r, bz/r; b = EB; ye, ze = s.m[0] + by + b*c, s.m[1] + bz + b*si; v = np.clip(u, 0, 1); y0, z0 = s.y(t), s.z(t); y, z = y0 + (ye - y0)*v, z0 + (ze - z0)*v
        xf = s.lx(t) - s.F(t)*(1 - .75*v); x0 = s.x0(t) + s.tole(t, v) - s.tole(t, 0*v); W, V = s.W(t), s.V(t); d = .2*(1 - W) if s.D is None else s.D(t); x = x0 + np.maximum(xf - x0, 0)*creuse((v - V)/(W - V), d)
        if s.M: k = s.M[0](t); x = x*(1 - k) + k*(s.x0(t) + (xf - s.x0(t))*pan(v/W, s.M[1](t), d))
        if getattr(s, 'enf', None): x = x - s.enf(z0)*(1 - v)                             # pied noye de 1,5 mm : pas de fente la ou la tole est bombee
        q = np.clip(u - 1, 0, 1)*np.pi/2; e = np.clip(u - 2, 0, 1)*np.clip(xf - s.xi(t) + .004, .028, .125)
        return np.stack((x - b*(1 - np.cos(q)) - e, y - c*b*np.sin(q), z - si*b*np.sin(q)), -1)
    def coupe(s, t):                                                                     # ou la ligne de porte croise la colonne t (0 = pied, 1 = bord de roue)
        v = np.linspace(0, 1, 201); y = s.y(t) + (s.m[0] + s.by(t) - s.y(t))*v; z = s.z(t) + (s.m[1] + s.bz(t) - s.z(t))*v; k = np.where(dans(COUPE, y, z))[0]; return float(v[k[0]]) if len(k) else 1.
    def creux(s, t):                                                                     # dessous : levre de 9 mm, montee dans la coque, toit jusqu'au bord de la tole decoupee
        p1, p0 = s.pt(t, 1.), s.pt(t, 0.); l = s.pt(t, 2.) - [.004 if s.m[0] > 0 else .009, 0, 0]; an = np.arctan2(s.bz(t), s.by(t)); re = np.hypot(s.by(t), s.bz(t)); ri = s.pl.r(an) if s.pl else 0
        if ri <= re + .004: b = l - [.0005, 0, 0]
        else:                                                                            # sur la ligne bord -> pied, la ou le pneu a fini de monter
            v = np.linspace(1, 0, 101); q = s.pt(t, v); k = np.array([np.hypot(y - s.m[0], z - s.m[1]) - s.pl.r(np.arctan2(z - s.m[1], y - s.m[0])) for _, y, z in q]); i = np.argmax(k >= 0) if (k >= 0).any() else 96; b = q[min(i, 96)] - [.002 if s.m[0] > 0 else .005, 0, 0]
        x, _ = s.p.lire(b[1], b[2]); x = min(p0[0], b[0]) if np.isnan(x) else x; c = np.array((min(b[0] - (.010 if s.m[0] > 0 else .022), x - .006), b[1], b[2])); ab = np.arctan2(b[2] - s.m[1], b[1] - s.m[0]); rf = s.pl.f.r(ab) - (.004 if s.m[0] < 0 and .7 < ab < 1.2 else .010) if s.pl else re; rf = min(rf, .431 if ab < .75 else .446) if s.m[0] > 0 and .4 < ab < .85 else rf; return l, b, c, np.array((min(np.interp(ab, (.60, 1., 2.1, 2.5), (XB, .812, .812, XB)) if s.m[0] < 0 else XB, c[0] - .01), s.m[0] + rf*np.cos(ab), s.m[1] + rf*np.sin(ab)))
    def maille(s, ts, nf=None, fond=(), porte=False, cadre=False):                                                          # nf(y, z) : normale du pied quand ce n'est pas la tole
        e = 1e-4; P, M, C = [], [], []; t0, t1 = ts[0], ts[-1]
        for q in ts:
            W, V = float(s.W(q)), float(s.V(q)); d_ = .2*(1 - W) if s.D is None else float(s.D(q)); l_ = np.hypot(s.by(q) + s.m[0] - s.y(q), s.bz(q) + s.m[1] - s.z(q)); c_ = s.coupe(q) if porte or cadre else 0
            L = list(np.linspace(0, 1, 6)*max(c_ - .002/l_, 2e-3)) if porte else ([0, V/2] + [V + (W - V)*(1 - d_)*k for k in U + [1]] if s.v and not cadre else [(c_ + (.002/l_ if cadre else 0))*(1 - k) + k*W*(1 - d_) for k in (np.linspace(0, 1, 4) if cadre else U + [1])]) + [V + (W - V)*(1 + d_), 1, 1.5, 2]; dur = set(); R = []
            for i, u in enumerate(L):
                p = s.pt(q, u); a, b = max(q - e, t0), min(q + e, t1); no = []
                for c_ in (-1, 1): m_ = u + (c_*1.5*e if i in dur else 0); m_ = min(max(m_, e), 3 - e); N = np.cross(s.pt(b, m_) - s.pt(a, m_), s.pt(q, m_ + e/2) - s.pt(q, m_ - e/2)); no.append(N/max(np.linalg.norm(N), 1e-15))
                R.append((p, no))
            sg = np.sign(R[-1 if porte else -4][1][0][0]) or 1; R = [(p, no[0]*sg, no[1]*sg) for p, no in R]; y, z = R[0][0][1:]; retour = lambda p, sy: (p - [.016, 0, 0], np.array((0., -sy, .35)), np.array((0., -sy, .35)))
            if cadre: a_ = retour(R[0][0], 1); R = [a_, (R[0][0], R[0][1], a_[1])] + R[1:] + [(p, None, None) for p in s.creux(q)]; C.append(R); continue
            n0 = (nf or (lambda y, z: s.p.lire(y, z)[1]))(y, z); R[0] = (R[0][0], n0, n0)
            if porte: a_ = retour(R[-1][0], -1); R = R[:-1] + [(R[-1][0], a_[1], R[-1][2]), a_]; C.append(R); continue
            R += [(p, None, None) for p in s.creux(q)]; C.append(R)
        for i in range(len(ts) - 1):
            for j in range(len(C[0]) - 1): 
                c4 = (C[i][j], C[i+1][j], C[i+1][j+1], C[i][j+1])
                if C[i][j+1][1] is None:                                                 # dessous : normale tournee vers la roue
                    g = [c[0] for c in c4]; n_ = np.cross(g[2] - g[0], g[3] - g[1]); l_ = np.linalg.norm(n_); n_ = n_/l_ if l_ > 1e-9 else np.array((0, 0, -1.)); w = np.r_[0, s.m] - np.mean(g, 0); w[0] = 0; n_ *= np.sign(n_ @ w) or 1; q = [(p_, n_) for p_ in g]
                else: q = [(c4[0][0], c4[0][2]), (c4[1][0], c4[1][2]), (c4[2][0], c4[2][1]), (c4[3][0], c4[3][1])]
                P += [[q[k][0] for k in o] for o in ((0, 1, 2), (0, 2, 3))]; M += [[q[k][1] for k in o] for o in ((0, 1, 2), (0, 2, 3))]
        for i, sz in fond:                                                               # bout ferme par une petite face plane (dessous des montants)
            B = [c[0] for c in (C[i][:-1] if porte else C[i][:len(C[0]) - 2])]; H = [np.r_[min(B[0][0], .86) - .012, p[1:]] for p in B]; n_ = np.array((0, 0, float(sz)))
            for k in range(len(B) - 1): P += [[B[k], B[k+1], H[k+1]], [B[k], H[k+1], H[k]]]; M += [[n_]*3]*2
        nq = 2*(len(ts) - 1)*(len(C[0]) - 1); P, M = np.array(P), np.array(M); nj = len(C[0]) - 1; no = np.repeat(np.tile(np.arange(nj) >= (99 if porte else nj - 3), len(ts) - 1), 2); no = np.r_[no, np.ones(len(P) - nq, bool)]; ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 2e-7; P, M, no = P[ok], M[ok], no[ok]; f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])*M.sum(1)).sum(1) < 0; P[f], M[f] = P[f][:, ::-1], M[f][:, ::-1]; i = np.where(no)[0]; K = np.round(P[i]*1e4).astype(int); m0 = M[i].copy()
        for a, k in np.ndindex(len(i), 3):                                               # dessous lisse : moyenne des faces voisines a moins de 40 degres
            v = (K == K[a, k]).all(2) & ((m0*m0[a, k]).sum(2) > .77); n_ = m0[v].sum(0); M[i[a], k] = n_/np.linalg.norm(n_)
        return P, M, no
U = [0, .25, .50, .75]                                                                 # rangs du pan incline
# --- bouclier arriere a nous : peau de la Vivace S jusqu'a ZH, puis notre dessin ; les colonnes du coin sont partagees avec l'elargisseur
ZH, YC = .56, 1.93; RANGS = [(.56, 0), (.50, .003), (.43, .006), (.415, .004), (.34, -.004), (.285, -.012), (.245, -.022)]   # (z, sortie)
class Bouclier:
    def __init__(s, G, n=14):
        import ext_pieces as E
        A, _ = E.attributs(G, 'vivace_bumper_wide_R'); O = np.array((0, 1.30)); th = np.radians(np.linspace(0, 60, 121)); r, nn = [], []
        for h in th: d = np.array((np.sin(h), np.cos(h), 0)); p, m = E.rayon(A[:, :, :3], np.r_[O, ZH] + d*2, -d, A[:, :, 3:6]); r.append(np.nan if p is None else np.hypot(*(p[:2] - O))); nn.append(d if p is None else m)
        r = np.array(r); k = ~np.isnan(r); r = np.interp(th, th[k], r[k]); c = O + np.stack((np.sin(th), np.cos(th)), 1)*r[:, None]; i = np.where(c[:, 1] > YC)[0][-1]; w = (c[i, 1] - YC)/(c[i, 1] - c[i+1, 1]); hc = th[i] + w*(th[1] - th[0]); q = np.linspace(0, hc, n); C = np.stack([np.interp(q, th, c[:, a]) for a in (0, 1)], 1); N0 = np.stack([np.interp(q, th, np.array(nn)[:, a]) for a in range(3)], 1); s.N0 = N0/np.linalg.norm(N0, axis=1)[:, None]
        g = np.gradient(C, axis=0); g[0] = (1, 0); s.no = np.stack((-g[:, 1], g[:, 0]), 1)/np.linalg.norm(g, axis=1)[:, None]; s.C, s.q = C, q
    def souder(s, A):                                                                    # le bord coupe de la tole rejoint exactement notre 1re rangee (position et reflet)
        V = A.reshape(-1, A.shape[2]).copy(); O = np.array((0, 1.30)); m = 0
        for i in np.where((abs(V[:, 2] - ZH) < 1e-5) & (V[:, 1] > 1.80))[0]:
            sx = -1 if V[i, 0] < 0 else 1; v = V[i, :2]*[sx, 1] - O; h = np.arctan2(*v); k = min(np.searchsorted(s.q, h, 'right') - 1, len(s.q) - 2)
            if h > s.q[-1] + .002: continue
            a, b = s.C[k] - O, s.C[k+1] - O; u = v/np.hypot(*v); w = (a[0]*u[1] - a[1]*u[0])/((a[0] - b[0])*u[1] - (a[1] - b[1])*u[0]); p = a + (b - a)*w
            if abs(np.hypot(*p) - np.hypot(*v)) > .006: continue
            m = max(m, abs(np.hypot(*p) - np.hypot(*v))); n = s.N0[k]*(1 - w) + s.N0[k+1]*w; V[i, :2] = (p + O)*[sx, 1]; V[i, 3:6] = n/np.linalg.norm(n)*[sx, 1, 1]
        print('  soudure tole / bouclier : ecart rattrape %.1f mm au plus' % (m*1000)); return V.reshape(A.shape)
    def rang(s, z, d): return np.c_[s.C + s.no*d, np.full(len(s.C), z)]
    def grille(s, R): g = np.array([s.rang(z, d) for z, d in R]); return np.concatenate((g[:, :0:-1]*[-1, 1, 1], g), 1)
    def normales(s):                                                                     # de la moitie gauche, rang par rang ; la 1re est celle de la tole
        g = np.array([s.rang(z, d) for z, d in RANGS]); a = np.gradient(g, axis=1); a[:, 0] = (1, 0, 0); n = np.cross(a, np.gradient(g, axis=0)); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign((n[..., :2]*s.no).sum(-1))[..., None]; n[0] = s.N0; return n
    def coin(s): return np.array([s.rang(z, d)[-1] for z, d in RANGS])
def miroir(P, N): return (P*[-1, 1, 1])[:, ::-1], (N*[-1, 1, 1])[:, ::-1]
# lignes tendues : segments droits et coins serres, cales sur la place du pneu. Coupe : creux tangent a la tole, arete nette, levre plane de 34 mm
def trace(moy, V, S, face):                                                                    # V : (bord y, z, coin ; pied y, z, coin) ; sommet k a t = k, son coin occupe k +- .25 ; S : retrait de la face par sommet
    V = np.array(V, float); q = np.linspace(0, 1, 13); h = np.where(V[:, 2] + V[:, 5] > 0, .25, .002)          # sommet sans coin : pas de colonnes empilees
    def suite(P, d):
        o = [P[0]]; v = lambda a, b: (b - a)/max(np.linalg.norm(b - a), 1e-9)
        for k in range(1, len(P) - 1):
            a, b = P[k] + v(P[k], P[k-1])*max(d[k], 1e-4), P[k] + v(P[k], P[k+1])*max(d[k], 1e-4); o += list((1 - q)[:, None]**2*a + 2*(q*(1 - q))[:, None]*P[k] + q[:, None]**2*b)
        return np.array(o + [P[-1]])
    t = np.r_[0, np.concatenate([k + (q - .5)*2*h[k] for k in range(1, len(V) - 1)]), len(V) - 1]; E, F = suite(V[:, :2], V[:, 2]), suite(V[:, 3:5], V[:, 5]); l = np.hypot(*(E - F).T); s = np.interp(t, range(len(V)), S)
    return dict(moy=moy, T=np.c_[t, F], B=np.c_[t, E - moy], W=np.c_[t, np.clip(1 - np.interp(t, range(len(V)), face)/l, .3, .95)], F=np.c_[t, s], h=h)
def colonnes(D, t0, t1, pas=.075, coin=.084):                                             # colonnes : tous les 75 mm sur les droites, 7 par coin
    o = [t0]; T = D['T']; h = D['h']; n = int(T[-1, 0])
    for a, b, c in sorted([(k + h[k], k + 1 - h[k+1], 0) for k in range(1, n - 1)] + [(0, 1 - h[1], 0), (n - 1 + h[n-1], n, 0)] + [(k - h[k], k + h[k], 1) for k in range(1, n)]):
        a, b = max(a, t0), min(b, t1)
        if b - a < 1e-6: continue
        p = [np.array([np.interp(x, T[:, 0], T[:, i]) for i in (1, 2)]) for x in (a, b)]; m = max(1, int(np.ceil((b - a)/coin - .01))) if c else max(1, int(np.ceil(np.hypot(*(p[1] - p[0]))/pas))); o += list(np.linspace(a, b, m + 1)[1:])
    return np.array(o)
# avant : ronde cote pare-chocs, angle droit cote porte ; arriere : part du milieu de la porte et monte vers la roue
AV = trace((-1.342, .32), [(-.938, .232, 0, -.847, .232, 0), (-.938, .762, .034, -.847, .860, .012), (-1.532, .764, .155, -1.560, .842, .160), (-1.752, .530, .155, -1.800, .585, .150), (-1.752, .232, 0, -1.875, .232, 0)], (.026, .010, .010, .010, .020), (.034, .054, .054, .034, .034))
AR = trace((1.338, .32), [(.930, .232, 0, .400, .232, 0), (.931, .306, 0, .430, .306, 0), (.935, .545, .134, .620, .560, .100), (1.135, .738, .134, .980, .835, .160), (1.420, .736, .100, 1.420, .850, .100), (1.638, .704, 0, 1.800, .840, 0)], (.026, .014, .010, .010, .010, .032), (.034, .034, .034, .070, .078, .040)); PO = np.array([(1.30, .7905), (1.42, .7935), (1.810, .811), (1.842, .60), (1.850, .30)])   # PO : arete vive (y, z), droite jusqu'a la pointe puis vers le bas (Fiesta Rally2)
def fraction(P, E):                                                                      # ou la colonne pied -> bord croise l'arete vive
    o = []
    for a, b in zip(PO[:-1], PO[1:]):
        M = np.array([E - P, a - b]).T
        if abs(np.linalg.det(M)) > 1e-9: v, w = np.linalg.solve(M, a - P); o += [v] if -1e-3 <= w <= 1.001 and 0 < v < 1 else []
    return min(o)
k_ = AR['T'][:, 0] < 3.7501; T_, B_ = AR['T'], AR['B'] + (0, 1.338, .32); i_ = np.where(k_)[0][-1]; PO[1] = T_[i_, 1:] + (B_[i_, 1:] - T_[i_, 1:])*AR['W'][i_, 1]; PO[0] = PO[1] - (.1, 0); print('arete : depart', PO[1].round(4))
AR['W'] = np.r_[AR['W'][k_], [(q, fraction(*[np.array([np.interp(q, L_[:, 0], L_[:, k]) for k in (1, 2)]) for L_ in (T_, B_)])) for q in np.linspace(3.75, 5, 21)[1:]]]
AR['M'] = [(0, 0, 1.), (3.5, 0, 1.), (3.9, 1, 1.), (5, 1, 1.)]; AR['D'] = [(0, .10), (5, .10)]
# ligne de porte arriere a nous : la porte est recoupee ici, 5 cm avant l'ouverture ; de ce cote-ci du trait, tout est fixe sur la caisse
COUPE = np.array([(.852, .300), (.860, .400), (.870, .490), (.890, .575), (.930, .645), (.990, .708), (1.060, .758), (1.130, .798), (1.206, .8428), (1.45, .8428), (1.45, .300)])
def dans(P, y, z):                                                                       # point dans un polygone convexe
    e = np.roll(P, -1, 0) - P; s = np.sign((e[:, 0]*np.roll(e, -1, 0)[:, 1] - e[:, 1]*np.roll(e, -1, 0)[:, 0]).sum()); y, z = np.asarray(y)[..., None], np.asarray(z)[..., None]; return (s*(e[:, 0]*(z - P[:, 1]) - e[:, 1]*(y - P[:, 0])) >= 0).all(-1)
JOINT, BAS, PORTE = 2.5, 1., 3.50                                                        # aile / pare-chocs avant ; bas de caisse / porte ; porte / aile arriere
JT = 1.05                                                                                # joint aile / pare-chocs arriere : 4 mm, du bas du feu au coin du passage de roue (Skoda, Fiesta, Yaris). Au-dessus : aile ; en dessous : pare-chocs
def tranche(P):                                                                          # points de la tranche du pare-chocs arriere, tournee vers la roue ; et x de l'arete a cet endroit
    B = json.load(open(os.path.join(I, '..', '3D', 'ext_bord_ar.json'))); y, z = P[..., 1] - 1.338, P[..., 2] - .32; a = np.arctan2(z, y); return (np.hypot(y, z) < np.interp(a, B['angle'], B['rayon']) - .0012) & (abs(P[..., 0]) > .55) & (P[..., 1] > 1.55), np.interp(a, B['angle'], B['x'])
def face_noire(P):                                                                       # face arriere de la plaque, entre l'arete vive et le pied : noire dans la livree (le pilote d'essai, 28/12, comme la Fiesta)
    y, z = P[..., 1], P[..., 2]; pied = np.interp(z, (.43, .56, .635, .710, .778), (1.936, 1.930, 1.918, 1.895, 1.862)); return ((y > np.interp(z, PO[::-1, 1][:3], PO[::-1, 0][:3]) + .0015) | (abs(P[..., 0]) < .935) & (y > 1.72) & (z < .50) | (y > 1.60) & (z < .494)) & (y < pied - .001) & (z < .806) & (z > .432 - (1.935 - y)*.139) & (abs(P[..., 0]) > .74)
def flanc(G, bo):                                                                        # derriere la roue : plaque plate rapportee, face arriere franche, bas a z .42 ; pare-chocs d'origine intact derriere et dessous
    c = bo.coin(); pied = [(0, 1.800, .840), (1, 1.860, .7815), (JT, 1.862, .778), (2, 1.895, .710), (3, 1.918, .635)] + [(4 + i, *p[1:]) for i, p in enumerate(c[:3])]; tb = np.array((0, .5, 1, JT, 2, 3, 4, 5, 6)); B = np.array([(.300, .384), (.311, .375), (.322, .366), (.3232, .3642), (.350, .300), (.367, .235), (.382, .165), (.391, .120), (.396, .082)]); by, bz = B.T; p_ = np.array(pied); W = [fraction(np.array([np.interp(q, p_[:, 0], p_[:, k]) for k in (1, 2)]), B[i] + (1.338, .32)) for i, q in enumerate(tb)]
    class P:
        ps = Peau(G, ['vivace_quarterpanels_cut', 'vivace_bumper_wide_R'])
        def lire(s, y, z): return (np.interp(-z, -c[:, 2], c[:, 0]), None) if z < ZH + 1e-6 else s.ps.lire(y, z)
        def x(s, y, z): return s.lire(y, z)[0]
    return Elargisseur(P(), (1.338, .32), pied, [(q, w) for q, w in zip(tb, W)], [(0, .032), (6, .036)], B=[(q, by[i], bz[i]) for i, q in enumerate(tb)], place=Place('ar'), M=[(0, 1, 1.), (6, 1, 1.)], D=[(0, .10), (6, .10)]), tb
GALBE = PchipInterpolator((1.60, 1.66, 1.70, 1.74, 1.78, 1.82, 1.86, 1.90, 1.93, 1.96), (.922, .904, .890, .875, .857, .836, .812, .784, .762, .735))   # galbe d'origine du coin, releve sur la S (z .60 a .72)
def socle(bo):                                                                           # bas du pare-chocs sous la plaque : galbe d'origine jusqu'a la roue, sans elargissement
    R = [(.46, .005)] + RANGS[2:]; g = []
    for z, d in R: p = bo.rang(z, d)[-1]; y = np.linspace(p[1], 1.738, 6); x = p[0] + GALBE(y) - GALBE(p[1]); x[-1] -= .004; g.append(np.r_[np.stack((x, y, np.full(6, z)), 1), [(x[-1] - .030, 1.735, z)]])
    g = np.array(g); a = np.gradient(g[:, :6], axis=1); n = np.cross(a, np.gradient(g[:, :6], axis=0)); n /= np.linalg.norm(n, axis=2)[..., None]; n *= np.sign(n[..., :1]); nc = bo.normales()[:, -1]; n[:, 0] = nc[[1, 2, 3, 4, 5, 6]]; P, N, no = [], [], []
    for i in range(len(g) - 1):
        for j in range(6):
            q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]
            for o in ((0, 1, 2), (0, 2, 3)): P.append([g[q[k]] for k in o]); N.append([n[q[k]] if j < 5 else (0, -1., 0) for k in o]); no.append(j == 5)
    P, N, no = np.array(P), np.array(N, float), np.array(no); f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])*N.sum(1)).sum(1) < 0; P[f], N[f] = P[f][:, ::-1], N[f][:, ::-1]; return P, N, no
if __name__ == '__main__':
    G = pickle.load(open(DAE, 'rb')); D = {}; tot = 0; bo = Bouclier(G)
    a = Elargisseur(Peau(G, ['vivace_bumper_wide_F', 'vivace_bumper_skirt_a_F', 'vivace_fender_cut_FL', 'vivace_door_FL', 'vivace_sideskirt_wide_a_L']), **AV, place=Place('av')); r = Elargisseur(Peau(G, ['vivace_quarterpanels_cut', 'vivace_door_RL', 'vivace_bumper_wide_R', 'vivace_sideskirt_wide_a_L']), **AR, place=Place('ar')); fl, tf = flanc(G, bo); nc = bo.normales()[:, -1]
    fl.enf = lambda z: .0000*np.clip((z - .575)/.03, 0, 1)*np.clip((.825 - z)/.03, 0, 1)
    def nf(y, z): return nc[np.argmin([abs(z - q[0]) for q in RANGS])] if z < ZH + 1e-4 else fl.p.ps.lire(y, z)[1]
    def bas_porte():                                                                     # trou de levage arriere perce dans le bas de l'elargisseur
        import json, ext_pieces as E; P, N, no = r.maille(colonnes(AR, 0, BAS), fond=[(0, -1), (-1, 1)]); L = json.load(open(I + '/../3D/points_levage.json')); m = next(p for p in L['points'] if p['name'] == 'rear_left')['mouth']; a = np.linspace(0, 2*np.pi, 11)[:-1]; o = []
        for w in (False, True):
            if (no == w).any(): B = np.concatenate((P[no == w], N[no == w], np.zeros((int((no == w).sum()), 3, 2))), 2); B = E.decoupe(B, np.c_[m[1] + .0125*np.cos(a), m[2] + .0125*np.sin(a)], [1, 2]); o.append((B, np.full(len(B), w)))
        B = np.concatenate([q[0] for q in o]); return B[:, :, :3], B[:, :, 3:6], np.concatenate([q[1] for q in o])
    def ecran():                                                                         # fond du passage arriere : tole noire entre le pneu et le bouclier
        g = np.array([[(x, y, z) for x in (.530, .675, .818)] for y, z in ((1.640, .800), (1.705, .770), (1.738, .700), (1.744, .480), (1.744, .262))]); q = [[g[i, j], g[i, j+1], g[i+1, j+1], g[i+1, j]] for i in range(4) for j in range(2)]; q.append([(.530, 1.600, .262), (.530, 1.744, .262), (.530, 1.744, .600), (.530, 1.600, .600)]); P = np.array([[c[k] for k in o] for c in q for o in ((0, 1, 2), (0, 2, 3))] + [[(.833, 1.716, .505), (.841, 1.720, .650), (.866, 1.656, .642)], [(.832, 1.711, .505), (.866, 1.655, .642), (.788, 1.655, .642)]]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); f = np.where(abs(n[:, 0]) > .9*np.linalg.norm(n, axis=1), n[:, 0] < 0, n[:, 1] > 0); P[f] = P[f][:, ::-1]; n[f] *= -1; n /= np.linalg.norm(n, axis=1)[:, None]; return P, np.repeat(n[:, None], 3, 1), np.ones(len(P), bool)
    def arriere(): a_, b_ = r.maille(colonnes(AR, PORTE, 5)), fl.maille(tf[tf <= 1], nf, fond=[(-1, -1)]); return [np.concatenate(q) for q in zip(a_, b_)]
    for n, (P, N, no) in (('aile', a.maille(np.unique(np.r_[colonnes(AV, 0, JOINT - .007), .06, .175]), fond=[(0, -1)])), ('parechocs', a.maille(colonnes(AV, JOINT + .007, 4), fond=[(-1, -1)])), ('bas_porte', bas_porte()), ('porte', r.maille(colonnes(AR, BAS + .01, PORTE - .02), fond=[(0, -1)], porte=True)), ('cadre', r.maille(colonnes(AR, BAS, PORTE), cadre=True)), ('arriere', arriere()), ('flanc', [np.concatenate(q) for q in zip(fl.maille(tf[tf >= JT], nf, fond=[(0, 1), (-1, -1)]), socle(bo))]), ('ecran', ecran())):
        print(n, len(P), 'triangles, x max %.0f mm' % (P[..., 0].max()*1000)); tot += 2*len(P)
        if n == 'aile': w = np.exp(-((P[no] - (.794, -1.008, .657))**2).sum(2)/(2*.016**2)); P[no] += w[..., None]*.007*np.array((.80, -.20, -.56))    # le plancher du jeu traversait la doublure de 1 a 3 mm
        for mat, w in (('peinture', ~no), ('noir', no)):
            if not w.any(): continue
            for c, (p, m) in (('L', (P[w], N[w])), ('R', miroir(P[w], N[w]))): D['%s_%s|%s|p' % (n, c, mat)], D['%s_%s|%s|n' % (n, c, mat)] = p.astype(np.float32), m.astype(np.float32)
    q_ = np.linspace(JT, 6, 80); e_ = np.array([fl.pt(q, 1.) for q in q_]); d_ = e_[:, 1:] - (1.338, .32); o_ = np.argsort(np.arctan2(d_[:, 1], d_[:, 0])); json.dump({'angle': np.arctan2(d_[:, 1], d_[:, 0])[o_].round(5).tolist(), 'rayon': np.hypot(*d_.T)[o_].round(5).tolist(), 'x': e_[o_, 0].round(5).tolist()}, open(os.path.join(I, '..', '3D', 'ext_bord_ar.json'), 'w'))   # arete du pare-chocs derriere la roue, pour la livree
    print('total', tot, 'triangles (jeu : 4074)'); np.savez(os.path.join(I, '..', '3D', 'ext_elargisseur.npz'), **D)
