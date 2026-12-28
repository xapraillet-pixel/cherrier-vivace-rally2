# Vue de dessous sans Blender : hauteur du point le plus bas et piece touchee, tous les 4 mm.   python Outils/dessous_carte.py [sans les protections : nu]
import sys, numpy as np
from PIL import Image, ImageDraw
def carte(T, pas=.004, X=(-1.02, 1.02), Y=(-2.3, 2.25)):                                   # T : dict nom -> triangles (n,3,3)
    W, H = int((X[1] - X[0])/pas), int((Y[1] - Y[0])/pas); Z = np.full((H, W), 9.); I = np.full((H, W), -1); noms = list(T)
    for q, n in enumerate(noms):
        for t in T[n]:
            u = (t[:, 0] - X[0])/pas; v = (t[:, 1] - Y[0])/pas; a, b, c, d = max(int(u.min()), 0), min(int(u.max()) + 2, W), max(int(v.min()), 0), min(int(v.max()) + 2, H)
            if a >= b or c >= d: continue
            D = (u[1] - u[0])*(v[2] - v[0]) - (u[2] - u[0])*(v[1] - v[0])
            if abs(D) < 1e-9: continue
            x, y = np.meshgrid(np.arange(a, b) + .5, np.arange(c, d) + .5); s = ((x - u[0])*(v[2] - v[0]) - (u[2] - u[0])*(y - v[0]))/D; r = ((u[1] - u[0])*(y - v[0]) - (x - u[0])*(v[1] - v[0]))/D
            z = np.where((s >= -1e-6) & (r >= -1e-6) & (s + r <= 1 + 1e-6), t[0, 2] + s*(t[1, 2] - t[0, 2]) + r*(t[2, 2] - t[0, 2]), 9.); m = z < Z[c:d, a:b]; Z[c:d, a:b][m] = z[m]; I[c:d, a:b][m] = q
    return Z, I, noms
def scene(sauf=()):
    V = np.load('D:/rallye2_hab/scene.npz'); o = {}
    for k in V.files:
        n = k.split('|')[1]
        if k.endswith('|p') and not n.startswith(sauf): o.setdefault(n, []).append(V[k].reshape(-1, 3, 3))
    return {k: np.concatenate(v) for k, v in o.items()}
if __name__ == '__main__':
    nu = 'nu' in sys.argv; Z, I, N = carte(scene(('vivace_skidplate', 'vivace_underbody_cover') if nu else ())); g = np.random.default_rng(3); C = g.integers(70, 255, (len(N) + 1, 3)); C[-1] = 20
    s = np.clip(1.25 - (Z - .13)/.35, .3, 1.2); im = Image.fromarray(np.clip(C[I]*s[..., None], 0, 255).astype('uint8')); d = ImageDraw.Draw(im); H, W = I.shape
    for q in range(len(N)):
        m = I == q
        if m.sum() > 350: y, x = np.nonzero(m); j = np.argmin(abs(x - np.median(x)) + abs(y - np.median(y))); d.text((x[j] - 30, y[j]), N[q].replace('vivace_', '')[:18] + ' %.0f' % (np.median(Z[m])*1000), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    for y in np.arange(-2, 2.2, .5): d.text((2, (y + 2.3)/.004 - 6), 'y%.1f' % y, fill=(255, 255, 0))
    im.save('D:/rallye2_tmp_dash/dessous%s.png' % ('_nu' if nu else ''))
