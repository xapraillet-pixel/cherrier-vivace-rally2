# Fond plat ferme jusqu'aux bas de caisse (le pilote d'essai, 29/12/2026 : ecart, carrosserie visible entre les deux) : lisiere de 2 cm et quatre coins. 40 triangles, meme planche de texture.   python Outils/dessous_lots.py <vivace assemble>
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import dae_outils as DO, voir_jeu as G
MAT = 'cherrier_rally2_underbody'; NOM = 'cherrier_rally2_underbody_guard_floor'; ZB = .1865
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    f = next(p for p in (V + '/cherrier_rally2_underbody.dae', *(V + '/' + x for x in os.listdir(V) if x.endswith('.dae'))) if os.path.exists(p) and 'id="%s-mesh"' % NOM in open(p, encoding='utf8').read()); q = G.Dae(f).lit(NOM)[MAT]; T, U, U2 = q[0], q[2], q[3]; pl = abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]) > 1e-4
    def uv(x, y):                                                                         # couleur du composite uni, entre les deux baguettes du plancher
        for i in np.flatnonzero(pl): 
            A = np.c_[T[i][:, :2], np.ones(3)]; b = np.linalg.solve(A.T, (x, y, 1))
            if (b > -1e-6).all(): return b @ U[i], b @ U2[i]
        raise SystemExit('hors du plancher %s' % ((x, y),))
    P, N, U0, U1, F = [], [], [], [], []
    def face(L, s, ox, oy, kx=.8):                                                        # L : contour (x, y, z) cote gauche, convexe ; ox, oy : ou prendre la matiere
        n0 = len(P); L = np.array(L, float); c = L.mean(0)
        for x, y, z in L: a, b = uv(s*(.465 + (x - c[0])*kx), oy + (y - c[1])*kx); P.append((s*x, y, z)); N.append((0, 0, -1)); U0.append(a); U1.append(b)
        for i in range(1, len(L) - 1):
            t = [0, i, i + 1]; v = [np.array(P[n0 + k]) for k in t]; F.append([n0 + k for k in (t if np.cross(v[1] - v[0], v[2] - v[0])[2] < 0 else t[::-1])])
    XB = .828                                                                             # sous le bord du bas de caisse, qui commence a .814
    for s in (1, -1):
        for a, b in ((-.62, -.02), (-.02, .60)): face([(.758, a, ZB), (.758, b, ZB), (XB, b, ZB + .0055), (XB, a, ZB + .0055)], s, 0, -.30 if a < -.3 else .27, .75)
        face([(.758, -.62, ZB), (.730, -.70, ZB), (.512, -.90, ZB), (.512, -.925, ZB), (XB, -.925, ZB + .0055), (XB, -.62, ZB + .0055)], s, 0, -.30, .62); face([(.758, .60, ZB), (.425, .90, ZB), (.425, .945, ZB), (XB, .945, ZB + .0055), (XB, .60, ZB + .0055)], s, 0, .27, .58)
    t = open(f, encoding='utf8').read(); t = DO.ajoute(t, NOM, MAT, P, N, U0, F, U1); open(f, 'w', encoding='utf8', newline='\n').write(t); print('fond plat ferme : %d triangles' % len(F), os.path.basename(f))
if __name__ == '__main__': poser(sys.argv[1])
