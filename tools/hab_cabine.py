# Portes, mousses de choc, repose-pieds, lave-glace, extincteurs, trousse de secours, lampe, coupe-sangles.
# D'apres References/skoda_volant.jpg, skoda_tableau_de_bord.jpg, skoda_arceau_porte.jpg, skoda/skoda_extincteurs_trousse.jpg
from hab_outils import *
def _panneau(p, m, Yk, bas, haut, s, rel, lig, col, dens, prof):                          # panneau de porte : Yk/bas/haut = contour ; prof(v) = saillie vers l'interieur selon la hauteur
    ys = np.linspace(Yk[0], Yk[-1], 61); zb = np.interp(ys, Yk, bas); zh = np.interp(ys, Yk, haut); G = []
    for v in np.linspace(0, 1, 49):
        bord = np.minimum(1, np.minimum(ys - ys[0], ys[-1] - ys)/.025); G.append(np.stack((s*(rel - prof(v)*np.sqrt(np.clip(bord*(2 - bord), 0, 1))), ys, zb + (zh - zb)*v), 1))
    return p.nappe(m, np.array(G), lig, col, False, dens=dens, vers=(-s, 0, 0))
def porte_arriere(nom, s):
    p = Piece(nom, .6); Yk = [.385, .42, .74, .82, .89, .945]; bas = [.400, .392, .405, .555, .690, .800]; haut = [.960, .965, .985, .990, .990, .980]
    prof = lambda v: .003 + .007*min(1, min(v, 1 - v)/.03)
    q = _panneau(p, 'carbone', Yk, bas, haut, s, .7315, [0, 2, 46, 48], [0, 2, 20, 36, 44, 52, 58, 60], .6, prof); W = lambda y, z, h=0: A(s*(.7215 - h), y, z); n = -X*s; xr = unit(np.cross(Z, n))
    for y, z in ((.42, .43), (.42, .69), (.42, .93), (.58, .955), (.58, .425), (.70, .43), (.74, .95), (.90, .95), (.775, .53), (.850, .675)): q.vis(W(y, z), n, .0042, 'inox')      # vis a rondelle tout autour
    p.prisme('carbone', W(.590, .690, -.0004), xr, Z, [(-s*y, z) for y, z in arrondi([(-.135, -.225), (.105, -.225), (.200, .070), (.215, .225), (-.135, .225)][::-s], .030, 2)], .0046, .0020, bl=.0030, dens=.6)      # panneau embouti
    if s > 0:
        for z in (.555, .625, .695, .765, .835): p.prisme('carbone', W(.575 + (z - .555)*.10, z, .0038), xr, Z, rrect(.190, .024, .0100, 1), .0046, .0020, bl=.0026, dens=.7)
    t = sangle(p, 'sangle_rouge', [W(.462, .905, .0050), W(.470, .905, .0052), W(.495, .904, .0175), (W(.520, .903, .0205)), W(.545, .902, .0175), W(.570, .901, .0052), W(.578, .901, .0050)], .0260, Z, tol=.0020, dens=1.2, couture=(.06, .94))      # sangle de tirage
    for y in (.468, .572): b = p.tour('noir', W(y, .9035, .0060), n, [(0, .0085), (.0020, .0075), (.0020, 0)], 8, 28, .0005, dens=2.); b.vis(W(y, .9035, .0080), n, .0038, 'inox')
    if s < 0:                                                                            # panneau SOS / OK plie, obligatoire a bord (A3), tenu par deux elastiques derriere le copilote
        o = W(.590, .690, .0062); b = p.boite('blanc', o, (.297, .210, .0040), .0008, xr, Z, bl=0, dens=.8); e = pastille(p, 'papier', o + n*.0021, xr, Z, .293, .206, 1.5); signe(e, 'b_rouge', 'SOS', o + n*.0021, xr, Z, .1180)
        for y in (-.105, .105): sangle(p, 'cordon', [W(.590 + y, .690 - .122, .0044), W(.590 + y, .690 - .108, .0086), W(.590 + y, .690 + .108, .0086), W(.590 + y, .690 + .122, .0044)], .0120, xr, tol=.0015, dens=.8, lisse=False)
    return p
