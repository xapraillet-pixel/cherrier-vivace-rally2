# Ou poser les anneaux des tubes pour qu'ils plient sans se dechirer : ecart moyen (mm) entre les 12 points d'un anneau apres 8 chocs simules, tous les 8 mm le long de chaque tube.
# -> 3D/arceau_ancrage.npz, lu par arceau_modele.py. A refaire si la caisse ou l'axe d'un tube change.   python Outils/arceau_ancrage.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import arceau_choc as Q, arceau_modele as AM
CHOCS = ['toit', 'angle', 'tonneau', 'mur', 'poteau:-0.3', 'poteau:-0.15', 'poteau:0.05', 'poteau:0.2']; G = ('vivace_rollcage', 'vivace_body')
V = Q.cars()['nous']; R = [Q.choc(V, c) for c in CHOCS]; R = [d for d in R if d]; print(len(R), 'chocs'); S = {}
for n, C, r in AM.tubes():
    if n.endswith('_D'): continue
    A_, _ = AM.anneaux(C, np.full(len(C), r), 12); Y = A_.reshape(-1, 3); b = np.linalg.norm(A_[:, :, None] - A_[:, None], axis=3); c = 0
    for D in R:
        for m in ('doc', 'libre'): Z = Q.peau(Y, D, V[0], G, m).reshape(len(C), 12, 3); c = c + np.abs(np.linalg.norm(Z[:, :, None] - Z[:, None], axis=3) - b).max((1, 2))*1000/len(R)/2
    S[n.replace('_G', '')] = c; print('%-14s sain %3.0f %%  pire %3.0f mm' % (n, 100*(c < 5).mean(), c.max()))
S['croix_a'] = S['croix_b'] = np.maximum(S['croix_a'], S['croix_b']); S['principal'] = np.maximum(S['principal'], S['principal'][::-1]); S['planche'] = np.maximum(S['planche'], S['planche'][::-1]); S['pare_brise'] = np.maximum(S['pare_brise'], S['pare_brise'][::-1])
np.savez_compressed(os.path.join(AM.D3, 'arceau_ancrage.npz'), **S)
