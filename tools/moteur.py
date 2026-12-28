# Baie moteur Rally2, tout de zero. Repere voiture : x+ = gauche, y- = avant, z = haut.   python Outils/moteur.py -> 3D/moteur.npz
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from forme import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3D'); os.makedirs(R, exist_ok=True)
X, Y, Z = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1); CYL = [-.192 + .088*i for i in range(4)]
CB, UVC = 'r2_carbone', (34, 34)
def etiquette(p, o, x, y, t=(.03, .012), m='r2_blanc'): p.boite(m, o, (*t, .0008), .0002, x, y)
def fil(p, P, r=.0022, m='r2_gaine', marques=()):
    p.tube(m, P, r, 6, pas=.018); C = courbe(P, .004)
    for f, c in marques: i = int(f*(len(C) - 8)); p.tube(c, C[i:i+7], r*1.45, 8, lisse=False)

# ============================================================ bloc et haut moteur
def bloc():
    p = Piece('r2_moteur'); c = -.06
    p.boite('r2_fonte', (c, -1.545, .415), (.40, .21, .25), .006)                                            # bloc
    for x in np.linspace(-.23, .11, 7): p.boite('r2_fonte', (x, -1.655, .42), (.007, .016, .22), .002); p.boite('r2_fonte', (x, -1.435, .42), (.007, .016, .22), .002)
    for z in (.34, .42, .50): p.boite('r2_fonte', (c, -1.655, z), (.38, .012, .008), .002)
    p.boite('r2_alu', (c, -1.545, .27), (.42, .24, .045), .006); p.boite('r2_alu', (c + .03, -1.55, .235), (.26, .19, .04), .008)     # carter
    for x in np.linspace(-.25, .13, 9): p.vis('r2_inox', (x, -1.668, .285), Z)
    p.boite('r2_alu', (c, -1.545, .595), (.40, .20, .11), .005)                                              # culasse
    for x in CYL: p.tour('r2_alu', (x + .044, -1.648, .585), -Y, [(0, .013), (.006, .013), (.006, .009), (.007, 0)], 14)
    # couvre-culasse : corps noir bombe, nervures, bord visse
    p.boite('r2_plastique', (c, -1.545, .656), (.405, .205, .014), .003)
    prof = [(-.095, 0), (-.092, .030), (-.070, .046), (-.022, .050), (.022, .050), (.070, .046), (.092, .030), (.095, 0)]
    p.nappe('r2_plastique', [[(x, -1.545 + a*k, .662 + b*k2) for a, b in prof] for x, k, k2 in ((c - .196, .96, .9), (c - .190, 1, 1), (c + .190, 1, 1), (c + .196, .96, .9))], ferme=False)
    for sx in (-1, 1): V = [(c + sx*.196, -1.545 + a*.96, .662 + b*.9) for a, b in prof]; p.add('r2_plastique', V, [(0, i, i+1) if sx < 0 else (0, i+1, i) for i in range(1, 7)])
    for x in np.linspace(c - .17, c + .17, 9): p.nappe('r2_plastique', [[(x + d, -1.545 + a*1.0, .6645 + b*1.03) for a, b in prof[1:-1]] for d in (-.003, .003)], ferme=False); [p.nappe('r2_plastique', [[(x + d, -1.545 + a, .662 + b*q) for a, b in prof[1:-1]] for q in (.97, 1.08)], ferme=False) for d in (-.003, .003)]
    for x in np.linspace(c - .185, c + .185, 7):
        for y in (-1.642, -1.448): p.vis('r2_inox', (x, y, .663), Z, .0035, .005)
    # deux arbres a cames, cote distribution (x-) : pignons sous carter
    for y in (-1.592, -1.498): p.tour('r2_plastique', (-.262, y, .66), -X, [(0, .052), (.030, .052), (.036, .046), (.036, .030), (.032, .028), (.032, 0)], 28); [p.vis('r2_inox', (-.297, y + .039*np.cos(a), .66 + .039*np.sin(a)), -X, .003, .004) for a in np.arange(6)/6*6.283]
    p.boite('r2_plastique', (-.277, -1.545, .50), (.032, .20, .30), .008); p.boite('r2_alu', (-.292, -1.545, .47), (.008, .15, .20), .003)
    # bobines noires, connecteurs de couleur, rampe de faisceau en travers
    for i, x in enumerate(CYL):
        p.boite('r2_plastique', (x, -1.535, .722), (.034, .062, .024), .004); p.boite('r2_plastique', (x, -1.535, .740), (.022, .030, .016), .003); p.boite(('r2_rouge', 'r2_vert', 'r2_vert', 'r2_bleu')[i], (x, -1.508, .728), (.017, .016, .014), .002); p.vis('r2_inox', (x + .012, -1.556, .734), Z, .003, .004)
        fil(p, [(x, -1.500, .728), (x + .004, -1.486, .738), (x + .016, -1.480, .740)], .0022, 'r2_gaine', ((.5, 'r2_jaune'),))
    p.boite('r2_plastique', (c, -1.478, .738), (.33, .020, .018), .004)
    for x in np.linspace(c - .14, c + .14, 5): p.boite('r2_noir', (x, -1.478, .749), (.008, .022, .003), .0008)
    # rampe d'injection haute pression
    p.tube('r2_inox', [(-.23, -1.640, .690), (.10, -1.640, .690)], .009, 14, lisse=False)
    for x in CYL: p.tour('r2_inox', (x, -1.640, .690), A(0, -.5, -.86), [(0, .008), (.02, .008), (.02, .0055), (.045, .0055)], 12); p.boite('r2_noir', (x + .013, -1.654, .678), (.014, .014, .012), .002)
    p.tour('r2_noir', (-.215, -1.590, .705), Z, [(0, .024), (.012, .024), (.014, .021), (.020, .021), (.022, .018), (.022, 0)], 20); p.boite('r2_noir', (-.215, -1.590, .731), (.034, .008, .010), .002)   # bouchon d'huile
    # jauge jaune
    p.tube('r2_inox', [(-.312, -1.655, .40), (-.316, -1.66, .55), (-.318, -1.655, .690)], .0045, 8); a = np.linspace(0, 2*np.pi, 17); p.tube('r2_jaune', [(-.318, -1.655 + .017*np.sin(q), .722 - .019*np.cos(q)) for q in a], .0038, 8, lisse=False, bouts=False); p.tour('r2_jaune', (-.318, -1.655, .688), Z, [(0, .007), (.015, .006), (.015, 0)], 10)
    # pompe haute pression et capteurs, cote boite (x+)
    p.boite('r2_alu', (.158, -1.545, .655), (.036, .16, .085), .006); p.tour('r2_inox', (.165, -1.575, .698), Z, [(0, .024), (.018, .024), (.022, .020), (.040, .020), (.042, .016), (.042, 0)], 20); p.boite('r2_noir', (.186, -1.575, .722), (.022, .018, .014), .003); p.tube('r2_inox', [(.150, -1.590, .725), (.135, -1.625, .728), (.10, -1.640, .690)], .0042, 8)
    # face avant : alternateur, demarreur, filtre a huile, poulies
    p.tour('r2_alu', (-.262, -1.715, .43), X, [(0, .040), (.01, .058), (.07, .058), (.085, .045), (.085, 0)], 28); p.tour('r2_noir', (-.262, -1.715, .43), -X, [(0, .026), (.022, .026), (.022, .018), (.026, .018), (.026, 0)], 20)
    for a in np.arange(12)/12*6.283: p.boite('r2_noir', (-.22, -1.715 + .0575*np.cos(a), .43 + .0575*np.sin(a)), (.036, .006, .0025), .0006, X, (0, -np.sin(a), np.cos(a)))
    p.tour('r2_noir', (-.293, -1.545, .345), -X, [(0, .062), (.006, .066), (.024, .066), (.026, .060), (.026, .024), (.018, .022), (.018, 0)], 32); p.nappe('r2_gomme', [[(-.297 - d, y, z) for y, z in [(-1.545 + .068*np.cos(q), .345 + .068*np.sin(q)) for q in np.linspace(-2.6, 1.2, 16)] + [(-1.715 + .029*np.cos(q), .43 + .029*np.sin(q)) for q in np.linspace(1.4, 4.2, 9)]] for d in (0, .02)])
    p.tour('r2_noir', (.05, -1.70, .335), -Z, [(-.075, 0), (-.075, .034), (.0, .038), (.012, .034), (.014, 0)], 24); p.tour('r2_alu', (.03, -1.70, .42), X, [(0, .036), (.09, .036), (.10, .028), (.10, .020), (.13, .020), (.13, 0)], 22)
    # support moteur alu ajoure, cote distribution
    p.prisme('r2_alu', (-.40, -1.60, .60), X, Y, [(0, .02), (.05, 0), (.13, 0), (.13, .11), (.05, .11), (0, .09)], .018, .003); p.tour('r2_noir', (-.375, -1.545, .612), Z, [(0, .030), (.012, .030), (.016, .024), (.016, 0)], 22); p.vis('r2_inox', (-.375, -1.545, .626), Z, .007, .009)
    # boite de vitesses sequentielle, carter nervure
    p.tour('r2_alu', (.17, -1.50, .37), X, [(0, .135), (.03, .135), (.05, .11), (.11, .10), (.12, .085), (.24, .080), (.25, .070), (.25, 0)], 26)
    for a in np.arange(14)/14*6.283: p.boite('r2_alu', (.27, -1.50 + .088*np.cos(a), .37 + .088*np.sin(a)), (.15, .008, .012), .002, X, (0, -np.sin(a), np.cos(a)))
    p.boite('r2_alu', (.30, -1.50, .465), (.13, .09, .05), .006); p.tour('r2_noir', (.33, -1.50, .49), Z, [(0, .016), (.02, .016), (.02, .008), (.05, .008), (.05, 0)], 14)
    return p

