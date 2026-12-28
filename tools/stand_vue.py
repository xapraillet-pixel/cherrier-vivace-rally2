# Images des chandelles avec leurs textures : une seule de pres, puis sous la voiture levee.   blender -b -P Outils/stand_vue.py -- echantillons vue...
import bpy, sys, os, json, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_stand as H; V3 = mathutils.Vector; ar = sys.argv[sys.argv.index('--') + 1:]; ECH, VUES = int(ar[0]), ar[1:]; T3 = I + '/../3D/'; seul = VUES[0].startswith('seule')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(nom, c, r, met=0): m = bpy.data.materials.new(nom); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = met; return m, m.node_tree, b
def obj(nom, P, N, m, U=None):
    P = np.asarray(P, float).reshape(-1, 3); me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    if U is not None: me.uv_layers.new(name='u').data.foreach_set('uv', np.asarray(U, np.float32).ravel())
    me.shade_smooth(); me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(nom, me))
m, nt, b = mat('chandelle', (.02, .02, .02), .4); L = nt.links.new
def tex(f, nc): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(T3 + 'textures_stand/cherrier_rally2_stands_%s.png' % f); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t.outputs[0]
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7; a, e = [i for i in mx.inputs if i.type == 'RGBA'][:2]; L(tex('b.color', 0), a); L(tex('ao.data', 1), e); L(next(o for o in mx.outputs if o.type == 'RGBA'), b.inputs['Base Color']); L(tex('r.data', 1), b.inputs['Roughness']); L(tex('m.data', 1), b.inputs['Metallic']); n = nt.nodes.new('ShaderNodeNormalMap'); L(tex('nm.normal', 1), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal'])
D = np.load('D:/rallye2_hab/stand_leger.npz'); SOL = .252 - H.SOL
for p in ([{'mouth': (0, 0, .252)}] if seul else json.load(open(T3 + 'points_levage.json'))['points']):
    x, y, z = p['mouth']; g = -1 if x < 0 else 1; R = np.array([g, g, 1]); obj('chandelle', D['p']*R + [x + (0 if seul else g*.018), y, z], D['n']*R, m, D['u'])
if seul: R = np.array([-1, -1, 1]); obj('chandelle2', D['p']*R + [-.34, .36, .252], D['n']*R, m, D['u'])
else:
    cl = {'peinture': mat('peinture', (.62, .63, .64), .3)[0], 'noir': mat('noir', (.02, .02, .022), .5)[0], 'metal': mat('metal', (.5, .5, .5), .35, 1)[0]}
    for f in ('ext_caisse.npz', 'ext_pieces.npz', 'ext_elargisseur.npz'):
        E = np.load(T3 + f)
        for k in E.files:
            if k.endswith('|p') and not (f == 'ext_caisse.npz' and ('quarterpanels_wide' in k and False)): obj(k, E[k], E[k[:-1] + 'n'], cl.get(k.split('|')[1], cl['noir']))
    W = np.load('D:/rallye2_hab/roue.npz')
    for k in W.files:
        if k.endswith('|p') and ('tire' in k or 'wheel' in k):
            for s, yy in ((1, -1.342), (1, 1.338)): P, N_ = W[k].reshape(-1, 3) - [0, 1.42, .7], W[k[:-1] + 'n'].reshape(-1, 3); Q = lambda v: np.stack((v[:, 2], v[:, 1], -v[:, 0]), 1); obj(k, Q(P) + [.83, yy, .297], Q(N_), cl['metal' if 'wheel' in k else 'noir'])
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, SOL)); s = bpy.context.object; m2, nt, b2 = mat('sol', (.12, .12, .12), .8); t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 60; t.inputs['Detail'].default_value = 10; k = nt.nodes.new('ShaderNodeValToRGB'); k.color_ramp.elements[0].color = (.05, .05, .052, 1); k.color_ramp.elements[1].color = (.20, .195, .185, 1); g_ = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(g_.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], b2.inputs['Base Color']); s.data.materials.append(m2)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'courtyard.exr')); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
def lampe(p, c, en, sx, sy): l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V3(c) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_camera = False
lampe((2.4, -1.2, 1.6), (.4, 0, 0), 90, 1.4, .6); lampe((1.6, 1.8, 1.), (.4, 0, 0), 35, .4, 1.4); lampe((-1.5, -1., 1.2), (0, 0, 0), 30 if seul else 0, 1., 1.)
c = bpy.data.cameras.new('c'); cm = bpy.data.objects.new('c', c); sc.collection.objects.link(cm); sc.camera = cm; c.clip_start = .02; sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .3
V = {'seule': ((1.02, -.95, .36), (-.10, .10, -.045), 46, 1300, 1000), 'seule_haut': ((.42, -.40, .42), (0, .02, .17), 50, 1200, 900), 'voiture': ((4.4, -3.2, .75), (.55, -.05, .28), 46, 1500, 850), 'broche': ((1.75, -1.50, .30), (.90, -.78, .10), 48, 1300, 950)}
for v in VUES: p, t, mm, rx, ry = V[v]; cm.location = p; cm.rotation_euler = (V3(t) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = 'D:/rallye2_sangles/stand_%s.jpg' % v; bpy.ops.render.render(write_still=True); print('VUE', v, flush=True)
