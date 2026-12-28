# Planche finale + floquage + decors (pictogrammes, etiquettes) -> 3D/textures_dash/*.png     python Outils/dash_textures.py
import sys, os, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import dash_modele as B
TMP = 'D:/rallye2_tmp_dash/'; OUT = os.path.join(I, '..', '3D', 'textures_dash'); os.makedirs(OUT, exist_ok=True); L = lambda n: np.load(TMP + 'cuit_%s.npy' % n)
col, rmi, nm, a1, a2 = L('couleur'), L('rmi'), L('relief')*2 - 1, L('ombre_detail')[:, :, 0], L('ombre_montee')[:, :, 0]; PX = len(col); C = np.load(TMP + 'cartes.npy'); DE = json.load(open(TMP + 'decors.json')); NM = list(B.MAT); idx = np.rint(rmi[:, :, 2]*64).astype(int); rough, metal = rmi[:, :, 0].copy(), rmi[:, :, 1].copy()
rng = np.random.default_rng(11); srgb = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-9, 1)**(1/2.4) - .055); lin = lambda c: np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def bruit(s, n=PX): a = np.asarray(Image.fromarray((rng.random((n, n))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), float); a = a - a.mean(); return a/max(a.std(), 1e-6)
def bruit_rep(s, n): f = np.fft.fft2(rng.standard_normal((n, n))); k = np.fft.fftfreq(n)*n; g = np.exp(-(k[:, None]**2 + k[None]**2)*(np.pi*s/n)**2*2); a = np.fft.ifft2(f*g).real; return (a - a.mean())/a.std()   # se repete sans raccord
# --- decors, dessines en mm (origine en bas a gauche de la face, x a droite, y en haut)
class Toile:
    def __init__(s, w, h, e): s.w, s.h, s.e = w, h, e; s.im = Image.new('RGBA', (max(1, round(w*e)), max(1, round(h*e))), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def q(s, x, y): return (x*s.e, (s.h - y)*s.e)
    def txt(s, x, y, t, mm, c=(235, 236, 232, 255), gras=True):
        f = ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if gras else 'arial'), max(4, round(mm*s.e*1.38))); s.d.text(s.q(x, y), t, font=f, fill=c, anchor='mm')
    def logo(s, x, y, l, c=(235, 236, 232)): i = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3D', 'logo_raceware.png')); L = max(8, round(l*s.e)); a = i.getchannel('A').resize((L, round(L*i.height/i.width)), Image.LANCZOS); o = s.q(x, y); s.im.paste(Image.new('RGBA', a.size, (*c, 255)), (round(o[0] - a.width/2), round(o[1] - a.height/2)), a)
    def trait(s, P, e=.45, c=(235, 236, 232, 255)): s.d.line([s.q(*p) for p in P], fill=c, width=max(1, round(e*s.e)), joint='curve')
    def poly(s, P, c=(235, 236, 232, 255)): s.d.polygon([s.q(*p) for p in P], fill=c)
    def rond(s, x, y, r, e=None, c=(235, 236, 232, 255)): a, b = s.q(x - r, y + r), s.q(x + r, y - r); s.d.ellipse([a, b], fill=None if e else c, outline=c if e else None, width=max(1, round((e or 1)*s.e)))
    def cadre(s, x, y, w, h, r, e=.3, c=(235, 236, 232, 255), f=None): s.d.rounded_rectangle([s.q(x - w/2, y + h/2), s.q(x + w/2, y - h/2)], r*s.e, fill=f, outline=c, width=max(1, round(e*s.e)))
