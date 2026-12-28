# Gros plans des deux jantes, avec le pneu et le frein du jeu a leur place.   python Outils/blender_file.py -b -P Outils/jantes_apercu.py -- terre|asphalte echantillons sens|brut|normal sortie=vue ...     vues : face 34 pres bord dos
import bpy, sys, os, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; T_ = a.pop(0); AS = T_ == 'asphalte'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TX = I + '/../3D/textures_jantes/cherrier_rally2_wheel_%s_' % ('tarmac' if AS else 'gravel'); PN = 'D:/rallye2_jantes/tarmac_' if AS else 'D:/rallye2_ext/pneu/tire_01j_'
def mat(n, c=(.8,)*3, me=0, r=.5, cc=0, tex=None):
    w = bpy.data.materials.new(n); w.use_nodes = True; nt = w.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = r; b.inputs['Coat Weight'].default_value = cc; b.inputs['Coat Roughness'].default_value = .12
    for e, f, nc in tex or ():
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; o = t.outputs[0]
        if e == 'Normal': q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o, q.inputs['Color']); o = q.outputs[0]
        nt.links.new(o, b.inputs[e])
    if 'sens' in a: g, m, e = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); nt.links.new(g.outputs['Backfacing'], m.inputs[0]); nt.links.new(b.outputs[0], m.inputs[1]); nt.links.new(e.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], o.inputs[0])
    return w
MT = {'jante': mat('j', (.72, .72, .7), 0, .4) if 'brut' in a else mat('j', cc=0, tex=(('Base Color', TX + 'b.color.png', 0), ('Roughness', TX + 'r.data.png', 1), ('Normal', TX + 'nm.normal.png', 1))), 'pneu': mat('p', tex=(('Base Color', PN + 'b_color.png', 0), ('Roughness', PN + 'r_data.png', 1), ('Normal', PN + 'nm_normal.png', 1))), 'rouge': mat('r', (.45, .015, .012), 0, .35), 'disque': mat('d', (.30, .30, .31), 1, .38), 'noir': mat('n', (.04, .04, .042), .6, .5), 'sol': mat('s', (.16, .16, .165), 0, .6)}
def obj(P, N, m, U=None):
    P = np.asarray(P, float).reshape(-1, 3); me = bpy.data.meshes.new(m); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    if U is not None: me.uv_layers.new(name='u').data.foreach_set('uv', np.asarray(U, np.float32).ravel())
    me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist()); me.materials.append(MT[m]); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o)
J = np.load(I + '/../3D/jante_%s.npz' % T_); obj(J['p'], J['n'], 'jante', J['u']); W = np.load('D:/rallye2_jantes/pneu18.npz' if AS else 'D:/rallye2_ext/pneu/pneu.npz'); obj(W['p'], W['n'], 'pneu', W['u']); X0 = .8595
Z = np.load('D:/rallye2_livree/scene.npz'); F = np.load('D:/rallye2_ext/frein.npz')
for k in Z.files:
    if k.endswith('|p') and k[0] != 'r' and any(q in k for q in ('hub_race_FL', 'coilover_FL', 'lowerarm_race_FL', 'tierod_race_L')): obj(Z[k].reshape(-1, 3) - (X0, -1.342, .32), Z[k[:-1] + 'n'], 'noir')
B = np.load('D:/rallye2_jantes/frein18.npz')
for k in B.files if AS else ():
    q = B[k].reshape(-1, 3, 3); n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; obj(q, np.repeat(n[:, None], 3, 1), 'rouge' if 'caliper' in k else 'disque')
for k in () if AS else F.files:
    if k.endswith('|p'): obj(F[k] - (X0, 0, 0), F[k[:-1] + 'n'], 'rouge' if 'caliper' in k else 'disque')
s = -.327; obj([[(-3, -3, s), (3, -3, s), (3, 3, s)], [(-3, -3, s), (3, 3, s), (-3, 3, s)]], np.tile((0, 0, 1.), (2, 3, 1)), 'sol')
V = {'face': ((1.75, 0, 0), (0, 0, 0), 60), '34': ((1.2, -.80, .30), (.02, 0, 0), 60), 'pres': ((.62, -.42, .22), (.08, -.03, .07), 60), 'bord': ((.40, -.10, .34), (.09, .0, .135), 60), 'dos': ((-1.2, .6, .3), (0, 0, 0), 60)}
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.clip_start = .01; sc.camera = o
def lampe(p, w, h, e, sp=1):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = p; q.rotation_euler = (-mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lampe((1.0, -1.7, 1.5), .5, 1.6, 42); lampe((1.5, 1.7, .9), .35, 1.4, 20); lampe((.7, 0, 2.2), 1.6, .4, 30); lampe((2.6, -.3, -.1), .3, 1.2, 5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .34, .37, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .38
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(a[0]); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 850; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'
for x in a[2:]: f, v = x.split('='); v = V[v]; o.location = v[0]; o.rotation_euler = (mathutils.Vector(v[1]) - mathutils.Vector(v[0])).to_track_quat('-Z', 'Y').to_euler(); c.lens = v[2]; sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
