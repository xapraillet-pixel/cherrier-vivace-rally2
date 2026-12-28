# Volant, moyeu rapide, colonne. D'apres References/skoda_volant.jpg (boutons releves au pixel, volant 350 mm). Aucun logo de marque.
from hab_outils import *
HUB = A(.368, -.452, .851); COL = unit(A(.368, -.646, .78) - HUB)                        # moyeu et axe : noeuds int_strw et dsh2l du jeu, inchanges
N = -COL; R = A(-1, 0, 0); U = np.cross(N, R)                                             # vu du pilote : R a droite, U en haut, N vers lui
W = lambda a, b, c=0.: HUB + np.multiply.outer(np.asarray(a, float), R) + np.multiply.outer(np.asarray(b, float), U) + np.multiply.outer(np.asarray(c, float), N)
CJ = .082                                                                                 # plan de la jante devant le moyeu
# chaque bouton commande une vraie fonction du jeu ou du mod : (couleur, x, y, pictogramme, action) ; les zones cliquables sont ecrites par hab_export.py a partir de cette liste
BOUTONS = [('jaune', -80, 42, 'flash', 'common:highbeam'), ('bleu', 80, 42, 'stage', 'cherrier_r2_screen_stage'), ('bleu', -80, 9, 'hazard', 'common:toggle_hazard_signal'), ('rouge', 80, 8, 'LAUNCH', 'cherrier_r2_launch'),
           ('blanc', -60, -20, 'notes_tot', 'cherrier_r2_notes_earlier'), ('blanc', 60, -20, 'notes_tard', 'cherrier_r2_notes_later'), ('rouge', 0, -29, 'start', 'cherrier_r2_start'),
           ('turquoise', -45, -46, 'left', 'common:toggle_left_signal'), ('turquoise', 45, -46, 'right', 'common:toggle_right_signal'), ('noir', -25, -69, 'horn', 'common:horn'), ('jaune', 25, -69, 'lamp', 'common:toggle_headlights')]
MOLETTES = [(-34, 46, 'DISP', 'cherrier_r2_screen'), (34, 46, 'ALS', 'cherrier_r2_als')]
PLAQUE = [(-97, 44), (-90, 62), (-60, 69), (0, 72), (60, 69), (90, 62), (97, 44), (97, 2), (84, -28), (38, -80), (20, -88), (-20, -88), (-38, -80), (-84, -28), (-97, 2)]

