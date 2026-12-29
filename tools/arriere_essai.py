# Sangles de roue de secours : a combien de g chaque brin casse (caisse fixe, roue secouee), puis dans de vrais chocs de la voiture entiere. Compare, ne predit pas le jeu.   python Outils/arriere_essai.py <vivace assemble> [cas de choc ...]
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, choc_compare as K; num = jb.num
V = sys.argv[1]; AX = {'saut': (0, 0, -1), 'rebond': (0, 0, 1), 'choc de face': (0, -1, 0), 'choc arriere': (0, 1, 0), 'cote': (1, 0, 0)}
def secoue(nd, bm, u, g, tenu=.06, dt=.00025):
    R = [n for n in nd if n.startswith('spw')]; B = [b for b in bm if b[0] in R or b[1] in R]; al = R + sorted({q for b in B for q in b[:2]} - set(R)); ix = {n: i for i, n in enumerate(al)}; X = np.array([nd[n]['pos'] for n in al], float); W = np.zeros_like(X); m = np.array([nd[n]['w'] for n in al]); k = len(R); X0 = X.copy()
    A, C = (np.array([ix[b[i]] for b in B]) for i in (0, 1)); S, D, DF, ST = (np.array([num(b[2].get(q), 1e30) for b in B]) for q in ('beamSpring', 'beamDamp', 'beamDeform', 'beamStrength')); G = [b[2].get('breakGroup') or '' for b in B]; G = np.array([q if isinstance(q, str) else q[0] for q in G]); L0 = np.linalg.norm(X[C] - X[A], axis=1); ok = np.ones(len(B), bool); mx = 0
    for it in range(int((tenu + .15)/dt)):
        t = it*dt; d = X[C] - X[A]; L = np.linalg.norm(d, axis=1); n = d/L[:, None]; f = S*(L - L0); br = ok & (abs(f) > ST)
        if br.any(): ok &= ~np.isin(G, list(set(G[br]) - {''})) & ~br
        ex = abs(f) - DF; y = ok & (ex > 0); L0 += np.where(y, np.sign(f)*ex/S, 0); f = np.where(ok, np.clip(f, -DF, DF) + D*((W[C] - W[A])*n).sum(1), 0); F = np.zeros_like(X); np.add.at(F, A, f[:, None]*n); np.add.at(F, C, -f[:, None]*n); a = F/m[:, None]
        a[:k] += np.array(u, float)*9.81*g*(np.sin(np.pi*t/tenu) if t < tenu else 0); a[:k, 2] -= 9.81; W[:k] += a[:k]*dt; X = X + W*dt; mx = max(mx, np.linalg.norm(X[:k] - X0[:k], axis=1).max()) if ok.all() else mx
    return ''.join(sorted({q[-1] for q in G[~ok] if q})) or '-', mx*1000
if __name__ == '__main__':
    import glob, contextlib, io
    P = jb.load_parts([K.R + 'Voiture du jeu/vehicles', K.R + 'Voiture du jeu/common_jbeam', V])
    for f in sorted(glob.glob(V + '/*.pc')):
        q = jb.parse(open(f, encoding='utf8').read()); base = {**q['parts']}
        for c in ([base.get('vivace_trunk_load')] + (['cherrier_rally2_boot_2_spares_gravel'] if f.endswith('rally2_gravel.pc') else [])):
            if not c: continue
            O = jb.assemble(P, {**base, 'vivace_trunk_load': c}, 'vivace'); nd, bm, _ = jb.build(P, O, q.get('vars')); print(os.path.basename(f), c)
            for a, u in AX.items(): print('   %-13s' % a, '  '.join('%dg:%s' % (g, r[0]) for g in (5, 10, 15, 20, 25, 30, 40) for r in [secoue(nd, bm, u, g)]), ' jeu a 10 g %.0f mm' % secoue(nd, bm, u, 10)[1])
    with contextlib.redirect_stdout(io.StringIO()): car = K.charge(V, V + '/rally2_gravel.pc')[0]
    for c in sys.argv[2:]:
        D = K.lancer(car, c); r = {}
        for b, p, a in zip(car[1], D['pli'], D['al']):
            if any(n.startswith('spw') for n in b[:2]) and b[2].get('breakGroup'): r.setdefault(b[2]['breakGroup'], []).append(not a)
        print(c.ljust(10), {k[-1]: all(v) for k, v in r.items()}, 'roue deplacee de %.0f mm' % (1000*max(np.linalg.norm(D['X'][i] - D['X0'][i]) for i, n in enumerate(D['N']) if n.startswith('spw'))))
