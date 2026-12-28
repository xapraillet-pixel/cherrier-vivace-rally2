# Les deux jantes, dessin a nous : terre 15x7 presque pleine (12 trous arrondis, cache-moyeu) et asphalte 18x8 (10 branches fines, moyeu creuse, ecrous visibles).
#   python Outils/jantes.py   -> 3D/jante_terre.npz et 3D/jante_asphalte.npz (p en m, n, u, z)      Budget : 2 168 triangles chacune, tout compris
# x + = exterieur, axe de roue = x, cotes reelles en mm. Appui du moyeu a x = 44 (mesure sur brake_hub_5l), etrier jusqu'a x = 45 en terre et 50 en asphalte.
import os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); BUDGET = 2168; PX = 2048; C0 = 700.; APPUI = 44.5
TERRE = dict(nom='terre', N=12, D=3.28, rmax=211.5, r0=86., r1=184., sub=(2, 2), axe=(118, 150), bev=2.6, bevbas=8.0, depouille=1.5,
    xf=((86, 99.0), (130, 101.6), (184, 103.0)), xb=((78, 73), (181, 73)), dos=(79., 181.),
    trou=((0, 113), (3.9, 113.9), (7.2, 117.8), (9.1, 126), (10.1, 143), (10.4, 162), (9.3, 172), (6.2, 177.6), (0, 179)),
    bord=((103.0, 184), (106.6, 202), (106.4, 208), (103.0, 211.5)), fut=((74, 179.2), (-62, 178), (-101, 203.5), (-97.5, 217)), nf=22, valve=(88, 174))
ASPHALTE = dict(nom='asphalte', N=10, D=2.80, rmax=246.5, r0=78., r1=223., sub=(2, 3), axe=(104, 160), bev=2.2, bevbas=4.0, depouille=1.5,
    xf=((78, 87), (100, 90), (160, 98), (223, 107.6)), xb=((72, 62), (100, 66), (160, 73), (205, 77), (221, 77)), dos=(73., 221.),
    trou=((0, 86), (5.6, 87.2), (9.3, 91.5), (10.9, 101), (14.1, 152), (15.6, 200), (14.5, 212), (10.6, 217.8), (0, 218.5)),
    bord=((107.6, 223), (112.8, 239), (113.0, 243), (110.0, 246.5)), fut=((78, 219), (-78, 217), (-104, 238), (-110, 246)), nf=30, valve=(92, 214))
def cyl(x, r, t): return np.array((x, r*np.sin(t), r*np.cos(t)))
def contour(c):
    """trou complet en (u, v) autour de son axe, dans le sens des aiguilles, avec la normale vers le vide"""
    d = np.array([(r*np.sin(np.radians(a)), r*np.cos(np.radians(a))) for a, r in c['trou']]); q = np.concatenate((d, (d*(-1, 1))[-2:0:-1])); e = np.roll(q, -1, 0) - q; e /= np.linalg.norm(e, axis=1)[:, None]
    m = np.stack((-e[:, 1], e[:, 0]), 1); m = m + np.roll(m, 1, 0); m /= np.linalg.norm(m, axis=1)[:, None]; m *= np.sign(((np.array((0, q[:, 1].mean())) - q)*m).sum(1).sum()); return q, m
def niveaux(c):
    q, m = contour(c); bas = np.clip(-(-m[:, 1]), 0, 1)**2; b = c['bev'] + (c['bevbas'] - c['bev'])*bas; return q - m*b[:, None], q, q + m*c['depouille'], m, b       # bord de face, haut de paroi, bas de paroi
def decoupe(P):
    """triangles d'un polygone simple : on coupe toujours l'oreille la mieux proportionnee"""
    ix = list(range(len(P))); T = []; ar = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]); s = np.sign(sum(P[i][0]*P[(i+1) % len(P)][1] - P[(i+1) % len(P)][0]*P[i][1] for i in range(len(P))))
    while len(ix) > 3:
        best = None
        for k in range(len(ix)):
            i, j, l = ix[k-1], ix[k], ix[(k+1) % len(ix)]; a, b, c = P[i], P[j], P[l]; S = ar(a, b, c)*s
            if S <= 1e-6 or any(min(ar(a, b, P[o])*s, ar(b, c, P[o])*s, ar(c, a, P[o])*s) > -1e-9 for o in ix if o not in (i, j, l)): continue
            L = sorted((np.hypot(*(a-b)), np.hypot(*(b-c)), np.hypot(*(c-a)))); f = S/L[2]**2 - .002*L[2]/50
            if best is None or f > best[0]: best = (f, k, (i, j, l))
        T.append(best[2]); ix.pop(best[1])
    return T + [tuple(ix)]
