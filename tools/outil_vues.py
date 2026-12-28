# Images du coffre et des extincteurs avec les vraies textures, tole habillee.   blender -b -P Outils/outil_vues.py -- echantillons vue...     vues : coffre_ouvert sol_droit sol_gauche main auto
import bpy, sys, os, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B, arceau_modele as AM; V3 = mathutils.Vector; ar = sys.argv[sys.argv.index('--') + 1:]; ECH, VUES = int(ar[0]), ar[1:]; TMP = 'D:/rallye2_hab/'; T3 = os.path.join(I, '..', '3D')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(nom, d=None, pre='', c=(.03, .03, .032), r=.7, met=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    if d is None: b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = met; return m
    def tex(f, nc): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(T3, d, 'cherrier_rally2_%s_%s.png' % (pre, f))); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t.outputs[0]
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7; a, e = [i for i in mx.inputs if i.type == 'RGBA'][:2]; L(tex('b.color', 0), a); L(tex('ao.data', 1), e); L(next(o for o in mx.outputs if o.type == 'RGBA'), b.inputs['Base Color']); L(tex('r.data', 1), b.inputs['Roughness'])
    if pre != 'shell': L(tex('m.data', 1), b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); L(tex('nm.normal', 1), n.inputs['Color']); L(n.outputs[0], b.inputs['Normal']); return m
def obj(nom, P, N, m, U=None):
    P = np.asarray(P, float).reshape(-1, 3); me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    if U is not None: me.uv_layers.new(name='u').data.foreach_set('uv', np.asarray(U, np.float32).ravel())
    me.shade_smooth(); me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new(nom, me))
D = np.load(TMP + 'outil_leger.npz'); obj('outils', D['p'], D['n'], mat('outils', 'textures_outil', 'tools'), D['u']); C = np.load(TMP + 'coque_uv.npz'); co = mat('coque', 'textures_coque', 'shell')
for n in ('vivace_int_stripped', 'vivace_int_stripped_roof'): obj(n, C[n + '|p'], C[n + '|n'], co, C[n + '|u'])
pe, no = mat('peinture', c=(.36, .37, .38), r=.45), mat('noir'); F = np.load(os.path.join(T3, 'hab_final.npz')); ck = mat('ck', 'textures_hab', 'cockpit')
for p in AM.tout(): [obj('arceau', q.t[0], q.t[1], pe if q.mats[0] == 'peinture' else no) for q in p.L]
for k in F.files:
    if k.endswith('|p'): obj(k, F[k], F[k[:-1] + 'n'], ck, F[k[:-1] + 'u'])
W = np.load(TMP + 'roue.npz')
for k in W.files:
    if k.endswith('|p') and ('tire' in k or 'wheel' in k): obj(k, W[k], W[k[:-1] + 'n'], mat(k, c=(.55, .55, .56), r=.35, met=.6) if 'wheel' in k else no)
Z = np.load(TMP + 'scene.npz'); ve = mat('caisse', c=(.35, .37, .39), r=.4)
for k in Z.files:
    if k.endswith('|p') and k.split('|')[1] in ('vivace_body',): obj(k, Z[k], Z[k[:-1] + 'n'], ve)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'courtyard.exr')); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value = .9
def lampe(p, c, en, sx, sy): l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V3(c) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_camera = False
lampe((0, 2.6, 2.2), (0, 1, .5), 45, 1.4, .5); lampe((-.2, .72, 1.34), (0, .75, .4), 7, .7, .4); lampe((0, -.15, 1.30), (0, -.4, .3), 7, .8, .4); lampe((1.6, .4, 1.5), (0, .6, .5), 22, .4, 1.2)
c = bpy.data.cameras.new('c'); cm = bpy.data.objects.new('c', c); sc.collection.objects.link(cm); sc.camera = cm; c.clip_start = .02; sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .5
V = {'sangle_centre': ((.13, 1.80, 1.08), (.01, 1.50, .805), 46, 1300, 900), 'sangle_bas': ((.42, 2.28, .98), (0, 1.70, .735), 55, 1300, 900), 'coffre_ouvert': ((.05, 2.35, 1.42), (0, 1.05, .62), 27, 1500, 1000), 'sol_droit': ((-.10, 1.02, 1.12), (-.32, .73, .45), 24, 1400, 1050), 'sol_gauche': ((.12, 1.05, 1.12), (.27, .76, .50), 24, 1400, 1050), 'main': ((-.30, -.02, .92), (-.44, -.43, .33), 38, 1400, 950), 'auto': ((-.30, .62, .98), (-.40, .34, .34), 26, 1400, 950)}
for v in VUES: p, t, mm, rx, ry = V[v]; cm.location = p; cm.rotation_euler = (V3(t) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = TMP + 'vue_%s.jpg' % v; bpy.ops.render.render(write_still=True); print('VUE', v, flush=True)
