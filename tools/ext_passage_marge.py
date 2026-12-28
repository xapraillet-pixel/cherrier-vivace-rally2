# Volume balaye par le pneu (repos, comprime, detendu, braque a fond) et jeu avec nos passages de roue.   python Outils/ext_passage_marge.py [recalcul]
import sys, os, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); PNEU = 'asphalt' if 'asphalte' in sys.argv else 'gravel'; CACHE = 'D:/rallye2_ext/poses_pneu%s.npz' % ('_asphalte' if PNEU == 'asphalt' else '')
def poses():
    import marge_roues as m
    c, jb, ml, P = m.c, m.jb, m.ml, m.P; G = m.maillages(); D = {}
    pc = jb.parse(open('%s/rally2_%s.pc' % (c.M, PNEU), encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars']); tmp = os.path.join(os.environ['TEMP'], 'marge_ext.pc'); json.dump(pc, open(tmp, 'w')); E = ml.mesure(tmp, parle=False)
    for bout, a in (('avant', 'F'), ('arriere', 'R')):
        e = E[bout]['etat']; T = e['T']; roue, _ = m.pieces(O, v, a, G); N0 = T.X0; mob = T.t['mob']; ax = T.t['axe']; C0 = (N0[ax[0]] + N0[ax[1]])/2; q = np.concatenate([t.reshape(-1, 3) for n, t in roue if n[:4] == 'tire']); q = np.c_[np.hypot(q[:, 1] - C0[1], q[:, 2] - C0[2]), -(q[:, 0] - C0[0])]
        k = np.round(q[:, 1]/.008).astype(int); prof = np.array([(q[k == i, 0].max(), q[k == i, 1].mean()) for i in np.unique(k)]); R = []
        r = e['rack'] or 0; L = [('repos', e['d0'], 0), ('comprime', e['dur'], 0), ('detendu', -e['lon'], 0)] + ([(n, d, x*r) for n, d in (('braque', e['d0']), ('braque + comprime', e['dur']), ('braque + mi-course', (e['dur'] + e['d0'])/2), ('braque + detendu', -e['lon'])) for x in (-1, -.5, .5, 1)] if r else [('mi-course', (e['dur'] + e['d0'])/2, 0)])
        for n, d, x in L:
            z = T.pose(T.L0 - d, x); N = dict(N0); N.update({k_: z['x'][3*T.i[k_]:3*T.i[k_] + 3] for k_ in mob}); C = (N[ax[0]] + N[ax[1]])/2; u = N[ax[1]] - N[ax[0]]; u /= np.linalg.norm(u); u = u*(-1 if u[0] > 0 else 1); R.append((n, C*[-1, 1, 1], u*[-1, 1, 1]))   # vers la gauche, u vers l'exterieur
        D[bout + '_C'], D[bout + '_u'], D[bout + '_n'], D[bout + '_prof'] = np.array([x[1] for x in R]), np.array([x[2] for x in R]), np.array([x[0] for x in R]), prof
    np.savez(CACHE, **D)
def nuage(C, u, prof, n=180):                                                             # surface du pneu dans une position
    a = np.cross(u, (0, 0, 1.)); a /= np.linalg.norm(a); b = np.cross(a, u); t = np.linspace(0, 2*np.pi, n, False); d = np.cos(t)[:, None]*a + np.sin(t)[:, None]*b
    return (C + prof[:, 1][:, None, None]*u + prof[:, 0][:, None, None]*d[None]).reshape(-1, 3)
def dedans(p, C, u, prof):                                                                # distance d'un point au pneu, negative dedans (rayon seulement, a la meme largeur)
    q = p - C; x = q @ u; r = np.sqrt(np.maximum((q*q).sum(-1) - x*x, 0)); R = np.interp(x, prof[:, 1], prof[:, 0], left=np.nan, right=np.nan); dx = np.maximum(prof[0, 1] - x, x - prof[-1, 1]); return np.where(np.isnan(R), np.hypot(np.maximum(dx, 0), np.maximum(r - prof[:, 0].max(), 0)), r - R)
if __name__ == '__main__':
    if not os.path.exists(CACHE) or 'recalcul' in sys.argv: poses()
    D = np.load(CACHE); Q = np.load(ICI + '/../3D/ext_pieces.npz'); E = np.load(ICI + '/../3D/ext_elargisseur.npz')
    for bout, moy, noms in (('avant', (-1.342, .32), ('aile', 'parechocs')), ('arriere', (1.338, .32), ('bas_porte', 'porte', 'cadre', 'arriere', 'flanc'))):
        prof = D[bout + '_prof']; print('\n==', bout, 'rayon %.0f, largeur %.0f mm' % (prof[:, 0].max()*1000, np.ptp(prof[:, 1])*1000)); T = np.concatenate([E[n + '_L|%s|p' % m] for n in noms for m in ('peinture', 'noir') if len(E[n + '_L|%s|p' % m])] + [Q[k] for k in Q.files if k.startswith('tole') and k.endswith('|p')]); T = T[T[:, :, 0].min(1) > .70]; b = np.array([(i/6, j/6, 1 - (i + j)/6) for i in range(7) for j in range(7 - i)]); q = np.einsum('ij,tjk->tik', b, T).reshape(-1, 3); env = {}
        for n, C, u in zip(D[bout + '_n'], D[bout + '_C'], D[bout + '_u']):
            z = dedans(q, C, u, prof); i = z.argmin(); w = nuage(C, u, prof); print('  %-20s centre x %.3f y %.3f z %.3f  exterieur x max %.0f | jeu passage %4.0f mm a (%.2f %.2f %.2f)' % (n, *C, w[:, 0].max()*1000, z[i]*1000, *q[i]))
            w = w[w[:, 0] > .84]; an = np.degrees(np.arctan2(w[:, 2] - moy[1], w[:, 1] - moy[0])).round(-1); r = np.hypot(w[:, 1] - moy[0], w[:, 2] - moy[1])
            for k in np.unique(an): env[k] = max(env.get(k, (0,)), (r[an == k].max().round(3), str(n)))
        print('  rayon balaye autour du moyeu (x > 840) :', {int(k): (float(v[0]), v[1]) for k, v in sorted(env.items()) if -30 <= k or k >= 170 or k <= -150})