def filet_arceau(nom, s):                                                                # filet lateral tendu entre l'arceau principal et la jambe arriere, comme derriere les baquets sur References/skoda_sieges.jpg
    p = Piece(nom, .5); C = np.array([(.619, .500, .700), (.512, 1.010, .800), (.472, .930, 1.010), (.545, .505, 1.225)]); f = lambda u, v: ((1 - u)*(1 - v)*C[0] + u*(1 - v)*C[1] + u*v*C[2] + (1 - u)*v*C[3] + A(.010*np.sin(np.pi*u)*np.sin(np.pi*v), 0, -.006*np.sin(np.pi*u)*v))*A(s, 1, 1); la, ha, pas = .52, .38, .068
    for sg in (1, -1):
        for c in np.arange(-ha, la + ha, pas) + pas/2:
            x0, x1 = (max(0, c), min(la, c + ha)) if sg > 0 else (max(0, c - ha), min(la, c))
            if x1 - x0 > .02: p.tube('cordon', [f(x/la, np.clip((x - c if sg > 0 else c - x)/ha, 0, 1)) for x in np.linspace(x0, x1, 7)], .0016, 3, tol=.0120, dens=.3, pas=.02)
    B = [f(0, 0), f(1, 0), f(1, 1), f(0, 1)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): p.tube('sangle', [B[a], B[b]], .0045, 5, dens=.6, lisse=False)
    T = {'av': lambda z: A(s*np.interp(z, [.37, 1.07, 1.30], [.62, .61, .52]), .465, z), 'ar': lambda y: A(s*np.interp(y, [.72, .97, 1.24], [.48, .46, .47]), y, np.interp(y, [.48, .72, .97, 1.24], [1.35, 1.18, 1.01, .82])), 'ba': lambda y: A(s*np.interp(y, [.47, .66, .84, 1.03, 1.22], [.62, .59, .55, .51, .48]), y, np.interp(y, [.47, .66, .84, 1.03, 1.22], [.67, .71, .74, .78, .81]))}
    for a, b, d in ((f(0, .12), T['av'](.765), T['av'](.80) - T['av'](.73)), (f(0, .85), T['av'](1.140), T['av'](1.17) - T['av'](1.11)), (f(1, .5), None, None), (f(.75, 0), T['ba'](.885), T['ba'](.90) - T['ba'](.87)), (f(.2, 0), T['ba'](.600), T['ba'](.62) - T['ba'](.58)), (f(.9, 1), T['ar'](.915), T['ar'](.93) - T['ar'](.90)), (f(.35, 1), T['ar'](.690), T['ar'](.70) - T['ar'](.68))):
        if b is None: continue
        d = unit(d); p.tour('velcro', b - d*.011, d, [(0, .0238), (.0220, .0238)], 8, 40, 0, dens=.7); m_ = unit(np.asarray(a) - b); sangle(p, 'velcro', [b + m_*.0225, np.asarray(a)], .0180, d, tol=.002, dens=.7, lisse=False)
    return p
