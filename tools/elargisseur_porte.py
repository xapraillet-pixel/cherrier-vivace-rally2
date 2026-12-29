# Elargisseur arriere coupe au bord de la porte : ce qui recouvre la porte s'ouvre avec elle, le reste tient a la caisse (comme la piece du jeu, en deux morceaux). A poser apres interieur_blanc.pose.
#   python Outils/elargisseur_porte.py <vivace assemble>     jamais sur Mod/
import os, sys, re, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); BAS = .30
def bord(D):                                                                              # y du bord arriere de la porte selon la hauteur
    z = np.arange(BAS, .96, .005); y = np.full(len(z), -9.)
    for a, b in ((0, 1), (1, 2), (2, 0)):
        A, B = D[:, a], D[:, b]
        for i, h in enumerate(z):
            m = (A[:, 2] - h)*(B[:, 2] - h) <= 0; m &= abs(A[:, 2] - B[:, 2]) > 1e-9
            if m.any(): t = (h - A[m, 2])/(B[m, 2] - A[m, 2]); y[i] = max(y[i], (A[m, 1] + t*(B[m, 1] - A[m, 1])).max())
    return z, y
def coupe(T, d):                                                                          # triangles (sommets a colonnes interpolables) coupes la ou d = 0 : devant (d < 0), derriere
    av, ar = [], []
    for t, e in zip(T, d):
        if (e <= 1e-5).all(): av.append(t); continue
        if (e >= -1e-5).all(): ar.append(t); continue
        for sg, L in ((-1, av), (1, ar)):
            p = []
            for i in range(3):
                j = (i + 1) % 3
                if e[i]*sg >= 0: p.append(t[i])
                if e[i]*e[j] < 0: k = e[i]/(e[i] - e[j]); p.append(t[i] + k*(t[j] - t[i]))
            for k in range(1, len(p) - 1): L.append(np.array((p[0], p[k], p[k + 1])))
    return np.array(av).reshape(-1, 3, T.shape[2]), np.array(ar).reshape(-1, 3, T.shape[2])
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import voir_jeu as G, dae_outils as DO; f = V + '/cherrier_rally2_panels.dae'; d = G.Dae(f); t = open(f, encoding='utf8').read()
    for s in ('RL', 'RR'):
        n, p = 'cherrier_rally2_fender_flare_' + s, 'cherrier_rally2_door_' + s; z, y = bord(np.concatenate([q[0] for q in d.lit(p).values()])); md = d.lit(p)
        for mat, (P, N, U, U2) in d.lit(n).items():
            T = np.concatenate((P, N, U, U2), 2); e = np.where(P[..., 2] < BAS, 1., P[..., 1] - np.interp(P[..., 2], z, y) - .002); av, ar = coupe(T, e)
            if not len(av): continue
            assert mat in md, (mat, list(md)); a = t.index('<geometry id="%s-mesh"' % n); b = t.index('</geometry>', a); g = t[a:b]
            m = next(m for m in re.finditer(r'(<triangles[^>]*material="([^"]*)"[^>]*count=")(\d+)("[^>]*>.*?<p>)[^<]*(</p>)', g, re.S) if re.sub(r'-material$', '', m[2]) == mat); q = re.search(r'<p>([^<]*)</p>', m[0])[1].split(); k = len(q)//int(m[3])
            g = g[:m.start()] + m[1] + '1' + m[4] + ' '.join(q[:k]) + m[5] + g[m.end():]; t = t[:a] + g + t[b:]          # garde un triangle, remplace ensuite par la vraie liste
            garde = np.concatenate((P[0], N[0], U[0], U2[0]), 1); ar = np.array([x for x in ar if abs(x - garde).max() > 1e-7]) if (abs(ar - garde).max((1, 2)) < 1e-7).any() else ar
            assert (e[0] >= 0).all(), 'le triangle garde doit rester a la caisse'
            for nom, L in ((n, ar), (p, av)):
                S = L.reshape(-1, T.shape[2]); X, i = np.unique(S.round(6), axis=0, return_inverse=True); t = DO.ajoute(t, nom, mat, X[:, :3], X[:, 3:6], X[:, 6:8], i.ravel().reshape(-1, 3), X[:, 8:10])
            print('elargisseur %s : %d triangles restent a la caisse, %d suivent la porte (%d avant coupe)' % (s, len(ar) + 1, len(av), len(P)))
    open(f, 'w', encoding='utf8', newline='\n').write(t)
if __name__ == '__main__': poser(sys.argv[1])
