# Rampe de phares, capot n°2 (attaches) et ecopes de frein avant et arriere.   python Outils/ext_rampe.py -> 3D/ext_rampe.npz, puis ext_rampe_cuisson.py, ext_rampe_textures.py, ext_rampe_jeu.py, ext_rampe_controle.py
# Ne modifie aucun fichier de la session Exterieur : lit ext_pieces.npz et ext_uv.npz, ecrit dans des fichiers a part.
# Regles (FIA annexe J, article 261) : rampe symetrique, hors de la carrosserie, sous le bas du pare-brise vu de face, sans aretes vives ni effet aero ; un seul conduit par frein, section d'un rond de 102 mm au plus.
# References : coque carbone a quatre blocs LED du commerce pour Skoda R5 (References/rampe_phares), fiche "Exterior I" de la Fabia RS Rally2 pour les prises d'air de frein.
# Cotes des vrais blocs du commerce : 315 x 63 mm sur le capot, 204 x 64 x 68 mm (670 g) dans les angles ; les notres sur le capot font 85 % de cette taille, a l'echelle du capot de la Vivace.
# Phares d'angle verticaux : montage vu sur une Fiesta R5 de nuit (cp_universal-corner-light-mount), quatre tirants et pattes comme cp_single_lamp_mount.
# Suppose : blocs LED de 268 x 52 mm, masse de la rampe 6 kg, ecopes de moyeu arriere (aucune photo trouvee).
import os, sys, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); from ext_pieces import Pieces, rayon, decoupe, arrondi, subdivise, rentre, uni
R = I + '/../3D/'; BUDGET = {'rampe': 2900, 'attaches': 260, 'conduits': 1200, 'moyeux': 640, 'angles': 1000}
E = np.load(R + 'ext_pieces.npz'); UV = np.load(R + 'ext_uv.npz')
CAP, CAPN = [E['capot|peinture|' + c].astype(float) for c in 'pn']; BUM, BUMN = [np.concatenate([E['tole_%s|peinture|%s' % (n, c)] for n in ('bumper_wide_F',)]).astype(float) for c in 'pn']
def hz(x, y):                                                                             # hauteur de la tole du capot (nan devant le bord)
    p, _ = rayon(CAP, (x, y, 1.5), (0, 0, -1)); return np.nan if p is None else p[2]
# ------------------------------------------------------------------ rampe
BIAIS = .10                                                                               # chaque moitie file en arriere avec le bord du capot : 30 mm a 300 mm du centre
YB, YH = -2.133, -2.056; XI, XO = .020, .302; BAS, MIL, HAUT = .792, .859, .933; RC = .012  # faces des deux etages, largeur d'une moitie, hauteurs
yv = lambda x, y: y + BIAIS*abs(x)
def fond(x, y, h=.0025):                                                                   # pose sur le capot ; devant le bord, dessous plat a BAS
    z = hz(x, yv(x, y)); return BAS if np.isnan(z) else max(z + h, BAS if y < YH - 1e-6 else 0)
def section(y, T, F, xt, xf, rab):                                                         # coupe d'une moitie, du centre vers l'exterieur
    r = min(RC, max(T - F, 0)*.42); k = .293*r; c = .0035*min(1, (T - F)/.03)*min(1, max(rab - .05, 0)*2); B = lambda x: fond(x, y)
    P = [(0, F), (XI - .007, F), (XI, F + min(.007, (T - F)*.3)), (XI, T - r), (XI + k, T - k), (XI + r, T), ((XI + xt)/2, T + c), (xt - r, T), (xt - k, T - k), (xt, T - r)]
    b = B(xf); h = max(P[-1][1] - b, 0); P += [((xt*.45 + xf*.55), b + h*.38), (xf - .006*rab, b + min(.010, h*.2)*rab + .0005), (xf + .003*rab, B(xf + .003*rab) + .0012*rab), (xf + .019*rab, B(xf + .019*rab) + .0010*rab), (xf + .0195*rab, B(xf + .0195*rab) - .0022*rab)]
    return np.array([(x, yv(x, y), z) for x, z in P])
