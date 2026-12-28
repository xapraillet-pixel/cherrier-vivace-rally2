# Livree d'usine de la Vivace Rally2.   python Outils/livree_dessin.py [sortie.png]   -> planche UV1 4096 x 2048
# Tout est dessine sur la voiture (vues de cote, dessus, face, dos, en metres), puis reporte sur la planche par la position reelle de chaque point : les traits passent d'une piece a l'autre sans decalage.
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
T = 'D:/rallye2_livree/'; W, H, SS = 4096, 2048, 2
VERT, NOIR, BLANC, GRIS, FONCE = (134, 204, 10), (13, 14, 15), (240, 242, 240), (92, 95, 98), (44, 112, 14)
# ---------------------------------------------------------------- lettres a nous : trait constant, angles arrondis, extremites droites
def arrondi(p, r):
    p = [np.array(q, float) for q in p]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu*.49, lv*.49); A, B = b + u/lu*k, b + v/lv*k; o += [(1 - t)**2*A + 2*t*(1 - t)*b + t*t*B for t in np.linspace(0, 1, 9)]
    return np.array(o + [p[-1]])
def glyphe(c, g):
    a = g/2; L = {'I': g, '1': .5, 'M': 1.2, 'V': 1.08, 'A': 1.08, 'Y': 1.04, 'T': .92, 'L': .84, 'E': .88, '-': .6, ' ': .42}.get(c, .96); b, m, d = 1 - a, .5, L - a
    S = {'C': [[(9, b), (a, b), (a, a), (9, a)]], 'E': [[(9, b), (a, b), (a, a), (9, a)], [(a, m), (L*.93, m)]], 'H': [[(a, -1), (a, 2)], [(d, -1), (d, 2)], [(a, m), (d, m)]], 'I': [[(a, -1), (a, 2)]],
         'R': [[(a, -1), (a, b), (d, b), (d, .43), (a, .43)], [(L*.42, .43), (d + .02, -.12)]], 'P': [[(a, -1), (a, b), (d, b), (d, .4), (a, .4)]], 'L': [[(a, 2), (a, a), (9, a)]], 'O': [[(L/2, b), (a, b), (a, a), (d, a), (d, b), (L/2, b)]],
         'V': [[(a - .05, 1.12), (L/2, .02), (d + .05, 1.12)]], 'A': [[(a - .05, -.12), (L/2, .98), (d + .05, -.12)], [(L*.25, .3), (L*.75, .3)]], 'Y': [[(a - .04, 1.1), (L/2, .42), (d + .04, 1.1)], [(L/2, .45), (L/2, -1)]],
         'T': [[(-1, b), (9, b)], [(L/2, b), (L/2, -1)]], 'M': [[(a, -1), (a, b + .02), (L/2, .3), (d, b + .02), (d, -1)]], 'S': [[(9, b), (a, b), (a, m), (d, m), (d, a), (-9, a)]], '2': [[(-9, b), (d, b), (d, m), (a, m), (a, a), (9, a)]], ' ': [], '-': [[(0, m), (L, m)]]}[c]
    return L, [arrondi(q, .06 if c in 'VAYM' else .24) for q in S]
def mot(t, px, g=.2, esp=.2, pente=.2):                                                   # masque 0-1, hauteur px pixels
    G = [glyphe(c, g) for c in t]; tot = sum(l for l, _ in G) + esp*(len(t) - 1); w = int((tot + pente + .04)*px); Y, X = np.mgrid[0:px, 0:w].astype(np.float32); y = 1 - (Y + .5)/px; x = (X + .5)/px - pente*y; M = np.zeros((px, w), np.float32); o = 0.
    for l, S in G:
        i0, i1 = max(0, int(o*px) - 2), min(w, int((o + l + pente)*px) + 3); xx, yy = x[:, i0:i1] - o, y[:, i0:i1]; dm = np.full(xx.shape, 9., np.float32)
        for q in S:
            for A, B in zip(q[:-1], q[1:]): e = B - A; t_ = np.clip(((xx - A[0])*e[0] + (yy - A[1])*e[1])/max(e @ e, 1e-9), 0, 1); dm = np.minimum(dm, np.hypot(xx - A[0] - t_*e[0], yy - A[1] - t_*e[1]))
        s = np.maximum(dm - g/2, np.maximum(-xx, xx - l)); M[:, i0:i1] = np.maximum(M[:, i0:i1], np.clip(.5 - s*px, 0, 1)); o += l + esp
    return M
