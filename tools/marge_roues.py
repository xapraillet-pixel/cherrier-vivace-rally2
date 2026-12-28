# Marge entre la roue (jante + pneu, en rotation) et tout ce qui l'entoure, sans le jeu.   python Outils/marge_roues.py [deport en m, defaut 0 -0.02]
# La roue tourne : on la remplace par son volume de revolution, et la distance exacte se lit dans le plan (rayon, axe). Les pieces suivent la suspension resolue par mesure_liaisons.
import sys, os, io, math, pickle, zipfile, contextlib, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import controle as c, jb, mesure_liaisons as ml, livree_scene as S
JEU = 'D:/BeamNG.drive/content/vehicles/'; CACHE = os.path.join(os.environ['TEMP'], 'marge_roues.pkl'); PAS = .001; P = c.P
def maillages():
    if os.path.exists(CACHE): return pickle.load(open(CACHE, 'rb'))
    z = zipfile.ZipFile(JEU + 'common.zip'); G = {}
    for f in ('tires/tires3', 'wheels/wheels_collection/dreid_gravel_a', 'wheels/wheels_collection/generic_wheels', 'disc_brakes'):
        q = S.charge(z.read('vehicles/common/%s.dae' % f)); G.update({n: np.concatenate([l[1] for l in L]).reshape(-1, 3, 3).astype(np.float32) for n, L in q.items() if L and n.split('_')[0] in ('tire', 'wheel', 'brake')})
    q = S.charge(zipfile.ZipFile(JEU + 'vivace.zip').read('vehicles/vivace/vivace.dae')); G.update({n: np.concatenate([l[1] for l in L]).reshape(-1, 3, 3).astype(np.float32) for n, L in q.items() if L})
    pickle.dump(G, open(CACHE, 'wb')); return G
def seme(t, pas=.002, bo=None):
    """points a la surface des triangles, espaces de pas au plus ; bo = boite (bas, haut) : on coupe en deux les grands triangles et on jette ce qui est dehors"""
    out = [t.reshape(-1, 3) if bo is None else t.reshape(-1, 3)[((t.reshape(-1, 3) > bo[0]) & (t.reshape(-1, 3) < bo[1])).all(1)]]
    while len(t):
        if bo is not None: t = t[((t.max(1) > bo[0]) & (t.min(1) < bo[1])).all(1)]
        l = np.linalg.norm(t - np.roll(t, -1, 1), axis=2); g = l.max(1) > pas; out.append(t[~g].mean(1)); t, l = t[g], l[g]
        if not len(t): break
        k = l.argmax(1); r = np.arange(len(t)); a, b, c_ = t[r, k], t[r, (k + 1) % 3], t[r, (k + 2) % 3]; m = (a + b)/2; t = np.concatenate([np.stack([a, m, c_], 1), np.stack([m, b, c_], 1)])
    q = np.concatenate(out); return q[np.unique((q/(pas*.6)).round().astype(np.int32), axis=0, return_index=True)[1]]
def place(t, o, off):
    R = np.eye(3)
    for a, (i, j) in (('x', (1, 2)), ('y', (2, 0)), ('z', (0, 1))):
        q = math.radians(o.get('rot', {}).get(a, 0)); M = np.eye(3); M[i, i] = M[j, j] = math.cos(q); M[j, i] = math.sin(q); M[i, j] = -math.sin(q); R = M @ R
    s = np.array([o.get('scale', {}).get(a, 1) for a in 'xyz'], float); p = np.array([jb.num(o.get('pos', {}).get(a, 0), 0) for a in 'xyz'], float); off = np.array(off); off[0] *= np.sign(p[0]) or 1
    return (t*s) @ R.T + p + off
def rigide(A, B):
    a, b = A.mean(0), B.mean(0); u, _, v = np.linalg.svd((A - a).T @ (B - b)); d = np.sign(np.linalg.det(v.T @ u.T)); R = v.T @ np.diag([1, 1, d]) @ u.T; return lambda p: (p - a) @ R.T + b
def segment(a, b, A, B):
    u, w = (b - a)/np.linalg.norm(b - a), (B - A)/np.linalg.norm(B - A); k = np.cross(u, w); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + K + K @ K/(1 + u @ w); return lambda p: (p - a) @ R.T + A
