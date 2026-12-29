# Decos clientes de la Rally2, dans l'univers de celles de la Tempesta, redessinees sur les lignes de la Vivace.   python Outils/decos_dessin.py <vivace assemble> raceware [...]   -> 3D/montage_decos/cherrier_rally2_<deco>_*.png
# Chaque point de la planche UV1 connait sa place sur la voiture : on dessine en metres (x a gauche, y vers l'arriere, z en haut), sans rupture d'une piece a l'autre.
# Deux images par deco : _p = part des peintures 1, 2, 3 (somme 255), _b = nuance qui les multiplie. Logos : marques du jeu (droits BeamNG), a signaler a la publication.
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); T = 'D:/rallye2_decos/'; OUT = I + '/../3D/montage_decos/cherrier_rally2_'; LOGOS = I + '/../3D/decos/logos/'; W, H, SS = 4096, 2048, 2
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float)/12.92, ((np.asarray(c, float) + .055)/1.055)**2.4)
srgb = lambda l: np.where(np.asarray(l) <= .0031308, np.asarray(l)*12.92, 1.055*np.maximum(l, 1e-9)**(1/2.4) - .055)
rgb = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)])
# ---------------------------------------------------------------- releve : place et orientation de chaque point de la planche, garde sur D: (a refaire si une piece peinte ou ses UV1 changent)
def releve(V):
    import voir_jeu as G
    L = [l for l in G.scene(V, V + '/rally2_gravel.pc') if l[1] == 'vivace']; cle = '%.4f' % sum(float(np.abs(l[2]).sum() + np.abs(l[5]).sum()) for l in L); f = T + 'points.npz'
    if os.path.exists(f) and str(np.load(f)['cle']) == cle: return
    h, w = H*SS, W*SS; K, P, N, Q = [], [], [], []; noms = [l[0] for l in L]
    for i, (nom, _, p, n, _, u) in enumerate(L):
        ok = (np.ptp(u, axis=1).max(1) > 1e-6) & (u.min((1, 2)) >= 0) & (u.max((1, 2)) <= 1)
        for a, q, m_ in zip(u[ok]*[w, -h] + [0, h], p[ok], n[ok]):
            x0, y0 = np.maximum(np.floor(a.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(a.max(0) + 1).astype(int), (w, h)); e1, e2 = a[1] - a[0], a[2] - a[0]; d = e1[0]*e2[1] - e1[1]*e2[0]
            if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; fx, fy = X + .5 - a[0, 0], Y + .5 - a[0, 1]; b1 = (fx*e2[1] - fy*e2[0])/d; b2 = (fy*e1[0] - fx*e1[1])/d; m = (b1 >= -.02) & (b2 >= -.02) & (b1 + b2 <= 1.02)
            if m.any(): b1, b2 = b1[m][:, None], b2[m][:, None]; f3 = lambda v: (v[0] + b1*(v[1] - v[0]) + b2*(v[2] - v[0])).astype(np.float32); K.append((Y[m]*w + X[m]).astype(np.int32)); P.append(f3(q)); N.append(f3(m_)); Q.append(np.full(len(b1), i, np.int16))
    K = np.concatenate(K); np.savez(f, cle=cle, noms=np.array(noms), k=K, p=np.concatenate(P), n=np.concatenate(N), q=np.concatenate(Q)); print('releve : %.1f millions de points' % (len(K)/1e6))
# ---------------------------------------------------------------- toile
def poly(u, v, pts):                                                                      # distance signee a un polygone, negative dedans
    P = np.array(pts, 'f4'); d = np.full(u.shape, 9e9, 'f4'); s = np.zeros(u.shape, bool)
    for a, b in zip(P, np.roll(P, -1, 0)): e = b - a; w0, w1 = u - a[0], v - a[1]; t = np.clip((w0*e[0] + w1*e[1])/(e @ e), 0, 1); d = np.minimum(d, (w0 - t*e[0])**2 + (w1 - t*e[1])**2); s ^= ((a[1] > v) != (b[1] > v)) & (u < (b[0] - a[0])*(v - a[1])/(b[1] - a[1] + 1e-12) + a[0])
    return np.where(s, -1, 1)*np.sqrt(d)
def courbe(pts): x, y = np.array(pts, float).T; return lambda u: np.interp(u, x, y).astype('f4')
def logo(nom, coupe=slice(None)):                                                                # (couverture, clarte) ; clarte 0 = partie noire du logo
    a = np.asarray(Image.open(LOGOS + nom + '.png').convert('RGBA'), 'f4')/255; a = a[:, coupe]; g = np.flatnonzero(a[..., 3].max(0) > .1); h = np.flatnonzero(a[..., 3].max(1) > .1); a = a[h[0]:h[-1] + 1, g[0]:g[-1] + 1]; return a[..., 3], a[..., 0]
VUE = {'flanc': None, 'capot': (0, 1, 2), 'avant': (0, 2, 1), 'arriere': (0, 2, 1)}
class Toile:
    def __init__(s, avec=None):
        Z = np.load(T + 'points.npz'); s.noms = [str(x) for x in Z['noms']]; s.k, s.q = Z['k'], Z['q']; s.x, s.y, s.z = Z['p'].T.copy(); n = Z['n']; s.nx, s.ny, s.nz = (n/np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]).T.copy(); s.ax = abs(s.x); s.g = s.x >= 0; s.w = .0013
        s.P = np.zeros((len(s.k), 3), 'f4'); s.P[:, 0] = 1; s.b = np.ones((len(s.k), 3), 'f4'); s.fautes = []; s.grilles = {}
        m = s.est('door_R', 'quarterpanels') & (s.y > 1.0) & (s.z > .60) & (abs(s.nx) > .35); G = np.zeros((30, 50)); a, b = np.clip(((s.z[m] - .60)/.03).astype(int), 0, 29), np.clip(((s.y[m] - 1.0)/.02).astype(int), 0, 49); np.maximum.at(G, (a, b), s.ax[m])      # s : longueur le long de la tole, tranche par tranche, pour que les carreaux suivent l'aile sans onduler
        for r in G: ok = r > 0; r[:] = np.interp(np.arange(50), np.flatnonzero(ok), r[ok]) if ok.sum() > 3 else .85
        f = lambda X, n, ax: np.apply_along_axis(lambda q: np.convolve(np.pad(q, n, 'edge'), np.ones(2*n + 1)/(2*n + 1), 'valid'), ax, X); p_ = np.clip(np.gradient(f(f(G, 3, 1), 4, 0), .02, axis=1), -1.2, 0); L = np.cumsum(np.hypot(1, p_) - 1, 1)*.02
        zi, yi = np.clip((s.z - .615)/.03, 0, 28.999), np.clip((s.y - 1.01)/.02, 0, 48.999); a, b = zi.astype(int), yi.astype(int); u, v = zi - a, yi - b; s.s = (s.y + np.where(s.y > 1, (L[a, b]*(1 - v) + L[a, b+1]*v)*(1 - u) + (L[a+1, b]*(1 - v) + L[a+1, b+1]*v)*u, 0)).astype('f4')
        a = s.est('tailgate_a', 'bumper_R') & (s.ny > .3); j = np.clip((s.ax/.02).astype(int), 0, 59); Y = np.zeros(60); np.maximum.at(Y, j[a & (s.z > .70)], s.y[a & (s.z > .70)]); ok = Y > 0; Y = np.interp(s.ax[a], (np.flatnonzero(ok) + .5)*.02, Y[ok]); s.s[a] = Y + np.maximum(.92 - s.ax[a], 0)      # hayon incline : contour vu de dessus, sinon le motif s'y couche
        s.dessus = s.est('hood', 'vivace_roof', 'tailgate_spoiler') & ~s.est('roof_rack'); s.ar = s.est('tailgate_a', 'bumper_R'); s.av = s.est('bumper_F', 'headlight_frame')
    def est(s, *m): return np.isin(s.q, [i for i, n in enumerate(s.noms) if any(a in n for a in m)])
    def bord(s, d): return np.clip(.5 - d/s.w, 0, 1).astype('f4')
    def couche(s, a, peinture, nuance=1., i=slice(None)):                                 # peinture 0, 1, 2 (ou trois parts) ; nuance en lumiere lineaire, un nombre ou une couleur
        a = np.asarray(a, 'f4'); c = np.eye(3, dtype='f4')[peinture] if isinstance(peinture, int) else np.asarray(peinture, 'f4'); s.P[i] += a[:, None]*(c - s.P[i]); s.b[i] += a[:, None]*(np.asarray(nuance, 'f4') - s.b[i])
    def grille(s, vue):                                                                   # quelle piece voit-on a cet endroit, de face : pour refuser un logo coupe ou a cheval sur un joint
        if vue not in s.grilles:
            m = {'g': s.g & (s.nx > .5), 'd': ~s.g & (s.nx < -.5), 'capot': s.nz > .4, 'avant': (s.ny < -.35) & s.av, 'arriere': (s.ny > .3) & s.ar}[vue]; u, v, prof = s.plan(vue, m); G = np.full((420, 1000), -1, np.int16); D = np.full((420, 1000), -9., 'f4'); i, j = np.clip((v/.005).astype(int) + (210 if vue == 'capot' else 0), 0, 419) if vue != 'capot' else np.clip(((v + 1.05)/.005).astype(int), 0, 419), np.clip(((u + 2.5)/.005).astype(int), 0, 999); o = np.argsort(prof, kind='stable'); G[i[o], j[o]] = s.q[m][o]; D[i[o], j[o]] = prof[o]; s.grilles[vue] = G, D
        return s.grilles[vue]
    def plan(s, vue, m):                                                                  # (vers la droite, vers le haut, profondeur) vus de l'exterieur
        x, y, z = s.x[m], s.y[m], s.z[m]; return {'g': (y, z, x), 'd': (-y, z, -x), 'capot': (y, x, z), 'avant': (x, z, -y), 'arriere': (-x, z, y)}[vue]
    def pose(s, L, vue, c, larg, clair=2, noir=None, nuance=1., nom='', verif=True, angle=0):      # c : centre ; clair, noir : peintures ; le capot se lit de l'avant
        A, C = L; haut = larg*A.shape[0]/A.shape[1]; W_ = max(16, int(larg*1100)); f = lambda a: np.pad(np.asarray(Image.fromarray(a).resize((W_, max(4, int(W_*A.shape[0]/A.shape[1]))), Image.LANCZOS)).clip(0, 1), 1); lum = f(A*C); A = f(A); C = lum/np.maximum(A, 1e-3)
        t_ = -.05 if angle else .3; m = np.flatnonzero({'g': s.g & (s.nx > t_) & ~s.ar & ~s.dessus, 'd': ~s.g & (s.nx < -t_) & ~s.ar & ~s.dessus, 'capot': s.est('hood') & (s.nz > .3), 'avant': s.av & (s.ny < -.2), 'arriere': s.ar & (s.ny > .2)}[vue]); u, v, prof = s.plan(vue, m); u, v = (v, u) if vue == 'capot' else (u, v); co, si = np.cos(np.radians(angle)), np.sin(np.radians(angle)); u, v = c[0] + (u - c[0])*co + (v - c[1])*si, c[1] - (u - c[0])*si + (v - c[1])*co; u, v = (u - c[0])/larg + .5, .5 - (v - c[1])/haut if vue != 'capot' else .5 - (v - c[1])/haut; j = (u > 0) & (u < 1) & (v > 0) & (v < 1); m, u, v = m[j], u[j], v[j]
        if verif and angle:                                                               # logo penche, a cheval sur plusieurs pieces : chaque lettre doit tomber sur de la peinture
            G, D = s.grille(vue); b, a = np.nonzero(A[1:-1:6, 1:-1:6] > .5); a, b = (a*6/(A.shape[1] - 2) - .5)*larg, (.5 - b*6/(A.shape[0] - 2))*haut; r = (G[np.clip(((c[1] + a*si + b*co)/.005).astype(int), 0, 419), np.clip(((c[0] + a*co - b*si + 2.5)/.005).astype(int), 0, 999)] >= 0).mean()
            if r < .98: s.fautes.append('%s %s : %.0f %% seulement sur de la peinture' % (nom, vue, 100*r))
        elif verif:
            G, D = s.grille(vue); gu, gv = np.meshgrid(np.linspace(-.5, .5, 80), np.linspace(-.5, .5, 24)); gu, gv = c[0] + gu.ravel()*larg, c[1] + gv.ravel()*haut; a, b = (gv, gu) if vue == 'capot' else (gu, gv); q = G[np.clip(((b + (1.05 if vue == 'capot' else 0))/.005).astype(int), 0, 419), np.clip(((a + 2.5)/.005).astype(int), 0, 999)]; t = np.bincount(q[q >= 0], minlength=1); r = t.max()/len(q)
            if r < .97: s.fautes.append('%s %s : %.0f %% seulement sur une meme piece' % (nom, vue, 100*r))
        X, Y = u*(A.shape[1] - 2) + .5, v*(A.shape[0] - 2) + .5; x0, y0 = X.astype(int), Y.astype(int); fx, fy = X - x0, Y - y0; x1, y1 = np.minimum(x0 + 1, A.shape[1] - 1), np.minimum(y0 + 1, A.shape[0] - 1); e = lambda M: (M[y0, x0]*(1 - fx) + M[y0, x1]*fx)*(1 - fy) + (M[y1, x0]*(1 - fx) + M[y1, x1]*fx)*fy; al = e(A); cl = np.clip((e(C) - .5)*4 + .5, 0, 1) if noir is not None else 1.
        if noir is not None: s.couche(al, noir, 1., m); s.couche(al*cl, clair, nuance, m)
        else: s.couche(al*(e(C) if C.min() < .4 else 1), clair, nuance, m)
    def flancs(s, L, y, z, larg, angle=0, **k): [s.pose(L, v, (e*y, z), larg, angle=e*angle, **k) for v, e in (('g', 1), ('d', -1))]
    def ecrit(s, nom):                                                                    # vides remplis par le morceau le plus proche : rien ne bave de loin ; coins en peinture 1 pure
        q = s.k//(W*SS)//SS*W + s.k % (W*SS)//SS; f = lambda v: np.bincount(q, v, H*W).astype('f4').reshape(H, W); t = np.maximum(s.P.sum(1), 1e-6); F = np.stack([f(s.P[:, k]/t) for k in range(3)] + [f(s.b[:, k]) for k in range(3)] + [f(None)], -1); niv = [F]
        while niv[-1].shape[0] > 1: q = niv[-1]; h, w = q.shape[:2]; q = q/np.maximum(q[..., 6:], 1); niv.append(q.reshape(h//2, 2, w//2, 2, 7).mean((1, 3)))
        R = niv[-1]
        for q in niv[-2::-1]: R = R.repeat(2, 0).repeat(2, 1); R = np.where(q[..., 6:] > 1e-6, q/np.maximum(q[..., 6:], 1e-6), R/np.maximum(R[..., 6:], 1e-6))
        P, b = R[..., :3], R[..., 3:6]; q = np.floor(P*255 + 1e-4).astype(int); r = P*255 - q; m = 255 - q.sum(-1); o = np.argsort(-r, -1)
        for k in range(3): np.put_along_axis(q, o[..., k:k+1], np.take_along_axis(q, o[..., k:k+1], -1) + (m > k)[..., None], -1)
        c = 40; P = q.astype(np.uint8); B = np.clip(srgb(b)*255 + .5, 0, 255).astype(np.uint8)
        for y in (slice(0, c), slice(-c, None)):
            for x in (slice(0, c), slice(-c, None)): P[y, x] = (255, 0, 0); B[y, x] = 255
        assert (P.astype(int).sum(-1) == 255).all(); Image.fromarray(P).save(OUT + nom + '_p.color.png', optimize=True); Image.fromarray(B).save(OUT + nom + '_b.color.png', optimize=True)
        print(nom, ': planches ecrites ;', 'logos : ' + ('tous entiers' if not s.fautes else ' | '.join(s.fautes)))
def bandeau(nom, L, fond, encre, filet, larg=.46):                                        # bandeau du jeu : 2048 x 512 points = 1,265 x 0,32 m, visible de v .102 a .915 ; filet en bas
    im = np.zeros((512, 2048, 3), 'f4'); im[..., fond] = 1; w = int(larg/1.265*2048); A = np.asarray(Image.fromarray(L[0]*(L[1] > .5)).resize((w, int(w*L[0].shape[0]/L[0].shape[1])), Image.LANCZOS)).clip(0, 1); y, x = 256 - A.shape[0]//2, 1024 - w//2; im[y:y + A.shape[0], x:x + w] += A[..., None]*(np.eye(3, dtype='f4')[encre] - im[y:y + A.shape[0], x:x + w]); im[int(512*(1 - .132)):] = np.eye(3)[filet]
    q = np.rint(im*255).astype(int); q[..., fond] = 255 - (q.sum(-1) - q[..., fond]); Image.fromarray(q.clip(0, 255).astype(np.uint8)).save(OUT + nom + '_sunstrip_p.color.png', optimize=True)
J, N, B = 0, 1, 2
BANDE = lambda y: courbe([(-2.2, .355), (-1.85, .325), (-1.55, .215), (-1.2, .185), (-.90, .215), (-.35, .30), (.4, .335), (1.4, .36), (2, .38)])(y)      # bande du capot entre les ouies, prolongee sur le toit
def dessous(s, bouclier=True):                                                            # noir commun : bas de caisse, bas des boucliers, tranche du pare-chocs arriere derriere la roue, aileron et becquet (meme place sur la planche)
    import ext_elargisseur as EL
    s.couche(s.bord(s.z - .285)*(s.av | s.est('sill', 'door_') | (abs(s.y) < .93)), N); s.couche(s.est('tailgate_spoiler', 'rear_wing')*1., N); m = np.flatnonzero(s.est('bumper_R')); q = np.stack((s.x[m], s.y[m], s.z[m]), 1).astype(float); s.couche((EL.tranche(q)[0] | EL.face_noire(q))*1., N, 1., m); s.couche(s.bord(s.z - .374)*s.est('bumper_R')*bouclier, N)
def sponsors(s, ailes, avant, arriere, encre, encre_av, encre_ar, gris=lambda c: None):   # places de la livree d'usine ; toujours le meme ordre, celui de ORDRE
    ORDRE = ('oilex', 'dreid', 'eshock', 'selecta', 'driftgear', 'magnetimaccari', 'nodeoline', 'folk', 'alder', 'rotopad'); LG = {'eshock': 1.06, 'selecta': 1.15, 'magnetimaccari': .62, 'folk': .92, 'alder': .85}
    for g in (ailes, avant, arriere): assert [ORDRE.index(n) for n in g] == sorted(ORDRE.index(n) for n in g), g
    r_ = lambda n, c: gris(c) if n == 'eshock' else None
    for n, z in zip(ailes, (.745, .672, .605)): s.flancs(logo(n), -.742, z, .135*LG.get(n, 1), clair=encre, noir=r_(n, encre), nom=n)
    for n, x in zip(avant, (-.375, .375)): s.pose(logo(n), 'avant', (x, .474), .145*LG.get(n, 1), clair=encre_av, noir=r_(n, encre_av), nom=n)
    for n, (x, z) in zip(arriere, ((-.395, .535), (-.395, .455), (.395, .535), (.395, .455))): s.pose(logo(n), 'arriere', (x, z), .155*LG.get(n, 1), clair=encre_ar, noir=r_(n, encre_ar), nom=n)
def boite(u, v, u0, u1, v0, v1): return np.hypot(np.maximum(np.maximum(u0 - u, u - u1), 0), np.maximum(np.maximum(v0 - v, v - v1), 0))      # distance a un rectangle
def penche(y, z, cy, cz, larg, haut, angle): co, si = np.cos(np.radians(angle)), np.sin(np.radians(angle)); return boite((y - cy)*co + (z - cz)*si, (z - cz)*co - (y - cy)*si, -larg/2, larg/2, -haut/2, haut/2)      # distance a un rectangle penche
def fondu(d, l): v = np.clip(1 - d/l, 0, 1); return v*v*(3 - 2*v)
def teinte(h, blanc='#f7f6f1'): return (lin(rgb(h))/lin(rgb(blanc))).clip(0, 1).astype('f4')      # couleur fixe : peinture 3 (blanche) multipliee par la nuance
# ---------------------------------------------------------------- Raceware : jaune acide, le damier du logo se defait vers le noir en suivant le bas de caisse et l'aile arriere
S_RW = .518
TONS = [float(lin(rgb(q)[1])/lin(rgb('#ecf901')[1])) for q in ('#ecf901', '#cbd800', '#98a200', '#4d5309')]
def symbole(a, b, C, RA=.27):                                                             # distance signee au symbole ; (a, b) en carres, trou central entre 0 et 1
    d = np.full(a.shape, 9., 'f4')
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): d = np.minimum(d, np.maximum((abs(a - .5 - i) - .5)*.888, abs(b - .5 - j) - .5))
    for ca, cb, i, j in ((RA, 1-RA, 0, 0), (1-RA, RA, 0, 0), (-RA, 1+RA, -1, 1), (1+RA, -RA, 1, -1)):
        sa, sb = (-1, 1) if (i, j) == (0, 0) and ca == RA else (1, -1) if (i, j) == (0, 0) else (1, -1) if i == -1 else (-1, 1); w = ((a - ca)*sa > 0) & ((b - cb)*sb > 0) & (a > i) & (a < i+1) & (b > j) & (b < j+1); d = np.where(w, np.minimum(d, RA - np.hypot(a - ca, b - cb)), d)
    return d*C
def hasard(a, b, g): v = np.sin(a*127.1 + b*311.7 + g*74.7)*43758.5453; return v - np.floor(v)
def raceware(s):                                                                          # le damier du logo, en petits carres, avec des lignes qui sautent comme une image qui decroche
    C = .046; HT = .40; milieu = courbe([(-3.2, .57), (-2.3, .57), (-1.95, .55), (-1.65, .38), (-1.35, .22), (-.90, .12), (-.50, .20), (-.20, .33), (.05, .50), (.30, .74), (.70, .90), (1.30, .99), (1.65, .97), (1.90, .78), (2.12, .56), (2.35, .60), (2.55, .92), (2.80, 1.35), (4, 2.2)])      # hauteur du passage du noir au jaune, du milieu du nez au milieu du hayon
    U = np.where(s.av, s.y - np.maximum(.88 - s.ax, 0), s.s); q = np.digitize(U, np.arange(-3.3, 3.6, .05)); ar = s.ar & (s.ny > .3); axe = lambda m: (lambda e, k: (lambda c: np.interp(c, k*.05 - 3.325, e)))(np.array([np.median(s.ax[m & (q == j)]) for j in np.unique(q[m])]), np.unique(q[m]))
    ax_av, ax_ar = axe(s.av & (s.ny < -.35)), axe(ar)
    def champ(m, u, v, sens, f):                                                          # f(centre du carre) = part de jaune
        I_ = np.flatnonzero(m); u, v, sens = u[I_], v[I_], sens[I_] if np.ndim(sens) else sens; jaune = np.zeros(len(I_), 'f4'); nu = np.zeros(len(I_), 'f4'); w = s.w/4
        for du, dv in ((-w, -w), (w, -w), (-w, w), (w, w)):
            vv = v + dv; a = (u + du - S_RW*vv)/C; j = np.floor(vv/C); i = np.floor(a); vc = (j + .5)*C; uc = (i + .5)*C + S_RW*vc; g = np.floor(j/2); saut = np.where(hasard(g, 0, 3) < .45, (hasard(g, 1, 5) - .5)*.42, 0); lg = 1 + np.floor(hasard(j, 2, 7)*3.2); k = f(sens*uc, vc, saut)
            e = k - .5*((3*i + 5*j) % 8 + .5)/8 - .5*hasard(np.floor(i/lg), j, 11); r = np.where(e > .30, 0, np.where(e > .15, 1, np.where(e > .02, 2, np.where(e > -.07, 3, 4)))); r = np.where((r == 0) & (sens*uc < -.86) & (hasard(np.floor(i/lg), j, 23) < .22*np.clip((2.6 - k)/1.4, 0, 1)), 1, r); t = r < 4; jaune += t/4; nu += np.where(t, np.array(TONS + [0])[r], 0)/4
        s.P[I_] = np.stack([jaune, 1 - jaune, 0*jaune], 1); s.b[I_] = np.where(jaune > 0, nu/np.maximum(jaune, 1e-6), 1)[:, None]
    cote = lambda *vides: lambda yc, vc, saut: .5 + (vc - milieu(yc + saut))/HT - 1.6*fondu(np.min([d(yc, vc) for d in vides], 0), .09)
    SY, SZ, SW = .62, .65, .77; c = SW*462/542/3; croix = lambda y, z: np.minimum(boite(y - SY - S_RW*(z - SZ), z - SZ, -1.5*c, 1.5*c, -.5*c, .5*c), boite(y - SY - S_RW*(z - SZ), z - SZ, -.5*c, .5*c, -1.5*c, 1.5*c))      # le symbole, du bas de porte au bas des vitres ; les carres entrent dans ses creux
    u, sens, nez = U, 1, s.av                                                              # cote droit = miroir du gauche, comme le nez et le hayon
    champ(~s.dessus & ~nez & ~s.ar, u, s.z, sens, cote(croix, lambda y, z: boite(y, z, .97, 1.23, 1.08, 1.29)))      # deuxieme vide : le numero de course
    champ(nez, u, s.z, sens, cote(lambda y, z: boite(ax_av(y), z, .28, .47, .445, .505)))
    champ(s.ar, u, s.z, sens, cote(lambda y, z: boite(ax_ar(y), z, 0, .37, .76, .84), lambda y, z: boite(ax_ar(y), z, 0, .49, .43, .56)))
    champ(s.est('hood'), s.y, s.ax, 1, lambda y, x, saut: .5 + (x - BANDE(y + saut) - .055)/.17 - 1.6*fondu(boite(y, x, -1.65, -1.25, 0, .225), .05))
    c = BANDE(s.y); h = s.est('vivace_roof') & ~s.est('roof_rack'); s.P[h] = (1, 0, 0); s.b[h] = 1; s.couche(s.bord(s.ax - c)*h, N); s.couche(s.bord(abs(s.ax - c - .022) - .006)*h, N)
    dessous(s); s.couche(s.bord(abs(s.z - .380) - .006)*s.est('bumper_R')*(s.ny > .15), J)      # filet du bouclier arriere, a la hauteur de celui de la livree d'usine
    A, C = logo('raceware', slice(0, 543)); s.pose((A, C), 'g', (SY, SZ), SW, clair=B, angle=1e-6, nom='symbole gauche'); s.pose((A[:, ::-1], C[:, ::-1]), 'd', (-SY, SZ), SW, clair=B, angle=1e-6, nom='symbole droit')
    s.pose((A, C), 'capot', (0, -1.45), .45, clair=B, nom='symbole capot'); s.pose(logo('raceware'), 'arriere', (0, .80), .70, clair=B, nom='raceware hayon')
    sponsors(s, ('oilex', 'dreid', 'eshock'), ('selecta', 'driftgear'), ('oilex', 'dreid', 'eshock', 'selecta'), N, B, B, lambda c: (.62, .38, 0) if c == N else (0, .55, .45)); bandeau('raceware', logo('raceware'), N, J, J)
# ---------------------------------------------------------------- Oilex : un film d'huile qui coule de l'avant bleu nuit vers l'arriere bleu clair ; le O geant et ses ondes sur l'aile arriere
def oilex(s):
    PO = (.72, .74, 1.02, .38, 31); EL, BL, CY, ME = J, teinte('#0a2fa8'), teinte('#19b7ff'), teinte('#8df5e6'); y, z = s.y, s.z; q = (z - .80) + .5*np.maximum(.86 - s.ax, 0); yy = 1.17*(y + 2.2)      # un champ dans l'espace : aucune rupture aux joints
    w = lambda p, r, d: np.sin(p*yy + r*q + d + .5*np.sin(.7*p*yy + .4*r*q)); f = .08 + .225*yy + .62*np.clip(q, -.6, .6) + .080*w(1.7, 3.0, .6) + .035*w(3.1, -4.5, 2.1); g = .75; s.couche(np.ones(len(y)), N)
    for d, but in ((penche(y, z, *PO) + 9*(s.dessus | s.av), .75), (boite(s.ax, y, -1, .48, -1.90, -1.10) + 9*~s.est('hood'), .46)): v = fondu(d - .02, .16); f = f + v*(but - f)      # les nappes s'ecartent autour du nom : aucun trait dessous
    for n, (c, t) in ((.34, (B, BL)), (.58, (EL, 1.)), (.94, (B, CY))): s.couche(s.bord((n - f)/g), c, t)
    for n, l, (c, t) in ((.30, .0050, (B, BL)), (.54, .0050, (EL, 1.)), (.90, .0070, (B, CY)), (.925, .0035, (B, ME))): s.couche(s.bord(abs(n - f)/g - l), c, t)      # reflets fins devant chaque nappe
    m = ~s.dessus & ~s.av; libre = 1 - fondu(penche(y, z, *PO) - .07, .03); r = np.hypot(s.s - 1.62, z - .79)
    s.couche(m*s.bord(abs(r - .27) - .060), B, teinte('#7fdcff')); s.couche(m*s.bord(r - .085), B, teinte('#7fdcff'))
    for k in range(1, 4): s.couche(m*libre*s.bord(abs(r - .33 - .045*k) - .0062 + .0010*k), B, teinte('#7fdcff'))
    dessous(s)
    s.flancs(logo('oilex'), PO[0], PO[1], PO[2], angle=PO[4], clair=B, nom='oilex flanc'); s.pose(logo('oilex'), 'capot', (0, -1.68), .80, clair=B, nom='oilex capot'); s.pose(logo('oilex'), 'arriere', (0, .800), .42, clair=N, nom='oilex hayon')
    sponsors(s, ('dreid', 'eshock', 'selecta'), ('driftgear', 'folk'), ('dreid', 'eshock', 'selecta', 'driftgear'), B, B, N, lambda c: (.4, .6, 0) if c == N else (.3, 0, .7)); bandeau('oilex', logo('oilex'), N, B, J, .34)
# ---------------------------------------------------------------- Blastr : explosion jaune, orange, rouge, violet vers l'arriere sombre, bords en eclats et trame de points
def _pointes(phi, graine, n, court, long_):
    g = np.random.default_rng(graine); g.uniform(0, 1, n); c = np.sort((np.linspace(0, 1, n+1)[:-1] + g.uniform(-.3, .3, n)/n) % 1); L = g.uniform(court, long_, n)*np.where(np.arange(n) % 2, 1, .55); so = c + (np.r_[c[1:], c[0]+1] - c)*g.uniform(.35, .65, n)
    X = np.concatenate([c, so]); Y = np.concatenate([np.zeros(n), L]); o = np.argsort(X); X, Y = X[o], Y[o]; X = np.r_[X-1, X, X+1]; Y = np.tile(Y, 3); return np.interp(phi, X, Y).astype('f4')
def mot_blastr():                                                                         # les lettres seules, sans l'anneau, remises droites
    A, C = logo('blastr'); h, w = A.shape; L = Image.fromarray((A*C*255).astype(np.uint8)).transform((w, h + 340), Image.AFFINE, (1, 0, 0, -.1534, 1, 0), Image.BICUBIC); L = L.crop(L.getbbox()); L = L.crop((0, int(.25*L.height), L.width, int(.62*L.height))); a = np.asarray(L.crop(L.point(lambda v: 255*(v > 60)).getbbox()), 'f4')/255; return a, np.ones_like(a)
def blastr(s):
    PB = (.90, .79, 1.29, .24, 25)
    x, y, z, ax = s.x, s.y, s.z, s.ax; JA, NU = J, N; OR, RO, VI = teinte('#ff8a00'), teinte('#ff2e4d'), teinte('#b3127e'); s.couche(np.ones(len(x)), NU); phi = (np.arctan2(z - .45, ax*.85)/(2*np.pi)) % 1; yy = 1.17*(y + 2.2) - 1.1; u = yy + .35*(ax - .5) - .25*(z - .4)
    u = u + 2.2*np.clip(1 - (np.minimum(penche(y, z, *PB) - .02, boite(y, z, .36, 9, 0, .62)) + 9*(s.dessus | s.av))/.24, 0, 1)      # les pointes s'arretent avant le logo de la porte
    fer = np.where((ax > .62) & ~s.dessus & ~s.av, np.interp(abs(z - .675), (0, .125, .21), (1.45, 1.2, 0)), 0)      # une grande pointe jaune unie porte les sponsors
    for k, (y0, n, a, b, c, t) in enumerate(((1.10, 34, .5, 2.2, B, VI), (.70, 30, .4, 1.8, B, RO), (.25, 26, .3, 1.4, B, OR), (-.35, 24, .25, 1.10, JA, 1.))):
        e = np.maximum(_pointes(phi, 7 + k, n, a, b), fer - .35*(3 - k)*(fer > 0)); d = u - y0 - e; s.couche(s.bord(d*.22), c, t)
        if k < 3:                                                                         # trame de points au contact des couleurs
            v = np.where(abs(s.nx) > .7, z, x); g = .026; a1, b1 = (y + v)/g/1.414, (y - v)/g/1.414; r = np.hypot(a1 - np.round(a1), b1 - np.round(b1)); dens = np.clip(1 - (u - y0 + .15 - .55*e)/.55, 0, 1)*np.clip((u - y0 + .75)/.3, 0, 1)*.42; q = ((B, RO), (B, OR), (JA, 1.))[k]; s.couche(np.clip(.5 - (r - dens)*g/s.w, 0, 1)*(dens > .05)*(d < 0), *q)
    d = (u - .25 - np.maximum(_pointes(phi, 9, 26, .3, 1.4), fer - .35*(fer > 0)))*.22; s.couche(s.bord(abs(d - .012) - .004), N); dessous(s)
    s.flancs(mot_blastr(), PB[0], PB[1], PB[2], angle=PB[4], clair=B, nom='blastr flanc'); s.pose(mot_blastr(), 'capot', (0, -1.70), .88, clair=N, nom='blastr capot')      # grand, d'une attache a l'autre (le pilote d'essai, 29/12/2026 : « tres petit ») ; la rampe, en option, le cache
    s.pose(logo('blastr'), 'arriere', (0, .800), .42, clair=B, noir=N, nom='blastr hayon')
    sponsors(s, ('oilex', 'dreid', 'eshock'), ('selecta', 'driftgear'), ('oilex', 'dreid', 'eshock', 'selecta'), N, N, B, lambda c: (.55, .45, 0) if c == N else (0, .5, .5)); bandeau('blastr', logo('blastr'), N, B, J, .30)
# ---------------------------------------------------------------- Unlimited : camouflage en eclats, noir, gris et blanc ; le nom en rouge
def texte(t, police='Kanit-BlackItalic.ttf', h=500):
    f = ImageFont.truetype(os.path.expandvars('%LOCALAPPDATA%/Microsoft/Windows/Fonts/') + police, h); b = f.getbbox(t); im = Image.new('L', (b[2] + 20, b[3] + 20)); ImageDraw.Draw(im).text((10, 0), t, font=f, fill=255); im = im.crop(im.getbbox()); a = np.asarray(im, 'f4')/255; return a, np.ones_like(a)
def unlimited(s):
    import matplotlib.tri as mt
    crete = courbe([(-2.2, .72), (-1.9, .80), (-1.4, .90), (-.8, 1.0), (4, 1.0)])(s.y); sg = np.where(s.g, 1, -1); u = np.where(s.av, s.y - np.maximum(.88 - s.ax, 0), s.s); w = np.where(s.dessus, s.x, sg*(.80 + crete - s.z))      # deplie : une seule nappe d'un bas de caisse a l'autre, par le capot et le toit
    r = np.random.default_rng(9); taille = lambda q: .052 + .040*(np.sin(2.1*q[0] + 1.3) + np.sin(3.3*q[1] + .7*q[0]) > .3) + .035*r.random(); P = np.zeros((0, 2)); D = np.zeros(0)
    for q in np.stack((r.uniform(-3.6, 3.6, 26000), r.uniform(-1.9, 1.9, 26000)), 1):
        d = taille(q)
        if not len(P) or (np.hypot(*(P - q).T) > np.minimum(d, D)).all(): P = np.vstack((P, q)); D = np.append(D, d)
    T_ = mt.Triangulation(P[:, 0], P[:, 1]); cherche = T_.get_trifinder(); c = P[T_.triangles].mean(1); n = len(c); K = [(r.normal(0, 2.6, 2), r.normal(), r.random()*6.28) for _ in range(16)]; g = sum(a*np.cos(c @ k + f) for k, a, f in K); g = g/g.std() + .62*r.normal(size=n); t = np.array((.012, .030, .085, .22, .47, .72))[np.digitize(g, np.quantile(g, [.25, .46, .60, .73, .87]))]
    pente = r.normal(size=(n, 2)); pente /= np.linalg.norm(pente, axis=1)[:, None]; force = r.uniform(.8, 2.6, n); V = np.zeros(len(u), 'f4')
    for i in range(0, len(u), 1000000):
        A = np.stack((u[i:i + 1000000], w[i:i + 1000000]), 1).astype(float); k = np.maximum(cherche(A[:, 0], A[:, 1]), 0); V[i:i + 1000000] = t[k]*np.clip(1 + ((A - c[k])*pente[k]).sum(1)*force[k]*3, .55, 1.5)      # leger degrade dans chaque eclat, comme une facette
    a = np.clip((V - .004)/(.90 - .004), 0, 1); s.P[:] = np.stack((1 - a, a, 0*a), 1)
    m = ~s.dessus & ~s.av & ~s.ar; s.couche(m*s.bord(penche(s.y, s.z, .90, .76, 1.32, .167, 26) - .028), J); m = s.ar & (s.ny > .2); s.couche(m*s.bord(boite(s.ax, s.z, -1, .41, .735, .865) - .012), J); m = s.est('hood'); s.couche(m*s.bord(boite(s.ax, s.y, -1, .46, -1.745, -1.555) - .012), J)      # plaques noires sous le nom
    s.couche(s.est('tailgate_spoiler', 'rear_wing')*1., J); L = texte('UNLIMITED'); s.flancs(L, .90, .76, 1.32, angle=26, clair=2, nom='unlimited flanc'); s.pose(L, 'arriere', (0, .800), .72, clair=2, nom='unlimited hayon'); s.pose(L, 'capot', (0, -1.65), .84, clair=2, nom='unlimited capot')
    bandeau('unlimited', L, 0, 2, 2, .46)
DECOS = {'raceware': raceware, 'oilex': oilex, 'blastr': blastr, 'unlimited': unlimited}
if __name__ == '__main__':
    os.makedirs(T, exist_ok=True); releve(sys.argv[1])
    for n in sys.argv[2:] or DECOS: t = Toile(); DECOS[n](t); t.ecrit(n); del t
