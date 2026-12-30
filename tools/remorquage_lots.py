# Anneaux de remorquage avant et arriere (le pilote d'essai, 30/12/2026 : « les points d'attache pour les tow, il n'y a toujours rien, ils sont vides » : la fleche TOW ne montrait rien). Pose apres porte_tranche, jamais sur Mod/.
#   python Outils/remorquage_lots.py <vivace assemble>
# Modele : Toyota GR Yaris Rally2 (References/rally2_photos/toyota_01.jpg) : trou rond dans le pare-chocs, oeillet d'acier rouge derriere, tenu a la CAISSE : il reste quand le pare-chocs part. Meme marque devant et derriere. Couleur : FIA annexe J, rouge, jaune ou orange.
# Accroche du jeu (« tow_hook ») : bb1l devant (voiture du jeu, gardee), cr2tow derriere (a nous, la voiture du jeu n'en a pas). Cotes de l'oeillet supposees : anneau 64 mm dehors, trou 68 mm, 15 mm de fil. Budget : 800 triangles les deux, fleche avant comprise.
import os, sys, re, glob, json, contextlib, io, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
PRE = 'cherrier_rally2_'; NOM = PRE + 'tow_'; R0, FIL, TROU, SORT = .0245, .0075, .034, .011; BUDGET = 800; uni = lambda v: np.asarray(v, float)/np.linalg.norm(v)
AV, AR = (.506, .402), (-.575, .297)                                                       # x, z des trous ; l'avant dans l'axe du crochet du jeu, l'arriere sous la fleche TOW
TOLES = {'F': ('bumper_F', 'bumper_F_ducted', 'lining_bumper_F', 'lining_bumper_F_ducted'), 'R': ('bumper_R', 'lining_bumper_R')}
class Piece:
    def __init__(s): s.P, s.N, s.U = [], [], []
    def nappe(s, g, c, dehors, ferme=True):                                                # g (i, j, 3) ; dehors(p) : direction que la face regarde
        import autocollants_lots as AU
        g = np.asarray(g, float); a, b = g.shape[:2]; F = [t for i in range(a - 1) for j in range(b if ferme else b - 1) for k in [(j + 1) % b] for t in (((i, j), (i, k), (i + 1, k)), ((i, j), (i + 1, k), (i + 1, j)))]; T = np.array([[g[q] for q in t] for t in F]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); k = L > 1e-10; T, n = T[k], n[k]/L[k, None]
        f = np.array([m @ dehors(t.mean(0)) < 0 for m, t in zip(n, T)]); T[f] = T[f][:, ::-1]; n[f] *= -1; V = {}
        for t, m in zip(T, n):
            for p in t: V.setdefault(tuple((p*2e4).round().astype(int)), []).append(m)
        s.N.append(np.array([[uni(sum(q for q in V[tuple((p*2e4).round().astype(int))] if q @ m > .7)) for p in t] for t, m in zip(T, n)])); s.P.append(T); s.U.append(np.tile(np.array(AU.COUL(c), float), (len(T), 3, 1)))
    def fin(s): return [np.concatenate(x) for x in (s.P, s.N, s.U, s.U)]
def peau(T, x, z, sg):                                                                     # y exterieur du pare-chocs
    A, B, C = T[:, 0][:, [0, 2]], T[:, 1][:, [0, 2]], T[:, 2][:, [0, 2]]; e, f = B - A, C - A; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; ok = abs(d) > 1e-12; d = np.where(ok, d, 1); p = np.array((x, z)) - A; u = (p[:, 0]*f[:, 1] - p[:, 1]*f[:, 0])/d; v = (e[:, 0]*p[:, 1] - e[:, 1]*p[:, 0])/d; m = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (T[:, 0, 1]*sg > 1.9)
    y = T[m, 0, 1] + u[m]*(T[m, 1, 1] - T[m, 0, 1]) + v[m]*(T[m, 2, 1] - T[m, 0, 1]); return sg*(y*sg).max()
