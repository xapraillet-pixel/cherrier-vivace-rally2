# Formes de l'habitacle (copie de baie_outils.py du 26/12/2026, pour ne pas dependre de la session moteur). Chaque forme fabrique DEUX versions : la legere (en jeu) et la detaillee (cuite en textures).
import numpy as np
A = lambda *a: np.array(a, float)
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
def unit(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-12)
def repere(d, haut=None):
    d = unit(d); u = np.cross(d, haut if haut is not None else (Z if abs(d[2]) < .9 else Y)); u = unit(u); return u, np.cross(d, u), d
def courbe(P, pas=.006):
    P = np.asarray(P, float); Q = np.vstack((2*P[0] - P[1], P, 2*P[-1] - P[-2])); out = []
    for i in range(1, len(Q) - 2):                                                       # Catmull-Rom centripete : pas de boucle ni de bosse
        a, b, c, d = Q[i-1:i+3]; t0 = 0; t1 = t0 + max(np.linalg.norm(b - a), 1e-6)**.5; t2 = t1 + max(np.linalg.norm(c - b), 1e-6)**.5; t3 = t2 + max(np.linalg.norm(d - c), 1e-6)**.5
        for t in np.linspace(t1, t2, max(3, int(np.linalg.norm(c - b)/pas)) + 1)[:-1]:
            A1 = (t1-t)/(t1-t0)*a + (t-t0)/(t1-t0)*b; A2 = (t2-t)/(t2-t1)*b + (t-t1)/(t2-t1)*c; A3 = (t3-t)/(t3-t2)*c + (t-t2)/(t3-t2)*d
            B1 = (t2-t)/(t2-t0)*A1 + (t-t0)/(t2-t0)*A2; B2 = (t3-t)/(t3-t1)*A2 + (t-t1)/(t3-t1)*A3; out.append((t2-t)/(t2-t1)*B1 + (t-t1)/(t2-t1)*B2)
    return np.array(out + [P[-1]])
