# Depliage et cuisson (ombre, creux, aretes) de la rampe, des attaches, des ecopes et des phares d'angle, planche a part.   python Outils/blender_file.py -b -P Outils/ext_rampe_cuisson.py -- 2048   -> 3D/ext_rampe_uv.npz, D:/rallye2_rampe/planche_*.npy     suite : ext_rampe_textures.py
# Le cote droit reprend la place du gauche sur la planche. Glace, diodes, grillage et pare-chocs peint n'y sont pas.
import bpy, sys, os, functools, numpy as np
print = functools.partial(print, flush=True)
I = os.path.dirname(os.path.abspath(__file__)); PX = int(sys.argv[sys.argv.index('--') + 1]); R = I + '/../3D/'; T = 'D:/rallye2_rampe/planche_'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
z = np.load(R + 'ext_rampe.npz'); Z = {k[:-2]: (z[k].astype(float), z[k[:-1] + 'n'].astype(float)) for k in z.files if k.endswith('|p')}
K = [k for k in Z if k.split('|')[1] in ('carbon', 'quinc', 'chrome') and '_R|' not in k]; O = []
def mesh(nom, P, N=None):
    V, i = np.unique(P.reshape(-1, 3).round(6), axis=0, return_inverse=True); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], i.ravel().reshape(-1, 3).tolist())
    if N is not None: me.normals_split_custom_set(N.reshape(-1, 3).tolist())
    o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
for k in K: o = mesh(k, *Z[k]); assert len(o.data.polygons) == len(Z[k][0]), k; O.append(o); o.select_set(True)
bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(60), island_margin=0, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=5/PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); D = {}
def uv(o): a = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', a); return a.reshape(-1, 3, 2)
a3 = lambda p: np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum()/2; a2 = lambda u: abs((u[:, 1, 0] - u[:, 0, 0])*(u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1])*(u[:, 2, 0] - u[:, 0, 0])).sum()/2
for k, o in zip(K, O):
    D[k] = uv(o); g = k.replace('_L|', '_R|')
    if g != k: assert abs((Z[g][0]*[-1, 1, 1])[:, ::-1] - Z[k][0]).max() < 2e-4; D[g] = D[k][:, ::-1]
m = sum(a2(D[k]) for k in K); print('remplissage %.0f %%, %.0f px par metre' % (100*m, np.sqrt(m/sum(a3(Z[k][0]) for k in K))*PX)); np.savez(R + 'ext_rampe_uv.npz', **D); bpy.ops.object.select_all(action='DESELECT')
E = np.load(R + 'ext_pieces.npz'); [mesh('d', E[k].astype(float)) for k in E.files if k.endswith('|p') and k.startswith('capot')]; [mesh('d', Z[k][0]) for k in Z if k.startswith('bumper') or ('_R|' in k and k.split('|')[1] in ('carbon', 'quinc', 'chrome'))]
im = bpy.data.images.new('c', PX, PX, float_buffer=True); w = bpy.data.materials.new('c'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; em = nt.nodes.new('ShaderNodeEmission'); s = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], s.inputs[0])
for o in O: o.data.materials.clear(); o.data.materials.append(w); o.select_set(True)
bpy.context.view_layer.objects.active = O[0]; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False
def cuit(nom, ech, q): nt.links.new(q, em.inputs[0]); sc.cycles.samples = ech; bpy.ops.object.bake(type='EMIT', margin=6); a = np.empty(PX*PX*4, np.float32); im.pixels.foreach_get(a); np.save(T + nom + '.npy', a.reshape(PX, PX, 4)[:, :, 0]); print(nom, a.min(), a.max())
def ao(d): n = nt.nodes.new('ShaderNodeAmbientOcclusion'); n.samples = 8; n.inputs['Distance'].default_value = d; return n.outputs['AO']
def arete(): b = nt.nodes.new('ShaderNodeBevel'); b.samples = 8; b.inputs['Radius'].default_value = .003; g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; nt.links.new(b.outputs[0], v.inputs[0]); nt.links.new(g.outputs['Normal'], v.inputs[1]); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'SUBTRACT'; m.inputs[0].default_value = 1; nt.links.new(v.outputs['Value'], m.inputs[1]); return m.outputs[0]
cuit('ao', 24, ao(.15)); cuit('creux', 16, ao(.015)); cuit('arete', 16, arete())
