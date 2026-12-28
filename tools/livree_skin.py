# Livree 1B en skin colorable du jeu.   python Outils/livree_skin.py [apercu]   -> D:/rallye2_livree/skin/
# Deux planches UV1 4096 x 2048 : le masque (rouge = peinture 1, vert = peinture 2, bleu = peinture 3) et la valeur (blanc, plus sombre pour le ton sur ton).
# Le jeu melange les trois peintures en lumiere lineaire (shadergen.h.hlsl, getColorPalette) : les poids sont calcules pour retrouver le fondu du croquis.
import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import livree_variantes as V, livree_propositions as Q
T = 'D:/rallye2_livree/'; S = T + 'skin/'; W, H, SS = 4096, 2048, 2; os.makedirs(S, exist_ok=True)
P1, P2, P3 = (134, 204, 10), (15, 16, 18), (238, 240, 239)                                # peintures d'usine : vert, noir, blanc
lin = lambda c: np.where(np.asarray(c, float)/255 <= .04045, np.asarray(c, float)/255/12.92, ((np.asarray(c, float)/255 + .055)/1.055)**2.4)
srgb = lambda l: 255*np.where(l <= .0031308, l*12.92, 1.055*np.maximum(l, 1e-9)**(1/2.4) - .055)
def courbe(k):                                                                            # part de noir en lineaire donnant le meme vert que le fondu du croquis
    v, n = float(P1[1]), float(P2[1]); return ((lin(v) - lin(v*(1 - k) + n*k))/(lin(v) - lin(n))).astype(np.float32)
def jeu(rouge, vert, bleu, ton, somb, gris):                                              # les toiles de la 1B avec d'autres couleurs
    V.VERT, V.NOIR, V.BLANC, V.TON, V.SOMB = rouge, vert, bleu, ton, somb; Q.VERT, Q.NOIR, Q.BLANC = rouge, vert, bleu; V.COURBE = courbe
    V.GEANT_AR = V.GEANT_AR[:3] + (gris,) + V.GEANT_AR[4:]; return V.b_()
def gris(c): return (int(round(float(srgb(lin(c[1])/lin(P1[1]))))),)*3
G2 = int(round(255*float((lin(52) - lin(16))/(lin(240) - lin(16))))); G2 = (0, 255 - G2, G2)   # gris du grand logo arriere : un peu de peinture 3 dans la 2
_tr = Q.trame
def trame(t, dens, pas, c, *a):                                                           # garde a part le motif seul et le fond sans motif, pour les zones qui tournent
    t.sans = t.im.copy(); t.motif = V.cot((0, 0, 0)) if t.im.width > t.im.height*1.5 else None
    if t.motif is None: import copy; t.motif = copy.copy(t); t.motif.im = Image.new('RGB', t.im.size); t.motif.d = ImageDraw.Draw(t.motif.im)
    _tr(t.motif, dens, pas, (255,)*3, *a); t.enc = c; _tr(t, dens, pas, c, *a)
Q.trame = trame
def reperes():                                                                            # contour de la voiture la ou commencent l'arrondi des ailes (z .875) et celui des coins arriere (x .50)
    a, b = [], []
    for nom, _, p in points():
        if 'fender_cut' in nom: a.append(p[abs(p[:, 2] - .875) < .006])
        if 'bumper_race_R' in nom or nom == 'vivace_tailgate_a': b.append(p[abs(abs(p[:, 0]) - .5) < .006])
    def table(q, i, v, pas=.02):
        k = np.round(q[:, i]/pas).astype(int); u = np.unique(k); return u*pas, np.array([v[k == j].max() for j in u])
    a, b = np.concatenate(a), np.concatenate(b); return table(a, 1, abs(a[:, 0])), table(b, 2, b[:, 1])
def deroule(t, x, z, x2, z2):                                                             # fond a sa vraie place, motif suivi le long de la surface
    k = t.motif.lit(x2, z2)[:, :1].astype(np.float32)/255; o = t.im; t.im = t.sans; f = t.lit(x, z).astype(np.float32); t.im = o; return (f*(1 - k) + np.array(t.enc, np.float32)*k + .5).astype(np.uint8)
def couleur(nom, p, vues, rep):
    c = Q.couleur(nom, p, vues); x, y, z = p.T; g = abs(x)
    if 'fender_cut' in nom:
        for cote, m in (('G', x > 0), ('D', x < 0)):
            m = m & (z > .875)
            if m.any(): d = np.maximum(np.interp(y[m], *rep[0]) - g[m], 0); s = 1 if cote == 'G' else -1; c[m] = deroule(vues[cote], s*y[m], z[m], s*y[m], z[m] + d)
    if 'bumper_race_R' in nom or nom == 'vivace_tailgate_a':
        m = (g > .5) & (z > .392)
        if m.any(): d = np.maximum(np.interp(z[m], *rep[1]) - y[m], 0); l = g[m] + d; l = l - .088*np.ceil(np.maximum(l - .92, 0)/.088); c[m] = deroule(vues['dos'], -x[m], z[m], -np.sign(x[m])*l, z[m])   # au-dela de la toile, le motif se repete
    return c
