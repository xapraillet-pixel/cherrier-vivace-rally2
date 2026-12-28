# Pieces exterieures Rally2 dessinees par nous : bas de pare-chocs arriere, sorties d'air et capot decoupe, attaches rapides, retros, vitres de portes en polycarbonate.   python Outils/ext_pieces.py -> 3D/ext_pieces.npz
# Regles suivies (FIA annexe J, art. 253-5, 253-9, 261 ; guide mousse de portes 2.1.2) : 2 attaches au moins par capot et par coffre ; miroir 90 cm2 au moins ; ouvertures de capot grillagees, maille 10 mm au plus ; polycarbonate 3,8 mm, panneau coulissant aux portes avant ; echancrure du pare-chocs pour le pot.
import os, sys, json, pickle, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); DAE = 'D:/rallye2_ext/vivace_dae.pkl'
BUDGET = {'bouclier': 520, 'lame': 480, 'bas_arriere': 720, 'sorties': 400, 'attaches': 440, 'retros': 1500, 'vitres': 900, 'toit': 520, 'levage': 320}
POT, RN = (.4545, .237), .070                                                            # axe du pot mesure sur vivace_exhaust_race (rayon 49 mm), rayon de l'echancrure : 21 mm de jeu
CARREAU = .040
uni = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True)
class Pieces:
    def __init__(s): s.P, s.N, s.U, s.M, s.Z = [], [], [], [], []
    def tri(s, p, m, z, n=None, u=None):
        p = np.asarray(p, float).reshape(-1, 3, 3); s.P.append(p); s.M += [m]*len(p); s.Z += [z]*len(p); s.N.append(np.full(p.shape, np.nan) if n is None else np.asarray(n, float).reshape(-1, 3, 3)); s.U.append(np.zeros((len(p), 3, 2)) if u is None else np.asarray(u, float).reshape(-1, 3, 2))
    def grille(s, g, m, z, ferme=False, vers=None, u=None):                                # nappe (i, j) ; vers : direction que les faces doivent regarder (vecteur ou point fuyant)
        g = np.asarray(g, float); a, b = g.shape[:2]; J = b if ferme else b - 1; T, V = [], []
        for i in range(a - 1):
            for j in range(J):
                k = (j + 1) % b; q = [(i, j), (i, k), (i + 1, k), (i + 1, j)]; T += [[g[q[o]] for o in r] for r in ((0, 1, 2), (0, 2, 3))]; V += [[u[q[o]] for o in r] for r in ((0, 1, 2), (0, 2, 3))] if u is not None else []
        s.pose(np.array(T), m, z, vers, np.array(V) if u is not None else None)
    def pose(s, T, m, z, vers=None, u=None):
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.linalg.norm(n, axis=1) > 1e-10; T, n = T[k], n[k]; u = None if u is None else u[k]
        if vers is not None:
            d = np.array(vers[1]) if vers[0] == 'dir' else T.mean(1) - np.array(vers[1]) if vers[0] == 'hors' else np.array(vers[1]) - T.mean(1); f = (n*d).sum(1) < 0; T = T.copy(); T[f] = T[f][:, ::-1]
            if u is not None: u = u.copy(); u[f] = u[f][:, ::-1]
        s.tri(T, m, z, None, u)
    def eventail(s, b, m, z, vers=None): b = np.asarray(b, float); s.pose(np.array([[b[0], b[i], b[i+1]] for i in range(1, len(b) - 1)]), m, z, vers)
    def fin(s, ang=40):
        P, N, U, M, Z = np.concatenate(s.P), np.concatenate(s.N), np.concatenate(s.U), np.array(s.M), np.array(s.Z); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); un = uni(n + 1e-20); c = np.cos(np.radians(ang)); vide = np.isnan(N[:, 0, 0])
        G = {}; cle = [(z, *k) for z, t in zip(Z, np.round(P*2e4).astype(int)) for k in t.tolist()]
        for j, k in enumerate(cle):
            if vide[j//3]: G.setdefault(k, []).append(j//3)
        for j, k in enumerate(cle):
            if vide[j//3]: g = np.array(G[k]); N[j//3, j % 3] = uni(n[g[un[g] @ un[j//3] > c]].sum(0))
        c = np.array([m == 'carbon' for m in M])                                          # trame de carbone : projection a plat selon la face, un carreau tous les CARREAU metres
        if c.any(): q = P[c]; k = abs(un[c]).argmax(1); i = np.array([(1, 2), (0, 1), (0, 1)])[k]; i[k == 1] = (0, 2); U = U.copy(); U[c] = np.take_along_axis(q, i[:, None, :].repeat(3, 1), 2)/CARREAU
        return P, N, U, M, Z
def rayon(T, o, d, N=None):                                                               # premier impact, normale lissee
    o, d = np.asarray(o, float), uni(np.asarray(d, float)); e, f = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, f); a = (e*h).sum(1); a = np.where(abs(a) < 1e-13, np.nan, a); q = o - T[:, 0]; u = (q*h).sum(1)/a; r = np.cross(q, e); v = (r @ d)/a; t = (f*r).sum(1)/a; k = np.where((u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0002) & (t > 0))[0]
    if not len(k): return None, None
    k = k[t[k].argmin()]; n = np.cross(e[k], f[k]) if N is None else N[k, 0]*(1 - u[k] - v[k]) + N[k, 1]*u[k] + N[k, 2]*v[k]; n = uni(n); return o + d*t[k], n*(-1 if n @ d > 0 else 1)
def decoupe(A, poly, ax, garde=lambda c: np.ones(len(c), bool)):
    """retire de A (n, 3, 8 : position, normale, uv) l'interieur d'un polygone convexe vu suivant les axes ax ; les triangles non touches ne bougent pas"""
    poly = np.asarray(poly, float); c = poly.mean(0); s = np.sum(poly[:, 0]*np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1)*poly[:, 1]); poly = poly if s > 0 else poly[::-1]; q = A[:, :, ax]; touche = (q.max(1) > poly.min(0)).all(1) & (q.min(1) < poly.max(0)).all(1) & garde(A[:, :, :3].mean(1)); out = [A[~touche]]
    def coupe(p, a, b):
        d = (b[0] - a[0])*(p[:, ax[1]] - a[1]) - (b[1] - a[1])*(p[:, ax[0]] - a[0]); I_, O_ = [], []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if d[i] >= 0: I_.append(p[i])
            if d[i] <= 0: O_.append(p[i])
            if d[i]*d[j] < 0: x = p[i] + (p[j] - p[i])*d[i]/(d[i] - d[j]); I_.append(x); O_.append(x)
        return np.array(I_), np.array(O_)
    for t in A[touche]:
        p, dehors = t, []
        for a, b in zip(poly, np.roll(poly, -1, 0)):
            p, o = coupe(p, a, b)
            if len(o) > 2: dehors.append(o)
            if len(p) < 3: break
        if len(p) < 3: out.append(t[None]); continue
        for o in dehors:
            for i in range(1, len(o) - 1):
                w = np.array([o[0], o[i], o[i+1]])
                if np.linalg.norm(np.cross(w[1, :3] - w[0, :3], w[2, :3] - w[0, :3])) > 2e-8: out.append(w[None])
    return np.concatenate(out)
