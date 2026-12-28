# Planche commune des freins (1 024 px) : acier bleui et raye, anodisation usee aux aretes, poussiere de plaquette dans les creux. Tout est calcule en mm sur chaque ilot.
#   python Outils/freins_textures.py [355]   apres freins.py et freins_cuisson.py   -> 3D/textures_freins/cherrier_rally2_brakes_*.png   (relief OpenGL)
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import freins as G
OUT = I + '/../3D/textures_freins'; os.makedirs(OUT, exist_ok=True); PX = G.PX; F = np.float32; c = G.G355; P, N, K, U, O, C = G.fait(c); V, carte = G.planche(K, U)
st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); bosse = lambda x, l, f: st(l + f, l, np.abs(x)); rg = np.random.default_rng(3)
def flou(a, s):
    if s < .3: return a
    f = np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(PX)[:, None]**2 + np.fft.fftfreq(PX)[None]**2)); return np.fft.ifft2(np.fft.fft2(a)*f).real.astype(F)
def bruit(s): a = flou(rg.normal(size=(PX, PX)).astype(F), s); return (a - a.mean())/a.std()
n1, n3, n8, n30 = bruit(.6), bruit(2.2), bruit(7), bruit(28); mel = lambda a, b, t: a*(1 - t[..., None]) + np.array(b, F)*t[..., None]; brut = rg.normal(size=(PX, PX)).astype(F)
yy, xx = np.mgrid[:PX, :PX].astype(F) + .5; H = np.zeros((PX, PX), F); col = np.ones((PX, PX, 3), F)*.05; rug = np.full((PX, PX), .6, F); met = np.zeros((PX, PX), F); pou = np.zeros((PX, PX), F); us = np.ones((PX, PX), F); D = np.ones((PX, PX), F); imp = np.zeros((PX, PX), F)
def sur(k):                                                                                  # coordonnees en mm de l'ilot k, fenetre de la planche
    a, t, x, y, rot, d = carte[k]; w, h = (int(np.ceil(z*d)) + 2*G.MARGE for z in (t[::-1] if rot else t)); s = np.s_[y:y + h, x:x + w]; p, q = (xx[s] - x - G.MARGE)/d, (yy[s] - y - G.MARGE)/d; D[s] = d; return s, *((q + a[0], a[1] + t[1] - p) if rot else (p + a[0], q + a[1])), d
def ligne(u, period, g, n=512):                                                              # stries d'usinage : bruit a une dimension
    v = np.random.default_rng(g).normal(size=n); return np.interp((u/period) % n, np.arange(n + 1), np.r_[v, v[0]])
def pose(s, co, r, m, p=0., usure=1.): col[s] = co if np.ndim(co) > 1 else np.array(co, F); rug[s] = r; met[s] = m; pou[s] = p; us[s] = usure
ACIER, TITANE, NOIR = (.46, .455, .45), (.118, .122, .132), (.045, .043, .042)
# piste : bandes frottees en cercles, revenu bleu et paille, 8 rainures courbes, bord non frotte oxyde
s, u, v, d = sur('piste'); r = np.hypot(u, v); t = np.arctan2(v, u); fr = st(c['ri'] + 3, c['ri'] + 6, r)*st(c['R'] - 1.2, c['R'] - 2.8, r); f = ligne(r, .55, 1)*.5 + ligne(r, 1.7, 2)*.35 + ligne(r, 6, 3)*.3; an = np.sin(4*t*2 + 1.1) + .6*np.sin(4*t + r*.05); g = (r - 150)/28
co = np.ones(r.shape + (3,), F)*np.array(ACIER, F)*(1 + .07*f)[..., None]; bl = np.clip(.55 + .22*an + .5*ligne(r, 11, 4)*.5, 0, 1)*np.exp(-((r - 158)/13)**2); pa = np.clip(.75 + .2*an, 0, 1)*(np.exp(-((r - 137)/8)**2) + .8*np.exp(-((r - 173)/4)**2)); co = mel(co, (.20, .225, .32), bl*.62); co = mel(co, (.42, .30, .17), np.clip(pa, 0, 1)*.42); co = mel(co, (.105, .070, .050), (1 - fr)*(.86 + .05*np.clip(n3[s], -1, 1)))
rn = np.zeros(r.shape, F)
for i in range(-1, 3):                                                                       # rainure courbe, meme dessin d'un quart a l'autre
    z = np.clip((r - 126)/(173 - 126), 0, 1); rn = np.maximum(rn, st(1.35, .75, np.abs(t - np.pi/4*(i + .5) - .30*z**1.5 + .10)*r*.93)*st(125.2, 126.4, r)*st(174, 172.6, r))
