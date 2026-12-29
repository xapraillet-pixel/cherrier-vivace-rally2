# Pieces qui tournent ou restent pendues apres un choc : points qui ne tiennent plus que par un ou deux liens, et maillages colles a la fois sur des morceaux separes.   python Outils/pieces_folles.py <vivace assemble> [cas ...]   jeu=1 pour comparer
import sys, os, numpy as np, contextlib, io, collections
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, saut as S, jb; A = K.A
def etat(car, R):
    nd = car[0]; bm = [b for b in car[1] if np.linalg.norm(np.subtract(nd[b[0]]['pos'], nd[b[1]]['pos'])) >= 1e-4]; p = {n: n for n in nd}; deg = collections.Counter(); mort = collections.Counter()
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for i, b in enumerate(bm):
        t = str(b[2].get('beamType'))
        if any(x in t for x in ('SUPPORT', 'PRESSURED')) or jb.num(b[2].get('beamSpring'), 1) == 0: continue
        if R['al'][i]: p[r(b[0])] = r(b[1]); deg[b[0]] += 1; deg[b[1]] += 1
        else: mort[b[0]] += 1; mort[b[1]] += 1
    c = collections.defaultdict(list); [c[r(n)].append(n) for n in nd]; return sorted(c.values(), key=len, reverse=True), deg, mort
if __name__ == '__main__':
    V = sys.argv[1]; T = {}
    with contextlib.redirect_stdout(io.StringIO()): T['nous'] = K.charge(V, V + '/rally2_gravel.pc'); T.update({'jeu': K.charge(None, K.OFF + '/gravel_SQ.pc')} if 'jeu=1' in sys.argv else {})
    for c in [a for a in sys.argv[2:] if '=' not in a] or ['face80', 'angle80', 'arriere80', 'cote60', 'avant14', 'cote12']:
        for k, (car, P) in T.items():
            R = (S if c.startswith(('avant', 'cote1', 'plat')) or c in ('arriere12', 'arriere14') else K).lancer(car, c)
            if R is None: print('==', c, k, 'diverge'); continue
            C, deg, mort = etat(car, R); ou = {n: i for i, x in enumerate(C) for n in x}; g = lambda n: '/'.join(sorted(x for x in K.groupe(car[0][n]) if x) or ['-'])[:46]
            print('== %s %s : morceaux %s' % (c, k, [len(x) for x in C if len(x) > 1][:12]))
            for x in C[1:]:
                if any(mort[n] for n in x): print('   separe (%d points) : %s' % (len(x), collections.Counter(g(n) for n in x).most_common(3)), ' '.join(x[:6]))
            f = [n for n in car[0] if mort[n] and 0 < deg[n] < 3]; print('   pendus a 1 ou 2 liens :', ' '.join('%s[%s:%d]' % (n, g(n), deg[n]) for n in f) or 'aucun')
            for q in car[3]:
                for r in (P[q].get('flexbodies') or [])[1:]:
                    if isinstance(r, list) and len(r) > 1:
                        no = [n for n, x in car[0].items() if set(A.liste(r[1])) & K.groupe(x)]; cc = collections.Counter(ou[n] for n in no); fo = [n for n in no if n in f]
                        if len(cc) > 1 and any(any(mort[n] for n in C[i]) for i in cc if i) or fo: print('   maillage %-42s morceaux %s pendus %s' % (r[0], list(cc.values()), ' '.join(fo)))