def simplifie(C, tol):                                                                   # Douglas-Peucker : indices gardes
    k = {0, len(C) - 1}; pile = [(0, len(C) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        d = C[b] - C[a]; L = np.linalg.norm(d); Q = C[a+1:b] - C[a]; e = np.linalg.norm(Q - np.outer(np.clip(Q @ d/max(L*L, 1e-12), 0, 1), d), axis=1); i = int(e.argmax())
        if e[i] > tol: i += a + 1; k.add(i); pile += [(a, i), (i, b)]
    return sorted(k)
def oreilles(P):                                                                         # triangulation d'un polygone simple, sens direct
    I = list(range(len(P))); F = []; cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    while len(I) > 3:
        best = None
        for k in range(len(I)):
            a, b, c = I[k-1], I[k], I[(k+1) % len(I)]; s = cr(P[a], P[b], P[c])
            if s <= 1e-12: continue
            if any(cr(P[a], P[b], P[j]) >= -1e-12 and cr(P[b], P[c], P[j]) >= -1e-12 and cr(P[c], P[a], P[j]) >= -1e-12 for j in I if j not in (a, b, c)): continue
            q = s/max(np.linalg.norm(np.subtract(P[a], P[c])), 1e-9)
            if best is None or q > best[0]: best = (q, k, (a, b, c))
        if best is None: break
        F.append(best[2]); I.pop(best[1])
    return F + [tuple(I)] if len(I) == 3 else F
def arrondi(P, b, n=3, ferme=True):                                                      # coins d'un polygone ou profil remplaces par des petits arcs
    P = np.asarray(P, float); out = []
    for i in range(len(P)):
        if not ferme and i in (0, len(P) - 1): out.append(P[i]); continue
        a, c, d = P[i-1], P[i], P[(i+1) % len(P)]; u, v = a - c, d - c; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-9 or lv < 1e-9 or (u @ v)/(lu*lv) < -.985: out.append(c); continue
        k = min(b, lu*.45, lv*.45); p, q = c + u/lu*k, c + v/lv*k
        for t in np.linspace(0, 1, n): out.append((1-t)**2*p + 2*t*(1-t)*c + t*t*q)
    return np.array(out)

class Prim:                                                                              # une forme = une case separee pendant la cuisson
    def __init__(s, nom, dens): s.nom, s.dens = nom, dens; s.T, s.S, s.C, s.U, s.H, s.mats = [], [], [], [], [], []; s.sg = 0
    # --- version legere
    def carte(s, m): s.mats.append(m); return len(s.mats) - 1
    def tri(s, V, F, U, sg, c): V, F, U = np.asarray(V, float), np.asarray(F, int).reshape(-1, 3), np.asarray(U, float); s.T.append(V[F]); s.U.append(U[F]); s.S.append(np.full(len(F), sg)); s.C.append(np.full(len(F), c))
    def bande(s, m, G, ferme, sg):                                                       # anneaux -> rectangle de planche
        G = np.asarray(G, float); a, n = G.shape[:2]
        if ferme: G = np.concatenate((G, G[:, :1]), 1); n += 1
        cu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).max(0))]; cv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; c = s.carte(m)
        U = np.stack(np.meshgrid(cu, cv), -1).reshape(-1, 2); F = []
        for i in range(a - 1):
            for j in range(n - 1): p, q, r, t = i*n + j, i*n + j + 1, (i+1)*n + j + 1, (i+1)*n + j; F += [(p, q, r), (p, r, t)]
        s.tri(G.reshape(-1, 3), F, U, sg, c)
    def plan(s, m, V, F, sg, x, y): V = np.asarray(V, float); s.tri(V, F, np.stack((V @ x, V @ y), 1), sg, s.carte(m))
    # --- version detaillee
    def det(s, m, V, F): s.H.append((m, np.asarray(V, float).reshape(-1, 3), np.asarray(F, int).reshape(-1, 3)))
    def dnappe(s, m, G, ferme=True, bouts=False):
        G = np.asarray(G, float); a, n = G.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(n if ferme else n - 1), indexing='ij'); k = (j + 1) % n; p, q, r, t = i*n + j, i*n + k, (i+1)*n + k, (i+1)*n + j
        F = np.concatenate((np.stack((p, q, r), -1).reshape(-1, 3), np.stack((p, r, t), -1).reshape(-1, 3))); s.det(m, G, F)
        if bouts:
            for g, sens in ((G[0], -1), (G[-1], 1)): s.det(m, np.vstack((g, g.mean(0))), [((j+1) % n, j, n) if sens < 0 else (j, (j+1) % n, n) for j in range(n)])
        return s
    def dtour(s, m, o, d, prof, n=32, b=.0008, c=3):
        u, w, d = repere(d); a = np.arange(n)/n*2*np.pi; C = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); pr = arrondi(np.asarray(prof, float), b, c, False) if b else np.asarray(prof, float); pr = [x for i in range(len(pr) - 1) for x in ((pr[i], pr[i] + (pr[i+1] - pr[i])*.06, pr[i] + (pr[i+1] - pr[i])*.94) if b and np.hypot(*(pr[i+1] - pr[i])) > 4*b else (pr[i],))] + [pr[-1]]; return s.dnappe(m, [np.asarray(o, float) + d*z + C*max(r, 1e-5) for z, r in pr])
    def dprisme(s, m, o, x, y, poly, h, b=.001):
        x, y = unit(x), unit(y); z = np.cross(x, y); P = np.asarray(poly, float); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; N = np.column_stack((e[:, 1], -e[:, 0])); M = N + np.roll(N, 1, 0); M /= np.maximum((M*M).sum(1)/2, .3)[:, None]
        b = min(b, h/2.01); L = [(b*(1 - np.sin(t)), b*(1 - np.cos(t))) for t in np.linspace(0, np.pi/2, 4)]; G = [(P - M*i, k) for i, k in L[::1]] ; G = [(P - M*b*(1 - np.sin(t)), b*(1 - np.cos(t))) for t in np.linspace(0, np.pi/2, 4)]; G += [(q, h - k) for q, k in G[::-1]]
        W = lambda q, k: np.asarray(o, float) + np.outer(q[:, 0], x) + np.outer(q[:, 1], y) + z*k; s.dnappe(m, [W(q, k) for q, k in G]); F = oreilles(P); s.det(m, W(*G[-1]), F); s.det(m, W(*G[0]), [f[::-1] for f in F]); return s
    def dboite(s, m, c, t, x=X, y=Y, b=.0012): z = np.cross(unit(x), unit(y)); a, e = t[0]/2, t[1]/2; return s.dprisme(m, np.asarray(c, float) - z*t[2]/2, x, y, [(a, -e), (a, e), (-a, e), (-a, -e)], t[2], b)
    def dtube(s, m, P, r, n=12, pas=.004, lisse=True):
        C = courbe(P, pas) if lisse else np.asarray(P, float); return s.dnappe(m, anneaux(C, np.full(len(C), r), n)[0], bouts=True)
    def vis(s, o, d, r=.004, m='inox', h=None):                                          # vis a tete creuse et rondelle
        h = h or r*.9; s.dtour(m, np.asarray(o, float) - unit(d)*.0005, d, [(0, r*1.7), (r*.16, r*1.7), (r*.16, r*1.12), (h, r*1.0), (h, 0)], 20, r*.22, 3); s.dtour('noir', np.asarray(o, float) + unit(d)*(h - .0004), d, [(0, r*.55), (.0003, r*.55), (.0003, 0)], 6, 0); return s
    def ecrou(s, o, d, r=.005, m='inox'): s.dtour(m, np.asarray(o, float) - unit(d)*.0005, d, [(0, r*1.6), (r*.25, r*1.6), (r*.25, r*1.15), (r*.95, r*1.15), (r*.95, r*.62), (r*1.35, r*.55), (r*1.35, 0)], 6, 0); return s
    # sur un tube : bague entre deux fractions de longueur
    def bague(s, m, f, l, k=1.06, dr=0, onde=0):
        C, R = s.axe, s.ray; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; a = f*L[-1]; q = np.linspace(a - l/2, a + l/2, 7); P = np.stack([np.interp(q, L, C[:, i]) for i in range(3)], 1); r = np.interp(q, L, R)
        G, _ = anneaux(P, r*k + dr, 32); base, _ = anneaux(P, r*.97, 32); s.dnappe(m, np.concatenate((base[:1], G, base[-1:]))); return s
    def collier(s, f, l=.011, m='inox'):                                                 # collier a vis tangente
        s.bague(m, f, l, 1.0, .0013); C = s.axe; i = int(f*(len(C) - 1)); d = unit(C[min(i+1, len(C)-1)] - C[max(i-1, 0)]); u, w, _ = repere(d); up = w if w[2] > 0 else -w; up = unit(up - Y*.5); up = unit(up - d*(up @ d)); r = s.ray[i]; t = np.cross(d, up)
        s.dboite(m, C[i] + up*(r + .0022), (l*1.1, .014, .0036), d, t, .0008); s.dtour(m, C[i] + up*(r + .0032) + t*.006, t, [(0, .003), (.004, .003), (.004, 0)], 6, 0); return s

