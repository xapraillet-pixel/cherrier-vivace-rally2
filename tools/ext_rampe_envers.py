# Faces a l'envers de la rampe, des ecopes, du tuyau, des phares d'angle et des deux calandres (methode de ext_envers.py), et distance lame avant / conduits.   python Outils/ext_rampe_envers.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_rampe_jeu as J, ext_rampe_controle as V
S = np.load('D:/rallye2_livree/scene_ext.npz'); OTE = ('cherrier_rally2_bumper_F', 'vivace_grille_wide_a', 'cherrier_rally2_grille_upper', 'cherrier_rally2_grille_lower'); D = {k: S[k] for k in S.files if k.split('|')[1] not in OTE or 'flare' in k}; M = J.maillages()
for n, g in M.items():
    for m, q in g.items(): D['x|%s|%s|0|p' % (n, 'cherrier_rally2_mesh' if m.endswith('lamps_carbon') else m)] = q[0]      # carbone : matiere double face
for f, n in (('ext_calandre_haut', 'grille_upper'), ('ext_calandre', 'grille_lower')): D['x|cherrier_rally2_%s|cherrier_rally2_mesh|0|p' % n] = np.load(J.R + '/3D/%s.npz' % f)['p']      # matieres double face : elles cachent, sans etre jugees
P = np.load(J.R + '/3D/ext_pieces.npz'); L = np.concatenate([P[k].astype(float) for k in P if k.startswith('lame0_C') and k.endswith('|p')]); B = np.concatenate([q[0] for q in M['cherrier_rally2_bumper_F_ducted'].values()]); print('lame : %d triangles, presente dans le pare-chocs a conduits : %s' % (len(L), all((abs(B[:, 0] - t[0]).max(1).min() < 1e-6 or abs(B - t[0]).max(2).min() < 1e-6) for t in L)))
for n in ('duct', 'corner', 'hubf'): print('lame / %-7s' % n, V.ecart(V.g(n), L) or 'plus de 50 mm')
np.savez('D:/rallye2_rampe/scene_envers.npz', **D); s = open(I + '/ext_envers.py', encoding='utf8').read(); a = "'D:/rallye2_livree/scene_ext.npz'"; assert a in s; exec(s.replace(a, "'D:/rallye2_rampe/scene_envers.npz'"))
