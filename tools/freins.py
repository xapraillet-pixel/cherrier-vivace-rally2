# Nos freins : disque ventile flottant, bol en etoile avec moyeu, etrier monobloc 4 pistons.   python Outils/freins.py   -> 3D/frein_355.npz (temoin), 3D/frein_300.npz
# Repere de roue gauche, en mm : x + = exterieur, axe = x, etrier du cote y negatif ; dans l'etrier s = z (vers le haut), h = -y (vers l'exterieur du disque).
# Cotes : 355x32 et 300x30 (Skoda pour les diametres ; epaisseur dans la plage 300x29 a 355x33 de l'etrier Alcon Rally2). Plaquette 16 mm. Fixation du disque sur 237,5 mm (disque de Fiesta R5). SUPPOSE : bol, nombre d'attaches, bossages de l'etrier.
# Budget par roue, moyeu compris : 1 100 triangles en 355, 900 en 300.
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); PX, MARGE = 1024, 3; uni = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
G355 = dict(nom='355', R=177.5, ri=121.5, ep=32., cx=8.5, n=36, lug=10, rl=121., rv=104., rb=79., budget=1100, face=56., fin=1, vis=112.5,
    corps=((0, 181), (50, 180), (86, 166), (118, 144), (124, 127), (103, 104), (57, 112), (0, 119)), boss=(34, 147, 25.5, 126.5, 171.5), bouts=((62, 173, 180, 190, 0), (86, 161, 172, 183, 0), (110, 146, 157, 166, 1.5), (128, 130, 139, 147, 8)), pont=(27, 180.4, 190), patte=(64, 84, 118), patin=(50, 124, 185), plaque=(187, 189), purge=(112, 122), durit=((-108, 121), (-122, 119), (-136, 112)))
# 300 : meme etrier plus court et plus bas, pour tenir dans la jante terre de 15 pouces (fut interieur r 178) ; memes matieres, meme planche que le 355
G300 = dict(nom='300', R=150., ri=97., ep=30., cx=8.5, n=28, lug=8, rl=96.5, rv=82., rb=71., budget=900, face=54., fin=0, vis=89.5,
    corps=((0, 153.5), (46, 152), (74, 140), (100, 121), (106, 105), (90, 83), (50, 87), (0, 94)), boss=(31, 119.5, 23.5, 100.5, 141.5), bouts=((54, 146, 152, 160, 0), (74, 136.5, 144, 152.5, 0), (94, 123.5, 132, 141, 1.5), (110, 109, 116, 125.5, 8)), pont=(25, 153, 162), patte=(55, 66, 95), patin=(44, 99, 157), plaque=(159.3, 161), purge=(94, 101), durit=((-92, 100), (-104, 99), (-117, 92)))
POIDS = {'piste': 1.0, 'bol': .92, 'chant': .8, 'gorge': .55, 'mur': .7, 'corps': .95, 'bosse': 1.75, 'bosse2': .5, 'tcorps': .8, 'tbosse': .8, 'bout': 1.15, 'boutc': .8, 'dedans': .35, 'pont': 1., 'plaque': .9, 'patin': .7, 'vis': 1.4, 'durit': 1.2, 'patte': .6, 'palier': .35, 'dosbol': .35, 'nez': 1.}
class Piece:
    def __init__(s): s.L = []
    def tri(s, p, k, u, o, n=None, g=0, chef=1):
        p, u, ix = np.array(p, float), np.array(u, float), np.arange(3); f = np.cross(p[1] - p[0], p[2] - p[0])
        if np.linalg.norm(f) < .02: return
        if n is not None and f @ np.array(n, float).reshape(-1, 3).sum(0) < 0: p, u, ix = p[::-1], u[::-1], ix[::-1]; n = np.array(n, float).reshape(-1, 3)[::-1]
        s.L.append([p, None if n is None else np.broadcast_to(np.array(n, float).reshape(-1, 3), (3, 3)), k, u, o, g, chef, ix])
    def quad(s, p, k, u, o, n=None, g=0, chef=1):
        n = [None]*4 if n is None else list(np.broadcast_to(np.array(n, float).reshape(-1, 3), (4, 3)))
        for t in ((0, 1, 2), (0, 2, 3)): s.tri([p[i] for i in t], k, [u[i] for i in t], o, None if n[0] is None else [n[i] for i in t], g, chef)
    def fin(s, angle=38.):
        """normales des pieces de l'etrier : lissees dans un meme groupe g, sous l'angle donne ; faces deja orientees vers le dehors"""
        P = np.array([q[0] for q in s.L]); F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N = np.zeros_like(P); C = {k: np.cos(np.radians({'bout': 64.}.get(k, angle))) for k in {q[2] for q in s.L}}; D = {}
        for i, q in enumerate(s.L):
            for j in range(3): D.setdefault((q[5], q[4], *np.round(P[i, j], 1)), []).append(i)
        f = uni(F)
        for i, q in enumerate(s.L): N[i] = q[1] if q[1] is not None else [sum(F[k] for k in D[(q[5], q[4], *np.round(P[i, j], 1))] if f[k] @ f[i] > C[q[2]]) for j in range(3)]
        return P, uni(N), np.array([q[2] for q in s.L]), np.array([q[3] for q in s.L]), np.array([q[4] for q in s.L]), np.array([q[6] for q in s.L], bool)