def anneaux(C, R, n, haut=None, plat=1., phase=0):
    T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]; u = repere(T[0], haut)[0]; a = np.arange(n)/n*2*np.pi + phase; G = []; Fr = []
    for p, t, r in zip(C, T, R): u = unit(u - t*(u @ t)); w = np.cross(t, u); G.append(p + r*(np.outer(np.cos(a), u) + plat*np.outer(np.sin(a), w))); Fr.append((u, w, t))
    return np.array(G), Fr

class Piece:
    def __init__(s, nom, dens=1.): s.nom, s.dens, s.L = nom, dens, []
    def _p(s, dens): p = Prim(s.nom, dens or s.dens); s.L.append(p); return p
    def tube(s, m, P, r, n=8, tol=None, bouts=(0, 0), dens=None, pas=.006, plat=1., haut=None, lisse=True):
        p = s._p(dens); C = courbe(P, pas) if lisse else np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; r = np.atleast_1d(r).astype(float); R = np.interp(L/L[-1], np.linspace(0, 1, len(r)), r)
        nh = max(3*n, 16); G, Fr = anneaux(C, R, nh, haut, plat); p.dnappe(m, G, bouts=True); K = simplifie(np.column_stack((C, R*1.5)), tol or max(.0010, .045*R.mean())); G2, _ = anneaux(C, R/np.cos(np.pi/n)**.5, n, haut, plat); g = G2[K]; p.exact = (g.reshape(-1, 3), (g - C[K][:, None]).reshape(-1, 3))
        p.bande(m, g, True, 0); p.axe, p.ray = C, R
        for e, i in ((0, 0), (1, -1)):
            if bouts[e]: u, w, t = Fr[i]; F = [(0, k, k+1) for k in range(1, n - 1)]; p.plan(m, G2[i], F if e else [f[::-1] for f in F], 1 + e, u, w if e else -w)
        return p
    def tour(s, m, o, d, prof, n=16, nh=None, b=.001, dens=None, det=None, phase=0):      # prof : [(avance, rayon)] ; det = profil detaille s'il differe
        p = s._p(dens); u, w, d = repere(d); o = np.asarray(o, float); a = np.arange(n)/n*2*np.pi + phase; C = np.outer(np.cos(a), u) + np.outer(np.sin(a), w); k = 1/np.cos(np.pi/n)**.5; p.dtour(m, o, d, det or prof, nh or max(3*n, 24), b)
        prof = [tuple(q) for q in prof]; S = [(prof[i], prof[i+1]) for i in range(len(prof) - 1)]; ang = [np.arctan2(q[1] - r[1], q[0] - r[0]) for r, q in S]; sg = 0; grp = []
        for i, (r, q) in enumerate(S):
            plan = abs(q[0] - r[0]) < .3*abs(q[1] - r[1])
            if i and abs(ang[i] - ang[i-1]) > .75: sg += 1
            if plan or not grp or grp[-1][0] or grp[-1][1] != sg: grp.append([plan, sg, [r, q]])
            else: grp[-1][2].append(q)
        for plan, g, Q in grp:
            R = [o + d*z + C*r*k for z, r in Q]
            if not plan:
                if Q[-1][1] < 1e-4 or Q[0][1] < 1e-4: Q = [(z, max(r, .0005)) for z, r in Q]; R = [o + d*z + C*r*k for z, r in Q]
                p.bande(m, R, True, g)
            else:
                sens = 1 if Q[1][1] < Q[0][1] else -1; y = w if sens > 0 else -w
                if min(Q[0][1], Q[1][1]) < 1e-4: V = R[0] if Q[1][1] < 1e-4 else R[1]; p.plan(m, V, [(0, i, i+1)[::sens] for i in range(1, n - 1)], g, u, y)
                else: V = np.vstack(R); F = [t for i in range(n) for t in ((i, (i+1) % n, n + (i+1) % n), (i, n + (i+1) % n, n + i))]; p.plan(m, V, F, g, u, y)
        p.o, p.d, p.u, p.w = o, d, u, w; return p
    def prisme(s, m, o, x, y, poly, h, b=.0015, bl=0, moins='b', lisse=.7, dens=None, sans=()):  # bl = chanfrein leger ; moins : b(as) h(aut) ; sans = cotes retires
        p = s._p(dens); x, y = unit(x), unit(y); z = np.cross(x, y); o = np.asarray(o, float); P = np.asarray(poly, float); ar = np.sum(P[:, 0]*np.roll(P[:, 1], -1) - P[:, 1]*np.roll(P[:, 0], -1))
        if ar < 0: P = P[::-1]
        p.dprisme(m, o, x, y, P, h, max(b, bl*1.15)); n = len(P); e = np.roll(P, -1, 0) - P; el = np.linalg.norm(e, axis=1); e /= np.maximum(el, 1e-9)[:, None]; N = np.column_stack((e[:, 1], -e[:, 0])); M = N + np.roll(N, 1, 0); M /= np.maximum((M*M).sum(1)/2, .3)[:, None]
        W = lambda q, k: o + np.outer(q[:, 0], x) + np.outer(q[:, 1], y) + z*k; F = oreilles(P); H = h - bl; sg = 1; g = []; fin = 'h' in moins
        for i in range(n):                                                               # cotes, regroupes quand l'angle est doux
            if i in sans: g = []; continue
            if g and np.arccos(np.clip(e[i] @ e[i-1], -1, 1)) < lisse and len(g) < 40: g[-1].append(i)
            else: g.append([i])
            if len(g) and g[-1] == [i]: p._g = getattr(p, '_g', []) + [g[-1]]
        cot = getattr(p, '_g', []); coude = np.arccos(np.clip(e[0] @ e[-1], -1, 1)) < lisse and 0 not in sans and n - 1 not in sans
        for q in cot:
            J = q + [(q[-1] + 1) % n]; ferme = len(q) == n and coude; c = P[q] if ferme else P[J]; p.bande(m, [W(c, 0), W(c, H)], ferme, 0 if bl or lisse > 3 else sg); sg += 1
        if coude and len(cot) > 1 and not bl: p.S[0] = np.full_like(p.S[0], p.S[len(cot) - 1][0])
        if not fin:
            if bl: I = P - M*bl; V = np.vstack((W(P, H), W(I, h))); F2 = [t for i in range(n) if i not in sans for t in ((i, (i+1) % n, n + (i+1) % n), (i, n + (i+1) % n, n + i))] + [tuple(n + k for k in f) for f in oreilles(I)]; p.plan(m, V, F2, 0, x, y)
            else: p.plan(m, W(P, h), F, 90, x, y)
        if 'b' not in moins: p.plan(m, W(P, 0), [f[::-1] for f in F], 91, x, -y)
        p.o, p.x, p.y, p.z, p.h = o, x, y, z, h; return p
    def boite(s, m, c, t, b=.0015, x=X, y=Y, bl=0, moins='b', coin=0, nc=2, dens=None, sans=()):
        z = np.cross(unit(x), unit(y)); a, d = t[0]/2, t[1]/2
        if coin: P = [(sx*(a - coin) + coin*np.cos(q), sy*(d - coin) + coin*np.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0 + 90, nc + 1))]
        else: P = [(a, -d), (a, d), (-a, d), (-a, -d)]                                   # cotes : 0 +x, 1 +y, 2 -x, 3 -y
        return s.prisme(m, np.asarray(c, float) - z*t[2]/2, x, y, P, t[2], b, bl, moins, .85 if coin else .7, dens, sans)
    def nappe(s, m, G, li, lj, ferme=True, bouts=(0, 0), dens=None, vers=None):       # G fin (detaille) ; li, lj = lignes gardees en jeu ; sens : automatique si ferme, sinon tourne vers la direction donnee
        p = s._p(dens); G = np.asarray(G, float); n = np.cross(G[:-1, 1:] - G[:-1, :-1], G[1:, :-1] - G[:-1, :-1]); lj = list(lj)
        if ferme: signe = np.sum(n*(G[:-1, :-1] - G[:-1].mean(1, keepdims=True)))
        else: assert vers is not None; signe = np.sum(n @ np.asarray(vers, float))
        if signe < 0: G = G[:, ::-1]; lj = [G.shape[1] - 1 - j for j in lj][::-1]
        p.dnappe(m, G, ferme, any(bouts)); g = G[np.ix_(li, lj)]; p.bande(m, g, ferme, 0)
        GF = np.concatenate((G[:, -1:], G, G[:, :1]), 1) if ferme else G; tu = np.gradient(GF, axis=1); tv = np.gradient(G, axis=0); tu = tu[:, 1:-1] if ferme else tu; nn = np.cross(tu, tv)[np.ix_(li, lj)]; p.exact = (g.reshape(-1, 3), nn.reshape(-1, 3))       # normales exactes, prises sur la forme detaillee
        for e, i in ((0, 0), (1, -1)):
            if bouts[e]:
                q = g[i]; c = q.mean(0); nr = sum((np.cross(q[k] - c, q[(k+1) % len(q)] - c) for k in range(len(q))), A(0, 0, 0)); nr = unit(nr)*(1 if e else -1); u, w, _ = repere(nr); P2 = np.stack((q @ u, q @ w), 1); I = list(range(len(q))); ar = np.sum(P2[:, 0]*np.roll(P2[:, 1], -1) - P2[:, 1]*np.roll(P2[:, 0], -1)); I = I if ar > 0 else I[::-1]
                p.plan(m, q[I], oreilles(P2[I]), 1 + e, u, w)
        p.G = G; return p
    def ailettes(s, R, y0, y1, nx, nz, dens=1.):                                         # faisceau : un carreau repete, avant et arriere
        x0, x1, z0, z1 = R
        for y, sx in ((y0, 1), (y1, -1)):
            for i in range(nx):
                for j in range(nz):
                    p = s._p(dens); a, b = x0 + (x1 - x0)*i/nx, x0 + (x1 - x0)*(i+1)/nx; a, b = (a, b)[::sx]; c, d = z0 + (z1 - z0)*j/nz, z0 + (z1 - z0)*(j+1)/nz; V = np.array([(a, y, c), (b, y, c), (b, y, d), (a, y, d)]); p.tri(V, [(0, 1, 2), (0, 2, 3)], [(0, 0), (.16, 0), (.16, .144), (0, .144)], 0, p.carte('ailettes')); p.det('ailettes', V, [(0, 1, 2), (0, 2, 3)]); p.part = 'ailettes'
    def finir(s):                                                                        # -> tableaux non indexes : positions, normales, cartes
        for p in s.L:
            if not p.T: p.t = None; continue
            T, S, C, U = np.concatenate(p.T), np.concatenate(p.S), np.concatenate(p.C), np.concatenate(p.U); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(n, axis=1) > 2e-10; T, S, C, U, n = T[ok], S[ok], C[ok], U[ok], n[ok]
            du, dv = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; sens = np.sign(du[:, 0]*dv[:, 1] - du[:, 1]*dv[:, 0])
            for c in np.unique(C):
                if np.median(sens[C == c]) < 0: U[C == c, :, 0] *= -1                    # jamais de carte en miroir
            uu = n/np.linalg.norm(n, axis=1)[:, None]; w = np.stack([np.arccos(np.clip(np.einsum('ij,ij->i', *(lambda a, b: (a/np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None], b/np.maximum(np.linalg.norm(b, axis=1), 1e-12)[:, None]))(T[:, (k+1) % 3] - T[:, k], T[:, (k+2) % 3] - T[:, k])), -1, 1)) for k in range(3)], 1)
            cle = np.column_stack((np.round(T.reshape(-1, 3)*1e5), np.repeat(S, 3))).astype(np.int64); _, inv = np.unique(cle, axis=0, return_inverse=True); inv = inv.ravel(); N = np.zeros((inv.max() + 1, 3)); np.add.at(N, inv, (n[:, None]*w[:, :, None]).reshape(-1, 3)); N = N[inv]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
            N = N.reshape(-1, 3, 3)
            if hasattr(p, 'exact'):
                P, E = p.exact; ln = np.linalg.norm(E, axis=1); P, E = P[ln > 1e-12], E[ln > 1e-12]/ln[ln > 1e-12][:, None]; k0 = np.nonzero(S == 0)[0]; Q = T[k0].reshape(-1, 3); i = np.array([((P - q)**2).sum(1).argmin() for q in Q]); M = E[i].reshape(-1, 3, 3); ok2 = np.einsum('ijk,ijk->ij', M, N[k0]) > .6; N[k0] = np.where(ok2[..., None], M, N[k0])
            p.t = (T, N, C, U)
        s.L = [p for p in s.L if p.t is not None]; return s

