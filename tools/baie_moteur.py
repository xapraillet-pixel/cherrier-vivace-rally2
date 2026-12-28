# Baie moteur Rally2. Repere voiture : x+ = gauche, y- = avant, z = haut (m). Disposition : photo Skoda skoda_baie_moteur.jpg et planche skoda_moteur_infographie.png.   python Outils/baie_moteur.py
import os, sys, json, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); from baie_outils import *
D3 = os.path.join(I_, '..', '3D'); TMP = 'D:/rallye2_tmp/'
# matiere : (couleur lineaire, metal, rugosite, motif)
MAT = {'feuille': ((.86, .855, .85), 1, .27, 'feuille'), 'gaufreor': ((.46, .325, .195), 1, .30, 'gaufre'), 'gaufrearg': ((.56, .56, .575), 1, .27, 'gaufre'), 'cuivre': ((.40, .185, .075), 1, .24, None), 'orange': ((.60, .085, .018), 0, .55, 'tresse'), 'fibre': ((.56, .56, .53), .25, .5, 'tresse'),
       'bac': ((.040, .040, .043), 0, .55, 'ecran'), 'alubrut': ((.58, .59, .61), .9, .36, 'fonte'), 'fonte': ((.030, .031, .034), .35, .55, 'fonte'), 'alu': ((.46, .47, .49), .9, .42, 'fonte'), 'usine': ((.62, .63, .65), 1, .28, None), 'inox': ((.60, .60, .61), 1, .25, None), 'titane': ((.46, .37, .29), 1, .32, 'chauffe'), 'chaud': ((.17, .135, .115), .75, .6, 'fonte'),
       'plastique': ((.027, .028, .031), 0, .50, 'grain'), 'noir': ((.018, .018, .020), 0, .42, None), 'gomme': ((.014, .014, .015), 0, .72, 'grain'), 'gaine': ((.023, .023, .026), 0, .62, 'gaine'), 'carbone': ((.05, .052, .056), 0, .2, 'carbone'), 'tresse': ((.10, .10, .11), .5, .45, 'tresse'), 'tissu': ((.020, .020, .021), 0, .8, 'tissu'),
       'kevlar': ((.13, .12, .085), 0, .5, 'tissu'), 'ailettes': ((.20, .20, .21), .8, .5, 'ailettes'), 'ecran': ((.55, .40, .20), 1, .35, 'ecran'), 'bleu': ((.010, .032, .46), 0, .33, 'grain'), 'anobleu': ((.02, .10, .55), .9, .28, None), 'anorouge': ((.50, .015, .012), .9, .28, None), 'bleuclair': ((.05, .24, .55), .2, .22, None),
       'rouge': ((.55, .012, .010), 0, .4, None), 'vert': ((.02, .25, .05), 0, .4, None), 'vertclair': ((.30, .46, .24), 0, .45, None), 'jaune': ((.80, .50, .01), 0, .42, None), 'blanc': ((.72, .72, .70), 0, .5, None), 'rose': ((.80, .36, .56), 0, .22, None), 'silicone': ((.56, .020, .016), 0, .35, 'grain'), 'bocal': ((.66, .64, .60), 0, .33, None), 'liquide': ((.80, .22, .42), 0, .28, None), 'frein': ((.58, .40, .16), 0, .3, None)}
CYL = [-.217 + .088*i for i in range(4)]; C0, X0, X1 = -.085, -.275, .105
yz = lambda x: dict(o=(x, 0, 0), x=Y, y=Z)                                               # contour dans (y, z), epaisseur vers +x
def etiq(p, o, x, y, t=(.030, .012)): p.dboite('blanc', o, (*t, .0008), x, y, .0002); [p.dboite('noir', np.asarray(o, float) + unit(x)*k*t[0] + unit(np.cross(x, y))*.0002, (t[0]*.045, t[1]*.6, .0009), x, y, .0001) for k in (-.38, -.30, -.18, -.10, -.02)]

def bloc():
    p = Piece('bloc', .55)
    q = p.prisme('alu', **yz(X0), poly=[(-1.655, .300), (-1.655, .262), (-1.625, .222), (-1.470, .222), (-1.440, .262), (-1.440, .300)], h=X1 - X0, moins='bh', sans=(5,), dens=.4)          # carter d'huile
    for x in np.linspace(X0 + .02, X1 - .02, 8): q.vis((x, -1.655, .291), -Y, .0045); q.dboite('alu', (x + .02, -1.655, .270), (.004, .010, .05))
    q = p.prisme('fonte', **yz(X0), poly=[(-1.648, .300), (-1.440, .300), (-1.440, .470), (-1.446, .548), (-1.642, .548), (-1.648, .47)], h=X1 - X0, moins='b', sans=(0, 3), dens=.45)     # bloc fonte
    for s, y in ((-1, -1.648), (1, -1.440)):
        for x in np.linspace(X0 + .03, X1 - .03, 6): q.dboite('fonte', (x, y, .40), (.006, .012, .19), b=.0025)
        for z in (.335, .455, .53): q.dboite('fonte', (C0, y, z), (X1 - X0 - .01, .009, .009), b=.003)
        for x in (-.20, -.085, .03): q.dtour('usine', (x, y - s*.001, .395), Y*s, [(0, .021), (.004, .021), (.004, .017), (.0015, .015), (.0015, 0)]); q.vis((x + .04, y, .50), Y*s, .005)
    q = p.prisme('alu', **yz(X0), poly=[(-1.652, .548), (-1.438, .548), (-1.436, .640), (-1.442, .668), (-1.648, .668), (-1.654, .640)], h=X1 - X0, moins='b', sans=(0, 3), dens=.7)       # culasse
    for x in np.linspace(X0 + .03, X1 - .03, 9): q.vis((x, -1.437, .655), Y, .004); q.dtour('alu', (x, -1.653, .655), -Y, [(0, .009), (.006, .008), (.006, 0)]); q.vis((x, -1.659, .655), -Y, .0035)
    q.dboite('noir', (C0, -1.654, .549), (X1 - X0, .004, .003)); q.dboite('noir', (C0, -1.438, .549), (X1 - X0, .004, .003)); q.dtour('usine', (X1 + .0005, -1.49, .60), X, [(0, .022), (.004, .022), (.004, .017), (.001, .016), (.001, 0)]); q.dtour('usine', (X1 + .0005, -1.60, .60), X, [(0, .022), (.004, .022), (.004, .017), (.001, .016), (.001, 0)])
    # carter de distribution : deux ronds en haut (arbres a cames), bas large
    ar = lambda cy, cz, r, a0, a1, n: [(cy + r*np.cos(a), cz + r*np.sin(a)) for a in np.linspace(a0, a1, n)]
    c = ar(-1.600, .672, .060, 1.15, 3.5, 6) + [(-1.655, .600), (-1.672, .50), (-1.668, .36)] + ar(-1.550, .330, .098, 3.6, 5.8, 5) + [(-1.428, .36), (-1.424, .50), (-1.434, .600)] + ar(-1.492, .672, .060, -.35, 1.99, 6)
    q = p.prisme('plastique', (X0, 0, 0), Z, Y, [(z, y) for y, z in c], .040, .004, dens=.8); D = -X; x = X0 - .040
    for k in np.linspace(0, len(c) - 1, 15).astype(int): cc = np.array(c[k]); m = np.array([-1.546, .50]); d = (m - cc)/np.linalg.norm(m - cc); q.vis((x, *(cc + d*.010)), D, .0036); 
    for z, l in ((.60, .17), (.55, .19), (.46, .20), (.41, .19)): q.dboite('plastique', (x, -1.546, z), (.006, l, .004), b=.0015)
    for cy in (-1.600, -1.492): t = p.tour('plastique', (x, cy, .672), D, [(0, .046), (.010, .046), (.013, .042), (.013, 0)], 16, b=.0015, dens=1.2); t.part = 'came'; [t.vis((x - .013, cy + .034*np.cos(a), .672 + .034*np.sin(a)), D, .0032) for a in np.arange(6)/6*6.283 + .3]; t.dtour('plastique', (x - .0125, cy, .672), D, [(0, .024), (.003, .023), (.003, .017), (.001, .016), (.001, 0)])
    # support moteur alu, relie au longeron droit
    s = p.prisme('usine', (-.445, -1.625, .575), X, Y, [(0, .025), (.045, 0), (.142, .010), (.142, .140), (.045, .150), (0, .125)], .020, .002, moins='', dens=2.6); [s.vis((-.32, y, .595), Z, .006) for y in (-1.60, -1.55, -1.50)]; [s.dtour('noir', (-.364, y, .5946), Z, [(0, .0165), (.0007, .0165), (.0007, 0)], b=.0002) for y in (-1.588, -1.550, -1.512)]
    t = p.tour('noir', (-.418, -1.55, .595), Z, [(0, .031), (.012, .031), (.017, .024), (.017, 0)], 14, dens=1); t.ecrou((-.418, -1.55, .6115), Z, .009)
    return p