def mousse(nom, s):                                                                      # mousse moulee posee sur les tubes de porte, entre le baquet et la porte. Commence a -.15 : plus en avant, elle tombe entre deux points de caisse et se dechire au choc
    p = Piece(nom, .85); ys = np.array([-.150, -.135, -.115, -.08, .00, .08, .16, .24, .315, .352]); bar = np.interp(ys, [-.3, -.2, -.1, 0, .1, .4], [.668, .663, .675, .700, .742, .845]); H = np.array([.050, .078, .088, .080, .064, .056, .058, .066, .074, .056]); B_ = np.array([-.004, -.030, -.055, -.070, -.075, -.075, -.070, -.055, -.040, -.010]); t = np.linspace(0, 1, 73); k = np.linspace(0, 1, len(ys)); f = lambda v: np.interp(t, k, v); Yf, Bf, Hf, Lf = f(ys), f(bar), f(H), f(B_)
    li = lambda a: np.convolve(np.pad(a, 5, 'reflect', reflect_type='odd'), np.ones(11)/11, 'valid'); Yf, Bf, Hf, Lf = li(Yf), li(Bf), li(Hf), li(Lf); G = []
    for i in range(73):
        e = min(1, min(t[i], 1 - t[i])/.05); e = .55 + .45*np.sqrt(e*(2 - e)); x0, x1 = .664 - np.interp(Yf[i], [.20, .28], [.036, .040])*e, .664 + .040*e; zm = Bf[i]; top, low = zm + Hf[i]*e, zm + Lf[i]*e; P = arrondi([(x0, low), (x1, zm + .004), (x1, top - .012), (x0 + .010, top)], .020, 9); G.append(np.stack((s*P[:, 0], np.full(len(P), Yf[i]), P[:, 1]), 1))
    n = len(G[0]); q = p.nappe('mousse', np.array(G), [0, 3, 10, 18, 27, 36, 45, 54, 63, 69, 72], sorted({int(round(j*n/12)) for j in range(12)}), bouts=(1, 1), dens=1.1)
    for y in (-.12, .20):                                                                # sangles noires a crans qui tiennent la mousse au tube
        i = int(np.argmin(abs(Yf - y))); g = np.array(G[i]); c = g.mean(0); q.dnappe('noir', [np.array(g) + (g - c)*.035 + A(0, d, 0) for d in (-.007, .007)]); q.dnappe('noir', [np.array(g) + (g - c)*w + A(0, d, 0) for d, w in ((-.0072, 0), (-.0070, .035))]); q.dnappe('noir', [np.array(g) + (g - c)*w + A(0, d, 0) for d, w in ((.0070, .035), (.0072, 0))]); q.dboite('noir', A(s*(.664 - .037), Yf[i], Bf[i] + .030), (.018, .022, .008), Y*s, Z, .001)
    # montant arriere : mousse haute a hauteur d'epaule
    G = []; zs = np.linspace(.862, 1.075, 41)
    for i, z in enumerate(zs): e = min(1, min(i, 40 - i)/4); e = .6 + .4*np.sqrt(e*(2 - e)); xo = np.interp(z, [.86, 1.0, 1.08], [.708, .706, .682]); P = arrondi([(-.026, -.066), (.026, -.066), (.026, .066), (-.026, .066)], .018, 6)*[e, e]; G.append(np.stack((s*(xo - .026 + P[:, 0]), .288 + P[:, 1] + (z - .86)*.10, np.full(len(P), z)), 1))
    n = len(G[0]); q = p.nappe('mousse', np.array(G), [0, 3, 14, 26, 37, 40], sorted({int(round(j*n/12)) for j in range(12)}), bouts=(1, 1), dens=1.)
    return p
def _tole(p, o, x, y, L, H, r, ep=.003, pas=.024, vide=(), dens=1., bord=(.016, .020)):     # plaque alu pliee : deux joues relevees, trous a collet emboutis en quinconce (dans le relief), dessous ferme
    x, y = unit(x), unit(y); z = np.cross(x, y); a = L/2; prof = np.array([(-a - ep, r), (-a, r), (-a, .009), (-a + .003, .0025), (-a + .009, 0), (a - .009, 0), (a - .003, .0025), (a, .009), (a, r), (a + ep, r)]); W = lambda v, h=0: o + x*v[0] + y*v[1] + z*h
    q = p.nappe('alu_strie', np.array([[W((u, H*k), h) for u, h in prof] for k in (0, .5, 1)]), [0, 2], [0, 1, 4, 5, 8, 9], False, dens=dens, vers=z); p.prisme('alu', o - z*(ep + .0003) + y*H/2, x, y, [(-a, -H/2), (a, -H/2), (a, H/2), (-a, H/2)], ep, .001, moins='h', dens=.3)
    n = int((L - 2*bord[0])/pas); m = int((H - 2*bord[1])/(pas*.866)); q.trous = 0
    for i in range(m + 1):
        for k in range(n + 1):
            u = (k - n/2 + (.5 if i % 2 else 0))*pas; v = H/2 + (i - m/2)*pas*.866
            if abs(u) > a - bord[0] or any(a0 < u < a1 and b0 < v < b1 for a0, a1, b0, b1 in vide): continue
            c = W((u, v)); q.dtour('alu_vif', c - z*.0004, z, [(0, .0084), (.0012, .0074), (.0022, .0062), (.0022, .0052)], 24, .0003); q.dtour('noir_fond', c + z*.0004, z, [(0, .0053), (.0001, 0)], 20, 0); q.trous += 1
    return q, z
