# Gabarit a plat : profil, face, dos, dessus, 1 000 points par metre -> D:/rallye2_livree/gabarit_<vue>.npz     python Outils/livree_gabarit.py
# Chaque point garde sa piece et sa position sur la voiture : on peut y colorier une livree en quelques secondes, avec le meme dessin que la planche du jeu.
import numpy as np
from PIL import Image
T = 'D:/rallye2_livree/'; R = 1000
VUES = {'profil': (lambda p: (p[..., 1], p[..., 2], p[..., 0]), (-2.35, 2.35, -.02, 1.62)), 'face': (lambda p: (p[..., 0], p[..., 2], -p[..., 1]), (-1.08, 1.08, -.02, 1.62)),
        'dos': (lambda p: (-p[..., 0], p[..., 2], p[..., 1]), (-1.08, 1.08, -.02, 1.62)), 'dessus': (lambda p: (p[..., 1], p[..., 0], p[..., 2]), (-2.35, 2.35, -1.08, 1.08))}
def genre(n, m):                                                                          # 1 peinture, 2 vitre, 3 sombre, 4 jante, 5 pneu, 6 phare, 7 feu, 8 prise d'air
    if m in ('glass_invisible', 'glass_cracks', 'generic_race_decals', 'vivace_logo', 'cherrier_rally2_banner') or 'antenna' in n: return 0
    if m == 'vivace': return 1
    if 'headlight' in n: return 6
    if 'taillight' in n or 'chmsl' in m: return 7
    if 'glass' in m: return 2
    return 4 if 'wheel_27' in m else 5 if 'tire' in m else 8 if 'roofscoop' in n else 3
if __name__ == '__main__':
    Z = np.load(T + 'scene.npz'); C = np.asarray(Image.open(T + 'tex/vivace_main_c.data.png').convert('L')); noms = []
    for v, (f, (x0, x1, z0, z1)) in VUES.items():
        w, h = int((x1 - x0)*R), int((z1 - z0)*R); D = np.full((h, w), -99., np.float32); G = np.zeros((h, w), np.uint8); I = np.zeros((h, w), np.uint8); P = np.zeros((h, w, 3), np.float32); N = np.zeros((h, w, 3), np.float32)
        for k in Z.files:
            if k[-2:] != '|p': continue
            _, n, m, _, _ = k.split('|'); g = genre(n, m)
            if not g: continue
            if n not in noms: noms.append(n)
            q = Z[k].reshape(-1, 3, 3).astype(float); nn = Z[k[:-1] + 'n'].reshape(-1, 3, 3); uu = Z[k[:-1] + 'u'].reshape(-1, 3, 2); X, Y, E = f(q); X = (X - x0)*R; Y = (z1 - Y)*R
            for t in range(len(q)):
                a, b, e = X[t], Y[t], E[t]; d = (a[1] - a[0])*(b[2] - b[0]) - (b[1] - b[0])*(a[2] - a[0])
                if abs(d) < .05: continue
                i0, i1, j0, j1 = max(int(a.min()), 0), min(int(a.max()) + 2, w), max(int(b.min()), 0), min(int(b.max()) + 2, h)
                if i1 <= i0 or j1 <= j0: continue
                yy, xx = np.mgrid[j0:j1, i0:i1]; fx, fy = xx + .5 - a[0], yy + .5 - b[0]; b1 = (fx*(b[2] - b[0]) - fy*(a[2] - a[0]))/d; b2 = (fy*(a[1] - a[0]) - fx*(b[1] - b[0]))/d; z = e[0] + b1*(e[1] - e[0]) + b2*(e[2] - e[0]); M = (b1 >= -1e-3) & (b2 >= -1e-3) & (b1 + b2 <= 1.001) & (z > D[j0:j1, i0:i1])
                if not M.any(): continue
                y, x = yy[M], xx[M]; p1, p2 = b1[M][:, None], b2[M][:, None]; D[y, x] = z[M]; I[y, x] = noms.index(n) + 1; P[y, x] = q[t, 0] + p1*(q[t, 1] - q[t, 0]) + p2*(q[t, 2] - q[t, 0]); N[y, x] = nn[t, 0] + p1*(nn[t, 1] - nn[t, 0]) + p2*(nn[t, 2] - nn[t, 0])
                if g == 1: u = uu[t, 0] + p1*(uu[t, 1] - uu[t, 0]) + p2*(uu[t, 2] - uu[t, 0]); G[y, x] = np.where(C[((1 - u[:, 1] % 1)*C.shape[0]).astype(int) % C.shape[0], (u[:, 0] % 1*C.shape[1]).astype(int) % C.shape[1]] > 100, 1, 3)
                else: G[y, x] = g
        N /= np.maximum(np.linalg.norm(N, axis=2), 1e-6)[..., None]; np.savez(T + 'gabarit_%s.npz' % v, D=D, G=G, I=I, P=P, N=N, noms=np.array(noms)); print(v, w, h)