# ============================================================ admission : collecteur, papillon, coude
def admission():
    p = Piece('r2_admission'); c = -.06
    def sec(x, k=1.):                                                                                       # section : haut de culasse vers l'avant, puis plenum arrondi
        q = [(-1.650, .628), (-1.665, .664), (-1.700, .700), (-1.745, .708), (-1.785, .690), (-1.803, .655), (-1.797, .618), (-1.768, .594), (-1.725, .588), (-1.680, .598)]; m = np.mean(q, 0); return [(x, m[0] + (a - m[0])*k, m[1] + (b - m[1])*k) for a, b in q]
    p.nappe('r2_plastique', [sec(c - .182, .86), sec(c - .176, .97), sec(c - .168), sec(c + .168), sec(c + .176, .97), sec(c + .182, .86)], bouts=True)
    for i, x in enumerate(np.linspace(c - .160, c + .160, 21)):
        g = 1.055 if i % 5 else 1.085; e = .0022 if i % 5 else .004; p.nappe('r2_plastique', [sec(x - e, .98), sec(x - e, g), sec(x + e, g), sec(x + e, .98)])
    for z0, y0 in ((.7075, -1.722), (.690, -1.772)): p.boite('r2_plastique', (c, y0, z0 + .003), (.335, .005, .012), .001)
    for x in CYL: p.boite('r2_plastique', (x, -1.652, .622), (.062, .018, .050), .005); p.vis('r2_inox', (x + .037, -1.660, .640), -Y, .0035, .006)
    p.boite('r2_noir', (c + .02, -1.735, .722), (.045, .030, .014), .003); p.boite('r2_noir', (c + .02, -1.710, .724), (.018, .024, .010), .002); etiquette(p, (c - .07, -1.733, .7185), X, Y, (.05, .018))
    # coude aluminium vers le papillon, cote droit bas
    P = [(-.120, -1.775, .610), (-.128, -1.800, .568), (-.165, -1.812, .545), (-.215, -1.808, .556), (-.262, -1.800, .580), (-.300, -1.795, .588)]; p.tube('r2_fonderie', P, (.036, .035, .034, .034, .033), 22); p.collier((-.215, -1.808, .556), (-1, .1, .4), .0355)
    d = unit((-1, .02, -.10)); o = A(-.300, -1.795, .588); p.tour('r2_fonderie', o - d*.004, d, [(0, .047), (.007, .047), (.007, .040), (.050, .040), (.050, .046), (.058, .046), (.058, .034)], 26)
    u, w, _ = repere(d); [p.vis('r2_inox', o + d*.056 + (u*np.cos(a) + w*np.sin(a))*.041, d, .003, .004) for a in (.8, 2.37, 3.94, 5.5)]
    v = unit(np.cross(d, Y)); p.boite('r2_noir', o + d*.030 - v*.058, (.072, .052, .040), .005, d, Y); p.boite('r2_noir', o + d*.030 - v*.086, (.056, .040, .016), .003, d, Y); [p.vis('r2_inox', o + d*(.030 + a) - v*.094 + Y*b, -v, .0025, .003) for a in (-.022, .022) for b in (-.014, .014)]
    p.tour('r2_inox', o + d*.026 - Y*.030, unit((.0, -.55, .83)), [(0, .022), (.012, .022), (.012, .0255), (.016, .0255)], 24); p.tour('r2_bleu_clair', o + d*.026 - Y*.030 + unit((0, -.55, .83))*.016, unit((0, -.55, .83)), [(0, .0245), (.040, .0245), (.044, .020), (.044, .012), (.040, .010), (.040, 0)], 26)
    p.tube('r2_bleu', [tuple(o + d*.050), tuple(o + d*.066), (-.390, -1.796, .566), (-.407, -1.806, .535), (-.410, -1.822, .500)], .0355, 22); p.collier(o + d*.062, d, .0362)
    return p