def rond(x0, x1, z0, z1, r, rb=None, n=3):                                                 # rectangle a coins ronds, sens direct vu de face, coins : bas gauche, bas droit, haut droit, haut gauche
    rb = r if rb is None else rb; O = []
    for (cx, cz, a), q in zip(((x0, z0, 180), (x1, z0, 270), (x1, z1, 0), (x0, z1, 90)), (rb, rb, r, r)):
        for t in np.radians(a + np.linspace(0, 90, n)): O.append((cx + (q if cx == x0 else -q) + q*np.cos(t), cz + (q if cz == z0 else -q) + q*np.sin(t)))
    return np.array(O)
def anneau(P, y): return np.stack((P[:, 0], yv(P[:, 0], y), P[:, 1]), 1)
def rampe():
    Q = Pieces()
    # coque : bas = etage du bas, haut = etage du haut puis carenage jusqu'au capot
    f = lambda y: fond(0, y) if y > YH else BAS
    basse = [section(YB + .003, MIL, BAS + .020, XO, XO, 0), section(-2.095, MIL + .001, BAS + .024, XO, XO, 0), section(YH + .0045, MIL + .001, f(YH + .005) + .034, XO, XO, .02)]
    haute = [section(y, T, f(y) + d, xt, xf, rab) for y, T, d, xt, xf, rab in ((YH + .003, HAUT, .036, XO, XO + .001, .05), (-2.025, HAUT + .001, .036, XO, .306, .5), (-1.985, HAUT + .0015, .034, XO - .001, .314, 1), (-1.93, HAUT - .001, .031, XO - .005, .326, 1), (-1.87, .9265, .026, .293, .337, 1), (-1.81, .9185, .019, .285, .343, 1), (-1.765, .9105, .012, .272, .337, 1), (-1.738, .9040, .0065, .255, .320, 1))]
    fin_ = haute[-1].copy(); fin_[:, 0] *= .955; fin_[:, 1] += .020; fin_[:, 2] = [hz(x, y) + .001 for x, y in fin_[:, :2]]; haute.append(fin_)
    for L in (basse, haute): g = np.array(L); Q.grille(g, 'carbon', 'coque', vers=('hors', (.16, -1.95, .70)))
    # parois internes tournees vers le couloir central : le sens "hors" les met a l'envers
    P = Q.P; 
    for a in P:
        c = a.mean(1); n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); m = (c[:, 0] < XI + .0045) & (abs(n[:, 0]) > abs(n[:, 2])) & (n[:, 0] > 0); a[m] = a[m][:, ::-1]
    # facades : anneau arrondi, retour vers l'interieur
    LOG = []
    for y, z0, z1, rb in ((YB, BAS, MIL, RC), (YH, MIL - .001, HAUT, .003)):
        o = rond(XI, XO, z0, z1, RC, rb); w = (XI + .007, XO - .007, z0 + (.007 if rb == RC else .008), z1 - .007); q = lambda d, r: rond(w[0] - d, w[1] + d, w[2] - d, w[3] + d, r)
        Q.grille(np.array([anneau(o, y + .003), anneau(q(.0045, .010), y), anneau(q(.0015, .0085), y), anneau(q(0, .007), y + .003), anneau(q(0, .007), y + .020)]), 'carbon', 'coque', True, ('vers', ((XI + XO)/2, y - .02 , (z0 + z1)/2))); LOG.append((y, w))
    # avant du couloir central et dessous plat
    a = basse[0]; Q.pose(np.array([[(0, a[0, 1], BAS), (XI, a[2, 1], BAS + .003), a[2]], [(0, a[0, 1], BAS), a[2], a[1]], [(0, a[0, 1], BAS), a[1], a[0]]]), 'carbon', 'coque', ('dir', (0, -1, 0)))
    xs = [0, .10, .20, XO - .012]; bord = []
    for x in xs:
        ys = np.arange(yv(x, YB), yv(x, YH) + .06, .002); z = [hz(x, y) for y in ys]; bord.append(next(y for y, h in zip(ys, z) if h == h and h > BAS - .012) - .001)
    Q.grille(np.array([[(x, yv(x, YB) + .004, BAS) for x in xs], [(x, y, BAS) for x, y in zip(xs, bord)]]), 'carbon', 'coque', vers=('dir', (0, 0, -1)))
    # blocs LED : cadre, six cuvettes par bloc, glace
    for y, (x0, x1, z0, z1) in LOG:
        j = .0008; x0, x1, z0, z1 = x0 + j, x1 - j, z0 + j, z1 - j; o = lambda d, r: rond(x0 + d, x1 - d, z0 + d, z1 - d, r)
        Q.grille(np.array([anneau(o(0, .0065), y + .016), anneau(o(0, .0065), y + .0065), anneau(o(.0012, .006), y + .005), anneau(o(.0042, .004), y + .005), anneau(o(.0048, .0036), y + .009)]), 'quinc', 'bloc', True, ('dir', (0, -1, 0)))
        P_ = Q.P[-1]; n = np.cross(P_[:, 1] - P_[:, 0], P_[:, 2] - P_[:, 0]); c = P_.mean(1); lat = abs(n[:, 1]) < .5*np.linalg.norm(n, axis=1); dv = c - ((x0 + x1)/2, 0, (z0 + z1)/2); ext = (c[:, 1] - BIAIS*c[:, 0] < y + .0045 + .012) & lat; s = np.where(c[:, 1] - BIAIS*c[:, 0] > y + .0068, 1, -1); prox = np.minimum(abs(c[:, 2] - z0), abs(c[:, 2] - z1)) < .0009; prox |= np.minimum(abs(c[:, 0] - x0), abs(c[:, 0] - x1)) < .0009
        m = lat & ((n*dv*[1, 0, 1]).sum(1)*np.where(prox, 1, -1) < 0); P_[m] = P_[m][:, ::-1]
        g0, g1, h0, h1 = x0 + .0046, x1 - .0046, z0 + .0046, z1 - .0046; pas = (g1 - g0)/6
        for i in range(6):
            a, b = g0 + i*pas, g0 + (i + 1)*pas; mx, mz = (a + b)/2, (h0 + h1)/2; ch = lambda sx, sz, r: np.array([(mx + (1 if q[0] > .5 else -1)*sx - (q[2])*r*(1 if q[0] > .5 else -1), mz + (1 if q[1] > .5 else -1)*sz - q[3]*r*(1 if q[1] > .5 else -1)) for q in ((0, 0, 0, 1), (0, 0, 1, 0), (1, 0, 1, 0), (1, 0, 0, 1), (1, 1, 0, 1), (1, 1, 1, 0), (0, 1, 1, 0), (0, 1, 0, 1))])
            S = [anneau(ch((b - a)/2, (h1 - h0)/2, .0012), y + .0092), anneau(ch((b - a)/2*.86, (h1 - h0)/2*.84, .007), y + .017), anneau(ch((b - a)/2*.40, (h1 - h0)/2*.38, .005), y + .027)]
            Q.grille(np.array(S), 'chrome', 'cuve%d' % (i % 2), True, ('vers', (mx, yv(mx, y - .05), mz))); Q.eventail(S[-1], 'led', 'led', ('dir', (0, -1, 0)))
        v = anneau(o(.0044, .0038), y + .0072); Q.eventail(v, 'verre', 'verre', ('dir', (0, -1, 0)))
    # reglage du site : vis a six pans et rondelle sur le flanc de chaque bloc, biellette vers le capot
    for y, z in ((-2.100, .826), (-2.020, .900)): disque(Q, (XO - .0005, yv(XO, y), z), (1, 0, 0), ((.0098, .0004), (.0098, .0022), (.0064, .0023), (.0062, .0078)), 6 if False else 8)
    A, B = np.array((XO + .0075, yv(XO, -2.100), .826)), CHAPE + np.array((0, 0, .013)); tube(Q, [A, B], .0036, 'quinc', 'biellette', 6)
    for c, n in ((A, (1, 0, 0)), (B, (1, .1, 0))): boule(Q, c, .0072, 'quinc', 'rotule')
    # faisceau : sort du carenage, plonge dans la prise du capot (moitie gauche de la gaine, l'autre est son miroir)
    return Q
