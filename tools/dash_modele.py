# Planche de bord et electronique Rally2. Repere voiture : x+ = gauche (pilote), y- = avant, z = haut (m). Disposition : skoda_tableau_de_bord.jpg et skoda_volant.jpg.   python Outils/dash_modele.py [-v]
import os, sys, json, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); from dash_outils import *
D3 = os.path.join(I_, '..', '3D'); TMP = 'D:/rallye2_tmp_dash/'
# matiere : (couleur lineaire, metal, rugosite, motif). 'floc' et 'verre' sont des matieres a part en jeu, tout le reste tient sur une planche
MAT = {'floc': ((.017, .017, .018), 0, .95, None), 'verre': ((.004, .004, .005), 0, .08, None), 'plastique': ((.022, .022, .024), 0, .52, 'grain'), 'noir': ((.014, .014, .015), 0, .42, None), 'gomme': ((.012, .012, .013), 0, .75, 'grain'), 'gaine': ((.020, .020, .022), 0, .62, 'gaine'), 'anonoir': ((.026, .026, .029), .75, .40, 'grain'),
       'alu': ((.50, .51, .53), 1, .36, 'grain'), 'inox': ((.58, .58, .59), 1, .26, None), 'touche': ((.055, .058, .064), 0, .55, None), 'panneau': ((.016, .017, .019), 0, .48, 'grain'), 'rouge': ((.58, .012, .010), 0, .30, None), 'jaune': ((.78, .47, .01), 0, .32, None), 'bleu': ((.008, .09, .52), 0, .30, None), 'sarcelle': ((.0, .22, .20), 0, .30, None),
       'blanc': ((.70, .70, .68), 0, .34, None), 'orange': ((.75, .17, .01), 0, .4, None), 'manchonjaune': ((.70, .42, .01), 0, .55, None), 'manchonbleu': ((.01, .06, .34), 0, .55, None)}

# ---------------------------------------------------------------- planche floquee
def cr(P, m):                                                                             # Catmull-Rom uniforme : m pas par intervalle, passe par tous les points
    P = np.asarray(P, float); Q = np.vstack((2*P[0] - P[1], P, 2*P[-1] - P[-2])); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i-1:i+3]
        for t in np.arange(m)/m: o.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(o + [P[-1]])
doux = lambda x, a, b: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))
# 16 points de profil (y, z), du pare-brise a la levre du bas. Meme numero = meme role partout.
PASS = A((-1.085, .960), (-.995, .966), (-.888, .969), (-.800, .966), (-.715, .957), (-.676, .941), (-.664, .912), (-.668, .879), (-.698, .868), (-.697, .852), (-.654, .841), (-.630, .815), (-.632, .782), (-.660, .754), (-.704, .738), (-.735, .745))
PIL = A((-1.085, .960), (-.995, .970), (-.888, .992), (-.800, 1.026), (-.722, 1.044), (-.690, 1.040), (-.696, 1.022), (-.730, 1.006), (-.768, .975), (-.778, .925), (-.772, .878), (-.735, .862), (-.690, .858), (-.668, .850), (-.676, .838), (-.700, .836))
def profil(x):
    a = abs(x); w = doux(x, .150, .222)*(1 - doux(x, .512, .590)); P = PASS.copy(); c = 1 - doux(a, .11, .21); P[10:, 1] += c*A(.0, .002, .004, .005, .005, .005)
    e = doux(a, .47, .615); P[10:, 1] += e*A(.006, .020, .036, .046, .056, .054); P[10:, 0] += e*A(-.004, -.010, -.012, -.010, .002, .004); P[6:10, 0] += doux(a, .55, .66)*A(0, .012, .022, .010)     # bouts : au-dessus des barres de portes de l'arceau, gorge qui meurt
    v = doux(x, .128, .250)*(1 - doux(x, .470, .600)); W = np.where(np.arange(16) < 8, w, np.where(np.arange(16) == 8, (w + v)/2, v))[:, None]; P = P*(1 - W) + PIL*W; vit = np.interp(a, [0, .2, .37, .5, .6, .66, .70], [-1.112, -1.100, -1.066, -1.026, -.972, -.925, -.905]); P[:2, 0] = [vit, vit*.52 + P[2, 0]*.48]; P[0, 1] = np.interp(a, [0, .6, .7], [.962, .962, .966]); return P
