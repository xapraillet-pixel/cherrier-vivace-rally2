# Coupes de la baie : la voiture en gris/couleurs, nos pieces en rouge.   python Outils/moteur_coupes.py y=-1.55 x=0 z=.6 [sans=nom,nom]
import sys, os, numpy as np
from PIL import Image, ImageDraw
I = os.path.dirname(os.path.abspath(__file__)); TMP = 'D:/rallye2_tmp/'
REMPLACE = ('vivace_engine_i4', 'vivace_intake_i4', 'vivace_turbo_i4', 'vivace_intercooler', 'vivace_podfilter', 'vivace_engbay', 'vivace_strut_bar', 'vivace_radiator', 'vivace_transmission')
def charge(f, ote=()):
    Z = np.load(f); O = []
    for k in Z.files:
        if k.endswith('|p'):
            n = k.split('|')[1]
            if not n.startswith(ote or ('\0',)): O.append((n, k.split('|')[2], Z[k].reshape(-1, 3, 3)))
    return O
def coupe(T, ax, v):
    s = T[:, :, ax] - v; m = (s.min(1) < 0) & (s.max(1) > 0); T, s = T[m], s[m]; S = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        c = s[:, a]*s[:, b] < 0; t = np.where(c, s[:, a]/np.where(c, s[:, a] - s[:, b], 1), np.nan)[:, None]; S.append(T[:, a] + (T[:, b] - T[:, a])*t)
    S = np.stack(S, 1); return [q[np.isfinite(q[:, 0])][:2] for q in S]
if __name__ == '__main__':
    neuf = 'jeu' not in sys.argv; V = charge(TMP + 'voiture.npz', REMPLACE if neuf else ()); M = charge(os.path.join(I, '..', '3D', 'moteur_rally2.npz')) if neuf and os.path.exists(os.path.join(I, '..', '3D', 'moteur_rally2.npz')) else []
    L = {'x': (1, 2, (-2.15, -.95), (.12, 1.05)), 'y': (0, 2, (-.80, .80), (.12, 1.05)), 'z': (0, 1, (-.80, .80), (-2.15, -.95))}; IM = []
    for q in sys.argv[1:]:
        if '=' not in q: continue
        a, v = q.split('='); ax = 'xyz'.index(a); h, w, H, W = L[a]; e = 900/(H[1] - H[0]); im = Image.new('RGB', (900, int((W[1] - W[0])*e)), 'white'); d = ImageDraw.Draw(im); P = lambda p: ((p[h] - H[0])*e, (W[1] - p[w])*e)
        for i in np.arange(np.ceil(H[0]*10), H[1]*10)/10: x = (i - H[0])*e; d.line((x, 0, x, im.height), (225,)*3); d.text((x + 2, 2), '%.1f' % i, (120,)*3)
        for i in np.arange(np.ceil(W[0]*10), W[1]*10)/10: y = (W[1] - i)*e; d.line((0, y, 900, y), (225,)*3); d.text((2, y), '%.1f' % i, (120,)*3)
        for O, neufs in ((V, 0), (M, 1)):
            for n, m, T in O:
                c = (210, 0, 0) if neufs else (0, 130, 0) if 'hood' in n else (0, 60, 200) if n == 'vivace_body' else (200, 120, 0) if any(k in n for k in REMPLACE) else (90, 90, 90)
                for s in coupe(T, ax, float(v)):
                    if len(s) == 2: d.line((*P(s[0]), *P(s[1])), c, 2)
        d.text((40, 14), q, (0, 0, 0)); IM.append(im)
    n = min(2, len(IM)); R = Image.new('RGB', (900*n, sum(max(i.height for i in IM[k:k+n]) for k in range(0, len(IM), n))), 'white'); y = 0
    for k in range(0, len(IM), n): [R.paste(i, (900*j, y)) for j, i in enumerate(IM[k:k+n])]; y += max(i.height for i in IM[k:k+n])
    R.save(TMP + 'coupes.png'); print(R.size)
