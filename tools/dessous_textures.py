# Planche finale -> 3D/textures_dessous/*.png     python Outils/dessous_textures.py
import sys, os, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import dessous_modele as B
TMP = 'D:/rallye2_tmp_dessous/'; OUT = os.path.join(I, '..', '3D', 'textures_dessous'); os.makedirs(OUT, exist_ok=True); L = lambda n: np.load(TMP + 'cuit_%s.npy' % n)
col, rmi, nm, a1, a2 = L('couleur'), L('rmi'), L('relief')*2 - 1, L('ombre_detail')[:, :, 0], L('ombre_montee')[:, :, 0]; PX = len(col); C = np.load(TMP + 'cartes.npy'); DE = json.load(open(TMP + 'decors.json')); NM = list(B.MAT); idx = np.rint(rmi[:, :, 2]*64).astype(int); rough, metal = rmi[:, :, 0].copy(), rmi[:, :, 1].copy()
rng = np.random.default_rng(11); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, 1)**(1/2.4) - .055); lin = lambda c: np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def bruit(s, n=PX): a = np.asarray(Image.fromarray((rng.random((n, n))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), float); a = a - a.mean(); return a/max(a.std(), 1e-6)
def bruit_rep(s, n): f = np.fft.fft2(rng.standard_normal((n, n))); k = np.fft.fftfreq(n)*n; g = np.exp(-(k[:, None]**2 + k[None]**2)*(np.pi*s/n)**2*2); a = np.fft.ifft2(f*g).real; return (a - a.mean())/a.std()   # se repete sans raccord
# --- motifs
fin, moyen, gros = bruit(.7), bruit(2.2), bruit(14); H = np.zeros((PX, PX)); mul = np.ones((PX, PX)); dr = np.zeros((PX, PX)); bord = np.ones((PX, PX), bool); tri = lambda t: 1 - np.abs((t % 1)*2 - 1)
for (k, x, y, w, h, rot, d, m, tu, tv), de in zip(C, DE):
    x, y, w, h = int(x), int(y), int(w), int(h); s = np.s_[y:min(y+h, PX), x:min(x+w, PX)]; yy, xx = np.mgrid[s]; px, py = (xx - x - 3 + .5)/d*1000, (yy - y - 3 + .5)/d*1000; u, v = (py, px) if rot else (px, py); mm = d/1000; M = idx[s]; bord[s] = False; bord[y:y+2, x:x+w] = bord[y:y+h, x:x+2] = True
    for i in np.unique(M):
        if i >= len(NM): continue
        mo = B.MAT[NM[i]][3]; K = M == i; f = np.ones(K.shape); e = np.zeros(K.shape); r = np.zeros(K.shape)
        if mo == 'carbone': w_ = ((np.floor(u/2) + np.floor(v/2)) % 4) < 2; f = np.where(w_, 1.45, .62)*(1 + .06*fin[s]); r = np.where(w_, -.02, .05)
        elif mo == 'brosse':                                                              # alu lamine : traits fins dans le sens de la route, rayures et choc de pierres
            t = np.asarray(Image.fromarray((rng.random(K.shape)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), float); ax = 0 if not rot else 1; n_ = 90; a_ = sum(np.roll(t, i, ax) for i in range(-n_, n_ + 1))/(2*n_ + 1); a_ = (a_ - a_.mean())/max(a_.std(), 1e-6); ra = np.clip(a_ - 1.9, 0, 1.5); f = .66*(1 + .045*a_)*(1 + .012*gros[s])*(1 + .30*ra); r = .03*a_ + .012*gros[s] - .08*ra; e = -.05*ra
        elif mo == 'tisse': w_ = ((np.floor(u/1.6) + np.floor(v/1.6)) % 2) < 1; f = np.where(w_, 1.12, .88)*(1 + .05*gros[s])*(1 + .25*np.clip(moyen[s] - 2.3, 0, 1)); r = np.where(w_, -.03, .03) + .04*gros[s]; e = np.where(w_, .018, -.018)
        elif mo == 'grain': e = .030*fin[s]; f = 1 + .05*fin[s]; r = .03*moyen[s]
        else: r = .02*gros[s]; f = 1 + .02*gros[s]
        H[s] = np.where(K, e*mm, H[s]); mul[s] = np.where(K, f, mul[s]); dr[s] = np.where(K, r, dr[s])
gy, gx = np.gradient(H); saut = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, -1, 0) != idx) | (np.roll(idx, 1, 1) != idx) | (np.roll(idx, -1, 1) != idx) | bord; gx[saut] = gy[saut] = 0
z = np.maximum(nm[:, :, 2], .05); n = np.stack((nm[:, :, 0]/z - np.clip(gx, -1.2, 1.2), nm[:, :, 1]/z - np.clip(gy, -1.2, 1.2), np.ones((PX, PX))), -1); n /= np.linalg.norm(n, axis=2)[:, :, None]
ao = np.clip(a1, 0, 1)**1.1*np.clip(a2*1.12, .12, 1); c = np.clip(col, 0, 1)*mul[..., None]*(.82 + .18*np.clip(a1, 0, 1))[..., None]; rg = np.clip(rough + dr + .10*(1 - ao), .06, 1)
def sauve(nom, a): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'cherrier_rally2_%s.png' % nom))
sauve('underbody_b.color', srgb(c)); sauve('underbody_nm.normal', n*.5 + .5); sauve('underbody_r.data', rg); sauve('underbody_m.data', np.clip(metal, 0, 1)); sauve('underbody_ao.data', ao)
print('planche', PX, 'px ecrite')
