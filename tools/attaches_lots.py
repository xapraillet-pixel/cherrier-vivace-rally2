# L'autre cote des attaches rapides (le pilote d'essai, 29/12/2026 : elles ne tenaient a rien) : goupille reglable sur sa patte, cote caisse, et manchon sous le capot et sur la doublure du hayon. Budget : 600 triangles.
#   python Outils/attaches_lots.py <vivace assemble>        jamais sur Mod/. Matiere : planche du reservoir (reservoir.py), pastilles acier, noir et caoutchouc.
import os, sys, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
MAT = 'cherrier_rally2_fuel_cell'; S = 2048; PA = {'inox': (1560, 1430, 220, 120), 'noir': (1800, 1430, 220, 120), 'caout': (1420, 1920, 150, 100), 'sangle': (20, 1890, 700, 60), 'rouge': (1240, 1290, 300, 180)}
uni = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-12)
class Piece:
    def __init__(s): s.P, s.N, s.U = [], [], []
    def quad(s, p, m, n, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        x, y, w, h = PA[m]; p = np.array(p, float); n = np.broadcast_to(np.asarray(n, float), (4, 3)); u = np.array([((x + 6 + a*(w - 12))/S, 1 - (y + 6 + b*(h - 12))/S) for a, b in uv])
        for k in ((0, 1, 2), (0, 2, 3)):
            k = list(k); f = np.cross(p[k[1]] - p[k[0]], p[k[2]] - p[k[0]])
            if np.linalg.norm(f) < 1e-10: continue
            if f @ n[k].sum(0) < 0: k = k[::-1]
            s.P.append(p[k]); s.N.append(n[k]); s.U.append(u[k])
    def tour(s, o, axe, L, n, bout):                                                      # L : (hauteur, rayon, matiere)
        a = uni(axe); e = uni(np.cross(a, (1, 0, 0) if abs(a[0]) < .8 else (0, 1, 0))); g = np.cross(a, e); o = np.array(o, float); t = np.arange(n + 1)*2*np.pi/n; c = np.cos(t)[:, None]*e + np.sin(t)[:, None]*g
        for (ha, ra, m), (hb, rb, _) in zip(L, L[1:]):
            k = uni((hb - ha, ra - rb)); q = c*k[0] + a*k[1]
            for i in range(n): s.quad([o + a*ha + c[i]*ra, o + a*ha + c[i+1]*ra, o + a*hb + c[i+1]*rb, o + a*hb + c[i]*rb], m, [q[i], q[i+1], q[i+1], q[i]], ((i/n, 0), ((i+1)/n, 0), ((i+1)/n, 1), (i/n, 1)))
        h, r = L[-1][:2]; x = o + a*h
        for i in range(0, n, 2): s.quad([x, x + c[i]*r, x + c[i+1]*r, x + c[i+2]*r], bout, a, ((.5, .5), (.2, .2), (.5, .2), (.8, .2)))
    def plaque(s, A, B, C, D, ep, m):                                                     # tole de quatre coins, epaisseur ep vers l'arriere de sa normale
        A, B, C, D = [np.array(q, float) for q in (A, B, C, D)]; n = uni(np.cross(B - A, D - A)); s.quad([A, B, C, D], m, n); q = [v - n*ep for v in (A, B, C, D)]; s.quad(q, m, -n)
        for a, b, c, d in ((A, B, q[1], q[0]), (B, C, q[2], q[1]), (C, D, q[3], q[2]), (D, A, q[0], q[3])): s.quad([a, b, c, d], m, uni(np.cross(b - a, c - a))*np.sign(np.cross(b - a, c - a) @ ((a + b)/2 - (A + C)/2) or 1), ((0, 0), (1, 0), (1, .1), (0, .1)))
    def fin(s): return [np.array(s.P), np.array(s.N), np.array(s.U), np.array(s.U)]
def goupille(p, o, n, L):                                                                 # contre-ecrou, butee caoutchouc, tige, tete percee d'une goupille transversale
    p.tour(o, n, [(0, .0095, 'inox'), (.0065, .0095, 'inox'), (.0066, .0125, 'caout'), (.017, .0050, 'inox'), (L, .0040, 'inox')], 6, 'inox')
def modeles():
    ca, ha, mc, mh = Piece(), Piece(), Piece(), Piece()
    for s in (1, -1):
        n = uni((s*.093, -.296, .951)); T = np.array((s*.4435, -1.857, .8325)); L = .052; b = T - n*L; x = s*.4435; w = .020      # capot : patte vissee sur la traverse, qui revient sous l'attache
        ca.plaque((x - w, -1.945, .7655), (x + w, -1.945, .7655), (x + w, -1.905, .7755), (x - w, -1.905, .7755), .003, 'sangle'); r = uni(np.cross((1, 0, 0), n)); r = r if r[1] > 0 else -r; f = b + r*.017
        ca.plaque((x - w, -1.905, .7755), (x + w, -1.905, .7755), (x + w*.8, f[1], f[2]), (x - w*.8, f[1], f[2]), .003, 'sangle'); goupille(ca, b, n, L)
        for d in (-.011, .011): ca.tour((x + d, -1.930, .7690), (0, -.24, .97), [(0, .0058, 'inox'), (.0048, .0058, 'inox')], 6, 'noir')
        mc.tour(T - n*.0125, -n, [(-.004, .0175, 'caout'), (.0035, .0165, 'caout'), (.0036, .0105, 'noir')], 8, 'noir')
        x = s*.4555; z = .762; ha.plaque((x + .024, 1.9095, .690), (x - .024, 1.9095, .690), (x - .017, 1.9095, .782), (x + .017, 1.9095, .782), .0035, 'sangle'); goupille(ha, (x, 1.9095, z), (0, 1, 0), .078)
        for d in (-.013, .013): ha.tour((x + d, 1.9095, .704), (0, 1, 0), [(0, .0058, 'inox'), (.0048, .0058, 'inox')], 6, 'noir')
        mh.tour((x, 1.9215, z), (0, -1, 0), [(-.003, .0180, 'caout'), (.0030, .0168, 'caout'), (.0031, .0108, 'noir')], 8, 'noir')
    return {'cherrier_rally2_hood_pins': ca, 'cherrier_rally2_tailgate_pins': ha, 'cherrier_rally2_hood_sleeves': mc, 'cherrier_rally2_tailgate_sleeves': mh}
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import ext_export as X, contextlib, io
    M = {k: {MAT: p.fin()} for k, p in modeles().items()}; n = sum(len(m[MAT][0]) for m in M.values()); print('attaches, cote caisse : %d triangles / 600' % n); assert n <= 600
    with contextlib.redirect_stdout(io.StringIO()): X.dae(M, V + '/cherrier_rally2_latch_pins.dae')
    nb = 0
    for q in sorted(glob.glob(V + '/vivace_rally2_*.jbeam')):
        t = open(q, encoding='utf8').read()
        if 'hood_latch_plates"' not in t and 'tailgate_latches"' not in t: continue
        D = jb.parse(t)
        for p in D.values():
            F = p.get('flexbodies') or []; noms = {r[0] for r in F if isinstance(r, list)}
            for cle, av, ap, g in (('cherrier_rally2_hood_latch_plates', 'cherrier_rally2_hood_sleeves', 'cherrier_rally2_hood_pins', 'vivace_hood'), ('cherrier_rally2_tailgate_latches', 'cherrier_rally2_tailgate_sleeves', 'cherrier_rally2_tailgate_pins', 'vivace_tailgate')):
                if cle in noms and av not in noms: i = next(i for i, r in enumerate(F) if isinstance(r, list) and r[0] == cle); F[i+1:i+1] = [[av, [g]], [ap, ['vivace_body']]]; nb += 1
        ecrire(q, D)
    print('goupilles et manchons montes dans', nb, 'pieces')
if __name__ == '__main__': poser(sys.argv[1])