cyl = lambda x, r, t: np.array((x, r*np.cos(t), r*np.sin(t)))                                # t = 0 vers l'arriere, l'etrier est a t = pi
def rond(A, x, r, n, k, o, sx, ur=None, ux=None):                                                              # couronnes et cylindres, quart par quart (la planche ne porte qu'un quart, un douzieme pour les chants)
    """x, r = (debut, fin) ; sx = normale (axiale, radiale)"""
    for i in range(n):
        a, b = 2*np.pi*i/n, 2*np.pi*(i + 1)/n; z = {36: 12, 28: 28, 20: 5, 16: 8, 10: 5, 8: 8}.get(n, 1) if abs(sx[0]) < .5 else 4; et = {28: 28/36, 16: .8 if z == 8 else 1, 8: .8}.get(n, 1) if abs(sx[0]) < .5 else 1; rr_ = ur or r; xx_ = ux or x; q = int((i + .5)*z/n); d = q*2*np.pi/z; p = [cyl(x[0], r[0], a), cyl(x[1], r[1], a), cyl(x[1], r[1], b), cyl(x[0], r[0], b)]; m = [np.array((sx[0], sx[1]*np.cos(t), sx[1]*np.sin(t))) for t in (a, a, b, b)]
        u = [(rr*np.cos(t - d), rr*np.sin(t - d)) for rr, t in ((rr_[0], a), (rr_[1], a), (rr_[1], b), (rr_[0], b))] if abs(sx[0]) > .5 else [((t - d)*et*max(rr_), xx) for xx, t in ((xx_[0], a), (xx_[1], a), (xx_[1], b), (xx_[0], b))]
        A.quad(p, k, u, o, m, chef=q == 0)
def disque(A, c):
    g = G355; ua, ub, hp = g['cx'] + g['ep']/2, g['cx'] - g['ep']/2, (g['R'], g['ri'])
    R, ri, xa, xb, n = c['R'], c['ri'], c['cx'] + c['ep']/2, c['cx'] - c['ep']/2, c['n']
    rond(A, (xa, xa), (R, ri), n, 'piste', 'disque', (1, 0), hp); m = len(A.L); rond(A, (xb, xb), (R, ri), n, 'piste', 'disque', (-1, 0), hp); rond(A, (xa, xb), (R, R), n, 'chant', 'disque', (0, 1), (g['R'],)*2, (ua, ub)); rond(A, (xa, xb), (ri, ri), n, 'gorge', 'disque', (0, -1), (g['ri'],)*2, (ua, ub))
    for q in A.L[m:m + 2*n]: q[6] = 0
