# Images des noms sur les vitres, avec les textures et la livree de l'export.   python Outils/blender_file.py -b -P Outils/ext_noms_vue.py -- <echantillons> <largeur> sortie=vue ...
import sys, os
I = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; S_ = open(I + '/ext_rendu.py', encoding='utf8').read(); sys.argv = ['x', '--', os.environ.get('PLANCHE_LIVREE') or 'D:/rallye2_ext/livree/planche_vivace_s.png', *a]
def r_(s, x, y): assert s.count(x) == 1, x; return s.replace(x, y)
if '1); for u_, v_ in' in S_: S_ = S_.replace('1); for u_, v_ in', '1)\nfor u_, v_ in')      # ligne refusee par Python telle quelle
S_ = r_(S_, "'scene_ext.npz'", "'../rallye2_noms/scene.npz'"); S_ = r_(S_, "mi = pbr('mi'", "MM[P_ + 'crew'] = pbr('cr', M_ + 'works_crew_b.color.png', o=M_ + 'works_crew_o.data.png', rf=.38)\nmi = pbr('mi'")
S_ = r_(S_, "c = bpy.data.cameras.new('c')", "V.update(nom_g=((2.6, .95, 1.35), (.70, .66, 1.16), 95), nom_d=((-2.6, .95, 1.35), (-.70, .66, 1.16), 95), nom_loin=((4.6, 3.6, 1.55), (.1, .25, .75), 58), nom_loin_d=((-4.6, 3.6, 1.55), (-.1, .25, .75), 58)); c = bpy.data.cameras.new('c')"); exec(S_)
