# Baquets contre un casque de taille reelle : cotes interieures, yeux du copilote, jeu avec le plancher et l'arceau.   python Outils/hab_casque.py
# Casque jet de rallye avec micro et ecouteurs, taille courante : 260 mm de large, 335 de long, 270 de haut (supposees) ; l'oeil est a 100 mm de l'avant, 20 mm sous le milieu.
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from hab_outils import *; import hab_sieges as H
CASQUE = A(.260, .335, .270)
def centre(): return A(0, H.S(16., .006)[1] - CASQUE[1]/2 - .004, 1.184)                   # appuye contre l'appui de tete, place du pilote
def oeil_camera(ox):
    import hab_camera as C; return H.mv(C.oeil(x=ox), ox)
def oeil_casque(ox): return H.mv(centre() + A(ox, -CASQUE[1]/2 + .100, -.020), ox)
def casque(ox):                                                                          # calotte, ouverture du visage, visiere : pour les images et les controles, jamais livre
    a, b, c = CASQUE/2; u, v = np.meshgrid(np.linspace(0, 2*np.pi, 49), np.linspace(-np.pi/2, np.pi/2, 33)); e = lambda w, k: np.sign(w)*np.abs(w)**k
    P = np.stack((a*e(np.cos(v), .8)*e(np.sin(u), .85), -b*e(np.cos(v), .8)*e(np.cos(u), .9), c*e(np.sin(v), .9)), -1); return H.mv(P + centre() + A(ox, 0, 0), ox)
def equipage(ox):                                                                       # [(nom, points, faces, matiere)] : casque, ouverture, visiere, buste. Images seulement
    C = casque(ox); a, b = C.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); F = np.concatenate((np.stack((i*b + j, i*b + j + 1, (i+1)*b + j + 1), 1), np.stack((i*b + j, (i+1)*b + j + 1, (i+1)*b + j), 1))); u = (np.r_[j, j] + .5)/48*2*np.pi; v = (np.r_[i, i] + .5)/32*np.pi - np.pi/2
    t = (np.cos(u) > .42) & (v > -.62) & (v < .42); o = centre() + A(ox, 0, 0); a, b_, c = CASQUE/2; w = np.linspace(-.115, .115, 13); V = H.mv(np.array([[(x, -np.sqrt(max(1 - (x/a)**2, 0))*b_*.93 - d*(1 - (x/.13)**2), .062 + d*.30) for x in w] for d in (0, .055)]) + o, ox)
    k = 13; FV = [q for n in range(k - 1) for q in ((n, n + 1, k + n + 1), (n, k + n + 1, k + n))]; e = lambda w_, p: np.sign(w_)*np.abs(w_)**p; U, W = np.meshgrid(np.linspace(0, 2*np.pi, 49), np.linspace(-np.pi/2, np.pi/2, 33))
    T = H.mv(np.stack((.228*e(np.cos(W), .6)*e(np.sin(U), .8), -.115*e(np.cos(W), .6)*e(np.cos(U), .8), .190*e(np.sin(W), .7)), -1) + A(ox, .185, .800), ox)      # epaules 456 mm, dessus 175 mm sous l'oeil
    return [('casque', C.reshape(-1, 3), F[~t], 'casque_blanc'), ('visage', o_ if False else C.reshape(-1, 3), F[t], 'noir'), ('visiere', V.reshape(-1, 3), np.array(FV), 'noir'), ('buste', T.reshape(-1, 3), F, 'combinaison')]
if __name__ == '__main__':
    I, E, i1, e1 = H._coque(); f = lambda s: (H.s_(s))
    def larg(z, G):                                                                      # largeur a une hauteur : bord interieur le plus serre des ailes, dehors le plus large
        d = [np.abs(g[(np.abs(g[:, 2] - z) < .012), 0]) for g in G]; return d
    print('hauteur hors tout %.0f mm' % (1000*np.ptp(np.concatenate((i1.reshape(-1, 3), e1.reshape(-1, 3)))[:, 2])))
    for nom, s0 in (('bassin', 3.5), ('torse', 7.), ('epaules', 9.5), ('tete bas', 14.), ('tete milieu', 15.5), ('tete haut', 17.)):
        i = f(s0); j = i1.shape[1]; w = i1[i][int(j*.62):int(j*.86)]; print('%-12s dedans %4.0f   dehors %4.0f   bord a y %.3f z %.3f' % (nom, 2000*w[:, 0].min(), 2000*max(e1[i][:, 0].max(), i1[i][:, 0].max()), H.Q_[i, 2], H.Q_[i, 3]))
    c = casque(H.OX) - A(H.OX, 0, 0); P = i1[f(12.8):].reshape(-1, 3); K = c.reshape(-1, 3); d = [np.linalg.norm(P - k, axis=1).min() for k in K[::3]]; print('casque -> tissu : %.0f mm au plus pres ; de chaque cote %.0f mm' % (1000*min(d), 1000*(i1[f(15.5)][int(i1.shape[1]*.62):int(i1.shape[1]*.86), 0].min() - CASQUE[0]/2)))
    for n, ox in (('pilote', H.OX), ('copilote', -H.OXD)):
        V = H.mv(np.concatenate((i1.reshape(-1, 3), e1.reshape(-1, 3))), ox); h = V[:, 2].argmin(); print('%-9s oeil camera %s  oeil casque %s  sommet du casque %.3f ; point bas y %.3f z %.3f ; haut y %.3f z %.3f ; avant y %.3f ; epaule %.3f' % (n, oeil_camera(ox).round(3), oeil_casque(ox).round(3), casque(ox)[..., 2].max(), V[h, 1], V[h, 2], V[:, 1].max(), V[:, 2].max(), V[:, 1].min(), H.mv(H.Q_[f(10), 2:4][None] @ np.array([[0, 1, 0], [0, 0, 1]]) , ox)[0, 2]))
    import hab_camera as C, arceau_modele as AM, hab_modele as B                          # casque contre l'arceau, les mousses et la vitre
    from hab_liste import OTE, DASH; Z = np.load('D:/rallye2_hab/scene.npz'); G = {'arceau ' + p.nom: [q.t[0] for q in p.L] for p in AM.tout()}
    for p in B.tout(('mousse_G', 'mousse_D', 'lampe', 'porte_AVG', 'porte_AVD')): G.setdefault(p.nom, []).extend(q.t[0] for q in p.L)
    for k in Z.files:
        n = k.split('|')[1]
        if k.endswith('|p') and not n.startswith(OTE + DASH + ('vivace_rollcage', 'character')): G.setdefault('jeu ' + n, []).append(Z[k].reshape(-1, 3, 3))
    for n, ox in (('pilote', H.OX), ('copilote', -H.OXD)):
        P = casque(ox)[::2, ::2].reshape(-1, 3); r = []
        for g, l in G.items():
            T = np.concatenate(l).astype(float); T = T[((T.max(1) > P.min(0) - .2) & (T.min(1) < P.max(0) + .2)).all(1)]
            if len(T): r.append((min(d for d, _ in C.distance(P, T)), g))
        print('casque du %s, plus proche : %s' % (n, ' ; '.join('%s %.0f mm' % (g, 1000*d) for d, g in sorted(r)[:4])))