pose(s, mel(co, (.05, .042, .038), rn*.93), .30 + .035*f + .10*bl*0 + .5*(1 - fr) + .3*rn, 1 - .75*(1 - fr) - .8*rn, .05 + .10*(1 - fr), 0); H[s] = .010*f*fr - .75*rn - .35*(1 - fr) + .04*(1 - fr)*n1[s]
rn_ = rn
# chants : ouvertures de ventilation
for k, R, pas in (('chant', c['R'], 5.), ('gorge', c['ri'], 5.)):
    s, u, v, d = sur(k); x = v - c['cx']; e = np.radians(pas)*R; w = np.abs((u/e) % 1 - .5)*e; tr = st(e*.36 + .5, e*.36 - .5, w)*st(c['ep']/2 - 7.6, c['ep']/2 - 8.8, np.abs(x)); co = np.ones(x.shape + (3,), F)*np.array((.135, .092, .066), F)*(1 + .14*n3[s] + .10*n8[s])[..., None]; co = mel(co, (.33, .31, .30), st(c['ep']/2 - 1.6, c['ep']/2 - .4, np.abs(x))*.5); pose(s, mel(co, (.012, .010, .009), tr*.95), .72 + .1*tr, .55*(1 - tr), .15, .25); H[s] = -2.2*tr + .05*n1[s]
# bol : aluminium anodise gris, douilles de fixation, stries de tour
s, u, v, d = sur('bol'); r = np.hypot(u, v); t = np.arctan2(v, u); w = 2*np.pi/c['lug']; q = np.stack([(u - 112.5*np.cos((i + .5)*w), v - 112.5*np.sin((i + .5)*w)) for i in range(3)]); b = np.hypot(q[:, 0], q[:, 1]); i = b.argmin(0); b = b.min(0); a = np.take_along_axis(np.arctan2(q[:, 1], q[:, 0]), i[None], 0)[0]; hx = b*np.cos((a + np.pi/6) % (np.pi/3) - np.pi/6)
f = ligne(r, .7, 5); co = np.ones(r.shape + (3,), F)*np.array((.20, .202, .208), F)*(1 + .06*f + .05*n8[s])[..., None]; vi = st(7.0, 6.5, b); co = mel(co, (.33, .29, .22), vi*.9); co = mel(co, (.02, .018, .016), st(3.1, 2.7, hx)); pose(s, co, .42 + .03*f - .05*vi, .85, .22 + .25*st(90, 82, r)*st(76, 80, r)); H[s] = .02*f + 1.3*vi - 1.2*st(8.6, 7.6, b)*(1 - vi) - 2.*st(3.1, 2.6, hx) - .9*bosse(r - 95, 4.5, 1.2)*st(9.5, 11, b)*(r > 82)
s, u, v, d = sur('mur'); f = ligne(v, .6, 6); pose(s, np.ones(u.shape + (3,), F)*np.array((.20, .202, .208), F)*(1 + .10*f)[..., None], .42, .85, .22 + .35*st(24, 15, v)); H[s] = .035*f - .5*bosse(v - 36, .8, .5)
# aretes du modele, relevees une fois : distance (mm) a l'arete vive la plus proche, pour arrondir par le relief
Dq, FN = {}, G.uni(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]))
for i in range(len(P)):
    for j in range(3): k = tuple(sorted((tuple(np.round(P[i, j], 1)), tuple(np.round(P[i, (j + 1) % 3], 1))))); Dq.setdefault((O[i], k), []).append((i, j))