def volant():
    p = Piece('volant', 2.6); nt, nr = 360, 32                                            # jante : tore, un peu plus epais aux prises
    t = np.linspace(0, 2*np.pi, nt + 1); f = np.linspace(0, 2*np.pi, nr, endpoint=False); RJ = .1595
    gros = lambda a: .0155 + .0016*np.exp(-((np.degrees(np.abs(np.arctan2(np.cos(a), np.sin(a)*1.))) - 62)/16)**2)
    G = []
    for a in t:                                                                           # a = 0 en haut, sens horaire
        d = A(np.sin(a), np.cos(a)); r = gros(a); q = RJ + r*np.cos(f); h = CJ + r*1.06*np.sin(f)*.98
        G.append(W(d[0]*q, d[1]*q, h))
    li = list(range(0, nt + 1, 5)); li = sorted(set(np.rint(np.linspace(0, nt, 41)).astype(int))); q = p.nappe('daim', G, li, list(range(0, nr, 4)), dens=1.5)
    # repere central jaune, couture interieure : cuits dans la texture
    i0 = 0
    for s, e in ((0, 4), (nt - 3, nt + 1)): q.dnappe('jaune_cuir', [HUB + (g - HUB) + (g - g.mean(0))*.035 for g in np.array(G)[s:e]])
    ci = np.array([W(np.sin(a)*(RJ - gros(a)*1.0), np.cos(a)*(RJ - gros(a)*1.0), CJ - .002) for a in t]); q.dtube('noir', ci, .0009, 6, lisse=False)
    for a in np.linspace(0, 2*np.pi, 190, endpoint=False):
        c = W(np.sin(a)*(RJ - gros(a)*1.01), np.cos(a)*(RJ - gros(a)*1.01), CJ - .002); tg = W(np.cos(a), -np.sin(a)) - HUB; q.dboite('fil', c, (.0052, .0011, .0011), unit(tg*.6 + N*.8), unit(np.cross(tg, N)), .0003)
    # branches gainees : larges a la jante, fines a la plaque
    def branche(a0, larg0, larg1, r0, b0=0.):
        d = A(np.sin(a0), np.cos(a0)); e = A(np.cos(a0), -np.sin(a0)); H = []; M = 25; J = 28
        for k in range(M):
            s = k/(M - 1); r = r0 + (.1555 - r0)*s; ev = larg0/2 + (larg1 - larg0)/2*s**1.5 + .016*max(0, (s - .72)/.28)**2.2; ep = .0070 + .0062*s**2; cz = .055 + (CJ - .055)*(s*s*(3 - 2*s)); v = np.linspace(0, 2*np.pi, J, endpoint=False)
            u = np.sign(np.cos(v))*np.abs(np.cos(v))**.62*ev; w = np.sign(np.sin(v))*np.abs(np.sin(v))**.8*ep; H.append(W(d[0]*r + e[0]*u + 0*w, d[1]*r + e[1]*u + b0*(1 - s), cz + w))
        q = p.nappe('daim', H, [0, 8, 15, 20, 24], [0, 4, 10, 14, 18, 24], dens=1.3); return q
    branche(np.radians(-86), .042, .046, .078, -.002); branche(np.radians(86), .042, .046, .078, -.002); branche(np.pi, .046, .046, .070)
    # plaque de boutons
    P = arrondi(np.array(PLAQUE, float)/1000, .010, 3); o = W(0, 0, .058)
    q = p.prisme('plaque', o, R, U, P, .012, .0025, bl=.0022, moins='', dens=3.0); q.face = 'plaque'; F = lambda a, b, c=0.: W(a/1000, b/1000, .070 + c)
    pb = np.array(PLAQUE, float)/1000*.965; pb = arrondi(pb, .010, 3)
    for a, b in ((-84, 58), (84, 58), (-86, -12), (86, -12), (0, -80)): q.vis(F(a, b, -.0002), N, .0021, 'noir')
    q.dtour('alu_noir', F(0, 15, -.0003), N, [(0, .0245), (.0012, .0245), (.0012, .0225), (.0004, .0222), (.0004, 0)], 48, .0004)
    e_ = pastille(p, 'alu_noir', F(0, 15, .0005), R, U, .029, .033, 8.); e_.part = 'logo_moyeu'; signe(e_, 'blanc', 'cherrier', F(0, 15, .0005), R, U, .031)
    for m, a, b, k, _ in BOUTONS:                                                            # pictogramme encadre a cote de chaque bouton, vers le centre
        s = 1 if a < 0 else -1; g = {(0, -29): (0, -43.5), (-25, -69): (-10, -69), (25, -69): (10, -69)}.get((a, b), (a + s*15.0, b)); o_ = F(*g, .0004); e_ = pastille(p, 'plaque', o_, R, U, .0132, .0122, 9.); signe(e_, 'lavande', 'cadre', o_, R, U, .0120); signe(e_, 'blanc', k, o_, R, U, .00185 if k == 'LAUNCH' else .0088)
    for a, _, k, _ in MOLETTES: o_ = F(a, 30, .0004); signe(pastille(p, 'plaque', o_, R, U, .0125, .0050, 9.), 'blanc', k, o_, R, U, .0036)
    # boutons : collerette noire et capuchon bombe
    for m, a, b, _, _ in BOUTONS:
        t_ = p.tour('collerette', F(a, b, -.0005), N, [(0, .0080), (.0030, .0077), (.0036, .0064)], 16, 48, .0008, dens=2.2)
        t_ = p.tour('b_' + m, F(a, b, .0027), N, [(0, .0063), (.0040, .0061), (.0054, .0041), (.0058, 0)], 16, 48, .0014, dens=2.2)
    # deux molettes crantees sans repere : elles tournent sans fin, la position se lit a l'ecran
    for a, b, _, _ in MOLETTES:
        t_ = p.tour('collerette', F(a, b, -.0005), N, [(0, .0112), (.0024, .0110), (.0028, .0098), (.0130, .0093), (.0144, .0080), (.0138, 0)], 20, 60, .0008, dens=2.2)
        for k in np.arange(26)/26*2*np.pi: d = R*np.cos(k) + U*np.sin(k); t_.dboite('collerette', F(a, b, .0076) + d*.0096, (.0010, .0011, .0088), d, np.cross(N, d), .0003)
        t_.dtour('usine', F(a, b, .0134), N, [(0, .0070), (.0010, .0070), (.0010, .0058), (0, .0058)], 48, .0002)
    # dos : entretoise, moyeu rapide a bague doree (vue de cote sur skoda_sieges.jpg)
    p.tour('alu_noir', W(0, 0, .034), N, [(0, .036), (.024, .036)], 16, 48, .002, dens=.8).ecrou(W(.027, 0, .034), COL, .003)
    q = p.tour('alu', W(0, 0, .002), N, [(0, .024), (.006, .026), (.0061, .030), (.032, .030), (.032, .036)], 16, 48, .0012, dens=1.0)
    q = p.tour('dore', W(0, 0, -.018), N, [(0, .024), (0, .0315), (.020, .0315), (.024, .028), (.024, .024)], 18, 72, .0012, dens=1.1)
    for k in np.arange(36)/36*2*np.pi: q.dboite('dore', W(np.cos(k)*.0315, np.sin(k)*.0315, -.008), (.0016, .0022, .015), R*np.cos(k) + U*np.sin(k), np.cross(N, R*np.cos(k) + U*np.sin(k)), .0005)
    # prise et cable spirale : les spires sont cuites, la forme reste un simple tube
    q = p.tour('noir', W(.030, -.030, .058), COL, [(0, .0095), (.022, .0095), (.022, .0075), (.030, .0065), (.030, 0)], 10, 32, .001, dens=1.0)
    return p

