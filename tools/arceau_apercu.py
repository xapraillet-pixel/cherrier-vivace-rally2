# blender -b -P Outils/arceau_apercu.py -- detail|leger|final echantillons vue...    images -> D:/rallye2_tmp_arceau/
import bpy, sys, os, json, numpy as np, mathutils
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import arceau_modele as B
a = sys.argv[sys.argv.index('--') + 1:]; TAILLE = float(os.environ.get('TAILLE', 1)); MODE, ECH, VUES = a[0], int(a[1]), a[2:]; TMP = 'D:/rallye2_tmp_arceau/'; TX = os.path.join(ICI, '..', '3D', 'textures_arceau')
OTE = ('vivace_rollcage', 'grp_extinguisher', 'grp_footplate', 'vivace_dash', 'vivace_display_frame', 'vivace_gauges', 'digidash', 'vivace_hood_b', 'vavace_signalstalk', 'vivace_wiperstalk', 'vivace_windshield')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MM = {}
def mat(m):
    if m in MM: return MM[m]
    w = bpy.data.materials.new(m); w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); S = lambda k, v: setattr(b.inputs[k], 'default_value', v)
    def tex(f, nc, uv='u'):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TX, f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; nt.links.new(u.outputs[0], t.inputs[0]); return t.outputs[0]
    def mul(c, a_): x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(c, x.inputs[6]); nt.links.new(a_, x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    def nor(c): n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'u'; nt.links.new(c, n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    P = 'cherrier_rally2_cage_%s.png'; Q = 'cherrier_rally2_flock_%s.png'
    if m == 'FINAL_cage': mul(tex(P % 'b.color', 0), tex(P % 'ao.data', 1)); nt.links.new(tex(P % 'r.data', 1), b.inputs['Roughness']); nt.links.new(tex(P % 'm.data', 1), b.inputs['Metallic']); nor(tex(P % 'nm.normal', 1))
    elif m == 'FINAL_flock': mul(tex(Q % 'b.color', 0), tex(P % 'ao.data', 1, 'u2')); nt.links.new(tex(Q % 'r.data', 1), b.inputs['Roughness']); nor(tex(Q % 'nm.normal', 1)); S('Specular IOR Level', .25)
    elif m == 'verre' and os.path.exists(TMP + 'page.png'): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TMP + 'page.png'); nt.links.new(t.outputs[0], b.inputs['Emission Color']); S('Emission Strength', 1.3); S('Base Color', (.004, .004, .005, 1)); S('Roughness', .1)
    elif m in B.MAT: c, me, r, _ = B.MAT[m]; S('Base Color', (*c, 1)); S('Metallic', me); S('Roughness', r)
    elif m == 'vivace': S('Base Color', (.32, .34, .36, 1)); S('Roughness', .4)
    elif m == 'vivace_int_stripped': S('Base Color', (.30, .31, .33, 1)); S('Roughness', .45)
    elif m == 'rollcage': S('Base Color', (.25, .26, .28, 1)); S('Roughness', .4)
    else: S('Base Color', (.05, .05, .055, 1)); S('Roughness', .55)
    MM[m] = w; return w
def obj(n, P, N, m, U=None, U2=None):
    me = bpy.data.meshes.new(n); t = len(P.reshape(-1, 3))//3; me.from_pydata(P.reshape(-1, 3), [], np.arange(3*t).reshape(-1, 3))
    for k, u in (('u', U), ('u2', U2)):
        if u is not None: me.uv_layers.new(name=k).data.foreach_set('uv', np.asarray(u, np.float32).ravel())
    if N is not None: me.polygons.foreach_set('use_smooth', [True]*t); me.normals_split_custom_set(N.reshape(-1, 3))
    me.materials.append(mat(m)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
if 'seul' not in VUES[0]:
    V = np.load('D:/rallye2_hab/scene.npz')
    for k in V.files:
        if k.endswith('|p'):
            n, m = k.split('|')[1:3]
            if n.startswith(OTE) or 'glass' in m or V[k][:, 1].min() > 2.5 or V[k][:, 1].max() < -1.6 or n.startswith(('character', 'vivace_grp_windownet')): continue
            obj(n, V[k], V[k[:-1] + 'n'], m)
    V = None
if MODE == 'final':
    F = np.load(os.path.join(ICI, '..', '3D', 'arceau_final.npz'))
    for k in F.files:
        if k.endswith('|p'): m = k.split('|')[2]; obj(k, F[k], F[k[:-1] + 'n'], 'verre' if m == 'ecran' else 'FINAL_' + m, F[k[:-1] + 'u'], F[k[:-1] + 'v'])
else:
    for p in B.tout():
        for i, q in enumerate(p.L):
            if MODE == 'leger' or getattr(q, 'verre', 0): obj(p.nom, q.t[0], q.t[1], q.mats[0], getattr(q, 'ecran', None)); continue
            G = {}
            for m, V, F in q.H: G.setdefault(m, []).append((V, F))
            for m, L in G.items():
                o = np.cumsum([0] + [len(v) for v, _ in L]); me = bpy.data.meshes.new(p.nom); me.from_pydata(np.concatenate([v for v, _ in L]), [], np.concatenate([f + k for (_, f), k in zip(L, o)])); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); me.materials.append(mat(m)); sc.collection.objects.link(bpy.data.objects.new(p.nom, me))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.8, .84, .9, 1); bg.inputs[1].default_value = 1.0
def lum(p, c, e, s, sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lum((0, -2.6, 2.6), (0, -.7, .8), 160, 2.2, 1.0); lum((0, .75, 1.30), (0, -.6, .7), 14, .9, .3); lum((1.9, -.3, 1.6), (0, -.6, .7), 45, .8); lum((-1.9, -.3, 1.6), (0, -.6, .7), 45, .8)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .02
sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .9; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5
V = {'bord_tole': ((.40, -.48, .86), (.655, -.24, .60), 42, 1300, 900), 'int_porte': ((.12, .02, 1.02), (.66, -.22, .62), 30, 1300, 900), 'porte': ((1.75, -.75, 1.05), (.45, -.18, .72), 30, 1300, 900), 'tole': ((1.25, -.62, .95), (.64, -.18, .62), 40, 1300, 900), 'arriere': ((0, 2.75, 1.25), (0, .9, .92), 34, 1300, 900), 'croix': ((-.12, 1.02, 1.10), (0, .46, .90), 34, 1300, 900), 'plafond': ((.05, -.75, .98), (.12, .30, 1.32), 24, 1300, 900),
     'pied': ((.18, .02, .78), (.62, -.70, .42), 36, 1300, 900), 'seul_tout': ((2.6, -2.5, 1.9), (0, .2, .82), 42, 1400, 900), 'angle': ((.10, .05, 1.10), (.55, .46, 1.28), 34, 1300, 900)}
for v in VUES: p, t, mm, rx, ry = V[v]; co.location = p; co.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = int(rx*TAILLE), int(ry*TAILLE); sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = TMP + '%s_%s.jpg' % (MODE, v); bpy.ops.render.render(write_still=True)
