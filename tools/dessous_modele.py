# Dessous Rally2 : protections moteur, plancher, pont arriere, reservoir, bras et moyeux. Repere : x+ = gauche, y- = avant, z = haut (m).   python Outils/dessous_modele.py
# D'apres skoda_rs_kit_terre_*, skoda_protection_arriere_*, skoda_dessous_rs_rally2, skoda_kit_terre_protections_bras ; fentes du tunnel d'apres hyundai_protection_transmission.
import os, sys, json, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); from dash_outils import *
D3 = os.path.join(I_, '..', '3D'); TMP = 'D:/rallye2_tmp_dessous/'
MAT = {'alu': ((.50, .51, .52), .85, .40, 'brosse'), 'composite': ((.020, .021, .023), 0, .52, 'tisse'), 'aramide': ((.62, .40, .045), 0, .48, 'tisse'), 'noir': ((.008, .008, .009), 0, .7, None), 'inox': ((.42, .42, .43), .9, .34, None), 'caoutchouc': ((.016, .016, .017), 0, .8, None)}
BAS = -Z
# ---------------------------------------------------------------- une tole = des lignes en travers : (y, demi-largeur, z du dessous)
class Tole:
    def __init__(s, L): s.L = np.array(L, float)
    def w(s, y): return np.interp(y, s.L[:, 0], s.L[:, 1])
    def z(s, y): return np.interp(y, s.L[:, 0], s.L[:, 2])
    def p(s, x, y, dz=0): return A(x, y, s.z(y) - dz)
    def nappe(s, p, m, ya, yb, a, b, cols, dens=None, dz=0, sous=6, pas=None):            # a, b : bords en fraction de la demi-largeur, ou fonction de y
        fa, fb = [(lambda y, k=k: k*s.w(y)) if not callable(k) else k for k in (a, b)]; Y0 = [ya] + [y for y in s.L[:, 0] if ya + .004 < y < yb - .004] + [yb]; ys = []; li = [0]
        for u, v in zip(Y0[:-1], Y0[1:]):
            n = max(1, int(round((v - u)/pas))) if pas else 1
            for i in range(n): ys += list(np.linspace(u + (v - u)*i/n, u + (v - u)*(i + 1)/n, sous + 1)[:-1]); li.append(len(ys))
        ys.append(yb); nx = cols*sous; G = np.array([[(fa(y) + (fb(y) - fa(y))*j/nx, y, s.z(y) - dz) for j in range(nx + 1)] for y in ys]); q = p.nappe(m, G, li, list(range(0, nx + 1, sous)), False, dens=dens, vers=BAS); q.G, q.li, q.lj = G, li, list(range(0, nx + 1, sous)); return q
def bord(p, m, C, h, vers, dedans=(0, 0, 0), dens=.7):                                     # chant ou rebord releve le long d'une ligne
    C = np.asarray(C, float); h = np.broadcast_to(np.asarray(h, float), len(C))[:, None]; G = np.stack([C, C + A(*dedans)*.6 + Z*h*.5, C + A(*dedans) + Z*h], 1); return p.nappe(m, G, range(len(C)), [0, 2], False, dens=dens, vers=vers)
def lisse_bord(q, j): return q.G[q.li, j]
# ---------------------------------------------------------------- details, seulement dans la version detaillee (relief et couleur)
def bol(q, o, r=.017, d=BAS, m='alu'):                                                    # boulon noye dans sa coupelle soudee, comme sur la Skoda
    q.dtour(m, np.asarray(o) - d*.0012, d, [(0, r*1.55), (.0022, r*1.45), (.0042, r*1.12), (.0040, r*.92), (.0014, r*.72)], 40, .0004); q.dtour('noir', np.asarray(o) + d*.0004, d, [(0, r*.72), (.0003, r*.72), (.0003, 0)], 24, 0); q.dtour('inox', np.asarray(o) + d*.0004, d, [(0, r*.44), (.0022, r*.42), (.0022, r*.22), (.0008, r*.20), (.0008, 0)], 6, 0)
def rivet(q, o, d=BAS, r=.0042): q.dtour('inox', np.asarray(o) - d*.0004, d, [(0, r), (.0008, r*.95), (.0015, r*.6), (.0017, 0)], 14, 0)
def ligne(q, T, a, b, n, dz=0, f=rivet, **k):
    for t in np.linspace(0, 1, n): x, y = np.add(a, np.multiply(np.subtract(b, a), t)); f(q, T.p(x, y, dz), **k)
