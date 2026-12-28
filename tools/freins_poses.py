# Frein avant sur toute la course : repos, comprime, detendu, braque a fond et a moitie, et les croisements. Distance de l'etrier (fixe au porte-moyeu) et du disque (en rotation) a tout ce qui est autour.
#   python Outils/freins_poses.py [355|300] [avant|arriere] [gravel|asphalt]     Meme suspension resolue que marge_roues.py ; le mod n'est que lu. Tuyau souple : son bout cote ecope suit le porte-moyeu, son bout cote pare-chocs reste fixe, entre les deux interpolation (SUPPOSE, le jeu le fait par ses points).
import os, sys, re, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import marge_roues as m; from freins_proche import proche
c, jb, ml, P = m.c, m.jb, m.ml, m.P; F_ = sys.argv[1] if len(sys.argv) > 1 else '355'; BOUT = sys.argv[2] if len(sys.argv) > 2 else 'avant'; CFG = 'rally2_' + (sys.argv[3] if len(sys.argv) > 3 else 'asphalt' if F_ == '355' else 'gravel'); W = 'F' if BOUT == 'avant' else 'R'; z_ = W.lower()
G = m.maillages(); pc = jb.parse(open('%s/%s.pc' % (c.M, CFG), encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars']); E = ml.mesure('%s/%s.pc' % (c.M, CFG), parle=False); e = E[BOUT]['etat']; T = e['T']; roue, L = m.pieces(O, v, W, G); N0 = T.X0; mob = T.t['mob']; hub = [n for n in mob if n[1] == 'h']; ax = T.t['axe']
B = np.load(I + '/../3D/frein_%s.npz' % F_); mir = np.array((-1., 1, 1)); pose_ = [t for n, t in [(n, t) for n, (t, k) in L.items()] if 0]
ref = L['brake_disc_slotted'][0]; ce = (ref.min(0) + ref.max(0))/2; g = B['p'][B['o'] == 'disque'].reshape(-1, 3)
X0 = np.array((-.8595, ce[1], ce[2])); print('centre du frein (cote droit)', X0.round(4), '; disque du jeu x', (ref[:, 0].min()*1000).round(), (ref[:, 0].max()*1000).round(), '; le notre', round((X0[0] - g[:, 0].max())*1000), round((X0[0] - g[:, 0].min())*1000))
s = lambda k, p=.0025: m.seme(B['p'][np.isin(B['o'], k)].astype(float), p)*mir + X0; ET, DI = s(['etrier']), s(['disque', 'bol'])
t = open(I + '/../3D/montage_rampe/cherrier_rally2_lamps.dae').read(); A = {k: q for k, q in L.items() if not k.startswith('brake')}
for n in ('cherrier_rally2_brake_scoop_%sR' % W,) + (('cherrier_rally2_brake_hose_FR',) if W == 'F' else ()):
    a = t.index('<geometry id="%s' % n); h = t[a:t.index('</geometry>', a)]; Q = np.array(re.search(r'<float_array[^>]*>([^<]*)<', h).group(1).split(), float).reshape(-1, 3); R = []
    for q in re.finditer(r'(?s)<triangles.*?</triangles>', h): st = 1 + max(int(x) for x in re.findall(r'offset="(\d+)"', q.group(0))); R.append(Q[np.array(re.search(r'<p>([^<]*)<', q.group(0)).group(1).split(), int)[::st]])
    A[n] = (m.seme(np.concatenate(R).reshape(-1, 3, 3), .003), 'moyeu' if 'scoop' in n else 'tuyau')
print({n: k for n, (q, k) in A.items()})
ens = {'repos': [(e['d0'], 0)], 'comprime': [(e['dur'], 0)], 'detendu': [(-e['lon'], 0)]}; r = e['rack']
if r: ens.update({'braque': [(e['d0'], x*r) for x in (-1, -.5, .5, 1)], 'braque + comprime': [(d, x*r) for d in (e['dur'], (e['dur'] + e['d0'])/2) for x in (-1, -.5, .5, 1)], 'braque + detendu': [(-e['lon'], x*r) for x in (-1, -.5, .5, 1)]})
X = {}
for k, PO in ens.items():
    for d, r in PO:
        q = T.pose(T.L0 - d, r); N = dict(N0); N.update({n: q['x'][3*T.i[n]:3*T.i[n] + 3] for n in mob}); assert q['res'] < 2e-3, k
        if T.t['rack']: N[T.t['rack'][0]] = N0[T.t['rack'][0]] + np.array([r, 0, 0])
        H = m.rigide(np.array([N0[n] for n in hub]), np.array([N[n] for n in hub])); x12 = [z_ + 'x1r', z_ + 'x2r', z_ + 'h1r']; b0, b1 = ('fh6r', 'fh3r') if W == 'F' else ('rx3r', 'rh3r'); AA = m.rigide(np.array([N0[n] for n in x12]), np.array([N[n] for n in x12])); BB = m.segment(N0[b0], N0[b1], N[b0], N[b1]); p0, p1 = N0[z_ + 'h1r'], N0[z_ + 's1r']; j0 = (p1 - p0)/np.linalg.norm(p1 - p0); j = N[z_ + 's1r'] - N[z_ + 'h1r']; j /= np.linalg.norm(j); bas = (N0[z_ + 'h4r'] - p0) @ j0; haut = np.linalg.norm(p1 - p0); u = N[ax[1]] - N[ax[0]]; u /= np.linalg.norm(u); C = H(X0[None])[0]
        def tuyau(z): w = np.clip((z[:, 1] - z[:, 1].min())/np.ptp(z[:, 1]), 0, 1)[:, None]; w = np.clip((w - .1)/.8, 0, 1); return z*(1 - w) + H(z)*w
        for n, (z, mo) in A.items():
            for f in {'moyeu': [H], 'bras': [AA], 'biellette': [BB], 'caisse': [lambda y: y], 'barre': [lambda y: y, AA], 'cardan': [H], 'tuyau': [tuyau], 'jambe': [lambda y: H(y) - d*np.clip(((y - p0) @ j0 - bas)/(haut - bas), 0, 1)[:, None]*j]}[mo]:
                y = f(z); y = y[np.linalg.norm(y - C, axis=1) < .27]
                if not len(y): continue
                for nom, M in (('etrier', H(ET)), ('disque', H(DI))):
                    if nom == 'disque' and mo == 'cardan': continue
                    if nom == 'disque': y2 = m.Profil.plan(y, C, u); M2 = m.Profil.plan(M, C, u); w = proche(np.c_[y2, 0*y2[:, 0]], np.unique(np.c_[M2, 0*M2[:, 0]].round(3), axis=0), .06)
                    else: w = proche(M, y, .06)
                    X[nom, n, k] = min(X.get((nom, n, k), (9,)), (w[0], round(float(r)*1000)))
for nom in ('etrier', 'disque'):
    print('--', F_, BOUT, CFG, nom, ' (mm, 60 = 60 ou plus)')
    for n in sorted({q[1] for q in X if q[0] == nom}):
        l = {k: X[nom, n, k][0] for k in ens if (nom, n, k) in X}
        if min(l.values()) < .045: print('   %-36s' % n, ' | '.join('%s %.0f' % (k, w*1000) for k, w in l.items()))
