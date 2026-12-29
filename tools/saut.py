# Reception de saut, hors jeu : voiture officielle contre la notre, memes chutes. Dit quelles attaches cassent et la charge maximale de chacune. Compare, ne predit pas.
#   python Outils/saut.py <vivace assemble> [avant5 avant7 avant9 arriere7 cote7 ...]        nom = ce qui touche en premier, chiffre = vitesse verticale en m/s (7 m/s = chute de 2,5 m)
# Limite connue : la simulation ignore breakGroupType 1. Si la transmission (fw1l-tra1l) casse, elle emporte ici toute la roue ; dans le jeu, seule la transmission lache.
import sys, os, re, inspect, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, jb; A = K.A; ns = dict(A.__dict__)
s = inspect.getsource(A.choc) if False else __import__('linecache') and open(A.__file__, encoding='utf8').read(); s = s[s.index('def choc('):s.index('# ----------------------------------------------------------------', s.index('def choc('))]
def r(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
r("if cas == 'pose': v = .5*3.6", "if cas == 'saut': Q = rot(0, TANG) @ rot(1, ROUL); v = VS*3.6\n    if cas == 'pose': v = .5*3.6")
r("sol = cas in ('toit',", "sol = cas in ('saut', 'toit',")
r("if sol: z0 = X[:, 2].min() - .005; W[:, 2] = -v/3.6", "RO = np.array([ix[n] for n in ('fw1l', 'fw1ll', 'fw1r', 'fw1rr', 'rw1l', 'rw1ll', 'rw1r', 'rw1rr') if n in ix]); FM = np.zeros(len(B)); CA = np.full(len(B), -1.); GM = np.zeros(len(m))\n    if sol: z0 = (X[RO, 2].min() - .325 if cas == 'saut' else X[:, 2].min() - .005); W[:, 2] = -v/3.6")
# pneu : 115 kN/m par bout de moyeu jusqu'a 85 mm, puis la jante, dix fois plus dure ; amorti 1,5 kNs/m
r("if sol: F[:, 2] -= 9.81*m", "if sol: F[:, 2] -= 9.81*m\n        if cas == 'saut': pn = np.maximum(z0 + .32 - X[RO, 2], 0); np.add.at(F, (RO, 2), np.where(pn > 0, np.maximum(115000*pn + 1.1e6*np.maximum(pn - .085, 0) - 1500*W[RO, 2], 0), 0)); FM = np.maximum(FM, np.abs(fs)*al0); CA = np.where(al0 & ~al, it*dt, CA); GM = np.maximum(GM, np.linalg.norm(F, axis=1)/m/9.81)")
r("ex = np.abs(fs) - DF;", "al0 = al.copy(); ex = np.abs(fs) - DF;")
r("return dict(N=N,", "return dict(FM=FM, ST=ST, CA=CA, GM=GM, N=N,")
exec(s, ns)
def lancer(car, cas, T=.45):
    n, v = re.match(r'(\D+)([\d.]+)', cas).groups(); ns['VS'] = float(v); ns['TANG'], ns['ROUL'] = {'avant': (.12, 0), 'arriere': (-.10, 0), 'cote': (.05, .14), 'plat': (0, 0)}[n]; return ns['choc'](car, 'saut', T=T)
def nom(car, b):
    g = [x for x in A.liste(b[2].get('breakGroup') or []) if x]
    return g[0] if g else 'lien ' + '/'.join(sorted({(A.liste(car[0][n]['p'].get('group')) or ['?'])[0] or '?' for n in b[:2]}))
def rapport(car, R, seuil=.5):
    t = {}; bm = [b for b in car[1] if np.linalg.norm(np.subtract(car[0][b[0]]['pos'], car[0][b[1]]['pos'])) >= 1e-4]
    for i, b in enumerate(bm):
        if R['ST'][i] > 1e20: continue
        e = t.setdefault(nom(car, b), [0, 0, 0, 9]); e[0] += 1; e[1] += not R['al'][i]; e[2] = max(e[2], R['FM'][i]/R['ST'][i])
        if R['CA'][i] >= 0: e[3] = min(e[3], R['CA'][i])
    return {k: v for k, v in t.items() if v[1] or v[2] > seuil}
if __name__ == '__main__':
    V = sys.argv[1]; av = 'jeu=0' not in sys.argv; import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): C = ({'jeu': K.charge(None, K.OFF + '/gravel_SQ.pc')[0]} if av else {}) | {'nous': K.charge(V, V + '/rally2_gravel.pc')[0]}
    for c in [a for a in sys.argv[2:] if '=' not in a] or ['avant5', 'avant7', 'avant9', 'arriere7', 'cote7']:
        for k, car in C.items():
            R = lancer(car, c)
            if R is None: print('==', c, k, 'diverge'); continue
            q = rapport(car, R); print('== %s %s : %d liens casses ; charge maxi des attaches, 1 = casse' % (c, k, sum(v[1] for v in q.values()))); print('   ' + ' | '.join('%s %d/%d %.2f%s' % (n, v[1], v[0], v[2], ' a %d ms' % (v[3]*1000) if v[1] else '') for n, v in sorted(q.items(), key=lambda x: (-x[1][1], -x[1][2]))[:26]), flush=True)