def faisceau():
    Q = Pieces(); y0, y1 = -1.757, PRISE[1]; z = lambda y, h: hz(0, y) + h; tube(Q, [(0, y0, z(y0, .0050)), (0, -1.728, z(-1.728, .0065)), (0, -1.706, z(-1.706, .0085)), (0, y1 - .004, z(y1, .0085))], .0050, 'quinc', 'gaine', 7); return Q
def tube(Q, C, r, m, z, n):
    C = np.asarray(C, float); G = []; T = uni(np.gradient(C, axis=0)); a = uni(np.cross(T[0], (0, .3, 1.)));
    for c, t in zip(C, T): a = uni(a - t*(a @ t)); b = np.cross(t, a); s = np.linspace(0, 2*np.pi, n, False); G.append(c + r*(np.cos(s)[:, None]*a + np.sin(s)[:, None]*b))
    for i in range(len(G) - 1): Q.grille(np.array(G[i:i+2]), m, z, True, ('hors', (C[i] + C[i+1])/2))
def repere(n): n = uni(np.asarray(n, float)); a = uni(np.cross(n, (0, 1., .2) if abs(n[1]) < .8 else (1., 0, 0))); return n, a, np.cross(n, a)
def disque(Q, o, n, prof, N, m='quinc', z='vis'):                                          # petite piece tournee : (rayon, hauteur) ..., fermee dessus
    n, a, b = repere(n); s = np.linspace(0, 2*np.pi, N, False); G = [np.asarray(o) + h*n + r*(np.cos(s)[:, None]*a + np.sin(s)[:, None]*b) for r, h in prof]
    for g0, g1 in zip(G[:-1], G[1:]): Q.grille(np.array([g0, g1]), m, z, True, ('hors', np.asarray(o) - n*.02))
    Q.eventail(G[-1], m, z, ('dir', n))