def oeillet(yp, x, z, sg, pied):                                                           # anneau couche, queue, patte jusqu'a la caisse
    Q = Piece(); c = np.array((x, yp - sg*(R0 + FIL - SORT), z)); a = np.linspace(0, 2*np.pi, 15)[:-1]; b = np.linspace(0, 2*np.pi, 7)[:-1]
    g = [[c + (R0 + FIL*np.cos(t))*np.array((np.cos(s), np.sin(s), 0)) + np.array((0, 0, FIL*np.sin(t))) for t in b] for s in np.r_[a, a[0]]]; Q.nappe(g, 'rouge', lambda p: p - c - R0*uni((p - c)*[1, 1, 0]))
    y0, y1 = c[1] - sg*(R0 + .002), pied[0][1]; k = np.linspace(0, 2*np.pi, 9)[:-1]; ro = lambda y, r: [np.array((x + r*np.cos(t), y, z + r*np.sin(t))) for t in k]
    Q.nappe([ro(y0, .0085), ro(y0 - sg*.010, .0110), ro(y1, .0110)], 'rouge', lambda p: (p - [x, p[1], z]))
    p, q = np.array(pied[0], float), np.array(pied[1], float); t = uni(q - p); w = uni(np.cross(t, (0, 1., 0))); L = [[m + w*i + np.array((0, 1, 0))*j for i, j in ((-.024, -.003), (.024, -.003), (.024, .003), (-.024, .003))] for m in (p - t*.024, q + t*.024)]; ce = (p + q)/2; Q.nappe(L, 'gris', lambda m: m - ce - t*((m - ce) @ t)); [Q.nappe([[l[0], l[1]], [l[3], l[2]]], 'gris', lambda m, s=s: s*t, False) for l, s in ((L[0], -1), (L[1], 1))]
    return Q.fin()
def bague(T, x, z, sg):                                                                    # bord du trou et fourreau noir vers l'interieur : ils suivent le pare-chocs
    Q = Piece(); a = np.linspace(0, 2*np.pi, 17)[:-1]; C = lambda r, d: [np.array((x + r*np.cos(t), peau(T, x + min(r, TROU + .0055)*np.cos(t), z + min(r, TROU + .0055)*np.sin(t), sg) + sg*d, z + r*np.sin(t))) for t in a]
    Q.nappe([C(TROU + .0055, -.0006), C(TROU + .0045, .0018), C(TROU + .0005, .0018)], 'noir', lambda p: uni(p - [x, p[1], z])*.3 + [0, sg, 0]); Q.nappe([C(TROU + .0005, .0018), C(TROU - .0012, -.004), C(TROU - .0012, -.060)], 'noir', lambda p: np.array([x, p[1], z]) - p); Q.nappe([C(TROU - .0012, -.060), [np.array((x, peau(T, x, z, sg) - sg*.060, z))]*16], 'noir', lambda p: np.array((0, sg, 0)))          # godet ferme : sans fond, on voyait le ciel au travers
    return Q.fin()