# ============================================================ echappement : 4 tubes, turbo
def turbo():
    p = Piece('r2_turbo'); T = A(-.060, -1.330, .570); c = -.06                                              # axe du turbo selon x, turbine en x-, compresseur en x+
    p.boite('r2_inox', (c, -1.437, .590), (.375, .009, .062), .002)
    for i, x in enumerate(CYL):
        k = (x - T[0]); p.tube('r2_titane', [(x, -1.436, .590), (x - .01*k, -1.400, .592), (x - .35*k - .020, -1.372, .612 + .020*(i % 2)), (T[0] - .045 + k*.10, -1.352, .640 + .012*(i % 2)), (T[0] - .058 + k*.05, -1.335, .620)], .0185, 16); p.tour('r2_inox', (x, -1.4325, .590), Y, [(0, .026), (.006, .026), (.007, .019)], 18)
        for z in (-.024, .024): p.vis('r2_inox', (x + .025, -1.432, .590 + z), Y, .0035, .006)
    def volute(m, x, r0, r1, a0, sens, l):                                                                  # escargot : section qui grossit
        q = np.linspace(0, 1, 30); G = []
        for t in q:
            a = a0 + sens*t*5.6; r = r0 + (r1 - r0)*t; e = A(0, np.cos(a), np.sin(a)); b = np.arange(12)/12*6.283; G.append([T + X*x + e*(l + r*.55 + r*np.cos(k)) + X*r*np.sin(k) for k in b])
        p.nappe(m, G, bouts=True); return G[-1]
    volute('r2_fonte_chaude', -.055, .012, .030, 1.2, -1, .034); volute('r2_fonderie', .062, .011, .029, -.6, 1, .040)
    p.tour('r2_fonte_chaude', T - X*.030, -X, [(0, .040), (.045, .040), (.055, .034), (.075, .034), (.075, .040), (.081, .040), (.081, .029)], 26); p.tour('r2_fonte', T - X*.032, X, [(0, .046), (.006, .046), (.008, .030), (.050, .030), (.052, .050), (.060, .050)], 24)
    p.tour('r2_fonderie', T + X*.030, X, [(0, .052), (.045, .050), (.052, .036), (.085, .034), (.085, .038), (.092, .038), (.092, .031)], 28)
    p.tour('r2_inox', T + X*.118, X, [(0, .0385), (.004, .043), (.020, .043), (.022, .040), (.044, .036), (.050, .036), (.050, .030), (.020, .016)], 28)      # bride 32 mm et sa bague
    [p.tube('r2_inox', [T + X*.137 + A(0, .045*np.cos(a), .045*np.sin(a)), T + X*.152 + A(0, .049*np.cos(a), .049*np.sin(a))], .0008, 5, lisse=False) for a in (.5, 2.6)]; p.boite('r2_rouge', T + A(.140, 0, .0445), (.010, .010, .004), .001)
    p.tour('r2_fonderie', T + A(.045, .048, .050), unit((.1, .6, .75)), [(0, .030), (.016, .030), (.018, .026), (.030, .026), (.032, .020), (.032, 0)], 20)                               # soupape de decharge
    p.tour('r2_inox', T + A(-.10, .055, .010), unit((.9, .1, .3)), [(0, .010), (.004, .026), (.022, .026), (.026, .012), (.030, .012), (.030, 0)], 20); p.tube('r2_inox', [T + A(-.10, .055, .010), T + A(-.10, .045, -.02), T + A(-.075, .03, -.035)], .003, 7)
    # ecran thermique ajoure dore, au dessus de la turbine
    G = [[(x, T[1] + r*np.cos(a), T[2] + .012 + r*np.sin(a)) for a in np.linspace(.35, 2.75, 14)] for x, r in ((-.215, .080), (-.205, .092), (-.020, .092), (-.012, .082))]; p.nappe('r2_ecran', G, ferme=False, uv=(16, 16)); p.nappe('r2_ecran', [[q for q in g[::-1]] for g in (np.array(G) - A(0, 0, .0015)).tolist()], ferme=False, uv=(16, 16))
    p.tube('r2_titane', [T - X*.108, T + A(-.150, .015, -.010), T + A(-.165, .050, -.09), T + A(-.10, .070, -.19), (.02, -1.215, .36), (.08, -1.17, .33)], .034, 20); p.tour('r2_inox', T - X*.104, -X, [(0, .043), (.012, .043)], 24)
    # lubrification et eau du turbo
    p.tube('r2_tresse', [T + A(-.005, 0, .032), T + A(-.002, -.006, .085), (.02, -1.40, .70), (.10, -1.43, .70)], .0055, 8, uv=(60, 60)); p.raccord(T + A(-.005, 0, .030), Z, .0055)
    return p

