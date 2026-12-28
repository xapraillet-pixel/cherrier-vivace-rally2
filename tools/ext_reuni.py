# Exterieur REUNI pour les images : nos panneaux (ext_export.py) + pare-chocs a ecopes, conduits, rampe, phares d'angle (montage_rampe) + les deux calandres grises.   python Outils/ext_reuni.py [sansrampe] -> D:/rallye2_livree/scene_reuni.npz
# Rendu : SCENE=scene_reuni.npz python Outils/blender_file.py -b -P Outils/ext_rendu.py -- ...
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_rampe_jeu as J
S = np.load('D:/rallye2_livree/scene_ext.npz'); OTE = ('cherrier_rally2_bumper_F', 'vivace_grille_wide_a', 'cherrier_rally2_grille_upper', 'cherrier_rally2_grille_lower'); D = {k: S[k] for k in S.files if k.split('|')[1] not in OTE and not (k.split('|')[1] == 'vivace_bumper_skirt_a_F' and k.split('|')[2] == 'vivace_grille')}; n0 = len(D); nu = 'sansrampe' in sys.argv
def met(n, m, q):
    c = '%d|%s|%s|0|' % (9000 + len(D), n, m); [D.__setitem__(c + x, np.asarray(a, np.float32).reshape(-1, a.shape[-1])) for x, a in zip('pnuv', q)]
for n, g in J.maillages().items():
    if nu and any(x in n for x in ('light_pod', 'hood_lamp', 'corner_light')): continue
    for m, q in g.items(): met(n, m, q)
for f, n in (('ext_calandre_haut', 'grille_upper'), ('ext_calandre', 'grille_lower')): G = np.load(J.R + '/3D/%s.npz' % f); met('cherrier_rally2_' + n, 'cherrier_rally2_' + n, (G['p'], G['n'], G['u'], G['u']))
E = np.load(J.R + '/3D/ext_uv.npz')['tole_bumper_wide_F|peinture|u']; b = J.maillages()['cherrier_rally2_bumper_F_ducted']['vivace'][2]; x = b.reshape(-1, 3, 2).mean(1); r = ((x[:, 0] > .493) & (x[:, 0] < .517) & (x[:, 1] > .70) & (x[:, 1] < .794)).sum()
print('fausse grille encore presente dans le pare-chocs a ecopes : %d triangles' % r); np.savez('D:/rallye2_livree/scene_reuni.npz', **D); print('scene reunie :', len(D)//4, 'morceaux')