# --- ajouts habitacle : signes, sangles, ouvertures, coussins
import os as _os
_SG = {}
def signe(q, m, nom, o, x, y, haut):                                                     # texte ou pictogramme pose a plat, centre en o : dessine lisse dans la planche par hab_textures.py
    if not hasattr(q, 'SG'): q.SG = []
    q.SG.append((m, nom, np.asarray(o, float), unit(x), unit(y), haut)); return q
def signe_forme(q, m, nom, o, x, y, haut, dz=.0003):                                     # le meme en forme pleine, cuit (surfaces rondes)
    if not _SG: _SG.update(np.load(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '3D', 'hab_signes.npz')))
    M = _SG[nom]; h, w = M.shape; e = haut/h; x, y = unit(x), unit(y); z = unit(np.cross(x, y)); V, F = [], []
    for i in range(h):
        d = np.diff(np.r_[0, M[i].astype(int), 0])
        for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
            k = len(V); V += [o + z*dz + x*(u - w/2)*e + y*(h/2 - v)*e for u, v in ((a, i + 1), (b, i + 1), (b, i), (a, i))]; F += [(k, k+1, k+2), (k, k+2, k+3)]
    q.det(m, V, F); return q
def sangle(p, m, P, larg, cote, ep=.0022, tol=.0012, dens=None, pas=.008, lisse=True, couture=()):   # sangle plate : P = milieu, cote = direction de la largeur (fixe ou par point), couture = fractions cousues
    C = courbe(P, pas) if lisse else np.asarray(P, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; cote = np.asarray(cote, float)
    if cote.ndim == 1: K = np.tile(cote, (len(C), 1))
    else: K = np.stack([np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(cote)), cote[:, i]) for i in range(3)], 1)
    K = K - T*(K*T).sum(1)[:, None]; K /= np.linalg.norm(K, axis=1)[:, None]; N = np.cross(T, K); a = larg/2; e = ep/2
    G = np.stack([C + K*u*a + N*v*e for u, v in ((-1, -1), (-.9, -1), (0, -1.05), (.9, -1), (1, -1), (1, 1), (.9, 1), (0, 1.05), (-.9, 1), (-1, 1))], 1); li = simplifie(C, tol); q = p.nappe(m, G, li, [0, 4, 5, 9], dens=dens); q.axe, q.K, q.N = C, K, N
    if hasattr(q, 'exact'): del q.exact
    q.S = [np.repeat(np.arange(4)[None], len(li) - 1, 0).ravel().repeat(2)]
    for f in couture:
        i = int(f*(len(C) - 1))
        for s in (-1, 1):
            for u in np.linspace(-.8, .8, 9): q.dboite('fil_blanc', C[i] + K[i]*u*a + N[i]*s*(e + .0002) + T[i]*.004*(-1)**int(round((u + .8)*5)), (.0045, .0009, .0006), T[i], K[i], .0001)
    return q