BOUT = .690; TROU = (.612, .690)                                                          # le montant d'arceau passe dans une decoupe
def planche():
    p = Piece('planche', 1); M = 6; F = np.unique(np.r_[np.linspace(-BOUT, BOUT, 277), -TROU[0], TROU[0]]); G = np.array([[(x, y, z) for y, z in cr(profil(x), M)] for x in F])
    cle = [-.690, -.666, -.640, -.612, -.575, -.535, -.49, -.40, -.28, -.21, -.16, -.11, 0, .09, .128, .150, .168, .184, .200, .222, .25, .30, .368, .43, .47, .490, .512, .532, .550, .568, .590, .612, .640, .666, .690]; li = [int(np.abs(F - k).argmin()) for k in cle]
    lj = [0, 1*M, 2*M, 3*M, 4*M - 3, 4*M, 5*M - 3, 5*M, 6*M - 3, 6*M, 7*M, 8*M - 2, 8*M, 9*M - 3, 9*M, 10*M - 3, 10*M, 11*M - 3, 11*M, 12*M - 3, 12*M, 13*M - 3, 13*M, 14*M - 2, 14*M, 15*M]
    trou = lambda x, j: abs(x) > TROU[0] and 2*M <= j < 3*M; q = p._p(.12); n = len(lj)
    a, b = np.meshgrid(np.arange(len(F) - 1), np.arange(G.shape[1] - 1), indexing='ij'); K = np.array([[not trou((F[i] + F[i+1])/2, j) for j in range(G.shape[1] - 1)] for i in range(len(F) - 1)]); a, b = a[K], b[K]; W = G.shape[1]; f = lambda i, j: i*W + j
    q.det('floc', G, np.concatenate((np.stack((f(a, b), f(a, b+1), f(a+1, b+1)), -1), np.stack((f(a, b), f(a+1, b+1), f(a+1, b)), -1)))[:, ::-1])
    g = G[np.ix_(li, lj)]; cu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=1), axis=2).mean(0))]; cv = F[li]; U = np.stack(np.meshgrid(cu, cv), -1).reshape(-1, 2); T = []
    for i in range(len(li) - 1):
        for j in range(n - 1):
            if trou((F[li[i]] + F[li[i+1]])/2, lj[j]): continue
            k, l, m, o = i*n + j, i*n + j + 1, (i+1)*n + j + 1, (i+1)*n + j; h = np.linalg.norm(g[i, j] - g[i+1, j+1]) <= np.linalg.norm(g[i, j+1] - g[i+1, j]); T += [(k, m, l), (k, o, m)] if h else [(k, o, l), (l, o, m)]
    q.tri(g.reshape(-1, 3), T, U, 0, q.carte('floc'))
    for s, i in ((1, -1), (-1, 0)):                                                      # joues cote porte
        P = g[i][:, 1:]; P = P[::-1]; ar = np.sum(P[:, 0]*np.roll(P[:, 1], -1) - P[:, 1]*np.roll(P[:, 0], -1)); I = list(range(len(P))); I = I if ar > 0 else I[::-1]; Fo = [tuple(I[k] for k in t) for t in oreilles(P[I])]; V = np.column_stack((np.full(len(P), s*BOUT), P)); Fo = Fo if s > 0 else [t[::-1] for t in Fo]; q.plan('floc', V, Fo, 5, Y*s, Z); q.det('floc', V, Fo)
    # ecran de serie remplace par un cache floque, bord rond et fond creuse (Skoda)
    r = p._p(.12); o = A(-.002, -.6625, .922); up = unit(A(0, -.16, 1)); no = np.cross(X, up); no = no if no[1] > 0 else -no; m = 40; t = np.arange(m)/m*2*np.pi
    def anneau(a, b, h, bas=1.): c, s = np.cos(t), np.sin(t); e = 4.6; u = np.sign(c)*np.abs(c)**(2/e)*a; v = np.sign(s)*np.abs(s)**(2/e)*b; u = u*(1 - .10*v/b*bas); return o + np.outer(u, X) + np.outer(v, up) + no*h
    R = [(.146, .064, -.030), (.145, .063, .004), (.1425, .0605, .011), (.138, .056, .0135), (.1335, .0515, .012), (.130, .048, .006), (.127, .045, .0035), (.02, .008, .0035)]; G2 = np.array([anneau(*k) for k in R]); r.nappe_ = 1
    r.dnappe('floc', G2 if np.cross(G2[1][1] - G2[1][0], G2[2][0] - G2[1][0]) @ (G2[1][0] - o) > 0 else G2[:, ::-1], True, True); sel = np.array([k for k in range(m) if (k % 10) in (2, 3, 4, 5, 6, 7, 8) or k % 10 == 0]); G3 = G2[:, sel]; sens = np.cross(G3[1][1] - G3[1][0], G3[2][0] - G3[1][0]) @ (G3[1][0] - o) > 0; G3 = G3 if sens else G3[:, ::-1]
    r.bande('floc', G3[[0, 1, 2, 3, 4, 5, 6]], True, 0); c = G3[6]; P2 = np.stack(((c - o) @ X, (c - o) @ up), 1); I = list(range(len(c))); ar = np.sum(P2[:, 0]*np.roll(P2[:, 1], -1) - P2[:, 1]*np.roll(P2[:, 0], -1)); I = I if (ar > 0) == (np.cross(X, up) @ no > 0) else I[::-1]
    Fo = oreilles(P2[I] if ar > 0 or True else P2) if ar > 0 else [tuple(len(c) - 1 - k for k in t_) for t_ in oreilles(P2[::-1])]
    Fo = [f if np.cross(c[f[1]] - c[f[0]], c[f[2]] - c[f[0]]) @ no > 0 else f[::-1] for f in Fo]; r.plan('floc', c, Fo, 0, X*(1 if np.cross(X, up) @ no > 0 else -1), up); return p

