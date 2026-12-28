# blender -b -P Outils/moteur_rendu.py -- <scene.npz> <mats.json> <racine scene> <echantillons> vues...
import bpy, sys, os, json, numpy as np, mathutils
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); src = open(os.path.join(ICI, 'matieres.py'), encoding='utf8').read(); M = eval('{' + src[src.index('M = {') + 5:src.index('def textures')])
a = sys.argv[sys.argv.index('--') + 1:]; SC, MJ, RAC, ECH = a[0], json.load(open(a[1])), a[2], int(a[3]); VUES = a[4:]; D3 = os.path.join(ICI, '..', '3D'); OUT = os.path.join(ICI, '..', 'Rendus')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MM = {}
OTE = ('vivace_engine_i4', 'vivace_intake_i4', 'vivace_turbo_i4', 'vivace_intercooler', 'vivace_podfilter', 'vivace_engbay', 'vivace_strut_bar', 'vivace_radiator', 'vivace_hood_b', 'vivace_logo_hood', 'glass_invisible')
def mat(m):
    if m in MM: return MM[m]
    w = bpy.data.materials.new(m); w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; S = lambda k, v: setattr(b.inputs[k], 'default_value', v)
    def tex(f, nc): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t
    if m in M:
        c, me, ro, *r = M[m]; S('Base Color', (*c, 1)); S('Metallic', me); S('Roughness', ro)
        if r and r[0]: L.new(tex(os.path.join(D3, 'textures', 'r2_%s.png' % r[0]), 0).outputs[0], b.inputs['Base Color'])
        if len(r) > 1: S('Alpha', r[1])
        if m == 'r2_carbone': S('Coat Weight', 1); S('Coat Roughness', .05)
    elif m == 'vivace': S('Base Color', (.32, .62, .03, 1)); S('Roughness', .3); S('Coat Weight', .6)
    else:
        q = MJ.get(m, {}); f = lambda k: os.path.join(RAC, q[k])
        if 'baseColorMap' in q: L.new(tex(f('baseColorMap'), 0).outputs[0], b.inputs['Base Color'])
        else: S('Base Color', (.06, .06, .065, 1)); S('Roughness', .45)
        for k, i in (('roughnessMap', 'Roughness'), ('metallicMap', 'Metallic'), ('opacityMap', 'Alpha')):
            if k in q: L.new(tex(f(k), 1).outputs[0], b.inputs[i])
    MM[m] = w; return w
def charge(f, ote=()):
    Z = np.load(f)
    for k in Z.files:
        if not k.endswith('|p'): continue
        i, n, m, _ = k.split('|')
        if any(n.startswith(o) or m == o for o in ote): continue
        p = Z[k]; me = bpy.data.meshes.new(n); t = len(p)//3; me.from_pydata(p.tolist(), [], np.arange(3*t).reshape(-1, 3).tolist()); uv = me.uv_layers.new(name='u'); uv.data.foreach_set('uv', Z[k[:-1] + 'u'].astype(np.float32).ravel()); me.normals_split_custom_set(Z[k[:-1] + 'n'].tolist()); me.materials.append(mat(m)); sc.collection.objects.link(bpy.data.objects.new(n, me))
charge(SC, OTE); charge(os.path.join(D3, 'moteur.npz'))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .82, .86, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def lum(p, c, e, s): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lum((0, -2.2, 3.6), (0, -1.5, .7), 120, 2.5); lum((2.5, -3.5, 2.2), (0, -1.5, .7), 60, 1.2); bpy.ops.mesh.primitive_plane_add(size=30)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .01
sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
V = {'avant': ((0, -3.9, 3.0), (0, -1.55, .62), 50, 1500, 1000), 'dessus': ((0, -1.75, 2.9), (0, -1.50, .6), 50, 1500, 1000), 'gauche': ((.95, -2.35, 1.45), (.08, -1.50, .66), 40, 1300, 900), 'droite': ((-.95, -2.35, 1.40), (-.10, -1.55, .64), 40, 1300, 900), 'arriere': ((-.25, -.95, 1.30), (-.02, -1.38, .62), 32, 1300, 900)}
for v in VUES: p, t, mm, rx, ry = V[v]; co.location = p; co.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = os.path.join(OUT, 'moteur_%s.png' % v); bpy.ops.render.render(write_still=True)