def logo(px):                                                                             # embleme Cherrier du jeu, relisse
    a = Image.open(T + 'tex/vivace_logo_o.data.png').convert('L').crop((0, 0, 236, 256)); a = a.crop(a.point(lambda v: 255*(v > 90)).getbbox()); a = a.resize((int(px*a.width/a.height), px), Image.BICUBIC).filter(ImageFilter.GaussianBlur(px/110)); return np.clip((np.asarray(a, np.float32)/255 - .45)*px/40 + .5, 0, 1)
# ---------------------------------------------------------------- toiles en metres
class Toile:
    def __init__(s, x0, x1, z0, z1, fond, r=1600): s.x0, s.z1, s.r = x0, z1, r; s.im = Image.new('RGB', (int((x1 - x0)*r), int((z1 - z0)*r)), fond); s.d = ImageDraw.Draw(s.im)
    def px(s, P): return [((x - s.x0)*s.r, (s.z1 - z)*s.r) for x, z in P]
    def forme(s, P, c): s.d.polygon(s.px(P), fill=c)
    def pose(s, M, x, z, h, c, ancre='g', rot=0):                                         # x, z = bas du texte ; ancre g / c / d ; h en metres
        k = h*s.r/M.shape[0]; m = Image.fromarray((M*255).astype(np.uint8)).resize((max(1, int(M.shape[1]*k)), max(1, int(M.shape[0]*k))), Image.LANCZOS)
        if rot: m = m.rotate(rot, expand=True, resample=Image.BICUBIC)
        X, Y = s.px([(x, z)])[0]; X -= {'g': 0, 'c': m.width/2, 'd': m.width}[ancre]; s.im.paste(Image.new('RGB', m.size, c), (int(X), int(Y - m.height)), m)
    def lit(s, x, z): a = np.asarray(s.im); return a[np.clip(((s.z1 - z)*s.r).astype(int), 0, a.shape[0] - 1), np.clip(((x - s.x0)*s.r).astype(int), 0, a.shape[1] - 1)]
def lame(P, r=.05): return [tuple(q) for q in arrondi(list(P), r)]
def ferme(P, R):                                                                          # contour ferme, un rayon par sommet
    n = len(P); P = [np.array(p, float) for p in P]; o = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]; r = R[i]
        if r <= 0: o.append(b); continue
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); k = min(r, lu*.49, lv*.49); A, B = b + u/lu*k, b + v/lv*k; o += [(1 - t)**2*A + 2*t*(1 - t)*b + t*t*B for t in np.linspace(0, 1, 15)]
    return [tuple(q) for q in o]
# ---------------------------------------------------------------- le dessin
def genou(k, l, h=1.25, b=.20, r=.10):                                                      # un chevron parallele a la lame : pointe en k, epaisseur l au genou, s'effile vers le bas
    pente_h, pente_b = 1.205, .605/.80; return ferme([(k + (h - .665)*pente_h, h), (k, .665), (k + (.665 - b)/pente_b, b), (k + l, .665), (k + l*1.0 + (h - .665)*pente_h, h)], [0, r, 0, r*.8, 0])