# ---------------------------------------------------------------- ecrans
PAGE = 1024
def dalle(p, o, x, y, l, h, zone):                                                        # vitre : morceau de la page d'ecran (zone en pixels, origine en haut a gauche)
    q = p._p(1.); V = np.array([o - x*l/2 - y*h/2, o + x*l/2 - y*h/2, o + x*l/2 + y*h/2, o - x*l/2 + y*h/2]); x0, y0, w, k = zone; u0, u1, v0, v1 = x0/PAGE, (x0 + w)/PAGE, 1 - (y0 + k)/PAGE, 1 - y0/PAGE
    q.tri(V, [(0, 1, 2), (0, 2, 3)], [(0, 0), (l, 0), (l, h), (0, h)], 0, q.carte('verre')); q.det('verre', V, [(0, 1, 2), (0, 2, 3)]); q.ecran = np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])[[0, 1, 2, 0, 2, 3]]; q.verre = True; return q
def base(n, haut=Z): z = unit(n); x = unit(np.cross(haut, z)); return x, np.cross(z, x), z    # x = droite de celui qui regarde la face, y = haut, z = vers lui
def caisse_ecran(p, o, n, L, H, E, l, h, zone, coin, bl, vis_, dens=2.):
    x, y, z = base(n); q = p.boite('plastique', o, (L, H, E), .0025, x, y, bl, 'b', coin, 3, dens); f = o + z*(E/2)
    P = [(sx*(l/2 + .0035), sy*(h/2 + .0035)) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; q.dprisme('noir', f - z*.004, x, y, P, .0048, .0006); q.decalage = None
    for sx in (-1, 1):
        for sy in (-1, 1): q.vis(f + x*sx*(L/2 - vis_) + y*sy*(H/2 - vis_), z, .0024, 'noir')
    dalle(p, f + z*.0009, x, y, l, h, zone); return q, x, y, z
OP, NP_ = A(.368, -.664, 1.031), unit(A(0, .985, .170))                                  # au-dessus de la jante et devant la casquette : visible volant tourne aussi, voir dash_vue.py
def ecran_pilote():
    p = Piece('ecran_pilote', 2); q, x, y, z = caisse_ecran(p, OP, NP_, .118, .076, .020, .096, .056, (0, 640, 658, 384), .007, .0022, .0052, 1.5)
    for i in range(10): q.dboite('noir', OP + z*.0100 + x*(-.0405 + .009*i) + y*.0332, (.0046, .0028, .0016), x, y, .0005)              # temoins de passage : la fenetre, la lumiere est a l'ecran
    b = p.boite('anonoir', OP - z*.0125 - y*.020, (.076, .026, .006), .001, x, y, 0, 'b', dens=.6)                # platine et deux bras jusqu'au fond de la casquette
    for s in (-1, 1): c = OP - z*.012 - y*.020 + X*s*.028; p.tube('anonoir', [c, A(c[0], -.776, .950)], .0055, 6, lisse=False, dens=.6); p.boite('anonoir', A(c[0], -.7725, .952), (.022, .030, .005), .0008, X, unit(A(0, -.2, 1)), 0, 'b', dens=.6)
    for s in (-1, 1): m = p.tour('noir', OP + x*s*.059 - z*.002, x*s, [(0, .0085), (.007, .0085), (.0085, .007), (.0085, 0)], 10, dens=2); m.part = 'molette_ecran'; [m.dboite('noir', OP + x*s*.0625 - z*.002 + .0085*(np.cos(a)*y + np.sin(a)*z), (.0055, .0012, .0012), x, y, .0002) for a in np.arange(14)/14*6.283]
    return p
OC, NC = A(-.015, -.648, .648), unit(A(-.30, .885, .355))
def ecran_central():
    p = Piece('ecran_central', 1.5); q, x, y, z = caisse_ecran(p, OC, NC, .262, .176, .026, .236, .1475, (0, 0, 1024, 640), .009, .003, .0075, .9)
    for s in (-1, 1):                                                                    # oreilles de fixation
        e = p.prisme('anonoir', OC - z*.012 + x*s*.131 - y*.045, x*s, y*1., [(-.004, 0), (.013, .012), (.013, .078), (-.004, .090)], .004, .0006, dens=1.6, moins=''); [e.vis(OC - z*.0075 + x*s*.1385 + y*k, z if s > 0 else z, .003) for k in (-.022, .022)]
    # pied : panneau noir plie pose sur le tunnel
    P = [(-.752, .478), (-.612, .458), (-.640, .525), (-.690, .575), (-.712, .660), (-.728, .738), (-.752, .738)]; b = p.prisme('plastique', (-.098, 0, 0), Y, Z, P, .166, .004, .003, 'b', dens=.35); b2 = None
    for xx in (-.080, .050): b.vis((xx, -.6255, .493), unit(A(0, .91, .41)), .0035)
    c = p.boite('anonoir', OC - NC*.026, (.10, .10, .028), .001, x, y, 0, 'b', dens=.5)                                          # platine derriere l'ecran
    # buse d'air orientable a droite de l'ecran
    d = unit(A(-.28, .95, .12)); o = A(-.208, -.668, .686); n = 18
    t = p.tour('plastique', o, d, [(-.030, .027), (-.004, .031), (.000, .037), (.012, .037), (.016, .034), (.016, .027), (.006, .022), (.004, 0)], n, dens=1.6)
    u, w, _ = repere(d); [t.dboite('plastique', o + d*.006 + .037*(np.cos(a)*u + np.sin(a)*w), (.0024, .0024, .010), np.cos(a)*u + np.sin(a)*w, d*-1 if False else np.cross(d, np.cos(a)*u + np.sin(a)*w), .0004) for a in np.arange(36)/36*6.283]
    for k in (-.013, 0, .013): t.dboite('plastique', o + d*.0065 + u*k, (.0022, .046 if k == 0 else .036, .003), u, np.cross(d, u), .0004)
    p.boite('anonoir', o - d*.020 + A(0, -.006, .030), (.020, .004, .050), .0005, X, Y, 0, '', dens=.5); return p

# ---------------------------------------------------------------- boitier de boutons
OB, NB = A(.0, -.060, .632), unit(A(0, .30, .954))
def boitier_boutons():
    p = Piece('boitier_boutons', 3.4); x, y, z = base(NB, -Y); L, H, E = .186, .158, .022                                              # x = droite, y = avant de la voiture
    q = p.boite('panneau', OB, (L, H, E), .003, x, y, .003, 'b', .012, 3); q.decor = 'boutons'; f = OB + z*E/2; W = lambda a, b, h=0: f + x*a + y*b + z*h; q.repere_ = (f, x, y, L, H)
    for a, b in ((-.086, .072), (.086, .072), (-.086, -.072), (.086, -.072)): q.vis(W(a, b), z, .0022, 'noir')
    for i, a in enumerate((-.040, -.0135, .0135, .040)):                                  # clavier souple : 3 colonnes de touches et deux grandes bascules
        for j, b in enumerate((.026, .001, -.024, -.049)):
            if i in (1, 2) and j in (1, 2): continue
            k = p.boite('touche', W(a, b, .0012), (.0225, .0200, .0032), .0012, x, y, .0010, 'b', dens=3.4); k.decor = 'touche_%d%d' % (i, j)
    for i, a in ((1, -.0135), (2, .0135)): k = p.boite('touche', W(a, -.0115, .0012), (.0225, .0455, .0032), .0012, x, y, .0010, 'b', dens=3.4); k.decor = 'bascule_%d' % i
    for n, a, b, m in (('hazard', -.066, .054, 'rouge'), ('start', -.030, .054, 'rouge'), ('flash', .030, .054, 'sarcelle'), ('light', .068, .036, 'jaune'), ('highbeam', .070, .004, 'bleu'), ('dim', .070, -.028, 'blanc')):
        b_ = p.tour('inox', W(a, b), z, [(0, .0102), (.0035, .0102), (.0035, .0080)], 12, dens=2.); b_.part = 'collerette'; c = p.tour(m, W(a, b, .0035), z, [(0, .0078), (.0050, .0078), (.0075, .0052), (.0082, 0)], 12, b=.0014, dens=2.); c.part = 'poussoir_' + m; c.bouton = n
    k = p.tour('anonoir', W(-.072, .018), z, [(0, .0115), (.013, .0105), (.015, .009), (.015, 0)], 14, dens=2.2); k.bouton = 'als'; [k.dboite('anonoir', W(-.072, .018, .007) + .0110*(np.cos(a)*x + np.sin(a)*y), (.0018, .0014, .011), np.cos(a)*x + np.sin(a)*y, -np.sin(a)*x + np.cos(a)*y, .0004) for a in np.arange(18)/18*6.283]; k.dboite('blanc', W(-.072, .025, .0151), (.0016, .008, .0006), x, y, .0001)
    # interrupteur general sous cache rouge
    c = p.prisme('rouge', W(-.0815, -.050, 0), y, z, [(0, 0), (.036, 0), (.036, .010), (.029, .019), (.004, .019), (0, .012)], -.0 + .017, .0012, .0012, '', dens=2.); c.bouton = 'master'
    s = p.tour('inox', W(.072, -.056), z, [(0, .0062), (.005, .0062), (.005, .0030), (.018, .0036), (.0195, 0)], 8, dens=2.); s.bouton = 'ignition'
    # pietement : deux platines et deux tubes, pose sur le tunnel
    for sx in (-1, 1): 
        a = OB + x*sx*.062 - z*E/2; t = p.tube('anonoir', [a + y*.045 + z*.004, A(a[0], a[1] - .040, .462)], .0075, 8, lisse=False, dens=.6); t = p.tube('anonoir', [a - y*.045 + z*.004, A(a[0], a[1] + .050, .462)], .0075, 8, lisse=False, dens=.6)
        b = p.boite('anonoir', (a[0], a[1] + .006, .4635), (.030, .130, .005), .001, X, Y, 0, 'b', dens=.6); [b.vis((a[0], a[1] + .006 + k, .466), Z, .0032) for k in (-.022, .022)]
    b = p.boite('anonoir', OB - z*(E/2 + .003), (.150, .110, .006), .001, x, y, 0, 'h', dens=.4); return p

# ---------------------------------------------------------------- calculateur, boitier de puissance
OE, NE = A(-.420, -.846, .606), unit(A(0, .985, .17))
def prise(p, o, d, r, m='manchonjaune', part=None, dens=1.4):                             # connecteur rond a verrou et manchon retreint
    q = p.tour('anonoir', o, d, [(0, r*1.18), (.005, r*1.18), (.005, r), (.021, r), (.021, r*.80)], 12, dens=dens); u, w, _ = repere(d); [q.dboite('anonoir', o + d*.0125 + r*(np.cos(a)*u + np.sin(a)*w), (.0012, .0016, .011), np.cos(a)*u + np.sin(a)*w, np.cross(d, np.cos(a)*u + np.sin(a)*w), .0003) for a in np.arange(20)/20*6.283]
    t = p.tour(m, o + d*.021, d, [(0, r*.86), (.010, r*.80), (.026, r*.50)], 10, dens=dens*.8); q.part = 'prise_%.4f' % r; t.part = 'manchon_%s_%.4f' % (m, r); return o + d*.044
def calculateur():
    p = Piece('calculateur', 1.6); x, y, z = base(NE); q = p.boite('anonoir', OE, (.200, .140, .034), .003, x, y, .003, 'b', .006, 2); q.decor = 'calculateur'; f = OE + z*.017
    for i in range(9): q.dboite('anonoir', f + x*(.028 + .0075*i) + y*-.010, (.0030, .088, .0052), x, y, .001)                          # ailettes
    q.dboite('anonoir', f - x*.045 - y*.012, (.088, .056, .0014), x, y, .0005)
    for sx in (-1, 1):                                                                   # pattes et plots
        for sy in (-1, 1): c = p.boite('anonoir', OE + x*sx*.108 + y*sy*.050 - z*.014, (.022, .020, .005), .0008, x, y, 0, 'b', .005, 1, dens=1.); c.vis(OE + x*sx*.111 + y*sy*.050 - z*.0115, z, .0034); c.part = 'patte%d%d' % (sx, sy)
    for a, m, r in ((-.066, 'manchonjaune', .0150), (-.018, 'manchonbleu', .0150), (.030, 'manchonjaune', .0150), (.070, 'gomme', .0115)): prise(p, OE + x*a + y*.070 + z*.001, y, r, m)
    b = p.prisme('alu', OE - x*.118 - z*.026 - y*.060, x, y, [(0, 0), (.236, 0), (.236, .120), (0, .120)], .0025, .0005, moins='b', dens=.5); return p
OR, NR = A(-.074, -.532, .478), unit(A(0, .06, 1))
def boitier_puissance():
    p = Piece('boitier_puissance', 1.8); x, y, z = base(NR, -Y); q = p.boite('anonoir', OR, (.066, .100, .022), .002, x, y, .0018, 'b', .004, 2); q.decor = None
    r = p.boite('rouge', OR + z*.013, (.060, .084, .004), .001, x, y, .001, 'b', .003, 1); r.decor = 'puissance'; [r.vis(OR + z*.015 + x*a + y*b, z, .0022, 'inox') for a in (-.026, .026) for b in (-.038, .038)]
    for a in (.022, -.001): prise(p, OR + x*a - y*.050 + z*.001, -y, .0085, 'gomme', dens=1.4)
    return p

# ---------------------------------------------------------------- faisceaux d'habitacle
def faisceaux():
    p = Piece('faisceaux', .8); x, y, z = base(NE); G = lambda P, r, n=6, m='gaine', **k: p.tube(m, P, r, n, **k)
    def colliers(q, *f, m='noir'): [q.bague(m, k, .004, 1.10, .0004) for k in f]
    H = A(-.36, -.800, .800); top = [OE + x*a + y*(.070 + .044) + z*.001 for a in (-.066, -.018, .030, .070)]
    for i, (t, r) in enumerate(zip(top, (.0076, .0076, .0076, .0058))): q = G([t - y*.004, t + y*.018, t + y*.040 + A(.012, .006, 0), H + A(.010*i - .01, -.004*i, .010*(i % 2)), H + A(.09 + .01*i, -.012, .022)], r); colliers(q, .22)
    q = G([(-.30, -.812, .820), (-.16, -.800, .815), (-.09, -.790, .800), (.05, -.795, .815), (.21, -.810, .835), (.30, -.812, .850), (.352, -.800, .880), (.366, -.766, .902)], [.012, .012, .010, .0075, .0065], 7); colliers(q, .15, .3, .5, .7)                                                                                             # derriere la planche, vers l'ecran pilote
    q = G([(-.10, -.792, .802), (-.098, -.775, .755), (-.085, -.745, .725), (-.045, -.722, .690), (-.030, -.690, .660)], .0062); colliers(q, .4)            # ecran central
    # descente cote copilote, dans l'angle du tablier, puis le long du bas de caisse
    q = G([(-.42, -.812, .800), (-.53, -.832, .760), (-.582, -.842, .680), (-.586, -.844, .560), (-.580, -.830, .450), (-.566, -.750, .325), (-.566, -.670, .2890), (-.570, -.55, .2860), (-.572, -.450, .2880), (-.573, -.405, .3000), (-.574, -.350, .3480), (-.574, -.305, .3840), (-.574, -.265, .3860), (-.574, -.200, .3830)], .0085, 7); colliers(q, .2, .35, .5, .62, .74, .86)
    # tunnel : pied d'ecran -> boitier rouge -> boitier de boutons, cote copilote des leviers
    s = [OR + base(NR, -Y)[0]*a - base(NR, -Y)[1]*(.050 + .044) + base(NR, -Y)[2]*.001 for a in (.022, -.001)]
    q = G([s[0] + A(0, -.004, 0), s[0] + A(0, .022, -.004), (-.0945, -.36, .469), (-.098, -.27, .468), (-.098, -.17, .470), (-.070, -.105, .490), (-.045, -.078, .560), (-.040, -.070, .6245)], .0060); colliers(q, .25, .5, .7, m='manchonjaune')
    q = G([s[1] + A(0, -.004, 0), s[1] + A(-.001, .020, -.005), (-.0755, -.37, .468), (-.082, -.28, .467), (-.083, -.17, .467), (-.050, -.10, .478), (-.02, .02, .474), (-.02, .16, .468), (-.02, .30, .468)], .0052); colliers(q, .2, .45, .75)
    q = G([(-.108, -.70, .510), (-.118, -.64, .492), (-.122, -.56, .474), (-.118, -.46, .470), (-.112, -.36, .468), (-.112, -.2, .468), (-.108, -.02, .468), (-.09, .16, .468), (-.075, .30, .468)], .0085, 7); colliers(q, .15, .3, .45, .6, .8)
    t = p.tour('gomme', (-.30, -.8895, .800), Y, [(0, .026), (.006, .024), (.010, .017), (.010, 0)], 12, dens=1.); q = G([(-.30, -.884, .800), (-.30, -.850, .803), (-.31, -.818, .812), (-.35, -.806, .806)], .013, 8); return p                             # passage du tablier
PIECES = (planche, ecran_pilote, ecran_central, boitier_boutons, calculateur, boitier_puissance, faisceaux)
def tout(): return [f().finir() for f in PIECES]
if __name__ == '__main__':
    B = json.load(open(os.path.join(D3, 'dash_budget.json'), encoding='utf8')); tot = 0
    for p in tout():
        n = sum(len(q.t[0]) for q in p.L); h = sum(len(F) for q in p.L for _, _, F in q.H); tot += n; b = B.get(p.nom, 0); print('%-20s %5d / %5d  %s   detaille %d' % (p.nom, n, b, 'ok' if n <= b else 'DEPASSE', h), [(len(q.t[0]), q.mats[0]) for q in p.L] if '-v' in sys.argv else '')
    print('total', tot, '/', sum(v for a, v in B.items() if a != '_'))