class Profil:
    """volume de revolution de la roue : cases du plan (rayon, axe) remplies"""
    def __init__(s, pts, C):
        q = np.c_[np.hypot(pts[:, 1] - C[1], pts[:, 2] - C[2]), -(pts[:, 0] - C[0])]; s.o = np.array([-.02, q[:, 1].min() - .02]); g = ((q - s.o)/PAS).astype(int); n = g.max(0) + 25; m = np.zeros(n, bool); m[tuple(g.T)] = True
        x = m.copy(); x[1:] |= m[:-1]; x[:, 1:] |= m[:, :-1]; d = np.zeros(n, bool); d[-1] = True; d[:, 0] = d[:, -1] = True
        while True:                                                                     # remplissage depuis l'exterieur : ce qui reste est l'interieur du pneu et de la jante
            e = d.copy(); e[1:] |= d[:-1]; e[:-1] |= d[1:]; e[:, 1:] |= d[:, :-1]; e[:, :-1] |= d[:, 1:]; e &= ~x
            if (e == d).all(): break
            d = e
        s.plein = ~d; s.min, s.max = q.min(0), q.max(0)
        n = np.array(s.plein.shape); s.m = 150; w = np.pad(s.plein, s.m)                                # carte des distances au millimetre, calculee une fois
        def carte(plein):                                                               # distance exacte (Felzenszwalb par balayage : le long d'un axe, puis minimum sur l'autre)
            big = 1e6; d = np.where(plein, 0., big); a = d.copy()
            for i in range(1, len(d)): a[i] = np.minimum(a[i], a[i - 1] + 1)
            for i in range(len(d) - 2, -1, -1): a[i] = np.minimum(a[i], a[i + 1] + 1)
            f = np.minimum(a, 2e3)**2; r = f.copy()
            for k in range(1, s.m + 1): r[:, k:] = np.minimum(r[:, k:], f[:, :-k] + k*k); r[:, :-k] = np.minimum(r[:, :-k], f[:, k:] + k*k)
            return np.sqrt(r)
        s.d = np.where(w, -carte(~w), carte(w))*PAS
    @staticmethod
    def plan(p, C, e): d = p - C; x = d @ e; return np.c_[np.sqrt(np.maximum((d*d).sum(1) - x*x, 0)), x]
    def marge(s, q):
        g = np.floor((q - s.o)/PAS).astype(int) + s.m; ok = ((g >= 0) & (g < s.d.shape)).all(1)
        if not ok.any(): return .15, None
        D = np.minimum(s.d[tuple(g[ok].T)], .15); i = D.argmin(); return D[i], q[ok][i]
def pieces(O, v, a, G):
    """pieces droites autour de la roue : nom -> (points, facon de bouger)"""
    s = a.lower(); L = {}; roue = []
    for p in O:
        off = [0., 0., 0.]
        for k, o in P[p].get('_off', ()):
            if k == 'nodeOffset': off = [q + jb.num(jb.resolve(o.get(x, 0), v), 0) for q, x in zip(off, 'xyz')]
        for r in P[p].get('flexbodies', [])[1:]:
            if not isinstance(r, list): continue
            n = r[0]
            if n[:1] == '$': n = {'vivace_subframe_R_rally': 'vivace_subframe_R_race'}.get(n, 'vivace_subframe_R_race' if 'subframe_R' in n else 'vivace_halfshaft_' + a if 'halfshaft_model_' + a in n else n)
            o = next((x for x in r[2:] if isinstance(x, dict) and (isinstance(x.get('pos'), dict) or 'scale' in x)), None)
            if n not in G or any(k in n for k in ('wiper', 'windshield', 'dash', 'glass', 'hood', 'light')): continue
            w = ' '.join(r[1])
            if any(k in w for k in ('wheel_', 'wheelhub_')) and not ('wheel_%sR' % a in w or 'wheelhub_%sR' % a in w): continue
            if 'wheel_%sR' % a in w or ('wheelhub_%sR' % a in w and o):
                t = place(G[n], o, off)
                if n[:5] in ('wheel', 'tire_'): roue.append((n, t)); continue
                L[n] = (t, 'moyeu'); continue
            t = G[n]; m = 'moyeu' if 'hub_race' in n else 'jambe' if 'coilover' in n else 'bras' if 'lowerarm' in n else 'biellette' if ('tierod' in n or 'toelink' in n) else 'barre' if 'swaybar' in n else 'cardan' if 'halfshaft' in n else 'caisse'
            t = t[(t[:, :, 0] < 0).all(1)] if m != 'caisse' else t; y = -1.342 if a == 'F' else 1.338; t = t[(np.abs(t[:, :, 1] - y) < .75).any(1) & (t[:, :, 0] < .1).any(1)]
            if len(t): L[n] = (t, m)
    y = -1.342 if a == 'F' else 1.338; bo = np.array([-1.1, y - .5, -.05]), np.array([-.35, y + .5, .95]); K = {}
    for n, (t, m) in L.items():
        q = seme(t, .007 if m == 'caisse' else .004, bo)
        if len(q): K[n] = (q, m)
    return roue, K