def bol(A, c, xf=14., xd=6., xm=43.4):
    """etoile fixee au disque, bol usine, face d'appui de la roue, nez de moyeu, goujons, palier"""
    N, rl, rv, rb = c['lug'], c['rl'], c['rv'], c['rb']; g5 = G355; ec = 10/N; al = 7.02*ec; O = []; hr = lambda q: float(np.interp(q, (0, 32.2, rb - 1, rb, rv, c['vis'], rl), (0, 32.2, g5['rb'] - 1, g5['rb'], g5['rv'], g5['vis'], g5['rl'])))
    for i in range(N):                                                                       # attache, puis feston a fond plat
        t = 2*np.pi*(i + .5)/N; w = np.pi/N; q = i//2; d = q*4*np.pi/N; e, z = np.radians(al), np.radians(12.6*ec); v = [(rv, t - z), (rl, t - e), (rl, t + e), (rv, t + z), (rv, t + 2*w - z), (rb, t + 2*w), (rb, t + w), (rb, t)]; O += v[:4]; f = [cyl(xf, *a) for a in v]; u = [(hr(r)*np.cos((a - d)/ec), hr(r)*np.sin((a - d)/ec)) for r, a in v]
        for k in ((0, 1, 7), (1, 2, 7), (2, 3, 7), (3, 6, 7), (3, 4, 6), (4, 5, 6)): A.tri([f[j] for j in k], 'bol', [u[j] for j in k], 'bol', (1, 0, 0), chef=q == 0)
        for a, b in zip(v[:4], v[1:5]):
            pa, pb = cyl(xf, *a), cyl(xf, *b); g = uni(np.cross(pb - pa, (1., 0, 0))); g = g*np.sign(g @ ((pa + pb)/2 - cyl(xf, 90, t))); l = np.linalg.norm(pb - pa); A.quad([pa, pb, pb - (xf - xd, 0, 0), pa - (xf - xd, 0, 0)], 'patte', [(-10, -10), (l - 10, -10), (l - 10, -2), (-10, -2)], 'bol', g)
    P = [cyl(xd, *a) for a in O]; L = [(0, 4*i, 4*i + 4) for i in range(1, N - 1)] + [z for i in range(N) for z in ((4*i, 4*i + 1, 4*i + 2), (4*i, 4*i + 2, 4*i + 3), (4*i, 4*i + 3, (4*i + 4) % (4*N)))]
    for z in L: A.tri([P[i] for i in z], 'dosbol', [P[i][1:]*(g5['rl']/rl) for i in z], 'bol', (-1, 0, 0))
    rond(A, (xf, xm), (rb, rb - 1), 2*N, 'mur', 'bol', (.03, 1), (g5['rb'], g5['rb'] - 1)); m = 2*N; j = N; ex = [cyl(xm, rb - 1, 2*np.pi*i/m) for i in range(m)]; it = [cyl(xm, 32.2, 2*np.pi*i/j) for i in range(j)]
    for i in range(j):                                                                       # appui de la roue
        a, b = it[i], it[(i + 1) % j]; e = [ex[(2*i + z) % m] for z in range(3)]; q = i//2; d = q*4*np.pi/N; g = lambda p, mi=2*np.pi*(i + .5)/j: (lambda R_, a_: (hr(R_)*np.cos(a_), hr(R_)*np.sin(a_)))(np.hypot(p[1], p[2]), (mi - d + (np.arctan2(p[2], p[1]) - mi + np.pi) % (2*np.pi) - np.pi)/ec)
        for t in ((a, e[0], e[1]), (a, e[1], b), (b, e[1], e[2])): A.tri(t, 'bol', [g(p) for p in t], 'bol', (1, 0, 0), chef=q == 0)
    rond(A, (xm, 56.), (32.2, 31.4), j, 'nez', 'bol', (.05, 1)); ca = [cyl(56., 31.4, 2*np.pi*i/j) for i in range(j)]; [A.tri([ca[0], ca[i], ca[i + 1]], 'nez', [(p[1]*(.95 if N == 8 else 1) + 90, p[2]*(.95 if N == 8 else 1) + 32) for p in (ca[0], ca[i], ca[i + 1])], 'bol', (1, 0, 0)) for i in range(1, j - 1)]
    for i in range(5):
        t = 2*np.pi*i/5; o = np.array((0, 57.15*np.sin(t), 57.15*np.cos(t))); q = [o + (0, 6*np.cos(a), 6*np.sin(a)) for a in np.arange(4)*np.pi/1.5]
        for a, b in zip(q[:-1], q[1:]): A.quad([a + (xm, 0, 0), b + (xm, 0, 0), b + (62, 0, 0), a + (62, 0, 0)], 'vis', [(0, 0), (5, 0), (5, 18), (0, 18)], 'bol', [a - o, b - o, b - o, a - o], chef=i == 0)
        A.quad([a + (62, 0, 0) for a in (q[0], q[1], q[2], q[2])], 'vis', [(0, 20), (5, 20), (5, 25), (5, 25)], 'bol', (1, 0, 0), chef=i == 0)
    if c['fin']: rond(A, (xd, -24.), (46, 46), 6, 'palier', 'bol', (0, 1))