# ============================================================ air : prise avant, conduit carbone, boite a air
def air():
    p = Piece('r2_air'); n = 28
    def ov(o, t, l, h, e=2.6):                                                                               # section ovale "carree"
        t = unit(t); u = unit(np.cross(Z, t)); w = np.cross(t, u); a = np.arange(n)/n*2*np.pi; f = lambda q: np.sign(q)*np.abs(q)**(2/e); return np.asarray(o) + np.outer(f(np.cos(a))*l/2, u) + np.outer(f(np.sin(a))*h/2, w)
    K = [((.420, -1.965, .640), .110, .070), ((.418, -1.900, .672), .120, .075), ((.402, -1.810, .712), .130, .082), ((.370, -1.715, .738), .140, .088), ((.325, -1.625, .755), .152, .094), ((.275, -1.545, .764), .162, .100), ((.235, -1.480, .760), .160, .104)]
    C = courbe([k[0] for k in K], .010); q = np.linspace(0, 1, len(C)); qk = [np.abs(np.linalg.norm(C - A(*k[0]), axis=1)).argmin()/(len(C) - 1) for k in K]; t = np.gradient(C, axis=0)
    G = [ov(C[i], t[i], np.interp(q[i], qk, [k[1] for k in K])*(1 + .010*np.sin(i*.9)**2*(q[i] > .45)), np.interp(q[i], qk, [k[2] for k in K])) for i in range(len(C))]; p.nappe(CB, G, uv=UVC, bouts=True)
    for i in (int(.30*len(C)), int(.93*len(C))): g = lambda k, j: (np.array(G[j]) - C[j])*k + C[j]; p.nappe('r2_noir', [g(1.0, i), g(1.05, i), g(1.05, i + 1), g(1.0, i + 1)])
    j = int(.52*len(C)); etiquette(p, C[j] + Z*.0495, unit(t[j]), unit(np.cross(Z, t[j])), (.034, .014))
    # boite a air fermee, au dessus de la boite de vitesses, vers la bride du turbo
    p.boite(CB, (.225, -1.425, .735), (.150, .130, .120), .010, coin=.028); p.boite('r2_noir', (.225, -1.425, .742), (.156, .136, .008), .002, coin=.030)
    for s in (-1, 1): p.boite('r2_inox', (.225 + s*.078, -1.425, .742), (.005, .022, .034), .001); p.boite('r2_inox', (.225 + s*.0815, -1.425, .751), (.004, .014, .012), .001)
    p.tube(CB, [(.190, -1.385, .705), (.182, -1.350, .670), (.165, -1.335, .605), (.128, -1.330, .572)], (.043, .041, .038, .037), 24, uv=UVC); p.collier((.133, -1.3305, .575), (-1, .1, -.7), .0385)
    return p

