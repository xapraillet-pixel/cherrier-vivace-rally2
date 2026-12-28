# blender -b -P Outils/baie_apercu.py -- detail|leger|final echantillons vue...    (final = version du jeu avec ses textures cuites)
import bpy, sys, os, json, numpy as np, mathutils
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import baie_moteur as B
a = sys.argv[sys.argv.index('--') + 1:]; MODE, ECH, VUES = a[0], int(a[1]), a[2:]; TMP = 'D:/rallye2_tmp/'; TX = os.path.join(ICI, '..', '3D', 'textures_moteur')
from baie_apercu_liste import OTE; OTE += ('vivace_hood', 'vivace_logo_hood')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MM = {}
def mat(m):
    if m in MM: return MM[m]
    w = bpy.data.materials.new(m); w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); S = lambda k, v: setattr(b.inputs[k], 'default_value', v)
    if m == 'FINAL':
        def tex(f, nc): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TX, f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t.outputs[0]
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(tex('cherrier_rally2_engine_b.color.png', 0), x.inputs[6]); nt.links.new(tex('cherrier_rally2_engine_ao.data.png', 1), x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
        nt.links.new(tex('cherrier_rally2_engine_r.data.png', 1), b.inputs['Roughness']); nt.links.new(tex(os.environ.get('METAL', 'cherrier_rally2_engine_m.data.png'), 1), b.inputs['Metallic']); n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('cherrier_rally2_engine_nm.normal.png', 1), n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    elif m in B.MAT: c, me, r, _ = B.MAT[m]; S('Base Color', (*c, 1)); S('Metallic', me); S('Roughness', r)
    elif m == 'vivace': S('Base Color', (.32, .62, .03, 1)); S('Roughness', .3); S('Coat Weight', .6)
    elif 'glass' in m: S('Base Color', (.05, .06, .06, 1)); S('Roughness', .05)
    else: S('Base Color', (.05, .05, .055, 1)); S('Roughness', .5)
    MM[m] = w; return w
def obj(n, P, N, m, U=None):
    me = bpy.data.meshes.new(n); t = len(P)//3; me.from_pydata(P.reshape(-1, 3), [], np.arange(3*t).reshape(-1, 3))
    if U is not None: uv = me.uv_layers.new(name='u'); uv.data.foreach_set('uv', U.astype(np.float32).ravel())
    if N is not None: me.normals_split_custom_set(N.reshape(-1, 3))
    me.materials.append(mat(m)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
if 'seul' not in VUES[0]:
    V = np.load(TMP + 'voiture.npz')
    for k in V.files:
        if k.endswith('|p'):
            _, n, m, _ = k.split('|')
            if n.startswith(OTE) or V[k][:, 1].min() > -.6 or m in ('glass_invisible', 'vivace_glass_int'): continue
            obj(n, V[k], V[k[:-1] + 'n'], m)
    V = None
if MODE == 'final':
    F = np.load(os.path.join(ICI, '..', '3D', 'moteur_rally2_final.npz'))
    for k in F.files:
        if k.endswith('|p'): obj(k, F[k], F[k[:-1] + 'n'], 'FINAL', F[k[:-1] + 'u'])
else:
    for p in B.tout():
        for i, q in enumerate(p.L):
            if MODE == 'leger': obj(p.nom, q.t[0], q.t[1], q.mats[0]); continue
            G = {}
            for m, V, F in q.H: G.setdefault(m, []).append((V, F))
            for m, L in G.items():
                o = np.cumsum([0] + [len(v) for v, _ in L]); me = bpy.data.meshes.new(p.nom); me.from_pydata(np.concatenate([v for v, _ in L]), [], np.concatenate([f + k for (_, f), k in zip(L, o)])); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); me.materials.append(mat(m)); sc.collection.objects.link(bpy.data.objects.new(p.nom, me))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.8, .82, .86, 1); bg.inputs[1].default_value = .6
hd = os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', 'interior.exr')                  # vrai decor : sur un fond uni, le metal parait plat
if os.path.exists(hd): t = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(hd); w.node_tree.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .9
def lum(p, c, e, s, sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lum((0, -2.0, 3.4), (0, -1.5, .7), 90, .5, 2.6); lum((2.3, -3.2, 2.4), (0, -1.5, .7), 55, 1.); lum((-2.4, -2.6, 2.2), (0, -1.5, .7), 35, 1.); bpy.ops.mesh.primitive_plane_add(size=30)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .01
sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6
V = {'therm_photo': ((-.02, -2.02, 1.42), (-.01, -1.36, .74), 60, 1400, 950), 'therm_ecran': ((.16, -1.70, 1.08), (-.02, -1.28, .77), 60, 1400, 950), 'avant': ((0, -3.5, 2.55), (0, -1.60, .62), 50, 1500, 1000), 'dessus': ((0, -1.72, 2.7), (0, -1.58, .6), 50, 1500, 1000), 'gauche': ((.85, -2.25, 1.35), (.08, -1.55, .66), 40, 1400, 950), 'droite': ((-.85, -2.3, 1.35), (-.12, -1.58, .64), 40, 1400, 950), 'arriere': ((-.10, -.95, 1.22), (-.02, -1.36, .68), 35, 1400, 950),
     'pres_haut': ((-.16, -2.02, 1.16), (-.09, -1.58, .70), 40, 1400, 950), 'pres_turbo': ((.30, -1.85, 1.18), (.06, -1.36, .69), 45, 1400, 950), 'pres_papillon': ((-.50, -1.98, 1.22), (-.24, -1.80, .62), 45, 1400, 950), 'pres_radiateur': ((.30, -2.35, 1.20), (.05, -1.90, .62), 40, 1400, 950), 'pres_bocal': ((.62, -2.0, 1.15), (.36, -1.45, .70), 42, 1400, 950),
     'seul_av': ((-.6, -3.3, 1.15), (-.03, -1.55, .52), 60, 1400, 1000), 'seul_ar': ((-.7, .2, 1.2), (-.0, -1.5, .5), 60, 1400, 1000), 'seul_g': ((1.7, -2.3, 1.0), (.0, -1.6, .5), 55, 1400, 1000), 'seul_d': ((-1.8, -1.9, .9), (-.05, -1.6, .5), 55, 1400, 1000)}
for v in VUES: p, t, mm, rx, ry = V[v]; co.location = p; co.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = TMP + '%s_%s.jpg' % (MODE, v); bpy.ops.render.render(write_still=True)
