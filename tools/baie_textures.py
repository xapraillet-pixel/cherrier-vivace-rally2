# Planche finale de la baie moteur : cuisson + motifs (carbone, tresse, fonte, ailettes...) -> 3D/textures_moteur/*.png     python Outils/baie_textures.py
import sys, os, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import baie_moteur as B
TMP = 'D:/rallye2_tmp/'; OUT = os.path.join(I, '..', '3D', 'textures_moteur'); os.makedirs(OUT, exist_ok=True); L = lambda n: np.load(TMP + 'cuit_%s.npy' % n)
col, rmi, nm, a1, a2 = L('couleur'), L('rmi'), L('relief')*2 - 1, L('ombre_detail')[:, :, 0], L('ombre_montee')[:, :, 0]; PX = len(col); C = np.load(TMP + 'cartes.npy'); NM = list(B.MAT); idx = np.rint(rmi[:, :, 2]*64).astype(int); rough, metal = rmi[:, :, 0].copy(), rmi[:, :, 1].copy()
rng = np.random.default_rng(7)
def bruit(s): a = np.asarray(Image.fromarray((rng.random((PX, PX))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), float); a = a - a.mean(); return a/max(a.std(), 1e-6)
fin, moyen, gros, moyen2 = bruit(.7), bruit(2.2), bruit(14), bruit(34); H = np.zeros((PX, PX)); mul = np.ones((PX, PX)); teinte = np.ones((PX, PX, 3)); dr = np.zeros((PX, PX)); bord = np.ones((PX, PX), bool)
tri = lambda t: 1 - np.abs((t % 1)*2 - 1)
def facettes(u, v, pas, g):                                                                # tole froissee : pans plats et plis nets, sans repetition (difference de deux pavages de Voronoi)
    R = np.random.default_rng(int(g)).random((2, 256, 256, 2)); D = []
    for c in (0, 1):
        i, j = np.floor(u/pas).astype(int), np.floor(v/pas).astype(int); d = np.full(u.shape, 1e9)
        for a in (-2, -1, 0, 1, 2):
            for b in (-2, -1, 0, 1, 2): P = R[c, (i + a) % 256, (j + b) % 256]; d = np.minimum(d, (u - (i + a + P[..., 0])*pas)**2 + (v - (j + b + P[..., 1])*pas)**2)
        D.append(d)
    return (D[0] - D[1])/(2*pas)
for k, x, y, w, h, rot, d, m, tu, tv in C:                                                # coordonnees en mm sur la piece : u autour, v le long
    x, y, w, h = int(x), int(y), int(w), int(h); s = np.s_[y:min(y+h, PX), x:min(x+w, PX)]; yy, xx = np.mgrid[s]; px, py = (xx - x - 3 + .5)/d*1000, (yy - y - 3 + .5)/d*1000; u, v = (py, tu*1000 - px) if False else ((py, tu*0 + px) if rot else (px, py)); mm = d/1000; M = idx[s]; bord[s] = False; bord[y:y+2, x:x+w] = bord[y:y+h, x:x+2] = True
    for i in np.unique(M):
        if i >= len(NM): continue
        mo = B.MAT[NM[i]][3]; K = M == i; f = np.ones(K.shape); e = np.zeros(K.shape); r = np.zeros(K.shape)
        if mo == 'carbone': p = 4.2; a, b = np.floor(u/p), np.floor(v/p); ch = ((a + b) % 4) < 2; f = np.where(ch, .55 + 1.15*tri(v/p/1. + .0)*.6 + .35*tri(u/p), .28 + .5*tri(u/p)); e = np.where(ch, tri(u/p), tri(v/p))*.10; r = np.where(ch, 0, .05)
        elif mo == 'tresse': p = 3.0; a, b = tri((u + v)/p), tri((u - v)/p); ch = np.floor((u + v)/p + .5) % 2 == np.floor((u - v)/p + .5) % 2; f = np.where(ch, .5 + .9*a, .35 + .7*b); e = np.where(ch, a, b)*.35
        elif mo == 'tissu': p = 3.2; ch = (np.floor(u/p) + np.floor(v/p)) % 2 == 0; f = np.where(ch, .55 + .8*tri(u/p), .5 + .7*tri(v/p)); e = np.where(ch, tri(u/p), tri(v/p))*.3
        elif mo == 'gaine': f = .75 + .5*tri((u + v)/2.4)*tri((u - v)/2.4); e = tri((u + v)/2.4)*.15
        elif mo == 'ailettes': tb = (v % 9.0) < 1.9; z = np.abs(((u + 1.6*np.sign(tri(v/9.0) - .5)) % 2.6)/1.3 - 1); f = np.where(tb, 2.6, .16 + 1.15*z); e = np.where(tb, 1.1, .5*z); r = np.where(tb, -.05, .1)
        elif mo == 'ecran': p = 7.; ro = p*.866; q = np.floor(v/ro); a = (u + p/2*(q % 2)) % p - p/2; b = v % ro - ro/2; t = np.hypot(a, b); tr = np.clip((1.9 - t)*mm + .5, 0, 1); f = (1 - tr)*(1 - .25*np.exp(-np.maximum(t - 1.9, 0)**2)) + tr*.03; e = -.8*np.clip(2.4 - t, 0, 1); r = tr*.4
        elif mo == 'feuille':                                                             # feuille alu collee : grands plis tendus, froissures nettes, zones lisses ; suie seulement au fond des plis
            a, b, c3 = facettes(u, v*1.5, 34, 11 + k), facettes(u*.94 + v*.34, v*.94 - u*.34, 12, 12 + k), facettes(u*.8 + v*.6, v*.8 - u*.6, 4.6, 13 + k); z = np.clip(.62 + .5*gros[s], .12, 1.25); e = .13*a + .11*b*z + .085*c3*z + .05*moyen[s]; cr = np.clip(-(b/3.4 + c3/1.7) - .25, 0, 1)*z; f = 1 - .30*cr - .10*np.clip(moyen2[s] - .4, 0, 1.5); r = .10*cr + .05*np.clip(gros[s], -1, 2) + .05*np.clip(moyen2[s], 0, 2)
        elif mo == 'gaufre':                                                              # tole gaufree : bosses et creux en quinconce de 5,5 mm, bosselee, bleuie par la chaleur
            p = 5.5; a, b = np.sin(np.pi*(u + v)/p/1.414), np.sin(np.pi*(u - v)/p/1.414); g = a*b; w = facettes(u, v, 26, 21 + k); e = .62*np.sign(g)*np.abs(g)**.8 + .10*w; cr = np.clip(-g, 0, 1); f = 1 + .16*g - .34*cr*np.clip(.6 + .4*gros[s], 0, 1.4) + .04*fin[s]; r = .03*gros[s] + .13*cr + .02*fin[s]
            if NM[i] == 'gaufreor': h = np.clip(.5 + .45*np.asarray(moyen2[s]), 0, 1)[..., None]; teinte[s] = np.where(K[..., None], (1 - h)*np.array([1.16, 1.02, .80]) + h*np.array([.80, .80, 1.02]), teinte[s])
        elif mo == 'fonte': e = .035*fin[s] + .07*moyen[s]; f = 1 + .035*moyen[s]; r = .035*moyen[s]
        elif mo == 'grain': e = .014*fin[s]; f = 1 + .04*fin[s]; r = .012*gros[s]
        elif mo == 'chauffe': t = (v/max(tv*1000, 1)); g = .5 + .5*np.sin(t*17 + .35*gros[s] + k); teinte[s] = np.where(K[..., None], (1 - g)[..., None]*np.array([1.12, 1.0, .86]) + g[..., None]*np.array([.86, .84, 1.02]), teinte[s]); e = .02*fin[s]; r = .04*gros[s]*.5
        else: r = .02*gros[s]; f = 1 + .02*gros[s]
        H[s] = np.where(K, e*mm, H[s]); mul[s] = np.where(K, f, mul[s]); dr[s] = np.where(K, r, dr[s])
gy, gx = np.gradient(H); saut = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, -1, 0) != idx) | (np.roll(idx, 1, 1) != idx) | (np.roll(idx, -1, 1) != idx) | bord; gx[saut] = gy[saut] = 0
z = np.maximum(nm[:, :, 2], .05); n = np.stack((nm[:, :, 0]/z - np.clip(gx, -1.2, 1.2), nm[:, :, 1]/z - np.clip(gy, -1.2, 1.2), np.ones((PX, PX))), -1); n /= np.linalg.norm(n, axis=2)[:, :, None]
floue = lambda a, s: np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((PX//s, PX//s), Image.BOX).resize((PX, PX), Image.BICUBIC))
c = np.clip(col, 0, 1)*mul[..., None]*teinte; a1 = np.clip((a1 - .08)/.72, 0, 1); ao = a1*np.clip(a2*1.15, .15, 1); ao = np.where(np.isin(idx, [NM.index(m) for m in ('feuille', 'gaufrearg', 'gaufreor')]), np.maximum(ao, .55 + .45*ao), ao); c = c*(.75 + .25*a1)[..., None]
k = np.s_[int(.7925*PX):int(.8515*PX), int(.5495*PX):int(.6025*PX)]; ao[k] = ao[k].mean()   # carreau de grille repete sur le radiateur et l'echangeur : une ombre en degrade y fait un damier
rg = np.clip(rough + dr + .10*(1 - ao), .06, 1); srgb = np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, 1)**(1/2.4) - .055)
def sauve(nom, a, t=0): i = Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)); (i.resize((t, t), Image.BOX) if t else i).save(os.path.join(OUT, 'cherrier_rally2_engine_%s.png' % nom))
sauve('b.color', srgb); sauve('nm.normal', n*.5 + .5); sauve('r.data', rg); sauve('m.data', np.clip(metal, 0, 1), 1024)      # la carte metal n'a que des grands aplats : 1 024 suffit
Image.fromarray(np.clip(np.rint(metal[::-1]*255), 0, 255).astype(np.uint8)).save(TMP + 'metal_2048.png'); sauve('ao.data', ao); print('planche', PX, 'px ecrite')
