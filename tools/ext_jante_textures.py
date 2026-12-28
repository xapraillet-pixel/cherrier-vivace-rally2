# Planche des roues (2 048 px) : relief detaille calcule en mm sur la face, converti en normales (OpenGL), peinture satinee usee.   python Outils/ext_jante_textures.py -> 3D/textures_jante/
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_jante as J
OUT = os.path.join(I, '..', '3D', 'textures_jante'); os.makedirs(OUT, exist_ok=True); PX, D, C, A = J.PX, J.D, J.C0, J.A; F = np.float32
def bruit(c, g): q = PX//c + 3; a = np.random.default_rng(g).normal(size=(q, q)).astype(F); return np.asarray(Image.fromarray(a).resize((PX, PX), Image.BICUBIC))
st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); mel = lambda a, b, t: a*(1 - t[..., None]) + np.array(b, F)*t[..., None]
f1, f2, f3, f4 = bruit(180, 1), bruit(50, 2), bruit(12, 3), bruit(3, 4); yy, xx = np.mgrid[:PX, :PX].astype(F); X, Zc = (xx - C)/D, (C - yy)/D; r = np.hypot(X, Zc); t = np.arctan2(X, Zc); face = (r < 211.5)
# --- distance (mm) au bord de fenetre le plus proche, sur la face
def distance(par, dt):                                                                   # demi-fenetre repliee
    B = np.array([(w, np.sqrt(R*R - w*w)) for R, w in J.FEN[par][1]], F); u, v = r*np.sin(dt), r*np.cos(dt); d = np.full(r.shape, 1e3, F)
    for a, b in zip(B[:-1], B[1:]): e = b - a; k = np.clip(((u - a[0])*e[0] + (v - a[1])*e[1])/(e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - k*e[0], v - a[1] - k*e[1]))
    lim = np.interp(r, [R for R, _ in J.FEN[par][1]], [w for _, w in J.FEN[par][1]]); return np.where((u < lim) & (r > J.FEN[par][1][0][0]) & (r < 171), -d, d)
