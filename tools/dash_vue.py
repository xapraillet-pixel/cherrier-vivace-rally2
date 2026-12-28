# Ligne de vue du pilote vers son ecran, volant droit : part de l'ecran cachee par la jante, le volant, l'arceau, la planche.   python Outils/dash_vue.py [cherche]
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import dash_modele as B; D3 = os.path.join(I, '..', '3D')
# oeil : camera (0, -.09, .65) d'occupant_generic, nodeMove9 et nodeRotate9 (-17 deg) de cherrier_rally2_race_seat, nodeMove du siege gauche ; ordre des operations lu dans jbeam/utils.lua du jeu
a = np.radians(17); y, z = -.09 - .04, .65 + .17; OEIL = np.array([.368, .058, 1.134])
def tri(f, sauf=()):
    D = np.load(os.path.join(D3, f)); return np.concatenate([D[k].reshape(-1, 3, 3) for k in D.files if k.endswith('|p') and not any(s in k.split('|') for s in sauf)]).astype(float)
def coupe(o, P, T):                                                                      # pour chaque point P : un triangle entre l'oeil et lui ?
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; s = o - T[:, 0]; q = np.cross(s, e1); te = (e2*q).sum(1); R = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        d = p - o; h = np.cross(d, e2); det = (e1*h).sum(1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1/np.where(ok, det, 1), 0); u = f*(s*h).sum(1); v = f*(q @ d); t = f*te; R[i] = (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .02) & (t < .995)).any()
    return R
def grille(o, n, l, h, m=(13, 9)): x, y, _ = B.base(n); return np.array([o + _*.0125 + x*a + y*b for b in np.linspace(h/2, -h/2, m[1]) for a in np.linspace(-l/2, l/2, m[0])]).reshape(-1, 3)
if __name__ == '__main__':
    HAB = tri('hab_final.npz'); ARC = tri('arceau_final.npz'); PL = tri('dash_final.npz', ('ecran_pilote', 'faisceaux')); T = np.concatenate((HAB, ARC, PL)); T = T[(T[:, :, 0].max(1) > .15) & (T[:, :, 0].min(1) < .6) & (T[:, :, 1].min(1) < OEIL[1])]
    print('oeil', OEIL.round(3), len(T), 'triangles')
    def carte(o, n, l=.096, h=.056, e=OEIL): r = coupe(e, grille(np.asarray(o, float), np.asarray(n, float), l, h), T).reshape(9, 13); return r
    for nom, de in (('normal', (0, 0, 0)), ('siege -3 cm', (0, 0, -.03)), ('siege +3 cm', (0, 0, .03)), ('5 cm plus pres', (0, -.05, 0)), ('5 cm plus loin', (0, .05, 0))):
        r = carte(B.OP, B.NP_, e=OEIL + de); print('%-15s cache %3d %%' % (nom, r.mean()*100)); 
        if nom == 'normal': print('\n'.join(''.join('#' if v else '.' for v in l) for l in r))
    if 'cherche' in sys.argv:
        # fenetre libre dans le plan vertical y : carte large
        for yy in (-.60, -.63, -.66, -.70, -.744):
            zs = np.arange(1.06, .70, -.01); xs = np.arange(.23, .511, .014); P = np.array([(x, yy, zz) for zz in zs for x in xs]); r = coupe(OEIL, P, T).reshape(len(zs), len(xs)); print('y', yy)
            for zz, l in zip(zs, r): print('  %.2f ' % zz + ''.join('#' if v else '.' for v in l))