def cote(s):                                                                              # s = 1 gauche (avant a gauche de l'image), -1 droite
    t = Toile(-2.35, 2.35, 0, 1.55, VERT); f = lambda P: [(s*y, z) for y, z in P]
    # echos devant la lame : de plus en plus fins vers l'avant
    for k, l, b in ((-.150, .062, .24), (-.262, .040, .31), (-.352, .024, .38), (-.424, .012, .45)): t.forme(f(genou(k, l, 1.25, b)), FONCE)
    # la lame : descend du toit, genou sur la porte arriere, finit en pointe devant la roue arriere
    t.forme(f(ferme([(1.62, 1.50), (1.00, 1.50), (.10, .665), (.90, .06), (.43, .665), (1.62, 1.20)], [0, 0, .10, 0, .07, 0])), NOIR)
    t.forme(f(ferme([(1.62, 1.172), (.468, .665), (.83, .20), (.495, .665), (1.62, 1.150)], [0, .07, 0, .07, 0])), BLANC)
    t.forme(f(ferme([(.66, 1.25), (-.045, .665), (.50, .253), (.012, .665)], [0, .10, 0, .085])), BLANC)
    for k, l in ((.560, .050), (.655, .032), (.733, .019), (.797, .010)): t.forme(f(ferme([(k + .55*1.924, 1.215), (k, .665), (k + .30, .29), (k + l, .665), (k + l*1.0 + .55*1.924, 1.215)], [0, .07, 0, .06, 0])), FONCE)   # memes echos derriere, de plus en plus fins vers l'arriere
    # coins : la lame des boucliers continue sur les elargisseurs
    t.forme(f([(1.52, .10), (2.35, .10), (2.35, .64), (1.88, .604), (1.52, .34)]), NOIR); t.forme(f([(1.52, .366), (1.88, .628), (2.35, .664), (2.35, .682), (1.88, .646)]), BLANC)
    t.forme(f([(-1.60, .10), (-2.35, .10), (-2.35, .56), (-1.86, .547), (-1.60, .40)]), NOIR); t.forme(f([(-1.60, .428), (-1.86, .572), (-2.35, .585), (-2.35, .60), (-1.86, .588)]), BLANC)
    # bas de caisse : lame couchee qui part de la roue avant
    t.forme(f([(-1.0, .10), (-1.0, .400), (.36, .205), (.36, .10)]), NOIR); t.forme(f([(-1.0, .428), (.20, .238), (-1.0, .414)]), BLANC)
    # epaule de l'aile avant : aiguille qui file du phare vers la porte
    t.forme(f([(-1.78, .800), (-1.30, .872), (-.60, .845), (-1.28, .838)]), NOIR)
    return t
def dessus():                                                                             # vue de dessus, l'avant en haut, la gauche de la voiture a gauche
    t = Toile(-1.05, 1.05, -2.3, 2.3, VERT)
    for k, l in ((1.62, .070), (1.50, .044), (1.405, .026), (1.325, .013)): t.forme(ferme([(-.30, k - .30), (0, k), (.30, k - .30), (0, k - l)], [0, .05, 0, .04]), FONCE)   # memes echos, au milieu du capot, pointe vers l'avant
    for s in (1, -1):
        t.forme([(s*x, y) for x, y in ((.80, .80), (.385, .80), (.300, 1.17), (.405, 1.93), (.475, 1.17))], NOIR)      # le noir du pare-brise avance en lame le long des ouies et finit en pointe pres du phare
        t.forme([(s*x, y) for x, y in ((.350, .80), (.262, 1.17), (.352, 1.80), (.279, 1.17), (.362, .80))], BLANC)
    return t
def toit():
    t = Toile(-1.05, 1.05, -2.3, 2.3, NOIR); t.pose(logo(900), 0, -1.00, .72, VERT, 'c')
    for s in (1, -1): t.forme([(s*x, y) for x, y in ((.60, -1.40), (.47, .10), (.535, -1.40))], VERT); t.forme([(s*x, y) for x, y in ((.505, -1.40), (.445, -.25), (.485, -1.40))], BLANC)
    return t
def face():
    t = Toile(-1.1, 1.1, 0, 1.5, VERT)
    for s in (1, -1): t.forme([(s*x, z) for x, z in ((1.1, .60), (.44, .425), (.80, .30), (1.1, .30))], NOIR); t.forme([(s*x, z) for x, z in ((1.1, .640), (.50, .468), (1.1, .618))], BLANC)
    return t
def dos():
    t = Toile(-1.1, 1.1, 0, 1.6, VERT)
    for s in (1, -1): t.forme([(s*x, z) for x, z in ((1.1, .66), (.36, .385), (.62, .25), (1.1, .25))], NOIR); t.forme([(s*x, z) for x, z in ((1.1, .702), (.44, .441), (1.1, .680))], BLANC)
    t.pose(logo(900), 0, .605, .365, NOIR, 'c'); return t