def boule(Q, c, r, m, z):
    G = [np.asarray(c) + r*np.stack((np.cos(np.arange(6)*np.pi/3)*np.cos(l), np.sin(np.arange(6)*np.pi/3)*np.cos(l), np.full(6, np.sin(l))), 1) for l in (-1.15, 0, 1.15)]; Q.grille(np.array(G), m, z, True, ('hors', c)); [Q.eventail(g, m, z, ('dir', (0, 0, s))) for g, s in ((G[0], -1), (G[2], 1))]
# ------------------------------------------------------------------ capot n°2 : ce qui reste sur le capot quand la rampe est demontee
CHAPE = np.array((.388, -1.985, 0.)); CHAPE[2] = hz(*CHAPE[:2]); PRISE = (0., -1.672); QUART = ((.095, -1.7335), (.235, -1.7195))
def nor(x, y): return rayon(CAP, (x, y, 1.5), (0, 0, -1), CAPN)[1]
def attaches():
    Q = Pieces()
    n = nor(*CHAPE[:2]); disque(Q, CHAPE, n, ((.0142, -.0030), (.0138, .0022)), 10, z='platine')      # chape de la biellette : platine ronde, deux joues
    for s in (-1, 1):
        x = CHAPE[0] + s*.0095; p = np.array([(-.009, .001), (.009, .001), (.0075, .015), (.003, .0195), (-.003, .0195), (-.0075, .015)]); g = [np.stack((np.full(6, x + e), CHAPE[1] + p[:, 0], CHAPE[2] + p[:, 1]), 1) for e in (-.0017, .0017)]
        Q.grille(np.array(g), 'quinc', 'joue', True, ('hors', (x, CHAPE[1], CHAPE[2] + .009))); [Q.eventail(h, 'quinc', 'joue', ('dir', (e, 0, 0))) for h, e in zip(g, (-1, 1))]
    return Q
