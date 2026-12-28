# Baquets a ailes de tete, harnais 6 points, barre de harnais, supports, d'apres References/skoda_sieges.jpg et skoda_coffre_roue_secours.jpg. Coque carbone dehors, tissu dedans, sans marque.
from hab_outils import *
OX = .368
# profil vu de cote (y, z) : fond du siege S, bord des ailes T ; demi-largeur au fond et au bord, epaisseur des ailes
# Largeurs du 27/12/2026 d'apres le tableau officiel OMP de la HTE ONE (norme FIA 8862-2009) : tete 340 a 350 dedans et 475 a 500 dehors, epaules 590 a 610, bassin 360 dedans, 880 a 900 de haut
CT = np.array([  # Sy     Sz     Ty     Tz     fond   bord   ep
    (-.240, .538, -.243, .574, .170, .178, .030), (-.196, .588, -.226, .650, .176, .200, .038), (-.090, .556, -.142, .698, .176, .204, .038), (.000, .523, -.050, .708, .174, .204, .038), (.080, .499, .012, .716, .172, .202, .038),
    (.147, .506, .060, .738, .170, .200, .038), (.205, .550, .094, .778, .168, .203, .038), (.243, .628, .112, .832, .170, .207, .038), (.265, .715, .094, .888, .177, .231, .040), (.285, .810, .056, .936, .186, .251, .043),
    (.300, .890, .030, .982, .198, .257, .046), (.312, .950, .054, 1.022, .194, .246, .046), (.322, 1.000, .140, 1.046, .184, .218, .045), (.331, 1.042, .190, 1.072, .173, .194, .046), (.341, 1.090, .158, 1.106, .170, .194, .044),
    (.351, 1.150, .134, 1.156, .170, .196, .044), (.360, 1.202, .130, 1.202, .170, .196, .044), (.366, 1.238, .142, 1.237, .163, .186, .042), (.371, 1.264, .190, 1.262, .146, .160, .040), (.374, 1.284, .280, 1.280, .122, .130, .030)])      # le haut s'arrete sous la mousse du tube de toit (z 1,305)
# Baquet du copilote : la meme coque, montee plus bas et plus couchee ; regle sur la hauteur de ses yeux (demande du 27/12/2026). Avance = vers l'avant ; tourne autour de l'origine du siege, comme nodeRotate1 puis nodeMove dans le jeu.
ORI = A(0, .05, .35); PI_BAS = .060; CAM_HAUT = .030      # camera du pilote relevee de 3 cm sans le siege (accord du pilote d'essai) : ecran entier visible
#                                          # pilote descendu de 6 cm (accord du pilote d'essai) : son casque touchait le tube de toit
CO_BAS, CO_AVANCE, CO_ANGLE = .081, .170, 12.; OXD = .346      # OXD : 2 cm vers le milieu, sinon ses epaules touchent la barre de porte
_a = np.radians(CO_ANGLE); CO_R = np.array([[1, 0, 0], [0, np.cos(_a), np.sin(_a)], [0, -np.sin(_a), np.cos(_a)]]); CO_T = ORI + A(0, -CO_AVANCE, -CO_BAS)      # incline vers l'arriere
def mv(P, ox): P = np.asarray(P, float); return P - A(0, 0, PI_BAS) if ox > 0 else (P - ORI) @ CO_R.T + CO_T      # siege tel que dessine -> place reelle
def mr(v, ox): v = np.asarray(v, float); return v if ox > 0 else v @ CO_R.T
def monter(p, ox):                                                                       # toute une piece
    for q in p.L:
        q.T = [mv(t, ox) for t in q.T]; q.H = [(m, mv(V, ox), F) for m, V, F in q.H]
        if hasattr(q, 'exact'): q.exact = (mv(q.exact[0], ox), mr(q.exact[1], ox))
        if hasattr(q, 'SG'): q.SG = [(m, n, mv(o, ox), mr(x, ox), mr(y, ox), h) for m, n, o, x, y, h in q.SG]
    return p