def analyse(nom, dep, G, parle=True):
    pcf = '%s/%s.pc' % (c.M, nom); pc = jb.parse(open(pcf, encoding='utf8').read()); pc['vars'].update({'$trackoffset_F': dep, '$trackoffset_R': dep}); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars'])
    tmp = os.path.join(os.environ['TEMP'], 'marge.pc'); jb_json = __import__('json'); jb_json.dump(pc, open(tmp, 'w')); E = ml.mesure(tmp, parle=False); X = {}
    for bout, a in (('avant', 'F'), ('arriere', 'R')):
        s = a.lower(); e = E[bout]['etat']; T = e['T']; roue, L = pieces(O, v, a, G); N0 = T.X0; mob = T.t['mob']; hub = [n for n in mob if n[1] == 'h']; ax = T.t['axe']; C0 = (N0[ax[0]] + N0[ax[1]])/2
        pr = Profil(np.concatenate([seme(t, .0015) for _, t in roue]), C0); pneu = Profil(np.concatenate([seme(t, .0015) for n, t in roue if n[:4] == 'tire']), C0); X[bout, 'roue'] = (pneu.min*1000, pneu.max*1000, C0)
        ens = {'repos': [(e['d0'], 0)], 'comprime': [(e['dur'], 0)], 'detendu': [(-e['lon'], 0)]}
        if e['rack']: r = e['rack']; ens.update({'braque': [(e['d0'], x*r) for x in (-1, -.5, .5, 1)], 'braque + comprime': [(d, x*r) for d in (e['dur'], (e['dur'] + e['d0'])/2) for x in (-1, -.5, .5, 1)], 'braque + detendu': [(-e['lon'], x*r) for x in (-1, -.5, .5, 1)]})
        for k, PO in ens.items():
            for d, r in PO:
                q = T.pose(T.L0 - d, r); N = dict(N0); N.update({n: q['x'][3*T.i[n]:3*T.i[n] + 3] for n in mob}); assert q['res'] < 2e-3, (nom, bout, k, q['res'])
                if T.t['rack']: N[T.t['rack'][0]] = N0[T.t['rack'][0]] + np.array([r, 0, 0])
                C = (N[ax[0]] + N[ax[1]])/2; u = N[ax[1]] - N[ax[0]]; u /= np.linalg.norm(u); H = rigide(np.array([N0[n] for n in hub]), np.array([N[n] for n in hub])); x12 = [s + 'x1r', s + 'x2r', s + 'h1r']; A = rigide(np.array([N0[n] for n in x12]), np.array([N[n] for n in x12]))
                b = ('fh6r', 'fh3r') if a == 'F' else ('rx3r', 'rh3r'); B = segment(N0[b[0]], N0[b[1]], N[b[0]], N[b[1]]); p0, p1 = N0[s + 'h1r'], N0[s + 's1r']; j0 = (p1 - p0)/np.linalg.norm(p1 - p0); j = N[s + 's1r'] - N[s + 'h1r']; j /= np.linalg.norm(j); bas = (N0[s + 'h4r'] - p0) @ j0; haut = np.linalg.norm(p1 - p0)
                for n, (t, m) in L.items():
                    F = {'moyeu': [H], 'bras': [A], 'biellette': [B], 'caisse': [lambda z: z], 'barre': [lambda z: z, A], 'cardan': [H], 'jambe': [lambda z: H(z) - d*np.clip(((z - p0) @ j0 - bas)/(haut - bas), 0, 1)[:, None]*j]}[m]
                    for f in F:
                        q2 = Profil.plan(f(t), C, u)
                        for cible, qui in ((pr, 'roue'), (pneu, 'pneu')):
                            z = cible.marge(q2); w = X.get((bout, n, qui, k))
                            if w is None or z[0] < w[0]: X[bout, n, qui, k] = (*z, d, r)
                for x, y, o, _ in bm:                                                       # butees noeud de roue / caisse : le jeu les touche-t-il ?
                    if str(o.get('beamType', '')).strip('|') == 'SUPPORT' and ({x, y} & set(ax)) and x in N and y in N:
                        z = np.linalg.norm(N[x] - N[y])/np.linalg.norm(N0[x] - N0[y])/jb.num(o.get('beamPrecompression'), 1); w = X.get((bout, 'butees', k), (9,)); X[bout, 'butees', k] = min(w, (z, x + '-' + y))
    X['E'] = E; X['nd'] = nd; return X
if __name__ == '__main__':
    G = maillages(); D = [float(x) for x in sys.argv[1:]] or [0., -.02]
    for nom in [os.environ['CONFIG']] if 'CONFIG' in os.environ else ('rally2_gravel', 'rally2_asphalt'):
        R = [analyse(nom, d, G) for d in D]; print('\n=====', nom, ' marges en mm, deports', D)
        for bout in ('avant', 'arriere'):
            print('--', bout, 'pneu rayon %.0f, axe %.0f a %.0f, centre x %.3f' % (R[0][bout, 'roue'][1][0], R[0][bout, 'roue'][0][1], R[0][bout, 'roue'][1][1], R[0][bout, 'roue'][2][0]))
            K = [k for k in R[0] if k[0] == bout and len(k) == 4 and k[2] == 'roue']
            for n in sorted({k[1] for k in K}):
                l = [k for k in K if k[1] == n]
                if min(r[k][0] for r in R for k in l) < .06: print('   %-32s' % n, ' | '.join('%s %s' % (k[3], ' > '.join('%.0f(%.0f)' % (r[k][0]*1000, r[k[:2] + ('pneu', k[3])][0]*1000) for r in R)) for k in l))
            print('   butees (1 = touche)', {k[2]: [(round(r[k][0], 2), r[k][1]) for r in R] for k in R[0] if k[:2] == (bout, 'butees')})