def prise():
    Q = Pieces(); n = nor(*PRISE); o = np.array((*PRISE, hz(*PRISE))); disque(Q, o - n*.0005, n, ((.0190, 0), (.0185, .0024), (.0140, .0028), (.0132, .0150), (.0115, .0165)), 10, z='prise'); return Q
# ------------------------------------------------------------------ ecopes de frein avant : ouverture dans la zone noire du pare-chocs, conduit rond jusqu'au passage de roue
TROU = subdivise(arrondi([(.598, .318), (.724, .316), (.746, .452), (.566, .438)], [.030, .028, .036, .036], 5), .062)   # x, z ; bord interieur parallele au bas de la calandre
RT = .0505                                                                                # rond de 101 mm : la regle en autorise 102
def peau(x, z):
    p, n = rayon(BUM, (x, -2.6, z), (0, 1, 0), BUMN); assert p is not None, (x, z); return p, n
def dirige(Q, i, C):                                                                       # nappe : faces tournees vers la ligne C (interieur) ou dehors
    pass
def ligne(B, d, h):                                                                        # contour rentre de d, enfonce de h sous la peau ; points et normales de la peau
    o, m = [], []
    for x, z in rentre(B, -d): p, nn = peau(x, z); o.append(p - nn*h); m.append(nn)
    return np.array(o), np.array(m)
def rebord(s, S9):                                                                        # bord roule du pare-chocs, 9 mm de rayon, peint et livree suivie : sans piece rapportee
    A, n = TROU, len(TROU); L = [ligne(A, *q) for q in ((-.0006, -.00005), (.0045, .0012), (.0078, .0045), (.0090, .0125))]; G = np.array([l[0] for l in L]); c = G.mean((0, 1)); t = np.roll(G, -1, 1) - np.roll(G, 1, 1); e = np.concatenate((G[1:2] - G[:1], G[2:] - G[:-2], G[3:] - G[2:3])); N = uni(np.cross(t, e)); N[0] = L[0][1]
    N[1:] *= np.sign((N[1:]*(c + [0, -.03, 0] - G[1:])).sum(-1, keepdims=True)); T = S9[:, :, :3]*[s, 1, 1]
    def uv(p):
        a, b, c_ = T[:, 0][:, [0, 2]], T[:, 1][:, [0, 2]], T[:, 2][:, [0, 2]]; q = p[[0, 2]]; x2 = lambda i, j: i[..., 0]*j[..., 1] - i[..., 1]*j[..., 0]; d = x2(b - a, c_ - a); d = np.where(abs(d) < 1e-12, np.nan, d); v = x2(q - a, c_ - a)/d; w = x2(b - a, q - a)/d; m = np.nanargmax(np.minimum(np.minimum(v, w), 1 - v - w)); return S9[m, 0, 6:]*(1 - v[m] - w[m]) + S9[m, 1, 6:]*v[m] + S9[m, 2, 6:]*w[m]
    U0 = np.array([uv(p) for p in ligne(A, -.0030, 0)[0]]); U1 = np.array([uv(p) for p in ligne(A, -.0060, 0)[0]]); V = np.concatenate((G*[s, 1, 1], N*[s, 1, 1], np.array([U0 + (U0 - U1)*k for k in (0, 2.4, 3.6, 5.5)])), 2); O = []
    for i in range(3):
        for j in range(n): k = (j + 1) % n; O += [(V[i, j], V[i, k], V[i+1, k]), (V[i, j], V[i+1, k], V[i+1, j])]
    O = np.array(O); f = np.cross(O[:, 1, :3] - O[:, 0, :3], O[:, 2, :3] - O[:, 0, :3]); m = (f*O[:, :, 3:6].mean(1)).sum(1) < 0; O[m] = O[m][:, ::-1]; return O