def bandeau():                                                                            # pare-brise : embleme et deux jeux d'aiguilles, aucun mot
    im = Image.new('RGB', (2048, 192), (9, 10, 11)); d = ImageDraw.Draw(im); L = logo(480); m = Image.fromarray((L*255).astype(np.uint8)).resize((int(132*L.shape[1]/480), 132), Image.LANCZOS); im.paste(Image.new('RGB', m.size, BLANC), (1024 - m.width//2, 30), m)
    for s in (1, -1): d.polygon([(1024 + s*150, 96), (1024 + s*1024, 60), (1024 + s*1024, 100)], fill=VERT); d.polygon([(1024 + s*330, 122), (1024 + s*1024, 118), (1024 + s*1024, 132)], fill=BLANC)
    return im
NOIRS = ('vivace_roof', 'vivace_pillarpanel', 'vivace_roof_rack', 'vivace_tailgate_spoiler')
def couleur(nom, p, V):                                                                   # p : N x 3 metres
    x, y, z = p.T; c = np.empty((len(p), 3), np.uint8)
    if nom in NOIRS:
        c[:] = NOIR
        if nom == 'vivace_roof': c = V['toit'].lit(-x, -y)
    elif 'hood' in nom: c = V['dessus'].lit(-x, -y)
    elif 'tailgate' in nom or 'bumper_race_R' in nom: c = V['dos'].lit(-x, z)
    elif 'bumper_race_F' in nom or 'bumperskirt' in nom or 'headlight' in nom: c = V['face'].lit(x, z)
    else:
        g = x > 0
        if g.any(): c[g] = V['G'].lit(y[g], z[g])
        if (~g).any(): c[~g] = V['D'].lit(-y[~g], z[~g])
    return c
VUES = lambda: {'G': cote(1), 'D': cote(-1), 'dessus': dessus(), 'face': face(), 'dos': dos(), 'toit': toit()}
# ---------------------------------------------------------------- report sur la planche
def report(sortie, vues=None):
    Z = np.load(T + 'scene.npz'); V = vues or VUES(); h, w = H*SS, W*SS; I = np.zeros((h, w, 3), np.uint8); I[:] = VERT; plein = np.zeros((h, w), bool)
    for k in Z.files:
        if not k.endswith('|p') or k.split('|')[2] != 'vivace': continue
        nom = k.split('|')[1]; p = Z[k].reshape(-1, 3, 3).astype(float); u = Z[k[:-1] + 'v'].reshape(-1, 3, 2).astype(float); ok = np.isfinite(u).all((1, 2)) & (np.ptp(u, axis=1).max(1) > 1e-6) & (u.min((1, 2)) >= 0) & (u.max((1, 2)) <= 1); XY, PP = [], []
        for a, q in zip(u[ok]*[w, -h] + [0, h], p[ok]):
            x0, y0 = np.floor(a.min(0) - 1).astype(int); x1, y1 = np.ceil(a.max(0) + 1).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w), min(y1, h); d = (a[1, 0] - a[0, 0])*(a[2, 1] - a[0, 1]) - (a[1, 1] - a[0, 1])*(a[2, 0] - a[0, 0])
            if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; fx, fy = X + .5 - a[0, 0], Y + .5 - a[0, 1]; b1 = (fx*(a[2, 1] - a[0, 1]) - fy*(a[2, 0] - a[0, 0]))/d; b2 = (fy*(a[1, 0] - a[0, 0]) - fx*(a[1, 1] - a[0, 1]))/d; e = -.02; m = (b1 >= e) & (b2 >= e) & (b1 + b2 <= 1 - e)
            if m.any(): XY.append(np.stack((X[m], Y[m]), 1)); PP.append(q[0] + b1[m][:, None]*(q[1] - q[0]) + b2[m][:, None]*(q[2] - q[0]))
        if not XY: continue
        XY = np.concatenate(XY); PP = np.concatenate(PP); I[XY[:, 1], XY[:, 0]] = couleur(nom, PP, V); plein[XY[:, 1], XY[:, 0]] = True
    for _ in range(12):                                                                   # debord autour des morceaux : pas de lisere aux joints
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(plein, s, ax) & ~plein; I[r] = np.roll(I, s, ax)[r]; plein |= r
    im = Image.fromarray(I).resize((W, H), Image.BOX); ImageDraw.Draw(im).rectangle((0, H - 40, 40, H), fill=GRIS)   # coin (0, 0) : tout ce qui n'a pas de place sur la planche (interieur de caisse, dessous des panneaux)
    im.save(sortie); return im
if __name__ == '__main__': bandeau().save(T + 'bandeau.png'); report((sys.argv + [T + 'planche.png'])[1])