def bord(k, u, v, cosmax=.45):
    d = np.full(u.shape, 99., F)
    for L in Dq.values():
        for q, z in L:
            if K[q] != k or not C[q] or (len(L) == 2 and FN[L[0][0]] @ FN[L[1][0]] > cosmax): continue
            a, e = U[q, z], U[q, (z + 1) % 3] - U[q, z]; w = np.clip(((u - a[0])*e[0] + (v - a[1])*e[1])/max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - w*e[0], v - a[1] - w*e[1]))
    return d
rond = lambda d, l: -.5*l*np.clip(1 - d/l, 0, 1)**2                                          # pente 1 au bord : les deux faces se rejoignent a 45 degres
# corps d'etrier : titane fonce anodise, conge autour du bossage, poches fraisees, bouchons
def stade(u, v): z = np.clip(np.abs(u), 0, 34); return np.hypot(np.abs(u) - np.where(np.abs(u) > 34, 34, np.abs(u)), v - 147) - 25.5
s, u, v, d = sur('corps'); e = stade(u, v); a = np.abs(u); f = ligne(v*.96 + u*.28, .8, 7); po = lambda x, y, l, h, r_: np.hypot(np.maximum(np.abs(x) - l, 0), np.maximum(np.abs(y) - h, 0)) - r_
p1 = po((a - 92)*.86 + (v - 140)*.5, (v - 140)*.86 - (a - 92)*.5, 9, 3, 5.5); bo = np.hypot(a - 101, v - 118); hx = np.maximum(np.abs(a - 101)*.866 + np.abs(v - 118)*.5, np.abs(v - 118)); cu = bosse(v - (128 + 0*u), 3.4, 3)*st(58, 66, a)*st(97, 92, a)
co = np.ones(u.shape + (3,), F)*np.array(TITANE, F)*(1 + .06*f + .05*n8[s])[..., None]; vi = st(5.6, 5.1, bo); co = mel(co, (.36, .33, .27), vi*.85); co = mel(co, (.02, .018, .017), st(2.6, 2.2, hx)); H[s] = .010*f + 4.2*np.exp(-(np.maximum(e, 0)/4.2)) - 2.0*st(2.6, -2.6, p1) - 1.1*st(118, 111, v)*st(60, 40, a) + 1.2*cu*(1 - vi) + .8*vi - 1.5*st(6.8, 6.0, bo)*(1 - vi) - 1.6*st(2.6, 2.1, hx); pose(s, co, .40 + .03*f, .78, .16 + .22*np.exp(-np.maximum(e, 0)/6) + .25*st(1, -2, p1))
# face des pistons : le nom Rotopad, marque de freins du monde de BeamNG, comme sur la RW1, dans un dessin a nous (choix du pilote d'essai) ; bande temoin de temperature
def texte(k, L):
    s, u, v, d = sur(k); a, t, x, y, rot, _ = carte[k]; Q = 4; im = Image.new('L', (int(t[0]*d*Q), int(t[1]*d*Q)), 0); g = ImageDraw.Draw(im); X = lambda uu, vv: ((uu - a[0])*d*Q, (a[1] + t[1] - vv)*d*Q)
    for x_ in L:
        if x_[0] == 'NOM':                                                                   # Rotopad ecrit avec nos propres lettres (traits a pans coupes, penchees) : aucun fichier du jeu
            _, uu, vv, la, ha = x_; pas = la/7; l_ = pas*.70; e_ = ha*.23; c_ = .24
            O_ = [(c_, 0), (1 - c_, 0), (1, c_), (1, 1 - c_), (1 - c_, 1), (c_, 1), (0, 1 - c_), (0, c_), (c_, 0), (1 - c_, 0)]; LET = {'O': [O_], 'D': [[(0, 0), (.7, 0), (1, .3), (1, .7), (.7, 1), (0, 1), (0, 0), (.3, 0)]], 'T': [[(-.06, 1), (1.06, 1)], [(.5, 1), (.5, 0)]], 'P': [[(0, 0), (0, 1), (.76, 1), (1, .8), (1, .6), (.76, .4), (0, .4)]], 'A': [[(0, 0), (0, .66), (.34, 1), (.66, 1), (1, .66), (1, 0)], [(0, .34), (1, .34)]]}; LET['R'] = LET['P'] + [[(.5, .4), (1, 0)]]
            for i, q in enumerate('ROTOPAD'):
                for tr in LET[q]: g.line([X(uu - la/2 + (i + .15)*pas + a_*l_ + (b_ - .5)*ha*.16, vv + (b_ - .5)*(ha - e_)) for a_, b_ in tr], fill=255, width=int(e_*d*Q), joint='curve')
        elif isinstance(x_[0], str): tx, uu, vv, h, fo = x_; g.text(X(uu, vv), tx, font=ImageFont.truetype('C:/Windows/Fonts/' + fo, int(h*d*Q/.72)), fill=255, anchor='mm')
        else: (u0, v0, u1, v1), w = x_; p, q = X(u0, v1), X(u1, v0); g.rectangle((*p, *q), outline=255 if w else None, fill=None if w else 255, width=int(w*d*Q) or 1)
    im = np.asarray(im.resize((int(t[0]*d*2), int(t[1]*d*2)), Image.LANCZOS), F)/255; px = np.clip((u - a[0])*d*2, 0, im.shape[1] - 1).astype(int); py = np.clip((a[1] + t[1] - v)*d*2, 0, im.shape[0] - 1).astype(int); m = im[py, px]; return m*((u >= a[0]) & (u <= a[0] + t[0]))