def conduit():
    Q = Pieces(); B = TROU; n = len(B); c0 = B.mean(0)
    f = np.array([ligne(B, .0088, .012)[0]])[0]; ce = f.mean(0)
    g1 = np.array([(x, y + .020, z) for x, y, z in f]); an = np.arctan2(g1[:, 2] - g1[:, 2].mean(), (g1[:, 0] - g1[:, 0].mean())*.75)
    def cercle(o, d, r): d = uni(np.array(d, float)); a = uni(np.cross((0, 0, 1.), d)); a = a*np.sign(a[0]); b = np.cross(a, d); b = b*np.sign(b[2]); return np.array(o) + r*(np.cos(an)[:, None]*a + np.sin(an)[:, None]*b)
    D0, D1 = np.array((.6505, -1.845, .352)), np.array((.6550, -1.734, .334)); c1 = cercle(D0, D1 - D0, RT); c2 = cercle(D1, D1 - D0, RT); m1 = g1*.42 + c1*.58; m1[:, 1] = g1[:, 1]*.45 + c1[:, 1]*.55
    G = [f, g1, m1, c1, c2]
    for a, b in zip(G[:-1], G[1:]): Q.grille(np.array([a, b]), 'carbon', 'dedans', True, ('vers', (a.mean(0) + b.mean(0))/2))
    d = uni(D1 - D0); r = lambda o, q: cercle(o, D1 - D0, q); e1, e2, e3 = r(D1 + d*.0015, RT + .0018), r(D1, RT + .0035), r(D0 - d*.005, RT + .0035); m2 = g1*.42 + e3*.58; cc = m2.mean(0); m2 = cc + (m2 - cc)*1.035; m2[:, 1] = m1[:, 1]
    for a, b in ((c2, e1), (e1, e2)): Q.grille(np.array([a, b]), 'quinc', 'bout', True, ('dir', d))
    Q.grille(np.array([e2, e3]), 'quinc', 'gaine_', True, ('hors', (D0 + D1)/2))
    h = g1*.45 + m1*.55; k = h.mean(0); Q.pose(np.array([[k, h[i], h[(i+1) % n]] for i in range(n)]), 'maille', 'maille', ('dir', (0, -1, 0)), np.array([[k[[0, 2]], h[i][[0, 2]], h[(i+1) % n][[0, 2]]] for i in range(n)])/.024)
    s = abs(np.sum(B[:, 0]*np.roll(B[:, 1], -1) - np.roll(B[:, 0], -1)*B[:, 1]))/2*1e4; print('entree avant %.0f cm2 vue de face, conduit %.0f cm2 (81,7 permis)' % (s, np.pi*RT**2*1e4)); return Q, h
def pare_chocs():                                                                          # la tole ouverte, livree comprise
    k = 'tole_bumper_wide_F|peinture|'; A = np.concatenate([E[k + 'p'], E[k + 'n'], UV[k + 'u'], UV[k + 'v']], 2).astype(float); n0 = len(A)
    S9 = A.copy(); g = np.stack(np.meshgrid(np.arange(.54, .781, .01), np.arange(.29, .481, .01)), -1).reshape(-1, 2); gy = np.array([peau(*q)[0][1] for q in g])
    def dos(c): q = np.c_[abs(c[:, 0]), c[:, 2]]; k = ((q[:, None] - g)**2).sum(-1).argmin(1); return c[:, 1] > gy[k] + .0075      # la tole a une face interieure 13 mm derriere : ouverte plus large, elle ne se voit plus par le trou
    for s in (1, -1): A = decoupe(A, rentre(TROU, .014)*[s, 1], [0, 2], dos); A = decoupe(A, TROU*[s, 1], [0, 2], lambda c: ~dos(c))
    A = np.concatenate([A] + [rebord(s, S9[~dos(S9[:, :, :3].mean(1))]) for s in (1, -1)])
    print('pare-chocs %d -> %d triangles' % (n0, len(A))); return A
