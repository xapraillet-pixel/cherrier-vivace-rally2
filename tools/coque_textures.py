# Habillage de la tole interieure du jeu (vivace_int_stripped) : peinture satinee grise de Rally2, nervures, soudures, mastic, bouchons, usure.   python Outils/coque_textures.py [px]
# Notre dessin, pose sur les UV du jeu par le mecanisme officiel skin_interior : 0 triangle de plus, aucun fichier du jeu modifie ni recopie. References : skoda_tableau_de_bord.jpg, skoda_coffre_roue_secours.jpg.
# Avant : python Outils/coque_uv.py, puis python Outils/blender_file.py -b -P Outils/coque_ombre.py (ombres ; facultatif pour un premier regard)
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); PX = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2048; OUT = os.path.join(ICI, '..', '3D', 'textures_coque'); os.makedirs(OUT, exist_ok=True); TMP = 'D:/rallye2_hab/'; R = np.random.default_rng(7)
ss = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))
def gf(a, s):                                                                            # flou gaussien separable
    k = max(1, int(3*s + .5)); x = np.arange(-k, k + 1); g = np.exp(-x*x/(2*s*s)).astype(np.float32); g /= g.sum(); a = np.asarray(a, np.float32)
    for ax in (0, 1): b = np.pad(a, [(k, k) if i == ax else (0, 0) for i in (0, 1)], 'edge'); o = np.zeros_like(a); n = a.shape[ax]; [np.add(o, g[i]*(b[i:i + n] if ax == 0 else b[:, i:i + n]), out=o) for i in range(2*k + 1)]; a = o
    return a
def etale(ok, n=14):                                                                     # chaque point vide proche prend l'adresse du point plein voisin
    iy, ix = np.indices(ok.shape); o = ok.copy()
    for _ in range(n):
        for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): v = np.roll(o, d, ax) & ~o; iy[v] = np.roll(iy, d, ax)[v]; ix[v] = np.roll(ix, d, ax)[v]; o |= v
    return iy, ix
class Cases:                                                                             # points ranges par cases de 4 cm : on ne calcule que pres de ce qu'on dessine
    def __init__(s, Q, e=.04):
        s.Q, s.e = Q, e; k = np.floor(Q/e).astype(np.int64) + 512; k = k[:, 0]*1048576 + k[:, 1]*1024 + k[:, 2]; s.o = np.argsort(k, kind='stable'); k = k[s.o]; u, i = np.unique(k, return_index=True); i = np.r_[i, len(k)]; s.d = {a: (i[j], i[j+1]) for j, a in enumerate(u)}
    def pres(s, a, b, r):
        lo, hi = np.floor((np.minimum(a, b) - r)/s.e).astype(int) + 512, np.floor((np.maximum(a, b) + r)/s.e).astype(int) + 512; L = [s.o[slice(*s.d[k])] for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1) if (k := x*1048576 + y*1024 + z) in s.d]
        return np.concatenate(L) if L else np.zeros(0, int)
def dseg(Q, a, b): ab = b - a; t = np.clip(((Q - a) @ ab)/max(ab @ ab, 1e-12), 0, 1); return np.linalg.norm(Q - a - t[:, None]*ab, axis=1)
def moitie():                                                                            # moitie gauche : la droite reprend les memes UV en miroir
    Z = np.load(TMP + 'coque_uv.npz'); L = []
    for n in ('vivace_int_stripped', 'vivace_int_stripped_roof', 'vivace_tailgate_int'): p, u = Z[n + '|p'].reshape(-1, 3, 3), Z[n + '|u'].reshape(-1, 3, 2); m = p.mean(1)[:, 0] >= 0; L.append((p[m], u[m]))
    P, U = (np.concatenate(x) for x in zip(*L)); return P, U - np.floor(U.mean(1))[:, None]
def tuiles(U):                                                                           # morceaux d'un seul tenant dans la planche, du plus grand au plus petit
    _, ix = np.unique(np.round(U.reshape(-1, 2)*4096).astype(int), axis=0, return_inverse=True); ix = ix.ravel(); par = np.arange(ix.max() + 1)
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in ix.reshape(-1, 3): a = f(t[0]); par[f(t[1])] = a; par[f(t[2])] = a
    return np.array([f(t[0]) for t in ix.reshape(-1, 3)])