def haut_moteur():
    p = Piece('haut_moteur', 1.7); c = C0; Y0 = -1.546; z0 = .668
    prof = [(-.101, 0), (-.101, .020), (-.094, .040), (-.066, .056), (-.020, .062), (.030, .062), (.070, .055), (.095, .038), (.101, .020), (.101, 0)]
    pf = np.array(prof); xs = [X0 + .002, X0 + .004, X0 + .010, X1 - .010, X1 - .004, X1 - .002]; k = [(.94, .90), (.975, .965), (1, 1), (1, 1), (.975, .965), (.94, .90)]
    pr = arrondi(pf, .010, 5, False); G = [[(x, Y0 + a*e, z0 + b*f) for a, b in pr[::-1]] for x, (e, f) in zip(xs, k)]; gar = [int(np.abs(pr[::-1] - q).sum(1).argmin()) for q in pf[::-1]]
    q = p.nappe('plastique', G, [0, 2, 3, 5], gar, ferme=False, vers=Z, dens=1.2)
    for x in np.linspace(X0 + .022, X1 - .022, 11): q.dnappe('plastique', [[(x + d, Y0 + a*e, z0 + b*e) for a, b in pr[::-1]] for d, e in ((-.0036, .985), (-.0022, 1.035), (.0022, 1.035), (.0036, .985))], False)
    for y in (-.099, .099): q.dboite('plastique', (c, Y0 + y, z0 + .005), (X1 - X0 - .004, .012, .010), b=.002); [q.vis((x, Y0 + y*1.0, z0 + .010), Z, .0036) for x in np.linspace(X0 + .02, X1 - .02, 8)]
    for sx, x in ((-1, X0 + .002), (1, X1 - .002)): P = [(Y0 + a*.94, z0 + b*.90) for a, b in prof]; p.prisme('plastique', **yz(x - (.006 if sx > 0 else 0)), poly=P, h=.006, sans=range(10), moins='b' if sx > 0 else 'h', dens=.7) if sx > 0 else None
    # bobines, connecteurs de couleurs, goulotte de faisceau au-dessus
    zt = z0 + .062
    for i, x in enumerate(CYL):
        q = p.boite('noir', (x, Y0 + .012, zt + .010), (.036, .064, .024), .003, bl=.004); q.part = 'bobine'; q.vis((x + .010, Y0 + .034, zt + .022), Z, .0036); q.dboite('noir', (x - .004, Y0 + .008, zt + .022), (.020, .034, .004)); q.dboite('blanc', (x - .004, Y0 + .008, zt + .0243), (.011, .020, .0006), b=.0002)
        q = p.boite(('rouge', 'vert', 'vert', 'bleuclair')[i], (x, Y0 - .032, zt + .012), (.019, .024, .017), .002); q.dboite('noir', (x, Y0 - .032, zt + .021), (.010, .012, .003)); q.dboite('noir', (x, Y0 - .0425, zt + .012), (.0195, .003, .0175))
    q = p.boite('plastique', (c - .005, Y0 - .064, zt + .013), (.335, .022, .020), .003, bl=.004)
    for x in np.linspace(c - .155, c + .145, 7): q.dboite('noir', (x, Y0 - .064, zt + .0135), (.007, .0235, .022)); 
    etiq(q, (c + .03, Y0 - .064, zt + .0232), X, Y, (.028, .011))
    # rampe d'injection haute pression et son tube
    q = p.tube('inox', [(X0 + .035, -1.664, .688), (X1 - .02, -1.664, .688)], .0095, 8, lisse=False, bouts=(1, 1), dens=1.2)
    for x in CYL: t = p.tour('inox', (x, -1.664, .688), A(0, .35, -.94), [(0, .0125), (.022, .0125), (.022, .007), (.040, .007)], 8, dens=1); t.part = 'injecteur'; t.dboite('noir', (x, -1.6755, .680), (.014, .006, .012))
    q = p.tour('noir', (X0 + .040, Y0 - .050, z0 + .050), A(0, -.22, 1), [(0, .027), (.013, .026), (.013, 0)], 14, b=.002); q.dboite('noir', q.o + q.d*.016, (.044, .009, .010), X, Y); [q.dboite('noir', q.o + q.d*.007 + (q.u*np.cos(a) + q.w*np.sin(a))*.0262, (.003, .003, .012), q.u*np.cos(a) + q.w*np.sin(a), np.cross(q.d, q.u*np.cos(a) + q.w*np.sin(a))) for a in np.arange(16)/16*6.283]
    # capteur d'arbre a cames et mise a l'air
    q = p.tour('noir', (X1 - .050, Y0 + .040, zt - .003), Z, [(0, .013), (.012, .013), (.012, .009), (.030, .009), (.030, 0)], 10); q.dtour('anobleu', (X1 - .050, Y0 + .040, zt + .012), Z, [(0, .0095), (0, .0118), (.007, .0118), (.007, .0095)], 6, 0)
    return p

def accessoires_moteur():
    p = Piece('accessoires_moteur', .9)
    q = p.tour('alu', (-.262, -1.722, .425), X, [(0, .044), (.008, .056), (.070, .056), (.084, .042), (.084, 0)], 18, b=.003); [q.dboite('noir', (-.262 + x, -1.722 + .0555*np.cos(a), .425 + .0555*np.sin(a)), (.020, .006, .004), X, (0, -np.sin(a), np.cos(a))) for x in (.022, .056) for a in np.arange(20)/20*6.283]; q.dtour('noir', (-.223, -1.722, .425), X, [(0, .055), (0, .0567), (.003, .0567), (.003, .055)]); q.ecrou((-.178, -1.745, .44), X, .005)
    p.tour('noir', (-.262, -1.722, .425), -X, [(0, .018), (.026, .018), (.026, .028), (.050, .028), (.050, .012), (.050, 0)], 14, dens=.8).ecrou((-.312, -1.722, .425), -X, .008)
    q = p.tour('noir', (-.315, -1.550, .345), -X, [(0, .058), (.004, .068), (.026, .068), (.028, .060), (.020, .054), (.020, .026), (.030, .024), (.030, 0)], 22, dens=.9); [q.vis((-.335, -1.55 + .040*np.cos(a), .345 + .040*np.sin(a)), -X, .004) for a in np.arange(6)/6*6.283]; q.ecrou((-.345, -1.55, .345), -X, .010)
    p.tour('usine', (-.315, -1.655, .465), -X, [(0, .014), (.006, .014), (.006, .026), (.026, .026), (.026, .010), (.026, 0)], 14, dens=.8).ecrou((-.341, -1.655, .465), -X, .006)
    cer = [(-1.550, .345, .070), (-1.722, .425, .0305), (-1.655, .465, .0285)]; pts = np.array([(y + r*np.cos(a), z + r*np.sin(a)) for y, z, r in cer for a in np.arange(28)/28*6.283]); o = pts[np.lexsort((pts[:, 1], pts[:, 0]))]                       # courroie = enveloppe des trois poulies
    def moitie(L):
        h = []
        for q in L:
            while len(h) > 1 and np.cross(np.r_[h[-1] - h[-2], 0], np.r_[q - h[-1], 0])[2] <= 1e-9: h.pop()
            h.append(q)
        return h[:-1]
    H = np.array(moitie(o) + moitie(o[::-1])); K = simplifie(np.vstack((H, H[:1])), .0016)[:-1]; H = H[K]; ce = H.mean(0); d = H - ce; I2 = H - d/np.linalg.norm(d, axis=1)[:, None]*.005
    p.nappe('gomme', [[(x, *q) for q in L] for L, x in ((H, -.317), (H, -.338), (I2, -.338))], [0, 1, 2], range(len(H)), dens=.6)
    # demarreur, filtre a huile et echangeur eau-huile, avec raccords bleus
    q = p.tour('alu', (-.055, -1.700, .385), X, [(0, .026), (.012, .037), (.085, .037), (.092, .030), (.150, .030), (.150, 0)], 14, b=.002); q.dtour('usine', (.030, -1.70, .385), X, [(0, .0365), (0, .040), (.008, .040), (.008, .036)]); q = p.tour('noir', (-.045, -1.722, .432), X, [(0, .0), (0, .019), (.070, .019), (.070, 0)], 10); q.ecrou((-.046, -1.722, .432), -X, .005)
    q = p.boite('alu', (-.030, -1.682, .500), (.110, .070, .070), .004, bl=.008, moins=''); [q.vis((x, -1.7175, z), -Y, .004) for x in (-.075, .015) for z in (.475, .525)]; q = p.tour('noir', (.000, -1.690, .462), -Z, [(0, .036), (.040, .036), (.052, .026), (.052, 0)], 14); [q.dboite('noir', (.0 + .036*np.cos(a), -1.69 + .036*np.sin(a), .425), (.004, .004, .040), (np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)) for a in np.arange(18)/18*6.283]
    q = p.tour('usine', (-.060, -1.715, .505), -Y, [(0, .026), (.030, .026), (.030, 0)], 14); [q.dtour('usine', (-.06, -1.719 - i*.0055, .505), -Y, [(0, .0255), (.0005, .029), (.003, .029), (.0035, .0255)]) for i in range(5)]
    # sortie d'eau alu et pompe a essence haute pression, au bout de la culasse
    q = p.boite('alu', (.050, -1.675, .610), (.075, .050, .070), .004, bl=.008, moins=''); [q.vis((x, -1.7005, .632), -Y, .004) for x in (.025, .075)]
    q = p.boite('alu', (.130, -1.545, .640), (.050, .165, .095), .004, bl=.008, moins='b', sans=(2,), dens=1.3); [q.vis((.1555, y, z), X, .0042) for y in (-1.615, -1.545, -1.475) for z in (.61, .67)]
    q = p.tour('usine', (.130, -1.580, .687), Z, [(0, .027), (.014, .027), (.018, .021), (.036, .021), (.036, 0)], 14, dens=1.5); [q.vis((.13 + .022*np.cos(a), -1.58 + .022*np.sin(a), .701), Z, .003) for a in (.5, 2.6, 4.7)]; q = p.boite('noir', (.130, -1.609, .708), (.018, .022, .015), .002, dens=1.4)
    p.tube('inox', [(.130, -1.560, .715), (.120, -1.590, .742), (.105, -1.640, .735), (.085, -1.664, .700), (.080, -1.664, .688)], .0042, 6, dens=1)
    # jauge d'huile jaune
    p.tube('inox', [(-.300, -1.690, .47), (-.316, -1.695, .56), (-.318, -1.690, .690)], .0042, 5, dens=.8); a = np.linspace(0, 2*np.pi, 13); p.tube('jaune', [(-.318 + .016*np.sin(q), -1.690 - .004*np.sin(q), .722 - .017*np.cos(q)) for q in a], .0038, 5, lisse=False, tol=.0001, dens=1.4); p.tour('jaune', (-.318, -1.690, .684), Z, [(0, .0075), (.021, .0055), (.021, 0)], 6, dens=1.4)
    return p