# ------------------------------------------------------------------ ecopes de moyeu : une bouche ovale, un coude, une sortie plate au centre du disque
def ovale(o, a, b, w, h, p=.88, n=10): t = np.linspace(0, 2*np.pi, n, False); f = lambda c: np.sign(c)*abs(c)**p; return np.array(o) + f(np.cos(t))[:, None]*np.array(a)*w/2 + f(np.sin(t))[:, None]*np.array(b)*h/2
def ecope(S):                                                                              # S : centre, axe largeur, axe hauteur, largeur, hauteur ; peau dehors et dedans (1,5 mm)
    Q = Pieces(); D = [ovale(o, uni(np.array(a, float)), uni(np.array(b, float)), w, h) for o, a, b, w, h in S]; F = [ovale(o, uni(np.array(a, float)), uni(np.array(b, float)), w - .004, h - .004) for o, a, b, w, h in S]; C = [np.array(s[0]) for s in S]
    for i in range(len(S) - 1): Q.grille(np.array(D[i:i+2]), 'carbon', 'dehors', True, ('hors', (C[i] + C[i+1])/2)); (Q.grille(np.array(F[i:i+2]), 'carbon', 'dedans', True, ('vers', (C[i] + C[i+1])/2)) if i < 2 else 0)
    for a, b, s in ((D[0], F[0], C[0] - C[1]), (D[-1], F[-1], C[-1] - C[-2])): Q.grille(np.array([a, b]), 'carbon', 'bord', True, ('dir', s))
    return Q
def patte(Q, a, b, l=.022, w=None):                                                                # patte de fixation en tole pliee entre l'ecope et le porte-moyeu
    a, b = np.array(a, float), np.array(b, float); u = uni(b - a); w = np.array((0, 0, 1.) if w is None else w, float); w = uni(w - u*(w @ u)); n = np.cross(u, w); g = np.array([[p - w*l/2, p + w*l/2] for p in (a, b)])
    for s in (1, -1): Q.grille(g + n*.0012*s, 'quinc', 'patte%d' % s, vers=('dir', n*s))
def moyeux():
    AV = ecope([((.694, -1.520, .283), (1, 0, 0), (0, 0, 1), .070, .088), ((.708, -1.480, .283), (1, .22, 0), (0, 0, 1), .063, .086), ((.755, -1.440, .288), (.70, .72, 0), (0, 0, 1), .050, .087), ((.8110, -1.426, .292), (.25, .97, 0), (0, 0, 1), .038, .086)]); patte(AV, (.784, -1.431, .322), (.784, -1.4075, .372), .024, (1, 0, 0))
    AR = ecope([((.690, 1.080, .208), (1, 0, 0), (0, .12, 1), .066, .074), ((.690, 1.120, .235), (1, 0, 0), (0, -.45, 1), .064, .072), ((.712, 1.192, .288), (.92, -.38, 0), (0, -.12, 1), .056, .074), ((.768, 1.236, .294), (.60, -.80, 0), (0, 0, 1), .044, .084), ((.8125, 1.254, .294), (.28, -.96, 0), (0, 0, 1), .038, .086)]); patte(AR, (.752, 1.246, .300), (.768, 1.292, .300))
    return AV, AR