def points():                                                                             # place de chaque point de la planche sur la voiture
    Z = np.load(T + 'scene.npz'); h, w = H*SS, W*SS
    for k in Z.files:
        if not k.endswith('|p') or k.split('|')[2] != 'vivace': continue
        p = Z[k].reshape(-1, 3, 3).astype(float); u = Z[k[:-1] + 'v'].reshape(-1, 3, 2).astype(float); XY, PP = [], []
        ok = np.isfinite(u).all((1, 2)) & (np.ptp(u, axis=1).max(1) > 1e-6) & (u.min((1, 2)) >= 0) & (u.max((1, 2)) <= 1)
        for a, q in zip(u[ok]*[w, -h] + [0, h], p[ok]):
            x0, y0 = np.maximum(np.floor(a.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(a.max(0) + 1).astype(int), (w, h)); e1, e2 = a[1] - a[0], a[2] - a[0]; d = e1[0]*e2[1] - e1[1]*e2[0]
            if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; fx, fy = X + .5 - a[0, 0], Y + .5 - a[0, 1]; b1 = (fx*e2[1] - fy*e2[0])/d; b2 = (fy*e1[0] - fx*e1[1])/d; m = (b1 >= -.02) & (b2 >= -.02) & (b1 + b2 <= 1.02)
            if m.any(): XY.append(np.stack((X[m], Y[m]), 1).astype(np.int32)); PP.append((q[0] + b1[m][:, None]*(q[1] - q[0]) + b2[m][:, None]*(q[2] - q[0])).astype(np.float32))
        if XY: yield k.split('|')[1], np.concatenate(XY), np.concatenate(PP)
def planche(vues, fond, sortie, rep):
    h, w = H*SS, W*SS; I = np.empty((h, w, 3), np.uint8); I[:] = fond; plein = np.zeros((h, w), bool)
    for nom, XY, PP in points(): I[XY[:, 1], XY[:, 0]] = couleur(nom, PP, vues, rep); plein[XY[:, 1], XY[:, 0]] = True
    for _ in range(12):                                                                   # debord autour des morceaux
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(plein, s, ax) & ~plein; I[r] = np.roll(I, s, ax)[r]; plein |= r
    im = Image.fromarray(I).resize((W, H), Image.BOX); ImageDraw.Draw(im).rectangle((0, H - 24, 24, H), fill=fond)   # coin (0, 0) en peinture 1, comme les skins du jeu
    im.save(sortie); return im
def compose(m, b, c=(P1, P2, P3)):                                                        # la formule du jeu
    out = np.empty((*np.asarray(m).shape[:2], 3), np.uint8); m = np.asarray(m, np.float32); b = np.asarray(b, np.float32)
    for y in range(0, len(m), 256):
        q = m[y:y + 256]; q = q/(q.sum(-1, keepdims=True) + 1e-6); out[y:y + 256] = np.clip(srgb((q @ np.array([lin(x) for x in c], np.float32))*lin(b[y:y + 256])) + .5, 0, 255)
    return Image.fromarray(out)
def pare_soleil():                                                                        # bandeau du jeu (maillage vivace_sunstrip) : 2048 x 512 points = 1,265 m x 0,32 m, il ne montre que v .102 a .915
    m = Image.new('RGB', (2048, 512), (0, 255, 0)); s = Image.fromarray((V.SP['clockwise']*255).astype(np.uint8)); l = int(.56/1.265*2048); s = s.resize((l, int(l*s.height/s.width)), Image.LANCZOS)
    m.paste((0, 0, 255), (1024 - l//2, int(512*(1 - .50)) - s.height//2), s); m.paste((255, 0, 0), (0, int(512*(1 - .102 - .030)), 2048, 512)); return m
if __name__ == '__main__':
    R, N, B = (255, 0, 0), (0, 255, 0), (0, 0, 255); F = (255,)*3
    rep = reperes(); m = planche(jeu(R, N, B, R, R, G2), R, S + 'masque.png', rep); b = planche(jeu(F, F, F, gris((112, 178, 4)), gris((52, 122, 12)), F), F, S + 'valeur.png', rep)
    compose(m, b).save(S + 'planche_usine.png'); q = pare_soleil(); q.save(S + 'bandeau_masque.png'); compose(q, Image.new('RGB', q.size, F)).save(S + 'bandeau.png'); print('gris arriere', G2, 'ton', gris((112, 178, 4)), 'somb', gris((52, 122, 12)))
