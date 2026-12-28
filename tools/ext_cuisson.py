# Planche commune des pieces non peintes (plastique noir, carbone, acier) : deplie, range, cuit les creux et les aretes.   python Outils/blender_file.py -b -P Outils/ext_cuisson.py -- 2048
#   -> 3D/ext_uv_planche.npz et D:/rallye2_ext/planche_*.png    suite : ext_planche.py
import bpy, sys, os, pickle, functools, numpy as np
print = functools.partial(print, flush=True)
I = os.path.dirname(os.path.abspath(__file__)); PX = int(sys.argv[sys.argv.index('--') + 1]); R = I + '/../3D/'; T = 'D:/rallye2_ext/planche_'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = {}
for f in ('ext_pieces.npz', 'ext_elargisseur.npz'):
    z = np.load(R + f); Z.update({k[:-2]: (z[k].astype(float), z[k[:-1] + 'n'].astype(float)) for k in z.files if k.endswith('|p') and len(z[k])})
JUM = lambda k: k.split('|')[0].endswith('_R') and not k.startswith('retros')              # cote droit = miroir du gauche : meme place sur la planche
K = [k for k in Z if k.split('|')[1] in ('noir', 'carbon', 'metal') and not JUM(k)]; P = [Z[k][0] for k in K]; N = [Z[k][1] for k in K]
VER = np.array([[(-.205, 9, -.1025), (.205, 9, -.1025), (.205, 9, .1025)], [(-.205, 9, -.1025), (.205, 9, .1025), (-.205, 9, .1025)]]); P.append(VER); N.append(np.tile((0, -1., 0), (2, 3, 1)))     # place du verrou, trois fois plus fine
def mesh(nom, P, N):
    P = P.reshape(-1, 3); V, i = np.unique(P.round(6), axis=0, return_inverse=True); i = i.ravel(); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], i.reshape(-1, 3).tolist()); me.normals_split_custom_set(N.reshape(-1, 3).tolist()) if nom != 'd' else None; o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
O = [mesh('m%d' % i, p, n) for i, (p, n) in enumerate(zip(P, N))]; assert all(len(o.data.polygons) == len(p) for o, p in zip(O, P))
for o in O: o.select_set(True)
bpy.context.view_layer.objects.active = O[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(55), island_margin=0, area_weight=.2, correct_aspect=True, scale_to_bounds=False); print('deplie'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=5/PX, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); D = {}
def uv(o): a = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', a); return a.reshape(-1, 3, 2)
air = lambda u: abs((u[:, 1, 0] - u[:, 0, 0])*(u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1])*(u[:, 2, 0] - u[:, 0, 0])).sum()/2; tot = 0
for k, o in zip(K + ['verrou'], O): u = uv(o); D[k] = u; tot += air(u)
print('remplissage %.0f %%, %.0f px par metre' % (tot*100, np.sqrt(air(D['verrou'])/(.41*.205))*PX)); lo = min(u.min() for u in D.values()); hi = max(u.max() for u in D.values()); assert lo >= 0 and hi <= 1, (lo, hi)
for k in Z:
    if JUM(k) and k.split('|')[1] in ('noir', 'metal'): g = k.replace('_R|', '_L|'); e = abs((Z[k][0]*[-1, 1, 1])[:, ::-1] - Z[g][0]).max(); assert e < 2e-4, (k, e); D[k] = D[g][:, ::-1]
np.savez(R + 'ext_uv_planche.npz', **D)
bpy.ops.object.select_all(action='DESELECT')                                              # la voiture autour, pour l'ombre dans les creux
G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb')); dec = [mesh('d', p, n) for k, (p, n) in Z.items() if k not in K and k.split('|')[1] not in ('plexi', 'verrou')]
for n in ('vivace_body', 'vivace_underbody', 'vivace_roof', 'vivace_tailgate_a', 'vivace_door_FL', 'vivace_door_FR'):
    for q in G[n]: dec.append(mesh('d', np.asarray(q[1], float).reshape(-1, 3, 3), np.asarray(q[2], float)))
im = bpy.data.images.new('c', PX, PX, float_buffer=True); w = bpy.data.materials.new('c'); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; em = nt.nodes.new('ShaderNodeEmission'); s = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], s.inputs[0])
for o in O: o.data.materials.clear(); o.data.materials.append(w); o.select_set(True)
O[-1].select_set(False); bpy.context.view_layer.objects.active = O[0]; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; sc.render.bake.margin = 6
def cuit(nom, ech, noeud):
    q = noeud(); nt.links.new(q, em.inputs[0]); sc.cycles.samples = ech; bpy.ops.object.bake(type='EMIT', margin=6); a = np.empty(PX*PX*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(PX, PX, 4)[::-1, :, 0]; np.save(T + nom + '.npy', a); print(nom, a.min(), a.max(), a.mean())
def ao(d, dedans=False):
    def f(): n = nt.nodes.new('ShaderNodeAmbientOcclusion'); n.samples = 8; n.inside = dedans; n.inputs['Distance'].default_value = d; return n.outputs['AO']
    return f
def arete():
    b = nt.nodes.new('ShaderNodeBevel'); b.samples = 8; b.inputs['Radius'].default_value = .006; g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'DOT_PRODUCT'; nt.links.new(b.outputs[0], v.inputs[0]); nt.links.new(g.outputs['Normal'], v.inputs[1]); m = nt.nodes.new('ShaderNodeMath'); m.operation = 'SUBTRACT'; m.inputs[0].default_value = 1; nt.links.new(v.outputs['Value'], m.inputs[1]); return m.outputs[0]
cuit('ao', 24, ao(.35)); cuit('creux', 16, ao(.03)); cuit('arete', 16, arete)