def arc(x, y, r, a, b, n=14): return [(x + r*np.cos(t), y + r*np.sin(t)) for t in np.radians(np.linspace(a, b, n))]
def picto(t, n, x, y, k=1.):                                                              # pictogrammes simples, 7 mm de large environ
    P = lambda *L: [(x + a*k, y + b*k) for a, b in L]
    if n == 'warn': t.trait(P((-3, -2.4), (3, -2.4), (0, 2.9), (-3, -2.4), (3, -2.4)), .6*k); t.trait(P((-1.1, -1.4), (1.1, -1.4), (0, .7), (-1.1, -1.4), (1.1, -1.4)), .4*k)
    elif n == 'lamp': t.poly([*arc(x + .1*k, y, 2.3*k, -90, 90), (x + .1*k, y + 2.3*k)]); [t.trait(P((-.7, a), (-3.4, a - .5)), .55*k) for a in (1.8, .6, -.6, -1.8)]
    elif n in ('gauche', 'droite'): s_ = -1 if n == 'gauche' else 1; t.poly([(x + s_*a*k, y + b*k) for a, b in ((3.2, 0), (.2, 2.8), (.2, 1.2), (-3.0, 1.2), (-3.0, -1.2), (.2, -1.2), (.2, -2.8))])
    elif n == 'route': t.poly([*arc(x + .1*k, y, 2.3*k, -90, 90), (x + .1*k, y + 2.3*k)]); [t.trait(P((-.7, a), (-3.6, a)), .55*k) for a in (1.8, .6, -.6, -1.8)]
    elif n == 'soleil': t.rond(x, y, 1.35*k); [t.trait([(x + 2.0*k*np.cos(q), y + 2.0*k*np.sin(q)), (x + 3.0*k*np.cos(q), y + 3.0*k*np.sin(q))], .5*k) for q in np.arange(8)*np.pi/4]
    elif n == 'wiper': t.trait(arc(x, y - 2.2*k, 4.4*k, 40, 140), .5*k); t.trait(arc(x, y - 2.2*k, 1.6*k, 40, 140), .5*k); t.trait(P((-1.05, -1.2), (-3.3, .7)), .5*k); t.trait(P((1.05, -1.2), (3.3, .7)), .5*k); t.trait(P((0, -2.2), (1.3, 1.6)), .7*k)
    elif n == 'wash': t.trait(arc(x, y - 3.*k, 4.4*k, 40, 140), .5*k); t.trait(P((0, -2.4), (0, .2)), .5*k); [t.trait(P((a*.3, .8), (a, 2.9)), .5*k) for a in (-1.6, 0, 1.6)]
    elif n == 'heat': t.cadre(x, y, 6.6*k, 4.8*k, .9*k, .5*k); [t.trait([(x + a*k + .5*k*np.sin(v*2.4), y + v*k) for v in np.linspace(-1.7, 1.7, 10)], .5*k) for a in (-1.7, 0, 1.7)]
    elif n == 'fan': [t.poly([(x, y), *arc(x + 1.5*k*np.cos(a), y + 1.5*k*np.sin(a), 1.25*k, np.degrees(a) - 80, np.degrees(a) + 130)]) for a in np.radians((30, 120, 210, 300))]; t.rond(x, y, .7*k)
    elif n == 'fuel': t.cadre(x - .7*k, y, 3.4*k, 5.2*k, .5*k, .5*k); t.trait(P((-1.7, .9), (.3, .9)), .5*k); t.trait(P((1.1, 1.8), (2.6, .9), (2.6, -1.6), (1.6, -2.2), (1.1, -1.2)), .5*k)
    elif n == 'horn': t.poly(P((-2.8, -.7), (-1.2, -.7), (1.6, -2.4), (1.6, 2.4), (-1.2, .7), (-2.8, .7))); t.trait(arc(x + 1.6*k, y, 1.6*k, -55, 55), .5*k)
    elif n == 'power': t.trait(arc(x, y, 2.4*k, 120, 420), .7*k); t.trait(P((0, .4), (0, 3.)), .7*k)
    elif n == 'rain': t.poly([*arc(x - 1.2*k, y + .7*k, 1.3*k, 60, 270), *arc(x + 1.3*k, y + .7*k, 1.3*k, -90, 90), *arc(x, y + 1.3*k, 1.6*k, 40, 150)]); [t.trait(P((a, -1.2), (a - .7, -2.8)), .5*k) for a in (-1.2, .4, 2.)]
    elif n == 'bulb': t.rond(x, y + .7*k, 1.9*k, .5*k); t.trait(P((-.8, -1.6), (.8, -1.6)), .6*k); t.trait(P((-.6, -2.5), (.6, -2.5)), .6*k)