# ============================================================ refroidissement : radiateur, ventilateur, echangeur
def radiateur():
    p = Piece('r2_radiateur'); y = -1.895; x0, x1 = -.355, .345; z0, z1 = .425, .705
    p.boite('r2_ailettes', ((x0 + x1)/2, y, (z0 + z1)/2), (x1 - x0, .042, z1 - z0), .001)
    for s, x in ((-1, x0), (1, x1)): p.nappe('r2_alu', [[(x + s*a, y + b, z) for a, b in ((0, -.026), (.030, -.022), (.036, 0), (.030, .022), (0, .026))] for z in (z0 - .004, z1 + .004)], bouts=True)
    for z in (z0 - .006, z1 + .005): p.boite('r2_alu', ((x0 + x1)/2, y, z), (x1 - x0 + .072, .054, .012), .002)
    p.boite('r2_alu', (-.005, y + .012, z1 + .014), (.70, .026, .006), .001)
    for x in np.linspace(x0 + .02, x1 - .02, 13): p.vis('r2_inox', (x, y + .012, z1 + .017), Z, .0028, .003)
    p.prisme('r2_alu', (-.045, y + .004, z1 + .017), X, Y, [(0, 0), (.09, 0), (.07, .035), (.02, .035)], .004, .001)
    for x in (-.20, .16):                                                                                     # grenouilleres du conduit d'air
        p.boite('r2_inox', (x, y - .032, z1 - .012), (.024, .003, .046), .0008); p.boite('r2_inox', (x, y - .037, z1 - .020), (.018, .008, .026), .002); [p.tube('r2_inox', [(x + s*.008, y - .036, z1 - .012), (x + s*.008, y - .030, z1 + .016), (x + s*.007, y - .006, z1 + .020)], .0013, 6) for s in (-1, 1)]; p.boite('r2_inox', (x, y - .004, z1 + .020), (.022, .008, .004), .001)
    p.boite('r2_carbone', (-.005, y - .058, z1 - .004), (.70, .058, .003), .001); p.boite('r2_carbone', (-.005, y - .030, z1 - .040), (.70, .003, .070), .001)
    # ventilateur : entourage carbone, 9 pales, moteur
    f = A(.035, y + .052, .565); r = .128; a = np.linspace(0, 2*np.pi, 49)[:-1]; ring = lambda q, d: [f + A(q*np.cos(k), d, q*np.sin(k)) for k in a]
    p.nappe('r2_plastique', [ring(r + .006, -.028), ring(r + .006, .016), ring(r + .001, .018), ring(r + .001, -.028)])
    def carre(k): c, s = np.cos(k), np.sin(k); m = max(abs(c)/.215, abs(s)/.132); return f + A(c/m, -.030, s/m)
    p.nappe(CB, [[carre(k) for k in a], ring(r + .012, -.012), ring(r + .006, .010)], uv=UVC)
    for k in np.arange(9)/9*2*np.pi:
        G = []
        for q in np.linspace(.034, r - .004, 9): t = k + .55*((q - .034)/r)**1.3; e = A(np.cos(t), 0, np.sin(t)); g = A(-np.sin(t), 0, np.cos(t)); l = .026 + .020*(q/r); G.append([f + e*q - g*l*.5 + Y*.010, f + e*q + Y*.004, f + e*q + g*l*.5 - Y*.010, f + e*q + Y*.0015])
        p.nappe('r2_plastique', G, bouts=True)
    p.tour('r2_noir', f - Y*.014, Y, [(0, .036), (.026, .036), (.032, .030), (.032, 0)], 24); p.tour('r2_alu', f + Y*.018, Y, [(0, .044), (.018, .044), (.022, .038), (.022, .016), (.028, .014), (.028, 0)], 28); [p.vis('r2_inox', f + A(.036*np.cos(k), .040, .036*np.sin(k)), Y, .003, .003) for k in np.arange(6)/6*6.283]
    for k in (.35, 2.6, 4.7): e = A(np.cos(k), 0, np.sin(k)); p.boite('r2_noir', f + e*.085 + Y*.026, (.100, .016, .005), .001, e, Y)
    etiquette(p, f + A(-.012, .0405, .010), X, Z, (.026, .014))
    # durites d'eau
    p.tube('r2_bleu', [(-.368, y + .020, .660), (-.375, y + .055, .672), (-.350, -1.76, .640), (-.335, -1.70, .600)], .0185, 16); p.collier((-.369, y + .030, .664), Y, .0188)
    p.tour('r2_inox', (x0 - .010, y, z1 + .008), Z, [(0, .017), (.010, .017), (.012, .021), (.022, .021), (.024, .017), (.024, 0)], 12)
    return p
