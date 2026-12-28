# Planche finale de l'habitacle : cuisson + motifs -> 3D/textures_hab/*.png     python Outils/hab_textures.py
import sys, os, pickle, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B
TMP = 'D:/rallye2_hab/'; OUT = os.path.join(I, '..', '3D', 'textures_hab'); os.makedirs(OUT, exist_ok=True); L = lambda n: np.load(TMP + 'cuit_%s.npy' % n)
col, rmi, nm, a1, a2 = L('couleur'), L('rmi'), L('relief')*2 - 1, L('ombre_detail')[:, :, 0], L('ombre_montee')[:, :, 0]; PX = len(col); C = np.load(TMP + 'cartes.npy'); NM = list(B.MAT); idx = np.rint(rmi[:, :, 2]*64).astype(int); rough, metal = rmi[:, :, 0].copy(), rmi[:, :, 1].copy()
# signes plats : dessines ici, a la resolution de la planche, bord lisse (16 mesures par pixel)
SGN = np.load(os.path.join(I, '..', '3D', 'hab_signes.npz')); q4 = (np.arange(4) + .5)/4
for T, P, S in pickle.load(open(TMP + 'signes.pkl', 'rb')):
    for m, nom, o, x, y, haut in S:
        M = SGN['gris_' + nom].astype(float)/255; h, w = M.shape; A_ = np.zeros((PX, PX), np.float32); z = np.cross(x, y)
        for t, p in zip(T, P):
            n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n); E = np.column_stack((p[1] - p[0], p[2] - p[0])); de = np.linalg.det(E)
            if n @ z < .5 or abs((t - o) @ z).min() > .006 or abs(de) < 1e-6: continue
            a, b = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(p.max(0)).astype(int) + 1, PX); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]]; F_ = np.linalg.inv(E); r = np.zeros(xx.shape)
            for i in q4:
                for j in q4:
                    g = np.stack((xx + i - p[0, 0], yy + j - p[0, 1]), -1) @ F_.T; X3 = t[0] - o + g[..., :1]*(t[1] - t[0]) + g[..., 1:]*(t[2] - t[0]); u, v = (X3 @ x)*h/haut + w/2 - .5, h/2 - (X3 @ y)*h/haut - .5; u0, v0 = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - u0, v - v0
                    k = lambda a_, b_: np.where((a_ >= 0) & (a_ < h) & (b_ >= 0) & (b_ < w), M[np.clip(a_, 0, h - 1), np.clip(b_, 0, w - 1)], 0); r += (k(v0, u0)*(1 - fu) + k(v0, u0 + 1)*fu)*(1 - fv) + (k(v0 + 1, u0)*(1 - fu) + k(v0 + 1, u0 + 1)*fu)*fv
            g = np.stack((xx + .5 - p[0, 0], yy + .5 - p[0, 1]), -1) @ F_.T; ma = 1.5*np.abs(F_).sum(1).max(); ok = (g[..., 0] > -ma) & (g[..., 1] > -ma) & (g.sum(-1) < 1 + ma); s = np.s_[a[1]:b[1], a[0]:b[0]]; A_[s] = np.maximum(A_[s], r/16*ok)
        assert A_.max() > .3, ('signe absent de la planche', nom); ma_ = B.MAT[m]; col = col*(1 - A_[..., None]) + np.array(ma_[0])*A_[..., None]; rough = rough*(1 - A_) + ma_[2]*A_; metal = metal*(1 - A_) + ma_[1]*A_
