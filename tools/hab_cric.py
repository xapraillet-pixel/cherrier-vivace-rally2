# Cric hydraulique de bas de caisse, d'apres References/skoda/skoda_cric_hydraulique.jpg et skoda_outillage.jpg. Cotes relevees au pixel sur la photo le 27/12/2026, a l'echelle du manchon (39 mm, suppose) :
# tete 50 mm de large et 113 de haut avec son col, bouchon de 54 mm, poignees de 25 mm, haut du levier 16 mm, tige du levier 15,5 mm, boule 24 mm, manchons 86 / 96 / 122 mm, tige 24 mm. Tige rentree : pied plus pres que sur la photo.
# Range derriere la barre de harnais, seul tube droit assez long pres du coffre (l'arceau arriere n'a que les jambes et la croix) : deux colliers en alu boulonnes sur la barre, demi-bague a ouverture rapide.   Budget : 1 200 triangles
from hab_outils import *
BAR = A(0, 1.140, .874); O = A(-.030, 1.215, .915); U = unit(A(0, -.12, .99)); V = unit(A(0, .99, .12))      # X = vers la tete, U = levier (vers le haut), V = plaque (vers le coffre)
F = lambda t, a=0., b=0.: O + X*t + U*a + V*b
U2, V2 = U*.866 + V*.5, V*.866 - U*.5; F2 = lambda t, a=0., b=0.: O + X*t + U2*a + V2*b      # la bride tourne sur le corps : crochet presque a l'oppose du levier, comme sur la photo

def mousses(p, M, prof, n=14, r=.0196):                                                          # mousse a grain fin : droite, bouts nets, a peine ecrasee sous les colliers ; M = [(debut, fin, colliers)] sur une seule forme legere
    a0 = M[0][0]; q = p.tour('mousse', F(a0), X, prof, n, 48, 0, dens=1.6); m = 120; th = np.arange(m)/m*2*np.pi; k_ = 1/np.cos(np.pi/n)**.5; C = np.outer(np.cos(th), q.u) + np.outer(np.sin(th), q.w); q.H = []
    for g, (a, b, serre) in enumerate(M):
        L = b - a; rg = np.random.default_rng(g + int(a > 0)); ph = rg.uniform(0, 6.28, 6); fz = rg.uniform(35, 150, 6); ft = rg.integers(1, 4, 6); G = [F(a) + C*.0126]
        for z in np.r_[0, .0004, .0010, np.linspace(.002, L - .002, 90), L - .0010, L - .0004, L]:
            R = r*k_ - .0010*max(0, 1 - min(z, L - z)/.0010)**2 + sum(np.sin(z*fz[i] + ft[i]*th + ph[i]) for i in range(6))*.00011 - sum(.0009*np.exp(-((z - s_)/.0098)**6) - .0004*np.exp(-((abs(z - s_) - .0125)/.0028)**2) for s_ in serre); G.append(F(a) + X*z + C*np.broadcast_to(R, m)[:, None])
        G.append(F(b) + C*.0126); q.dnappe('mousse', G)
    if len(M) > 1: q.dtour('noir_fond', F(M[0][1] - .001), X, [(0, .0165), (M[1][0] - M[0][1] + .002, .0165)], 40, 0)
    return q

