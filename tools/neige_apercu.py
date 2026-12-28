# Gros plans du pneu neige sur notre jante terre.   python Outils/blender_file.py -b -P Outils/neige_apercu.py -- echantillons vue=sortie.png ...     vues : 34 bande clou flanc droite interieur ; mot « sens » : faces de dos en rouge
import bpy, sys, os, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; TX = I + '/../3D/textures_neige/cherrier_rally2_tire_snow_'; TJ = I + '/../3D/textures_jantes/cherrier_rally2_wheel_gravel_'
def mat(n, tex=(), c=(.8,)*3, r=.5):
    w = bpy.data.materials.new(n); w.use_nodes = True; nt = w.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; S = {}
    for e, f, nc in tex: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; S[e] = t.outputs[0]
    if 'AO' in S: m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = .7; nt.links.new(S['Base Color'], m.inputs[6]); nt.links.new(S.pop('AO'), m.inputs[7]); S['Base Color'] = m.outputs[2]
    if 'Normal' in S: q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(S['Normal'], q.inputs['Color']); S['Normal'] = q.outputs[0]
    [nt.links.new(o, b.inputs[e]) for e, o in S.items()]
    if 'sens' in a: g, m, e = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1); o = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); nt.links.new(g.outputs['Backfacing'], m.inputs[0]); nt.links.new(b.outputs[0], m.inputs[1]); nt.links.new(e.outputs[0], m.inputs[2]); nt.links.new(m.outputs[0], o.inputs[0])
    return w
MT = {'pneu': mat('p', (('Base Color', TX + 'b.color.png', 0), ('Roughness', TX + 'r.data.png', 1), ('Metallic', TX + 'm.data.png', 1), ('AO', TX + 'ao.data.png', 1), ('Normal', TX + 'nm.normal.png', 1))), 'jante': mat('j', (('Base Color', TJ + 'b.color.png', 0), ('Roughness', TJ + 'r.data.png', 1), ('Normal', TJ + 'nm.normal.png', 1))), 'sol': mat('s', c=(.55, .57, .60), r=.7)}
def obj(f, m, tz=0, dy=0.):
    Z = np.load(f); P, N = Z['p'].reshape(-1, 3), Z['n'].reshape(-1, 3); k = np.array((-1., -1, 1)) if tz else np.ones(3); P, N = P*k + (0, dy, 0), N*k; me = bpy.data.meshes.new(m); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist()); me.uv_layers.new(name='u').data.foreach_set('uv', Z['u'].astype(np.float32).ravel()); me.normals_split_custom_set(N.tolist()); me.materials.append(MT[m]); o = bpy.data.objects.new(m, me); sc.collection.objects.link(o); return o
D3 = I + '/../3D/'; G = [obj(D3 + 'neige_L.npz', 'pneu'), obj(D3 + 'jante_terre.npz', 'jante')]; D = [obj(D3 + 'neige_R.npz', 'pneu', 1), obj(D3 + 'jante_terre.npz', 'jante', 1)]
me = bpy.data.meshes.new('sol'); me.from_pydata([(-4, -4, -.331), (4, -4, -.331), (4, 4, -.331), (-4, 4, -.331)], [], [(0, 1, 2, 3)]); me.materials.append(MT['sol']); sc.collection.objects.link(bpy.data.objects.new('sol', me))
V = {'34': ((.95, -1.35, .38), (0, 0, 0), 60, 0), 'bande': ((.22, -.86, .20), (.015, -.30, .05), 60, 0), 'clou': ((.13, -.52, .20), (.035, -.30, .11), 70, 0), 'flanc': ((1.5, 0, .05), (0, 0, 0), 62, 0), 'droite': ((-.95, -1.35, .38), (0, 0, 0), 60, 1), 'interieur': ((-1.5, -.1, .05), (0, 0, 0), 62, 0)}
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); c.clip_start = .01; sc.camera = cam; L = []
def lampe(p, w, h, e): l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, h; l.energy = e; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); L.append((q, p))
lampe((1.0, -1.7, 1.5), .5, 1.6, 46); lampe((1.5, 1.7, .9), .35, 1.4, 22); lampe((-.9, -1.2, 1.4), .4, 1.2, 26); lampe((.4, -.3, 2.2), 1.6, .5, 24)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.36, .39, .44, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(a[0]); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 1000; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'
for x in a[1:]:
    if '=' not in x: continue
    v, f = x.split('='); p, t, fo, dr = V[v]; s = -1 if v in ('droite', 'interieur') else 1
    for o in G: o.hide_render = bool(dr)
    for o in D: o.hide_render = not dr
    for q, pp in L: q.location = (pp[0]*s, pp[1], pp[2]); q.rotation_euler = (-mathutils.Vector(q.location)).to_track_quat('-Z', 'Y').to_euler()
    cam.location = p; cam.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = fo; sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