NI = 8; NS = (len(CT) - 1)*NI + 1; ST = np.linspace(0, len(CT) - 1, NS)
def _lisse(C):                                                                           # spline par canal, sans depassement
    k = np.arange(len(C)); d = np.gradient(C, axis=0); g = np.diff(C, axis=0); d[1:-1] = np.where(g[1:]*g[:-1] > 0, 2*g[1:]*g[:-1]/(g[1:] + g[:-1] + 1e-12), 0); d[0], d[-1] = g[0], g[-1]
    i = np.minimum(ST.astype(int), len(C) - 2); t = (ST - i)[:, None]; return (1 + 2*t)*(1 - t)**2*C[i] + t*(1 - t)**2*d[i] + t*t*(3 - 2*t)*C[i+1] + t*t*(t - 1)*d[i+1]
Q_ = np.column_stack((_lisse(CT[:, :4]), _lisse(CT[:, 4:]))); Q_[:, :2] = np.column_stack([np.convolve(np.pad(Q_[:, k], 6, 'reflect', reflect_type='odd'), np.hanning(15)[1:-1]/np.hanning(15).sum(), 'valid') for k in (0, 1)])
_t = np.gradient(Q_[:, :2], axis=0); _t /= np.linalg.norm(_t, axis=1)[:, None]; NORM = np.column_stack((-_t[:, 1], _t[:, 0]))         # vers l'occupant
s_ = lambda s: int(round(s*NI))
def S(s, dn=0., x=0., ox=OX): i = np.clip(s*NI, 0, NS - 1); f = lambda c: np.interp(i, np.arange(NS), c); n = A(f(NORM[:, 0]), f(NORM[:, 1])); return A(ox + x, f(Q_[:, 0]) + n[0]*dn, f(Q_[:, 1]) + n[1]*dn)
def _demi(i):                                                                            # demi-section interieure puis exterieure : (x, y, z)
    sy, sz, ty, tz, wb, wt, th = Q_[i]; Sv, Tv, n = A(sy, sz), A(ty, tz), NORM[i]; D = max(np.linalg.norm(Tv - Sv), .02); e = (Tv - Sv)/D; rc = min(.070, .60*D, wb - .094); s = i/NI
    pl = np.r_[np.linspace(0, .034, 9), np.linspace(.034, .088, 13)[1:], np.linspace(.088, wb - rc, 12)[1:]]; IN = []
    dos = np.clip((s - 5.6)/.6, 0, 1)*np.clip((12.6 - s)/.5, 0, 1); ass = np.clip((5.0 - s)/.5, 0, 1)
    for x in pl:                                                                          # coussins bombes, joints creux
        r = .006 - .009*sum(np.exp(-((s - c)/.10)**2) for c in (.95, 5.45, 8.6, 10.95)) - .009*dos*np.exp(-((x - .108)/.005)**2) - .009*ass*np.exp(-(x/.005)**2); IN.append((x, *(Sv + n*r)))
    c0, c1, c2 = A(wb - rc, 0), A(wb, 0), A(wb + (wt - wb)*rc/D, rc)
    for t in np.linspace(0, 1, 9)[1:]: x, q = (1-t)**2*c0 + 2*t*(1-t)*c1 + t*t*c2; IN.append((x - .004*t, *(Sv + e*q + n*.006*(1 - t))))
    top = max(D - th/2, rc + .001)
    for t in np.linspace(0, 1, 15)[1:]: q = rc + (top - rc)*t; IN.append((wb + (wt - wb)*q/D - .004 - (.011 - .007*np.clip((s - 12.5)/1.5, 0, 1))*np.sin(np.pi*t) - .010*t**3*np.clip((s - 8.5)/1.5, 0, 1), *(Sv + e*q)))
    xm = wb + (wt - wb)*top/D; cu = .010*np.clip((s - 8.5)/1.5, 0, 1)
    for a in np.linspace(np.pi, 0, 11)[1:]: IN.append((xm + th/2 - .002 + (th/2 + .002 + cu*max(0, -np.cos(a)))*np.cos(a), *(Sv + e*(top + th/2*np.sin(a)))))
    EX = [IN[-1]]; ep = .0235 + .0095*np.clip((s - 6)/1.5, 0, 1) - .012*np.clip(s - 13, 0, 1)                                   # coque : du bord vers le dessous
    for t in np.linspace(1, 0, 13)[1:]: q = .045 + (top - .045)*t if top > .045 else top*t; EX.append((wb + th + (wt - wb)*q/D, *(Sv + e*q)))
    a0, a1, a2 = np.array(EX[-1]), np.array((wb + th, *(Sv - n*ep))), np.array((wb + th - .055, *(Sv - n*ep)))
    for t in np.linspace(0, 1, 10)[1:]: EX.append(tuple((1-t)**2*a0 + 2*t*(1-t)*a1 + t*t*a2))
    for x in np.r_[np.linspace(wb + th - .055, .088, 9)[1:], np.linspace(.088, .034, 13)[1:], np.linspace(.034, 0, 6)[1:]]: EX.append((x, *(Sv - n*(ep + .004*(1 if .11 > x else 0)*0))))
    return np.array(IN), np.array(EX)
