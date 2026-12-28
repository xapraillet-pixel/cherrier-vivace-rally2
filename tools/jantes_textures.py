# Planches des deux jantes (2 048 px) : relief calcule en mm puis converti en normales (OpenGL), peinture blanche satinee usee, poussiere de terre ou de frein.
#   python Outils/jantes_textures.py [terre] [asphalte]   -> 3D/textures_jantes/cherrier_rally2_wheel_<gravel|tarmac>_*.png
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jantes as J
OUT = os.path.join(I, '..', '3D', 'textures_jantes'); os.makedirs(OUT, exist_ok=True); PX, C = J.PX, J.C0; F = np.float32
st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); bosse = lambda x, c, l, f=.5: st(l/2 + f, l/2, np.abs(x - c))
def bruit(c, g): q = PX//c + 3; return np.asarray(Image.fromarray(np.random.default_rng(g).normal(size=(q, q)).astype(F)).resize((PX, PX), Image.BICUBIC))
def mel(a, b, t): return a*(1 - t[..., None]) + np.array(b, F)*t[..., None]
def flou(a, s): return np.asarray(Image.fromarray(np.clip(a*30 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), F)/30 - 128/30
yy, xx = np.mgrid[:PX, :PX].astype(F); f1, f2, f3, f4 = bruit(180, 1), bruit(50, 2), bruit(12, 3), bruit(3, 4)
def planche(c):
    terre = c['nom'] == 'terre'; D, N, A = c['D'], c['N'], np.pi/c['N']; X, W = (xx - C)/D, (C - yy)/D; r = np.hypot(X, W); t = np.arctan2(X, W); face = r < c['rmax'] + 1
    k = np.floor(t/(2*A)); dt = np.abs(t - (k + .5)*2*A); u, v = r*np.sin(dt), r*np.cos(dt)                 # replie sur un demi-trou
    B = J.niveaux(c)[0][:len(c['trou'])]; d = np.full(r.shape, 1e3, F); dedans = np.zeros(r.shape, bool)
    for a, b in zip(B[:-1], B[1:]): e = b - a; q = np.clip(((u - a[0])*e[0] + (v - a[1])*e[1])/(e @ e), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - q*e[0], v - a[1] - q*e[1]))
    w = np.zeros_like(r); P = [(x, y) for x, y in B]                                      # interieur du contour : largeur du trou a chaque hauteur
    o = np.argsort(B[:, 1]); w = np.interp(v, B[o, 1], np.maximum(B[o, 0], 0)); dedans = (v > B[:, 1].min()) & (v < B[:, 1].max()) & (u < w); d = np.where(dedans, -d, d)
    S = np.concatenate((B[2:0:-1]*(-1, 1), B, B[-2:-4:-1]*(-1, 1))); L = [S[i] + s*(.5*(S[i+1] - S[i-1]) + s*((S[i-1] - 2.5*S[i] + 2*S[i+1] - .5*S[i+2]) + s*(-.5*S[i-1] + 1.5*S[i] - 1.5*S[i+1] + .5*S[i+2]))) for i in range(2, 2 + len(B) - 1) for s in np.arange(6)/6] + [B[-1]]
    dl = np.full(r.shape, 1e3, F)                                                        # distance au contour lisse, pour que le bourrelet soit rond
    for a, b in zip(L[:-1], L[1:]): e = b - a; q = np.clip(((u - a[0])*e[0] + (v - a[1])*e[1])/(e @ e), 0, 1); dl = np.minimum(dl, np.hypot(u - a[0] - q*e[0], v - a[1] - q*e[1]))
    axe = r*np.sin(A - dt); H = np.zeros((PX, PX), F); plein = face & (d > 0)              # axe = distance a l'axe de la branche
    T = Image.new('L', (PX, PX), 0)
    def arc(txt, R, ang, h, esp=1.12):
        s = int(h*D/.72*4); f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', s); L = [f.getlength(q)/4/D*esp for q in txt]; a = ang - sum(L)/2/R
        for q, l in zip(txt, L): b = a + l/2/R; G = Image.new('L', (s*2, s*2), 0); ImageDraw.Draw(G).text((s, s), q, font=f, fill=255, anchor='mm'); G = G.rotate(-np.degrees(b), Image.BICUBIC).resize((s//2, s//2), Image.LANCZOS); T.paste(255, (int(C + R*D*np.sin(b) - s/4), int(C - R*D*np.cos(b) - s/4)), G); a += l/R
    def pris(): m = np.asarray(T, F)/255; T.paste(0, (0, 0, PX, PX)); return m
    q = np.full(r.shape, 1e3, F)
    for i in range(5): a = 2*np.pi*i/5; q = np.minimum(q, np.hypot(X - 57.15*np.sin(a), W - 57.15*np.cos(a)))
    cache = np.zeros_like(r)
    if terre:
        cache = (r < 83.6).astype(F); voi = face & (r > 86)
        H += voi*(d > 0)*.9*bosse(dl, 5.4, 3.0, 1.6)*st(183, 181, r); H -= face*1.0*bosse(r, 187.2, 1.6, .9); H += face*.5*st(204, 205, r)                      # bourrelet autour des trous, gorge entre voile et rebord
        H -= voi*1.0*bosse(r, 92.5, 1.4, .8)
        H -= cache*1.0*bosse(r, 71, 1.4, .8); H += cache*1.0*st(34, 32, r)*st(24, 26, r); vis = np.full(r.shape, 1e3, F); av = np.zeros_like(r)
        for i in range(3): a = 2*np.pi*(i + .5)/3; h = np.hypot(X - 52*np.sin(a), W - 52*np.cos(a)); av = np.where(h < vis, W - 52*np.cos(a), av); vis = np.minimum(vis, h)
        H += cache*(-1.4*st(10.5, 9.6, vis) + 1.1*st(8.2, 7.4, vis) - 1.3*st(1.1, .7, np.abs(av))*st(6.8, 6.2, vis))                             # trois vis quart de tour dans leur logement
        arc('CHERRIER RALLY', 99.8, 0, 6.2); arc('GRAVEL 15x7J', 99.8, np.pi, 6.2); imp = pris(); arc('15x7J', 196, .7, 3.4); arc('CHERRIER', 196, 2.6, 3.4); arc('CR2 G15', 196, -1.7, 3.4); gra = pris();
    else:
        vis = av = np.full(r.shape, 1e3, F); br = plein & (r > 92) & (r < 219)
        demi = np.where(d > 0, axe, 0); lar = np.interp(r, (92, 105, 150, 205), (7.6, 6.6, 4.9, 3.9)); fin = np.hypot(np.maximum(lar - demi, 0), 0); H -= br*1.9*st(lar + .4, lar - 1.6, demi)*st(94, 99, r)*st(216, 209, r)       # gorge creusee dans chaque branche
        H -= face*.9*bosse(r, 227.5, 1.4, .8); H += face*.5*st(241.5, 242.5, r); H -= face*.6*bosse(r, 82.4, 1.2, .7)
        H += (r < 71)*(1.1*st(20.6, 19.8, q) - 2.6*st(17.8, 13.4, q))
        arc('CHERRIER RALLY', 233.2, 0, 7.2); arc('TARMAC 18x8J', 233.2, np.pi, 7.2); imp = pris(); arc('18x8J', 233.2, .95, 3.6); arc('CR2 T18', 233.2, -1.6, 3.6); gra = pris()
    H += .55*gra; grain = face*(.018*f4 + .02*f3); H += grain
    fut = (yy > 1440) & (yy < 1745); creux = (yy > 1750) & (yy < 1990); mur = (xx > 1440) & (yy > 690) & (yy < 870); dos = (xx > 1430) & (yy < 610); ecr = np.hypot(xx - 1560, yy - 1060) < 175; val = (xx > 1800) & (xx < 1950) & (yy > 940) & (yy < 1130); qe = np.hypot(xx - 1560, yy - 1060)/4.2
    mb = fut & (np.abs(yy - 1610) < 14) & (np.abs(xx - 880) < 75); H += mb*2.0*st(75, 73, np.abs(xx - 880))*st(14, 12, np.abs(yy - 1610))*(1 - .7*st(1.6, .6, np.abs((xx - 805) % 25 - 12.5))); H -= (ecr & (qe < 10.4))*4*st(6.8, 6.2, qe)
    # couleur et usure
    col = np.ones((PX, PX, 3), F)*np.array((.75, .75, .735), F)*(1 + .018*f1 + .012*f2)[..., None]; rug = .33 + .03*f1 + .03*f2 + .015*f4; sombre = cache > 0
    col = np.where(sombre[..., None], np.array((.036, .037, .040), F)*(1 + .06*f1 + .05*f2)[..., None], col); rug = np.where(sombre, .46 + .04*f2 + .02*f4, rug); metal = sombre*st(8.4, 7.8, vis); col = mel(col, (.30, .30, .31), metal*.9); rug = np.where(metal > .5, .38, rug)
    col = np.where(ecr[..., None], np.array((.24, .24, .245), F), col); rug = np.where(ecr, .42 + .05*f3, rug); col = np.where(val[..., None], np.array((.03, .03, .03), F), col); col = np.where(mb[..., None], np.array((.33, .33, .34), F), col)
    col = mel(col, (.03, .03, .032), np.clip(imp - .35*st(.6, 1.6, f3), 0, 1)*.9); Hf = H - grain; cr = np.clip(flou(Hf, 9) - Hf, 0, 1.5); ar = np.clip(Hf - flou(Hf, 3), 0, 1); fac = 1. if terre else .45      # l'asphalte s'ecaille moins
    are = face*np.maximum.reduce([st(1.2, .1, np.abs(d))*.9, st(1.6, .3, np.abs(r - c['bord'][1][1]))*.8, st(1.4, .2, np.abs(r - (82 if terre else 78)))*.9, np.clip(ar*1.6, 0, .9)]); are = np.maximum(are, mur*st(8, 1, yy - 716)*.6); ec = are*st(.85, 1.35, f3*.7 + f4*.55 + f2*.5)*(.55 + .45*fac)
    rg = np.random.default_rng(11 if terre else 12); E = np.zeros((PX, PX), F); Rm = c['rmax']
    for i in range(820 if terre else 190):                                              # eclats de gravier, plus nombreux vers le bord
        R = Rm*np.sqrt(rg.uniform(.02, 1)) if i % 3 else rg.uniform(.9, .99)*Rm; a = rg.uniform(0, 6.283); x, y = C + R*D*np.sin(a), C - R*D*np.cos(a); s = D*(.25 + 1.25*rg.random()**5); a0, b0 = int(x - s - 2), int(y - s - 2); n = int(2*s + 5); gy, gx = np.mgrid[b0:b0+n, a0:a0+n]; o = np.arctan2(gy - y, gx - x); p = rg.uniform(0, 6.3, 2); E[b0:b0+n, a0:a0+n] = np.maximum(E[b0:b0+n, a0:a0+n], np.clip(s*(.75 + .2*np.sin(2*o + p[0]) + .15*np.sin(5*o + p[1])) - np.hypot(gx - x, gy - y) + .5, 0, 1))
    ec = np.clip(np.maximum(ec, E*face), 0, 1)*~ecr; coeur = ec*st(.2, .9, f4 + f2*.5 + .3); col = mel(col, (.20, .20, .195), ec*.85); col = mel(col, (.42, .42, .425), coeur*.8*np.where(sombre, .45, 1)); rug = np.where(ec > .3, .48, rug); H -= .10*ec
    col = mel(col, (.47, .47, .48), ecr*st(8.6, 10.2, qe)*st(12, 10.8, qe)*st(-.6, .8, f3)*.8); col = np.where((ecr & (qe < 6.4))[..., None], np.array((.05, .045, .04), F), col)
    # salissure : terre claire qui se loge dans les creux, ou suie de frein grise sur l'asphalte
    tr = np.asarray(Image.fromarray(np.random.default_rng(5).normal(size=(24, 420)).astype(F)).resize((2048, 256), Image.BICUBIC)); tra = tr[np.clip((r/Rm*255).astype(int), 0, 255), ((t/(2*np.pi) + .5)*2047).astype(int)]
    po = face*(.10 + .03*f1 + .05*tra*st(85, 200, r) + .50*np.clip(cr, 0, 1) + .22*st(9, 0, np.abs(d))*st(-.8, 1.2, f2 + .5*f3)); po += face*.20*(bosse(r, 187, 7, 4) if terre else bosse(r, 227, 5, 4)) + sombre*(.10*st(60, 82, r) + .22*st(11, 8.5, vis)*st(7, 8.5, vis)); po += (not terre)*(r < 71)*(.25*st(60, 71, r) + .22*st(23, 17, q)*st(-1, 1, f3))
    po = po + mur*(.14 + .40*st(720, 850, yy)) + creux*(.18 + .25*st(1860, 1970, yy)) + dos*.62 + fut*(.42 + .08*f2) + ecr*(.12 + .30*st(11, 14, qe)*st(24, 16, qe)) + val*.05; po = np.clip(po*(1 + .22*f3 + .12*f4), 0, .82)*(1 if terre else .62)*(1 - .55*sombre)
    col = mel(col, (.055, .048, .042), (fut*.45*(1 + .2*f2)).clip(0, 1)); pc = np.array((.36, .265, .175) if terre else (.13, .115, .10), F)*(1 + .06*f2)[..., None]; col = col*(1 - po[..., None]*.9) + pc*po[..., None]*.9; rug = rug*(1 - po) + (.88 if terre else .72)*po
    if terre and '--sale' in sys.argv:      # REFUSE par le pilote d'essai le 28/12/2026 : aucune roue sale
                                                    # terre du rallye (28/12/2026) : film de poussiere, terre tassee dans les creux, projections ; dessus des branches essuye
        ang = lambda n, g: (lambda z: np.interp((t/(2*np.pi) + .5)*n, np.arange(n + 1), np.r_[z, z[0]]))(np.random.default_rng(g).normal(size=n))
        g1, g2 = .5*f1 + .5*f2, .55*f3 + .45*f4; sec = np.clip(.62 + .34*ang(7, 21) + .20*ang(23, 22) + .30*g1, 0, 1.5); voi_ = face & (r > 83.5); ray = (.5*tra*st(120, 185, r) + .4*ang(260, 23))*st(30, 75, r)          # secteurs plus ou moins sales, trainees rayonnantes
        cre = np.maximum.reduce([bosse(dl, 9.5, .5, 7)*.60, st(3.2, .4, dl)*.55*(d > 0), bosse(r, 186.5, 1.5, 9)*1.0, st(104, 86, r)*.95, bosse(r, 201.5, .5, 9)*.72, st(209, 215, r)*.55])*voi_*(d > 0)
        haut = st(8.5, 1.5, axe)*st(100, 112, r)*st(184, 172, r)                           # dessus de branche
        film = voi_*np.clip(.30 + .15*g1 + .06*ray + .10*st(110, 205, r) + .42*cre*sec, 0, .82)*(1 - .62*haut); tas = np.clip(cre*sec*1.35 + (.34*g2 + .16*f2)*st(.02, .3, cre) - .30, 0, 1)*(1 - .55*haut)
        grains = st(1.35, 1.9, .8*f3 + .75*f4 + .35*f2 + .35*g1); tas = np.maximum(tas, grains*(voi_ & (d > 0) | sombre)*(.75 - .35*haut))                                   # pluie de petites projections
        film += sombre*np.clip(.28 + .16*g1 + .05*ray + .30*st(66, 82, r) + .22*st(30, 36, r)*st(44, 36, r), 0, .7); tas += sombre*np.clip(.85*st(13.5, 9.8, vis)*st(8.0, 9.4, vis) + .75*bosse(r, 71, 1.6, 2.6)*sec + .8*st(80, 83.4, r)*sec + .22*g2 - .22, 0, 1)
        rg = np.random.default_rng(31); PJ = np.zeros((PX, PX), F)                         # projections : gouttes aplaties, etirees vers le bord par la rotation
        for i in range(900):
            R = Rm*np.sqrt(rg.uniform(.03, .99)); a = rg.uniform(0, 6.283); x, y = C + R*D*np.sin(a), C - R*D*np.cos(a); s = D*(.35 + 2.9*rg.random()**5); n = int(6*s + 7); a0, b0 = int(x) - n//2, int(y) - n//2
            if a0 < 0 or b0 < 0 or a0 + n > PX or b0 + n > PX: continue
            gy, gx = np.mgrid[b0:b0+n, a0:a0+n]; e_ = (gx - x)*np.sin(a) - (gy - y)*np.cos(a); l_ = (gx - x)*np.cos(a) + (gy - y)*np.sin(a); al = 1 + 1.3*rg.random(); o = np.arctan2(l_, e_); p = rg.uniform(0, 6.3, 2); q_ = np.hypot(e_/np.where(e_ > 0, al, 1), l_)/s/(1 + .20*np.sin(3*o + p[0]) + .13*np.sin(5*o + p[1])); PJ[b0:b0+n, a0:a0+n] = np.maximum(PJ[b0:b0+n, a0:a0+n], st(1.12, .72, q_)*(.65 + .35*rg.random()))
        PJ *= face & ((d > 0) | sombre); tas = np.maximum(tas, PJ*.92)
        film += mur*np.clip(.42 + .20*g1 + .38*st(720, 850, yy), 0, .9) + creux*.5 + fut*np.clip(.50 + .22*g1, 0, .85) + dos*np.clip(.45 + .2*g1, 0, .8); tas += mur*np.clip(1.1*st(770, 862, yy) + .35*g2 + .25*g1 - .25, 0, 1) + fut*np.clip(.55*g1 + .35*g2 - .15, 0, .9) + dos*np.clip(.5*g1 + .35*g2 - .2, 0, .85)
        film *= 1 - .9*val - .25*metal; film, tas = np.clip(film, 0, .85).astype(F), np.clip(tas, 0, 1).astype(F); sek = np.array((.40, .305, .205), F)*(1 + .10*f2 + .07*f4)[..., None]; hum = np.array((.215, .148, .092), F)*(1 + .16*f3 + .12*f4 + .10*f2)[..., None]     # seche et claire en couche mince, plus foncee la ou elle est epaisse
        col = col*(1 - film[..., None]) + sek*film[..., None]; ep = st(.15, .75, tas); tn = np.clip(.45 + .55*ep + .18*f2, 0, 1)[..., None]; col = col*(1 - (ep*.95)[..., None]) + (sek*(1 - tn) + hum*tn)*(ep*.95)[..., None]; rug = rug*(1 - np.maximum(film, ep)) + .93*np.maximum(film, ep); H += ep*(.42 + .10*f3 + .07*f4)*(face | sombre)
    occ = 1 - .40*np.clip(cr*.9, 0, 1)*face - mur*.28*st(740, 855, yy) - creux*.25*st(1900, 1975, yy) - (not terre)*(r < 72)*.30*st(66, 72, r); col *= occ[..., None]
    gy, gx = np.gradient(H*np.where(face, D, 2.)); n = np.stack((-gx, gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; l = np.clip(col, 0, 1); l = np.where(l <= .0031308, l*12.92, 1.055*np.maximum(l, 1e-9)**(1/2.4) - .055); nom = 'gravel' if terre else 'tarmac'
    for s, a in (('b.color', l), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .06, 1))): Image.fromarray(np.clip(np.rint(a*255), 0, 255).astype(np.uint8)).save(OUT + '/cherrier_rally2_wheel_%s_%s.png' % (nom, s))
    print(nom, 'planche ecrite, pente max %.1f' % np.abs(gx).max())
for c in (J.TERRE, J.ASPHALTE):
    if len(sys.argv) < 2 or c['nom'] in sys.argv: planche(c)
