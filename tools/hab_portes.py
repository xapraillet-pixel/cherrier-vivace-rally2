# Panneaux de porte avant : forme d'apres la porte d'usine de la Skoda Fabia Rally2 evo (References/skoda/sources.txt), filet a carnets d'apres un filet de rallye du commerce.
from hab_outils import *
import hab_cabine as HC
def _rayon(P, c, an):                                                                    # contour etoile autour de c -> rayon pour chaque angle
    P = np.asarray(P, float) - c; Q = np.roll(P, -1, 0); d = np.stack((np.cos(an), np.sin(an)), 1); R = np.zeros(len(an))
    for i, u in enumerate(d):
        e = Q - P; det = u[1]*e[:, 0] - u[0]*e[:, 1]; det = np.where(abs(det) < 1e-12, 1e-12, det); t = (P[:, 1]*e[:, 0] - P[:, 0]*e[:, 1])/det; k = (u[0]*P[:, 1] - u[1]*P[:, 0])/det; R[i] = t[(k >= -1e-9) & (k <= 1 + 1e-9) & (t > 0)].max()
    return R
def filet(p, W, C, larg, haut, pas=.040):                                                # filet elastique : C = coins (y, z) bas avant, bas arriere, haut arriere, haut avant
    C = np.array(C, float); f = lambda u, v: ((1 - u)*(1 - v)*C[0] + u*(1 - v)*C[1] + u*v*C[2] + (1 - u)*v*C[3]); pt = lambda u, v: W(*(f(u, v) - (0, .013*np.sin(np.pi*u)*v)), .0325 + .008*np.sin(np.pi*u)*(.35 + .65*v)); L = []
    for sg in (1, -1):
        for c in np.arange(-haut, larg + haut, pas) + pas/2:
            x0, x1 = (max(0, c), min(larg, c + haut)) if sg > 0 else (max(0, c - haut), min(larg, c))
            if x1 - x0 < .012: continue
            xs = np.linspace(x0, x1, 9); L.append([pt(x/larg, np.clip((x - c if sg > 0 else c - x)/haut, 0, 1)) for x in xs])
    for i, l in enumerate(L): q = p.tube('cordon', l, .0013, 3, tol=.0022, dens=.35, pas=.012); q.part = 'filet%d' % i
    B = [pt(u, 0) for u in np.linspace(0, 1, 9)] + [pt(1, v) for v in (.5,)] + [pt(u, 1) for u in np.linspace(1, 0, 9)] + [pt(0, .5), pt(0, 0)]
    for a, b in ((0, 9), (8, 11), (10, 19), (18, 21)): p.tube('cordon', B[a:b], .0030, 6, tol=.0014, dens=.6)
    n = unit(W(0, 0, 1) - W(0, 0, 0))
    for u, v in ((0, 0), (.5, 0), (1, 0), (1, 1), (0, 1)):
        c = pt(u, v); b = p.boite('plastique', c - n*.003, (.017, .015, .013), .0015, unit(np.cross(Z, n)), Z, bl=.0015, dens=2.6); b.vis(c + n*.0035, n, .0036, 'anobleu')
