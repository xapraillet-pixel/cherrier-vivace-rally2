# Camera du pilote et du copilote : distance a tout ce qui l'entoure quand on tourne la tete. Trajet copie de occupant.lua du jeu.   python Outils/hab_camera.py [y] [z] [angle]
# Le jeu deplace l'oeil : 15 cm sur le cote des 40 degres, puis jusqu'a 26 cm vers l'interieur ou 60 cm vers la vitre (avec 30 cm d'avance) a 160 degres, et 5 cm en hauteur.
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B, hab_sieges as HS; from hab_liste import OTE, DASH
OCC = (-.085, .145, 13.) if len(sys.argv) < 4 else tuple(map(float, sys.argv[1:4]))      # nodeMove9 y, z et recul du dossier, comme dans hab_export.py
def oeil(o=OCC, x=.368): a = np.radians(o[2]); y, z = -.09 + o[0], .65 + o[1]; return np.array([x, .05 + y*np.cos(a) + z*np.sin(a), .35 + z*np.cos(a) - y*np.sin(a) + (HS.CAM_HAUT if x > 0 else 0)])
def trajet(E, yaw, tan):                                                                 # yaw > 0 : tete a droite ; siege gauche : la vitre est a gauche
    ext = (yaw < 0) == (E[0] > 0); la, av, ba, mu = (.6, -.3, -.1, 1.75) if ext else (.26, -.075, -.02, 1); la = min(la, .92 - abs(E[0])); f = np.clip(abs(yaw) - 70, 0, 160)/90
    return E + [np.sign(yaw)*-1*max(la*f, .15*min(abs(yaw)/40, 1)), av*min(1, f*mu), ba*f + .05*np.clip(tan/20, -1, 1)]
def distance(P, T):                                                                      # points -> triangles, exacte
    a, ab, ac = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; R = []
    for p in P:
        q = p - a; d1, d2 = (ab*q).sum(1), (ac*q).sum(1); aa, bb, cc = (ab*ab).sum(1), (ab*ac).sum(1), (ac*ac).sum(1); de = np.maximum(aa*cc - bb*bb, 1e-18); v, w = (cc*d1 - bb*d2)/de, (aa*d2 - bb*d1)/de; dedans = (v >= 0) & (w >= 0) & (v + w <= 1); m = np.where(dedans, np.linalg.norm(q - v[:, None]*ab - w[:, None]*ac, axis=1), 9.)
        for o, e in ((a, ab), (a, ac), (T[:, 1], T[:, 2] - T[:, 1])): t = np.clip(((p - o)*e).sum(1)/np.maximum((e*e).sum(1), 1e-18), 0, 1); m = np.minimum(m, np.linalg.norm(p - o - t[:, None]*e, axis=1))
        i = int(m.argmin()); R.append((m[i], i))
    return R
if __name__ == '__main__':
    G = {}
    for p in B.tout(): G.setdefault(p.nom, []).extend(q.t[0] for q in p.L)
    import arceau_modele as AM
    for p in AM.tout(): G['arceau ' + p.nom] = [q.t[0] for q in p.L]
    Z = np.load('D:/rallye2_hab/scene.npz')
    for k in Z.files:
        n = k.split('|')[1]
        if k.endswith('|p') and not n.startswith(OTE + DASH + ('vivace_rollcage',)): G.setdefault('jeu ' + n, []).append(Z[k].reshape(-1, 3, 3))
    N, T, K = [], [], []
    for n, l in G.items(): t = np.concatenate(l).astype(float); N.append(n); T.append(t); K.append(np.full(len(t), len(N) - 1))
    T, K = np.concatenate(T), np.concatenate(K)
    for nom, x in (('pilote', .368), ('copilote', -HS.OXD)):
        E = HS.mv(oeil(x=x), x); m = (np.abs(T.mean(1) - E) < 1.1).all(1); t, k = T[m], K[m]; print('%s : oeil %s' % (nom, E.round(3)))
        for yaw in (-160, -130, -100, -85, -70, -40, -20, 0, 20, 40, 70, 85, 100, 130, 160):
            P = [trajet(E, yaw, a) + [0, s, 0] for a in (-20, 0, 20) for s in (-.02, .02)]; r = distance(P, t); d, i = min(r); print('  tete %4d : %5.1f cm  %s' % (yaw, d*100, N[k[i]]), '  <-- trop pres' if d < .05 else '')