def cric():
    p = Piece('cric', 1.6)
    mousses(p, [(.024, .1213, (.048,)), (.1227, .2095, ())], [(0, .0196), (.1855, .0196)]); mousses(p, [(-.146, -.024, (.074,))], [(0, .0184), (.0012, .0196), (.122, .0196)])
    # tige chromee et pied tubulaire sur sa plaque
    q = p.tour('inox', F(-.182), X, [(0, .0121), (.038, .0121)], 10, 40, 0, dens=1.6); q.dtour('usine', F(-.1525), X, [(0, .0121), (0, .0172), (.0065, .0172)], 48, .0006); [q.dtour('noir', F(-.1535 - k*.0035), X, [(0, .0122), (.0006, .0122)], 40, 0) for k in range(1, 3)]
    h = .050; T = F(-.189); UF = unit(U*.64 - V*.77); q = p.tour('usine', T - UF*h, UF, [(.022, .0112), (0, .0112), (0, .0158), (2*h, .0158), (2*h, .0112), (2*h - .022, .0112)], 11, 55, .0009, dens=1.4); [p.tour('noir_fond', T + UF*s*(h - .021), UF*s, [(0, .0112), (.0005, 0)], 5, 25, 0, dens=.6) for s in (-1, 1)]
    cordon(q, 'soudure', F(-.1738), X, .0126, .0042, 26)
    q = p.boite('alu_noir', F(-.2062), (.074, .104, .0030), .0006, np.cross(UF, X), UF, moins='', dens=1.); [q.dtour('usine', F(-.2077) + UF*a + np.cross(UF, X)*b, -X, [(0, .0036), (.0016, .0034), (.0026, 0)], 20, .0004) for a in (-.040, 0, .040) for b in (-.026, .026)]; [q.dprisme('soudure', F(-.2050) + UF*a + np.cross(UF, X)*s*.0105, UF, np.cross(X, UF), rrect(.0200, .0050, .0024, 4), .0028, .0012) for a in (-.034, 0, .034) for s in (-1, 1)]
    # bride serree, axe et crochet de bas de caisse
    q = p.tour('usine', F2(-.023), X, [(0, .0180), (0, .0232), (.046, .0232), (.046, .0180)], 11, 60, .0012, dens=2.); q.dboite('noir_fond', F2(0, 0, -.0230), (.046, .0016, .0030), X, U2, .0001)
    for s in (-1, 1):
        q.dboite('usine', F2(0, s*.0065, -.0240), (.0440, .0085, .0060), X, U2, .0012); [q.vis(F2(t, .0108, -.0240), U2, .0034) for t in (-.013, .013)] if s > 0 else None
        k = p.prisme('usine', F2(0, s*.0095 + .0030, .0170), V2, X, [(0, -.012), (.0165, -.012), (.0215, -.005), (.0215, .005), (.0165, .012), (0, .012)], .0060, .0008, moins='', dens=1.6, sans=(5,)); k.part = 'chape'
    k = p.tour('noir', F2(0, -.0165, .0305), U2, [(0, 0), (0, .0062), (.0330, .0062), (.0330, 0)], 6, 32, .0008, dens=1.6); k.dtour('noir_fond', F2(0, .0168, .0305), U2, [(0, .0030), (.0004, 0)], 6, 0)
    C = [(.0240, -.004), (.0300, .0085), (.0380, .0050), (.0560, -.0135), (.0720, -.0245), (.0900, -.0245), (.0960, -.0185), (.1020, -.0215), (.1000, -.0350), (.0880, -.0410), (.0700, -.0405), (.0520, -.0430), (.0440, -.0560), (.0360, -.0540), (.0370, -.0380), (.0330, -.0190)]
    k = p.prisme('usine', F2(0, .0062, 0), V2, X, C, .0124, .0014, moins='', lisse=.95, dens=2.)
    for s in (-1, 1): [k.dtour('noir_fond', F2(t, s*.0063, b), U2*s, [(0, r), (.0004, r - .0006), (.0004, 0)], 28, 0) for b, t, r in ((.0480, -.0190, .0042), (.0640, -.0305, .0046), (.0820, -.0325, .0040))]
    # tete usinee : col, bloc arrondi, petite plaque gravee, bouchon a fines cannelures
    q = p.tour('usine', F(.2095), X, [(0, .0165), (0, .0203), (.0375, .0203)], 12, 60, .0010, dens=1.8); q.dtour('noir', F(.2112), X, [(0, .0204), (.0014, .0204)], 48, 0); [q.dtour('usine', F(.2150 + i*.0042), X, [(0, .0202), (.0008, .0211), (.0022, .0211), (.0030, .0202)], 56, .0003) for i in range(2)]
    w, e, c = .0252, .0250, .0088; P = [(e, -w + c), (e, w - c), (e - c, w), (-e + c, w), (-e, w - c), (-e, -w + c), (-e + c, -w), (e - c, -w)]; q = p.prisme('usine', F(.2468), V, U, P, .0402, .0030, bl=.0026, moins='', dens=2.4)
    q.dnappe('noir', [[F(.2838 + dz, u*1.003, v*1.003) for v, u in P] for dz in (0, .0009)]); [q.vis(F(t, a, e + .0002), V, .0022) for t, a in ((.2502, .0135), (.2502, -.0165))]; [q.vis(F(.2560, s*.0085, -e - .0002), -V, .0030) for s in (-1, 1)]
    q.dtour('rouge', F(.2520, -.0125, e), V, [(0, .0042), (.0030, .0042), (.0042, .0030), (.0042, 0)], 24, .0004); q.dtour('dore', F(.2700, -.010, -e), -V, [(0, .0050), (.0030, .0050), (.0040, .0020), (.0070, .0020), (.0070, 0)], 24, .0004)      # tete rouge de l'axe, purge
    o = F(.2712, -.0010, e + .0003); k = pastille(p, 'alu', o, U, X, .0340, .0190, 9.); k.dprisme('alu', o - V*.0005, U, X, rrect(.0332, .0182, .0012, 6), .0008, .0002); signe(k, 'noir', 'cric_noir', o, U, X, .0174); [k.dtour('inox', o + U*a*.0152 + X*b*.0077 + V*.0003, V, [(0, .0008), (.0005, .0006), (.0005, 0)], 14, .0001) for a in (-1, 1) for b in (-1, 1)]
    n = 36; q = p.tour('usine', F(.2870), X, [(0, .0270), (.0330, .0262), (.0350, .0240), (.0350, 0)], 12, 72, .0006, dens=2.2)
    q.H = []; q.dtour('usine', F(.2870), X, [(0, .0272), (.0110, .0272), (.0110, .0252), (.0330, .0252), (.0350, .0236), (.0350, .0120), (.0338, .0112), (.0338, 0)], 108, .0005); q.dtour('noir', F(.2925), X, [(0, .0273), (.0007, .0273)], 72, 0); q.dtour('noir_fond', F(.3209), X, [(0, .0046), (.0002, 0)], 6, 0)
    for i in range(n): a = i/n*2*np.pi; d = U*np.cos(a) + V*np.sin(a); q.dboite('usine', F(.3092) + d*.0252, (.0024, .0027, .0190), d, np.cross(X, d), .0007)      # cannelures du bouchon
    # valve a oreilles et sa petite colonne, a droite du bouchon
    k = p.tour('usine', F(.2800, .0300, .0080), X, [(0, .0040), (.0260, .0040), (.0260, 0)], 6, 32, .0006, dens=1.6); q = p.boite('usine', F(.2815, .0325, .0150), (.0044, .0150, .0040), .0010, X, U, dens=1.6); q.dtour('usine', F(.2815, .0325, .0165), V, [(0, .0036), (.0022, .0036), (.0030, 0)], 28, .0004)
    # poignee en T : un bout droit, l'autre coude ; dessous, un tube fin gaine puis la tige d'acier
    q = p.tour('mousse', F(.2577, -.0245), -U, [(0, .0123), (.0400, .0125), (.0445, .0088), (.0445, 0)], 9, 60, .0030, dens=1.6); froisse(q, .00012, .012)
    q = p.tube('mousse', [F(.2577, .0245), F(.2577, .0500), F(.2562, .0598), F(.2525, .0645), F(.2465, .0655)], .0125, 9, tol=.0011, dens=1.6, lisse=False); froisse(q, .00012, .012)
    q = p.tour('usine', F(.2467, .0655), -X, [(0, .0100), (0, .0138), (.0136, .0138), (.0136, .0078)], 7, 44, .0008, dens=1.6); q.dboite('noir_fond', F(.2399, .0793), (.0136, .0014, .0020), X, V, .0001); q.vis(F(.2399, .0755, .0118), V, .0022)
    k = p.prisme('usine', F(.2440, .0170, .0190), U, X, [(0, -.0060), (.0180, -.0020), (.0400, -.0040), (.0400, .0030), (.0300, .0120), (.0220, .0150), (.0160, .0100), (0, .0040)], .0080, -.0010 if False else .0010, moins='', dens=1.6, sans=(2,)); [k.dtour('usine', F(.2515, .0410, .0190 + (.0082 if s > 0 else 0)), V*s, [(0, .0066), (.0018, .0066), (.0018, .0034), (.0008, 0)], 32, .0004) for s in (1,)]; k.dtube('inox', [F(.2520, .0400, .0275), F(.2515, .0430, .0290), F(.2500, .0460, .0280)], .0006, 8)      # biellette de pompe, axe et goupille
    q = p.tube('gomme', [F(.2332, .0655), F(.1795, .0655)], .0082, 8, tol=.0017, dens=1.6, lisse=False)
    q = p.tube('inox', [F(.1810, .0655), F(.0700, .0685), F(.0440, .0705), F(.0290, .0755), F(.0140, .0835), F(-.0820, .1320)], .0076, 8, tol=.0015, dens=1.6, lisse=False)
    d = unit(F(-.0850, .1336) - F(.0140, .0835)); q = p.tour('gomme', F(-.0850, .1336) - d*.0115, d, [(0, .0058), (.0055, .0112), (.0130, .0121), (.0205, .0085), (.0235, 0)], 11, 44, 0, dens=1.4)
    q = p.tube('noir', [F(.2520, -.0125, .0290), F(.2470, -.0105, .0285), F(.2300, .0010, .0245), F(.2125, .0125, .0215), F(.2095, .0105, .0225), F(.2130, -.0060, .0235), F(.2175, -.0118, .0225), F(.2205, -.0060, .0235), F(.2215, .0060, .0240), F(.2310, .0065, .0255), F(.2430, .0040, .0290), F(.2540, .0120, .0285)], .0019, 4, tol=.0016, dens=1.2)      # cordon de l'axe
    # deux colliers usines, boulonnes sur la barre de harnais ; demi-bague a charniere et levier a came : le cric se sort sans outil
    J = A(0, *O[1:]); e = unit(J - BAR); n_ = np.cross(X, e); D = np.linalg.norm(J - BAR); c2 = lambda o, r, a: (o + r*np.cos(np.radians(a)), r*np.sin(np.radians(a))); R0, R1 = .0196, .0262
    Q = [c2(0, .0275, a) for a in (30, 80, 130, 180, 230, 280, 330)] + [c2(D, R1, a) for a in (212, 240, 270)] + [c2(D, R0, a) for a in (270, 234, 198, 162, 126, 90)] + [c2(D, R1, a) for a in (90, 120, 148)]
    for t in (.072, -.072):
        m = BAR + X*(O[0] + t); q = p.prisme('alu', m - X*.008, e, n_, Q, .016, .0010, moins='', lisse=.8, dens=1.2, sans=(10, 11, 12, 13, 14)); q.part = 'support_cric'; q.dprisme('noir_fond', m + X*.0092, n_, e, [(-.0300, -.0005), (.0300, -.0005), (.0300, .0005), (-.0300, .0005)], .0184, 0); [q.vis(m + e*.0135 + n_*s*.0225, e, .0030) for s in (-1, 1)]; [q.dtour('noir_fond', m + e*.0420 + X*s*.0081, X*s, [(0, .0060), (.0003, 0)], 32, 0) for s in (-1, 1)]
        q = p.prisme('alu', m - X*.007, e, n_, [c2(D, R1 - .0008, a) for a in (-88, -53, -18, 18, 53, 88)] + [c2(D, R0, a) for a in (88, 44, 0, -44, -88)], .014, .0008, moins='', lisse=.8, dens=1.2, sans=(6, 7, 8, 9)); q.part = 'attache_cric'; q.dtour('inox', m + e*D - n_*.0250 - X*.0085, X, [(0, 0), (0, .0032), (.0170, .0032), (.0170, 0)], 24, .0004)
        q = p.boite('alu_noir', m + e*(D + .0060) + n_*.0268, (.0110, .0300, .0036), .0008, X, unit(e*.96 - n_*.28), dens=1.6); q.part = 'boucle_cric'; q.dtour('inox', m + e*(D - .0050) + n_*.0268 - X*.0072, X, [(0, 0), (0, .0026), (.0144, .0026), (.0144, 0)], 20, .0003)      # levier a came
    return p
PIECES = (cric,)
