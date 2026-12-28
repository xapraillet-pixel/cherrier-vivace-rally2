# Silhouette de la carrosserie Rally2 (formes simples, avant tout detail) : ailes plates, bas de caisse, pare-chocs, capot, prise d'air, vitres.
#   python Outils/ext_silhouette.py A|B  -> 3D/ext_silhouette_A.npz ou _B.npz (piece|matiere|p et |n), lu par ext_image.py ; compte contre 3D/ext_budget.json
# Largeur 1 915 mm decidee par le pilote d'essai (27/12/2026). Tout est a nous ; la caisse du jeu ne sert que de releve (surface sous les ailes, bords des panneaux voisins).
import os, sys, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(I, '..'); Z = np.load('D:/rallye2_livree/scene.npz')
LARGEUR = float(next((a[8:] for a in sys.argv if a.startswith('largeur=')), 1.915)); DL = LARGEUR/2 - .9575; LX, ZH, YA, YR = LARGEUR/2, .32, -1.342, 1.338 # LARGEUR = seul reglage : 1.915 (roues rentrees de 20 mm) ou 1.955 (roues d'origine)
#                                              # demi-largeur, moyeu : hauteur, avant, arriere
RA = .420                                                                                # rayon du passage au bord de l'aile : pneu .326 + 94 mm
OTE = ['vivace_fenderflare', 'vivace_doorflare', 'vivace_sideskirt', 'vivace_bumper', 'vivace_roofscoop', 'vivace_hood', 'vivace_logo_hood', 'vivace_rallyantenna', 'vivace_mudflap']
def G(f): return np.concatenate([Z[k].reshape(-1, 3, 3) for k in Z.files if k.endswith('|p') and f(k.split('|')[1])]).astype(float)
def haut(t, i, j, k):                                                                    # surface exterieure : max (ou min) de l'axe k au point (i, j)
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, i] - a[:, i])*(c[:, j] - a[:, j]) - (c[:, i] - a[:, i])*(b[:, j] - a[:, j]); ok = abs(d) > 1e-12; a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    def f(x, y, s=1):
        u = ((x - a[:, i])*(c[:, j] - a[:, j]) - (c[:, i] - a[:, i])*(y - a[:, j]))/d; v = ((b[:, i] - a[:, i])*(y - a[:, j]) - (x - a[:, i])*(b[:, j] - a[:, j]))/d; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = a[:, k] + u*(b[:, k] - a[:, k]) + v*(c[:, k] - a[:, k]); return (z[m].max() if s > 0 else z[m].min()) if m.any() else np.nan
    return f
flanc = G(lambda n: n in ('vivace_body', 'vivace_quarterpanels_cut') or n.startswith(('vivace_fender_cut', 'vivace_door_FL', 'vivace_door_RL'))); flanc = flanc[flanc[..., 0].mean(1) > .55]; XF = haut(flanc, 1, 2, 0)
T = {}
def tri(piece, mat, P, miroir=True):
    P = np.asarray(P, float).reshape(-1, 3, 3); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[np.linalg.norm(n, axis=1) > 1e-9]; T.setdefault((piece, mat), []).append(P)
    if miroir: T[piece, mat].append(P[:, ::-1]*[-1, 1, 1])
def nappe(piece, mat, P, vers, trous=(), miroir=True):                                   # grille de points ; vers = direction exterieure ; mat = nom ou fonction (i, j)
    P = np.asarray(P, float); a, b = P.shape[:2]
    for i in range(a - 1):
        for j in range(b - 1):
            if (i, j) in trous: continue
            q = P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]; v = vers(sum(q)/4) if callable(vers) else np.array(vers, float); d1, d2 = np.linalg.norm(q[2] - q[0]), np.linalg.norm(q[3] - q[1]); t = [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if d1 <= d2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            tri(piece, mat(i, j) if callable(mat) else mat, [x if np.cross(x[1] - x[0], x[2] - x[0]) @ v > 0 else x[::-1] for x in map(np.array, t)], miroir)
lis = lambda Q, n: np.stack([np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(Q)), np.asarray(Q, float)[:, k]) for k in range(np.asarray(Q).shape[1])], 1)
def cr(t, Q):                                                                            # interpolation lisse (Hermite, pentes limitees) de Q(t)
    Q = np.asarray(Q, float); x, y = Q[:, 0], Q[:, 1]; h = np.diff(x); d = np.diff(y)/h; m = np.r_[d[0], [0 if a*b <= 0 else 2*a*b/(a + b) for a, b in zip(d[:-1], d[1:])], d[-1]]; t = np.clip(t, x[0], x[-1]); k = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(h) - 1); s = (t - x[k])/h[k]
    return (1 + 2*s)*(1 - s)**2*y[k] + s*(1 - s)**2*h[k]*m[k] + s*s*(3 - 2*s)*y[k + 1] + s*s*(s - 1)*h[k]*m[k + 1]