POUSSOIRS = [(-.118, 'FLASH', 'common:highbeam'), (0, 'HORN', 'common:horn'), (.118, 'HAZARD', 'common:toggle_hazard_signal')]       # chacun commande une vraie fonction
def repose_copilote():                                                                    # meme place et meme pente que la Skoda (skoda_tableau_de_bord.jpg), en alu comme demande apres l'essai du 27/12
    p = Piece('repose_copilote', 1.); o = A(-.372, -.587, .291); y = unit(A(0, -.725, .69)); x = -X; q, z = _tole(p, o, x, y, .355, .322, .022, vide=((-.2, .2, .245, .33), (-.178, -.140, .0, .33), (.140, .178, .0, .33), (-.2, .2, .074, .086)))
    for a in (-.158, .158): [q.vis(o + x*a + y*b, z, .0045) for b in (.028, .160, .300)]
    for a, t, _ in POUSSOIRS:           # poussoirs au pied
        c = o + x*a + y*.284 + z*.0003; m = p.tour('usine', c, z, [(0, .0092), (.0022, .0092), (.0036, .0078), (.0036, .0058)], 12, 40, .0005, dens=2.4); m.part = 'pied_a'; m = p.tour('b_vert', c + z*.0030, z, [(0, .0056), (.0026, .0052), (.0034, 0)], 10, 36, .0008, dens=2.4); m.part = 'pied_b'
        e = pastille(p, 'noir', o + x*a + y*.264 + z*.0006, x, y, .034, .0095, 4.); signe(e, 'blanc', t, o + x*a + y*.264 + z*.0006, x, y, .0056)
    for a in (-.120, .120): b = p.prisme('alu', o + x*(a - .0015) - z*.0036 + y*.010, y, -z, [(0, 0), (.300, 0), (.300, .016), (.230, .010), (.040, .010)], .003, .0006, moins='', dens=.5)
    b = p.boite('alu', A(-.372, -.5795, .2745), (.330, .022, .003), .0008, X, Y, bl=0, dens=.6); [b.vis(A(-.372 + s*.140, -.5790, .2760), Z, .0045) for s in (-1, 0, 1)]      # equerre vissee au plancher, sous le bas de la plaque
    return p
def repose_pilote():                                                                     # talonniere sous les pedales, puis cale-pied gauche
    p = Piece('repose_pilote', 1.); o = A(.370, -.440, .2792); q, z = _tole(p, o, -X, -Y, .262, .236, .012, .0025, vide=((-.2, .2, .100, .112),))
    for a in (-.108, .108): [q.vis(o + X*a - Y*b, z, .0045) for b in (.020, .216)]
    G = [[A(x_, -.440 + r*np.sin(t), .2792 + r*np.cos(t) - r) for x_ in (.239, .501)] for r, t in ((.007, 0), (.007, .7), (.007, 1.45))]; p.nappe('alu_vif', np.array(G), [0, 1, 2], [0, 1], False, dens=.8, vers=(0, 1, .4))
    c = A(.556, -.588, .304); y = unit(A(0, -.150, .128)); q, z = _tole(p, c, -X, y, .078, .200, .009, .0025, pas=.021, bord=(.010, .016)); [q.vis(c + y*b, z, .0042) for b in (.010, .190)]
    for s in (-1, 1): p.prisme('alu', c + X*(s*.030 - .0015) + y*.012 - z*.0029, y, -z, [(0, 0), (.176, 0), (.176, .010), (.062, .014 if s else .0), (.0, .016)], .003, .0006, moins='', dens=.5)      # deux pattes pliees jusqu'au plancher
    return p