k = np.floor(t/(2*A)).astype(int); dt = t - (k + .5)*2*A; ad = np.abs(dt); par = k % 2; d0, d1 = distance(0, ad), distance(1, ad); e0, e1 = distance(0, 2*A - ad), distance(1, 2*A - ad); ici, voisin = np.where(par == 0, d0, d1), np.where(par == 0, e1, e0); d = np.where(ici < 0, ici, np.minimum(ici, voisin))
nerv = np.minimum(np.abs(t - np.round(t/(2*A))*2*A), 9)*r - 6.4                           # distance au flanc de nervure dans la zone des poches (negatif = sur la nervure)
poche = (r > 168) & (r < 190) & (nerv > 0); plein = face & (r > 81.5) & (d > 0) & ~poche
H = np.zeros((PX, PX), F); H += 1.5*st(179.2, 177.6, r)*0
ren = plein*st(1.5, 2.9, np.where(r > 166, np.minimum(d, -nerv + .6), d))*st(184, 178, r)*st(14.5, 11, d); H -= 1.5*ren                                             # dessus des nervures creuse, renfort en U autour de chaque fenetre
H += poche*1.6*st(176.8, 178.4, r) + poche*1.2*st(182.4, 183.6, r)                        # double rebord dans les poches
H -= face*.7*(st(196.0, 196.8, r)*st(198.6, 197.8, r)); H -= face*.35*(st(87.0, 87.4, r)*st(88.6, 88.2, r))*0
kk = np.round((t/(2*A) - 1.5)/2)*2 + 1.5; tc = kk*2*A; px_, pz_ = r*np.cos(t - tc) - 97.5, r*np.sin(t - tc); al = np.hypot(px_*1.25, np.maximum(np.abs(pz_) - 4.5, 0)); alv = face*st(4.6, 3.4, al); H -= 1.3*alv     # sept alveoles oblongues sous les fenetres courtes
q = np.full(r.shape, 1e3, F); an = np.zeros_like(q)
for i in range(5): a = 2*np.pi*i/5; cx, cz = 57.15*np.sin(a), 57.15*np.cos(a); qq = np.hypot(X - cx, Zc - cz); m = qq < q; q[m] = qq[m]; an[m] = np.arctan2(X - cx, Zc - cz)[m]
sol = r < 72; H += sol*(1.1*st(20.6, 19.8, q)*st(0, 1, q) - 3.2*st(17.8, 13.4, q)); H += sol*.12*np.sin(r*5.2)*st(24, 22, r*0 + 23)*0
g = lambda: None; T = Image.new('L', (PX, PX), 0); fo = lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', s)
def arc(txt, R, ang, h, esp=1.12):                                                       # texte neutre en arc de cercle ; h = hauteur en mm, ang au milieu
    s = int(h*D/.72*4); f = fo(s); W = [f.getlength(c)/4/D*esp for c in txt]; a = ang - sum(W)/2/R
    for c, w in zip(txt, W): b = a + w/2/R; L = Image.new('L', (s*2, s*2), 0); ImageDraw.Draw(L).text((s, s), c, font=f, fill=255, anchor='mm'); L = L.rotate(-np.degrees(b), Image.BICUBIC).resize((s//2, s//2), Image.LANCZOS); x, y = C + R*D*np.sin(b), C - R*D*np.cos(b); T.paste(255, (int(x - s/4), int(y - s/4)), L); a += w/R
arc('CHERRIER RALLY', 89.4, 0, 4.6); arc('GRAVEL 15x7J', 89.4, np.pi, 4.6); imp = np.asarray(T, F)/255; T = Image.new('L', (PX, PX), 0)
for i, s in ((3, '15x7J'), (5, 'FORGED'), (9, 'GRAVEL'), (12, 'CR2 G15')): arc(s, 180.4, (i + .5)*2*A, 3.2)
gra = np.asarray(T, F)/255; H += .7*gra + face*.018*f4 + .02*f3*face
# --- autres zones
fut = (yy > 1440) & (yy < 1745); creux = (yy > 1750) & (yy < 1990); mur = (xx > 1440) & (yy > 690) & (yy < 870); dos = (xx > 1430) & (yy < 610); ecr = (np.hypot(xx - 1560, yy - 1060) < 165); val = (np.abs(xx - 1850) < 115) & (np.abs(yy - 1060) < 115)
mb = fut & (np.abs(yy - 1610) < 14) & (np.abs(xx - 880) < 75); H += mb*2.2*st(75, 73, np.abs(xx - 880))*st(14, 12, np.abs(yy - 1610))*(1 - .7*st(1.6, .6, np.abs((xx - 805) % 25 - 12.5 + 12.5)))          # masses d'equilibrage collees
qe = np.hypot(xx - 1560, yy - 1060)/4.2; dessus = ecr & (qe < 10.7); H -= dessus*4*st(6.8, 6.2, qe)
# --- couleur : blanc satine, puis usure
col = np.ones((PX, PX, 3), F)*np.array((.74, .74, .725), F)*(1 + .018*f1 + .012*f2)[..., None]; rug = .34 + .03*f1 + .03*f2 + .015*f4
col = np.where(ecr[..., None], np.array((.24, .24, .245), F), col); rug = np.where(ecr, .42 + .05*f3, rug); col = np.where((val | dos*0 > 0)[..., None], np.array((.03, .03, .03), F), col); col = np.where(mb[..., None], np.array((.33, .33, .34), F), col)
col = mel(col, (.03, .03, .032), np.clip(imp - .35*st(.6, 1.6, f3), 0, 1)*.9)
flou = lambda a, s: np.asarray(Image.fromarray(a.astype(F)).filter(ImageFilter.BoxBlur(s))) if 0 else np.asarray(Image.fromarray(np.clip(a*40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), F)/40 - 3.2
Hf = H - face*(.018*f4 + .02*f3); creuse = np.clip(flou(Hf, 9) - Hf, -1.5, 1.5); ar = np.clip(Hf - flou(Hf, 3), 0, 1)
arete = face*np.maximum.reduce([st(1.5, .2, np.abs(d))*(r < 172), st(1.3, .2, np.abs(r - 190.2))*.8, st(1.8, .3, np.abs(r - 204.5)), st(1.4, .2, np.abs(r - 82.5)), poche*st(1.2, .1, nerv)*.8, ar*2.0]); arete = np.maximum(arete, mur*st(8, 1, yy - 708)*.9)
nz = f3*.7 + f4*.55 + f2*.5; ec = arete*st(.75, 1.25, nz)                                 # peinture partie sur les aretes
rg = np.random.default_rng(11); E = np.zeros((PX, PX), F)
for i in range(760):                                                                     # eclats de gravier : plus nombreux vers le bord
    R = 210*np.sqrt(rg.uniform(.16, 1)) if i % 3 else rg.uniform(186, 209); a = rg.uniform(0, 6.283); x, y = C + R*D*np.sin(a), C - R*D*np.cos(a); s = D*(.25 + 1.25*rg.random()**5); a0, b0 = int(x - s - 2), int(y - s - 2); w = int(2*s + 5); gy, gx = np.mgrid[b0:b0+w, a0:a0+w]; o = np.arctan2(gy - y, gx - x); p = rg.uniform(0, 6.3, 2); E[b0:b0+w, a0:a0+w] = np.maximum(E[b0:b0+w, a0:a0+w], np.clip(s*(.75 + .2*np.sin(2*o + p[0]) + .15*np.sin(5*o + p[1])) - np.hypot(gx - x, gy - y) + .5, 0, 1))
E *= face; ec = np.clip(np.maximum(ec, E), 0, 1)*~ecr; coeur = ec*st(.2, .9, f4 + f2*.5 + .3); col = mel(col, (.20, .20, .195), ec*.85); col = mel(col, (.42, .42, .425), coeur*.8); rug = np.where(ec > .3, .48, rug); H -= .10*ec
cle = sol*st(13.6, 14.6, q)*st(18.6, 16.6, q)*st(-.5, .9, np.sin(q*9 + 2*f2) + .8*f3); col = mel(col, (.36, .36, .37), cle*.75); rug = np.where(cle > .4, .36, rug); col = mel(col, (.47, .47, .48), ecr*(st(8.6, 10.2, qe)*st(12, 10.8, qe))*st(-.6, .8, f3)*.8)         # passages de la douille
trous = ecr & (qe < 6.4); col = np.where(trous[..., None], np.array((.05, .045, .04), F), col)
# --- poussiere : fonds, pied des parois, trainees vers l'exterieur, et suie de frein dans le fut
tr = np.asarray(Image.fromarray(np.random.default_rng(5).normal(size=(24, 420)).astype(F)).resize((2048, 256), Image.BICUBIC)); tra = tr[np.clip((r/209*255).astype(int), 0, 255), ((t/(2*np.pi) + .5)*2047).astype(int)]
po = face*(.085 + .05*f1*.5 + .05*tra*st(85, 200, r) + .55*np.clip(creuse, 0, 1) + .30*ren*st(-.8, 1.2, f2 + .5*f3) + .35*alv + poche*(.30*st(186, 172, r) + .12*st(4, 0, nerv))); po += sol*(.22*st(60, 71, r) + .22*st(23, 17, q)*st(-1, 1, f3)); po += .25*gra*0
po = po + mur*(.12 + .38*st(720, 850, yy)) + creux*(.18 + .25*st(1860, 1970, yy)) + dos*.62 + fut*(.42 + .08*f2) + ecr*(.12 + .30*st(11, 14, qe)*st(24, 16, qe)) + val*.05; po = np.clip(po*(1 + .22*f3 + .12*f4), 0, .82)
col = mel(col, (.055, .048, .042), (fut*.45*(1 + .2*f2)).clip(0, 1)); pc = np.array((.36, .265, .175), F)*(1 + .06*f2)[..., None]; col = col*(1 - po[..., None]*.9) + pc*po[..., None]*.9; rug = rug*(1 - po) + .88*po
occ = 1 - .42*np.clip(creuse*.9, 0, 1)*face - .30*sol*st(66, 72, r) - .25*poche*st(3, 0, nerv) - mur*.28*st(740, 855, yy) - creux*.25*st(1900, 1975, yy); col *= occ[..., None]
gy, gx = np.gradient(H*np.where(face, D, 2.)); n = np.stack((-gx, gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; c = np.clip(col, 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', c), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .06, 1))): Image.fromarray(np.clip(np.rint(a*255), 0, 255).astype(np.uint8)).save(OUT + '/cherrier_rally2_wheel_%s.png' % nom)
print('planche roue ecrite, pente max %.1f' % np.abs(gx).max())
