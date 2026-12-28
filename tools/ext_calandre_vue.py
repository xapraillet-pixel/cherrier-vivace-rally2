# Images de pres du grillage au pochoir, sur la voiture montee.   python Outils/blender_file.py -b -P Outils/ext_calandre_vue.py -- echantillons largeur normal sortie=cal_pres ...   (reprend la scene de ext_apercu.py)
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.argv.append('base:vivace_bumper_wide_F,vivace_grille_wide_a')      # sans la grille basse du jeu, remplacee par la notre
s = open(os.path.join(I, 'ext_apercu.py'), encoding='utf8').read(); k = 'w = bpy.data.worlds.new'; assert s.count(k) == 1
s = s.replace(k, '''
T_ = R + 'textures_calandre/cherrier_rally2_grille_mesh_'; MT['cal'] = mat('cal', tex=T3(T_, '.')); n_ = MT['cal'].node_tree; t_ = n_.nodes.new('ShaderNodeTexImage'); t_.image = bpy.data.images.load(os.path.abspath(T_ + 'a.data.png')); t_.image.colorspace_settings.name = 'Non-Color'; n_.links.new(t_.outputs[0], next(x for x in n_.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Alpha']); K_ = np.load(R + 'ext_calandre.npz'); obj(K_['p'], K_['n'], 'cal', K_['u'])
Q_ = np.load(R + 'moteur_rally2_final.npz'); TM = I + '/../Mod/cherrier_rally2/vehicles/vivace/cherrier_rally2_engine_'; MT['mot'] = mat('mot', me=.6, tex=T3(TM, '.'))
[obj(Q_[k_], Q_[k_[:-1] + 'n'], 'mot', Q_[k_[:-1] + 'u']) for k_ in Q_.files if k_.endswith('|p')]
V.update(cal_face=((0, -4.6, .62), (0, -2.1, .42), 70), cal_pres=((.55, -3.05, .50), (.10, -2.15, .345), 70), cal_macro=((.10, -2.55, .42), (-.13, -2.17, .336), 70), cal_34=((1.9, -4.6, 1.0), (.25, -1.9, .48), 62), cal_bord=((.75, -2.55, .46), (.38, -2.12, .335), 70))
''' + k)
exec(compile(s, os.path.join(I, 'ext_apercu.py'), 'exec'), dict(globals(), __file__=os.path.join(I, 'ext_apercu.py')))