def admission():
    p = Piece('admission', 1.5); xa, xb = X0 + .012, X1 - .024
    S = np.array([(-1.672, .640), (-1.680, .705), (-1.700, .722), (-1.755, .722), (-1.782, .706), (-1.792, .675), (-1.784, .632), (-1.762, .606), (-1.722, .598), (-1.688, .610)]); m = S.mean(0); Sf = arrondi(S, .010, 4); gar = [int(np.linalg.norm(Sf - q, axis=1).argmin()) for q in S]
    sec = lambda x, k, L=Sf: [(x, *(m + (q - m)*k)) for q in L]; q = p.nappe('plastique', [sec(x, k) for x, k in ((xa, .82), (xa + .003, .92), (xa + .010, 1), (xb - .010, 1), (xb - .003, .92), (xb, .82))], [0, 1, 2, 3, 4, 5], sorted(set(gar) | set(range(0, len(Sf), 2))), bouts=(1, 1), dens=1.15)
    for i, x in enumerate(np.linspace(xa + .016, xb - .016, 21)): q.dnappe('plastique', [sec(x + d, k) for d, k in ((-.0040, .98), (-.0024, 1.05), (.0024, 1.05), (.0040, .98))])
    for (y, z) in ((-1.715, .7255), (-1.742, .7255)): q.dboite('plastique', (C0, y, z), (xb - xa - .02, .003, .008), b=.001)
    q.dboite('plastique', (C0 + .10, -1.728, .7245), (.060, .040, .008)); etiq(q, (C0 + .10, -1.728, .7287), X, Y, (.040, .020))
    for x in np.linspace(xa + .02, xb - .02, 5):                                            # nervures hautes, vraies : elles font la silhouette
        o = m + (S - m)*1.115; p.prisme('plastique', **yz(x - .0022), poly=o[[1, 2, 3, 4, 5, 6]], h=.0044, b=.0008, moins='', sans=(5,), dens=.6).part = 'nervure'
    q = p.tour('noir', (C0 - .045, -1.728, .722), Z, [(0, .013), (.010, .013), (.010, .008), (.018, .008), (.018, 0)], 8); q = p.boite('noir', (C0 - .045, -1.728, .746), (.018, .030, .014), .002)
    for x in CYL:                                                                          # quatre pipes vers la culasse
        a = np.arange(24)/24*2*np.pi; ov = lambda c, d, l, h: [A(*c) + X*l*np.sign(np.cos(t))*abs(np.cos(t))**.8 + unit(np.cross(d, X))*h*np.sin(t) for t in a]
        q = p.nappe('plastique', [ov((x, -1.690, .630), (0, 1, -.25), .031, .022), ov((x, -1.668, .620), (0, 1, -.35), .031, .021), ov((x, -1.650, .612), (0, 1, -.2), .030, .020)], [0, 1, 2], range(0, 24, 3), dens=.7); q.part = 'pipe'; q.dboite('usine', (x, -1.6545, .612), (.076, .006, .034), b=.002); [q.vis((x + s*.0335, -1.6575, .612), -Y, .0035) for s in (-1, 1)]
    # coude alu coule, du dessous du collecteur au papillon
    P = [(-.168, -1.745, .612), (-.171, -1.782, .604), (-.192, -1.803, .599), (-.235, -1.806, .597), (-.270, -1.803, .597), (-.298, -1.800, .597)]; q = p.tube('alubrut', P, (.038, .036, .0345, .034, .034), 16, dens=1.2); q.bague('alubrut', .5, .006, 1.04); q.bague('alubrut', .93, .010, 1.0, .002)
    d = unit((-1, .03, .30)); o = A(-.296, -1.800, .596)
    q = p.tour('usine', o, d, [(0, .045), (.010, .045), (.010, .038), (.050, .038), (.050, .044), (.060, .044), (.060, .034)], 16, b=.0015); [q.vis(o + d*.0105 + (q.u*np.cos(a) + q.w*np.sin(a))*.0405, d, .003) for a in np.arange(4)/4*6.283 + .78]
    nb = unit(np.array([0, -.62, .78]) - d*(np.array([0, -.62, .78]) @ d)); tb = np.cross(nb, d); b0 = o + d*.032 + nb*.034                              # moteur de papillon : boitier noir visse, tourne vers l'avant et le haut
    q = p.prisme('noir', b0, d, np.cross(nb, d), [(-.040, -.038), (-.032, -.046), (.032, -.046), (.040, -.038), (.040, .030), (.026, .044), (-.026, .044), (-.040, .030)], .032, .002, bl=.005, moins='')
    fa = b0 + nb*.032; [q.vis(fa + d*a + tb*b, nb, .0034) for a in (-.030, .030) for b in (-.036, .028)]; q.dprisme('noir', fa - d*.022 - tb*.026 - nb*.001, d, tb, [(0, 0), (.044, 0), (.044, .046), (0, .046)], .0045); [q.dboite('noir', fa + d*k + tb*(-.003), (.0025, .040, .0095), d, tb) for k in (-.012, -.004, .004, .012)]; etiq(q, fa + tb*.036 - tb*.0, d, tb, (.026, .009))
    n = unit((.12, .42, .90)); oc = o + d*.026 + n*.034                                    # capteur bleu translucide cercle d'alu
    q = p.tour('usine', oc, n, [(0, .021), (.014, .021), (.014, .026), (.021, .026), (.021, .022)], 14); q = p.tour('bleuclair', oc + n*.021, n, [(0, .0225), (.028, .0225), (.034, .016), (.034, 0)], 14, b=.003); [q.dtour('bleuclair', oc + n*(.025 + i*.006), n, [(0, .0224), (.001, .0236), (.003, .0236), (.004, .0224)]) for i in range(4)]
    return p

TU, AX = A(.045, -1.322, .690), unit((.86, -.50, .10))
def volute(p, m, c, ax, r0, r1, l, a0, sens, nt=32, dens=None):                             # escargot : section qui grossit
    u, w, _ = repere(ax); G = []; R = []; b = np.arange(24)/24*2*np.pi
    for t in np.linspace(0, 1, nt): a = a0 + sens*t*5.75; r = r0 + (r1 - r0)*t; e = u*np.cos(a) + w*np.sin(a); G.append([c + e*(l + r*.6 + r*np.cos(k)) + ax*r*np.sin(k) for k in b])
    a = a0 + sens*5.75; tg = (-u*np.sin(a) + w*np.cos(a))*sens; q = p.nappe(m, G, list(range(0, nt - 1, 3)) + [nt - 1], range(0, 24, 2), bouts=(0, 1), dens=dens); return q, np.mean(G[-1], 0), unit(tg)
