# Poteau de face, comme les plots en beton de la photo du pilote d'essai (29/12/2026) : image et dechirure du pare-chocs avant.   python Outils/poteau_face.py <vivace assemble> <sortie.png> [vitesse km/h] [decalage m]
import sys, os, re, numpy as np, contextlib, io, copy
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, voir_jeu as G; A = K.A
def tourne(car): nd = {n: {**x, 'pos': (-x['pos'][1], x['pos'][0], x['pos'][2])} for n, x in car[0].items()}; return (nd, *car[1:])
def choc(car, v=50, dec=.1): A.VM = float(v); A.ROT, A.PART = 0, 1.01; R = A.choc(tourne(car), 'poteau:%g' % dec, T=.2); f = lambda P: np.stack((P[:, 1], -P[:, 0], P[:, 2]), 1); R['X0'], R['X'] = f(R['X0']), f(R['X']); return R
if __name__ == '__main__':
    V, out = sys.argv[1:3]; v, dec = (float(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((3, 50), (4, .1)))
    with contextlib.redirect_stdout(io.StringIO()): car, P = K.charge(V, V + '/rally2_gravel.pc'); L = G.scene(V, V + '/rally2_gravel.pc')
    R = choc(car, v, dec); bm = [b for b in car[1] if np.linalg.norm(np.subtract(car[0][b[0]]['pos'], car[0][b[1]]['pos'])) >= 1e-4]; S = {n for n, x in car[0].items() if 'vivace_bumper_F' in K.groupe(x)}; q = [i for i, b in enumerate(bm) if b[0] in S and b[1] in S]; print(os.path.normpath(V).split(os.sep)[1], 'liens internes du pare-chocs avant casses', sum(not R['al'][i] for i in q), '/', len(q))
    gr = {r[0]: A.liste(r[1]) for p in car[3] for r in (P[p].get('flexbodies') or [])[1:] if isinstance(r, list) and len(r) > 1}; o = []
    for l in L:
        if re.search('caliper|seat|belts', l[0]): continue
        Y, i = np.unique(l[2].reshape(-1, 3).round(5), axis=0, return_inverse=True)
        try: Z = A.peau(Y, R, car[0], set(gr[l[0]]))[i.ravel()].reshape(-1, 3, 3)
        except Exception: Z = l[2]
        if 'grille' in l[0]: e = lambda T: np.linalg.norm(T - np.roll(T, 1, 1), axis=2); a, b = e(l[2]), e(Z); print('  %-34s aretes etirees plus de 2 fois : %d / %d, max %.2f m' % (l[0], ((b > 2*a) & (b > .02)).sum(), a.size, b.max()))
        n = lambda T: (lambda c: c/np.maximum(np.linalg.norm(c, axis=1), 1e-9)[:, None])(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); o.append((l[0], l[1], Z, l[3] + (n(Z) - n(l[2]))[:, None], l[4], l[5]))
    m = np.median(R['X'] - R['X0'], 0); G.image(V, o, out, (1.0 + m[0], -5 + m[1], 1.3 + m[2]), (0 + m[0], -1.7 + m[1], .55 + m[2]), 1.9, 1000)