_D = None
def _coque():
    global _D
    if _D is None:
        L = [_demi(i) for i in range(NS)]; I, E = np.array([a for a, _ in L]), np.array([b for _, b in L]); M = lambda G: G*A(-1, 1, 1); _D = np.concatenate((M(I)[:, :0:-1], I), 1), np.concatenate((M(E)[:, :-1], E[:, ::-1]), 1), I, E
    return _D
TROU = (s_(11.25), s_(12.875))                                                           # passage des sangles d'epaules
def baquet(nom, ox):
    p = Piece(nom, 1.); I, E, i1, e1 = _coque(); D = A(ox, 0, 0); m = i1.shape[1] - 1; li = sorted({0, 4, 8, *range(12, 60, 6), *range(60, 88, 4), *TROU, 97, *range(TROU[1] + 3, NS - 3, 3), NS - 1}); k = lambda *v: sorted({m - x for x in v} | {m + x for x in v}); a, b = 8, 20
    lj = k(0, a, b, 31, 35, 39, 43, 46, 49, 51, 53, 55, 57, 59, 61, 63, i1.shape[1] - 1); q = p.nappe('tissu', I + D, li, lj, False, dens=1.25, vers=(0, -.6, .8)); G = q.G; J = [j for j in (m - b, m - a, m + a, m + b)]
    tr = [(TROU[0], TROU[1], J[0], J[1]), (TROU[0], TROU[1], J[2], J[3])]; percer(q, G, li, [j if q.G[0, 0, 0] == (I + D)[0, 0, 0] else 2*m - j for j in lj][::1 if q.G[0, 0, 0] == (I + D)[0, 0, 0] else -1], tr); q.part = 'baquet_tissu'
    me = e1.shape[1]; n = 2*me - 1; la, lb = me - 1 - 5, me - 1 - 17                       # colonnes de l'exterieur : bord ... dessous ... bord, le milieu en me-1
    ke = [0, 4, 8, 12, 15, 18, 21, 25, 29, lb + 0*la, la, me - 1]; ke = sorted({x for x in ke if x <= me - 1}); lj = sorted(set(ke) | {n - 1 - x for x in ke}); q = p.nappe('carbone', E + D, li, lj, False, dens=.8, vers=(0, .6, -.8)); inv = abs(q.G[0, 0, 0] - (E + D)[0, 0, 0]) > 1e-9
    percer(q, q.G, li, sorted(n - 1 - j for j in lj) if inv else lj, [(TROU[0], TROU[1], lb, la), (TROU[0], TROU[1], n - 1 - la, n - 1 - lb)]); q.part = 'baquet_carbone'; ext = q
    # vis de coque
    t0 = p.L[0]
    # fermeture devant et dessus : entre tissu et coque
    for r, sens in ((0, A(0, -1, 0)), (-1, A(0, 0, 1))):
        f = np.stack([I[r] + D + (np.stack([np.interp(np.linspace(0, 1, I.shape[1]), np.linspace(0, 1, E.shape[1]), E[r][:, c]) for c in range(3)], 1) - I[r])*t for t in np.linspace(0, 1, 6)]); c = f[:, 0, 0]
        f[1:-1] += sens*.010*np.sin(np.linspace(0, np.pi, 6))[1:-1, None, None]*(np.sin(np.linspace(0, np.pi, I.shape[1]))**.7)[None, :, None]; q = p.nappe('tissu', f, [0, 2, 5], k(0, a, b, 31, 35, 39, 43, 46, 49, 51, 53, 55, 57, 59, 61, 63, i1.shape[1] - 1), False, dens=.8, vers=sens); q.part = 'baquet_bout%d' % r
    # contours gris des deux passages : levre, fourreau, levre
    for j, s in enumerate((-1, 1)):
        c = S((TROU[0] + TROU[1])/2/NI, 0, s*.061, ox); y = unit(S(TROU[1]/NI, 0, 0, ox) - S(TROU[0]/NI, 0, 0, ox)); n_ = unit(np.cross(X, y)); n_ = n_ if n_[1] < 0 else -n_; h = np.linalg.norm(S(TROU[1]/NI) - S(TROU[0]/NI))
        R0, R1 = rrect(.0545 + .012, h + .012, .018, 6), rrect(.0545 - .008, h - .008, .012, 6); w = lambda P, e: c + np.outer(P[:, 0], X) + np.outer(P[:, 1], y) + n_*e
        T = [w(R0, .0035), w(R0*.985, .0095), w(R1*1.02, .0095), w(R1, .006), w(R1, -.034), w(R1*1.02, -.0385), w(R0*.985, -.0385), w(R0, -.030)]; lc = [i for i in range(24) if i % 6 in (0, 2, 3, 5)]; g = np.array(T)
        q = p._p(1.); q.dnappe('gris', g); v = g[np.ix_([0, 1, 2, 4, 5, 7], lc)]; [q.bande('gris', v[i:i+2], True, 10 + i) for i in range(5)]; q.part = 'passage%d' % j
        cw = v[0, 0] - v[0].mean(0); nn = np.cross(v[0, 1] - v[0, 0], v[1, 0] - v[0, 0])
        if nn @ cw < 0: q.T = [t[:, ::-1] for t in q.T]; q.U = [u[:, ::-1] for u in q.U]
    # passages ovales des sangles ventrales, dedans et dehors
    for j, s in enumerate((-1, 1)):
        i = s_(5.5); P0, P1 = i1[i, 45], e1[i, 6]; hy = unit(A(0, .55, 1)*1.)
        for (P_, sx, nm) in ((P0, -s, 'd'), (P1, s, 'e')):
            o = A(s*P_[0], P_[1], P_[2]) + D; t = unit(i1[i+4, 45]*A(s, 1, 1) - i1[i-4, 45]*A(s, 1, 1)) if nm == 'd' else unit(e1[i+4, 6]*A(s, 1, 1) - e1[i-4, 6]*A(s, 1, 1)); v = (i1[i, 48] - i1[i, 42])*A(s, 1, 1) if nm == 'd' else (e1[i, 4] - e1[i, 8])*A(s, 1, 1); v = unit(v - t*(v @ t)); z = np.cross(t, v)
            if z[0]*sx < 0: t = -t; z = -z
            a_ = np.arange(12)/12*2*np.pi; O = np.stack((.043*np.cos(a_), .028*np.sin(a_)), 1); q = p.prisme('noir', o - z*.003, t, v, O, .0065, .002, bl=.002, dens=.9); af = np.arange(40)/40*2*np.pi; q.H = []; ann = lambda f, h: o + np.outer(.043*f*np.cos(af), t) + np.outer(.028*f*np.sin(af), v) + z*h
            q.dnappe('noir', [ann(1, -.003), ann(1, .003), ann(.95, .0045), ann(.85, .0045), ann(.80, .002), ann(.76, -.004)]); q.det('noir_fond', np.vstack((ann(.80, -.004), o - z*.004)), [(i_, (i_ + 1) % 40, 40) for i_ in range(40)]); q.part = 'ovale%d%s' % (j, nm)
    # marques a nous : tete et avant d'assise
    c = S(15.9, .0078, 0, ox); y = unit(S(16.4) - S(15.4)); x_ = X if np.cross(X, y)[1] < 0 else -X; c = c + np.cross(x_, y)*.0025; e_ = pastille(p, 'tissu', c, x_, y, .066, .070, 2.6); e_.part = 'logo_tete'; signe(e_, 'blanc', 'cherrier', c, x_, y, .058)
    c = S(1.95, .0010, 0, ox); y = unit(S(2.1) - S(1.8)); y = y if y[1] > 0 else -y; q = p.boite('noir_mat', c, (.118, .026, .008), .002, X, y, bl=.002, coin=.010, nc=2, dens=1.); q.dprisme('noir_fond', c + np.cross(X, y)*.0036, X, y, rrect(.100, .013, .006, 6), .0008, .0001); q.part = 'fente_assise'
    NS_ = np.sign(np.cross(I[61, m] - I[59, m], I[60, m+1] - I[60, m-1]) @ A(0, -.8, .6))
    for s_g in (-1, 1): J_ = m + s_g*57; l_ = np.array([I[i_, J_] + D + unit(np.cross(I[i_+1, J_] - I[i_-1, J_], I[i_, J_+1] - I[i_, J_-1]))*.0010*NS_ for i_ in li if 10 < i_ < 119]); q = p.tube('fil_blanc', l_, .0019, 4, tol=1e-5, dens=.5, lisse=False); q.part = 'lisere%d' % s_g
    for s in (-1, 1): ext.vis(S(15.2, -.0215, s*.055, ox), A(0, 1, .1), .004); ext.vis(S(9.0, -.0335, s*.07, ox), A(0, 1, -.2), .004)
    return monter(p, ox)
