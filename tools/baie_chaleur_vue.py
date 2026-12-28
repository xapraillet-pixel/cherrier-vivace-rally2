# Baie moteur de nuit, collecteur et turbine a plusieurs temperatures.   python Outils/blender_file.py -b -P Outils/baie_chaleur_vue.py -- <echantillons> <vue> sortie=temperature[,jour] ...
# Couleur et force lues dans cherrier_rally2_heat.lua ; la luminosite par rapport a l'eclairage est une estimation, seul le jeu la donne.
import sys, os, re
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); a = sys.argv[sys.argv.index('--') + 1:]; AR = a; sys.argv = ['x', '--', 'final', a[0], a[1]]; t = open(I + '/baie_apercu.py', encoding='utf8').read(); t = t[:t.index('for v in VUES:')].replace('__file__', '_F_'); _F_ = I + '/baie_apercu.py'; exec(t)
M_ = os.path.abspath(I + '/../3D/montage_chaleur'); LU = open(M_ + '/lua/controller/cherrier_rally2_heat.lua', encoding='utf8').read(); LI = eval('[' + re.search(r'local LIGHT = \{(.*)\}\n', LU).group(1).replace('{', '(').replace('}', ')') + ']')
k = next(q for q in F.files if '|echappement|' in q and q.endswith('|p')); o = bpy.data.objects[k]; chaud = MM['FINAL'].copy(); chaud.name = 'chaud'; o.data.materials.append(chaud); o.data.polygons.foreach_set('material_index', np.load('D:/rallye2_tmp/zones_chaudes.npy').astype(np.int32)); nt = chaud.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
x = nt.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(M_ + '/cherrier_rally2_engine_glow.color.png'); mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; nt.links.new(x.outputs[0], mu.inputs[6]); nt.links.new(mu.outputs[2], b.inputs['Emission Color'])
L = [l for l in bpy.data.objects if l.type == 'LIGHT']; E = {l.name: l.data.energy for l in L}; W0 = bg.inputs[1].default_value; p, c_, mm, rx, ry = V[AR[1]]; co.location = p; co.rotation_euler = (mathutils.Vector(c_) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.cycles.max_bounces = 4
for q in AR[2:]:
    f, T = q.split('='); jour = 'jour' in T; T = float(T.split(',')[0]); n = float(np.interp(T, [r[0] for r in LI], [r[1] for r in LI])); v = float(np.interp(T, [r[0] for r in LI], [r[2] for r in LI])); n = round(n*255)/255
    mu.inputs[7].default_value = (1, .24*v, .03*v, 1); b.inputs['Emission Strength'].default_value = n*3.
    for l in L: l.data.energy = E[l.name]*(1 if jour else .035)
    bg.inputs[1].default_value = W0*(1 if jour else .02); sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