# ------------------------------------------------ ailes : face plate, une seule arete, raccord a la caisse
def xf(y, z):                                                                            # surface de caisse, rebouchee sur les fentes et dans le vide des passages
    for e in (0, .01, .02, .03, .045, .06, .08):
        v = [XF(y + a, z + b) for a, b in ((0, 0), (0, e), (e, 0), (-e, 0), (0, -e))]; v = [q for q in v if q == q and q > .74]
        if v: return max(v)
    return .84
# Ailes en caisson, comme les Rally2 d'usine : face verticale, arete nette, dessus presque plat qui rejoint la caisse. Station = passage (dy, dz depuis le moyeu, dy vers le pare-chocs), arete (y, z), pied sur la caisse (y, z)
PASSAGE = [(-.435, -.15), (-.435, 0), (-.42, .15), (-.345, .30), (-.20, .405), (0, .430), (.20, .405), (.34, .30), (.405, .16), (.425, .02), (.425, -.15)]
def passage(z): q = np.array(PASSAGE[6:]); return float(np.interp(z - ZH, q[::-1, 1], q[::-1, 0]))             # cote pare-chocs : distance au moyeu selon la hauteur
SA = [((.34, .30), (-1.660, .728), (-1.660, .748)), ((.20, .405), (-1.545, .776), (-1.54, .800)), ((0, .430), (-1.342, .796), (-1.335, .822)), ((-.20, .405), (-1.118, .786), (-1.095, .812)), ((-.345, .30), (-.968, .725), (-.945, .748)), ((-.42, .15), (-.893, .50), (-.862, .51)), ((-.435, 0), (-.884, .34), (-.852, .345)), ((-.435, -.15), (-.884, .18), (-.852, .18))]
SR = [((.34, .30), (1.665, .758), (1.665, .784)), ((.20, .405), (1.545, .782), (1.55, .810)), ((0, .430), (1.338, .796), (1.335, .822)), ((-.20, .405), (1.105, .780), (1.045, .812)), ((-.345, .30), (.960, .712), (.790, .752)), ((-.42, .15), (.872, .50), (.660, .560)), ((-.435, 0), (.864, .34), (.665, .37)), ((-.435, -.15), (.862, .18), (.76, .18))]
PX = {-1: [LX, LX, LX, LX, LX, .950 + DL*.8, .926 + DL*.5, .902], 1: [LX, LX, LX, LX, LX - .002, .946 + DL*.8, .920 + DL*.5, .900]}                                              # les pattes rentrent vers le bas de caisse, au lieu de pendre au ras du pneu
def stations(st, PX):                                                                         # aretes en lignes droites et coins francs ; seul le bord du passage est adouci
    q = np.array([[o, e, k] for o, e, k in st], float); L = []
    for i in range(len(q)):
        c = q[i].copy(); c[0] = q[i, 0] if i in (0, len(q) - 1) else q[i, 0]*.6 + (q[i - 1, 0] + q[i + 1, 0])*.2; L.append((PX[i], c))
        if i < len(q) - 1: L.append(((PX[i] + PX[i + 1])/2, (q[i] + q[i + 1])/2))
    return L
def aile(piece, yc, st, kevlar):
    sg = 1 if yc > 0 else -1; q = stations([[(yc + sg*o[0], ZH + o[1]), e, k] for o, e, k in st], PX[sg]); P = []
    for X_, (o, e, k) in q: h = np.array([xf(*k) + .0015, *k]); P.append([(X_ - .034, o[0], o[1]), (X_, *o), (X_, *e), np.array([X_, *e])*.45 + h*.55 + [0 if o[1] > .60 else -.10*(X_ - h[0]), 0, .003 if o[1] > .60 else 0], h])
    P = np.array(P); vers = lambda q: np.array([1, .25*(q[1] - yc), .6*(q[2] - ZH)]); nappe(piece, (lambda i, j: 'kevlar' if P[i:i + 2, 2, 2].mean() < .56 else 'peinture') if kevlar else 'peinture', P[:, 1:], vers); nappe(piece, 'noir', P[:, :2], lambda q: np.array([0, yc - q[1], ZH - q[2]])); return P
