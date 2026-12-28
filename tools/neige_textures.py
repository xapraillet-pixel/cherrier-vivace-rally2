# Planche du pneu neige (2 048 px) : relief en mm puis normales (OpenGL), caoutchouc use, clous en acier, neige tassee dans les creux.   python Outils/neige_textures.py   apres neige_modele.py
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import neige_modele as M
PX, F = M.PX, np.float32; OUT = I + '/../3D/textures_neige/'; NOM = 'cherrier_rally2_tire_snow_'; os.makedirs(OUT, exist_ok=True); Q = M.CIRC/4
st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))
def bruit(c, g, cy=None):                                                                    # bruit qui se repete en x : la planche fait le tour du pneu
    nx, ny = max(PX//c, 2), PX//(cy or c) + 3; q = np.random.default_rng(g).normal(size=(ny, nx)).astype(F); q = np.concatenate((q[:, -4:], q, q[:, :4]), 1); k = PX/nx; im = Image.fromarray(q).resize((round((nx + 8)*k), PX), Image.BICUBIC); return np.asarray(im)[:, round(4*k):round(4*k) + PX]
def flou(a, s, k=30): b = np.pad(a, ((0, 0), (64, 64)), 'wrap'); return np.asarray(Image.fromarray(np.clip(b*k + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), F)[:, 64:-64]/k - 128/k
mel = lambda a, b, t: a*(1 - t[..., None]) + np.asarray(b, F)*t[..., None]
yy, xx = np.mgrid[:PX, :PX].astype(F); g1, g2, g3, g4, fil = bruit(256, 1), bruit(64, 2), bruit(16, 3), bruit(4, 4), bruit(170, 5, 5); g5, g0 = bruit(2, 6), bruit(32, 7); fz = .42*g2 + .36*g0 + .34*g3 + .40*g4 + .30*g5                 # fz : grain de neige, du gros au tres fin
H = np.zeros((PX, PX), F); ex, ey = np.full(PX, 4., F), np.full(PX, 4., F); col = np.ones((PX, PX, 3), F)*(.021, .0212, .022); rug = np.full((PX, PX), .80, F); met = np.zeros((PX, PX), F); ao = np.ones((PX, PX), F); nei = np.zeros((PX, PX), F)
col *= (1 + .16*g1 + .10*g2 + .06*g3)[..., None]; H += .022*g4 + .02*g3
# --- bande : deux rangees d'un quart de tour
for rg, (y0, y1) in enumerate(M.BANDE):
    a, b = y0 - 10, y1 + 10; Y, X = yy[a:b], xx[a:b]; x = ((y0 + y1)/2 - Y)/M.PXM; s = (X + .5)/PX*Q; d = np.full(x.shape, 99., F); dk = np.full(x.shape, 99., F); ang = np.zeros(x.shape, F); lg = np.zeros(x.shape, F)
    for nom, C, K in M.BLOCS:
        if not -90 < np.mean([q[1] for q in C]) < Q + 90: continue
        for dec in (-Q, 0, Q):
            C2 = np.array(C) + (0, dec); lo, hi = C2[:, 1].min() - 14, C2[:, 1].max() + 14; i0, i1 = max(int(lo/Q*PX), 0), min(int(hi/Q*PX) + 1, PX)
            if i1 <= i0: continue
            xs, ss = x[:, i0:i1], s[:, i0:i1]; dd = np.full(xs.shape, 1e3, F); dans = np.ones(xs.shape, bool); g = C2.mean(0); lo2 = np.zeros(xs.shape, F)
            for p, q in zip(C2, np.roll(C2, -1, 0)):
                e = q - p; L = np.hypot(*e); t = ((xs - p[0])*e[0] + (ss - p[1])*e[1])/L**2; tc = np.clip(t, 0, 1); z = np.hypot(xs - p[0] - tc*e[0], ss - p[1] - tc*e[1]); lo2 = np.where(z < dd, t*L, lo2); dd = np.minimum(dd, z); cr = lambda u, v: e[0]*(v - p[1]) - e[1]*(u - p[0]); dans &= cr(xs, ss)*cr(*g) > 0
            dd = np.where(dans, -dd, dd); k = dd < d[:, i0:i1]; d[:, i0:i1] = np.where(k, dd, d[:, i0:i1]); lg[:, i0:i1] = np.where(k, lo2, lg[:, i0:i1])
            for kx, ks in K: z = np.hypot(xs - kx, ss - ks - dec); k = z < dk[:, i0:i1]; dk[:, i0:i1] = np.where(k, z, dk[:, i0:i1]); ang[:, i0:i1] = np.where(k, np.arctan2(ss - ks - dec, xs - kx), ang[:, i0:i1])
    top = d < 0; e = -d; n1, n2, n3, n4 = (n[a:b] for n in (g1, g2, g3, g4)); h = H[a:b]
    usure = st(4.5, .3, e + .8*n3)*top                                                       # arete arrondie, plus rongee par endroits
    h -= top*(1.1*st(1.5, 0, e + .35*n3)**2); ent = top*st(3.6, 2.9, e)*st(1.0, .55, np.abs((lg + 3.5) % 11.4 - 5.7)); h -= 1.5*ent            # crans moules au bord des blocs
    h += top*(.75*st(6.3, 5.2, dk) - .9*st(4.1, 3.5, dk)*st(2.6, 3.1, dk)); arr = top*st(9, 4, dk)*st(.1, 1.5, n3 + .5*n2); h -= .35*arr       # bourrelet autour du clou, jour entre clou et gomme
    ev = top*st(1.0, .6, np.hypot((lg + 2) % 22.8 - 11.4, e - 5.2)); h -= .9*ev               # trous d'event du moule
    ray = top*st(.55, 1.6, fil[a:b] + .35*n3); h -= .16*ray; h += (~top)*(.5*st(.25, .6, n2)*0 + .35*st(1.1, .6, np.abs((s*1.0 + x*.35) % 9.2 - 4.6))*st(2, 5, d))
    c = col[a:b]; c[:] = mel(c, (.052, .051, .050), np.clip(top*(.40 + .20*n1 + .20*n2 + .14*n3 + .60*usure + .40*ray), 0, .9)); c[:] = mel(c, (.010, .010, .010), np.clip(ent*.7 + ev*.9 + top*st(4.0, 3.4, dk)*.9, 0, 1)); r = rug[a:b]; r[:] = np.where(top, .70 + .07*n2 + .04*n3 + .06*usure, .84 + .03*n3)
    m = top*st(3.0, 2.6, dk); met[a:b] = m; c[:] = mel(c, (.36, .32, .26), m*.9); r[:] = np.where(m > .5, .42, r)
    ao[a:b] = np.where(top, 1 - .45*st(4.4, 3.0, dk)*(m < .5), .30 + .45*st(0, 9, d) - .05*n3)
    fz_ = fz[a:b]; N = (~top)*(.90*st(.35, 1.05, .95*st(5.5, 0, d) + .42*fz_ - .10) + .10*st(-.5, 1.5, fz_)); N = np.maximum(N, top*(.65*st(1.0, 1.7, .75*fz_ + .60*st(5.5, 3.6, dk)*st(3, 3.6, dk) + .75*ent + .40*st(1.2, .2, e)) + .05*st(0, 1.6, fz_))); nei[a:b] = np.maximum(nei[a:b], N); h += N*(.8 + .5*n3)*(~top) + N*top*.22
# --- parois des blocs : bas humide et neige tassee au pied
y0, y1 = M.MUR; a, b = y0 - 10, y1 + 10; v = np.clip((yy[a:b] - y0)/(y1 - y0), 0, 1); ey[a:b] = (y1 - y0)/11.5; n1, n2, n3 = g1[a:b], g2[a:b], g3[a:b]
H[a:b] += .25*st(.9, .3, np.abs((xx[a:b]/4) % 16 - 8))*st(.05, .3, v); H[a:b] -= .5*st(.10, 0, v); c = col[a:b]; c[:] = mel(c, (.05, .049, .048), st(.22, 0, v + .05*n3)*.8); ao[a:b] = 1 - .62*st(.15, 1, v); rug[a:b] = .76 + .05*n2
N = .92*st(.0, .30, v - .84 + .16*fz[a:b]) + .10*st(-.2, 1.4, fz[a:b]); nei[a:b] = N; H[a:b] += N*(.6 + .4*n3)
# --- clous : acier terni au pied, tungstene poli en haut ; pas d'anneaux, sur trois faces ils se cassent en chevrons (vu de pres le 28/12)
y0, y1 = M.CLOU; a, b = y0 - 8, y1 + 8; v = np.clip(1 - np.hypot(xx[a:b] - M.U0[0], yy[a:b] - M.U0[1])/27, 0, 1); go = st(.36, .28, v)      # v : hauteur, 0 au pied, 1 a la pointe ; les coins du triangle prennent la couleur de la gomme
c = np.empty((*v.shape, 3), F); c[:] = (.44, .37, .26); c = mel(c, (.20, .17, .125), st(.62, .34, v)); c = mel(c, (.62, .61, .60), st(.60, .84, v)); c = mel(c, (.018, .018, .018), go); 
c *= (1 + .10*g3[a:b] + .06*g4[a:b])[..., None]; col[a:b] = c; met[a:b] = 1 - go; rug[a:b] = np.where(go > .5, .8, .34 + .05*g3[a:b]); ao[a:b] = .55 + .45*st(.2, .5, v); H[a:b] = 0
# --- flanc : demi-tour, marque et modele peints, inscriptions moulees
y0, y1 = M.FLANC; b = y1 + 10; R = np.interp((y1 - yy[:b])/(y1 - y0)*M.LP[-1], M.LP, M.PROFIL[:, 1]).astype(F); ex[:b] = PX/(np.pi*258); ey[:b] = (y1 - y0)/M.LP[-1]; X, Y = xx[:b], yy[:b]; h = H[:b]; h *= .55; n1, n2, n3, n4 = (n[:b] for n in (g1, g2, g3, g4)); L = np.interp(M.PROFIL[:, 1], M.PROFIL[:, 1], M.LP); lr = lambda r: y1 - np.interp(r, M.PROFIL[:, 1], M.LP)/M.LP[-1]*(y1 - y0); mm = lambda r: (y1 - Y)/ey[0] - np.interp(r, M.PROFIL[:, 1], M.LP)
kx, ky = ex[0], ey[0]; FT = 'C:/Windows/Fonts/'
def texte(t, x, r, haut, police, esp=1.0, pente=0., etire=1.):                                # masque d'un texte de hauteur haut mm centre sur le rayon r, corrige de l'echelle du flanc
    f = ImageFont.truetype(FT + police, 200); bb = f.getbbox(t); w, hh = bb[2] - bb[0], bb[3] - bb[1]; im = Image.new('L', (w + 200, hh + 40), 0); ImageDraw.Draw(im).text((100 - bb[0], 20 - bb[1]), t, font=f, fill=255)
    if pente: im = im.transform(im.size, Image.AFFINE, (1, pente, -pente*im.size[1]/2, 0, 1, 0), Image.BICUBIC)
    e = haut/hh; loc = kx*258/r; im = im.resize((round(im.size[0]*e*loc*etire), round(im.size[1]*e*ky)), Image.LANCZOS); C = Image.new('L', (PX, b), 0); C.paste(im, (round(x - im.size[0]/2), round(lr(r) - im.size[1]/2))); return np.asarray(C, F)/255
def cadre(x, r, l, haut, pente=0.): loc = kx*258/r; u, v = (X - x)/loc, (lr(r) - Y)/ky; q = np.maximum(np.abs(u - pente*v) - l/2, np.abs(v) - haut/2); return st(.35, -.35, q)
fr = lambda r, l, f=.5: st(l/2 + f, l/2, np.abs(mm(r)))
h += .5*fr(231, 1.2) + .35*fr(227.5, .8) - .5*fr(236, .8) + .45*fr(290.5, 1.2) - .35*fr(287, .7); cr = st(296, 299, R); pas = np.abs((X/PX*32 + .5) % 1 - .5); h += 1.6*cr*st(.33, .29, pas)*st(313.5, 309, R) - .15*cr
rad = bruit(9, 9, 700)[:b]; h += .035*rad*st(236, 245, R)*st(290, 280, R)
B1 = cadre(500, 262, 178, 33, .25); BG = cadre(500 - 71*kx*258/262, 262, 32, 33, .25); BA = cadre(500 + 59*kx*258/262, 262, 60, 33, .25)*(1 - BG); G = texte('G', 500 - 71*kx, 262, 23, 'ariblk.ttf', etire=1.05); T1 = texte('GRIP', 500 - 13*kx, 262, 21, 'ariblk.ttf', pente=.2, etire=.98); T2 = texte('ALL', 500 + 57.5*kx, 262, 21, 'ariblk.ttf', pente=.2, etire=.86); T3 = texte('ForesTRAC-S384', 1530, 262, 21, 'ariblk.ttf', pente=.22, etire=.86)
petit = np.maximum.reduce([texte('205/65 R15   STUDDED COMPETITION TIRE', 512, 240.5, 4.6, 'arialbd.ttf'), texte('SNOW AND ICE USE ONLY   TUBELESS   RADIAL', 1530, 240.5, 4.6, 'arialbd.ttf'), texte('GRIPALL MOTORSPORT', 1022, 282.5, 4.6, 'arialbd.ttf'), texte('384 STUDS  7 mm', 2, 282.5, 4.6, 'arialbd.ttf')])
c = col[:b]; gr = np.clip(.22 + .12*n1 + .10*n2 + .10*rad + .55*st(300, 312, R)*st(.9, -.6, n3) + .16*fr(290.5, 3, 3), 0, .85); c[:] = mel(c, (.046, .045, .044), gr); rug[:b] = .66 + .06*n2 + .05*n3 + .10*st(292, 305, R); h += .55*petit + .22*np.maximum(B1, T3); c[:] = mel(c, (.075, .074, .072), petit*.5)
us = np.clip(1 - st(.75, 1.35, .55*n3 + .45*n2 + .35*n4) - .75*st(1.25, 1.9, np.abs(rad) + .3*n3), 0, 1); pe = lambda c0, t: c.__setitem__(slice(None), mel(c, np.array(c0)*(1 + .05*n2)[..., None], t*us*.93))
pe((.012, .012, .013), B1); pe((.80, .25, .025), BA); pe((.66, .65, .62), BG); pe((.80, .25, .025), G); pe((.68, .67, .64), T1); pe((.02, .02, .02), T2); pe((.80, .25, .025), T3); rug[:b] = np.where(np.maximum(B1, T3)*us > .5, .56 + .04*n3, rug[:b])
ao[:b] = 1 - .35*st(214, 207, R) - .30*cr*st(.29, .36, pas)*st(313, 306, R); f_ = fz[:b]; N = .85*st(.95, 1.55, 1.0*f_ + .72*cr*st(.27, .36, pas) + .20*st(300, 312, R)) + .16*st(.0, 1.6, .7*f_ + .5*n1 + .5*rad); N = np.clip(N, 0, .85)*st(216, 238, R); nei[:b] = N; h += .25*N*st(.3, .8, N)
# --- neige, normales, ecriture
sal = np.clip(nei, 0, 1); gn = (.62 + .05*g3 + .04*g4)[..., None]*np.array((.94, .975, 1.), F); col = col*(1 - sal[..., None]*.92) + gn*sal[..., None]*.92; rug = rug*(1 - sal) + .62*sal; met *= 1 - sal; ao = np.clip(ao + .25*sal, .15, 1); col *= (1 - .35*(1 - ao))[..., None]
gx = np.stack([np.roll(H, -1, 1) - np.roll(H, 1, 1)])[0]/2*ex[:, None]; gy = np.gradient(H, axis=0)*ey[:, None]
for y in (*M.BANDE, M.MUR, M.CLOU): gy[y[0] - 11:y[0] - 8] = 0; gy[y[1] + 8:y[1] + 11] = 0
gy = np.where(yy > M.CLOU[0] - 8, 0, gy); gx = np.where(yy > M.CLOU[0] - 8, 0, gx)
n = np.stack((-gx, gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; l = np.clip(col, 0, 1); l = np.where(l <= .0031308, l*12.92, 1.055*np.maximum(l, 1e-9)**(1/2.4) - .055)
for q, a in (('b.color', l), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .08, 1)), ('m.data', met), ('ao.data', ao)): Image.fromarray(np.clip(np.rint(a*255), 0, 255).astype(np.uint8)).save(OUT + NOM + q + '.png')
print('planche ecrite ; neige sur %.0f %% de la bande, pente maxi %.1f' % (100*sal[540:1840].mean(), np.abs(gx).max()))
