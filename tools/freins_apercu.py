# Gros plans des freins a leur place, jante, pneu et porte-moyeu compris.   python Outils/blender_file.py -b -P Outils/freins_apercu.py -- 355|300 echantillons sens|brut|normal sortie=vue[,nu] ...
# vues : face 34 pres etrier haut dos ; « nu » = sans jante ni pneu
import bpy, sys, os, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; F_, ech, mode = a[0], int(a[1]), a[2]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TJ = I + '/../3D/textures_jantes/cherrier_rally2_wheel_%s_' % ('tarmac' if F_ == '355' else 'gravel'); TF = I + '/../3D/textures_freins/cherrier_rally2_brakes_'; PN = 'D:/rallye2_jantes/tarmac_' if F_ == '355' else 'D:/rallye2_ext/pneu/tire_01j_'
def mat(n, c=(.8,)*3, me=0, r=.5, tex=()):
    w = bpy.data.materials.new(n); w.use_nodes = True; nt = w.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = r
    for e, f, nc in tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; o = t.outputs[0]
        if e == 'Normal': q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o, q.inputs['Color']); o = q.outputs[0]
        nt.links.new(o, b.inputs[e])
    g, m = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMixShader'); o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL')      # le jeu ne montre pas les faces de dos : rouge en « sens », invisibles sinon
    if mode == 'sens': e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1)
    else: e = nt.nodes.new('ShaderNodeBsdfTransparent')
    nt.links.new(g.outputs['Backfacing'], m.inputs[0]); nt.links.new(b.outputs[0], m.inputs[1]); nt.links.new(e.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], o.inputs[0]); return w
tx = lambda p, m=0: [('Base Color', p + 'b.color.png', 0), ('Roughness', p + 'r.data.png', 1), ('Normal', p + 'nm.normal.png', 1)] + ([('Metallic', p + 'm.data.png', 1)] if m else [])
MT = {'jante': mat('j', tex=tx(TJ)), 'pneu': mat('p', tex=(('Base Color', PN + 'b_color.png', 0), ('Roughness', PN + 'r_data.png', 1), ('Normal', PN + 'nm_normal.png', 1))), 'noir': mat('n', (.04, .04, .042), .6, .5), 'sol': mat('s', (.16, .16, .165), 0, .6)}
MT.update({'disque': mat('d', (.45, .45, .46), 1, .35), 'bol': mat('b', (.18, .18, .19), .5, .45), 'etrier': mat('e', (.22, .22, .24), .3, .42)} if mode == 'brut' or not os.path.exists(TF + 'b.color.png') else {k: mat(k, tex=tx(TF, 1)) for k in ('disque', 'bol', 'etrier')})
def obj(P, N, m, U=None, nu=1):
    P = np.asarray(P, float).reshape(-1, 3); me = bpy.data.meshes.new(m); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    if U is not None: me.uv_layers.new(name='u').data.foreach_set('uv', np.asarray(U, np.float32).ravel())
    me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist()); me.materials.append(MT[m]); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o); o['roue'] = not nu; return o
J = np.load(I + '/../3D/jante_%s.npz' % ('asphalte' if F_ == '355' else 'terre')); obj(J['p'], J['n'], 'jante', J['u'], 0); W = np.load('D:/rallye2_jantes/pneu18.npz' if F_ == '355' else 'D:/rallye2_ext/pneu/pneu.npz'); obj(W['p'], W['n'], 'pneu', W['u'], 0)
Z = np.load('D:/rallye2_livree/scene.npz')
for k in Z.files:
    if k.endswith('|p') and k[0] != 'r' and any(q in k for q in ('hub_race_FL', 'coilover_FL', 'lowerarm_race_FL', 'tierod_race_L')): obj(Z[k].reshape(-1, 3) - (.8595, -1.342, .32), Z[k[:-1] + 'n'], 'noir')
B = np.load(I + '/../3D/frein_%s.npz' % F_)
for o in ('disque', 'bol', 'etrier'): m = B['o'] == o; obj(B['p'][m], B['n'][m], o, B['u'][m])
s = -.327; obj([[(-3, -3, s), (3, -3, s), (3, 3, s)], [(-3, -3, s), (3, 3, s), (-3, 3, s)]], np.tile((0, 0, 1.), (2, 3, 1)), 'sol')
V = {'face': ((1.75, 0, 0), (0, 0, 0), 60), '34': ((1.2, -.80, .30), (.02, 0, 0), 60), 'pres': ((.60, -.36, .13), (.04, -.10, .02), 60), 'etrier': ((.42, -.42, .10), (.0, -.145, .0), 60), 'haut': ((.16, -.62, .13), (0, -.15, 0), 60), 'dos': ((-1.2, -.5, .3), (0, 0, 0), 60), 'disque': ((.62, .22, .30), (.01, .02, .02), 50)}
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.clip_start = .01; sc.camera = o
def lampe(p, w, h, e):
    l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = p; q.rotation_euler = (-mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler()
lampe((1.0, -1.7, 1.5), .5, 1.6, 42); lampe((1.5, 1.7, .9), .35, 1.4, 20); lampe((.7, 0, 2.2), 1.6, .4, 30); lampe((2.6, -.3, -.1), .3, 1.2, 5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.32, .34, .37, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
sc.render.engine = 'CYCLES'; sc.cycles.samples = ech; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.resolution_x, sc.render.resolution_y = 1000, 850; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'
for x in a[3:]:
    f, v = x.split('='); v, *nu = v.split(','); [setattr(q, 'hide_render', bool(nu) and bool(q.get('roue', 0))) for q in sc.objects]; v = V[v]; o.location = v[0]; o.rotation_euler = (mathutils.Vector(v[1]) - mathutils.Vector(v[0])).to_track_quat('-Z', 'Y').to_euler(); c.lens = v[2]; sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