def ailes(): return aile('elargisseurs', YA, SA, False), aile('elargisseurs', YR, SR, True)
# ------------------------------------------------ bas de caisse : un seul pli
def bas(PA, PR):
    ys = np.array([PA[-1, 4, 1] - .01, -.80, -.55, -.1, .35, .62, PR[-1, 4, 1] + .01]); prof = [(.352, None), (.318, .012), (.262, .026), (.196, .010), (.172, -.03)]; P = []
    for y in ys:
        b = xf(y, .352); e = np.interp(y, [-.86, -.70, .50, .80], [.022, 0, 0, .020]); P.append([(b + .001 if o is None else .884 + e*.8 + o, y, z) for z, o in prof] + [(.80, y, .170)])
    nappe('bas_de_caisse', lambda i, j: 'peinture' if j < 2 else 'satin', P, lambda q: np.array([1, 0, -.8 if q[2] < .19 else .1]))
# ------------------------------------------------ pare-chocs : nappe (rangee, colonne) sur une courbe de plan ; ouvertures = cases enfoncees
class Plan:
    def __init__(s, Q): s.Q = np.array(Q, float); s.x = np.linspace(0, len(Q) - 1, 400); s.P = np.stack([cr(s.x, np.c_[np.arange(len(Q)), s.Q[:, k]]) for k in (0, 1)], 1); d = np.gradient(s.P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s.N = np.stack((np.abs(d[:, 1]), d[:, 0]*np.sign(s.Q[0, 1])), 1); s.L = np.r_[0, np.cumsum(np.hypot(*np.diff(s.P, axis=0).T))]
    def ax(s, x): return np.interp(x, s.P[:, 0], s.L)                                     # abscisse le long de la courbe a la largeur x
    def pt(s, l, inset, z): p = [np.interp(l, s.L, s.P[:, k]) - np.interp(l, s.L, s.N[:, k])*inset for k in (0, 1)]; return np.array([p[0], p[1], z])
def ouverture(piece, P, i0, i1, j0, j1, prof, dirn, lames=0, mat='grille', cadre='satin', miroir=True):
    dirn = np.array(dirn, float); B = [P[i0, j] for j in range(j0, j1 + 1)] + [P[i, j1] for i in range(i0 + 1, i1 + 1)] + [P[i1, j] for j in range(j1 - 1, j0 - 1, -1)] + ([P[i, j0] for i in range(i1 - 1, i0, -1)] if j0 else []); B = np.array(B); c = B.mean(0); F = B + dirn*prof; F[:, 1] = F[:, 1]*.35 + (c + dirn*prof)[1]*.65
    ferme = list(zip(range(len(B)), list(range(1, len(B))) + [0])); ferme = ferme if j0 else ferme[:-1]
    for a, b in ferme: q = [(B[a], B[b], F[b]), (B[a], F[b], F[a])]; m = (B[a] + B[b])/2; tri(piece, cadre, [x if np.cross(np.subtract(x[1], x[0]), np.subtract(x[2], x[0])) @ (c - m) > 0 else x[::-1] for x in map(np.array, q)], miroir)
    c0 = F.mean(0) if j0 else np.array([0, F[:, 1].mean(), F[:, 2].mean()]); [tri(piece, mat, [x if np.cross(x[1] - x[0], x[2] - x[0]) @ -dirn > 0 else x[::-1] for x in [np.array((F[a], F[b], c0))]], miroir) for a, b in ferme]
    h, b = P[i0, j0:j1 + 1], P[i1, j0:j1 + 1]
    for k in range(lames):                                                                # lames horizontales, posees en retrait
        t = (k + 1)/(lames + 1); l = h*(1 - t) + b*t + dirn*.018; e = np.array([0, 0, .006]); nappe(piece, cadre, np.stack((l + e, l - e, l - e + dirn*.03), 1), lambda q: -dirn + [0, 0, -.2], miroir=miroir)
# surface de reference du nez : releve de la Vivace (y selon x et z), lisse ; nos formes s'en ecartent en creux ou en relief
XT = [0, .1, .2, .3, .4, .5, .6, .7, .8, .868]; ZT = [.23, .30, .42, .50, .60, .70]
YT = np.array([[-2.170, -2.166, -2.156, -2.140, -2.116, -2.082, -2.036, -1.980, -1.914, -1.860], [-2.192, -2.188, -2.178, -2.162, -2.138, -2.104, -2.056, -1.998, -1.930, -1.874], [-2.202, -2.198, -2.189, -2.174, -2.150, -2.114, -2.064, -2.002, -1.932, -1.874], [-2.198, -2.194, -2.184, -2.168, -2.142, -2.106, -2.056, -1.996, -1.926, -1.868], [-2.188, -2.184, -2.174, -2.156, -2.130, -2.098, -2.044, -1.976, -1.892, -1.834], [-2.172, -2.168, -2.157, -2.137, -2.108, -2.072, -2.020, -1.955, -1.862, -1.785]])
def nez(x, z, e=0):                                                                      # e = retrait vers l'interieur
    g = lambda q: float(cr(np.array(z), np.c_[ZT, [float(cr(np.array(q), np.c_[XT, r])) for r in YT]])); s = (g(min(x + .01, .868)) - g(max(x - .01, 0)))/.02; n = np.hypot(s, 1); return np.array([x - s/n*e, g(x) + e/n, z])
def barre(piece, mat, h, b, bombe, larg, prof, n=4):                                      # barre verticale galbee : h et b = points haut et bas de l'axe
    L = [h + (b - h)*t + np.array([bombe[0], bombe[1], 0])*np.sin(np.pi*t) for t in np.linspace(0, 1, n)]; w = np.array([larg/2, 0, 0]); d = np.array([0, prof, 0]); P = np.array([[l + d - w, l - w*.8, l + w*.8, l + d + w] for l in L])
    nappe(piece, mat, P[:, :2], (-1, 0, 0), miroir=h[0] > 1e-6); nappe(piece, mat, P[:, 1:3], (0, -1, 0), miroir=h[0] > 1e-6); nappe(piece, mat, P[:, 2:], (1, 0, 0), miroir=h[0] > 1e-6)
def le_long(L, x): L = np.array(L); return np.array([x, np.interp(x, L[:, 0], L[:, 1]), np.interp(x, L[:, 0], L[:, 2])])
JH = [(0, -2.095, .769), (.10, -2.089, .769), (.20, -2.078, .768), (.30, -2.064, .765), (.405, -2.047, .757), (.545, -2.041, .716), (.62, -2.026, .638), (.70, -1.971, .607), (.80, -1.868, .588)]                # bord du capot, puis dessous du phare (releves)
def avant():                                                                              # calandre Cherrier a pointes et barres galbees ; grande entree basse pour les radiateurs ; une ouie de frein par cote ; angle droit, dans le plan de l'aile
    pc = 'pare_chocs_avant'; n = 9; R_ = lambda xs, zs, es: [nez(x, z, e) for x, z, e in zip(xs, zs, es)]
    b = lambda z, y9, e=0: [np.array(v) for v in ((.922 + DL*.6, y9*.50 - 1.832*.50 + .002 + e, z), (.948 + DL, -1.829 + e, z), (LX, -1.788 + e, z), (LX, YA - passage(z), z))]
    def angle(zs, y9, e=0): o = b(0, y9, e); [v.__setitem__(2, z) for v, z in zip(o, zs)]; o[3][1] = YA - passage(zs[3]); return o
    r0 = [np.array(v) for v in JH] + [np.array([xf(y, z) + .001, y, z]) for y, z in ((-1.765, .690), (-1.735, .728), (-1.705, .742), (-1.660, .748))]; r0[9][0] = .856
    r1 = R_([0, .10, .20, .30, .405, .500, .595, .70, .805], [.700, .699, .695, .686, .664, .610, .592, .575, .562], [.006]*5 + [-.004, .004, .004, 0]) + angle([.612, .655, .690, .728], -1.89); r1[12][1] = -1.660
    r2 = R_([0, .10, .20, .30, .405, .500, .595, .70, .805], [.600, .600, .600, .600, .606, .610, .540, .520, .512], [.004]*5 + [-.004, .004, .006, .003]) + angle([.530, .555, .585, .620], -1.92)
    r3 = R_([0, .10, .20, .30, .385, .500, .590, .70, .805], [.508, .508, .507, .505, .502, .610, .482, .466, .462], [-.004]*5 + [-.004, .002, .004, .001]) + angle([.470, .478, .484, .490], -1.925)
    r4 = R_([0, .10, .20, .30, .385, .470, .575, .70, .805], [.468, .468, .467, .465, .460, .452, .432, .440, .446], [-.016]*6 + [-.010, -.002, 0]) + angle([.448, .450, .452, .454], -1.925)
    r5 = R_([0, .10, .20, .30, .385, .440, .560, .640, .805], [.440, .440, .440, .438, .434, .424, .372, .356, .426], [-.004]*6 + [-.004, 0, 0]) + angle([.428, .428, .428, .428], -1.925)
    r6 = R_([0, .11, .22, .33, .425, .505, .595, .650, .805], [.268]*9, [.002]*9) + angle([.268]*4, -1.925); r7 = R_([0, .11, .22, .33, .425, .505, .595, .650, .805], [.226]*9, [.012]*9) + angle([.226]*4, -1.915, .010)
    P = np.array([r0, r1, r2, r3, r4, r5, r6, r7]); cal = {(i, j) for i in (1, 2) for j in range(5)}; bou = {(5, j) for j in range(5)}; oui = {(5, 7)}; vers = lambda q: np.array([q[0]**3*1.2, -1, .1]) if q[0] < .93 else np.array([1, -.35, .1])
    nappe(pc, lambda i, j: 'satin' if i == 6 else 'peinture', P, vers, cal | bou | oui); ouverture(pc, P, 1, 3, 0, 5, .065, (0, 1, 0)); ouverture(pc, P, 5, 6, 0, 5, .085, (0, 1, 0)); ouverture(pc, P, 5, 6, 7, 8, .070, (-.35, .94, 0))
    for x in (0, .085, .17, .255, .335): barre(pc, 'satin', le_long(r1[:6], x) + [0, .008, -.002], le_long(r3[:5], x*.86) + [0, .010, .002], (x*.20, -.012), .019, .045, 5)
    nappe(pc, 'satin', [[nez(x, z + .006, .016), nez(x, z - .006, .016), nez(x, z - .006, .016) + [0, .05, 0]] for x, z in ((0, .352), (.15, .352), (.30, .352), (.42, .352), (.468, .352))], (0, -1, -.3))
    B = P[:, -1]; nappe(pc, 'noir', np.stack((B, B - [.034, 0, 0]), 1), (0, 1, 0))
    xs = np.array([0, .15, .30, .45, .58, .69, .805, .922 + DL*.6, .948 + DL]); y = np.interp(xs, *P[7][:-1, :2].T); h = np.c_[xs, y, [.228]*9]; e = np.c_[xs, y - np.interp(xs, [0, .7, .948 + DL], [.030, .026, .004]), [.212]*9]; d = e - [0, 0, .012]; q = d + np.c_[-.06*xs, np.minimum(.20, np.where(xs > .5, -1.80 - d[:, 1], .20)).clip(.006), 0*xs]                             # lame noire droite, demontable ; son retour s'arrete avant le pneu braque
    nappe(pc, 'satin', np.stack((h + [0, .03, 0], h, e, d, q), 1), lambda q: np.array([q[0]*.5, -.6, .8 if q[2] > .211 else -.8])); return P
def arriere():                                                                            # joint pris sur la caisse (hayon, dessous du feu, aile) ; epaule nette qui prolonge le dessus de l'aile ; creux en arche Cherrier ; bas noir en retrait, sans diffuseur
    pc = 'pare_chocs_arriere'; XC = .945 + DL; PL = np.array([(0, 2.114), (.15, 2.110), (.30, 2.094), (.42, 2.075), (.50, 2.060), (.545, 2.048), (.585, 2.036), (.64, 2.016), (.72, 1.980), (.83, 1.918), (.90 + DL*.5, 1.876), (XC, 1.832)]); Y = lambda x: float(cr(np.array(x), PL))
    def p(x, z, e=0): s = (Y(min(x + .01, XC)) - Y(max(x - .01, 0)))/(min(x + .01, XC) - max(x - .01, 0)); n = np.hypot(s, 1); return np.array([x + s/n*e, Y(x) - e/n, z])
    def fin(zs, e): return [np.array([LX - e*.4, 1.786 - e*.4, zs[0]]), np.array([LX, YR + passage(zs[1]), zs[1]])]
    c = lambda y, z: np.array([xf(y, z) + .001, y, z])
    r0 = [np.array(v) for v in ((0, 2.052, .702), (.15, 2.050, .702), (.30, 2.041, .702), (.42, 2.026, .703), (.50, 2.010, .706), (.543, 1.998, .716), (.580, 1.984, .802), (.64, 1.968, .812), (.72, 1.935, .798), (.762, 1.880, .828))] + [c(1.815, .806), c(1.770, .797), c(1.725, .790), c(1.665, .784)]
    t = [.655, .655, .655, .656, .660, .665, .672, .680, .690, .704, .718, .730]; r2 = [p(x, z) for x, z in zip(PL[:, 0], t)] + [np.array([LX, 1.780, .740]), np.array([LX, 1.665, .758])]; r1 = [a*.5 + b*.5 for a, b in zip(r0, r2)]
    for j, v in ((0, (0, 2.082, .688)), (1, (.15, 2.079, .688)), (2, (.30, 2.066, .688)), (3, (.42, 2.050, .689)), (4, (.50, 2.032, .692)), (5, (.545, 2.018, .700)), (6, (.583, 2.002, .735)), (7, (.64, 1.984, .742)), (8, (.72, 1.946, .744))): r1[j] = np.array(v)
    r2b = [p(x, z, -.004) for x, z in zip(PL[:, 0], [.632, .632, .631, .628, .618, .612, .610, .610, .612, .614, .616, .618])] + fin((.620, .620), 0)
    X3 = [0, .15, .30, .375, .438, .492, .555, .62, .71, .82, .90 + DL*.5, XC]; r3 = [p(x, z) for x, z in zip(X3, [.602, .602, .600, .592, .568, .528, .492, .484, .480, .480, .482, .484])] + fin((.486, .488), 0)
    X4 = [0, .15, .30, .362, .422, .478, .522, .62, .71, .82, .90 + DL*.5, XC]; r4 = [p(x, z, e) for x, z, e in zip(X4, [.568, .568, .566, .560, .538, .500, .466, .460, .456, .456, .458, .460], [.042]*4 + [.036, .026, .014, .012, .010, .007, .005, .003])] + fin((.462, .464), 0)
    r5 = [p(x, .420, e) for x, e in zip(X4, [.030]*6 + [.024, .014, .010, .007, .005, .003])] + fin((.420, .420), 0); r6 = [p(x, .392, e) for x, e in zip(PL[:, 0], [-.010]*7 + [-.008, -.006, -.004, -.002, 0])] + fin((.392, .392), 0)
    r7 = [p(x, .366, .024) for x in PL[:, 0]] + fin((.366, .366), .012); r8 = [p(x, .282, e) for x, e in zip(PL[:, 0], [.085]*6 + [.080, .072, .062, .050, .040, .032])] + fin((.282, .282), .024)
    P = np.array([r0, r1, r2, r2b, r3, r4, r5, r6, r7, r8]); vers = lambda q: np.array([q[0]**3*1.2, 1, .2]) if q[0] < .93 else np.array([1, .35, .2]); m = lambda i, j: 'satin' if i >= 7 else 'peinture'; nappe(pc, m, P, vers)
    nappe(pc, 'feu', [[P[4, 8]*(1 - t) + P[4, 9]*t + [.002, .003, -.004], P[5, 8]*(1 - t) + P[5, 9]*t + [.002, .003, .004]] for t in (.0, .95)], vers)
    B = P[:, -1]; nappe(pc, 'noir', np.stack((B, B - [.034, 0, 0]), 1), (0, -1, 0)); q = r8 - np.array([(v[0]*.07, .13 if v[0] < .5 else min(.13, max(.004, v[1] - 1.735)), -.012) for v in r8]); nappe(pc, 'satin', np.stack((np.array(r8)[:12], q[:12]), 1), (0, 0, -1)); return P
# ------------------------------------------------ capot : deux nervures qui partent de la calandre, deux sorties d'air grillagees
def capot():
    t = G(lambda n: n == 'vivace_hood_b'); p = t.reshape(-1, 3); H = haut(t, 0, 1, 2)
    E = np.concatenate([a + (np.roll(t, -1, 1).reshape(-1, 3) - a)*f for a in (p,) for f in (0, .25, .5, .75)])          # points le long des aretes
    def cote(y): return E[abs(E[:, 1] - y) < .03][:, 0].max()
    ys = np.linspace(-1.95, -.93, 24); xm = np.array([cote(y) for y in ys]); U = np.array([0, .16, .32, .46, .56, .64, .76, .88, 1.]); V = np.linspace(0, 1, 13); av = lambda x: np.interp(abs(x), [0, .10, .20, .30, .40, .45, .50, .54, .58, .62, .66, .70, .74], [-2.091, -2.086, -2.075, -2.061, -2.044, -2.038, -2.036, -2.036, -2.027, -1.987, -1.945, -1.896, -1.847]); M = p[p[:, 2] > .73]
    ar = lambda x: np.interp(abs(x), [0, .10, .20, .30, .40, .50, .60, .70, .732], YRB)
    YRB = [M[abs(abs(M[:, 0]) - x) < .035][:, 1].max() for x in (0, .10, .20, .30, .40, .50, .60, .69, .715)]
    A = []; gx, gy = np.meshgrid(np.linspace(0, .68, 18), np.linspace(-2.05, -1.0, 26)); g = np.array([(x, y, H(x + 1e-3, y)) for x, y in zip(gx.ravel(), gy.ravel())]); g = g[np.isfinite(g[:, 2])]; base = lambda x, y: np.stack([np.ones_like(x), y + 1.5, (y + 1.5)**2, (y + 1.5)**3, x**2, x**2*(y + 1.5), x**4], -1); k = np.linalg.lstsq(base(g[:, 0], g[:, 1]), g[:, 2], rcond=None)[0]; P = np.zeros((len(V), len(U), 3))
    for i, v in enumerate(V):
        for j, u in enumerate(U):
            x = .7*u
            for _ in range(12): y = av(x) + (ar(x) - av(x))*v; x = u*np.interp(y, ys, xm)
            z = float(base(np.array(x), np.array(y)) @ k); ne = np.interp(x, [.0, .24 + .16*v, .29 + .18*v, .40 + .20*v], [.006, .010, .000, .0])*np.interp(v, [0, .12, .85, 1], [0, 1, 1, .3])    # table centrale relevee, arete qui s'ouvre vers le pare-brise
            zb_ = np.interp(x, [0, .1, .2, .3, .4, .45, .5, .54, .58, .62, .66, .70, .74], [.772, .772, .771, .768, .760, .753, .735, .715, .714, .733, .751, .767, .782]); q = [H(x*f, y + e) for f in (1, .985, .96) for e in (0, .012, -.012)]; q = [w for w in q if w == w]; zq = np.median(q) if q else z; b = max(min(1, (min(u, 1) - .80)/.2), 0, 1 - v/.14, (v - .92)/.08); P[i, j] = x, y, (z + ne)*(1 - b) + (zb_ if i == 0 else zq)*b
    for i in range(4, 11):                                                                 # sortie en croissant, pointue aux deux bouts : trait des capots Cherrier
        t = (i - 4)/6; xi = .455 + .17*t**1.7; w = .062*np.sin(np.pi*t)**.8
        for j, x in ((4, xi - .05), (5, xi), (6, xi + w)): P[i, j] = x, P[i, j, 1], np.interp(x, P[i, :, 0], P[i, :, 2])
    tr = {(i, 5) for i in range(4, 10)}; nappe('capot', 'peinture', P, (0, -.2, 1), tr); ouverture('capot', P, 4, 10, 5, 6, .028, (0, 0, -1), 0, 'grille', 'satin'); return P
# ------------------------------------------------ prise d'air de toit : basse, bouche large, queue fondue dans le toit
def prise():                                                                              # un seul volume tendu : dessus plat, flancs droits, bouche en trapeze au ras du pare-brise, queue effilee
    t = G(lambda n: n in ('vivace_roof', 'vivace_body')); H = haut(t, 0, 1, 2); L = []; zr = lambda x, y: H(x + 1e-3, max(y, -.285)) - .24*max(0, -.285 - y)
    for y, w, h in ((-.335, .200, .050), (-.27, .204, .064), (-.12, .200, .066), (.04, .182, .054), (.18, .146, .033), (.28, .092, .010), (.315, .060, .001)): L.append([(x, y, zr(x, y) + .001 + hh) for x, hh in ((0, h), (.52*w, h*.985), (.84*w, h*.90), (.89*w, h*.80), (w, 0))])
    L = np.array(L); nappe('prise_air', 'satin', L, lambda q: np.array([q[0]*3, -.1, 1])); f = L[0]; c = np.array([0, f[0, 1], f[-1, 2] + .004]); fo = c + (f - c)*[.93, 1, .86]; nappe('prise_air', 'satin', np.stack((f, fo), 1), (0, -1, 0)); d = fo + [0, .09, .008]; nappe('prise_air', 'trou', np.stack((fo, d), 1), lambda q: np.array([-q[0]*4, 0, -1])); k = np.array([0, d[0, 1], d[-1, 2]]); tri('prise_air', 'trou', [x if np.cross(x[1] - x[0], x[2] - x[0])[1] < 0 else x[::-1] for x in (np.array((d[i], d[i + 1], k)) for i in range(4))]); b = np.stack((fo[-1], d[-1])); nappe('prise_air', 'satin', np.stack((b, b*[0, 1, 1]), 1), (0, 0, 1))
# ------------------------------------------------ vitres laterales : bande d'aeration arriere a 6 trous, trappe coulissante avant
def vitres():
    for nom, cote in (('vivace_doorglass_RL', 0), ('vivace_doorglass_FL', 1)):
        t = G(lambda n: n == nom); X = haut(t, 1, 2, 0); p = t.reshape(-1, 3); c = np.linspace(p[:, 1].min(), p[:, 1].max(), 60); th = np.array([p[abs(p[:, 1] - y) < .04][:, 2].max() if (abs(p[:, 1] - y) < .04).any() else np.nan for y in c]); g = lambda y, z, e: np.array([next((v for v in (X(y, z), X(y, z - .01), X(y, z - .02), X(y - .01, z - .01), X(y + .01, z - .01)) if v == v), .66) + e, y, z])
        zt = lambda y: next(z for z in np.arange(1.36, .9, -.002) if X(y, z) == X(y, z))
        if cote == 0:
            Y = np.linspace(.40, .93, 9); H_ = np.array([min(zt(y) - .012, 1.32) for y in Y]); nappe('vitres', 'bande', [[g(y, h, .0015), g(y, h - .062, .0015)] for y, h in zip(Y, H_)], (1, 0, .3))
            for k in range(6):
                y0 = .40 + .53*(k + .5)/6; h = np.interp(y0, Y, H_) - .031; e = [g(y0 + .031*np.cos(a), h + .020*np.sin(a), .003) for a in np.arange(10)*np.pi/5]; m = g(y0, h, .003); tri('vitres', 'trou', [x if np.cross(x[1] - x[0], x[2] - x[0])[0] > 0 else x[::-1] for x in (np.array((m, e[i], e[(i + 1) % 10])) for i in range(10))])
        else:
            a, b, z0, z1 = -.17, .13, .985, 1.165; K = [(a, z0), (b, z0), (b, z1), (a, z1)]; w = .012
            for (y0, q0), (y1, q1) in zip(K, K[1:] + K[:1]): m = np.array([(a + b)/2, (z0 + z1)/2]); s = lambda y, z: (y + np.sign(m[0] - y)*w, z + np.sign(m[1] - z)*w); nappe('vitres', 'bande', [[g(y0, q0, .003), g(*s(y0, q0), .003)], [g(y1, q1, .003), g(*s(y1, q1), .003)]], (1, 0, .3))
def normales(P, ang=33):                                                                 # lissage par angle, points soudes
    f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn = f/np.linalg.norm(f, axis=1)[:, None]; _, i = np.unique(np.round(P.reshape(-1, 3), 4), axis=0, return_inverse=True); i = i.ravel(); o = np.argsort(i, kind='stable'); N = np.zeros((len(i), 3)); c = np.cos(np.radians(ang)); s = np.r_[0, np.where(np.diff(i[o]))[0] + 1, len(o)]
    for a, b in zip(s[:-1], s[1:]): k = o[a:b]; F, W = fn[k//3], f[k//3]; N[k] = ((F @ F.T > c)[:, :, None]*W[None]).sum(1)
    return (N/np.linalg.norm(N, axis=1)[:, None]).reshape(-1, 3, 3)
if __name__ == '__main__':
    AVANT = (sys.argv + ['C'])[1] if len(sys.argv) > 1 and '=' not in sys.argv[1] else 'C'; PA, PR = ailes(); bas(PA, PR); avant(); arriere(); capot(); prise(); D = {}; pc = {}
    PE = [k for k in T if k[1] == 'peinture' and k[0] in ('elargisseurs', 'pare_chocs_avant', 'pare_chocs_arriere')]; tous = normales(np.concatenate([np.concatenate(T[k]) for k in PE])); NC = {}; a = 0
    for k in PE: n = sum(map(len, T[k])); NC[k] = tous[a:a + n]; a += n                       # l'eclairage passe sans marche de l'aile au pare-chocs
    for piece in {k[0] for k in T}:
        ks = [k for k in T if k[0] == piece]; P = [np.concatenate(T[k]) for k in ks]; N = normales(np.concatenate(P)); a = 0; pc[piece] = sum(map(len, P)); assert np.isfinite(N).all() and np.isfinite(np.concatenate(P)).all(), piece
        for k, p in zip(ks, P): D['%s|%s|p' % k] = p; D['%s|%s|n' % k] = NC.get(k, N[a:a + len(p)]); a += len(p)
    B = json.load(open(R + '/3D/ext_budget.json', encoding='utf8')); C = {'elargisseurs': 'elargisseurs_plats_ailes_4_et_portes_2', 'bas_de_caisse': 'bas_de_caisse_les_2', 'pare_chocs_avant': 'pare_chocs_avant_et_lame', 'pare_chocs_arriere': 'pare_chocs_arriere', 'capot': 'capot', 'prise_air': 'prise_air_toit', 'vitres': 'vitres_laterales_polycarbonate_et_2_trappes'}
    for k, v in pc.items(): print('%-20s %5d triangles, budget %5d %s' % (k, v, B[C[k]][1], 'OK' if v <= B[C[k]][1] else 'DEPASSE'))
    Q = np.concatenate([v.reshape(-1, 3) for k, v in D.items() if k.endswith('p')]); print('boite', Q.min(0).round(3), Q.max(0).round(3)); np.savez_compressed(R + '/3D/ext_silhouette_%s.npz' % AVANT, _ote=json.dumps(OTE), **D)
