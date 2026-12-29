# Dessine la voiture entiere apres un choc simule, sans Blender : pieces pliees, etirees, transparentes.   python Outils/choc_vue.py <vivace assemble> <cas> <sortie.png> ox oy oz cx cy cz zoom   (cas de choc_compare ou de saut : face80, angle80, cote60, avant14)
import sys, os, numpy as np, contextlib, io
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, saut as S, voir_jeu as G, jb; A = K.A
def scene(V, cas):
    with contextlib.redirect_stdout(io.StringIO()): car, P = K.charge(V, V + '/rally2_gravel.pc'); L = G.scene(V, V + '/rally2_gravel.pc')
    R = (S if cas.startswith(('avant', 'plat')) or cas in ('arriere12', 'cote12') else K).lancer(car, cas); assert R is not None, 'diverge'
    gr = {r[0]: A.liste(r[1]) for p in car[3] for r in (P[p].get('flexbodies') or [])[1:] if isinstance(r, list) and len(r) > 1}; o = []
    for l in L:
        Y, i = np.unique(l[2].reshape(-1, 3).round(5), axis=0, return_inverse=True)
        try: Z = A.peau(Y, R, car[0], set(gr[l[0]]))[i.ravel()].reshape(-1, 3, 3)
        except Exception as e: Z = l[2]
        n = np.cross(Z[:, 1] - Z[:, 0], Z[:, 2] - Z[:, 0]); n0 = np.cross(l[2][:, 1] - l[2][:, 0], l[2][:, 2] - l[2][:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; n0 /= np.maximum(np.linalg.norm(n0, axis=1), 1e-9)[:, None]; N = l[3] + (n - n0)[:, None]; o.append((l[0], l[1], Z, N, l[4], l[5]))
    return o
if __name__ == '__main__':
    V, cas, f = sys.argv[1:4]; v = [float(x) for x in sys.argv[4:]]; L = scene(V, cas)
    for k in range(0, len(v), 7): G.image(V, L, f.replace('.png', '_%d.png' % (k//7)), v[k:k+3], v[k+3:k+6], v[k+6], 1000)