class Jante:
    def __init__(s, c): s.c, s.P, s.Q, s.Z, s.U = c, [], [], [], []
    def tri(s, p, n, z, u=None):
        p, n = np.array(p, float), np.array(n, float); g = np.cross(p[1] - p[0], p[2] - p[0]); u = np.zeros((3, 2)) if u is None else np.array(u, float)
        if np.linalg.norm(g) < .05: return
        if g @ n.sum(0) < 0: p, n, u = p[::-1], n[::-1], u[::-1]
        s.P.append(p); s.Q.append(n/np.linalg.norm(n, axis=1)[:, None]); s.Z.append(z); s.U.append(u)
    def quad(s, p, n, z, u=None): u = np.zeros((4, 2)) if u is None else np.array(u, float); s.tri([p[0], p[1], p[2]], [n[0], n[1], n[2]], z, u[[0, 1, 2]]); s.tri([p[0], p[2], p[3]], [n[0], n[2], n[3]], z, u[[0, 2, 3]])
    def tour(s, prof, z, n, cote, a0=0., dur=40):
        """surface de revolution ; cote = (x, r) approximatif du cote vide pour le premier segment"""
        M = np.array(prof, float); e = np.diff(M, axis=0); m = np.stack((-e[:, 1], e[:, 0]), 1); m /= np.linalg.norm(m, axis=1)[:, None]; m *= np.sign(m[0] @ np.array(cote)); L = []
        for i in range(len(m)):
            g = [m[i], m[i]]
            if i and m[i] @ m[i-1] > np.cos(np.radians(dur)): g[0] = m[i] + m[i-1]
            if i < len(m) - 1 and m[i] @ m[i+1] > np.cos(np.radians(dur)): g[1] = m[i] + m[i+1]
            L.append(g)
        an = a0 + np.arange(n + 1)*2*np.pi/n
        for i, g in enumerate(L):
            (xa, ra), (xb, rb) = M[i], M[i+1]
            for a, b in zip(an[:-1], an[1:]):
                p = [cyl(xa, ra, a), cyl(xb, rb, a), cyl(xb, rb, b), cyl(xa, ra, b)]; q = [np.array((h[0], h[1]*np.sin(t), h[1]*np.cos(t))) for h, t in ((g[0], a), (g[1], a), (g[1], b), (g[0], b))]
                s.quad(p, q, z, [(a, xa), (a, xb), (b, xb), (b, xa)])
    def disque(s, x, r, n, sx, z): p = [cyl(x, r, 2*np.pi*k/n) for k in range(n)]; [s.tri((p[0], p[k], p[k+1]), [(sx, 0, 0)]*3, z) for k in range(1, n - 1)]
    def voile(s):
        """face, chanfreins arrondis, parois et dos, trou par trou"""
        c, N = s.c, s.c['N']; A = np.pi/N; F, H, B, m, b = niveaux(c); xf = lambda r: np.interp(r, *zip(*c['xf'])); xb = lambda r: np.interp(r, *zip(*c['xb'])); K = len(H); R = lambda q: np.hypot(q[:, 0], q[:, 1])
        pente = lambda r: (xf(r + 4) - xf(r - 4))/(min(r + 4, 1e9) - (r - 4)); h = len(c['trou']); lg = np.r_[0, np.cumsum(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1))]
        def demi(rint, rext, si, se, axe, O):                                          # demi-secteur : axe du trou a gauche, axe de la branche a droite
            return np.array([(rint*np.sin(t), rint*np.cos(t)) for t in np.linspace(0, A, si + 1)] + [(r*np.sin(A), r*np.cos(A)) for r in axe] + [(rext*np.sin(t), rext*np.cos(t)) for t in np.linspace(A, 0, se + 1)] + [tuple(q) for q in O[:h][::-1]])
        D1 = demi(c['r0'], c['r1'], *c['sub'], c['axe'], F); T1 = decoupe(D1); D2 = demi(*c['dos'], 1, 1, (), B); T2 = decoupe(D2)
        for k in range(N):
            t = 2*A*(k + .5); co, si = np.cos(t), np.sin(t); g = lambda q, x: np.array((x, q[0]*co + q[1]*si, -q[0]*si + q[1]*co)); gn = lambda v, x=0.: np.array((x, v[0]*co + v[1]*si, -v[0]*si + v[1]*co))
            def nf(q): r = np.hypot(*q); v = q/r; return gn(-v*pente(r), 1.)
            for sg in (1, -1):
                for a in T1: q = [D1[i]*(sg, 1) for i in a]; s.tri([g(p, xf(np.hypot(*p))) for p in q], [nf(p) for p in q], 'face')
                for a in T2: q = [D2[i]*(sg, 1) for i in a]; s.tri([g(p, xb(np.hypot(*p))) for p in q], [(-1, 0, 0)]*3, 'dos')
            pF = [g(q, xf(np.hypot(*q))) for q in F]; pH = [g(q, xf(np.hypot(*q)) - w) for q, w in zip(H, b)]; pB = [g(q, xb(np.hypot(*q))) for q in B]; nw = [gn(v) for v in m]; nF = [nf(q) for q in F]
            for i in range(K): j = (i + 1) % K; s.quad([pF[i], pF[j], pH[j], pH[i]], [nF[i], nF[j], nw[j], nw[i]], 'face'); s.quad([pH[i], pH[j], pB[j], pB[i]], [nw[i], nw[j], nw[j], nw[i]], 'mur', [(lg[i]/lg[-1], pH[i][0]), (lg[i+1]/lg[-1], pH[j][0]), (lg[i+1]/lg[-1], pB[j][0]), (lg[i]/lg[-1], pB[i][0])])
    def ecrous(s, r=57.15, x0=58.):
        for i in range(5):
            t = 2*np.pi*i/5; c = cyl(0, r, t); u, v = np.array((0, 1., 0)), np.array((0, 0, 1.)); f = lambda j, q, x: c + q*(u*np.sin(j*np.pi/3) + v*np.cos(j*np.pi/3)) + (x, 0, 0); d = lambda j, x=0.: u*np.sin(j*np.pi/3) + v*np.cos(j*np.pi/3) + (x, 0, 0)
            loc = lambda p, k: (1560 + (p - c)[1]*4.2*k, 1060 - (p - c)[2]*4.2*k)
            for j in range(6):
                q = [f(j, 14.5, x0), f(j, 11, x0 + 5), f(j + 1, 11, x0 + 5), f(j + 1, 14.5, x0)]; s.quad(q, [d(j, 1.), d(j, .6), d(j + 1, .6), d(j + 1, 1.)], 'ecrou', [loc(q[0], 2.5), loc(q[1], 2.3), loc(q[2], 2.3), loc(q[3], 2.5)])
                q = [f(j, 11, x0 + 5), f(j, 10.6, x0 + 19), f(j + 1, 10.6, x0 + 19), f(j + 1, 11, x0 + 5)]; s.quad(q, [d(j + .5)]*4, 'ecrou', [loc(q[0], 2.2), loc(q[1], 1.), loc(q[2], 1.), loc(q[3], 2.2)])
            for j in range(1, 5): q = [f(0, 10.6, x0 + 19), f(j, 10.6, x0 + 19), f(j + 1, 10.6, x0 + 19)]; s.tri(q, [(1, 0, 0)]*3, 'ecrou', [loc(p, 1.) for p in q])
    def valve(s):
        x, r = s.c['valve']; a = np.pi/s.c['N']; b0 = cyl(x, r, a); ax = np.array((.80, -.6*np.sin(a), -.6*np.cos(a))); e1 = np.array((0, np.cos(a), -np.sin(a))); e2 = np.cross(ax, e1); d = [e1*np.cos(j*np.pi/2) + e2*np.sin(j*np.pi/2) for j in range(5)]
        q = [[b0 + ax*l + w*v for v in d] for l, w in ((-6, 3.8), (17, 2.9))]
        for j in range(4): s.quad([q[0][j], q[0][j+1], q[1][j+1], q[1][j]], [d[j], d[j+1], d[j+1], d[j]], 'valve', [(1850 + 8*j, 1100), (1858 + 8*j, 1100), (1858 + 8*j, 1020), (1850 + 8*j, 1020)])
        s.quad(q[1][:4], [ax]*4, 'valve', [(1850, 1010), (1860, 1010), (1860, 1000), (1850, 1000)])
    def fait(s):
        c, N = s.c, s.c['N']; s.voile(); nr, n0 = 2*N*c['sub'][1], 2*N*c['sub'][0]; s.tour(c['bord'], 'face', nr, (1, 0)); s.tour(c['fut'], 'fut', c['nf'], (0, -1)); s.valve()
        if c['nom'] == 'terre':                                                          # cache-moyeu visse, un peu en retrait de la face
            s.tour(((99.0, 86), (92.5, 84.6)), 'face', n0, (0, -1)); s.tour(((92.2, 85.2), (99.6, 82.2), (101.8, 79.6)), 'cache', 36, (0, 1), dur=75); s.disque(101.8, 79.6, 36, 1, 'cache')
        else:                                                                            # moyeu creuse, ecrous visibles, alesage
            s.tour(((87, 78), (58, 71.5)), 'creux', n0, (0, -1)); s.tour(((58, 71.5), (58, 34.5)), 'face', n0, (1, 0)); s.tour(((57.9, 35.0), (43.5, 32.8)), 'creux', 20, (0, -1)); s.ecrous()
        s.tour(((c['xb'][0][1], c['dos'][0]), (APPUI, c['dos'][0] - 2.5)), 'dos', 24, (0, 1)); s.disque(APPUI, c['dos'][0] - 2.5, 20, -1, 'dos') if c['nom'] == 'terre' else s.tour(((APPUI, c['dos'][0] - 2.5), (APPUI, 33.5)), 'dos', 24, (-1, 0))
        P, Q, Z, U = np.array(s.P), np.array(s.Q), np.array(s.Z), np.array(s.U); D = c['D']; X, Y, W = P[..., 0], P[..., 1], P[..., 2]
        pl = (Z == 'face') | (Z == 'cache'); U[pl] = np.stack((C0 + Y*D, C0 - W*D), -1)[pl]; k = Z == 'dos'; e = 290/c['dos'][1]; U[k] = np.stack((1730 + Y*e, 310 - W*e), -1)[k]
        k = Z == 'mur'; U[k] = np.stack((1450 + U[k][..., 0]*560, 700 + (108 - U[k][..., 1])*3.6), -1); k = Z == 'fut'; U[k] = np.stack((20 + U[k][..., 0]/(2*np.pi)*1900, 1450 + (110 - U[k][..., 1])*1.3), -1)
        k = Z == 'creux'; U[k] = np.stack((20 + U[k][..., 0]/(2*np.pi)*1330, np.where(np.hypot(Y, W)[k] < 50, 1760 + (58 - U[k][..., 1])*3, 1840 + (88 - U[k][..., 1])*4)), -1); return P, Q, Z, np.stack((U[..., 0]/PX, 1 - U[..., 1]/PX), -1)
if __name__ == '__main__':
    for c in (TERRE, ASPHALTE):
        P, Q, Z, U = Jante(c).fait(); assert np.isfinite(P).all() and np.isfinite(Q).all(); print(c['nom'], len(P), 'triangles, budget', BUDGET, 'OK' if len(P) <= BUDGET else 'DEPASSE', {str(k): int((Z == k).sum()) for k in np.unique(Z)})
        np.savez(os.path.join(I, '..', '3D', 'jante_%s.npz' % c['nom']), p=P/1000, n=Q, u=U, z=Z, m=np.full(len(P), 'jante'))