def echangeur():
    p = Piece('r2_echangeur'); y = -1.935
    p.boite('r2_ailettes', (0, y, .325), (.64, .062, .150), .001)
    for s in (-1, 1): p.nappe('r2_alu', [[(s*(.32 + a), y + b, z) for a, b in ((0, -.034), (.045, -.030), (.066, 0), (.045, .030), (0, .034))][::s] for z in (.247, .403)], bouts=True)
    for z in (.247, .403): p.boite('r2_alu', (0, y, z), (.70, .068, .006), .001)
    # sortie vers le papillon, cote droit
    p.tube('r2_alu', [(-.372, y + .02, .385), (-.396, -1.880, .425), (-.408, -1.842, .468), (-.410, -1.824, .505)], .034, 20); p.collier((-.410, -1.823, .503), (0, .4, 1), .0362)
    # entree : compresseur -> gaine tissee devant le moteur -> manchon bleu -> echangeur, cote gauche
    p.tube('r2_alu', [(.300, -1.262, .640), (.345, -1.275, .700), (.392, -1.330, .728), (.430, -1.42, .715), (.447, -1.52, .690)], .029, 20); p.tube('r2_bleu', [(.443, -1.495, .697), (.449, -1.540, .684), (.452, -1.585, .665)], .0325, 20); [p.collier(o, d, .0328) for o, d in (((.4445, -1.507, .694), (.1, -1, -.2)), ((.4515, -1.575, .669), (.1, -1, -.4)))]
    p.tube('r2_tissu', [(.452, -1.580, .667), (.470, -1.660, .625), (.478, -1.750, .560), (.470, -1.830, .480), (.440, -1.885, .420)], .030, 20, uv=(45, 45)); p.tube('r2_bleu', [(.452, -1.866, .440), (.425, -1.905, .398), (.385, y + .01, .372)], .033, 20); p.collier((.450, -1.870, .436), (-.4, -.6, -.7), .0333)
    p.tube('r2_alu', [(.050, -1.300, .600), (.120, -1.262, .625), (.210, -1.246, .630), (.300, -1.262, .640)], .028, 18)
    return p