def etrier(A, c, tri_=None):
    cx, dh, xf = c['cx'], 0., c['face']; memo = [] if tri_ is None else None; rejeu = iter(tri_ or ()); T = lambda x, s, h: np.array((x, -h, s)); o = 'etrier'; S = [0]; xi = lambda x: 2*cx - x
    def gr(): S[0] += 1; return S[0]
    def pousse(Q, xa, xb, bv, k, kt, dedans=None, chef=1, miroir=0):
        """contour (s, h) pousse de xa a xb, bord casse de bv ; la face est a xb"""
        Q = np.array(Q, float); n = len(Q); e = np.roll(Q, -1, 0) - Q; m = uni(np.stack((e[:, 1], -e[:, 0]), 1)); m *= np.sign((m*(Q + e/2 - Q.mean(0))).sum(1).sum()); w = uni(m + np.roll(m, 1, 0)); w = w/np.maximum((w*m).sum(1), .5)[:, None]; g = gr(); X = xi if miroir else (lambda x: x); sg = -1 if miroir else 1; F = Q - w*bv; lg = np.r_[0, np.cumsum(np.linalg.norm(e, axis=1))]; lg = np.minimum(lg, lg[-1] - lg); doux = (m*np.roll(m, 1, 0)).sum(1) > .55; nv = lambda z, i: T(0, *(uni(m[z] + m[z-1]) if doux[z] else m[i]))
        aire = lambda V: V if sum(V[i-1][0]*V[i][1] - V[i][0]*V[i-1][1] for i in range(len(V))) > 0 else V[::-1]
        sys.path.insert(0, I); from jantes import decoupe as dec_
        def decoupe(q):                                                                      # meme decoupe pour les deux tailles : celle du 355
            if memo is None: return next(rejeu)
            memo.append(dec_(q)); return memo[-1]
        for a, b, d in decoupe(F): A.tri([T(X(xb), *F[z]) for z in (a, b, d)], k, [F[z] for z in (a, b, d)], o, (sg, 0, 0), g, chef)
        if dedans is not None:
            for a, b, d in decoupe(Q): A.tri([T(X(xa), *Q[z]) for z in (a, b, d)], dedans, [Q[z] for z in (a, b, d)], o, (-sg, 0, 0), g, chef)
        for i in range(n):
            j = (i + 1) % n; v = T(0, *m[i]); xm_ = xb - bv
            for p, u, kk in (([T(X(xa), *Q[i]), T(X(xa), *Q[j]), T(X(xm_), *Q[j]), T(X(xm_), *Q[i])], [(lg[i], xa), (lg[j if j else n], xa), (lg[j if j else n], xm_), (lg[i], xm_)], kt), ([T(X(xm_), *Q[i]), T(X(xm_), *Q[j]), T(X(xb), *F[j]), T(X(xb), *F[i])], [Q[i], Q[j], F[j], F[i]], k)):
                if bv or kk == kt:
                    a = len(A.L); vi, vj = nv(i, i), nv(j, i); fa = T(sg, 0, 0); A.quad(p, kk, u, o, [vi, vj, vj, vi] if kk == kt else [vi, vj, fa, fa], g, chef and (kk == k or Q[i][0] + Q[j][0] >= 0))
    def vers(q, v):
        if np.cross(q[0][1] - q[0][0], q[0][2] - q[0][0]) @ np.asarray(v, float) < 0: q[0], q[3], q[7] = q[0][::-1], q[3][::-1], q[7][::-1]
    def bloc(x, s, h, k, faces, chef=1):                                                     # pave droit, seulement les faces utiles
        g = gr(); E = {'x': x, 's': s, 'h': h}
        for f in faces:
            a, sg = f[0], 1 if f[1] == '+' else -1; b, d = [q for q in 'shx' if q != a][:2]; v = {a: E[a][sg > 0]}; p, u = [], []
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)): w = dict(v, **{b: E[b][i], d: E[d][j]}); p.append(T(w['x'], w['s'], w['h'])); q = w['s'] - np.mean(s); y = w['h'] - h[0]; u.append({'h': (q, w['x']), 's': (np.ptp(s)/2 + 2 + min(y, 20), w['x']), 'x': (q, x[1] + 2 + y)}[a])
            dn = T(*[(sg if q == a else 0) for q in ('x', 's', 'h')]); A.quad(p, k, u, o, dn, g, chef)
    demi = lambda D: [(s, h) for s, h in D] + [(-s, h) for s, h in list(D)[::-1] if s]
    corps = demi(c['corps']); bs, bh, br, b0, b1 = c['boss']; rond_ = lambda a: demi([(0, b0)] + [(bs + br*np.cos(t), bh + br*np.sin(t)) for t in np.radians(a)] + [(0, b1)]); gros = (-90, -55, -18, 18, 55, 90); boss = rond_((-90, -64, -38, -13, 13, 38, 64, 90) if c['fin'] else gros); boss2 = rond_(gros); xa = cx + c['ep']/2 + 2
    pousse(corps, xa, 43., 4., 'corps', 'tcorps', 'dedans'); pousse(corps, xa, 40., 0., 'corps', 'tcorps', 'dedans', 0, 1); pousse(boss, 42.5, xf, 1.8, 'bosse', 'tbosse')
    if c['fin']: pousse(boss2, 39.5, 51., 0., 'bosse2', 'tbosse', None, 1, 1)
    for sg in (1, -1):                                                                       # bouts tailles qui passent par-dessus le disque
        g = gr(); st = [(s, [(-34 + d, hb), (-35 + d, hm), (-16 + d, ht), (24 - d, ht), (45.5 - d, hm), (44.5 - d, hb)]) for s, hb, hm, ht, d in c['bouts']]; st = [(s, [(x, h + dh) for x, h in q]) for s, q in st]; ax = np.array([np.mean([T(x, s*sg, h) for x, h in q], 0) for s, q in st]); l0 = 0
        for (s0, q0), (s1, q1), c0, c1 in zip(st[:-1], st[1:], ax[:-1], ax[1:]):
            lo = np.linalg.norm(c1 - c0); p0 = np.r_[0, np.cumsum([np.hypot(q0[(i + 1) % 6][0] - q0[i][0], q0[(i + 1) % 6][1] - q0[i][1]) for i in range(6)])]; p1 = np.r_[0, np.cumsum([np.hypot(q1[(i + 1) % 6][0] - q1[i][0], q1[(i + 1) % 6][1] - q1[i][1]) for i in range(6)])]; m0, m1 = p0[2:4].mean(), p1[2:4].mean()
            for i in range(6):
                j = (i + 1) % 6; p = [T(q0[i][0], s0*sg, q0[i][1]), T(q0[j][0], s0*sg, q0[j][1]), T(q1[j][0], s1*sg, q1[j][1]), T(q1[i][0], s1*sg, q1[i][1])]; n = len(A.L)
                A.quad(p, 'bout' if i < 5 else 'dedans', [(p0[i] - m0, l0), (p0[i+1] - m0, l0), (p1[i+1] - m1, l0 + lo), (p1[i] - m1, l0 + lo)] if i < 5 else [(q0[i][0]*.8, s0), (q0[j][0]*.8, s0), (q1[j][0]*.8, s1), (q1[i][0]*.8, s1)], o, None, g, sg > 0); [vers(z, z[0].mean(0) - (c0 + c1)/2) for z in A.L[n:]]
            l0 += lo
        for (s, q), v in ((st[0], -sg), (st[-1], sg)): [A.tri([T(q[0][0], s*sg, q[0][1]), T(q[i][0], s*sg, q[i][1]), T(q[i+1][0], s*sg, q[i+1][1])], 'boutc', [(q[0][0], q[0][1] - dh + (50 if v == sg else 0)), (q[i][0], q[i][1] - dh + (50 if v == sg else 0)), (q[i+1][0], q[i+1][1] - dh + (50 if v == sg else 0))], o, T(0, v, 0), g, sg > 0) for i in range(1, 5)]
        bloc((-27.5, 38.5), (sg*c['pont'][0] - 5.5, sg*c['pont'][0] + 5.5), c['pont'][1:], 'pont', ('h+', 's+', 's-', 'x+', 'x-') + (('h-',) if c['fin'] else ()), sg > 0)
        bloc((-33, -19), (sg*c['patte'][0] - 9, sg*c['patte'][0] + 9), c['patte'][1:], 'patte', ('x-', 'x+', 's+', 's-'), sg > 0)
        p0 = cx + sg*(c['ep']/2 + .2), cx + sg*(c['ep']/2 + 15); bloc(sorted(p0), (-c['patin'][0], c['patin'][0]), c['patin'][1:], 'patin', ('h+', 's+', 's-'), sg > 0)
        x, s, h = (33 if sg > 0 else -23), *c['purge']; g = gr()                         # purgeurs, en haut
        for s0, s1, r, n in ((s, s + 9, 5.6, 6), (s + 9, s + 20, 2.6, 4)):
            e = [(r*np.cos(t), r*np.sin(t)) for t in np.arange(n)*2*np.pi/n]; f = [T(x + a, s0, h + b) for a, b in e]; b_ = [T(x + a, s1, h + b) for a, b in e]
            for i in range(n): j = (i + 1) % n; w = [T(e[z][0], 0, e[z][1]) for z in (i, j)]; w = w if n == 4 else [w[0] + w[1]]*2; A.quad([f[i], f[j], b_[j], b_[i]], 'vis', [(30 + i*6, s0 - s), (36 + i*6, s0 - s), (36 + i*6, s1 - s), (30 + i*6, s1 - s)], o, [w[0], w[1], w[1], w[0]], g, sg > 0)
            [A.tri([b_[0], b_[i], b_[i + 1]], 'vis', [(80 + e[z][0], 8 + e[z][1] + (0 if n == 6 else 10)) for z in (0, i, i + 1)], o, T(0, 1, 0), g, sg > 0) for i in range(1, n - 1)]
    bloc((-19, 31), (-19, 19), c['plaque'], 'plaque', ('h+', 's+', 's-', 'x+', 'x-'))
    g = gr(); q = [T(x_, *w) for x_, w in zip((-23, -25, -40), c['durit'])]; n = 5; B = []                                     # raccord et depart de durite, en bas cote interieur
    for i, p in enumerate(q): d = uni(q[min(i + 1, 2)] - q[max(i - 1, 0)]); a = uni(np.cross(d, (0, 1., 0))); b = np.cross(d, a); B.append([p + (6.2 if i < 1 else 5.4)*(a*np.cos(t) + b*np.sin(t)) for t in np.arange(n)*2*np.pi/n])
    for i in range(2):
        for j in range(n): k = (j + 1) % n; A.quad([B[i][j], B[i][k], B[i+1][k], B[i+1][j]], 'durit', [(j*7, i*20), (j*7 + 7, i*20), (j*7 + 7, i*20 + 20), (j*7, i*20 + 20)], o, [B[i][j] - q[i], B[i][k] - q[i], B[i+1][k] - q[i+1], B[i+1][j] - q[i+1]], g)
    [A.tri([B[2][0], B[2][i], B[2][i+1]], 'durit', [(0, 40), (5, 40), (5, 44)], o, q[2] - q[1], g) for i in range(1, n - 1)]
    return memo