def percer(q, G, li, lj, trous):                                                         # enleve les cases d'une nappe ouverte : trous = (i0, i1, j0, j1) en lignes de la version detaillee
    li, lj = list(li), list(lj); a, n = np.asarray(G).shape[:2]; m, V, F = q.H[0]; c = np.arange((a - 1)*(n - 1)); i, j = c//(n - 1), c % (n - 1); k = np.ones(len(c), bool)
    for i0, i1, j0, j1 in trous: k &= ~((i >= i0) & (i < i1) & (j >= j0) & (j < j1))
    q.H[0] = (m, V, F[np.r_[k, k]]); c = np.arange((len(li) - 1)*(len(lj) - 1)); i, j = np.array(li)[c//(len(lj) - 1)], np.array(lj)[c % (len(lj) - 1)]; k = np.ones(len(c), bool)
    for i0, i1, j0, j1 in trous: k &= ~((i >= i0) & (i < i1) & (j >= j0) & (j < j1))
    k = np.repeat(k, 2); q.T[0], q.S[0], q.C[0], q.U[0] = q.T[0][k], q.S[0][k], q.C[0][k], q.U[0][k]; return q
def rrect(a, b, r, n=4): return np.array([(sx*(a/2 - r) + r*np.cos(q), sy*(b/2 - r) + r*np.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0 + 90, n))])
def etiquette(q, m, o, d, u, r, z0, z1, a0, a1, n=17):                                   # etiquette imprimee, plaquee sur un cylindre : d = axe, u = milieu, z = le long, a = angle
    v = np.cross(d, u); G = [[o + d*z + r*(np.cos(a)*u + np.sin(a)*v) for a in np.linspace(a0, a1, n)] for z in (z0, z1)]; q.dnappe(m, G, False); m_, V, F = q.H[-1]; q.H[-1] = (m_, V, np.vstack((F, F[:, ::-1])))