def echappement():
    p = Piece('echappement', 1.2); r = .0182
    q = p.boite('inox', (C0, -1.4315, .605), (.352, .010, .060), .002, moins='', sans=(1,) if 0 else (), dens=.8); [q.ecrou((x + s*.036, -1.4265, .605 + s*.018), Y, .0048) for x in CYL for s in (-1, 1)]
    PR = [[(CYL[0], -1.428, .605), (CYL[0], -1.402, .607), (-.229, -1.362, .632), (-.226, -1.332, .688), (-.182, -1.326, .733), (-.112, -1.332, .738)],
          [(CYL[1], -1.428, .605), (CYL[1], -1.402, .607), (-.152, -1.378, .638), (-.182, -1.369, .688), (-.160, -1.367, .730), (-.112, -1.369, .738)],
          [(CYL[2], -1.428, .605), (-.045, -1.405, .610), (-.070, -1.399, .655), (-.088, -1.403, .730), (-.128, -1.408, .790), (-.172, -1.394, .803), (-.172, -1.373, .782), (-.112, -1.369, .775)],
          [(CYL[3], -1.428, .605), (.042, -1.405, .606), (.006, -1.396, .624), (-.014, -1.398, .680), (-.030, -1.400, .738), (-.062, -1.382, .796), (-.110, -1.350, .829), (-.162, -1.330, .826), (-.177, -1.324, .797), (-.152, -1.327, .776), (-.112, -1.332, .775)]]
    for P in PR:
        q = p.tube('titane', P, r, 11, tol=.0011, dens=1.1)
        for f in (.02, .30, .62, .93): q.bague('titane', f, .0045, 1.0, .0019)
    ct = TU - AX*.052; cc = TU + AX*.050
    q, o1, t1 = volute(p, 'chaud', ct, AX, .016, .027, .036, 4.712 - 5.75, 1); 
    q = p.tube('chaud', [(-.122, -1.350, .757), (-.088, -1.349, .757), tuple(o1 + t1*.030), tuple(o1 - t1*.002)], (.041, .037, .027), 10, dens=1.2); q.bague('inox', .45, .010, 1.0, .004)
    q = p.tour('chaud', ct - AX*.012, -AX, [(0, .040), (.026, .036), (.026, .043), (.036, .043), (.036, .030)], 14, dens=1); q.dtour('inox', ct - AX*.040, -AX, [(0, .042), (0, .0455), (.008, .0455), (.008, .042)])
    q = p.tour('fonte', TU - AX*.026, AX, [(0, .046), (.008, .046), (.010, .030), (.040, .030), (.042, .052), (.052, .052)], 14, dens=1); [q.vis(TU - AX*.0175 + (q.u*np.cos(a) + q.w*np.sin(a))*.040, AX, .0035) for a in np.arange(8)/8*6.283]; q.dtour('inox', TU + AX*.018, AX, [(0, .050), (0, .055), (.007, .055), (.007, .050)])
    q, o2, t2 = volute(p, 'alu', cc, AX, .014, .025, .040, 4.712 + 5.75, -1, dens=1.4); p.sortie = (o2, t2)
    q = p.tour('alu', cc + AX*.008, AX, [(0, .048), (.010, .042), (.022, .036), (.044, .035), (.044, .039), (.050, .039)], 16, b=.002, dens=1.5)
    q = p.tour('usine', cc + AX*.058, AX, [(0, .042), (.016, .042), (.020, .037), (.034, .037), (.034, .030), (.010, .016), (.010, 0)], 16, dens=1.6); q.dtour('anorouge', cc + AX*.062, AX, [(0, .0415), (0, .0432), (.005, .0432), (.005, .0415)]); [q.vis(cc + AX*.071 + (q.u*np.cos(a) + q.w*np.sin(a))*.0395, AX, .0025) for a in np.arange(6)/6*6.283]       # bride 32 mm : trou de 16 mm de rayon
    og = TU + A(.050, -.005, -.060); q = p.tour('inox', og, unit((.3, -.9, -.15)), [(0, .012), (.006, .026), (.024, .026), (.030, .014), (.030, 0)], 12, dens=.8); q.dtour('inox', og + q.d*.013, q.d, [(0, .0255), (.001, .0285), (.004, .0285), (.005, .0255)]); p.tube('inox', [og, og + A(-.045, .012, .004), ct + A(.0, -.03, -.045)], .003, 5, dens=.6)
    e0 = ct - AX*.046; q = p.tube('titane', [tuple(e0), tuple(e0 - AX*.018), (-.098, -1.284, .648), (-.108, -1.318, .600), (-.092, -1.352, .542), (-.045, -1.362, .488), (.010, -1.350, .460), (.054, -1.312, .452), (.073, -1.285, .451)], .0315, 10, tol=.004, dens=.8); [q.bague('titane', f, .004, 1.0, .0014) for f in (.12, .3, .5, .7)]; q.bague('inox', .965, .016, 1.0, .004)
    q = p.tube('tresse', [tuple(TU + A(.002, -.003, .030)), (.044, -1.332, .750), (.042, -1.372, .782), (.054, -1.420, .772), (.062, -1.445, .742)], .0056, 6, dens=1.2); q.bague('anobleu', .10, .012, 1.35); q.bague('anorouge', .18, .007, 1.3); q.bague('anobleu', .93, .012, 1.35)
    return p

def ovale(o, t, l, h, n=32, e=3.4): t = unit(t); u = unit(np.cross(Z, t)); w = np.cross(t, u); a = np.arange(n)/n*2*np.pi; f = lambda q: np.sign(q)*np.abs(q)**(2/e); return np.asarray(o) + np.outer(f(np.cos(a))*l/2, u) + np.outer(f(np.sin(a))*h/2, w)
def air():
    p = Piece('air', 1.25); K = [((.392, -1.978, .622), .112, .078), ((.392, -1.925, .668), .118, .080), ((.375, -1.845, .714), .126, .082), ((.336, -1.750, .744), .136, .086), ((.290, -1.655, .757), .148, .092), ((.252, -1.565, .756), .156, .098), ((.226, -1.495, .744), .156, .100)]
    C = courbe([k[0] for k in K], .006); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; ks = [s[np.linalg.norm(C - A(*k[0]), axis=1).argmin()] for k in K]; T = np.gradient(C, axis=0); L, H = [np.interp(s, ks, [k[j] for k in K]) for j in (1, 2)]
    G = np.array([ovale(c, t, l, h) for c, t, l, h in zip(C, T, L, H)]); li = simplifie(np.column_stack((C, L, H)), .0022); q = p.nappe('carbone', G, li, range(32)); q.axe, q.ray = C, L/2
    ech = lambda i, k: C[i] + (G[i] - C[i])*k
    for i, j in ((1, 5), (len(C) - 8, len(C) - 1)): q.dnappe('noir', [ech(i, .99)] + [ech(k, 1.025) for k in range(i, j + 1)] + [ech(j, .99)])      # cerclages ; le second va jusqu'au bout du conduit
    i = int(.55*len(C)); t = unit(T[i]); u = unit(np.cross(Z, t)); w = np.cross(t, u); etiq(q, C[i] + w*(H[i]/2 + .0004), t, u, (.042, .018))
    p.nappe('noir', [ech(-1, 1), ech(-1, .93), ech(-1, .93) - T[-1]/np.linalg.norm(T[-1])*.03], [0, 1, 2], range(0, 32, 2), dens=.5)                 # levre et interieur noir
    m = A(*K[-1][0]); fin = TU + AX*.140; tb = unit(T[-1]); a = np.arange(32)/32*2*np.pi                                                              # manchon noir du conduit vers le turbo
    P = courbe([m - tb*.004, m + tb*.018, m*.45 + fin*.55 + A(.012, -.012, .010), fin + AX*.012, fin - AX*.004], .004); Tp = np.gradient(P, axis=0); f = np.linspace(0, 1, len(P)); f = np.clip(f*1.12, 0, 1)**.8
    GG = np.array([ovale(c, t, .150*(1 - k) + .082*k, .094*(1 - k) + .082*k, 32, 3.4 - 1.4*k) for c, t, k in zip(P, Tp, f)]); r = p.nappe('tissu', GG, simplifie(np.column_stack((P, f*.04)), .002), range(0, 32, 2), dens=1.2)
    for i in (3, len(P) - 4): r.dnappe('inox', [P[j] + (GG[j] - P[j])*k for j, k in ((i - 1, .99), (i - 1, 1.035), (i + 1, 1.035), (i + 1, .99))])
    return p