def range_(L, e):                                                                            # rangement des ilots dans la planche, en lignes d'horizon
    sky, pos = [(0, 0, PX)], {}
    for k, (t, d) in sorted(L.items(), key=lambda q: -max(q[1][0])*q[1][1]):
        w, h = (int(np.ceil(x*d*e)) + 2*MARGE for x in t); best = None
        for rot, (a, b) in enumerate(((w, h), (h, w))):
            for j in range(len(sky)):
                x = sky[j][0]; y, i, r = 0, j, a
                if x + a > PX: break
                while r > 0 and i < len(sky): y = max(y, sky[i][1]); r -= sky[i][2]; i += 1
                if y + b <= PX and (best is None or (y + b, x) < best[0]): best = ((y + b, x), x, y, a, b, rot)
        if best is None: return None
        _, x, y, a, b, rot = best; pos[k] = (x, y, rot, d*e); N = [(x, y + b, a)]
        for sx, sy, sl in sky:
            if sx + sl <= x or sx >= x + a: N.append((sx, sy, sl)); continue
            if sx < x: N.append((sx, sy, x - sx))
            if sx + sl > x + a: N.append((x + a, sy, sx + sl - x - a))
        sky = sorted(N)
    return pos
def fait(c):
    A = Piece(); disque(A, c); bol(A, c)
    if c['nom'] == '355': etrier(A, c); return A.fin()
    ref = Piece(); tr = etrier(ref, dict(G355, fin=c['fin'])); n = len(A.L); etrier(A, c, tr); assert len(A.L) - n == len(ref.L), (len(A.L) - n, len(ref.L))      # UV de l'etrier : celles du 355, sommet par sommet
    for q, w in zip(A.L[n:], ref.L): assert q[2] == w[2]; z = np.empty((3, 2)); z[w[7]] = w[3]; q[3] = z[q[7]]
    return A.fin()