def lave_glace():
    p = Piece('lave_glace', 1.); c = A(.560, -.446, .2765); L, l, H = .150, .082, .150; G = []
    for z, k in ((0, .90), (.004, .97), (.012, 1), (.060, 1), (.064, .985), (.070, .985), (.074, 1), (.128, 1), (.138, .97), (.146, .88), (.150, .74)): P = rrect(l*k, L*k, .018*k, 7); G.append(np.stack((c[0] + P[:, 0], c[1] + P[:, 1], np.full(len(P), c[2] + z)), 1))
    q = p.nappe('bocal', np.array(G), [0, 2, 7, 9, 10], [0, 3, 6, 7, 10, 13, 14, 17, 20, 21, 24, 27], bouts=(0, 1), dens=1.1)
    for z in (.040, .070, .100): q.dboite('gris', c + A(-l/2 - .0002, .045, z), (.0008, .012, .0010), X, Y, .0001)
    p.tour('noir', c + A(0, .038, H - .002), Z, [(0, .017), (.004, .0215), (.018, .0205), (.020, .017), (.020, 0)], 12, 40, .001, dens=1.4).dtour('noir', c + A(0, .038, H + .006), Z, [(0, .0212), (0, .0222), (.008, .0218), (.008, .0205)], 24, 0)
    p.tour('noir', c + A(0, -.040, H - .004), Z, [(0, .014), (.012, .014), (.012, .009), (.024, .009), (.024, 0)], 10, 32, .001, dens=1.2); p.tube('gomme', [c + A(0, -.040, H + .018), c + A(.004, -.050, H + .045), c + A(.004, -.100, H + .010), A(.556, -.562, .290), A(.556, -.600, .2815), A(.556, -.700, .287), A(.556, -.775, .325), A(.552, -.800, .350)], .0042, 6, tol=.003, dens=.6)
    t = sangle(p, 'sangle', [c + A(-l/2 - .012, 0, .001), c + A(-l/2 - .0022, 0, .012), c + A(-l/2 - .0022, 0, .130), c + A(-l/2 + .012, 0, H + .0015), c + A(l/2 - .012, 0, H + .0015), c + A(l/2 + .0022, 0, .130), c + A(l/2 + .0022, 0, .012), c + A(l/2 + .012, 0, .001)], .025, Y, tol=.002, dens=.8, lisse=False)
    return p
def _bouteille(p, m, a, d, L, r, n, nh, dens):                                            # fond bombe, epaule ronde, col
    t = np.linspace(0, np.pi/2, 5); u = np.linspace(0, np.pi/2, 12); pf = lambda t: [(0, 0)] + [(r*.45*(1 - np.cos(q)), r*np.sin(q)) for q in t[1:]] + [(L - r*.95 + r*.95*np.sin(q), max(.014, r*np.cos(q))) for q in t[:-1]] + [(L + .006, .014)]
    return p.tour(m, a, d, pf(t), n, nh, 0, dens=dens, det=pf(u))
def _collier(p, a, d, u, f, r, n, nom, leve=True):                                       # collier inox a bande perforee, tete a vis et levier a bout rouge
    v = np.cross(u, d); c = a + d*f; q = p.tour('inox', c - d*.0080, d, [(0, r + .0015), (.0160, r + .0015)], n, 72, 0, dens=1.); q.H = []; q.dtour('inox', c - d*.0080, d, [(0, r*.985), (0, r + .0012), (.0010, r + .0017), (.0150, r + .0017), (.0160, r + .0012), (.0160, r*.985)], 72, .0002); q.part = nom
    for k in np.linspace(.30, 2.2, 22): e = np.cos(k)*u - np.sin(k)*v; q.dboite('noir_fond', c + e*(r + .0016), (.0085, .0022, .0006), d, np.cross(e, d), .0001)      # fentes du collier, d'un seul cote
    w = c + u*(r + .0058); h = p.boite('inox', w, (.0170, .0270, .0085), .0012, d, v, bl=.0014, dens=1.4); h.part = nom + 'b'; h.dboite('noir_fond', w + u*.0043 - v*.0040, (.0110, .0100, .0004), d, v, 0); h.dtour('usine', w - v*.0130, -v, [(0, .0042), (.0030, .0042), (.0036, .0030), (.0036, 0)], 6, .0003); h.dtour('noir_fond', w - v*.0165, -v, [(0, .0022), (.0003, 0)], 6, 0)
    if leve: k = p.prisme('inox', w + v*.0080 + u*.0042 - d*.0060, unit(v + u*.18), unit(u - v*.18), [(-.0180, 0), (.0200, 0), (.0200, .0022), (-.0180, .0022)], .0120, .0004, moins='', dens=1.4); k.part = nom + 'c'; k.dboite('encre_rouge', w + v*.0230 + u*.0080, (.0124, .0100, .0030), d, unit(v + u*.18), .0004)