def signe_rond(q, m, nom, o, d, u, r, z, a, haut, x):                                    # texte imprime sur un cylindre, sans relief ; x = sens de lecture
    v = np.cross(d, u); n = np.cos(a)*u + np.sin(a)*v; c = o + d*z + r*n; y = unit(np.cross(n, x)); k = len(q.H); signe_forme(q, m, nom, c, x, y, haut, 0); m_, V, F = q.H[k]; w = V - o; h = w @ d; w = w - np.outer(h, d); t = np.cross(n, d); s = (V - c) @ t; W = o + np.outer(h, d) + r*(np.outer(np.cos(s/r), n) + np.outer(np.sin(s/r), t)); q.H[k] = (m_, W, F)
def pastille(p, m, o, x, y, a, b, dens=3.):                                              # etiquette plate a part, 2 triangles, pour qu'elle soit nette sur la planche
    x, y = unit(x), unit(y); o = np.asarray(o, float); return p.nappe(m, [[o + x*i*a/2 + y*j*b/2 for i in (-1, 1)] for j in (-1, 1)], [0, 1], [0, 1], False, dens=dens, vers=np.cross(x, y))
def pastille_ronde(p, q, m, u, r, z0, z1, nb, n=16, dens=3.):                            # meme chose sur un cylindre q fait par tour() : calee sur ses pans ; rend (piece, axe origine, milieu, rayon)
    a0 = np.arctan2(u @ q.w, u @ q.u); s = 2*np.pi/n; i0 = int(np.floor(a0/s - nb/2 + .5)); R = r/np.cos(np.pi/n)**.5 + .0004; an = (i0 + np.arange(nb*6 + 1)/6)*s; f = np.cos(np.pi/n)/np.cos((np.arange(nb*6 + 1) % 6)/6*s - np.pi/n)
    P = p.nappe(m, [[q.o + q.d*z + R*(np.cos(a)*q.u + np.sin(a)*q.w) for a in an] for z in np.linspace(z0, z1, 3)], [0, 2], range(0, nb*6 + 1, 6), False, dens=dens, vers=u); am = (i0 + nb/2)*s; P.um = np.cos(am)*q.u + np.sin(am)*q.w; P.R = R; return P