BARRE = (1.140, .874)
def barre_harnais():
    p = Piece('barre_harnais', .6); q = p.tube('gris_caisse', [(-.462, *BARRE), (.462, *BARRE)], .019, 10, lisse=False)
    for s in (-1, 1): [q.dtour('gris_caisse', (s*(.452 - k*.0024), *BARRE), X, [(0, .0185), (.0012, .0212), (.0024, .0185)], 32, 0) for k in range(4)]
    return p
def harnais(nom, ox):
    p = Piece(nom, 1.2); sg = np.sign(ox); S = lambda *a: mv(globals()['S'](*a), ox); B = mv(A(ox, .062, .548), ox); nb = mr(unit(A(0, -.45, 1.)), ox); yb = unit(np.cross(nb, X)); yb = yb if yb[1] > 0 else -yb       # boucle centrale posee sur l'assise
    for j, s in enumerate((-1, 1)):
        xo = .061; tr = (TROU[0] + TROU[1])/2/NI; e = S(tr, -.020, s*xo, ox); att = A((sg*(.290 if s*sg < 0 else .392)), *BARRE); c = [np.array(q) for q in ((.0, .021), (.021, 0), (0, -.021))]
        # derriere : du passage a la barre, puis retour sous la barre
        P = [S(tr, .004, s*xo, ox) + A(0, 0, -.008), e + A(0, .012, -.006), e*.6 + att*.4 + A(0, 0, -.006), e*.25 + att*.75 + A(0, 0, .002), att + A(0, -.016, .0165), att + A(0, .002, .0212), att + A(0, .0185, .008), att + A(0, .017, -.012), att + A(0, 0, -.0212), att + A(0, -.030, -.012), att + A(0, -.085, .002)]
        q = sangle(p, 'sangle', P, .046, X, tol=.0018, dens=.8, pas=.012, couture=(.93,)); q.part = nom[:7] + 'ar%d' % j
        h = p.boite('noir', att + A(0, -.052, -.0035), (.056, .020, .014), .002, X, Y, bl=.002, dens=.9); h.part = nom[:7] + 'cl%d' % j
        # devant : du passage a la boucle
        P = [S(tr, .000, s*xo, ox) + A(0, .004, -.012), S(11.05, .016, s*xo, ox), S(10.4, .013, s*.060, ox), S(9.4, .012, s*.057, ox), S(8.4, .013, s*.052, ox), S(7.5, .017, s*.046, ox), mv(A(ox + s*.040, .175, .636), ox), mv(A(ox + s*.033, .128, .584), ox), B + X*s*.0255 + yb*.036 + nb*.006]
        q = sangle(p, 'sangle', P, .046, X, tol=.0014, dens=1.1, couture=(.40, .46)); q.part = nom[:7] + 'av%d' % j; C, K, N = q.axe, q.K, q.N; L = len(C) - 1; f = lambda u: int(u*L)
        N = N*np.sign((N @ A(0, -1, .3)))[:, None]
        # reglage metallique et patte de tirage ; etiquette jaune
        i = f(.63); T = unit(C[i+1] - C[i-1]); h = p.boite('alu_noir', C[i] + N[i]*.004, (.060, .024, .011), .0015, K[i], np.cross(N[i], K[i]), bl=.0015, dens=1.2); h.dtour('inox', C[i] + N[i]*.0105 - K[i]*.027, K[i], [(0, 0), (0, .0032), (.054, .0032), (.054, 0)], 20, .0005); h.part = nom[:7] + 're%d' % j
        i = f(.30); yy = np.cross(N[i], K[i]); a, b = K[i], yy; u_ = b if b[2] > 0 else -b; h_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; I_ = [int(np.argmin(abs(h_ - h_[i] - d_))) for d_ in np.linspace(-.043, .043, 9)]; e_ = p.nappe('jaune', [[C[k_] + N[k_]*.0021 + K[k_]*x_ for x_ in (-.019, 0, .019)] for k_ in I_], [0, 4, 8], [0, 2], False, dens=2.4, vers=N[i]); e_.dnappe('noir', [[C[k_] + N[k_]*.0023 + K[k_]*x_ for x_ in np.array((-.017, 0, .017))] for k_ in I_[1:-1]], False); m_, V_, F_ = e_.H[-1]; e_.H[-1] = (m_, V_, np.vstack((F_, F_[:, ::-1]))); [e_.dprisme('jaune', C[i] + N[i]*.0024 + u_*z_, np.cross(u_, N[i]), u_, [(-l_, -.0011), (l_, -.0011), (l_, .0011), (-l_, .0011)], .0003, 0) for z_, l_ in ((.020, .011), (.010, .0125), (.003, .0125), (-.004, .009), (-.018, .0125))]; e_.part = nom[:7] + 'marque%d' % j
        P = [C[f(.63)] + N[f(.63)]*.010 + T*0, C[f(.70)] + N[f(.70)]*.013, C[f(.78)] + N[f(.78)]*.010 + X*s*.004, C[f(.83)] + N[f(.83)]*.009 + X*s*.008]; q = sangle(p, 'sangle', P, .040, X, dens=1., couture=(.88,)); q.part = nom[:7] + 'pa%d' % j
        # ventrale : boucle -> ovale, puis dehors -> plancher
        _, _, i1, e1 = _coque(); o = mv(i1[s_(5.5), 45]*A(s, 1, 1) + A(ox, 0, 0), ox); oe = mv(e1[s_(5.5), 6]*A(s, 1, 1) + A(ox, 0, 0), ox); xf = .214 if ox < 0 and s > 0 else .233; fi = A(ox + s*xf, .222, .385)
        q = sangle(p, 'sangle', [B + X*s*.034 + yb*.004 + nb*.004, B + X*s*.075 + yb*.018 + A(0, 0, -.004), o + A(-s*.070, -.018, -.022), o + A(-s*.022, -.004, -.004), o + A(s*.004, 0, .002)], .046, [yb, yb, unit(A(0, .85, .5)), unit(A(0, .75, .65)), unit(A(0, .7, .7))], dens=1., couture=(.45,)); q.part = nom[:7] + 've%d' % j
        q = sangle(p, 'sangle', [oe + A(-s*.004, 0, 0), oe + A(s*.010, .004, -.020), oe*.45 + fi*.55 + A(s*.004, -.004, .006), fi], .046, unit(A(0, .8, .5)), dens=.6); q.part = nom[:7] + 'vd%d' % j
        q = p.prisme('usine', A(ox + s*xf - .002, .226, .345), Y, Z, [(-.018, -.070), (.018, -.070), (.026, .035), (.012, .052), (-.012, .052), (-.026, .035)], .004, .0008, moins='', dens=.7); q.vis(A(ox + s*(xf + .003), .226, .315), X*s, .005); q.part = nom[:7] + 'fi%d' % j
        # entrejambe
        q = sangle(p, 'sangle', [B + X*s*.014 - yb*.030 + nb*.003, S(2.9, .016, s*.022, ox), S(2.2, .012, s*.030, ox), S(1.95, .004, s*.031, ox), S(1.9, -.004, s*.031, ox)], .040, X, dens=1.); q.part = nom[:7] + 'en%d' % j
    # boucle rotative : corps, molette, languettes
    q = p.tour('alu_noir', B, nb, [(0, 0), (0, .031), (.010, .031), (.014, .028), (.014, 0)], 18, 64, .0015, dens=1.6); q.dtour('usine', B + nb*.0138, nb, [(0, .0275), (.0012, .0275), (.0012, .0215), (0, .0215)], 64, .0003); q.part = nom[:7] + 'bo'
    m = p.tour('noir', B + nb*.013, nb, [(0, .0205), (.008, .0195), (.0095, .017), (.0085, 0)], 14, 56, .0012, dens=2.); m.part = nom[:7] + 'mo'; m.dprisme('b_rouge', B + nb*.0224, X, np.cross(nb, X), [(-.011, -.0022), (.011, -.0022), (.011, .0022), (-.011, .0022)], .0004, 0)
    for k in np.arange(20)/20*2*np.pi: m.dboite('noir', B + nb*.0168 + (X*np.cos(k) + yb*np.sin(k))*.0200, (.0014, .0026, .006), X*np.cos(k) + yb*np.sin(k), np.cross(nb, X*np.cos(k) + yb*np.sin(k)), .0004)
    for j, (a, larg) in enumerate(((55, .040), (125, .040), (5, .042), (175, .042), (-62, .034), (-118, .034))):
        d = X*np.cos(np.radians(a)) + yb*np.sin(np.radians(a)); t = np.cross(nb, d); q = p.prisme('usine', B + nb*.004, d, t, [(.024, -.009), (.040, -larg*.62), (.050, -larg*.62), (.050, larg*.62), (.040, larg*.62), (.024, .009)], .0030, .0006, moins='', lisse=.1, dens=1.2); q.part = nom[:7] + 'la%d' % j
    return p