def arrondi(P, R, n=3):                                                                   # polygone a coins ronds
    P = np.asarray(P, float); O = []
    for i in range(len(P)):
        a, b, c = P[i-1], P[i], P[(i+1) % len(P)]; u, v = uni(a - b), uni(c - b); r = R[i] if np.ndim(R) else R; p0, p1 = b + u*r, b + v*r; O += [(1-t)**2*p0 + 2*t*(1-t)*b + t*t*p1 for t in np.linspace(0, 1, n)]
    return np.array(O)
def subdivise(P, pas): return np.concatenate([a + (b - a)*np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(b - a)/pas))) + 1)[:-1, None] for a, b in zip(P, np.roll(P, -1, 0))])
def rentre(P, d):                                                                         # decalage d'un polygone convexe (d > 0 : vers l'exterieur)
    s = np.sign(np.sum(P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1])); e = uni(np.roll(P, -1, 0) - np.roll(P, 1, 0)); return P + d*s*np.stack((e[:, 1], -e[:, 0]), 1)
mir = lambda A: (A*np.r_[-1, 1, 1, -1, 1, 1, 1, 1])[:, ::-1]
def attributs(G, n): return np.concatenate([np.concatenate((q[1].reshape(-1, 3, 3), q[2].reshape(-1, 3, 3), np.asarray(q[3]).reshape(-1, 3, 2)), 2) for q in G[n]]), np.repeat([q[0] for q in G[n]], [len(q[1])//3 if np.ndim(q[1]) == 2 else len(q[1]) for q in G[n]])
VENT = arrondi([(.385, -1.285), (.555, -1.262), (.564, -1.350), (.476, -1.612), (.398, -1.585)], [.014, .012, .030, .016, .016], 3)      # lame effilee vers l'avant, aretes nettes
def capot(G, K):
    A, _ = attributs(G, 'vivace_hood_a'); T, Nn = A[:, :, :3].copy(), A[:, :, 3:6].copy(); z = lambda p: rayon(T, (p[0], p[1], 1.5), (0, 0, -1), Nn); n0 = len(A)
    for s in (1, -1): A = decoupe(A, VENT*[s, 1], [0, 1])
    B = subdivise(VENT, .10); lev = lambda y: .0015 + .0125*np.clip((-1.500 - y)/.095, 0, 1)**1.3                                             # levre basse devant, bord au ras de la tole derriere
    L = lambda d, h, k=0: np.array([np.r_[p, z(p)[0][2] + h + k*lev(p[1])] for p in rentre(B, d)]); a = [L(.0085, -.0008), L(.0060, 0, 1), L(.0005, .0006, 1), L(-.0025, -.0045, .6), L(-.004, -.045)]; Q = Pieces(); H = L(0, 0)
    Q.grille(np.array(a[:4]), 'noir', 'cadre', True, ('dir', (0, 0, 1))); Q.grille(np.array(a[3:]), 'noir', 'cadre', True, ('vers', H.mean(0))); b = L(-.0024, -.0045, .6); ce = b.mean(0); co_ = np.linalg.lstsq(np.c_[b[:, :2] - ce[:2], np.ones(len(b))], b[:, 2], rcond=None)[0]; pl = np.c_[b[:, :2] - ce[:2], np.ones(len(b))] @ co_; b[:, 2] = pl - max(0, (pl - b[:, 2]).max()) - .002; m = b.mean(0)
    Q.pose(np.array([[m, b[i], b[(i+1) % len(b)]] for i in range(len(b))]), 'maille', 'maille', ('dir', (0, 0, 1)), np.array([[m[:2], b[i][:2], b[(i+1) % len(b)][:2]] for i in range(len(b))])/.024)
    K['sorties'].append(Q); print('capot %d -> %d triangles (decoupe)' % (n0, len(A)), '| ouverture %.0f cm2 de chaque cote' % (abs(np.sum(VENT[:, 0]*np.roll(VENT[:, 1], -1) - np.roll(VENT[:, 0], -1)*VENT[:, 1]))/2*1e4)); return A
LA, LB = .064, .032                                                                       # verrou affleurant : 128 x 64 mm (cotes courantes du commerce, supposees)
def attache(T, Nn, o, n, e):
    """verrou affleurant : platine a bouts ronds qui epouse la tole ; volet, bouton et six vis fraisees dans la texture"""
    e = uni(e - n*(e @ n)); f = np.cross(n, e); t = np.linspace(-np.pi/2, np.pi/2, 8); c = np.concatenate([np.stack((LA - LB + LB*np.cos(t), LB*np.sin(t)), 1), np.stack((-(LA - LB) - LB*np.cos(t), -LB*np.sin(t)), 1)]); Q = Pieces(); S = []
    for k, h in ((1.0, -.0006), (.985, .0016), (.955, .0022)):
        w = []
        for x, y in c: q = o + e*x*k + f*y*(k if k == 1 else k - .02); p = rayon(T, q + n*.05, -n, Nn)[0]; w.append((q if p is None else p) + n*h)
        S.append(np.array(w))
    uv = lambda P: np.stack((.5 + (P - o) @ e/.136, .5 + (P - o) @ f/.068), -1); S = np.array(S); Q.grille(S, 'verrou', 'platine', True, ('dir', n), uv(S)); p = S[-1]; N_ = len(p); tr = []
    for i in range(N_//2 - 1): a, b, c_, d = p[i], p[i+1], p[N_-1-i-1], p[N_-1-i]; m1, m2 = [(lambda q: (rayon(T, q + n*.05, -n, Nn)[0] + n*.0024))((g + h)/2) for g, h in ((a, d), (b, c_))]; tr += [[a, b, m2], [a, m2, m1], [m1, m2, c_], [m1, c_, d]]
    tr = np.array(tr); Q.pose(tr, 'verrou', 'platine', ('dir', n), uv(tr)); return Q
def toles(G):
    """toles d'origine decoupees sur la place reelle du pneu (ext_elargisseur.PNEU)"""
    import ext_elargisseur as EL
    for n, b in (('vivace_fender_cut_FL', 'av'), ('vivace_fender_cut_FR', 'av'), ('vivace_bumper_wide_F', 'av'), ('vivace_bumper_skirt_a_F', 'av'), ('vivace_quarterpanels_cut', 'ar')):
        A, mt = attributs(G, n); A = A[np.asarray(mt) == 'vivace']; B = decoupe(A, EL.Place(b).polygone(), [1, 2])
        if b == 'ar': B = decoupe(B, [(1.44, .30), (1.44, .833), (1.80, .827), (1.8605, .7795), (1.880, .705), (1.900, .632), (1.900, .30)], [1, 2], lambda m: abs(m[:, 0]) > .72)                 # tole cachee sous l'elargisseur, a 12 mm du pied : elle le traversait
        print('tole %-26s %d -> %d triangles' % (n, len(A), len(B))); yield n.replace('vivace_', 'tole_'), B
    for c in 'LR':                                                                       # nouvelle porte arriere : recoupee sur notre ligne (3 mm de jeu dehors, 19 mm dedans pour que la porte tourne)
        A, _ = attributs(G, 'vivace_door_R' + c); P = EL.COUPE - [.003, 0]; P[:, 1] = np.where(P[:, 1] < .31, .20, P[:, 1]); B = decoupe(decoupe(A, P, [1, 2]), P - [.016, 0], [1, 2], lambda m: abs(m[:, 0]) < .868); print('tole porte arriere %s %d -> %d triangles' % (c, len(A), len(B))); yield 'tole_door_R' + c, B
def bas_caisse(G, c):
    """bas de caisse de la S raccourci : ses deux bouts s'arretent sous les elargisseurs au lieu de deborder dans les passages de roue"""
    A, _ = attributs(G, 'vivace_sideskirt_wide_a_' + c); y = A[:, :, 1]; lo, hi = -.925, .915; f = (y > hi - 1e-6).all(1) | (y < lo + 1e-6).all(1); sg = np.sign(y.mean(1)); A[:, :, 1] = np.clip(y, lo, hi); A[f, :, 3:6] = np.stack((0*sg, sg, 0*sg), 1)[f][:, None]
    ar = np.linalg.norm(np.cross(A[:, 1, :3] - A[:, 0, :3], A[:, 2, :3] - A[:, 0, :3]), axis=1); A = A[ar > 1e-8]
    A[:, :, 2] = np.maximum(A[:, :, 2], np.interp(A[:, :, 1], (-.862, -.80, .78, .85), (.236, .15, .15, .236)))                       # dessous releve sous les montants
    for y0, y1 in ((-1.2, -.8495), (.60, 1.2)): A = decoupe(A, [(y0, .306), (y1, .306), (y1, .7), (y0, .7)], [1, 2])        # remontees de la S : remplacees par nos elargisseurs
    a = np.linspace(0, 2*np.pi, 11)[:-1]
    for m in LEVAGE: A = decoupe(A, np.c_[m[1] + .0125*np.cos(a), m[2] + .0125*np.sin(a)], [1, 2], lambda q: abs(q[:, 0]) > .84)
    return A
LEVAGE = [p['mouth'] for p in json.load(open(I + '/../3D/points_levage.json'))['points'] if p['name'].endswith('left')]
def levage():
    """4 points de chandelle : douille acier de 22 mm interieur, 70 mm de profondeur, collerette soudee"""
    T = np.concatenate([np.load(I + '/../3D/ext_elargisseur.npz')['bas_porte_L|peinture|p'], attributs(pickle.load(open(DAE, 'rb')), 'vivace_sideskirt_wide_a_L')[0][:, :, :3]]).astype(float); Q = Pieces(); a = np.linspace(0, 2*np.pi, 11)[:-1]
    for i, m in enumerate(LEVAGE):
        xs = lambda k: np.array([(m[0] - .002 if (h := rayon(T, (2, m[1] + k*np.cos(b), m[2] + k*np.sin(b)), (-1, 0, 0))[0]) is None else h[0]) for b in a]); c = lambda k, x: np.stack((x, m[1] + k*np.cos(a), m[2] + k*np.sin(a)), 1); bouche = xs(.0125)
        Q.grille(np.array([c(.016, xs(.016) - .0005), c(.0150, xs(.015) + .0025), c(.011, bouche + .0025)]), 'metal', 'col%d' % i, True, ('dir', (1, 0, 0))); f = c(.011, np.full(10, m[0] - .070)); Q.grille(np.array([c(.011, bouche + .0025), f]), 'noir', 'tube%d' % i, True, ('vers', (m[0] - .035, m[1], m[2]))); Q.eventail(f, 'noir', 'fond%d' % i, ('dir', (1, 0, 0)))
    return Q
OEIL = np.array((.368, .058, 1.134))                                                     # oeil du pilote dans nos baquets (hab_camera.py)
def retro(G, cote=1):
    """retro visse en haut de la porte, juste devant la trappe (C3, Fiesta) : goutte fuselee dans le sens du vent, miroir tourne vers l'oeil du pilote ; cache en carbone a l'ancien emplacement"""
    Q = Pieces(); C = np.array((.930, -.360, 1.008)); ey = OEIL*[cote, 1, 1]; e = uni(ey - C); n = uni(e + uni(np.array((.06, 1., -.03)))); N_ = 24; o_ = np.array((-np.sin(np.radians(26)), np.cos(np.radians(26)), 0.))   # coque droite, la meme des deux cotes ; ouverture coupee en biais (26 deg) : a angle droit, son bord interieur cacherait la glace au pilote
    a = np.linspace(0, 2*np.pi, N_, False); se = lambda c, p: np.sign(c)*abs(c)**(2/p); L = []
    for v, k, dx, dz in ((0, .10, 0, -.004), (.05, .33, 0, -.004), (.16, .56, 0, -.003), (.33, .77, 0, -.002), (.55, .92, 0, 0), (.78, .99, 0, 0), (1, 1., 0, 0)):      # goutte symetrique dans l'axe de la voiture, d'aplomb
        x = .0715*k*se(np.cos(a), 2.7) + dx; z = .0425*k**.92*se(np.sin(a), 2.5)*np.where(np.sin(a) > 0, 1.02, .92) + dz; y = -.128*(1 - v) - v*(o_[0]*x)/o_[1]; L.append(C + np.stack((x, y, z), 1))
    S = np.array(L); m = S.mean((0, 1)); Q.grille(S, 'carbon', 'coque', True, ('hors', m)); Q.eventail(S[0], 'carbon', 'coque', ('dir', (0, -1, 0)))
    B = S[-1]; c = B.mean(0); d = lambda k, h: c + (B - c)*k + o_*h; g = d(.945, 0)
    g[:, 1] += -((g - c) @ n)/n[1]; g[:, 1] -= max((g - d(.945, -.004)) @ o_)/o_[1]                      # glace tournee vers l'oeil, a l'interieur de la coque
    Q.grille(np.array([B, d(.970, .0015), d(.945, -.003)]), 'carbon', 'levre', True, ('dir', o_)); Q.grille(np.array([d(.945, -.003), g]), 'carbon', 'levre', True, ('vers', c + o_*.01)); Q.eventail(g, 'miroir', 'miroir', ('dir', n)); p = g - g.mean(0); sf = np.linalg.norm(np.cross(p, np.roll(p, -1, 0)).sum(0))/2*1e4
    T, Nn = [np.concatenate([np.asarray(q[k]).reshape(-1, 3, 3) for q in G['vivace_door_FL']]) for k in (1, 2)]; po = lambda y, z, h=0: (lambda r: r[0] + r[1]*h)(rayon(T, (2, y, z), (-1, 0, 0), Nn))
    b = np.linspace(0, 2*np.pi, 16, False); pied = lambda k, h: np.array([po(-.388 + .046*k*se(np.cos(q), 2.6), .884 + .027*k*se(np.sin(q), 2.6), h) for q in b]); Q.grille(np.array([pied(1.16, -.001), pied(1.10, .005), pied(.80, .006)]), 'carbon', 'platine', True, ('dir', (1, 0, 0)))    # platine sur la porte
    P = [np.array(q) for q in ((.835, -.388, .908), (.868, -.392, .945), (.893, -.397, .975))]; R = [pied(.80, .006)]
    for q, ax, co, ep in ((P[0], (1, 0, .9), .033, .0095), (P[1], (.8, -.1, 1), .029, .0085), (P[2], (.7, -.1, 1), .034, .0115)):                              # bras : aile fine, nez rond devant, bord de fuite effile
        ax = uni(np.array(ax, float)); yy = uni(np.array((0, 1., 0)) - ax*ax[1]); nn = np.cross(yy, ax); R.append(np.array([q + yy*co*np.cos(h) + nn*ep*np.sin(h)*(1 - .35*np.cos(h)) for h in b]))
    r0 = R[0] - R[0].mean(0); s = np.sign((np.cross(r0, np.roll(r0, -1, 0)).sum(0)*np.cross(R[1] - R[1].mean(0), np.roll(R[1] - R[1].mean(0), -1, 0)).sum(0)).sum())
    if s < 0: R[1:] = [np.roll(q[::-1], 1, 0) for q in R[1:]]
    Q.grille(np.array(R), 'carbon', 'bras', True, None); x0 = np.concatenate(R).mean(0); T_, k = Q.P[-1], None; nf = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); w = (nf*(T_.mean(1) - x0*[1, 1, 0] - np.stack((0*T_[:, 0, 0], 0*T_[:, 0, 0], T_[:, :, 2].mean(1)), 1))).sum()
    if w < 0: Q.P[-1] = T_[:, ::-1]
    R_ = np.concatenate([np.asarray(q[1]).reshape(-1, 3, 3) for q in G['vivace_mirror_race_plate_L']]); co = np.array([(-.576, 1.090), (-.641, 1.051), (-.715, 1.004), (-.799, .949), (-.806, .937), (-.800, .928), (-.735, .902), (-.707, .899), (-.625, .905), (-.606, .977), (-.590, 1.038)]); kc = np.array((-.672, .960))
    v_ = R_.reshape(-1, 3); A_ = np.linalg.lstsq(np.c_[v_[:, 1:], v_[:, 1]*v_[:, 2], np.ones(len(v_))], v_[:, 0], rcond=None)[0]; xp = lambda p, h: np.r_[A_ @ np.r_[p, p[0]*p[1], 1] + h, p]      # cache : tout le triangle fixe devant la vitre
    an = lambda k, h: np.array([xp(kc + (q - kc)*k, h) for q in co]); Q.grille(np.array([an(1., .001), an(.965, .0045), an(.90, .0050), an(.86, .0025), an(.40, .0025)]), 'carbon', 'cache', True, ('dir', (1, 0, 0))); Q.eventail(an(.40, .0025), 'carbon', 'cache', ('dir', (1, 0, 0))); Q.eventail(an(1., .001), 'carbon', 'cache_dos', ('dir', (-1, 0, 0)))      # dos du cache : le pilote le voit
    t_ = (d(1, 0) - ey); vu = np.mean([(lambda q, w: (np.abs((q - c)[0]/.0675) <= 1) & (np.abs((q - c)[2]/.040) <= 1))(ey + (w_ - ey)*(((c - ey) @ o_)/((w_ - ey) @ o_)), 0) for w_ in (g.mean(0) + (g[:, None] - g.mean(0))*np.linspace(.1, .97, 8)[None, :, None]).reshape(-1, 3)]); print('   glace %.0f cm2, vue du pilote a %.0f %%, coque %s mm' % (sf, 100*vu, (np.ptp(S, axis=(0, 1))*1000).round()))
    print('retro : miroir oriente vers l oeil, regard a %.0f degres de l axe, exterieur x %.0f mm, nez a %.0f mm de la vitre' % (np.degrees(np.arctan2(C[0] - ey[0], ey[1] - C[1])), S[..., 0].max()*1000, (S[..., 0].min() - .765)*1000)); return Q, sf
def prise_toit(G):
    """trappe de toit en carbone : bouche large et basse, visiere avancee, dessus tendu qui meurt sur le toit (Skoda RS, GT2i 37 x 29 cm)"""
    T, Nn = [np.concatenate([np.asarray(q[k]).reshape(-1, 3, 3) for q in G['vivace_roof']]) for k in (1, 2)]
    def zt(x, y): r = rayon(T, (x, max(y, -.335), 2), (0, 0, -1), Nn)[0]; return r[2] + min(y + .335, 0)*.27
    Q = Pieces(); s = np.array([-1.05, -1, -.985, -.95, -.86, -.62, -.46, 0, .46, .62, .86, .95, .985, 1, 1.05]); h_ = np.array([0, .06, .45, .80, .95, 1, 1, 1, 1, 1, .95, .80, .45, .06, 0]); L = []
    for v in (0, .05, .16, .30, .46, .62, .76, .88, .96, 1):
        w = .150*(1 - .52*v**1.6)*(1 - v**7)**.5 + .004; H = .060*(1 - v**1.35)**1.15 + .0012; y = -.308 + .440*v; ligne = []
        for a, b in zip(s, h_): x = w*a; av = -.030*b*(1 - v)**3 - .016*(1 - a*a)*(1 - v)**2 if abs(a) <= 1 else 0; yy = y + av; ligne.append((x, yy, zt(x, yy) + (H*b if abs(a) <= 1 else 0) + .0008 - .0055*np.clip((.62 - abs(a))/.16, 0, 1)*np.clip(v/.16, 0, 1)*(1 - v)**.5*(abs(a) <= .62) + .004*(1 - a*a)*(1 - v)*(abs(a) <= 1)))
        L.append(ligne)
    S = np.array(L); u = np.stack((S[..., 0], S[..., 1]), -1)/.10; Q.grille(S, 'carbon', 'dessus', False, ('dir', (0, 0, 1)), u); F = S[0, 1:-1]; c = F.mean(0)
    f = lambda k, dy: np.stack((F[:, 0]*k, F[:, 1] + dy, np.maximum(F[:, 2] - .0045*(F[:, 2] - F[:, 2].min() > .008), F[:, 2].min() + .0)), 1); A = f(.965, .002); B = f(.93, .120); B[:, 2] = [zt(x, y) + .002 + .55*(z - z0) for (x, y, z), z0 in zip(B, [zt(x, y - .12) for x, y in B[:, :2]])]
    Q.grille(np.array([F, A]), 'carbon', 'levre', False, ('dir', (0, -1, 0))); Q.grille(np.array([A, B]), 'noir', 'conduit', False, ('vers', (0, -.24, c[2]))); Q.eventail(B, 'noir', 'fond', ('dir', (0, -1, 0)))
    bas = np.array([[(x, y, zt(x, y) + .0035) for x in np.linspace(-l_, l_, 5)] for y, l_ in ((-.318, .1505), (-.186, .1428))]); Q.grille(bas, 'carbon', 'plancher', False, ('dir', (0, 0, 1)), bas[..., :2]/.10)
    for x in (-.048, .048): q = [(x, -.300, zt(x, -.300) + .003), (x, -.306, zt(x, -.306) + .050), (x, -.20, zt(x, -.20) + .040), (x, -.20, zt(x, -.20) + .003)]; Q.eventail(q, 'noir', 'cloison%d' % (x > 0), ('dir', (1, 0, 0))); Q.eventail(np.array(q) + [.003, 0, 0], 'noir', 'cloison%d' % (x > 0), ('dir', (1, 0, 0))) if 0 else Q.eventail(np.array(q) - [.003, 0, 0], 'noir', 'cloison_%d' % (x > 0), ('dir', (-1, 0, 0)))
    print('trappe de toit : %.0f x %.0f mm, %.0f mm au dessus du toit' % (np.ptp(S[..., 0])*1000, np.ptp(S[..., 1])*1000, 60)); return Q
def lame(G):
    """lame avant noire, mince, demontable (VRa2), sous le bouclier de la Vivace S"""
    T = np.concatenate([q[1].reshape(-1, 3, 3) for n in ('vivace_bumper_wide_F', 'vivace_bumper_skirt_a_F') for q in G[n]]); ba = np.array([(i/8, j/8, 1 - (i + j)/8) for i in range(9) for j in range(9 - i)]); p = np.einsum('ij,tjk->tik', ba, T[(T[:, :, 1] < -1.72).all(1)]).reshape(-1, 3); xs = .905*np.sin(np.linspace(0, np.pi/2, 20)); y, z = [], []
    for x in xs: q = p[abs(abs(p[:, 0]) - x) < .03]; zz = q[:, 2].min(); b = q[q[:, 2] < zz + .035]; y.append(b[:, 1].min()); z.append(zz)
    li = lambda v: np.polyval(np.polyfit(xs**2, v, 4), xs**2); y, z = np.minimum(li(np.array(y)), np.array(y) + .004), li(np.array(z)); zl = z.min() + .35*(z - z.min()); X = np.r_[-xs[:0:-1], xs]; y, z, zl = [np.r_[v[:0:-1], v] for v in (y, z, zl)]; Q = Pieces(); s = np.clip((.905 - abs(X))/.10, 0, 1)**.5
    e_ = np.load(I + '/../3D/ext_elargisseur.npz'); F = np.concatenate([T[(T[:, :, 1] < -1.6).any(1)]] + [e_[k].astype(float) for k in e_.files if k.startswith('parechocs_L') and k.endswith('|p')]); hy, hz = [], []                                    # levre du pare-chocs au-dessus de chaque point : bord avant du dessous, la lame rentre 12 mm derriere et 5 mm dedans
    def dessous(x, v): q = rayon(F, (x, v, zl.min() - .05), (0, 0, 1))[0]; return np.inf if q is None else q[2]
    n = len(xs)
    for k in range(n):
        x = min(max(xs[k], .002), .893); y0 = y[n - 1 + k]; v = np.arange(y0 - .012, y0 + .085, .0015); h = np.array([dessous(x, q) for q in v]); g = [m for m in range(1, len(v)) if np.isfinite(h[m]) and h[m] < h[m - 1] - .004]; m = g[-1] if g else 0; hy.append(v[m] + (.012 if dessous(x, v[m] + .012) < h[m] + .012 else .006))
    hy = [float(np.median(hy[max(k - 1, 0):k + 2])) if 0 < k < n - 1 else hy[k] for k in range(n)]; hz = [dessous(min(max(xs[k], .002), .893), hy[k]) + .005 for k in range(n)]
    print('levre', np.round(hy, 3).tolist(), np.round(hz, 3).tolist()); hy, hz = [np.r_[np.array(v)[:0:-1], v] for v in (hy, hz)]
    g = np.array([np.stack((X, hy, hz), 1)] + [np.stack((X, y + dy + (1 - s)*.02, zl + dz), 1) for dy, dz in ((-.005, .012), (-.007, -.018), (-.022, -.024), (-.026, -.029), (-.021, -.034), (.140, -.030))]); Q.grille(g[::-1], 'noir', 'lame', False, None)      # sens : faces vers l'avant et vers le sol
    for e, d in ((0, -1), (-1, 1)): b = g[:, e]; Q.eventail(np.r_[b, [[b[0, 0], b[0, 1] + .05, dessous(.893, b[0, 1] + .05) if np.isfinite(dessous(.893, b[0, 1] + .05)) else b[0, 2]]]], 'noir', 'lame', ('dir', (d, 0, 0)))
    print('lame : bas a %.0f mm du sol' % ((zl.min() - .034)*1000)); return Q
VIT = {'av': dict(o=(-.62, .88), v0=.012), 'ar': dict(o=(.33, .97), v0=.50)}; PXM = 1000.                          # planche des vitres : 1 pixel = 1 mm
def vitre(G, n, lot, coins, nu, nv, Q, z):
    T = G[n][0][1].reshape(-1, 3, 3); T = T[T[:, :, 0].max(1) > .3]; bas, haut = [lambda s, c=c: np.array([np.interp(s, np.linspace(0, 1, len(c)), np.array(c)[:, k]) for k in (0, 1)]).T for c in coins]; s, t = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); a, b = bas(s), haut(s); g = a[:, None]*(1 - t[None, :, None]) + b[:, None]*t[None, :, None]; ce = g.mean((0, 1)); X = np.zeros(g.shape[:2])
    for i in range(nu + 1):
        for j in range(nv + 1):
            q = next((r for k in (1, .99, .975, .95, .9, .8) for r in [rayon(T, (2, *(ce + (g[i, j] - ce)*k)), (-1, 0, 0))[0]] if r is not None)); X[i, j] = q[0]
    X = X - .0005; Q.grille(np.concatenate((X[..., None], g), 2), 'plexi', z, False, ('dir', (1, 0, 0)), uvv(lot, g)); return lambda y, zz: rayon(T, (2, y, zz), (-1, 0, 0))
def uvv(lot, g): d = VIT[lot]; return np.stack(((g[..., 0] - d['o'][0])*PXM/1024, d['v0'] + (g[..., 1] - d['o'][1])*PXM/1024), -1)
TRAPPE = arrondi([(-.215, 1.002), (-.062, 1.013), (-.014, 1.141), (-.167, 1.130)], .008, 2)   # ouverture 153 x 128 mm en parallelogramme (kit WRC/R5) ; le panneau affleure et coulisse vers l'arriere
def vitres(G):
    Q = Pieces(); f = vitre(G, 'vivace_doorglass_FL', 'av', ([(-.592, .908), (-.40, .933), (-.21, .954), (-.02, .972), (.185, .989)], [(-.538, 1.113), (-.40, 1.187), (-.21, 1.265), (.03, 1.322), (.281, 1.336)]), 9, 5, Q, 'vitre_av')
    r = vitre(G, 'vivace_doorglass_RL', 'ar', ([(.355, 1.001), (.55, 1.010), (.919, 1.033)], [(.398, 1.340), (.66, 1.337), (.959, 1.322)]), 6, 5, Q, 'vitre_ar'); vitre(G, 'vivace_doorglass_RL', 'ar', ([(.939, 1.036), (1.035, 1.058), (1.090, 1.094), (1.117, 1.148)], [(.976, 1.321), (1.022, 1.317), (1.065, 1.243), (1.112, 1.190)]), 3, 3, Q, 'custode')
    c = TRAPPE.mean(0); e = uni(np.array((.153, .011))); up = np.array((-e[1], e[0])); X = lambda p, d: np.r_[f(p[0], p[1])[0][0] + d, p]; k_ = np.array((.95, .30)); acier = np.array((.95, .37))
    P0 = np.array([(-.215, 1.002), (-.062, 1.013), (-.014, 1.141), (-.167, 1.130)]); co = c + (P0 - c)*(1 - .0035/.075); m = np.array([[X((co[0]*(1-a) + co[1]*a)*(1-b) + (co[3]*(1-a) + co[2]*a)*b, -.0004) for a in (0, .5, 1)] for b in (0, .5, 1)]); uvp = np.array([[(.905 + .045*i, .02 + .075*j) for i in range(3)] for j in range(3)]); Q.grille(m, 'plexi', 'panneau', False, ('dir', (1, 0, 0)), uvp)
    for s, (a0, b0) in ((-1, (co[0], co[1])), (1, (co[3], co[2]))):                       # rails ronds transparents, visses, prolonges d'une longueur vers l'arriere
        d0, d1 = a0 - e*.012 + up*s*.0075, a0 + e*.320 + up*s*.0075; h = np.linspace(0, np.pi, 5); lg = [d0*(1-q) + d1*q for q in np.linspace(0, 1, 5)]
        g = np.array([[X(p + up*.0052*np.cos(q), -.0006 + .0062*np.sin(q)) for p in lg] for q in h]); Q.grille(g, 'plexi', 'rail%d' % s, False, ('dir', (1, 0, 0)), np.full((5, 5, 2), k_))
        for q in (.02, .27, .52, .98):                                                   # vis inox
            p = d0*(1-q) + d1*q; t_ = np.linspace(0, 2*np.pi, 7)[:-1]; o = np.array([X(p + np.array((np.cos(w), np.sin(w)))*.0058, .0040) for w in t_]); o2 = np.array([X(p + np.array((np.cos(w), np.sin(w)))*.0045, .0080) for w in t_]); Q.grille(np.array([o, o2]), 'plexi', 'vis%d%.2f' % (s, q), True, ('hors', X(p, 0)), np.full((2, 6, 2), acier)); Q.pose(np.array([[o2[0], o2[w], o2[w+1]] for w in range(1, 5)]), 'plexi', 'vis%d%.2f' % (s, q), ('dir', (1, 0, 0)), np.full((4, 3, 2), acier))
    p = (co[1] + co[2])/2 - e*.026; a = np.linspace(0, 2*np.pi, 9)[:-1]; B = [np.array([X(p + e*.0085*np.cos(w)*k + up*.0165*np.sin(w)*k, d) for w in a]) for k, d in ((1.15, 0), (1., .0075), (.6, .009))]; Q.grille(np.array(B), 'plexi', 'loquet', True, ('hors', X(p, -.02)), np.full((3, 8, 2), acier)); Q.pose(np.array([[B[2][0], B[2][i], B[2][i+1]] for i in range(1, 7)]), 'plexi', 'loquet', ('dir', (1, 0, 0)), np.full((6, 3, 2), acier)); return Q
def arriere(G, K):
    """bouclier de la S garde au-dessus de z .56 ; dessous, notre dessin : deux jambes peintes d'un seul tenant avec les elargisseurs, insert noir en trapeze, une seule sortie"""
    import ext_elargisseur as EL
    A, mt = attributs(G, 'vivace_bumper_wide_R'); bo = EL.Bouclier(G); g = bo.grille(EL.RANGS); g = np.concatenate((g, bo.grille([(.250, -.080)])), 0); V = Pieces(); V.grille(g[:-1], 'peinture', 'bas', False, ('hors', (0, 1.6, .4))); V.grille(g[-2:], 'peinture', 'dessous', False, ('dir', (0, 0, -1))); P, N, U, _, _ = V.fin(38); nn = bo.normales(); nn = np.concatenate((nn[:, :0:-1]*[-1, 1, 1], nn), 1); ds = N[:, :, 2] < -.8
    for c, m in zip(g[:-1].reshape(-1, 3), nn.reshape(-1, 3)): N[(np.linalg.norm(P - c, axis=2) < 1e-5) & ~ds] = m                 # meme reflet que la tole a la jonction
    B = np.concatenate((P, N, U), 2); tr = np.array([(-.735, .245), (-.655, .355), (-.647, .366), (-.632, .372), (.632, .372), (.647, .366), (.655, .355), (.735, .245)]); T = B[:, :, :3]
    li = np.concatenate([np.stack([np.linspace(a[k], b[k], 15 if abs(a[0] - b[0]) > 1 else 2 if np.hypot(*(a - b)) < .03 else 4)[:-1] for k in (0, 1)], 1) for a, b in zip(tr[:-1], tr[1:])] + [tr[-1:]]); y = np.array([(lambda q: np.nan if q is None else q[1])(rayon(T, (x, 3, max(z, .2455)), (0, -1, 0))[0]) for x, z in li]); k = ~np.isnan(y); y = np.interp(np.arange(len(y)), np.where(k)[0], y[k])
    Q = Pieces(); e = np.stack((li[:, 0], y, li[:, 1]), 1); Q.grille(np.array([e, e - [0, .034, 0]]), 'peinture', 'tranche', False, ('vers', (0, 2.0, .22))); K['bouclier'].append(Q)
    Bp = decoupe(B, np.concatenate((tr[::-1], [(-.735, .10), (.735, .10)])), [0, 2]); V = Pieces(); V.tri(Bp[:, :, :3], 'peinture', 'jambes', Bp[:, :, 3:6], Bp[:, :, 6:]); K['bouclier'].append(V)
    S = bo.grille([(.395, -.016), (.335, -.018), (.292, -.027), (.281, -.027), (.268, -.019), (.244, -.019), (.216, -.028), (.202, -.046), (.207, -.150)]); re = np.clip((abs(S[4:5, :, 0]) - .69)/.09, 0, 1)**2; S[5:, :, 2] += re*np.clip(.252 - S[5:, :, 2], 0, 1); S = np.concatenate((S[:, :1] + [[.09, -.01, 0]], S, S[:, -1:] - [[.09, .01, 0]]), 1); V = Pieces(); V.grille(S, 'noir', 'bas', False, ('hors', (0, 1.6, .31))); P, N, U, _, _ = V.fin(38); B = np.concatenate((P, N, U), 2)
    a = np.linspace(-.35, np.pi + .35, 13); arc = np.stack((POT[0] + RN*np.cos(a), POT[1] + RN*np.sin(a)), 1); cut = np.concatenate((arc, [(arc[-1, 0], .05), (arc[0, 0], .05)])); gd = lambda c: c[:, 1] > 1.80
    fl = np.array([(1.50, 0), (1.9275, 0), (1.9275, .560), (1.9150, .635), (1.8915, .710), (1.8575, .778), (1.838, .806), (1.50, .790)]); Ac = [bo.souder(decoupe(decoupe(A[mt == m], fl, [1, 2]), np.array([(-.97, 0), (.97, 0), (.97, EL.ZH), (-.97, EL.ZH)]), [0, 2])) for m in np.unique(mt)]; Bc = decoupe(B, cut, [0, 2], gd); L = B[:, :, :3]; Q = Pieces(); bord = []
    for p in arc: h = [r[1] for d in (.004, .010, .018) for r in [rayon(L, (POT[0] + (p[0] - POT[0])*(1 + d/RN), 3, POT[1] + (p[1] - POT[1])*(1 + d/RN)), (0, -1, 0))[0]] if r is not None and r[1] > 1.85]; bord.append(max(h) if h else np.nan)
    bord = np.array(bord); k = ~np.isnan(bord); bord = np.full(len(bord), np.nanmax(bord) - .006); R = lambda d, dy: np.stack((POT[0] + (RN + d)*np.cos(a), bord + dy, POT[1] + (RN + d)*np.sin(a)), 1)
    Q.grille(np.array([R(.014, -.055), R(.012, .0005), R(.009, .0035), R(.001, .0045), R(-.003, .000)]), 'noir', 'tour_pot', False, ('dir', (0, 1, 0))); Q.grille(np.array([R(-.003, .000), R(-.003, -.085)]), 'noir', 'tour_pot', False, ('vers', (POT[0], 2.02, POT[1])))
    V = Pieces(); V.tri(Bc[:, :, :3], 'noir', 'bas', Bc[:, :, 3:6], Bc[:, :, 6:]); K['bas_arriere'] += [V, Q]; print('pare-chocs arriere %d -> %d triangles, bas du plastique noir a %.0f mm du sol, bout du pot a %.0f mm devant le bord' % (len(A), sum(map(len, Ac)), B[:, :, 2].min()*1000, (bord.mean() - 2.044)*1000)); return list(zip(np.unique(mt), Ac))
def fausse_grille(U): m = U.reshape(-1, 3, 2).mean(1); return (m[:, 0] > .493) & (m[:, 0] < .517) & (m[:, 1] > .70) & (m[:, 1] < .794)      # relief en nid d'abeille sous les phares, dans la planche du jeu
def lisse_grille(D):                                                                     # fausse grille d'angle du pare-chocs avant rebouchee (le pilote d'essai, 28/12) : meme reflet que la tole autour, les UV sont refaites dans ext_uv.py
    k = 'tole_bumper_wide_F|peinture|'; P, N = D[k + 'p'], D[k + 'n'].copy(); g = fausse_grille(D[k + 'u']); dehors = D[k + 'u'].reshape(-1, 3, 2)[..., 0].max(1) > .012; S = {}
    for i in np.where(dehors)[0]:
        for j in range(3): S.setdefault(tuple(np.round(P[i, j], 4)), []).append((i, j))
    n = 0
    for v in S.values():
        if len({bool(g[i]) for i, _ in v}) == 2: m = np.mean([N[q] for q in v], 0); m /= np.linalg.norm(m); n += 1; [N.__setitem__(q, m) for q in v if N[q] @ m > .94]
    D[k + 'n'] = N; print('fausse grille : %d triangles, %d points de bord lisses' % (g.sum(), n)); assert g.sum() == 98
if __name__ == '__main__':
    G = pickle.load(open(DAE, 'rb')); K = {k: [] for k in BUDGET}; D = {}; T = {}
    H = capot(G, K); PC = arriere(G, K); Hp, Hn = H[:, :, :3], H[:, :, 3:6]; o, n = rayon(Hp, (.440, -1.860, 1.5), (0, 0, -1), Hn); K['attaches'].append(attache(Hp, Hn, o, n, np.array((-.10, -1., 0))))
    A, _ = attributs(G, 'vivace_tailgate_a'); o, n = rayon(A[:, :, :3], (.455, 3, .762), (0, -1, 0), A[:, :, 3:6]); print('attache coffre', o.round(3), n.round(2)); K['attaches'].append(attache(A[:, :, :3], A[:, :, 3:6], o, n, np.array((1., 0, .04)))); K['lame'].append(lame(G)); R, sf = retro(G); K['toit'].append(prise_toit(G)); K['retros'] += [R, retro(G, -1)[0]]; print('miroir %.0f cm2 (90 au moins)' % sf); K['vitres'].append(vitres(G)); K['levage'].append(levage())
    for k, L in K.items():
        c = 0
        for i, q in enumerate(L):
            P, N, U, M, Z = q.fin()
            for cote in ('LR'[i],) if k == 'retros' else ('L', 'R') if k not in ('bas_arriere', 'lame', 'bouclier', 'toit') else ('C',):
                p, nn, u = (P, N, U) if cote != 'R' else ((P*[-1, 1, 1])[:, ::-1], (N*[-1, 1, 1])[:, ::-1], U[:, ::-1]); c += len(p)
                for m in np.unique(M): w = M == m; D['%s%d_%s|%s|p' % (k, i, cote, m)], D['%s%d_%s|%s|n' % (k, i, cote, m)], D['%s%d_%s|%s|u' % (k, i, cote, m)] = p[w].astype(np.float32), nn[w].astype(np.float32), u[w].astype(np.float32)
        T[k] = c; print('%-12s %4d triangles, budget %d %s' % (k, c, BUDGET[k], '' if c <= BUDGET[k] else 'TROP'))
    JO = np.array([(.7930, 1.8573, .779), (.7832, 1.8638, .797), (.7760, 1.8710, .811), (.7590, 1.8830, .840)]); JT_, JN = np.array((-.6, .8, 0)), np.array((.8, .6, 0))   # suite du joint d'aile jusqu'au feu : le bord du pare-chocs recule de 3,5 mm, fond noir
    def recoud(a):                                                                       # un point pose au milieu d'une arete voisine : on coupe le triangle la, sinon la tole s'ouvre quand le point bouge
        a = list(a); p_ = np.concatenate(a)[:, :3]; p_ = np.unique(p_[np.linalg.norm(p_*[0, 1, 1] - (0, 1.87, .79), axis=1) < .05].round(6), axis=0); i = nb = 0
        while i < len(a):
            q = a[i]
            for j in range(3):
                b, c = q[j], q[(j + 1) % 3]; l = c[:3] - b[:3]; w = ((p_ - b[:3]) @ l)/max(l @ l, 1e-12); e = np.linalg.norm(b[:3] + w[:, None]*l - p_, axis=1); k = np.where((e < 2e-4) & (w*np.linalg.norm(l) > 1e-3) & ((1 - w)*np.linalg.norm(l) > 1e-3))[0]
                if len(k): m = b + (c - b)*w[k[0]]; m[:3] = p_[k[0]]; u, v = q.copy(), q.copy(); u[(j + 1) % 3] = m; v[j] = m; a[i] = u; a.append(v); nb += 1; i -= 1; break
            i += 1
        print('  joint sous le feu : %d aretes recousues' % nb); return np.array(a)
    PC = [(q_, recoud(np.array(a, float)) if q_ == 'vivace' else a) for q_, a in PC]
    for q_, a in PC:
        if q_ != 'vivace': continue
        v_ = a.reshape(-1, a.shape[2])
        for s_ in (1, -1):
            e_ = np.min([np.linalg.norm(v_[:, None, :3]*[s_, 1, 1] - (JO[:-1] + (JO[1:] - JO[:-1])*w_), axis=2).min(1) for w_ in np.linspace(0, 1, 21)], axis=0); k_ = e_ < .012; v_[k_, :3] += (.0035*np.clip((.012 - e_[k_])/.009, 0, 1))[:, None]*JT_*[s_, 1, 1]; print('  joint sous le feu : %d sommets recules' % k_.sum())
    JP = np.stack((JO - JN*.0006 - JT_*.0005, JO - JN*.0006 + JT_*.0045), 1); JQ = np.array([[(i_, 0), (i_, 1), (i_+1, 1)] for i_ in range(3)] + [[(i_, 0), (i_+1, 1), (i_+1, 0)] for i_ in range(3)]); JP = JP[JQ[..., 0], JQ[..., 1]]; f_ = (np.cross(JP[:, 1] - JP[:, 0], JP[:, 2] - JP[:, 0]) @ JN) < 0; JP[f_] = JP[f_][:, ::-1]
    for c_, P_, N_ in (('L', JP, np.broadcast_to(JN, JP.shape)), ('R', (JP*[-1, 1, 1])[:, ::-1], np.broadcast_to(JN*[-1, 1, 1], JP.shape))): D['joint_%s|noir|p' % c_], D['joint_%s|noir|n' % c_], D['joint_%s|noir|u' % c_] = P_.astype(np.float32), N_.astype(np.float32), P_[..., 1:].astype(np.float32)
    for n, a in [('capot', H), ('bas_caisse_L', bas_caisse(G, 'L')), ('bas_caisse_R', bas_caisse(G, 'R')), *toles(G)] + [('parechocs_ar_' + m, a) for m, a in PC]: m = 'noir' if 'light' in n else 'peinture'; D[n + '|%s|p' % m], D[n + '|%s|n' % m], D[n + '|%s|u' % m] = [a[:, :, i].astype(np.float32) for i in (slice(0, 3), slice(3, 6), slice(6, 8))]
    print('total de nos pieces', sum(T.values()), 'sur', sum(BUDGET.values())); lisse_grille(D); np.savez(I + '/../3D/ext_pieces.npz', **D)