# ============================================================ accessoires fixes a la caisse
def accessoires():
    p = Piece('r2_accessoires')
    # bocal translucide, liquide rose, bouchon noir
    o = A(.520, -1.440, .735); prof = [(0, 0), (0, .030), (.008, .048), (.030, .062), (.050, .062), (.072, .052), (.082, .036), (.090, .032)]
    p.tour('r2_liquide', o + Z*.001, Z, [(0, 0), (0, .029), (.008, .046), (.030, .0600), (.040, .0605), (.040, 0)], 28); p.tour('r2_bocal', o, Z, prof, 32); p.tour('r2_bocal', o + Z*.040, Z, [(0, .0622), (0, .067), (.004, .067), (.004, .0622)], 32); p.tour('r2_noir', o + Z*.086, Z, [(0, .036), (.003, .038), (.022, .038), (.026, .034), (.026, 0)], 24); [p.boite('r2_noir', o + A(.038*np.cos(k), .038*np.sin(k), .098), (.004, .005, .020), .001, (np.cos(k), np.sin(k), 0), (-np.sin(k), np.cos(k), 0)) for k in np.arange(16)/16*6.283]; p.boite('r2_rouge', o + Z*.1125, (.030, .010, .001), .0003)
    p.tube('r2_bocal', [o + A(-.050, .0, .068), o + A(-.085, .03, .072)], .009, 12, lisse=False)
    # recuperateur d'huile en alu poli, bouchon vert
    q = A(.170, -1.280, .690); p.tour('r2_alu', q, Z, [(0, 0), (0, .036), (.004, .040), (.150, .040), (.156, .034), (.160, .022), (.168, .022)], 30); [p.tour('r2_inox', q + Z*z, Z, [(0, .0402), (0, .042), (.012, .042), (.012, .0402)], 30) for z in (.035, .110)]; p.tour('r2_vert_clair', q + Z*.166, Z, [(0, .025), (.016, .025), (.019, .021), (.019, 0)], 8)
    p.raccord(q + A(-.034, 0, .140), (-1, 0, .25), .0075); p.raccord(q + A(.020, -.034, .140), (.3, -1, .2), .0075)
    # bocal de frein
    b = A(.430, -1.300, .765); p.tour('r2_bocal', b, Z, [(0, 0), (0, .024), (.050, .024), (.052, .021)], 20); p.tour('r2_liquide_frein', b, Z, [(.001, 0), (.001, .023), (.034, .023), (.034, 0)], 20); p.tour('r2_noir', b + Z*.050, Z, [(0, .025), (.014, .025), (.016, .022), (.016, 0)], 16)
    # durites translucides roses, durite rouge
    p.tube('r2_rose', [o + A(-.082, .03, .072), (.38, -1.330, .845), (.27, -1.385, .826), (.16, -1.400, .800), (.10, -1.440, .775), (.085, -1.475, .770)], .0068, 10)
    p.tube('r2_rose', [(.085, -1.475, .770), (.110, -1.560, .775), (.125, -1.640, .770), (.085, -1.710, .755), (-.02, -1.750, .745), (-.15, -1.785, .742), (-.27, -1.830, .735), (-.352, -1.872, .732), (-.365, y_r, .728)], .0068, 10); [p.collier(c, d, .0072, 'r2_blanc', .005) for c, d in (((.125, -1.636, .770), (.1, -1, 0)), ((-.02, -1.750, .745), (-1, -.3, 0)))]
    p.raccord((.085, -1.470, .765), (0, 0, 1), .007); p.tube('r2_rouge_silicone', [(-.175, -1.655, .716), (-.190, -1.690, .728), (-.196, -1.740, .728), (-.200, -1.812, .672), (-.196, -1.838, .56), (-.190, -1.835, .46)], .0105, 12)
    # durites tressees noires vers le tablier, raccords bleus
    for i, (dx, r) in enumerate(((0, .0085), (.021, .0085), (.040, .0065), (.056, .0055))):
        P = [(.395 + dx*.6, -1.66, .52), (.415 + dx, -1.58, .600), (.420 + dx, -1.48, .650 + .008*i), (.405 + dx, -1.36, .690 + .010*i), (.392 + dx, -1.24, .710), (.385 + dx, -1.175, .700)]; p.tube('r2_tresse', P, r, 10, uv=(60, 60)); C = courbe(P, .01); p.raccord(C[len(C)//3], C[len(C)//3 + 1] - C[len(C)//3], r)
    # faisceaux : tronc le long du tablier, derivations reperees en jaune
    p.tube('r2_gaine', [(-.52, -1.40, .700), (-.46, -1.300, .765), (-.36, -1.245, .775), (-.20, -1.225, .768), (.0, -1.222, .766), (.20, -1.225, .764), (.30, -1.24, .740)], .0115, 12, uv=(40, 40))
    J = (('r2_jaune'),)
    for k, P in enumerate(([(-.36, -1.245, .775), (-.31, -1.35, .772), (-.265, -1.44, .760), (-.215, -1.478, .744)], [(-.20, -1.225, .768), (-.195, -1.33, .762), (-.180, -1.42, .752), (-.160, -1.478, .748)], [(-.02, -1.222, .766), (.02, -1.34, .775), (.055, -1.44, .762), (.090, -1.478, .744)], [(-.36, -1.245, .775), (-.352, -1.42, .752), (-.350, -1.58, .730), (-.352, -1.72, .690), (-.348, -1.79, .640)], [(.085, -1.478, .742), (.135, -1.555, .748), (.180, -1.60, .735), (.190, -1.585, .725)], [(-.350, -1.60, .728), (-.29, -1.70, .738), (-.17, -1.722, .738), (-.06, -1.714, .730)], [(.190, -1.60, .720), (.175, -1.70, .690), (.13, -1.77, .665), (.06, -1.82, .640)])): fil(p, P, (.0042, .0036, .0036, .0046, .0032, .0032, .0040)[k], 'r2_gaine', ((.35, 'r2_jaune'), (.72, 'r2_blanc' if k % 2 else 'r2_jaune')))
    p.tube('r2_noir', [(-.60, -1.42, .690), (-.56, -1.33, .800), (-.45, -1.262, .806), (-.25, -1.285, .800), (-.05, -1.300, .803), (.10, -1.345, .790)], .0085, 12)
    return p
y_r = -1.895
def tetes():                                                                                                   # tetes d'amortisseurs : platine, rotule, molette rouge
    p = Piece('r2_tetes')
    for s in (-1, 1):
        o = A(s*.610, -1.335, .872); p.prisme('r2_alu', o - Z*.006, X, Y, [(.052*np.cos(a), .052*np.sin(a)) for a in np.arange(24)/24*6.283], .008, .0015); p.tour('r2_noir', o + Z*.002, Z, [(0, .030), (.006, .030), (.010, .024), (.010, .014)], 24); p.tour('r2_inox', o + Z*.008, Z, [(0, .013), (.012, .013), (.012, .008), (.020, .008)], 6); p.tour('r2_rouge', o + Z*.026, Z, [(0, .010), (.002, .014), (.020, .014), (.023, .011), (.023, 0)], 14)
        for a in (.5, 2.6, 4.7): p.vis('r2_inox', o + A(.041*np.cos(a), .041*np.sin(a), .002), Z, .0045, .008)
    return p
def baie():
    p = Piece('r2_baie'); H = np.load(os.path.join(R, 'hauteurs.npz')); hx, hy, hz = H['x'], H['y'], H['z']
    def tendu(m, xs, ys, dz, dans, jupe=0):
        G = np.full((len(ys), len(xs), 3), np.nan)
        for i, y in enumerate(ys):
            for j, x in enumerate(xs):
                a, b = np.abs(hx - x).argmin(), np.abs(hy - y).argmin(); q = hz[max(b-1, 0):b+2, max(a-1, 0):a+2]
                if np.isfinite(q).any() and dans(x, y): G[i, j] = (x, y, np.nanmax(q) + dz)
        ok = np.isfinite(G[:, :, 0]); n = len(xs); V = G.reshape(-1, 3); F = []; B = {}
        for i in range(len(ys) - 1):
            for j in range(n - 1):
                if ok[i:i+2, j:j+2].all():
                    a, b, c, d = i*n + j, i*n + j + 1, (i+1)*n + j + 1, (i+1)*n + j
                    F += [(a, b, c), (a, c, d)]
                    for e in ((a, b), (b, c), (c, d), (d, a)): B[e] = 1
        bord = [e for e in B if e[::-1] not in B]; V2 = V.copy(); V2[:, 2] -= jupe; k = len(V)
        if jupe: F += [t for a, b in bord for t in ((b, a, a + k), (b, a + k, b + k))]
        us = sorted({i for f in F for i in f}); re_ = {u: i for i, u in enumerate(us)}; W = np.vstack((V, V2))[us]; p.add(m, W, [[re_[i] for i in f] for f in F])
    # tablier et grille sous pare-brise en noir ; cotes en gris ; joue composite contre l'aile
    tendu('r2_noir', np.linspace(-.72, .72, 61), np.linspace(-1.262, -.98, 13), .006, lambda x, y: y > -1.262 + 0*x, .05)
    for s in (-1, 1): tendu('r2_gris', s*np.linspace(.40, .665, 13)[::s], np.linspace(-1.90, -1.262, 31), .005, lambda x, y: (x - s*.610)**2 + (y + 1.335)**2 > .030**2, .06)
    for s in (-1, 1): p.nappe('r2_composite', [[(s*x, y, z) for x, z in ((.668, .60), (.672, .74), (.690, .80))][::s] for y in np.linspace(-1.70, -1.27, 8)], ferme=False)
    return p
if __name__ == '__main__':
    D = {}; tot = 0
    for f in (bloc, admission, turbo, air, radiateur, echangeur, accessoires, tetes, baie):
        p = f(); n = 0
        for i, (m, (P, N, U)) in enumerate(p.triangles().items()): D.update({'%s%d|%s|%s|%s' % (p.nom, i, p.nom, m, c): v.astype(np.float32) for c, v in zip('pnu', (P, N, U))}); n += len(P)//3
        print('%-16s %6d triangles' % (p.nom, n)); tot += n
    np.savez_compressed(os.path.join(R, 'moteur.npz'), **D); print('total', tot, sorted({k.split('|')[2] for k in D}))
