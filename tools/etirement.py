# Pieces qui s'etirent en pointes dans les chocs : chaque maillage colle a ses points comme dans le jeu, aretes devenues au moins 3 fois plus longues et de plus de 12 cm. Voiture du jeu et la notre. Compare, ne predit pas.
#   python Outils/etirement.py <vivace assemble> [cas ...]       jeu=0 pour ne passer que la notre
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, voir_jeu as G, jb; A = K.A
CAS = ['face50', 'angle50', 'arriere50', 'arangle40', 'cote40']
def pieces(car, P, D):
    L = []
    for p in car[3]:
        for r in (P[p].get('flexbodies') or [])[1:]:
            if isinstance(r, list) and len(r) > 1:
                d = next((d for d in D if r[0] in d.n), None)
                if d is None or 'dmg' in r[0]: continue
                o = next((x for x in r[2:] if isinstance(x, dict)), {})
                if any(k in o for k in ('rot', 'scale')): continue
                q = np.concatenate([x[0] for x in d.lit(r[0]).values()]); pos = o.get('pos') or {}; q = q + [jb.num(pos.get(a), 0) or 0 for a in 'xyz']; Y, i = np.unique(q.reshape(-1, 3).round(5), axis=0, return_inverse=True); E = A.aretes(i.ravel().reshape(-1, 3)); L.append((r[0], A.liste(r[1]), Y, E, p))
    return L
def mesure(car, L, R, cas):
    nd = car[0]; N = R['N']; pr = {n: nd[n]['part'] for n in N if 'part' in nd[n]}; o = []
    for nom, g, Y, E, p in L:
        ok = [i for i, n in enumerate(N) if set(g) & set(A.liste(nd[n]['p'].get('group')))]
        if len(ok) < 3: continue
        Z = A.peau(Y, R, nd, g); l0 = np.linalg.norm(Y[E[:, 0]] - Y[E[:, 1]], axis=1); l = np.linalg.norm(Z[E[:, 0]] - Z[E[:, 1]], axis=1); m = (l > 3*l0) & (l > .12)
        if m.any():
            i, _, _ = A.accroche(Y, R['X0'][ok]); no = [N[k] for k in np.array(ok)[i]]; c = {}
            for a, b in E[m]:
                if no[a] != no[b]: k = tuple(sorted((no[a], no[b]))); c[k] = c.get(k, 0) + 1
            o.append((nom, int(m.sum()), 100*m.mean(), l[m].max()*1000, sorted(c.items(), key=lambda x: -x[1])[:3]))
    return sorted(o, key=lambda x: -x[1]*x[3])
if __name__ == '__main__':
    V = sys.argv[1]; av = 'jeu=0' not in sys.argv; cas = [a for a in sys.argv[2:] if '=' not in a] or CAS; import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): T = ({'jeu': K.charge(None, K.OFF + '/gravel_SQ.pc')} if av else {}) | {'nous': K.charge(V, V + '/rally2_gravel.pc')}
    M = {k: pieces(c, P, G.daes(V) if k == 'nous' else [G.Dae(K.OFF + '/vivace.dae')]) for k, (c, P) in T.items()}
    for c in cas:
        for k, (car, P) in T.items():
            R = K.lancer(car, c)
            if R is None: print(c, k, 'diverge'); continue
            r = mesure(car, M[k], R, c); print('== %s %s : %d pieces etirees sur %d' % (c, k, len(r), len(M[k])))
            for n, a, b, d, q in r[:16 if k == 'nous' else 6]: print('   %-40s %4d aretes (%4.1f %%), jusqu\'a %4.0f mm   %s' % (n.replace('cherrier_rally2_', '*'), a, b, d, ' '.join('%s-%s:%d' % (*x, y) for x, y in q)), flush=True)