# ------------------------------------------------------------------ petits phares verticaux des angles du pare-chocs
def angle():
    Q = Pieces(); C = np.array((.8130, -2.000, .4000)); t = np.radians(14); f = np.array((np.sin(t), -np.cos(t), -.035)); f = uni(f); a = uni(np.cross(f, (0, 0, 1.)))*-1; z = np.cross(f, a); z = z*np.sign(z[2]); W, H = .031, .102
    L = lambda P, d: C + P[:, :1]*a + P[:, 1:]*z + d*f
    o = lambda dx, dz, r: rond(-W + dx, W - dx, -H + dz, H - dz, r, n=3); R_ = [L(o(.007, .010, .009), -.044), L(o(.002, .004, .013), -.036), L(o(0, 0, .015), -.012), L(o(0, 0, .015), .0065), L(o(.0025, .0025, .0135), .009), L(o(.0095, .021, .006), .009), L(o(.0100, .0215, .0055), .0045)]
    for i in range(6): Q.grille(np.array(R_[i:i+2]), 'quinc', 'boite', True, ('hors', C - f*.02) if i < 3 else ('dir', f) if i < 5 else ('vers', C + f*.0065))
    Q.eventail(R_[0], 'quinc', 'boite', ('dir', -f)); w, h = W - .0100, (H - .0215)/4
    for i in range(4):
        m = (2*i - 3)*h; G = []
        for sx, sz, r, d in ((w, h, .0012, .0043), (w*.90, h*.92, .0095, -.004), (w*.42, h*.45, .0055, -.016)): G.append(L(np.array([(X*(sx - (r if k else 0)), m + Z*(sz - (0 if k else r))) for X, Z, k in ((-1, -1, 0), (-1, -1, 1), (1, -1, 1), (1, -1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1), (-1, 1, 0))]), d))
        Q.grille(np.array(G), 'chrome', 'cuve%d' % (i % 2), True, ('vers', C + z*m + f*.05)); Q.eventail(G[-1], 'led', 'led', ('dir', f))
    Q.eventail(L(o(.0097, .0212, .0057), .0072), 'verre', 'verre', ('dir', f))
    for s in (1, -1):                                                                     # vis de bout, deux tirants, deux pattes posees sur la peau
        e = C + z*s*(H - .0005) - f*.018; disque(Q, e, z*s, ((.0075, 0), (.0070, .0095)), 6)
        for x, zz in ((.756, .5120 if s > 0 else .2850), (.846, .5260 if s > 0 else .2900)):
            p, n = peau(x, zz); y = uni(np.cross(n, (1, 0, 0.))); u = np.cross(y, n); k = np.array([p + n*.0004 + u*i*.0085 + y*j*.012 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); Q.eventail(k + n*.0022, 'quinc', 'patte', ('dir', n)); Q.grille(np.array([k, k + n*.0022]), 'quinc', 'patte', True, ('hors', p)); b_ = p + n*.012; tube(Q, [e + z*s*.0055, b_], .0032, 'chrome', 'tirant', 5); disque(Q, p + n*.002, n, ((.0052, 0), (.0048, .0125)), 5, z='pied')
    p, n = peau(.800, .415); tube(Q, [C - f*.042 + z*.012, C - f*.060 + z*.016, p - n*.004], .0032, 'quinc', 'cable', 5); return Q
def miroir(p, n, u): return (p*[-1, 1, 1])[:, ::-1], (n*[-1, 1, 1])[:, ::-1], u[:, ::-1]
if __name__ == '__main__':
    D = {}; T = {}; con, h = conduit(); AV, AR = moyeux()
    L = [('rampe', 'pod', rampe(), 'LR'), ('rampe', 'podc', faisceau(), 'C'), ('attaches', 'mounts', attaches(), 'LR'), ('attaches', 'mountsc', prise(), 'C'), ('conduits', 'duct', con, 'LR'), ('moyeux', 'hubf', AV, 'LR'), ('moyeux', 'hubr', AR, 'LR'), ('angles', 'corner', angle(), 'LR')]
    for g, nom, q, cotes in L:
        P, N, U, M, Z = q.fin(50)
        for c in cotes:
            p, n, u = (P, N, U) if c != 'R' else miroir(P, N, U); T[g] = T.get(g, 0) + len(p)
            for m in np.unique(M): w = M == m; D.update({'%s_%s|%s|%s' % (nom, c, m, x): a[w].astype(np.float32) for x, a in zip('pnu', (p, n, u))})
    B = pare_chocs(); D.update({'bumper_C|peinture|' + c: B[:, :, s].astype(np.float32) for c, s in (('p', slice(0, 3)), ('n', slice(3, 6)), ('u', slice(6, 8)), ('v', slice(8, 10)))})
    [print('%-10s %5d triangles, budget %d %s' % (g, t, BUDGET[g], '' if t <= BUDGET[g] else 'TROP')) for g, t in T.items()]; np.savez(R + 'ext_rampe.npz', **D); json.dump({'_': 'Budget ecrit le 27/12/2026 avant de modeliser', **{k: [v, T[k]] for k, v in BUDGET.items()}}, open(R + 'ext_rampe_budget.json', 'w'), indent=1)
    p = np.concatenate([D[k].reshape(-1, 3) for k in D if k.startswith('pod_') and k.endswith('|p')]); print('rampe', p.min(0).round(3), p.max(0).round(3))