def fente(q, T, c, l, w, dz=0, ang=0):                                                    # trou oblong : fond noir et arete chanfreinee
    a = np.linspace(0, 2*np.pi, 41)[:-1]; e = np.stack((np.sign(np.cos(a))*(l - w)/2 + np.cos(a)*w/2, np.sin(a)*w/2), 1); R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); G = []
    for k, h in ((1.0 + .003/w, .0002), (1.0 + .001/w, .0010), (1., .0010), (.97, .0004)): v = e*[1, 1]*k @ R.T; G.append([T.p(c[0] + x, c[1] + y, dz + h) for x, y in v])
    G = np.array(G); q.dnappe('alu' if q.mats[0] == 'alu' else q.mats[0], G[::-1] if sens(G) else G); v = e*.99 @ R.T; P = np.array([T.p(c[0] + x, c[1] + y, dz + .0006) for x, y in v]); q.det('noir', np.vstack((P, P.mean(0))), [((j + 1) % 40, j, 40) for j in range(40)])
def sens(G): n = np.cross(G[0, 1] - G[0, 0], G[1, 0] - G[0, 0]); return n[2] > 0
def marche(q, T, xa, xb, y, dz=0, e=.003, vers=1, m='alu'):                               # recouvrement de deux toles : petit ressaut
    x = np.linspace(xa, xb, 60); G = np.array([[T.p(a, y + vers*k, dz + h) for a in x] for k, h in ((.0, .0001), (.0004, e*.8), (.0016, e), (.012, e), (.016, .0001))]); q.dnappe(m, G if not sens(G) else G[::-1], ferme=False)
def poche(q, T, P, dz=0, m='alu'):                                                        # evidement usine : contour en relief, comme les triangles de la RS
    P = arrondi(np.array(P, float), .016, 6); c = P.mean(0); G = []
    for k, h in ((1.0, .0002), (.985, .0016), (.95, .0016), (.93, .0002)): G.append([T.p(*(c + (v - c)*k), dz + h) for v in P])
    G = np.array(G); q.dnappe(m, G if not sens(G) else G[::-1])
def baguette(q, T, x, ya, yb, w=.022, dz=0, m='alu'):                                       # bande de frottement rivetee
    y = np.linspace(ya, yb, 60); G = np.array([[T.p(x + a, b, dz + h) for b in y] for a, h in ((-w/2, 0), (-w/2 + .0006, .0022), (w/2 - .0006, .0022), (w/2, 0))]); q.dnappe(m, G if not sens(G) else G[::-1], ferme=False); [rivet(q, T.p(x, b, dz + .0022)) for b in np.linspace(ya + .02, yb - .02, max(3, int((yb - ya)/.11)))]
# ---------------------------------------------------------------- G1 avant : levre composite puis alu epais, releve sur les cotes
AV = Tole([(-1.925, .430, .191), (-1.90, .490, .176), (-1.88, .536, .173), (-1.80, .552, .167), (-1.70, .419, .158), (-1.62, .374, .149), (-1.50, .346, .142), (-1.30, .346, .142), (-1.18, .347, .145), (-1.09, .353, .157), (-1.0, .404, .172), (-.925, .404, .177)])
def guard_front():
    p = Piece('guard_front', 1.); L = AV.nappe(p, 'composite', -1.925, -1.735, -1, 1, 6, .9); q = AV.nappe(p, 'alu', -1.755, -.925, -1, 1, 6, 1., .003, pas=.12)
    for k, m in ((L, 'composite'), (q, 'alu')):
        for j, s in ((0, -1), (-1, 1)): e = lisse_bord(k, j); bord(p, m, e, np.where(e[:, 1] > -1.03, .005, .016), (s, 0, 0), (s*.003, 0, 0))
    bord(p, 'alu', q.G[0, q.lj], .0032, (0, -1, 0)); bord(p, 'composite', L.G[0, L.lj], .009, (0, -1, 0), (0, -.002, 0)); bord(p, 'alu', q.G[-1, q.lj], .005, (0, 1, 0))
    for s in (1, -1):
        fente(L, AV, (s*.235, -1.835), .150, .026); fente(L, AV, (s*.085, -1.835), .050, .014); ligne(L, AV, (s*.03, -1.775), (s*.42, -1.775), 6); ligne(L, AV, (s*.05, -1.915), (s*.38, -1.915), 4, f=bol, r=.008)
        for x, y in ((.255, -1.665), (.262, -1.235), (.120, -1.665), (.300, -.985)): bol(q, AV.p(s*x, y, .003))
        ligne(q, AV, (s*.03, -1.735), (s*.405, -1.735), 6, .003); poche(q, AV, [(s*.05, -1.615), (s*.225, -1.615), (s*.225, -1.45)], .003); poche(q, AV, [(s*.05, -1.285), (s*.225, -1.285), (s*.225, -1.45)], .003); poche(q, AV, [(s*.262, -1.60), (s*.318, -1.56), (s*.318, -1.31), (s*.262, -1.30)], .003)
        ligne(q, AV, (s*.03, -1.125), (s*.32, -1.125), 6, .006); fente(q, AV, (s*.135, -1.045), .110, .018, .003); fente(q, AV, (s*.305, -1.06), .030, .030, .003)
    marche(q, AV, -.345, .345, -1.145, .003); fente(q, AV, (0, -1.665), .055, .055, .003); return p