def extincteur_main():                                                                   # 2 kg, aux pieds du copilote, d'apres References/skoda/skoda_extincteurs_trousse.jpg
    p = Piece('extincteur_main', 1.1); r = .050; a = A(-.245, -.428, .2765 + .012 + r); d = -X; L = .262; q = _bouteille(p, 'peint_rouge', a, d, L, r, 16, 72, .9); u = unit(A(0, .55, .85)); v = np.cross(u, d)
    q.dtour('noir', a + d*.0300, d, [(0, r*.99), (.0004, r + .0003), (.0012, r + .0003), (.0016, r*.99)], 72, 0)
    e = pastille_ronde(p, q, 'etiq', u, r, .0640, .1810, 5, 16, 1.9); lx = -v if np.cross(-v, d) @ u > 0 else v; signe_cyl(e, 'encre_rouge', 'ext_rouge', a + d*.1225, d, e.um, lx, .1160); signe_cyl(e, 'noir', 'ext_noir', a + d*.1225, d, e.um, lx, .1160)
    for f in (.046, .199): _collier(p, a, d, u, f, r, 16, 'colext')
    b = p.prisme('carbone', A(a[0] - L*.5, a[1], .2768), X, Y, rrect(.250, .098, .010, 2), .006, .001, dens=.9); [b.vis(A(a[0] - L*.5 + s*.112, a[1] + t*.038, .2828), Z, .0032) for s in (-1, 1) for t in (-1, 1)]
    for f in (.046, .199): s_ = p.boite('alu_noir', A(a[0] - f, a[1], .2768 + .012), (.022, .070, .014), .001, X, Y, dens=.7); s_.part = 'socle'
    # tete en laiton nickele, manometre, poignees noires, goupille et son etiquette en carton
    o = a + d*(L + .004); q = p.tour('usine', o, d, [(0, .0160), (.0070, .0160), (.0070, .0125), (.0340, .0125), (.0340, 0)], 10, 40, .001, dens=1.5); [q.dtour('usine', o + d*(.0080 + .0018*k), d, [(0, .0122), (.0006, .0130), (.0014, .0122)], 40, 0) for k in range(4)]
    m = p.tour('usine', o + d*.021 + u*.008, u, [(0, .0120), (.0125, .0130), (.0125, 0)], 12, 48, .0008, dens=2.6); c = o + d*.021 + u*.0206; m.dtour('etiq', c, u, [(0, .0110), (.0003, .0110), (.0003, 0)], 40, 0)
    for k, mat in ((-1.05, 'encre_rouge'), (0, 'b_vert'), (1.05, 'encre_rouge')): m.dnappe(mat, [[c + u*.0005 + (np.cos(x)*d + np.sin(x)*v)*q_ for x in np.linspace(k - .5, k + .5, 9)] for q_ in (.0098, .0070)], False); a_, V, f_ = m.H[-1]; m.H[-1] = (a_, V, np.vstack((f_, f_[:, ::-1])))
    m.dboite('noir', c + u*.0009 + d*.0036, (.0100, .0009, .0004), d, v, 0); m.dtour('noir', c + u*.0005, u, [(0, .0016), (.0008, .0014), (.0008, 0)], 16, 0)
    for k, e in ((-.0060, .0), (.0110, .024)): h = p.prisme('laque', o + d*.024 + v*k - u*.0075, d, v, [(-.004, 0), (.030, .002 + e*.35), (.070, .0085 + e*.85), (.100, .010 + e), (.100, .017 + e), (.068, .0165 + e*.85), (.028, .010 + e*.35), (-.004, .009)], .015, .0022, bl=.0018, moins='', lisse=.5, dens=1.3)
    g = o + d*.040 + u*.0115 + v*.0085; q = p.tour('inox', g, v, [(0, .0105), (.0022, .0105), (.0022, .0078), (0, .0078)], 10, 40, .0004, dens=1.6); q.dtube('inox', [g + u*(-.0105) + v*x for x in (-.030, .002)], .0013, 8, lisse=False)
    x = unit(d*.35 + v*.94); y = unit(np.cross(u, x)); e = p.boite('kraft_clair', g + v*.0230 + u*.0035 - d*.010, (.0360, .0190, .0008), .0001, x, y, moins='', dens=1.8); e.dtour('usine', g + v*.0230 + u*.0040 - d*.010 - x*.0145, u, [(0, .0026), (.0003, .0026), (.0003, .0013)], 20, 0); return p