TOUCHES = {'00': ('gauche', ''), '10': ('droite', ''), '20': ('bulb', ''), '30': ('horn', ''), '01': (None, 'ROAD'), '02': (None, 'STAGE'), '03': ('rain', ''), '31': (None, 'TRIP'), '32': (None, 'PEAK'), '33': (None, 'PAGE'), '13': (None, 'LC'), '23': (None, 'WARM')}
def decor(n, w, h, e):
    t = Toile(w, h, e); cx, cy = w/2, h/2
    if n == 'boutons':
        BL = (24, 60, 150, 255)
        for a, b, p, txt in ((-66, 72.5, 'warn', ''), (-30, 72.5, None, 'START'), (30, 72.5, None, 'FLASH'), (82.5, 47, 'lamp', ''), (84, 15, 'route', ''), (84, -17, 'soleil', '')):
            if p: t.cadre(cx + a, cy + b, 11 if a < 80 else 9, 7.4, 1.2, .35, f=BL); picto(t, p, cx + a, cy + b, .86 if a < 80 else .76)
            else: t.cadre(cx + a, cy + b, 15, 5.2, 1.1, .35, f=BL); t.txt(cx + a, cy + b, txt, 2.7)
        t.txt(cx - 72, cy + 35.5, 'ALS', 3.0); [t.txt(cx - 72 + 15.6*np.cos(q), cy + 18 + 15.6*np.sin(q), c_, 2.5) for q, c_ in ((np.radians(140), '0'), (np.pi/2, '1'), (np.radians(40), '2'))]; t.txt(cx - 72, cy - 55.5, 'MASTER', 2.6, (232, 70, 50, 255)); picto(t, 'power', cx + 84.5, cy - 44, .7); t.txt(cx + 72, cy - 69, 'IGNITION', 2.6)
        t.cadre(cx, cy - 11.5, 109, 99.5, 3, .3, (110, 116, 124, 255)); t.logo(cx, cy - 68.5, 44)
    elif n.startswith('touche'):
        p, x = TOUCHES[n[-2:]]; t.cadre(cx, cy, w - 3.4, h - 3.4, 1.6, .28, (120, 126, 134, 255))
        if p: picto(t, p, cx, cy, 1.45)
        else: t.txt(cx, cy, x, 4.2 if len(x) < 4 or x in ('ROAD', 'PAGE', 'TRIP', 'PEAK') else 3.5)
    elif n.startswith('bascule'):
        t.cadre(cx, cy, w - 3.4, h - 3.4, 1.6, .28, (120, 126, 134, 255)); (t.txt(cx, cy + 14, 'F', 6.4), t.txt(cx, cy - 14, 'R', 6.4)) if n[-1] == '1' else (t.trait([(cx - 3.4, cy + 14), (cx + 3.4, cy + 14)], 1.1), t.trait([(cx, cy + 10.6), (cx, cy + 17.4)], 1.1), t.trait([(cx - 3.4, cy - 14), (cx + 3.4, cy - 14)], 1.1)); t.txt(cx, cy, 'BIAS' if n[-1] == '1' else 'DISP', 3.9)
    elif n == 'calculateur':
        G = (205, 208, 212, 255); x, y = cx - 45, cy - 12; t.logo(x, y + 18, 82, G[:3]); t.trait([(x - 38, y + 10.5), (x + 38, y + 10.5)], .5, G); t.txt(x, y + 4.5, 'ENGINE CONTROL UNIT', 4.6, G); t.txt(x, y - 3, 'RALLY2  1.6 T   12 V', 3.7, G, False); t.txt(x, y - 9.5, 'S/N 2027-014', 3.7, G, False)
        rng2 = np.random.default_rng(3); X = x - 24
        for k in range(38): a = rng2.choice((.45, .8, 1.2)); t.d.rectangle([t.q(X, y - 14.5), t.q(X + a, y - 20.5)], fill=G); X += a + rng2.choice((.45, .8))
        for a, s_ in ((-66, 'A'), (-18, 'B'), (30, 'C'), (70, 'D')): t.txt(cx + a, cy + 61, s_, 5, G)
    elif n == 'puissance': W = (240, 240, 236, 255); t.txt(cx, cy + 22, 'PDU', 13, W); t.trait([(cx - 22, cy + 11.5), (cx + 22, cy + 11.5)], .7, W); t.txt(cx, cy + 5, 'POWER UNIT', 5.0, W); t.txt(cx, cy - 4, '12 V  200 A', 4.4, W, False); t.trait([(cx - 5, cy - 32), (cx + 5, cy - 32), (cx, cy - 22.5), (cx - 5, cy - 32), (cx + 5, cy - 32)], .9, W); t.txt(cx, cy - 28.8, '!', 5, W)
    return t.im