def carnet(p, W, c, t, h, ang, m, titre=None, spirale=True):                              # carnet : bloc de papier entre deux couvertures, spirale en haut
    n = unit(W(0, 0, 1) - W(0, 0, 0)); xr = unit(np.cross(Z, n)); x = xr*np.cos(ang) + Z*np.sin(ang); y = np.cross(n, x); o = W(*c, h)
    q = p.boite('papier', o, t, .0006, x, y, dens=.8); q.dboite(m, o + n*(t[2]/2 + .0004), (t[0] + .002, t[1] + .002, .0012), x, y, .0003)
    e = pastille(p, m, o + n*(t[2]/2 + .0012), x, y, t[0], t[1], 2.4)
    if titre:
        for dy, m2, a, b in ((.012, 'blanc', .72, .030),): e.dprisme(m2, o + n*(t[2]/2 + .0012) + y*(dy - b/2) - x*t[0]*a/2, x, y, [(0, 0), (t[0]*a, 0), (t[0]*a, b), (0, b)], .0003, 0)
        signe(e, 'noir', titre, o + n*(t[2]/2 + .0016) + y*.012, x, y, min(.0115, t[0]*.072))
        for k in range(3): e.dprisme('noir', o + n*(t[2]/2 + .0012) - y*(.018 + .011*k) - x*t[0]*.30, x, y, [(0, 0), (t[0]*.60, 0), (t[0]*.60, .0008), (0, .0008)], .0003, 0)
    if spirale:
        s = p.tube('usine', [o + y*t[1]/2 - x*t[0]*.45, o + y*t[1]/2 + x*t[0]*.45], t[2]*.62, 6, bouts=(1, 1), lisse=False, dens=2.4); s.H = []; [s.dtour('usine', o + y*t[1]/2 + x*a, x, [(0, t[2]*.40), (0, t[2]*.62), (.0016, t[2]*.62), (.0016, t[2]*.40)], 20, 0) for a in np.linspace(-t[0]*.44, t[0]*.44, 24)]