# ---------------------------------------------------------------- G1 centrale et G2 bas de caisse : tunnel alu, panneaux composites, retour sous les bas de caisse
SOL = Tole([(-.99, .469, .194), (-.90, .519, .185), (-.70, .736, .185), (-.62, .763, .185), (.60, .763, .185), (.90, .430, .185)])
def guard_floor():
    p = Piece('guard_floor', .85); t = SOL.nappe(p, 'alu', -.99, .985, lambda y: -.20, lambda y: .20, 2, .95, .003, pas=.24)
    for s in (1, -1):
        q = SOL.nappe(p, 'composite', -.99, .90, (lambda y: .185) if s > 0 else (lambda y: -SOL.w(y)), (lambda y: SOL.w(y)) if s > 0 else (lambda y: -.185), 2, .72, pas=.24)
        e = lisse_bord(q, -1 if s > 0 else 0); w = bord(p, 'composite', e, .020, (s, 0, -.5), (s*.030, 0, 0), .6)                          # protection de bas de caisse : pan incline
        for x in (.330, .600): baguette(q, SOL, s*x, -.60, .52)
        for y in (-.62, .02, .60): marche(q, SOL, *sorted((s*.21, s*(.73 if y < .5 else .72))), y, e=.0022, m='composite'); ligne(q, SOL, (s*.24, y + .008), (s*.72, y + .008), 7, .0022)
        ligne(q, SOL, (s*.742, -.56), (s*.742, .56), 12); ligne(q, SOL, (s*.50, -.865), (s*.715, -.67), 4); ligne(q, SOL, (s*.735, .60), (s*.44, .865), 5); ligne(t, SOL, (s*.186, -.95), (s*.186, .96), 19, .003)
        for y in (-.45, .22, .78): bol(t, SOL.p(s*.150, y, .003), .013)
    for y in np.arange(-.36, .16, .040): fente(t, SOL, (0, y), .200, .012, .003)
    for y in (-.70, .45): marche(t, SOL, -.199, .199, y, .003); ligne(t, SOL, (-.16, y + .008), (.16, y + .008), 6, .006)
    for x in (.0,): fente(t, SOL, (x, .60), .16, .030, .003); fente(t, SOL, (x, .70), .16, .030, .003)
    bord(p, 'alu', t.G[-1, t.lj], .005, (0, 1, 0)); return p
