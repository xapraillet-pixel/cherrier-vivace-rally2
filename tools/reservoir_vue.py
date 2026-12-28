# Images du reservoir dans la voiture montee.   python Outils/blender_file.py -b -P Outils/reservoir_vue.py -- <echantillons> sortie=vue ...
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); a = ARGS = sys.argv[sys.argv.index('--') + 1:]; S = open(I + '/hab_apercu.py', encoding='utf8').read(); sys.argv = ['x', '--', 'final', a[0], 'arriere']; __file__ = I + '/hab_apercu.py'
p1, p2 = S.split("w = bpy.data.worlds.new('w')", 1); exec(p1); import json
def pbr(nom, base):
    w = bpy.data.materials.new(nom); w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    def tex(s, nc): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(base + s + '.png'); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t.outputs[0]
    k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = .7; L(tex('_b.color', 0), k.inputs[6]); L(tex('_ao.data', 1), k.inputs[7]); L(k.outputs[2], b.inputs['Base Color']); L(tex('_r.data', 1), b.inputs['Roughness']); L(tex('_m.data', 1), b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); L(tex('_nm.normal', 1), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal']); MM[nom] = w
pbr('RES', I + '/../3D/montage_reservoir/cherrier_rally2_fuel_cell'); pbr('OUTILS', I + '/../3D/textures_outil/cherrier_rally2_tools'); q = np.load('D:/rallye2_ext/reservoir.npz'); obj('reservoir', q['p'], q['n'], 'RES', q['u'])
t = np.load(TMP + 'outil_leger.npz'); import re; DZ = float(re.search(r'tool_kit.*?"z": ([-.0-9]+)', open(I + '/../3D/montage_reservoir/vivace_rally2_fuel_cell.jbeam').read())[1]); print('DZ', DZ)
for i, n in enumerate(t['nom']):
    k = t['k'] == i; P = t['p'][k].copy(); P[..., 2] += DZ if str(n) in ('visseuse', 'cle', 'trousse', 'bidons', 'rechanges', 'triangle') else 0; obj('o_' + str(n), P, t['n'][k], 'OUTILS', t['u'][k])
V0 = {'r_haut': ((.0, 1.42, 1.27), (.0, .86, .50), 19, 1500, 1000), 'r_raccords': ((.02, 1.36, .84), (.30, 1.0, .555), 30, 1300, 950), 'r_porte': ((.98, 1.02, 1.12), (.08, .82, .50), 24, 1500, 1000), 'r_plaque': ((-.17, 1.13, .92), (-.17, .97, .515), 26, 1300, 900), 'r_coffre': ((0, 2.05, 1.12), (.0, 1.0, .56), 26, 1500, 960)}
CACHE = ('vivace_door', 'vivace_tailgate', 'vivace_quarter', 'roue', '12|', '13|', '14|', '15|') + (() if 'r_coffre' in ' '.join(ARGS) else ('o_sangles', 'o_cric'))      # masques pour la photo seulement
for o_ in list(bpy.data.objects):
    if o_.name.startswith(CACHE) or any(q_ in o_.name for q_ in ('tire', 'wheel_', 'taillight', 'bumper')) and 'r_coffre' not in ' '.join(ARGS): bpy.data.objects.remove(o_)
p2 = p2.replace('exposure = .6', 'exposure = -.25').replace("for v in VUES: p, t, mm", "V.update(V0)\nfor v in SORT: p, t, mm").replace("TMP + '%s_%s.jpg' % (MODE, v)", "SORT[v]"); SORT = {x.split('=')[1]: x.split('=')[0] for x in ARGS[1:]}
exec("w = bpy.data.worlds.new('w')" + p2)