def porte_avant(nom, s):
    p = Piece(nom, .75); Yk = [-.690, -.62, -.40, 0, .040, .098, .138]; bas = [.395, .392, .392, .396, .430, .525, .660]; haut = [.790, .826, .880, .922, .926, .934, .940]
    lis = lambda a, b, v: np.clip((v - a)/(b - a), 0, 1)**2*(3 - 2*np.clip((v - a)/(b - a), 0, 1))
    prof = lambda v: .004 + .026*lis(.74, .84, v)*(1 - .75*lis(.93, 1.0, v)) + .006*lis(0, .03, v)*(1 - lis(.70, .74, v))
    G = HC._panneau(Piece('x'), 'laque', Yk, bas, haut, s, .7425, [0, 48], [0, 60], .8, prof).G; GP = G; co = [0, 1, 3, 12, 24, 36, 47, 51, 56, 58, 59, 60]; co = co if G[0, 0, 1] < G[0, -1, 1] else [60 - k for k in co][::-1]      # bas laque, bandeau en suedine
    bp = p.nappe('carbone', G[:35], [0, 2, 34], co, False, dens=.8, vers=(-s, 0, 0)); hp = p.nappe('daim', G[34:], [0, 3, 6, 10, 12, 14], co, False, dens=.8, vers=(-s, 0, 0))
    W = lambda y, z, h: A(s*(.7425 - h), y, z); xr = -Y*s; n = -X*s; plat = lambda P: [(-s*y, z) for y, z in P]
    # bas de porte bombe sous le pli en diagonale, vide-poche creuse dedans
    EXT = arrondi([(-.668, .738), (-.668, .414), (-.150, .432), (-.150, .538)], .016, 3); INT = arrondi([(-.515, .640), (-.515, .436), (-.205, .448), (-.205, .520)], .016, 3); c = np.array((-.36, .515))
    a_ = lambda P: np.arctan2(*(np.asarray(P) - c).T[::-1]); cle = np.unique(np.round(np.r_[a_(EXT), a_(INT)], 5)); an = np.unique(np.r_[cle, np.linspace(-np.pi, np.pi, 145)[:-1]]); lj = [int(np.argmin(abs(an - k))) for k in cle]; re, ri = _rayon(EXT, c, an), _rayon(INT, c, an)
    G = [[W(c[0] + r_*np.cos(t), c[1] + r_*np.sin(t), h) for r_, t in zip(R_, an)] for R_, h in ((re, .008), (re - .001, .0225), (re - .004, .0262), (re - .010, .028), (ri + .005, .028), (ri + .001, .0265), (ri, .024), (ri - .003, .0118))]
    q = p.nappe('carbone', G, [0, 1, 3, 4, 6, 7], lj, True, (0, 1), dens=.9); q.part = nom + 'bas'
    for z in (.452, .490, .528, .566): p.prisme('carbone', W(-.592, z, .0272), xr, Z, rrect(.098, .015, .0074, 2), .0044, .0016, bl=.0022, dens=.8)                                             # nervures de raideur moulees dans le carbone
    # couture double du bandeau en suedine, joint de bord, nervure en diagonale, faisceau electrique de la porte avec son passe-fil et ses colliers
    cj = sorted(co); l_ = lambda f_: np.array([np.array(GP[34][q_])*(1 - f_) + np.array(GP[37][q_])*f_ for q_ in range(len(GP[34]))])      # bande de couture posee sur la facette du modele leger
    rg = [l_(f_) + n*(.0009 if 0 < k < 4 else .0001) for k, f_ in enumerate((.06, .10, .30, .50, .54))]; bc = p.nappe('cuir_mousse', rg, [0, 1, 3, 4], cj, False, dens=2.2, vers=n)
    for f_ in (.19, .41):
        c_ = courbe(l_(f_) + n*.0012, .0072)
        for a, b_ in zip(c_[1:-2], c_[2:-1]): bc.dboite('fil_blanc', (a + b_)/2, (.0050, .0014, .0010), unit(b_ - a), unit(np.cross(n, unit(b_ - a))), .0002)
    bp.dtube('noir', [np.array(a) + Z*.0005 + n*.0010 for a in GP[34][2:-2]], .0024, 8)
    g = .33; x_ = xr*np.cos(g)*s*-1 + Z*np.sin(g); x_ = unit(x_); y_ = np.cross(n, x_); p.prisme('carbone', W(-.030, .520, .0092), x_, y_, rrect(.205, .022, .0108, 2), .0048, .0020, bl=.0026, dens=.8); p.prisme('carbone', W(-.022, .478, .0092), x_, y_, rrect(.150, .022, .0108, 2), .0048, .0020, bl=.0026, dens=.8)
    f_ = p.tube('gomme', [W(-.6865, .470, .0100), W(-.6810, .488, .0150), W(-.6790, .560, .0152), W(-.6780, .660, .0152), W(-.6740, .728, .0170), W(-.6600, .752, .0190), W(-.6560, .764, .0140)], .0046, 6, tol=.0016, dens=.9)
    for a in (.16, .38, .60, .80): f_.bague('noir_mat', a, .0045, 1.10, .0004)
    q = p.tour('noir', W(-.6860, .468, .0085), unit(W(-.6810, .488, .0150) - W(-.6865, .470, .0100)), [(0, .0105), (.0060, .0085), (.0120, .0060), (.0120, .0046)], 10, 28, .0008, dens=1.6)
    for y, z in ((-.560, .404), (-.400, .404), (-.240, .413), (.080, .555), (.116, .690), (.050, .590)): bp.vis(W(y, z, .0098), n, .0040, 'inox')
    # mousse grise moulee en L contre l'epaule, comme sur la photo
    L_ = arrondi([(-.010, .785), (-.030, .650), (-.150, .668), (-.196, .640), (-.170, .604), (.060, .588), (.100, .604), (.118, .785)], .010, 3); q = p.prisme('epp', W(0, 0, .009), xr, Z, plat(L_), .019, .002, bl=.005, lisse=.9, dens=1.)
    for y in np.arange(-.16, .13, .030):
        for z in np.arange(.612, .785, .030):
            if (y > 0 or z < .645) and y < .095: q.dtour('epp', W(y, z, .0278), n, [(0, .0030), (.0005, .0026), (.0005, 0)], 12, .0001)
    # poignee, sangle, vis bleues, marque
    c_ = p.boite('noir_mat', W(-.480, .816, .030), (.150, .046, .010), .002, xr, Z, bl=.003, coin=.016, nc=2, dens=1.2); c_.dprisme('noir_fond', W(-.480, .816, .0346), xr, Z, rrect(.128, .030, .012, 6), .0008, .0002)
    p.nappe('usine', [[W(-.535 + .100*u, .826 - .012*u + .0055*k*(1 - .3*u), .0360 + .010*np.sin(np.pi*min(1, u*1.15))) for k in np.linspace(-1, 1, 7)] for u in np.linspace(0, 1, 21)], [0, 5, 10, 15, 20], [0, 3, 6], False, dens=1.2, vers=n)
    t = sangle(p, 'sangle', [W(-.098, .800, .020), W(-.098, .785, .020), W(-.102, .755, .024), W(-.112, .715, .021), W(-.124, .680, .014)], .030, Y, tol=.002, dens=1.2, couture=(.12, .86))
    for y, z in ((-.677, .58), (-.10, .413), (.045, .478), (-.645, .770)): b = p.tour('noir_fond', W(y, z, .0095), n, [(0, .0095), (.0022, .0085), (.0022, 0)], 10, 32, .0006, dens=2.6); b.vis(W(y, z, .0118), n, .0045, 'anobleu')
    filet(p, W, [(-.540, .432), (-.188, .440), (-.188, .508), (-.540, .606)], .352, .150)
    if s < 0:                                                                            # copilote : notes, carnet de bord, deux crayons
        carnet(p, W, (-.425, .511), (.165, .138, .010), .0175, .03, 'b_bleu', 'PACE NOTES'); carnet(p, W, (-.288, .490), (.100, .080, .007), .0165, -.05, 'jaune', 'ROAD BOOK', False)
        for j, (y, z1, m) in enumerate(((-.338, .592, 'b_rouge'), (-.327, .580, 'jaune'))): q = p.tube(m, [W(y, .450, .0305), W(y - .010, z1, .0305)], .0034, 6, bouts=(1, 1), lisse=False, dens=1.3); q.dtour('noir', W(y - .010, z1, .0305) - Z*.012, Z, [(0, .0036), (.013, .0036), (.014, .002), (.014, 0)], 16, .0003)
    else:                                                                                # pilote : lampe de poche, carnet, photo tenue par un bout d'adhesif
        o = W(-.480, .456, .0245); q = p.tour('alu_noir', o, Y, [(0, .0105), (.082, .0105), (.092, .0125), (.116, .0125), (.116, 0)], 10, 40, .001, dens=1.2, phase=.3); q.dtour('usine', o + Y*.0935, Y, [(0, .0127), (.003, .0127)], 40, 0); q.dtour('blanc', o + Y*.1161, Y, [(0, .0105), (.0004, 0)], 32, 0); [q.dtour('noir', o + Y*k, Y, [(0, .0105), (.0008, .0111), (.002, .0111), (.0028, .0105)], 32, 0) for k in np.arange(.012, .070, .006)]
        carnet(p, W, (-.300, .489), (.105, .082, .008), .0165, .04, 'kraft', None, False); g = .06; x = xr*np.cos(g) + Z*np.sin(g); y = np.cross(n, x); o = W(-.330, .705, .0112); e = pastille(p, 'papier', o, x, y, .094, .068, 4.5); P = lambda m, Q, k: e.dprisme(m, o + n*.0002*k, x, y, Q, .0002, 0)
        P('ciel', [(-.042, -.027), (.042, -.027), (.042, .029), (-.042, .029)], 1); P('blanc', [(-.042, -.004), (-.022, .018), (-.012, .008), (.006, .023), (.026, .004), (.042, .012), (.042, -.020), (-.042, -.020)], 2); P('ardoise', [(-.042, -.010), (-.025, .005), (-.010, -.002), (.008, .010), (.024, -.004), (.042, .002), (.042, -.022), (-.042, -.022)], 3); P('herbe', [(-.042, -.027), (.042, -.027), (.042, -.008), (.010, -.004), (-.015, -.008), (-.042, -.005)], 4)
        P('gris', [(-.030, -.027), (.004, -.027), (.012, -.016), (.004, -.009), (.012, -.0055), (.008, -.0055), (-.003, -.010), (-.001, -.017)], 5); P('b_rouge', [(-.012, -.0225), (.001, -.0225), (.001, -.019), (-.002, -.0185), (-.004, -.0155), (-.009, -.0155), (-.012, -.019)], 6); e2 = pastille(p, 'jaune', o + y*.033 + n*.0008, x*np.cos(.2) + y*np.sin(.2), np.cross(n, x*np.cos(.2) + y*np.sin(.2)), .030, .012, 1.5)
    return p
PIECES = (lambda: porte_avant('porte_AVG', 1), lambda: porte_avant('porte_AVD', -1))