# ---------------------------------------------------------------- G1 arriere : langue, carre central, trapeze large, comme la piece d'usine
ARR = Tole([(1.00, .160, .186), (1.095, .165, .185), (1.105, .255, .183), (1.165, .322, .151), (1.50, .322, .150), (1.525, .330, .151), (1.66, .440, .161)])
def guard_rear():
    p = Piece('guard_rear', 1.); q = ARR.nappe(p, 'alu', 1.00, 1.66, -1, 1, 4, 1., pas=.12)
    for j, s in ((0, -1), (-1, 1)): e = lisse_bord(q, j); bord(p, 'alu', e, np.where(e[:, 1] > 1.6, .010, .005), (s, 0, 0), (s*.002, 0, 0))
    bord(p, 'alu', q.G[-1, q.lj], .010, (0, 1, 0), (0, .002, 0)); bord(p, 'alu', q.G[0, q.lj], .005, (0, -1, 0))
    for s in (1, -1):
        for x, y in ((.205, 1.215), (.165, 1.445)): bol(q, ARR.p(s*x, y))
        fente(q, ARR, (s*.118, 1.060), .034, .034); fente(q, ARR, (s*.078, 1.060), .016, .016); ligne(q, ARR, (s*.295, 1.19), (s*.295, 1.47), 7); ligne(q, ARR, (s*.02, 1.513), (s*.30, 1.513), 6, .003); poche(q, ARR, [(s*.225, 1.265), (s*.275, 1.265), (s*.275, 1.44), (s*.195, 1.44)]); ligne(q, ARR, (s*.345, 1.56), (s*.412, 1.645), 4)
    poche(q, ARR, [(-.165, 1.235), (.165, 1.235), (.112, 1.425), (-.112, 1.425)]); marche(q, ARR, -.32, .32, 1.505); return p
# ---------------------------------------------------------------- G2 reservoir : coque composite en selle au-dessus du tunnel
def tank():
    p = Piece('tank', .5); R = [(.536, .250, .53), (.562, .214, .545), (.755, .214, .535), (.80, .214, .468), (.90, .214, .420), (.985, .214, .400), (1.024, .246, .388), (1.029, .385, .386)]
    for s in (1, -1):
        d = lambda y: .075*np.clip((y - .90)/.10, 0, 1) if s > 0 else 0; G = [[(s*x, y, z) for x, z in ((.132 + d(y), .345), (.158 + d(y), .262), (.200 + d(y), zb), (xe - .034, zb), (xe, max(zb, .246)), (xe, .386))] for y, zb, xe in R]; G = np.array(G); F = []
        for i in range(len(G) - 1): F += [G[i]*(1 - t) + G[i+1]*t for t in np.linspace(0, 1, 7)[:-1]]
        F = np.array(F + [G[-1]]); H = np.concatenate([F[:, j:j+1]*(1 - t) + F[:, j+1:j+2]*t for j in range(5) for t in np.linspace(0, 1, 5)[:-1]] + [F[:, -1:]], 1)
        q = p.nappe('composite', H, range(0, len(F), 6), range(0, 21, 4), False, vers=(s*.3, 0, -1))
        for y in (.66, .90):
            xe = np.interp(y, [r[0] for r in R], [r[2] for r in R]); x = np.linspace(.205 + .02, xe - .036, 40); g = np.array([[(s*a, y + k, .214 - h) for a in x] for k, h in ((-.014, 0), (-.0134, .0018), (.0134, .0018), (.014, 0))]); q.dnappe('alu', g if not sens(g) else g[::-1], ferme=False)
    G = np.array([[(x, y, .347) for x in np.linspace(-.134, .134, 9)] for y in np.linspace(.565, .93, 9)]); p.nappe('composite', G, [0, 8], [0, 8], False, vers=BAS); return p