rng = np.random.default_rng(7)
def bruit(s): a = np.asarray(Image.fromarray((rng.random((PX, PX))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), float); a = a - a.mean(); return a/max(a.std(), 1e-6)
fin, moyen, gros = bruit(.7), bruit(2.2), bruit(14); file = lambda a, ax: (lambda c: (lambda z: (z - z.mean())/z.std())(np.roll(c, -20, ax) - np.roll(c, 21, ax)))(np.cumsum(a, ax)); filv, filu = file(fin, 0), file(fin, 1); H = np.zeros((PX, PX)); mul = np.ones((PX, PX)); teinte = np.ones((PX, PX, 3)); dr = np.zeros((PX, PX)); bord = np.ones((PX, PX), bool)
tri = lambda t: 1 - np.abs((t % 1)*2 - 1)
for k, x, y, w, h, rot, d, m, tu, tv in C:                                                # coordonnees en mm sur la piece : u autour, v le long
    x, y, w, h = int(x), int(y), int(w), int(h); s = np.s_[y:min(y+h, PX), x:min(x+w, PX)]; yy, xx = np.mgrid[s]; px, py = (xx - x - 3 + .5)/d*1000, (yy - y - 3 + .5)/d*1000; u, v = (py, tu*1000 - px) if False else ((py, tu*0 + px) if rot else (px, py)); mm = d/1000; M = idx[s]; bord[s] = False; bord[y:y+2, x:x+w] = bord[y:y+h, x:x+2] = True
    for i in np.unique(M):
        if i >= len(NM): continue
        mo = B.MAT[NM[i]][3]; K = M == i; f = np.ones(K.shape); e = np.zeros(K.shape); r = np.zeros(K.shape)
        if mo in ('daim', 'tissu', 'maille', 'mousse', 'carbone'): f = 1 + (.03 if mo == 'carbone' else .075)*gros[s] + .02*moyen[s]; r = .015*gros[s]      # le grain fin vient des matieres repetees
        elif mo == 'tresse': p = 3.0; a, b = tri((u + v)/p), tri((u - v)/p); ch = np.floor((u + v)/p + .5) % 2 == np.floor((u - v)/p + .5) % 2; f = np.where(ch, .5 + .9*a, .35 + .7*b); e = np.where(ch, a, b)*.35
        elif mo == 'sangle':                                                             # trame en chevrons, lisieres plus claires
            la, lo = (u, v) if tu < tv else (v, u); g = min(tu, tv)*1000; c = tri((lo + 1.2*np.abs((la % 9.) - 4.5))/3.4); z = 1/max(1, 1.1/max(d/1000*1.7, .01)); f = (.80 + .42*c*z)*(1 + .05*moyen[s]); e = .16*c; r = .04*gros[s]
        elif mo == 'cuir': e = .10*np.clip(moyen[s], -1.5, 1.5); f = 1 + .05*moyen[s] + .05*gros[s]; r = .05*moyen[s]
        elif mo == 'fonte': e = .035*fin[s] + .07*moyen[s]; f = 1 + .035*moyen[s]; r = .035*moyen[s]
        elif mo == 'brosse':                                                             # alu brosse dans la longueur, marque par les semelles : terre sechee par plaques, rayures
            z = (filv if (tu < tv) != bool(rot) else filu)[s]; te = np.clip(.9*gros[s] + .35*moyen[s] - .25, 0, 1.6)*.42; f = (1 + .055*z + .02*fin[s])*(1 - te); r = .05*z + .55*te; e = .010*z; teinte[s] = np.where(K[..., None], 1 + te[..., None]*np.array([.20, .02, -.20]), teinte[s])
        elif mo == 'grain': e = .005*fin[s]; f = 1 + .05*fin[s] + .04*gros[s]; r = .03*moyen[s] + .02*gros[s]
        else: r = .035*gros[s] + .015*moyen[s]; f = 1 + .03*gros[s]
        H[s] = np.where(K, e*mm, H[s]); mul[s] = np.where(K, f, mul[s]); dr[s] = np.where(K, r, dr[s])
gy, gx = np.gradient(H); saut = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, -1, 0) != idx) | (np.roll(idx, 1, 1) != idx) | (np.roll(idx, -1, 1) != idx) | bord; gx[saut] = gy[saut] = 0
z = np.maximum(nm[:, :, 2], .05); n = np.stack((nm[:, :, 0]/z - np.clip(gx, -1.2, 1.2), nm[:, :, 1]/z - np.clip(gy, -1.2, 1.2), np.ones((PX, PX))), -1); n /= np.linalg.norm(n, axis=2)[:, :, None]
floue = lambda a, s: np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((PX//s, PX//s), Image.BOX).resize((PX, PX), Image.BICUBIC))
c = np.clip(col, 0, 1)*mul[..., None]*teinte; a1 = np.clip((a1 - .08)/.72, 0, 1); ao = a1*np.clip(a2*1.15, .15, 1); c = c*(.75 + .25*a1)[..., None]
rg = np.clip(rough + dr + .10*(1 - ao), .06, 1); srgb = np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, 1)**(1/2.4) - .055)
def sauve(nom, a): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'cherrier_rally2_cockpit_%s.png' % nom))
sauve('b.color', srgb); sauve('nm.normal', n*.5 + .5); sauve('r.data', rg); sauve('m.data', np.clip(metal, 0, 1)); sauve('ao.data', ao); print('planche', PX, 'px ecrite')