_BR = {}
def bruit3(P, e, g=0):                                                                   # bruit doux dans l'espace (-1..1), sans raccord d'une face a l'autre ; e = taille en m
    if g not in _BR: _BR[g] = np.random.default_rng(900 + g).random((32, 32, 32)).astype(np.float32)*2 - 1
    R = _BR[g]; Q = np.asarray(P, np.float32)/e + 100.; i = np.floor(Q).astype(np.int32); f = Q - i; f = f*f*(3 - 2*f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + R[(i[..., 0] + a) & 31, (i[..., 1] + b) & 31, (i[..., 2] + c) & 31]*(f[..., 0] if a else 1 - f[..., 0])*(f[..., 1] if b else 1 - f[..., 1])*(f[..., 2] if c else 1 - f[..., 2])
    return r
def froisse(q, amp, e, k=0):                                                             # deforme un peu la version detaillee : mousse ecrasee, caoutchouc
    m, V, F = q.H[k]; q.H[k] = (m, V + np.stack([bruit3(V, e, 3 + i) + .4*bruit3(V, e/2.7, 6 + i) for i in range(3)], 1)*amp, F); return q
def cordon(q, m, c, d, R, r, n=30, g=0):                                                 # cordon de soudure TIG : petites ecailles regulieres
    u, w, d = repere(d); th = np.linspace(0, 2*np.pi, n*9, endpoint=False); f = np.linspace(-.5, np.pi + .5, 11); s = (th*n/(2*np.pi)) % 1; e = .72 + .34*np.sqrt(np.clip(1 - (s*1.5 - .55)**2, 0, 1)); G = []
    for a, k in zip(th, e): x = np.cos(a)*u + np.sin(a)*w; G.append([c + x*(R + r*k*np.sin(b)*.9) + d*(r*1.25*k*np.cos(b)) for b in f])
    G.append(G[0]); q.dnappe(m, G, False); m_, V, F = q.H[-1]; q.H[-1] = (m_, V, np.vstack((F, F[:, ::-1]))); return q

def signe_cyl(q, m, nom, o, d, u, x, haut):                                              # encre imprimee autour d'un cylindre, a pleine finesse (outil_textures.py) : o = sur l'axe, u = milieu, x = sens de lecture
    if not hasattr(q, 'SC'): q.SC = []
    q.SC.append((m, nom, np.asarray(o, float), unit(d), unit(u), unit(x), haut)); return q
def plis(P, e, g=0): return 1 - 2*np.abs(bruit3(P, e, g))**.7                             # plis pinces : cretes fines
def tendue(p, m, prims, axe, pos, larg, a, b, z0, jeu=.0016, tol=.0008, dens=.8, r=.004):   # sangle tendue sur des objets : enveloppe haute exacte entre deux points du plancher ; axe = direction de la sangle (0 x, 1 y)
    k = 1 - axe; Q = []
    for q in prims:
        for T in q.T:
            for t in T:
                n = int(min(40, max(1, np.ceil(np.linalg.norm(t[[1, 2, 0]] - t, axis=1).max()/.004)))); i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); s = i + j <= n; Q.append(t[0] + (i[s]/n)[:, None]*(t[1] - t[0]) + (j[s]/n)[:, None]*(t[2] - t[0]))
    Q = np.concatenate(Q); Q = Q[(np.abs(Q[:, k] - pos) < larg/2 + .002) & (Q[:, axe] > a) & (Q[:, axe] < b)]; P = sorted([(a, z0)] + [(s, z + jeu) for s, z in Q[:, (axe, 2)]] + [(b, z0)]); H = []
    for c in P:
        while len(H) > 1 and (H[-1][0] - H[-2][0])*(c[1] - H[-2][1]) - (H[-1][1] - H[-2][1])*(c[0] - H[-2][0]) >= 0: H.pop()
        H.append(c)
    H = np.array(H); H = H[simplifie(H, .0012)]; H = arrondi(H, r, 4, False); f = np.concatenate([np.linspace(H[i], H[i+1], max(2, int(np.linalg.norm(H[i+1] - H[i])/.006) + 1))[:-1] for i in range(len(H) - 1)] + [H[-1:]]); C = np.zeros((len(f), 3)); C[:, axe] = f[:, 0]; C[:, k] = pos; C[:, 2] = f[:, 1]
    return sangle(p, m, C, larg, (X, Y)[k], tol=tol, dens=dens, lisse=False)