# ---------------------------------------------------------------- G3 : coques de bras noires (kit terre RS) et coques de moyeu en aramide
def _bras(nom, s, a, b, av):                                                              # a, b : axes des deux branches (x, y) ; z = dessous du bras
    p = Piece(nom, .9); W = .0275
    for k, P in enumerate((a, b)):
        P = np.array(P); T = np.gradient(P[:, :2], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack((-T[:, 1], T[:, 0]), 1); G = []
        for (x, y, z), n in zip(P, N): G.append([(s*(x + n[0]*u), y + n[1]*u, z + h) for u, h in ((-W, .012), (-W*.93, .003), (-W*.72, -.001), (0, -.003), (W*.72, -.001), (W*.93, .003), (W, .012))])
        G = np.array(G); F = np.concatenate([G[i:i+1]*(1 - t) + G[i+1:i+2]*t for i in range(len(G) - 1) for t in np.linspace(0, 1, 7)[:-1]] + [G[-1:]]); q = p.nappe('composite', F, range(0, len(F), 6), [0, 2, 4, 6], False, vers=BAS)
        for i in (0, len(P) - 2): x, y, z = P[i]*.75 + P[i+1]*.25; [q.dtour('inox', (s*x, y, z - .0010), BAS, [(0, .007), (.0012, .0065), (.0012, .003), (.0002, .003), (.0002, 0)], 20, 0)]
    return p
def arm_FL(s=1, n='arm_FL'): return _bras(n, s, [(.405, -1.499, .167), (.50, -1.468, .170), (.60, -1.432, .171), (.715, -1.388, .166)], [(.405, -1.231, .167), (.50, -1.260, .170), (.60, -1.294, .171), (.690, -1.330, .167)], 1)
def arm_FR(): return arm_FL(-1, 'arm_FR')
def arm_RL(s=1, n='arm_RL'): return _bras(n, s, [(.405, 1.209, .165), (.50, 1.238, .168), (.60, 1.270, .168), (.715, 1.310, .162)], [(.405, 1.471, .165), (.50, 1.440, .168), (.60, 1.407, .168), (.690, 1.373, .163)], 0)
def arm_RR(): return arm_RL(-1, 'arm_RR')
def hub_FL(s=1, n='hub_FL'):                                                              # croissant cote interieur du disque : ouvert vers la biellette, echancre au-dessus de la rotule
    p = Piece(n, 1.1); t = np.radians(np.linspace(-40, -205, 97)); re = .155 - .069*np.exp(-((np.degrees(t) + 97)/38)**4); G = []
    for a, r in zip(t, re):
        c, d = np.cos(a), np.sin(a); G.append([(s*x, -1.342 + c*q, .320 + d*q) for q, x in ((.060, .754), (.066, .763), (.5*(.066 + r), .7655), (r - .010, .766), (r, .770), (r + .003, .782))])
    G = np.array(G); q = p.nappe('aramide', G, range(0, 97, 6), [0, 1, 4], False, vers=(-s, 0, 0))
    for i in (8, 88): q.dtour('inox', G[i, 2] - A(s*.0004, 0, 0), (-s, 0, 0), [(0, .008), (.0015, .0075), (.0015, .0035), (.0004, .0035), (.0004, 0)], 20, 0)
    return p
def hub_FR(): return hub_FL(-1, 'hub_FR')
PIECES = (guard_front, guard_floor, guard_rear, tank, arm_FL, arm_FR, arm_RL, arm_RR, hub_FL, hub_FR)
def tout(): return [f().finir() for f in PIECES]
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True); B = json.load(open(os.path.join(D3, 'dessous_budget.json'), encoding='utf8')); tot = 0; L = tout(); N = {}
    for p in L:
        T = np.concatenate([q.t[0] for q in p.L]); n = len(T); tot += n; b = B[p.nom]; nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); print('%-12s %4d / %4d  %-7s vers le bas %3.0f %%   detaille %d' % (p.nom, n, b, 'ok' if n <= b else 'DEPASSE', 100*np.abs(nz[nz[:, 2] < 0, 2]).sum()/max(np.abs(nz[:, 2]).sum(), 1e-9), sum(len(F) for q in p.L for _, _, F in q.H))); N[p.nom] = T
    print('total', tot, '/', sum(v for k, v in B.items() if k != '_'))
    import dessous_carte as K, arceau_controle as C
    S = K.scene(('vivace_skidplate', 'vivace_underbody_cover', 'vivace_fueltank')); lo = lambda T: C.points(T*[1, .3, 1], .0) if 0 else T
    def nuage(T, pas):                                                                    # comme arceau_controle.points, sans couper l'avant
        l = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1); n_ = np.clip(np.ceil(l/pas).astype(int), 1, 150); o = []
        for n in np.unique(n_): t = T[n_ == n]; i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = i + j <= n; a, b = i[k]/n, j[k]/n; o.append((t[:, None, 0]*(1 - a - b)[None, :, None] + t[:, None, 1]*a[None, :, None] + t[:, None, 2]*b[None, :, None]).reshape(-1, 3))
        return np.concatenate(o)
    from arceau_portes import Grille
    S = {k: v for k, v in S.items() if v[..., 2].min() < .5}; Q = {k: Grille(nuage(v, .004)) for k, v in S.items()}
    for n, T in N.items():
        P = nuage(T, .005)
        for k, g in list(Q.items()) + [(m, Grille(nuage(U, .004))) for m, U in N.items() if m != n]:
            e, w = g.proche(P)
            if w is not None and e < .006: print('  %-12s %-28s %5.1f mm  %s' % (n, k, e*1000, w.round(3)))
    np.savez_compressed(TMP + 'leger.npz', **{'%s|p' % k: v.reshape(-1, 3) for k, v in N.items()})