def boite():
    p = Piece('boite', .6); cy, cz = -1.535, .365
    a = np.linspace(0, 2*np.pi, 17)[:-1]; q = p.prisme('alu', **yz(X1), poly=[(cy + .150*np.cos(k), cz + .143*np.sin(k)) for k in a], h=.040, b=.004, moins='', dens=.7); [q.vis((X1 + .040, cy + .139*np.cos(k), cz + .132*np.sin(k)), X, .005) for k in a[::2] + .2]
    pol = [(-1.655, .285), (-1.625, .238), (-1.475, .232), (-1.440, .262), (-1.432, .400), (-1.470, .462), (-1.560, .478), (-1.632, .452), (-1.658, .390)]; q = p.prisme('alu', **yz(X1 + .036), poly=pol, h=.215, b=.006, bl=.012, moins='b', dens=.75)
    m = np.mean(pol, 0)
    for x in (.175, .215, .255, .295, .33): q.dnappe('alu', [[(x + d, *(m + (np.array(b) - m)*k)) for b in arrondi(pol, .02, 4)] for d, k in ((-.004, .985), (-.0025, 1.045), (.0025, 1.045), (.004, .985))])
    for k in range(9): b = m + (np.array(pol[k]) - m)*.86; q.vis((X1 + .251, *b), X, .005)
    q = p.prisme('usine', **yz(X1 + .250), poly=[(cy + .02 + .070*np.cos(k), cz - .005 + .066*np.sin(k)) for k in a], h=.055, b=.004, bl=.010, moins='b', dens=.9); [q.vis((X1 + .305, cy + .02 + .046*np.cos(k), cz - .005 + .044*np.sin(k)), X, .004) for k in np.arange(6)/6*6.283]; q.dtour('noir', (X1 + .3045, cy + .02, cz - .005), X, [(0, .022), (.004, .022), (.004, .018), (.001, .017), (.001, 0)])
    # differentiel avant, sorties d'arbres, renvoi vers l'arriere
    dy, dz = -1.374, .322; q = p.tour('alu', (.040, dy, dz), X, [(0, .054), (.016, .078), (.180, .078), (.200, .056), (.258, .050), (.258, 0)], 16, b=.004, dens=.7); [q.dboite('alu', (.13, dy + .079*np.cos(k), dz + .079*np.sin(k)), (.15, .010, .005), X, (0, np.cos(k), np.sin(k))) for k in np.arange(12)/12*6.283]
    q = p.tour('alu', (-.198, dy, dz), X, [(0, 0), (0, .048), (.020, .048), (.034, .040), (.238, .043)], 14, dens=.5); [q.vis((-.198, dy + .040*np.cos(k), dz + .040*np.sin(k)), -X, .004) for k in np.arange(6)/6*6.283]
    q = p.tour('alu', (0, dy + .020, dz), Y, [(0, .058), (.052, .054), (.068, .042), (.104, .040), (.104, 0)], 14, b=.003, dens=.6); [q.vis((.049*np.cos(k), dy + .078, dz + .049*np.sin(k)), Y, .004) for k in np.arange(6)/6*6.283]
    # verin de selection, capteurs, reniflard, support gauche
    q = p.boite('usine', (.245, -1.535, .488), (.120, .070, .030), .003, bl=.006, dens=1.3); [q.vis((.245 + s*.045, -1.535 + t*.024, .503), Z, .0042) for s in (-1, 1) for t in (-1, 1)]
    q = p.tour('usine', (.205, -1.520, .503), X, [(0, 0), (0, .018), (.085, .018), (.090, .010), (.112, .010), (.112, 0)], 12, dens=1.3); q.dtour('anobleu', (.302, -1.52, .503), X, [(0, .010), (0, .013), (.008, .013), (.008, .010)], 6, 0)
    q = p.tour('noir', (.180, -1.585, .462), Z, [(0, .012), (.030, .012), (.030, .008), (.044, .008), (.044, 0)], 8, dens=1.2)
    q = p.prisme('usine', (.292, -1.600, .536), X, Y, [(0, .01), (.03, 0), (.112, .020), (.112, .090), (.03, .120), (0, .110)], .018, .002, moins='', dens=1); p.boite('usine', (.318, -1.535, .505), (.040, .080, .066), .003, moins='bh', dens=.8); q = p.tour('noir', (.384, -1.545, .554), Z, [(0, .027), (.010, .027), (.014, .020), (.014, 0)], 12, dens=1); q.ecrou((.384, -1.545, .5675), Z, .008)
    return p

RX0, RX1, RY, RZ0, RZ1 = -.372, .283, -1.934, .418, .696
def radiateur():
    p = Piece('radiateur', 1.); cx = (RX0 + RX1)/2; w = RX1 - RX0
    p.ailettes((RX0, RX1, RZ0, RZ1), RY - .020, RY + .020, 4, 2)
    for s, x in ((-1, RX0), (1, RX1)): P = [(x, RY - .024), (x + s*.026, RY - .021), (x + s*.034, RY - .010), (x + s*.034, RY + .010), (x + s*.026, RY + .021), (x, RY + .024)]; q = p.prisme('usine', (0, 0, RZ0 - .004), X, Y, P[::s], RZ1 - RZ0 + .008, .002, moins='b', sans=(5,), lisse=1.2, dens=.45)
    q = p.boite('usine', (cx, RY, RZ1 + .008), (w + .066, .050, .014), .0015, dens=1.7); [q.vis((x, RY + .013, RZ1 + .015), Z, .0028) for x in np.linspace(RX0, RX1, 15)]; q.dboite('usine', (cx, RY - .012, RZ1 + .016), (w + .05, .012, .004)); etiq(q, (.10, RY + .001, RZ1 + .0152), X, Y, (.024, .012)); [q.dboite('noir', (x, RY + .001, RZ1 + .0152), (.024, .007, .0010)) for x in (-.22, -.02)]
    p.boite('usine', (cx, RY, RZ0 - .008), (w + .066, .050, .012), .0015, moins='h', dens=.5)
    q = p.prisme('usine', (-.090, RY + .004, RZ1 + .015), X, Y, [(0, -.014), (.080, -.014), (.055, .022), (.025, .022)], .003, .0006, dens=1.5); [q.vis((x, RY + .0, RZ1 + .018), Z, .003) for x in (-.070, -.030)]
    # tablette noire devant, avec ses deux grenouilleres
    q = p.nappe('carbone', [[(x, y, z) for x in np.linspace(RX0 - .02, RX1 + .02, 9)] for y, z in ((RY - .100, .728), (RY - .060, .722), (RY - .028, .708), (RY - .026, .640))], [0, 2, 3], [0, 8], ferme=False, dens=.7, vers=A(0, -.3, 1))
    for x in (-.215, .115):
        q = p.boite('inox', (x, RY - .0275, RZ1 - .012), (.026, .006, .050), .0008, moins='b', dens=1.5); q.part = 'grenouillere'; q.dboite('inox', (x, RY - .0315, RZ1 - .022), (.018, .006, .026)); q.dboite('noir', (x, RY - .0345, RZ1 - .026), (.010, .002, .014)); [q.dtube('inox', [(x + s*.009, RY - .032, RZ1 - .012), (x + s*.009, RY - .030, RZ1 + .012)], .0014, 8) for s in (-1, 1)]
        p.boite('inox', (x, RY - .017, RZ1 + .0165), (.024, .026, .005), .0008, dens=1.5).part = 'crochet'
    # ventilateur : cadre carbone, virole, 7 pales, moteur
    f = A(.005, RY + .058, .556); r = .124; n = 48; a = np.arange(n)/n*2*np.pi; ring = lambda k, d: [f + A(k*np.cos(t), d, k*np.sin(t)) for t in a]
    def carre(l, h, d): return [f + A(np.cos(t)*k, d, np.sin(t)*k) for t in a for k in [min(l/max(abs(np.cos(t)), 1e-6), h/max(abs(np.sin(t)), 1e-6), np.hypot(l, h)*.93)]]
    G = [carre(.225, .134, -.034), carre(.222, .131, -.026), ring(r + .010, -.014), ring(r + .005, .012), ring(r, .012), ring(r, -.030)]; q = p.nappe('plastique', G, [0, 1, 2, 3, 4, 5], range(0, n, 3), dens=1.1); [q.vis(f + A(sx*.205, -.0255, sz*.118), Y, .0035) for sx in (-1, 1) for sz in (-1, 1)]
    for t in np.arange(7)/7*2*np.pi:
        g = []
        for k in np.linspace(.036, r - .004, 9): h = t + .5*((k - .036)/r)**1.2; e = A(np.cos(h), 0, np.sin(h)); u = A(-np.sin(h), 0, np.cos(h)); l = .021 + .020*k/r; g.append([f + e*k + u*l*s + Y*(-.004 - .010*s) for s in (-1, -.3, .35, 1)])
        p.nappe('plastique', g, [0, 4, 8], [0, 3], ferme=False, dens=.8, vers=Y).part = 'pale'
    q = p.tour('noir', f - Y*.016, Y, [(0, .040), (.022, .038), (.022, .030), (.044, .030), (.050, .024), (.050, 0)], 16, b=.002, dens=1.4); q.dtour('usine', f + Y*.026, Y, [(0, .0300), (0, .0312), (.012, .0312), (.012, .0300)]); etiq(q, f + Y*.0342, X, Z, (.022, .012))
    for t in (.35, 2.79, 4.71): e = A(np.cos(t), 0, np.sin(t)); p.boite('noir', f + e*.080 + Y*.016, (.106, .014, .005), .001, e, np.cross(e, Y)*-1, moins='b', sans=(0, 2), dens=.8).part = 'bras'
    a = np.linspace(.42, np.pi - .42, 9); L = [(.150*np.cos(t), .102 + .040*np.sin(t)) for t in a]; q = p.prisme('noir', f + Y*.004, X, Z, L + [(x*.90, z - .017) for x, z in L[::-1]], .016, .002, moins='', dens=1.2); [q.vis(f + A(x*.95, -.0125, z - .008), -Y, .003) for x, z in (L[0], L[4], L[-1])]; etiq(q, f + A(.05, -.004, .1435), X, Y, (.022, .009))   # arche noire au-dessus du ventilateur
    # durite d'eau du moteur au radiateur : bout bleu, alu, tissu noir, bout bleu
    P = [(-.088, -1.700, .575), (-.084, -1.752, .578), (-.073, -1.814, .612), (-.035, -1.822, .640), (.060, -1.822, .642), (.170, -1.822, .642), (.235, -1.832, .640), (.280, -1.868, .632), (.290, -1.908, .620)]; q = p.tube('tissu', P, .0205, 12, dens=1.3); q.bague('bleu', .235, .050, 1.0, .0014); q.bague('usine', .40, .110, 1.0, .0020); q.collier(.19); q.collier(.27); q.bague('bleu', .92, .055, 1.0, .0014); q.collier(.86); q.collier(.97)
    q = p.tour('usine', (RX0 - .008, RY, RZ1 + .014), Z, [(0, .017), (.008, .017), (.010, .021), (.018, .021), (.018, 0)], 12, b=.0015, dens=1.6); [q.dboite('usine', (RX0 - .008 + .0215*np.cos(t), RY + .0215*np.sin(t), RZ1 + .028), (.003, .003, .007), (np.cos(t), np.sin(t), 0), (-np.sin(t), np.cos(t), 0)) for t in np.arange(14)/14*6.283]
    q = p.tube('gomme', [(RX1 + .014, RY + .018, .465), (RX1 + .004, RY + .064, .460), (.225, -1.825, .425), (.140, -1.790, .390), (.070, -1.735, .350), (.045, -1.690, .345)], .0190, 8, tol=.003, dens=.6); q.collier(.06); q.collier(.94)
    return p