def extincteur_auto():                                                                   # systeme automatique 3 kg et trousse de secours, derriere la traverse, sous l'arriere du siege copilote
    p = Piece('extincteur_auto', 1.); r = .062; a = A(-.205, .292, .2765 + .010 + r); d = -X; L = .300; q = _bouteille(p, 'peint_vert', a, d, L, r, 16, 72, .85); u = unit(A(0, .75, .65)); v = np.cross(u, d)
    e = pastille_ronde(p, q, 'etiq_jaune', u, r, .0790, .2030, 3, 16, 1.7); lx = d if np.cross(u, d) @ Z > 0 else -d; signe_cyl(e, 'noir', 'auto_noir', a + d*.1410, d, e.um, lx, .0640)
    for i, f in enumerate((.052, .228)): _collier(p, a, d, unit(A(0, .30, .95)), f, r, 16, 'colauto', False)
    c = a + u*(r + .0140) + unit(A(0, -.65, .75))*.040 + d*.030; q = p.tour('laque', c, d, [(0, 0), (0, .0115), (.185, .0115), (.185, 0)], 10, 44, .0015, dens=1.3); q.dtour('peint_vert', c + d*.080, d, [(0, .0114), (0, .0135), (.026, .0135), (.026, .0114)], 44, .0006); q.dtour('etiq', c + d*.120, d, [(0, .0116), (.034, .0116)], 44, 0); [q.dboite('noir', c + d*(.125 + .004*k) + u*.0117, (.0012, .012 - .004*(k % 2), .0002), d, v, 0) for k in range(6)]
    p.tour('usine', c - d*.022, d, [(0, .0055), (.010, .0055), (.010, .0080), (.022, .0080)], 8, 32, .0006, dens=1.2); p.tour('usine', a + d*(L + .004), d, [(0, .0160), (.016, .0160), (.016, .010), (.030, .010), (.030, 0)], 10, 36, .001, dens=1.2).ecrou(a + d*(L + .020), d, .0085, 'usine')
    p.tube('inox', [a + d*(L + .030), a + d*(L + .050) + A(0, .004, .010), A(-.592, .325, .335), A(-.598, .372, .300), A(-.598, .405, .420)], .0032, 6, tol=.002, dens=.9)
    for f in (.052, .228): s_ = p.boite('alu_noir', A(a[0] - f, a[1], .2765 + .008), (.024, .090, .016), .001, X, Y, dens=.6); s_.part = 'socle_auto'
    # trousse de secours : pochette de film blanc souple, serree au milieu, plis qui rayonnent depuis le lien
    o = A(-.350, .418, .2765); na, nb = 110, 88; t = np.linspace(0, 1, na); b = np.arange(nb)/nb*2*np.pi; sg = lambda w, e: np.sign(w)*np.abs(w)**e; e = np.sqrt(np.clip(1 - np.abs(2*t - 1)**8, 0, 1)); m = 1 - .34*np.exp(-((t - .5)/.055)**2); ry, rz = .044*e*m + .002, .046*e*m + .002
    G = np.stack((np.repeat((o[0] - .135 + .270*t)[:, None], nb, 1), o[1] + sg(np.cos(b), .75)[None]*ry[:, None], o[2] + .049 + sg(np.sin(b), .75)[None]*rz[:, None]), -1); C = G.mean(1, keepdims=True); n = G - C; n /= np.maximum(np.linalg.norm(n, axis=2), 1e-9)[..., None]; x = np.abs(t - .5)[:, None]
    G = G + n*(.0030*np.exp(-x/.11)*np.sin(b*15 + 4*bruit3(G, .05, 51))*np.clip(x/.03, .25, 1) + .0020*bruit3(G, .035, 52) + .0014*np.exp(-(bruit3(G, .030, 53)/.14)**2) + .0010*np.exp(-(bruit3(G, .016, 54)/.14)**2))[..., None]
    q = p.nappe('pansement', G, [0, 3, 15, 29, 43, 53, 57, 67, 81, 95, 106, na - 1], range(0, nb, 8), dens=1.); q.dnappe('elastique', [C[na//2] + (G[na//2] - C[na//2])*1.03 + A(k, 0, 0) for k in (-.009, .009)])
    for x_, nom, mat, w, h in ((-.072, 'croix', 'b_vert', .034, .034), (.072, 'FIRST AID', 'noir', .086, .020)): xx, yy = -X, -Y; m_ = np.abs(G[..., 0] - o[0] - x_) < w/2; k = m_ & (np.abs(G[..., 1] - o[1]) < .012); z = float(G[..., 2][k].max()) + .0006; c = A(o[0] + x_, o[1], z); e = pastille(p, 'pansement', c, xx, yy, w, h, 2.); signe(e, mat, nom, c, xx, yy, .028 if nom == 'croix' else .0110)
    return p
def lampe():                                                                             # lampe de lecture du copilote : col de cygne pris sur la barre de toit
    p = Piece('lampe', 1.1); o = A(-.530, -.125, 1.285); q = p.boite('alu_noir', o + A(.026, 0, -.004), (.026, .024, .022), .002, X, Y, bl=.002, dens=1.); q.vis(o + A(.0395, 0, -.004), X, .003); t = p.tube('noir', [o + A(.030, -.012, -.006), A(-.490, -.158, 1.268), A(-.468, -.215, 1.235), A(-.452, -.262, 1.185), A(-.443, -.280, 1.142)], .0052, 7, tol=.0025, dens=1.); C = t.axe
    for i in range(2, len(C) - 2, 1): t.dtour('noir', C[i], C[i+1] - C[i], [(0, .0051), (.0008, .0060), (.0022, .0060), (.0030, .0051)], 20, 0)
    d = unit(C[-1] - C[-4]); q = p.tour('alu_noir', C[-1] - d*.004, d, [(0, .006), (.006, .0110), (.040, .0140), (.048, .0140), (.048, .0118), (.044, .0112), (.044, 0)], 14, 48, .0008, dens=1.5); q.dtour('blanc', C[-1] + d*.0405, d, [(0, .0108), (.0006, .0108), (.0012, 0)], 32, 0); return p
def coupe_sangles():                                                                     # deux coupe-sangles a portee des deux ceintures, sur le tunnel entre les sieges (emplacement suppose)
    p = Piece('coupe_sangles', 1.4)
    for j, y_ in enumerate((.100, .275)):                                               # sur la gauche du tunnel : a droite passe le faisceau de la planche de bord
        o = A(.026, y_, .4635); z = .4222 if o[1] > .19 else .4622; o[2] = z + .001; q = p.boite('noir', o + Z*.004, (.036, .150, .008), .001, X, Y, coin=.008, nc=1, dens=1.); q.part = 'cs_a'
        P = arrondi([(-.013, -.062), (.013, -.062), (.013, .030), (.018, .045), (.018, .062), (-.006, .062), (-.006, .046), (-.013, .038)], .006, 3); q = p.prisme('orange', o + Z*.0082, X, Y, P, .009, .002, lisse=.8, dens=1.6); signe(q, 'noir', 'PULL', o + Z*.0174 + A(0, -.015, 0), Y, -X, .009); q.dboite('usine', o + Z*.0150 + A(.004, .052, 0), (.022, .003, .006), unit(A(1, .5, 0)), unit(A(-.5, 1, 0)), .0003); q.part = 'cs_b'
    return p
PIECES = (lambda: porte_arriere('porte_ARG', 1), lambda: porte_arriere('porte_ARD', -1), lambda: filet_arceau('filet_ARG', 1), lambda: filet_arceau('filet_ARD', -1), lambda: mousse('mousse_G', 1), lambda: mousse('mousse_D', -1), repose_pilote, repose_copilote, lave_glace, extincteur_main, extincteur_auto, lampe, coupe_sangles)
