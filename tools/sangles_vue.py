# Vue rapide des sangles et des chandelles, sans textures.   blender -b -P Outils/sangles_vue.py -- sortie.png haut|detail module fonction vue...
import bpy, sys, os, numpy as np, mathutils, importlib
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B; V3 = mathutils.Vector; OUT, NIV, MOD, FCT, *VUES = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; p = getattr(importlib.import_module(MOD), FCT)().finir()
def obj(n, P, F, c, met=0, r=.5, lisse=True, N=None):
    me = bpy.data.meshes.new(n); me.from_pydata(np.asarray(P).tolist(), [], np.asarray(F).tolist()); me.shade_smooth() if lisse else None
    if N is not None: me.normals_split_custom_set(N.tolist())
    elif lisse: me.set_sharp_from_angle(angle=.7)
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = r; me.materials.append(m)
for q in p.L:
    if NIV == 'detail': [obj('h', v, f, B.MAT[m][0], B.MAT[m][1], B.MAT[m][2]) for m, v, f in q.H]
    else: obj('b', q.t[0].reshape(-1, 3), np.arange(3*len(q.t[0])).reshape(-1, 3), B.MAT[q.mats[0]][0], B.MAT[q.mats[0]][1], B.MAT[q.mats[0]][2], N=q.t[1].reshape(-1, 3))
if MOD == 'hab_sangles':
    W = np.load('D:/rallye2_hab/roue.npz')
    for k in W.files:
        if k.endswith('|p') and ('tire' in k or 'wheel' in k): P = W[k].reshape(-1, 3); obj(k, P, np.arange(len(P)).reshape(-1, 3), (.02, .02, .02) if 'tire' in k else (.5, .5, .5), 0, .6, N=W[k[:-1] + 'n'].reshape(-1, 3))
    obj('sol', [(-1, .5, .5815), (1, .5, .5815), (1, 2.2, .5815), (-1, 2.2, .5815)], [(0, 1, 2, 3)], (.3, .31, .32), lisse=False)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'courtyard.exr')); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
l = bpy.data.lights.new('l', 'AREA'); l.energy = 40; l.size = .8; o = bpy.data.objects.new('l', l); o.location = (-1, 2.3, 2.2); o.rotation_euler = (V3((0, 1.4, .8)) - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
c = bpy.data.cameras.new('c'); cm = bpy.data.objects.new('c', c); sc.collection.objects.link(cm); sc.camera = cm; c.clip_start = .01; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; sc.view_settings.view_transform = 'AgX'
V = {'photo': ((0, 2.45, 1.75), (0, 1.45, .78), 42), 'centre': ((.10, 1.72, 1.04), (0, 1.47, .81), 50), 'bas': ((.45, 2.35, .85), (0, 1.72, .72), 60), 'avant': ((-.55, .75, 1.05), (-.19, 1.17, .72), 50),
     'stand': ((1.1, -1.5, .35), (0, 0, -.02), 50), 'stand_haut': ((.55, -.5, .42), (.0, 0, .20), 60)}
sc.render.resolution_x, sc.render.resolution_y = 1100, 750; sc.render.image_settings.file_format = 'JPEG'
for v in VUES: P, t, mm = V[v]; cm.location = P; cm.rotation_euler = (V3(t) - V3(P)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.filepath = OUT + '_%s.jpg' % v; bpy.ops.render.render(write_still=True)