def echangeur():
    p = Piece('echangeur', 1.); y = -1.932; xa = .312
    p.ailettes((-xa, xa, .246, .394), y - .029, y + .029, 4, 1); [p.boite('usine', (0, y, z), (2*xa + .01, .062, .006), .0008, moins=m, dens=.5) for z, m in ((.397, 'b'), (.243, 'h'))]
    for s in (-1, 1): q = p.prisme('usine', (0, 0, .240), X, Y, [(s*a, y + b) for a, b in ((xa, -.031), (xa + .040, -.024), (xa + .056, 0), (xa + .040, .024), (xa, .031))][::s], .160, .003, moins='', sans=(4,), lisse=1.2, dens=.4)
    # sortie vers le papillon (cote droit)
    d = unit((-1, .03, .30)); o = A(-.296, -1.800, .596) + d*.056
    q = p.tube('bleu', [tuple(o), tuple(o + d*.018), (-.388, -1.806, .612), (-.398, -1.822, .572), (-.382, -1.838, .525)], .0355, 18, tol=.0009, dens=1.6); q.collier(.10); q.collier(.93)
    q = p.tube('usine', [(-.383, -1.837, .528), (-.364, -1.847, .480), (-.350, -1.858, .425), (-.348, -1.892, .375), (-.350, -1.925, .355)], .0325, 10, dens=.9); q.bague('usine', .55, .005, 1.0, .0014)
    # entree : compresseur, tube alu derriere, manchon bleu, gaine tissee, echangeur (cote gauche)
    E = echappement(); o2, t2 = E.sortie
    q = p.tube('usine', [tuple(o2 - t2*.004), tuple(o2 + t2*.022), tuple(o2 + t2*.055 + A(.012, 0, -.004)), (.190, -1.253, .745), (.250, -1.262, .754), (.306, -1.318, .752), (.332, -1.410, .728), (.343, -1.480, .700)], (.0255, .0265, .0275), 16, dens=1.3); q.collier(.05); q.bague('usine', .48, .004, 1.0, .0012); q.bague('cuivre', .80, .034, 1.0, .0007)      # bande cuivre avant le manchon bleu : photo Skoda RS
    q = p.tube('bleu', [(.340, -1.462, .708), (.349, -1.500, .690), (.358, -1.540, .668)], .0305, 16, dens=1.5); q.collier(.14); q.collier(.86)
    q = p.tube('tissu', [(.357, -1.533, .672), (.372, -1.600, .632), (.385, -1.680, .580), (.383, -1.760, .525), (.364, -1.822, .455), (.349, -1.866, .395), (.345, -1.915, .350)], .0285, 12, dens=.8); q.bague('bleu', .93, .040, 1.0, .0025); q.collier(.90, dr=.0036)
    return p

def bocaux():
    p = Piece('bocaux', 1.8); o = A(.505, -1.555, .722)
    q = p.tour('bocal', o, Z, [(0, 0), (0, .042), (.018, .060), (.052, .060), (.072, .046), (.084, .034), (.084, 0)], 18, b=.004); q.dtour('liquide', o, Z, [(.002, .0432), (.0060, .0480), (.0180, .0603), (.034, .0603), (.034, .059)], 40, 0); q.dtour('bocal', o + Z*.036, Z, [(0, .059), (0, .0625), (.003, .0625), (.003, .059)], 40)     # vase d'expansion et son liquide rose
    q = p.tour('noir', o + Z*.082, Z, [(0, .039), (.024, .039), (.028, .034), (.028, 0)], 18, b=.0015); [q.dboite('noir', o + A(.039*np.cos(k), .039*np.sin(k), .096), (.004, .006, .018), (np.cos(k), np.sin(k), 0), (-np.sin(k), np.cos(k), 0)) for k in np.arange(18)/18*6.283]; q.dboite('rouge', o + Z*.1102, (.030, .009, .001)); q.dboite('noir', o + Z*.1105, (.012, .014, .001))
    p.boite('usine', (.520, -1.555, .716), (.090, .050, .004), .001, moins='', dens=.7); q = p.tube('bocal', [tuple(o + A(-.040, .012, .070)), tuple(o + A(-.072, .030, .078))], .0085, 8, lisse=False, bouts=(0, 1), dens=1.2)
    c = A(.226, -1.326, .708); q = p.tour('usine', c, Z, [(0, 0), (0, .036), (.124, .036), (.134, .020), (.150, .020), (.150, 0)], 18, b=.003)                                      # recuperateur d'huile alu, bouchon vert
    for z in (.030, .092): q.dtour('inox', c + Z*z, Z, [(0, .0355), (0, .0378), (.011, .0378), (.011, .0355)]); q.dboite('inox', c + A(-.012, -.0375, z + .0055), (.016, .008, .009), X, Y)
    etiq(q, c + A(.012, -.0342, .066), unit((1, .35, 0)), Z, (.022, .026)); q = p.tour('vertclair', c + Z*.146, Z, [(0, .024), (.014, .024), (.018, .019), (.018, 0)], 16, nh=32, b=.0015); q.dboite('vertclair', c + Z*.167, (.034, .010, .010), unit((1, .5, 0)), unit((-.5, 1, 0)))
    q = p.boite('usine', (.056, -1.476, .740), (.032, .046, .040), .002, bl=.005, dens=1.3); [q.vis((.0725, y, .740), X, .0034) for y in (-1.488, -1.464)]                       # raccord en T des durites
    q = p.tube('tresse', [(.224, -1.358, .796), (.200, -1.392, .802), (.150, -1.432, .782), (.106, -1.458, .754), (.074, -1.472, .738)], .0066, 8, tol=.0010, dens=1.2); [q.bague(m, f, l, k) for m, f, l, k in (('anobleu', .09, .016, 1.45), ('anorouge', .20, .009, 1.35), ('anorouge', .82, .009, 1.35), ('anobleu', .93, .016, 1.45))]      # raccords bleus et rouges du recuperateur
    p.boite('usine', (.392, -1.262, .728), (.030, .076, .004), .0008, dens=.8); b = A(.392, -1.312, .706); q = p.tour('bocal', b, Z, [(0, 0), (0, .023), (.044, .023), (.044, 0)], 12); q.dtour('frein', b, Z, [(.002, .0225), (.002, .0236), (.028, .0236), (.028, .0225)], 32, 0); p.tour('noir', b + Z*.044, Z, [(0, .025), (.013, .025), (.016, .021), (.016, 0)], 12)
    # durites translucides roses, durite rouge
    P = [tuple(o + A(-.068, .028, .077)), (.385, -1.468, .826), (.300, -1.392, .846), (.215, -1.385, .842), (.130, -1.410, .815), (.070, -1.452, .775), (.058, -1.470, .756)]; q = p.tube('rose', P, .0068, 9, tol=.0007, dens=1.2); q.bague('inox', .02, .006, 1.12); q.bague('anobleu', .97, .012, 1.4)
    P = [(.064, -1.488, .756), (.110, -1.532, .790), (.130, -1.592, .800), (.112, -1.662, .782), (.050, -1.722, .762), (-.050, -1.765, .760), (-.160, -1.798, .759), (-.270, -1.850, .746), (-.360, -1.905, .728), (RX0 - .008, RY, RZ1 + .030)]; q = p.tube('rose', P, .0068, 9, tol=.0007, dens=1.2); [q.bague('blanc', f, .004, 1.25) for f in (.30, .47)]; q.bague('anobleu', .02, .012, 1.4)
    q = p.tube('silicone', [(-.160, -1.700, .720), (-.172, -1.725, .752), (-.186, -1.775, .752), (-.200, -1.828, .705), (-.206, -1.854, .620), (-.206, -1.852, .520), (-.212, -1.822, .450), (-.216, -1.765, .425)], .0100, 11, tol=.0010, dens=1.2); q.collier(.05, .008); q.collier(.90, .008)
    # quatre durites tressees le long du cote gauche, raccords bleus et rouges
    q = p.boite('usine', (.447, -1.659, .606), (.064, .010, .066), .001, bl=.004, moins='', dens=1.1)                       # platine de raccord des trois durites
    for i in range(3): q.dtour('anobleu', (.432 + (0, .0152, .0296)[i], -1.655, .590 + .016*i), Y, [(0, .0078), (0, .0112), (.010, .0112), (.010, .0078)])
    for i, (dx, r) in enumerate(((0, .0078), (.019, .0078), (.037, .0062))):
        P = [(.432 + dx*.8, -1.655, .590 + .016*i), (.424 + dx*.8, -1.580, .632 + .012*i), (.414 + dx*.9, -1.480, .665 + .009*i), (.402 + dx, -1.400, .690 + .006*i), (.330 + dx*1.2, -1.300, .690 - .012*i), (.320 + dx*1.2, -1.222, .680 - .012*i)]; q = p.tube('tresse', P, r, 5, tol=.0032, dens=1.1)
        for f in (.30 + .05*i, .93): q.bague('anobleu', f, .014, 1.32); q.bague('anorouge', f + .030, .007, 1.25)
    q = p.tube('gomme', [(-.512, -1.480, .648), (-.492, -1.472, .738), (-.450, -1.428, .834), (-.395, -1.345, .862), (-.300, -1.300, .866), (-.180, -1.325, .870), (-.060, -1.378, .858), (.028, -1.436, .808), (.050, -1.462, .752)], .0090, 9, tol=.0013, dens=1.1); q.bague('jaune', .52, .010, 1.05); q.collier(.97, .008)      # grosse durite noire en travers, comme sur la photo
    q = p.boite('noir', (-.432, -1.345, .655), (.040, .100, .110), .003, bl=.006, moins='', sans=(2,), dens=1.1); [q.dboite('noir', (-.411, -1.345 + d, .650), (.004, .004, .085)) for d in (-.03, -.015, 0, .015, .03)]; q.dboite('blanc', (-.4108, -1.345, .692), (.001, .050, .012), b=.0002)   # boitier de relais
    return p