s, u, v, d = sur('bosse'); f = ligne(u*.5 + v*.866, .5, 8); e = stade(u, v); E = lambda x, y, X_, Y_: po(u - x, v - y, X_, Y_, .8)
co = np.ones(u.shape + (3,), F)*np.array(TITANE, F)*(1 + .09*f + .04*n8[s])[..., None]; t1 = texte('bosse', [('NOM', 0, 139.5, 72., 11.)]); t2 = texte('bosse', [('BRAKE TEMP', -9, 163.6, 2.3, 'arialbd.ttf'), ('\u00b0C', 14.5, 163.6, 2.3, 'arialbd.ttf')] + [(q, -16.2 + 5.4*i, 153.6, 2.0, 'arialbd.ttf') for i, q in enumerate(('120', '150', '180', '210', '240', '270', '300'))]); et = st(.4, -.2, E(0, 158.6, 20.5, 6.2)); ba = st(.3, -.2, po(u, v - 158.6, 18.5, 1.6, .4)); sep = st(.45, .2, np.abs((u + 18.9) % 5.4 - 0))
co = mel(co, (.60, .60, .585), t1*.95); co = mel(co, (.52, .52, .50), et); co = mel(co, np.array((.50, .20, .03), F) if False else (.50, .20, .03), et*ba); co = mel(co, (.035, .03, .03), et*ba*st(3.6, 4.2, u + 9.5)*0 + et*ba*(u < -7.8)*.88); co = mel(co, (.05, .05, .05), np.clip(et*ba*sep + t2*et, 0, 1)); pose(s, co, .40 + .03*f + .12*t1 + .10*et, .78*(1 - t1)*(1 - et), .10 + .05*st(125, 121, v)); H[s] = .006*f - .22*t1 + .14*et + rond(-e, 5.5)*(1 - et) - .55*bosse(e + 7.2, .5, .7)*(1 - et)*(1 - t1); imp[s] = et
s, u, v, d = sur('bosse2'); pose(s, TITANE, .45, .75, .4)
# bouts tailles : stries de fraise en long
s, u, v, d = sur('bout'); f = ligne(v, .9, 9); f2 = ligne(u, .8, 10); hx = np.hypot(np.abs(u) - 13, v - 9)
pose(s, np.ones(u.shape + (3,), F)*np.array(TITANE, F)*(1 + .045*f + .03*f2 + .05*n8[s])[..., None], .37 + .02*f, .80, .12); 
b = bord('bout', u, v); cr = np.hypot(np.maximum(np.abs(u) - 7, 0)/9.5, (v - 43)/25); mo = np.hypot(np.abs(u) - 47, v + 1)                                             # creux de fraise au milieu, morsures rondes aux deux coins cote pont
H[s] = .006*f + rond(b, 8) - 2.6*st(1.15, .55, cr) - 2.2*st(13, 8, mo); pou[s] = .12 + .16*st(1.1, .8, cr)*st(.45, .8, cr) + .15*st(13, 9, mo)
for k in ('tcorps', 'tbosse', 'boutc'): s, u, v, d = sur(k); f = ligne(u if k != 'boutc' else v, .8, 11); pose(s, np.ones(u.shape + (3,), F)*np.array(TITANE, F)*(1 + .08*f)[..., None], .42, .78, .22); H[s] = .02*f + (rond(bord(k, u, v), 4) if k == 'boutc' else 0)
s, u, v, d = sur('pont'); pose(s, TITANE, .40, .8, .2); H[s] = rond(bord('pont', u, v), 2.6)
s, u, v, d = sur('plaque'); f = ligne(u, .45, 12); vi = np.stack([np.hypot(u - a, v - b) for a in (-14, 14) for b in (-13, 25)]).min(0); pose(s, mel(np.ones(u.shape + (3,), F)*np.array((.40, .385, .36), F)*(1 + .08*f + .06*n8[s])[..., None], (.10, .09, .08), st(3.3, 2.9, vi)*st(1.2, 1.7, vi)), .36, .95, .16, .4); H[s] = .02*f + .8*st(3.6, 3.1, vi) - 1.2*st(1.5, 1.2, vi)
s, u, v, d = sur('patin'); x = np.abs(v - c['cx']) - c['ep']/2; ga = st(8.8, 8.2, x); pose(s, mel(np.ones(u.shape + (3,), F)*np.array((.22, .17, .13), F)*(1 + .10*n3[s])[..., None], (.052, .046, .042), ga), .55 + .3*ga, .7*(1 - ga), .25, .5*(1 - .9)); H[s] = -.4*ga + .10*ga*n1[s]
s, u, v, d = sur('vis'); pose(s, np.ones(u.shape + (3,), F)*np.array((.40, .33, .20), F)*(1 + .10*n3[s])[..., None], .38, .95, .15, .4); fl = np.sin(v*2*np.pi/1.25)*((u < 12) | (v > 9))*(v < 19); col[s] *= (1 + .10*fl)[..., None]; H[s] = .022*np.sin(v*2*np.pi/1.25)*((u < 12) | (v > 9))*(v < 19)
s, u, v, d = sur('durit'); tr = np.sin((u + v)*2*np.pi/2.4)*np.sin((u - v)*2*np.pi/2.4); m = st(18, 17, v); pose(s, mel(np.ones(u.shape + (3,), F)*np.array((.16, .16, .162), F)*(1 + .30*tr)[..., None], (.38, .33, .22), m), .5 - .12*m, .75, .25, .3); H[s] = .10*tr*(1 - m)
for k in ('nez',): s, u, v, d = sur(k); w = np.hypot(u - 90, v - 32) if u.max() > 100 else np.hypot(u, v); pose(s, (.17, .165, .16), .5, .85, .3); H[s] = -1.4*bosse(w - 21, 1.2, .8) - 2.5*st(11, 10, w)*(u > 45); col[s] = mel(col[s], (.03, .028, .026), st(11, 10, w)*(u > 45))
s, u, v, d = sur('patte'); pose(s, (.17, .172, .18), .48, .8, .30)
for k in ('dedans', 'dosbol', 'palier'): s, u, v, d = sur(k); pose(s, (.075, .072, .070), .68, .5, .55, .1)
# lueur des disques tres chauds : bande frottee surtout, par taches, rainures et bords plus sombres, un peu dans les ouvertures (blanc = maximum, la couleur vient de la matiere)
LU = np.zeros((PX, PX), F); s, u, v, d = sur('piste'); r = np.hypot(u, v); th = np.arctan2(v, u); LU[s] = np.clip(np.exp(-((r - 151)/17)**2)*(.86 + .10*np.sin(8*th + .7) + .05*ligne(r, 2.2, 31)) + .10, 0, 1)*st(c['ri'] - 1, c['ri'] + 9, r)*st(c['R'] + 1, c['R'] - 6, r)*(1 - .55*rn_)
for k in ('chant', 'gorge'): s, u, v, d = sur(k); LU[s] = (.30 if k == 'chant' else .22)*(1 + .15*n8[s])
Image.fromarray(np.uint8(np.clip(LU, 0, 1)*255)).convert('RGB').save(OUT + '/cherrier_rally2_brakes_g.color.png', optimize=True)
# aretes vives du modele : deux faces voisines qui se tournent le dos
AR = Image.new('L', (PX*2, PX*2), 0); CR = AR.copy(); g1, g2 = ImageDraw.Draw(AR), ImageDraw.Draw(CR)
for L in Dq.values():
    if len(L) != 2 or FN[L[0][0]] @ FN[L[1][0]] > np.cos(np.radians(24)): continue
    (a, i), (b, j) = L; m = P[a, i]; dehors = FN[a] @ (P[b].mean(0) - m) < 0; p = 40 + 200*min(1., (1 - FN[a] @ FN[b])/.6)
    for q, z in L:
        if C[q]: w = V[q]*2; (g1 if dehors else g2).line((*w[z], *w[(z + 1) % 3]), fill=int(p), width=int(max(2, 1.1*2*carte[K[q]][5])))