def planche(K, U):
    """place chaque ilot ; renvoie les UV et la carte : ilot -> origine mm, taille mm, coin px, tourne, px par mm"""
    B = {k: (U[K == k].reshape(-1, 2).min(0), U[K == k].reshape(-1, 2).max(0)) for k in np.unique(K)}; L = {k: (b - a, POIDS[k]) for k, (a, b) in B.items()}; lo, hi, pos = .3, 9., None
    for _ in range(18):
        m = (lo + hi)/2; p = range_(L, m)
        if p: lo, pos = m, p
        else: hi = m
    carte = {k: (B[k][0], B[k][1] - B[k][0], *pos[k]) for k in pos}; return place_uv(K, U, carte), carte
def place_uv(K, U, carte):
    V = np.zeros_like(U)
    for k, (a, t, x, y, rot, d) in carte.items(): m = K == k; u = (U[m] - a)*d; u = np.stack((t[1]*d - u[..., 1], u[..., 0]), -1) if rot else u; V[m] = u + (x + MARGE, y + MARGE)
    return V
if __name__ == '__main__':
    for c in (G355, G300):
        P, N, K, U, O, C = fait(c)
        if c is G355: V, carte = planche(K, U)
        else: V = place_uv(K, U, carte); hors = {str(k): float(np.round(np.maximum(carte[k][0] - U[K == k], U[K == k] - carte[k][0] - carte[k][1]).max(), 1)) for k in np.unique(K)}; print('   depassement des ilots (mm)', {k: q for k, q in hors.items() if q > .5})
        assert np.isfinite(N).all(); n = {str(o): int((O == o).sum()) for o in np.unique(O)}
        print(c['nom'], len(P), 'triangles, budget', c['budget'], 'OK' if len(P) <= c['budget'] else 'DEPASSE', n, {str(k): int((K == k).sum()) for k in np.unique(K)}); print('   px/mm', {k: round(float(q[5]), 2) for k, q in carte.items()}); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); print('   normales contraires a la face :', int(((f*N.sum(1)).sum(1) <= 0).sum()), '; x %.0f a %.0f' % (P[O == 'etrier'][..., 0].min(), P[O == 'etrier'][..., 0].max()), '; rayon max etrier %.0f' % np.hypot(P[..., 1], P[..., 2])[O == 'etrier'].max())
        np.savez(I + '/../3D/frein_%s.npz' % c['nom'], p=P/1000, n=N, u=np.stack((V[..., 0]/PX, 1 - V[..., 1]/PX), -1), k=K, o=O, chef=C, mm=U)