def carburant():
    p = Piece('carburant', 1.4)
    q = p.boite('usine', (.176, -1.728, .612), (.074, .034, .034), .002, bl=.004, moins='', dens=1.4); [q.vis((.176 + s*.026, -1.7455, .612), -Y, .0038) for s in (-1, 1)]                       # bloc carburant, raccords bleus et rouges
    for i, (x, P) in enumerate(((.152, [(.152, -1.728, .634), (.150, -1.722, .668), (.128, -1.705, .705), (.096, -1.682, .706), (.082, -1.666, .692)]), (.176, [(.176, -1.728, .634), (.180, -1.716, .672), (.172, -1.660, .702), (.150, -1.622, .695), (.150, -1.600, .690)]), (.200, [(.200, -1.728, .634), (.206, -1.722, .660), (.246, -1.690, .672), (.280, -1.600, .655), (.292, -1.440, .640), (.300, -1.225, .620)]))):
        q = p.tube('tresse', P, .0055, 6 if i < 2 else 5, tol=.0016 if i < 2 else .005, dens=1.2); q.bague('anobleu', .07, .013, 1.45); q.bague('anorouge', .18 if i < 2 else .11, .008, 1.35); q.bague('anobleu', .94, .012, 1.4)
    return p

def faisceaux():
    p = Piece('faisceaux', 1.2); zt = .668 + .062
    def fil(P, r, marq=(), n=6): q = p.tube('gaine', P, r, n, tol=.0012); [q.bague(c, f, .011, 1.0, .0009) for f, c in marq]; return q
    fil([(-.432, -1.330, .706), (-.424, -1.290, .738), (-.330, -1.240, .752), (-.180, -1.236, .755), (-.122, -1.228, .755)], .0105, ((.35, 'blanc'), (.7, 'jaune')), 6)                       # tronc au tablier
    fil([(-.330, -1.240, .752), (-.318, -1.330, .782), (-.300, -1.450, .780), (-.278, -1.560, .770), (-.255, -1.610, .748)], .0055, ((.3, 'jaune'), (.6, 'jaune')))
    fil([(-.255, -1.610, .748), (-.290, -1.660, .752), (-.330, -1.735, .730), (-.352, -1.790, .690), (-.340, -1.835, .640)], .0045, ((.35, 'jaune'), (.7, 'blanc')))
    for i, x in enumerate(CYL): fil([(x, -1.588, .741), (x, -1.606, .742)], .0040, ((.5, 'jaune'),), 6)
    fil([(.075, -1.610, .744), (.105, -1.622, .752), (.130, -1.612, .728), (.130, -1.612, .712)], .0036, ((.4, 'jaune'),))
    fil([(-.130, -1.620, .746), (-.132, -1.665, .752), (-.130, -1.706, .754)], .0036, ((.55, 'jaune'),)); fil([(.020, -1.620, .746), (.030, -1.665, .752), (.060, -1.706, .738), (.074, -1.726, .660), (.050, -1.700, .640)], .0036, ((.35, 'jaune'), (.6, 'blanc')))
    fil([(.075, -1.612, .742), (.128, -1.640, .752), (.196, -1.664, .722), (.226, -1.660, .650), (.205, -1.620, .560), (.182, -1.590, .510)], .0050, ((.3, 'jaune'), (.6, 'jaune')))
    fil([(-.302, -1.420, .782), (-.250, -1.452, .776), (-.100, -1.455, .772), (.010, -1.454, .770), (.030, -1.468, .756), (.046, -1.476, .744)], .0062, ((.25, 'jaune'), (.6, 'blanc'), (.85, 'jaune')), 7)      # faisceau du couvre-culasse
    fil([(-.240, -1.606, .748), (-.246, -1.650, .768), (-.232, -1.690, .756), (-.215, -1.715, .738)], .0034, ((.4, 'jaune'),))
    fil([(.066, -1.608, .748), (.052, -1.640, .768), (-.010, -1.655, .770), (-.070, -1.690, .762), (-.102, -1.716, .752)], .0036, ((.3, 'blanc'), (.7, 'jaune')))
    for x in (-.17, -.03): fil([(x, -1.612, .752), (x + .018, -1.632, .772), (x + .050, -1.632, .772), (x + .068, -1.612, .752)], .0030, ((.5, 'jaune'),), 5)
    fil([(.345, -1.236, .640), (.360, -1.330, .640), (.345, -1.430, .600), (.300, -1.500, .550), (.262, -1.520, .525)], .0055, ((.4, 'blanc'), (.7, 'jaune')))
    fil([(-.430, -1.390, .640), (-.432, -1.440, .632), (-.436, -1.560, .640), (-.425, -1.700, .610), (-.380, -1.760, .600)], .0060, ((.3, 'jaune'), (.65, 'blanc')))
    fil([(.030, -1.838, .560), (.080, -1.815, .600), (.150, -1.790, .610), (.190, -1.740, .640), (.180, -1.690, .660)], .0042, ((.3, 'jaune'), (.7, 'jaune')))
    for c in ((-.215, -1.719, .731), (-.104, -1.721, .744)): q = p.boite('noir', c, (.015, .022, .016), .001, bl=.003, moins='b', dens=1.4); q.dboite('jaune', (c[0], c[1] + .006, c[2] + .0082), (.009, .004, .001), b=.0002)      # connecteurs au bout des fils
    return p

def tetes():                                                                               # tetes d'amortisseurs : platine, rotule, molette rouge
    p = Piece('tetes', 1.6)
    for s in (-1, 1):
        o = A(s*.6085, -1.3025, .852); q = p.tour('alu', o, Z, [(0, .050), (.009, .050), (.009, .020)], 16); q.part = 'tete'; [q.ecrou(o + A(.037*np.cos(a), .037*np.sin(a), .010), Z, .0052) for a in (.5, 2.6, 4.7)]
        q = p.tour('noir', o + Z*.010, Z, [(0, .022), (.016, .012), (.016, 0)], 12); q = p.tour('inox', o + Z*.024, Z, [(0, .0095), (.012, .0095), (.012, 0)], 8); q = p.tour('anorouge', o + Z*.036, Z, [(0, .0145), (.015, .0145), (.018, .011), (.018, 0)], 14, dens=2); q.part = 'molette'; [q.dboite('anorouge', o + A(.0147*np.cos(k), .0147*np.sin(k), .0445), (.0016, .0016, .012), (np.cos(k), np.sin(k), 0), (-np.sin(k), np.cos(k), 0), .0003) for k in np.arange(20)/20*6.283]
    return p