AR, CR = (flou(np.asarray(x.resize((PX, PX), Image.BOX), F)/255, .7) for x in (AR, CR)); ao = np.asarray(Image.open('D:/rallye2_freins/ao_355.png').convert('RGB'), F)[..., 0]/255; ao = np.where(ao <= .04045, ao/12.92, ((ao + .055)/1.055)**2.4) if Image.open('D:/rallye2_freins/ao_355.png').info.get('srgb') is not None else ao; ao = flou(ao, .8)
# usure et poussiere communes
ec = np.clip(us*AR*(.40 + .75*st(-.6, 1.3, n8 + .45*n3)), 0, 1); ry = np.zeros((PX, PX), F); im = Image.new('L', (PX*2, PX*2), 0); g = ImageDraw.Draw(im)
for _ in range(260): x, y, a, l = rg.uniform(0, PX*2), rg.uniform(0, PX*2), rg.uniform(0, 6.3), rg.uniform(2, 16); g.line((x, y, x + l*np.cos(a), y + l*np.sin(a)), fill=int(rg.uniform(70, 220)), width=1)
ry = np.asarray(im.resize((PX, PX), Image.BOX), F)/255*us*(1 - .6*imp); ec = np.clip(ec + ry*.8, 0, 1); col = mel(col, (.50, .50, .505), ec*.80); rug = rug*(1 - ec) + .34*ec; met = np.maximum(met, ec*.95)
ba_ = flou(H, 4) - H; pou = np.clip((pou + .30*np.clip(ba_, 0, 1.2) + .75*st(.85, .25, ao)*np.minimum(1, .35 + 2*pou) + .30*CR)*(1 + .24*n3 + .20*n8 + .15*n30), 0, .86)*(1 - .6*ec); tein = np.stack([.088 + .008*np.clip(n8, -1.5, 1.5), np.full_like(H, .075), np.full_like(H, .064)], -1)
col = col*(1 - pou[..., None]) + tein*pou[..., None]; rug = rug*(1 - pou) + .82*pou; met = met*(1 - .92*pou); H += .05*pou*n1*us
gy, gx = np.gradient(H*D); n = np.stack((-gx, gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; l = np.clip(col, 0, 1); l = np.where(l <= .0031308, l*12.92, 1.055*np.maximum(l, 1e-9)**(1/2.4) - .055)
for k, a in (('b.color', l*(.55 + .45*np.clip(ao, 0, 1))[..., None]**.5), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .08, 1)), ('m.data', np.clip(met, 0, 1)), ('ao.data', np.clip(ao, 0, 1))): Image.fromarray(np.clip(np.rint(a*255), 0, 255).astype(np.uint8)).save(OUT + '/cherrier_rally2_brakes_%s.png' % k, optimize=True)
print('planche ecrite, pente max %.1f' % np.abs(gx).max(), 'ao moyen %.2f' % ao[ao > 0].mean())