def colonne():
    p = Piece('colonne', .8); q = p.tour('alu', W(0, 0, -.019), COL, [(0, .0235), (.022, .0235), (.022, .0215), (.150, .0215)], 14, 40, .001, dens=1.0)
    q.dtour('noir', W(0, 0, -.050), COL, [(0, .0220), (0, .0235), (.030, .0235), (.030, .0220)], 40, .0008)
    q = p.boite('usine', W(0, .004, -.115), (.070, .062, .040), .003, R, U, bl=.004, dens=.9); [q.vis(W(a, b, -.095), N, .0035) for a in (-.027, .027) for b in (-.020, .028)]          # palier de colonne
    for s in (-1, 1): q = p.prisme('usine', W(s*.030, .025, -.135), N, U, [(0, 0), (.040, 0), (.034, .055), (-.020, .075), (-.050, .075), (-.030, .020)], .005, .001, moins='', dens=.7); q.vis(W(s*.030, .050, -.128), R*s, .003)
    # arbre bas et ses deux croisillons, jusqu'au tablier
    a, b = W(0, 0, -.165), A(.335, -.835, .440); d = unit(b - a)
    p.tube('inox', [a + d*.030, b - d*.020], .0110, 8, lisse=False, dens=.6)
    for o, e in ((a, d), (b, -d)): q = p.tour('usine', o - e*.012, e, [(0, 0), (0, .0175), (.046, .0175), (.050, .012)], 10, 32, .001, dens=.6); q.dtour('noir', o + e*.012 - q.u*.0190, q.u, [(0, 0), (0, .006), (.038, .006), (.038, 0)], 16, .0005)
    # cable spirale, du volant au palier
    q = p.tube('noir', [W(.030, -.030, .028), W(.050, -.050, .012), W(.056, -.060, -.030), W(.046, -.045, -.075), W(.030, -.022, -.098)], .0068, 7, dens=1.3); C, Q = q.axe, q.ray; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    s = np.linspace(.03, .97, 900); K = np.stack([np.interp(s*L[-1], L, C[:, i]) for i in range(3)], 1); T = np.gradient(K, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u0 = np.cross(T, R); u0 /= np.linalg.norm(u0, axis=1)[:, None]; v0 = np.cross(T, u0); h = s*2*np.pi*26
    q.H = []; q.dtube('gomme', K + .0052*(np.cos(h)[:, None]*u0 + np.sin(h)[:, None]*v0), .0021, 8, lisse=False); q.dtube('noir', C, .0040, 12, lisse=False)
    return p