def panneaux():                                                                            # habillage alu des cotes, pose 5 mm au-dessus de la tole
    p = Piece('panneaux', .6)
    for s in (-1, 1):
        L = [(s*.4665, .580), (s*.524, .668), (s*.5925, .7075), (s*.655, .7475)]; G = [[(x, y, z) for x, z in L] for y in np.linspace(-1.578, -1.428, 9)]; q = p.nappe('usine', G, [0, 8], [0, 1, 2, 3], ferme=False, vers=Z)
        nr = unit((-s*.097, 0, .150)); [q.vis((s*x, y, z + .0005), nr, .0042) for x, z in ((.545, .676), (.640, .738)) for y in (-1.565, -1.503, -1.441)]; q.dboite('usine', (s*.593, -1.503, .7085), (.07, .09, .003), unit((s*.150, 0, .097))*s, Y, .001) 
        G = [[(s*(xi + (xe - xi)*t), y, zi + (ze - zi)*t**.9) for t in np.linspace(0, 1, 9)] for y, xi, zi, xe, ze in zip(np.linspace(-1.652, -1.826, 9), np.linspace(.500, .488, 9), np.linspace(.600, .580, 9), np.linspace(.640, .560, 9), np.linspace(.752, .742, 9))]; q = p.nappe('kevlar', G, [0, 8], [0, 4, 8], ferme=False, vers=Z)
    for s in (-1, 1):                                                                      # paroi interieure alu, puis bac noir ajoure 6 mm au-dessus de la tole (hauteurs relevees)
        q = p.nappe('usine', [[(s*x, y, z) for y in np.linspace(-1.390, -1.314, 7)] for x, z in ((.4525, .562), (.4525, .700), (.4525, .8285))], [0, 2], [0, 6], ferme=False, vers=A(-s, 0, 0)); [q.vis((s*x, y, z), A(-s, 0, 0), .0042) for y in (-1.378, -1.326) for x, z in ((.4525, .585), (.4525, .805))]
        XB = (.4525, .480, .524, .5925, .655, .682); RB = ((-1.436, (.602, .622, .674, .7135, .7535, .772)), (-1.392, (.829, .831, .841, .851, .856, .856)), (-1.300, (.829, .831, .841, .851, .856, .856)), (-1.180, (.829, .831, .838, .846, .851, .852)))
        q = p.nappe('bac', [[(s*x, y, z) for x, z in zip(XB, Z_)] for y, Z_ in RB], [0, 1, 2, 3], range(6), ferme=False, vers=Z, dens=1.4); [q.vis((s*x, y, z), Z, .0042) for x, y, z in ((.470, -1.375, .8305), (.668, -1.375, .8565), (.470, -1.195, .8305), (.668, -1.195, .8525))]
    return p
def ourlet(q, m, G, l=3, e=.0010):                                                       # bord replie et ecrase tout autour d'une tole
    n = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=2), 1e-12)[:, :, None]; n = n if np.sum(n @ np.asarray(q.vers)) > 0 else -n
    for B, k in ((G[:l], n[:l]), (G[-l:], n[-l:]), (G[:, :l], n[:, :l]), (G[:, -l:], n[:, -l:])): H = B + k*e; H = np.concatenate((B[:1], H, B[-1:])) if B.shape[0] <= l else np.concatenate((B[:, :1], H, B[:, -1:]), 1); q.dnappe(m, H if np.sum(np.cross(H[1:, :-1] - H[:-1, :-1], H[:-1, 1:] - H[:-1, :-1]) @ np.asarray(q.vers)) < 0 else H[:, ::-1], False)
def thermique():                                                                           # protections thermiques, chacune relevee sur photo (References/skoda, References/hyundai)
    p = Piece('thermique', 1.2); onde = lambda x, y: .0011*np.sin(x*41 + 1.3) + .0009*np.sin(x*23 - y*37) + .0006*np.sin(y*71 + x*17); lim = (0, .20, .33, .385)
    # feuille argent froissee, 3 les qui se recouvrent : Hyundai i20 N (meme disposition, echappement contre le tablier ; la Skoda ne montre pas le bas de son tablier)
    xs = np.linspace(-.385, .385, 155); le = np.where(xs < -.13, 0, np.where(xs < .145, .0009, 0)); zb, zh = np.interp(abs(xs), lim, (.803, .802, .789, .780)), np.interp(abs(xs), lim, (.828, .828, .825, .821)); yl = np.interp(abs(xs), lim, (-1.260, -1.260, -1.263, -1.267)); K = list(range(0, 155, 14))
    G = np.array([[(x, -1.2172 - e - abs(onde(x, t)), .668 + (b - .003 - .668)*t) for x, e, b in zip(xs, le, zb)] for t in np.linspace(0, 1, 27)]); q = p.nappe('feuille', G, [0, 26], K, ferme=False, vers=-Y, dens=2.1); [q.vis((x, -1.2185, .752), -Y, .0045) for x in (-.36, -.262, .235, .33)]
    G = np.array([[(x, y - .0042 - e - .4*abs(onde(x, t)), b - .003 + (h - b + .006)*t) for x, y, e, b, h in zip(xs, yl, le, zb, zh)] for t in np.linspace(0, 1, 7)]); q = p.nappe('feuille', G, [0, 6], K, ferme=False, vers=-Y, dens=2.6); [q.vis((x, np.interp(abs(x), xs[77:], yl[77:]) - .0052, .8155), -Y, .0040) for x in (-.35, -.22, -.09, .04, .18, .31)]
    # ecran bronze gaufre au-dessus du collecteur et du turbo : Skoda Fabia RS Rally2
    prof = courbe([(0, -1.345, .8095), (0, -1.322, .815), (0, -1.295, .8095), (0, -1.268, .795), (0, -1.242, .770), (0, -1.2275, .738), (0, -1.2235, .700)], .0025); x = np.linspace(-.100, .052, 61); k = np.linspace(-1, 1, 61)
    G = np.array([[(a, y, z - .009*abs(b)**4 + 1.2*onde(a*1.4, y*1.6)) for a, b in zip(x, k)] for _, y, z in prof]); n = len(prof); q = p.nappe('gaufreor', G, sorted({0, int(.11*n), int(.22*n), int(.33*n), int(.46*n), int(.58*n), int(.70*n), int(.83*n), n - 1}), [0, 4, 10, 20, 30, 40, 50, 56, 60], ferme=False, vers=A(0, .3, 1), dens=2.3); q.vers = (0, .3, 1)
    [q.vis((a, prof[i][1], prof[i][2] - .004), unit(A(0, b, 1)), .0042) for a in (-.088, .040) for i, b in ((int(.12*n), 0), (int(.55*n), .7))]
    p.nappe('gaufreor', (G - A(0, .3, 1)*.0012)[:, ::-1], [0, int(.33*n), int(.64*n), n - 1], [0, 30, 60], ferme=False, vers=A(0, -.3, -1), dens=.4)
    # panneau argent gaufre visse au tablier, plaque argent contre le turbo : Skoda Fabia RS Rally2
    G = np.array([[(a, -1.2265 + .0035*max(abs(b), abs(c))**12, z) for a, b in zip(np.linspace(.060, .172, 45), np.linspace(-1, 1, 45))] for z, c in zip(np.linspace(.708, .792, 35), np.linspace(-1, 1, 35))]); q = p.nappe('gaufrearg', G, [0, 1, 33, 34], [0, 1, 43, 44], ferme=False, vers=-Y, dens=1.9); q.vers = (0, -1, 0); ourlet(q, 'gaufrearg', G); [q.vis((a, -1.2270, z), -Y, .0040) for a in (.068, .164) for z in (.716, .784)]
    prof = courbe([(0, -1.354, .738), (0, -1.352, .772), (0, -1.343, .793), (0, -1.324, .801)], .0025); n = len(prof); G = np.array([[(a, y - .006*b*b + onde(a*2, z), z) for a, b in zip(np.linspace(.127, .185, 27), np.linspace(-1, 1, 27))] for _, y, z in prof]); q = p.nappe('gaufrearg', G, [0, int(.5*n), int(.68*n), int(.84*n), n - 1], [0, 13, 26], ferme=False, vers=A(0, -1, .5), dens=1.9); q.vers = (0, -1, .5); ourlet(q, 'gaufrearg', G); [q.vis((a, -1.3585, .749), -Y, .0036) for a in (.135, .177)]
    # gaines du faisceau qui longe le collecteur : silicone orange puis fibre claire, comme sur la photo Skoda
    q = p.tube('orange', [(-.3285, -1.252, .757), (-.318, -1.330, .782), (-.311, -1.388, .7835)], .0098, 8, tol=.0011, dens=1.4); [q.bague('noir', f, .0045, 1.0, .0012) for f in (.05, .5, .95)]
    q = p.tube('fibre', [(-.3005, -1.448, .7800), (-.290, -1.505, .7770), (-.279, -1.556, .7704)], .0082, 8, tol=.0011, dens=1.4); [q.bague('noir', f, .0045, 1.0, .0012) for f in (.07, .93)]
    return p
PIECES = (bloc, haut_moteur, accessoires_moteur, admission, echappement, air, boite, radiateur, echangeur, bocaux, carburant, faisceaux, tetes, panneaux, thermique)
def tout(): return [f().finir() for f in PIECES]
if __name__ == '__main__':
    B = json.load(open(os.path.join(D3, 'budget_moteur.json'), encoding='utf8')); L = tout(); D = {}; tot = 0; k = 0
    for p in L:
        n = sum(len(q.t[0]) for q in p.L); h = sum(len(F) for q in p.L for _, _, F in q.H); tot += n; print('%-20s %5d / %5d  %s   detaille %d' % (p.nom, n, B[p.nom], 'ok' if n <= B[p.nom] else 'DEPASSE', h), '' if '-v' not in sys.argv else [(len(q.t[0]), q.mats[0]) for q in p.L])
        for q in p.L: T, N, C, U = q.t; m = q.mats[0]; D['%d|%s|%s|p' % (k, p.nom, m)] = T.reshape(-1, 3).astype(np.float32); D['%d|%s|%s|n' % (k, p.nom, m)] = N.reshape(-1, 3).astype(np.float32); k += 1
    print('total', tot, '/', sum(v for a, v in B.items() if a != '_')); np.savez(os.path.join(D3, 'moteur_rally2.npz'), **D)