def perce(V, T_, x, z, sg):                                                                # vrai trou dans la tole, sa doublure et son envers
    import voir_jeu as G, ext_export as X, ext_pieces as E; a = np.linspace(0, 2*np.pi, 17)[:-1]; poly = np.c_[x + TROU*np.cos(a), z + TROU*np.sin(a)]; fait = []
    for f in glob.glob(V + '/*.dae'):
        t = open(f, encoding='utf8').read(); L = [PRE + n for n in T_ if '<geometry id="%s-mesh"' % (PRE + n) in t]
        if not L: continue
        G.Dae.memo.pop(f, None); d = G.Dae(f)
        for n in L:
            assert np.allclose(d.n[n][1], np.eye(4)), n; g = {}; k0 = k1 = 0
            for m, q in d.lit(n).items():
                A = np.concatenate(q, 2); k = (A[..., 1]*sg > 1.9).all(1); a0 = A[k]; B = E.decoupe(a0, poly, [0, 2]); vieux = {r.tobytes() for r in a0}; neuf = np.array([r.tobytes() not in vieux for r in B], bool); B2 = B[neuf]
                h = np.linalg.norm(np.cross(B2[:, 1, :3] - B2[:, 0, :3], B2[:, 2, :3] - B2[:, 0, :3]), axis=1)/np.maximum(np.linalg.norm(B2[..., :3] - np.roll(B2[..., :3], 1, 1), axis=2).max(1), 1e-9) if len(B2) else np.zeros(0); B = np.concatenate((A[~k], B[~neuf], B2[h > 2e-4])); k0 += len(A); k1 += len(B); g[m] = [B[..., :3], B[..., 3:6], B[..., 6:8], B[..., 8:10]]
            if k0 == k1: continue
            i = t.index('<geometry id="%s-mesh"' % n); j = t.index('</geometry>', i) + len('</geometry>'); t = t[:i] + X.geo(n, g)[0].rstrip('\n') + t[j:]; fait.append('%s %d -> %d' % (n[len(PRE):], k0, k1))
        open(f, 'w', encoding='utf8', newline='\n').write(t); G.Dae.memo.pop(f, None)
    print('  perce :', ', '.join(fait)); assert fait
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    if os.path.exists(V + '/' + PRE + 'tow.dae'): raise SystemExit('deja pose : repartir de la version assemblee')
    import voir_jeu as G, ext_export as X, autocollants_lots as AU; M = {}; mat = AU.N
    tole = lambda n: next(d for d in G.daes(V) if PRE + n in d.n).lit(PRE + n); F, R = tole('bumper_F_ducted'), tole('bumper_R'); TF, TR = (np.concatenate([q[0] for q in g.values()]) for g in (F, R)); yf, yr = peau(TF, *AV, -1), peau(TR, *AR, 1); print('  peau : avant %.3f, arriere %.3f' % (yf, yr))
    M[NOM + 'eye_F'] = {mat: oeillet(yf, *AV, -1, ((AV[0], -2.020, AV[1]), (.516, -2.012, .47)))}; M[NOM + 'eye_R'] = {mat: oeillet(yr, *AR, 1, ((AR[0], 1.900, AR[1]), (-.485, 1.892, .404)))}
    M[NOM + 'ring_F'] = {mat: bague(TF, *AV, -1)}; M[NOM + 'ring_R'] = {mat: bague(TR, *AR, 1)}
    v = F['vivace']; n = uni(v[1][(abs(v[0][..., 0] - AV[0]).max(1) < .08) & (abs(v[0][..., 2] - .48).max(1) < .08)].reshape(-1, 3).mean(0)); o = np.array((AV[0], peau(TF, AV[0], .490, -1), .490)); r = uni(np.array((0, 0, -1.)) - n*(n @ (0, 0, -1.))); hv = np.cross(n, r); w, h = .084, .048; f = AU.film(v[0], v[1], 'remorque', o, r, hv, n, w, h); q = M[NOM + 'ring_F'][mat]; M[NOM + 'ring_F'][mat] = [np.concatenate(z) for z in zip(q, f)]
    k = sum(len(q[0]) for g in M.values() for q in g.values()); print('  anneaux : %d triangles sur %d' % (k, BUDGET)); assert k <= BUDGET
    perce(V, TOLES['F'], *AV, -1); perce(V, TOLES['R'], *AR, 1)
    with contextlib.redirect_stdout(io.StringIO()): X.dae(M, V + '/' + PRE + 'tow.dae')
    nb = 0; nc = 0; pr = [round(AR[0], 3), round(yr - (R0 + FIL - SORT), 3), AR[1]]
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        D = jb.parse(open(q, encoding='utf8').read()); t = False
        for nom, p in D.items():
            if not isinstance(p, dict): continue
            if nom == 'vivace_stiffening_rally2':
                fl = p.setdefault('flexbodies', [['mesh', '[group]:', 'nonFlexMaterials']]); fl += [[NOM + 'eye_F', ['vivace_bumperbar_F']], [NOM + 'eye_R', ['cherrier_rally2_tow_R', 'vivace_body']]]
                p['nodes'] += [{'collision': False}, {'selfCollision': False}, {'group': 'cherrier_rally2_tow_R'}, {'nodeWeight': 1.5}, ['cr2tow', *pr, {'tag': 'tow_hook', 'couplerStrength': 101000}], {'group': ''}, {'collision': True}, {'selfCollision': True}]
                p['beams'] += [{'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}, {'breakGroup': '', 'deformGroup': ''}, {'beamDeform': 40000, 'beamStrength': 'FLT_MAX', 'beamDamp': 150}] + [['cr2tow', b, {'beamSpring': s}] for b, s in (('r2rr', 1500000), ('r4rr', 800000), ('r1rr', 800000), ('r2', 600000))]; nc += 1; t = True
            fb = p.get('flexbodies') or []
            for c in 'FR':
                h_ = [r for r in fb if isinstance(r, list) and r[0] in (PRE + 'bumper_F', PRE + 'bumper_F_ducted', PRE + 'bumper_R') and '_' + c in r[0]]
                if h_: fb.append([NOM + 'ring_' + c, h_[0][1]]); nb += 1; t = True
        if t: ecrire(q, D)
    print('  montages : %d pare-chocs, %d caisse' % (nb, nc)); assert nc == 1 and nb >= 3
if __name__ == '__main__': poser(sys.argv[1])