if __name__ == '__main__':
    from PIL import Image
    P, U = moitie(); C = tuiles(U); FN = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); AR = np.linalg.norm(FN, axis=1)/2; FN /= np.maximum(2*AR, 1e-12)[:, None]
    ordre = sorted(set(C), key=lambda c: -AR[C == c].sum()); num = {c: i for i, c in enumerate(ordre)}; C = np.array([num[c] for c in C])
    pos = np.zeros((PX, PX, 3), np.float32); nor = np.zeros((PX, PX, 3), np.float32); tid = np.full((PX, PX), -1, np.int32)
    for i, (p, u) in enumerate(zip(P, U)):                                               # position de chaque point de la planche
        q = np.c_[u[:, 0]*PX - .5, (1 - u[:, 1])*PX - .5]; a, b = np.floor(q.min(0)).astype(int) - 1, np.ceil(q.max(0)).astype(int) + 2; a = np.maximum(a, 0); b = np.minimum(b, PX)
        d = (q[1, 0] - q[0, 0])*(q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0])*(q[1, 1] - q[0, 1])
        if abs(d) < 1e-9 or (b <= a).any(): continue
        X, Y = np.meshgrid(np.arange(a[0], b[0]), np.arange(a[1], b[1])); v = ((X - q[0, 0])*(q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0])*(Y - q[0, 1]))/d; w = ((q[1, 0] - q[0, 0])*(Y - q[0, 1]) - (X - q[0, 0])*(q[1, 1] - q[0, 1]))/d
        m = (v >= -.02) & (w >= -.02) & (v + w <= 1.02); Y, X, v, w = Y[m], X[m], v[m], w[m]; pos[Y, X] = p[0] + v[:, None]*(p[1] - p[0]) + w[:, None]*(p[2] - p[0]); nor[Y, X] = FN[i]; tid[Y, X] = i
    ok = tid >= 0; ch = np.where(ok, C[tid], -1); Q = pos[ok].astype(float); CQ = ch[ok]; NQ = nor[ok]; print('planche remplie a %d %%, %d panneaux' % (100*ok.mean(), len(ordre)), flush=True); mm = 1000/(np.sqrt((abs((U[:, 1, 0] - U[:, 0, 0])*(U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0])*(U[:, 1, 1] - U[:, 0, 1]))/2).sum()/AR.sum())*PX)     # mm par point
    # --- angles de la tole : aretes vives, creuses ou saillantes
    ks = np.unique(np.round(P.reshape(-1, 3)*2000).astype(int), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); E = {}
    for i, t in enumerate(ks):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append((i, a, b))
    creux, bosse = [], []
    for l in E.values():
        i, a, b = l[0]; A, B = P[i][a], P[i][b]
        if len(l) < 2: continue
        j = l[1][0]; c = FN[i] @ FN[j]
        if c > np.cos(np.radians(24)): continue
        (creux if (P[j].mean(0) - P[i].mean(0)) @ FN[i] > 0 else bosse).append((A, B))
    creux = [e for e in creux if max(e[0][0], e[1][0]) > .004]; K = Cases(Q); dcr, dbo = np.full(len(Q), .05), np.full(len(Q), .05)
    for L, D in ((creux, dcr), (bosse, dbo)):
        for a, b in L: I = K.pres(a, b, .04); D[I] = np.minimum(D[I], dseg(Q[I], a, b))
    bord = np.minimum(dcr, dbo)
    H = np.zeros(len(Q)); ARB = {c: np.flatnonzero(CQ == c) for c in range(len(ordre))}
    def sur(c, axes, pts, pas=.02):                                                     # ligne donnee en deux coordonnees, posee sur la tole du panneau c
        I = ARB[c][::3]; k = [('xyz').index(a) for a in axes]; W = Q[I][:, k].astype(np.float32); L = []; pts = np.array(pts, float)
        for a, b in zip(pts[:-1], pts[1:]): n = max(1, int(np.linalg.norm(b - a)/pas)); L.append(a + (b - a)*(np.arange(n)/n)[:, None])
        o = []
        for p in np.concatenate(L + [pts[-1:]]):
            d = ((W - p)**2).sum(1); i = int(d.argmin())
            if d[i] < 2.5e-5: q = Q[I[i]].copy(); q[k] = p; o.append(q)
        return np.array(o)
    def nervure(c, axes, pts, l=.022, h=.0045, f=.007):                                  # l : largeur du dessus, f : flanc arrondi ; s'efface avant un angle
        global H; s = sur(c, axes, pts)
        if len(s) < 2: print('nervure hors tole', c, axes, pts[0]); return
        I = ARB[c]; I = I[((Q[I] > s.min(0) - .05) & (Q[I] < s.max(0) + .05)).all(1)]; d = np.full(len(I), 1.); [np.minimum(d, dseg(Q[I], a, b), out=d) for a, b in zip(s[:-1], s[1:])]; g = 1 - ss(l/2, l/2 + f, d); H[I] += h*g*ss(.010, .024, bord[I])
    # plancher avant : nervures en long, une traverse ; tablier : nervures debout ; panneaux numerotes par taille
    for x in (.175, .235, .485, .545): nervure(1, 'xy', [(x, -.735), (x, -.415)])
    for x in (.300, .360, .420): nervure(1, 'xy', [(x, -.735), (x, -.640)]); nervure(1, 'xy', [(x, -.500), (x, -.415)])
    for x in (.20, .30, .40, .50, .60): nervure(1, 'xz', [(x, .46), (x, .60)], .030, .006, .010)
    nervure(1, 'xz', [(.08, .70), (.62, .70)], .034, .006, .010); nervure(1, 'xz', [(.10, .78), (.60, .78)], .020)
    # socle des sieges : longues nervures en travers et cadre ; plancher arriere ; coffre
    for y in (-.235, -.175, .030, .090): nervure(3, 'xy', [(.13, y), (.60, y)])
    for x in (.20, .54): nervure(3, 'xy', [(x, -.120), (x, -.030)], .030)
    for y in (.275, .325, .375, .425): nervure(12, 'xy', [(.16, y), (.60, y)], .018)
    for y in (.60, .66, .72, .78, .84, .90, .96): nervure(4, 'xy', [(.075, y), (.48, y)] if y not in (.72, .78, .84) else [(.075, y), (.22, y)], .024)
    nervure(4, 'xy', [(.27, .70), (.48, .70), (.48, .86), (.27, .86), (.27, .70)], .012, .003); nervure(4, 'xy', [(.0, .55), (.0, 1.03)], .040, .006, .010)
    for y in (-.80, -.70, -.60, -.50, -.10, .00, .10): nervure(7, 'yz', [(y, .32), (y, .425)], .020)
    for y in (-.36, -.24): nervure(7, 'yz', [(y, .39), (y, .43)], .020)
    for x in (.12, .24, .36, .48): nervure(11, 'xz', [(x, .300), (x, .415)], .026)
    for y in (.95, 1.03, 1.11, 1.19, 1.27, 1.35, 1.43, 1.51, 1.59, 1.67): nervure(5, 'yz', [(y, .56), (y, .82)], .026, .006, .010)
    for z in (.52, .58): nervure(9, 'xz', [(.08, z + .28), (.44, z + .28)], .020)
    for y in (-.05, .25, .55, .85, 1.12): nervure(0, 'xy', [(.10, y), (.46, y)], .030, .004, .012)
    # points de soudure : a 13 mm des angles, tous les 38 mm ; cordons en pointilles et mastic dans les angles creux
    S = []; soud = np.zeros(len(Q))
    for a, b in creux + bosse:
        n = int(round(np.linalg.norm(b - a)/.038))
        for t in (np.arange(n) + .5)/max(n, 1):
            p = a + (b - a)*t; I = K.pres(p, p, .017); I = I[(bord[I] > .0115) & (bord[I] < .0145)]
            for _ in range(2):                                                           # un point de chaque cote de l'angle
                if not len(I): break
                d = np.linalg.norm(Q[I] - p, axis=1); q = Q[I[d.argmin()]]; I = I[np.linalg.norm(Q[I] - q, axis=1) > .017]
                if d.min() < .018 and all(np.linalg.norm(q - z) > .020 for z in S[-60:]): S.append(q)
    for q in S: I = K.pres(q, q, .005); soud[I] = np.maximum(soud[I], 1 - ss(.0022, .0040, np.linalg.norm(Q[I] - q, axis=1)))
    print(len(S), 'points de soudure,', len(creux), 'aretes creuses,', len(bosse), 'saillantes', flush=True); H -= .0009*soud
    sol = (Q[:, 2] < .47) & (Q[:, 1] < 1.1); t = (Q[:, 0] + Q[:, 1]*1.0 + Q[:, 2]*.6); cord = sol*(1 - ss(.0022, .0046, dcr))*(np.mod(t, .070) < .032); H += .0022*cord*(1 + .35*np.sin(t*2*np.pi/.0036)); mast = (1 - sol)*(1 - ss(.0035, .0065, dcr)); H += .0016*mast*(1 + .25*np.sin(t*90) + .2*np.sin(t*211 + 1))
    # bouchons caoutchouc, goujons soudes
    noir = np.zeros(len(Q))
    for c, ax, x, y, r in ((1, 'xy', .455, -.455, .017), (1, 'xy', .205, -.390, .014), (1, 'xz', .56, .52, .020), (1, 'xz', .15, .64, .024), (1, 'xz', .47, .74, .016), (3, 'xy', .345, -.150, .015), (12, 'xy', .20, .350, .016), (12, 'xy', .565, .350, .016), (4, 'xy', .135, .575, .015), (4, 'xy', .520, .660, .020), (4, 'xy', .520, .930, .020), (7, 'yz', -.30, .405, .011), (5, 'yz', 1.02, .50, .018), (11, 'xz', .56, .36, .013)):
        s = sur(c, ax, [(x, y), (x + .0001, y)])
        if not len(s): print('bouchon hors tole', c, x, y); continue
        d = np.linalg.norm(Q - s[0], axis=1); m = (CQ == c); a = m*(1 - ss(r - .001, r + .0007, d)); H = H*(1 - a) + a*(.0026*(1 - ss(r - .004, r - .0005, d)) - .0014*(1 - ss(.45*r, .62*r, d))); noir = np.maximum(noir, a)
    # --- bruits calcules dans l'espace, donc sans couture entre panneaux
    def bruit(e, s):
        G = np.random.default_rng(s).random((64, 64, 64)).astype(np.float32); c = Q/e + 100; i = np.floor(c).astype(np.int32); f = (c - i).astype(np.float32); f = f*f*(3 - 2*f); r = 0
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1): r = r + G[(i[:, 0] + a) % 64, (i[:, 1] + b) % 64, (i[:, 2] + d) % 64]*(f[:, 0] if a else 1 - f[:, 0])*(f[:, 1] if b else 1 - f[:, 1])*(f[:, 2] if d else 1 - f[:, 2])
        return r
    b1 = .5*bruit(.050, 1) + .3*bruit(.021, 2) + .2*bruit(.009, 3); b2 = .5*bruit(.0075, 4) + .5*bruit(.0032, 5); b3 = bruit(.18, 6)
    plein = etale(ok)
    def F(v): z = np.zeros((PX, PX), np.float32); z[ok] = v; return z[plein]
    ha = F(H); fin = gf(ha, .55*PX/2048); gy, gx = np.gradient(fin*1000/mm); k = 1/np.maximum(1, np.hypot(gx, gy)/1.1); gx, gy = gx*k, gy*k; n = np.stack((-gx, gy, np.ones_like(gx)), 2); n /= np.linalg.norm(n, axis=2)[:, :, None]
    ao = np.asarray(Image.open(TMP + 'coque_ao.png').convert('L').resize((PX, PX), Image.LANCZOS), float)/255 if os.path.exists(TMP + 'coque_ao.png') else np.ones((PX, PX)); ao = F(gf(ao, .6)[ok]); lap = gf(ha, 6*PX/2048) - fin; cav = np.clip(1 - 260*np.clip(lap, 0, 1), .55, 1); aoq, relief = ao[ok], (fin - gf(fin, 5*PX/2048))[ok]
    # --- peinture satinee, eclats sur les aretes et les nervures, poussiere dans les creux, traces de semelles devant
    lin = lambda *c: np.array([(x/255/12.92 if x/255 <= .04045 else ((x/255 + .055)/1.055)**2.4) for x in c]); col = np.full(3, .92)*(1 + .10*(b1 - .5) + .06*(b2 - .5))[:, None]; rug = .40 + .10*(b1 - .5); teinte = np.ones(len(Q))        # part de peinture restante : la couleur de caisse la colore dans le jeu (masque rouge, comme la tole du jeu ; le pilote d'essai, 28/12/2026)
    def melange(k, c, r_): global teinte; teinte = teinte*(1 - k); return col*(1 - k[:, None]) + k[:, None]*c, rug*(1 - k) + k*r_
    passage = np.exp(-((Q[:, 1] + .57)/.20)**2)*(Q[:, 2] < .40)*(Q[:, 1] < -.30)
    ar = np.clip((1 - ss(.0010, .0045, dbo))*1.0 + 900*np.clip(relief, 0, .001)*(.35 + passage), 0, 1); ecl = ss(.80, .90, ar*.50 + b2*.55 + .22*(b1 - .5))*ss(.42, .58, b3); col, rug = melange(.85*ecl, lin(176, 178, 180), .34)
    pous = np.clip((1 - aoq)*.9 + .55*(1 - ss(.004, .030, dcr)) + .30*passage, 0, 1)*np.clip(NQ[:, 2]*.75 + .35, 0, 1); pous = ss(.22, .95, pous + .55*(b1 - .5))*.62; col, rug = melange(pous, lin(139, 124, 104), .86)
    # semelles et rayures : traits fins au sol, la ou les pieds bougent
    ry = np.zeros(len(Q)); I = np.flatnonzero((CQ == 1) & (Q[:, 2] < .30)); 
    for _ in range(170):
        a = np.array([R.uniform(.12, .60), R.uniform(-.74, -.36)]); an = R.normal(np.pi/2, .55); L_ = R.uniform(.015, .10); u = np.array([np.cos(an), np.sin(an)]); v = Q[I][:, :2] - a; l = v @ u; e = abs(v @ [-u[1], u[0]] + .06*(l - L_/2)**2/L_); ry[I] = np.maximum(ry[I], (l > 0)*(l < L_)*(1 - ss(.0003, .0011, e))*R.uniform(.25, .85))
    ry *= (.4 + .8*b2); col, rug = melange(np.clip(ry, 0, 1), lin(186, 187, 188), .36); col, rug = melange(noir, lin(27, 27, 28)*(1 + .4*(b1 - .5))[:, None], .72); col, rug = melange(.6*mast*(1 - noir), lin(122, 124, 126), .62)
    cb = np.stack([F(np.clip(col[:, k], 0, 1)) for k in range(3)], 2); srgb = np.where(cb <= .0031308, cb*12.92, 1.055*np.maximum(cb, 1e-9)**(1/2.4) - .055); ec = lambda a, f: Image.fromarray(np.clip(a*255 + .5, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'cherrier_rally2_shell_%s.png' % f))
    ec(srgb, 'b.color'); p_ = teinte*.92; w_ = F(np.clip(p_/np.maximum(col.mean(1), 1e-6), 0, 1)); w_ = np.where(w_ <= .0031308, w_*12.92, 1.055*np.maximum(w_, 1e-9)**(1/2.4) - .055); ec(np.stack((w_, 0*w_, 0*w_), 2), 'p.color'); ec(n*.5 + .5, 'nm.normal'); ec(F(np.clip(rug, .2, .95)), 'r.data'); ec(np.clip(ao*.85 + .15, 0, 1)*cav, 'ao.data'); print('%.2f mm par point ; hauteur %.1f a %.1f mm ; pente max %.2f ; ombres %s' % (mm, H.min()*1000, H.max()*1000, np.hypot(gx, gy).max(), 'cuites' if os.path.exists(TMP + 'coque_ao.png') else 'ABSENTES'))