# --- motifs
fin, moyen, gros = bruit(.7), bruit(2.2), bruit(14); H = np.zeros((PX, PX)); mul = np.ones((PX, PX)); dr = np.zeros((PX, PX)); bord = np.ones((PX, PX), bool); tri = lambda t: 1 - np.abs((t % 1)*2 - 1)
for (k, x, y, w, h, rot, d, m, tu, tv), de in zip(C, DE):
    x, y, w, h = int(x), int(y), int(w), int(h); s = np.s_[y:min(y+h, PX), x:min(x+w, PX)]; yy, xx = np.mgrid[s]; px, py = (xx - x - 3 + .5)/d*1000, (yy - y - 3 + .5)/d*1000; u, v = (py, px) if rot else (px, py); mm = d/1000; M = idx[s]; bord[s] = False; bord[y:y+2, x:x+w] = bord[y:y+h, x:x+2] = True
    for i in np.unique(M):
        if i >= len(NM): continue
        mo = B.MAT[NM[i]][3]; K = M == i; f = np.ones(K.shape); e = np.zeros(K.shape); r = np.zeros(K.shape)
        if mo == 'gaine': f = .75 + .5*tri((u + v)/2.4)*tri((u - v)/2.4); e = tri((u + v)/2.4)*.15
        elif mo == 'grain': e = .030*fin[s]; f = 1 + .05*fin[s]; r = .03*moyen[s]
        else: r = .02*gros[s]; f = 1 + .02*gros[s]
        H[s] = np.where(K, e*mm, H[s]); mul[s] = np.where(K, f, mul[s]); dr[s] = np.where(K, r, dr[s])
    if de:
        a = decor(de, tu*1000, tv*1000, d/1000*4); W_, H_ = max(1, round(tu*d)), max(1, round(tv*d)); a = np.asarray(a.resize((W_, H_), Image.LANCZOS), float)[::-1]/255; a = a[::-1].transpose(1, 0, 2) if rot else a; j = np.s_[y+3:y+3+a.shape[0], x+3:x+3+a.shape[1]]; hx = {'boutons': ('panneau',), 'calculateur': ('anonoir',), 'puissance': ('rouge',)}.get(de, ('touche',)); K = np.isin(idx[j], [NM.index(q) for q in hx]); al = a[..., 3]*K; col[j] = col[j]*(1 - al[..., None]) + lin(a[..., :3])*al[..., None]; metal[j] *= 1 - al; rough[j] = rough[j]*(1 - al) + .5*al
gy, gx = np.gradient(H); saut = (np.roll(idx, 1, 0) != idx) | (np.roll(idx, -1, 0) != idx) | (np.roll(idx, 1, 1) != idx) | (np.roll(idx, -1, 1) != idx) | bord; gx[saut] = gy[saut] = 0
z = np.maximum(nm[:, :, 2], .05); n = np.stack((nm[:, :, 0]/z - np.clip(gx, -1.2, 1.2), nm[:, :, 1]/z - np.clip(gy, -1.2, 1.2), np.ones((PX, PX))), -1); n /= np.linalg.norm(n, axis=2)[:, :, None]
ao = np.clip(a1, 0, 1)**1.1*np.clip(a2*1.12, .12, 1); fl = idx == NM.index('floc'); ao[fl] = np.clip(a2[fl]*1.15, .15, 1); c = np.clip(col, 0, 1)*mul[..., None]*(.82 + .18*np.clip(a1, 0, 1))[..., None]; rg = np.clip(rough + dr + .10*(1 - ao), .06, 1)
def sauve(nom, a): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'cherrier_rally2_%s.png' % nom))
sauve('dash_b.color', srgb(c)); sauve('dash_nm.normal', n*.5 + .5); sauve('dash_r.data', rg); sauve('dash_m.data', np.clip(metal, 0, 1)); sauve('dash_ao.data', ao)
# --- floquage : fibres courtes, quelques points clairs comme sur la photo Skoda ; 100 mm repetes
N = 512; f1, f2, f3 = bruit_rep(.8, N), bruit_rep(2.2, N), bruit_rep(22, N); p = np.zeros((N, N)); k = rng.integers(0, N, (420, 2)); p[k[:, 0], k[:, 1]] = rng.random(420); p = np.asarray(Image.fromarray((p*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.55)), float)/255
base = np.array(B.MAT['floc'][0]); c = base*(1 + .28*f1 + .12*f2 + .07*f3)[..., None].clip(.25, 3) + p[..., None]*.22; hh = f1*.55 + f2*.5; gx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1))/2; gy = (np.roll(hh, -1, 0) - np.roll(hh, 1, 0))/2; n = np.stack((-gx*.55, -gy*.55, np.ones((N, N))), -1); n /= np.linalg.norm(n, axis=2)[..., None]
sauve('flock_b.color', srgb(np.clip(c, 0, 1))); sauve('flock_nm.normal', n*.5 + .5); sauve('flock_r.data', np.clip(.93 + .03*f2, 0, 1)); print('planche', PX, 'px ecrite')