def support(nom, ox):                                                                    # deux joues alu vissees au plancher et a la coque ; a droite, plus basses et percees selon l'inclinaison
    p = Piece(nom, .7); z0 = .3745; V_ = [mv(A(0, y, z), ox)[1:] for y, z in ((-.130, .602), (.105, .548))]
    for j, s in enumerate((-1, 1)):
        (ya, za), (yb, zb) = [(y, z - z0) for y, z in V_]; F = np.array([(ya + .058, 0), (yb + .070, 0), (yb + .070, .012), (yb + .036, .030), (yb + .028, zb + .006), (yb + .004, zb + .026), (yb - .030, zb + .010), (yb - .070, .050), (ya + .075, .050), (ya + .032, za + .006), (ya, za + .026), (ya - .028, za + .004), (ya - .020, za - .022), (ya + .054, .030)])      # l'avant laisse passer le faisceau au sol
        F = arrondi(F, .012, 3); ys, lg = (ya + yb + .128)/2, yb - ya + .012; xp = .206 if ox < 0 else .241                 # a droite la semelle rentre sous le siege : tunnel d'un cote, faisceau de la planche de l'autre
        q = p.prisme('alu_noir', (ox + s*.2235 - .0025, 0, z0), Y, Z, F, .005, .001, moins='', lisse=.6); q.part = nom[:7] + 'f%d' % j
        for y, z in V_: q.vis((ox + s*(.2235 + .0025), y, z), X*s, .0050)
        ym = (V_[0][0] + V_[1][0])/2
        for d in (-.065, 0, .065): q.dtour('noir_fond', (ox + s*.2235 - .0027, ym + d, z0 + .028), X, [(0, 0), (0, .0115), (.0054, .0115), (.0054, 0)], 28, .0001)
        q = p.boite('alu_noir', (ox + s*xp, ys, z0 + .0025), (.034, lg, .005), .001, X, Y, bl=.001); q.part = nom[:7] + 'p%d' % j; [q.vis((ox + s*(xp + .001), ys + y, z0 + .005), Z, .0045) for y in (-.42*lg, -.15*lg, .15*lg, .42*lg)]
    return p
PIECES = (lambda: baquet('baquet_G', OX), lambda: baquet('baquet_D', -OXD), lambda: harnais('harnais_G', OX), lambda: harnais('harnais_D', -OXD), barre_harnais, lambda: support('support_G', OX), lambda: support('support_D', -OXD))
