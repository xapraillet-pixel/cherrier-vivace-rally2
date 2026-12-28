# Images de presentation 4K, studio sombre, voiture livree (presentation_scene.py).   VOIT=gravel|asphalt|deux python Outils/blender_file.py -b -P Outils/presentation_rendu.py -- <echantillons> <largeur> sortie.png=vue ...
import bpy, sys, os, json, numpy as np, mathutils
A = sys.argv[sys.argv.index('--') + 1:]; T = 'D:/rallye2_pres/'; I = os.path.dirname(os.path.abspath(__file__)); Q = json.load(open(T + 'mats.json')); VO = os.environ.get('VOIT', 'gravel')
s_ = open(I + '/livree_rendu.py', encoding='utf8').read(); sys.argv = ['x', '--', T + 'planche_usine.png', '.', 'x']; g = {'__file__': I + '/livree_rendu.py'}; exec(compile(s_.split('sol = 9\n')[0].replace("Z = np.load(T + (A[5] if len(A) > 5 else 'scene.npz'))", 'Z = {}'), 'l', 'exec'), g); sc = g['sc']; ancien = g['mat']; MM = {}
ALIAS = {**{'cherrier_rally2_brake_disc_' + c: 'cherrier_rally2_brake_disc' for c in ('FL', 'FR', 'RL', 'RR')}, 'Generic_racing_interior': 'generic_racing_interior', **{'vivace_' + c: 'vivace_lights' for c in ('brakelight_L', 'brakelight_R', 'chmsl', 'drl_signal_L', 'drl_signal_R', 'highbeam', 'lowbeam', 'reverselight', 'signal_L', 'signal_R', 'taillight')}}
def mat(m):
    m = ALIAS.get(m, m)
    if m in MM: return MM[m]
    if m == 'vivace' or m not in Q and not m.startswith('mirror'): a = MM[m] = ancien(m); dos(a); return a
    a = bpy.data.materials.new(m); a.use_nodes = True; nt = a.node_tree; B = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new; q = Q.get(m, {}); E = q.get('etages') or [{}]; s = {k: x for k, x in E[0].items() if not (k.endswith('Map') and (not isinstance(x, str) or x[:1] == '@'))}
    def tex(f, nc, uv='u', ech=None):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; o = u.outputs[0]
        if ech: k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = (*ech, 1); L(o, k.inputs[0]); o = k.outputs[0]
        L(o, t.inputs[0]); return t
    def mix(mode, a_, b_, f):
        k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = mode; k.inputs[0].default_value = f
        for e, x in ((6, a_), (7, b_)):
            if hasattr(x, 'links') or hasattr(x, 'is_output'): L(x, k.inputs[e])
            else: k.inputs[e].default_value = x
        return k.outputs[2]
    if m.startswith('mirror'): B.inputs['Base Color'].default_value = (.85,)*3 + (1,); B.inputs['Metallic'].default_value = 1; B.inputs['Roughness'].default_value = .02; MM[m] = a; return a
    if 'glass' in m or 'window' in m and 'baseColorMap' not in s: B.inputs['Base Color'].default_value = (.012, .014, .015, 1); B.inputs['Roughness'].default_value = .03; B.inputs['Alpha'].default_value = .12 if 'lamp' in m or 'light' in m else .30; MM[m] = a; return a
    uv = lambda k: 'v' if s.get(k + 'UseUV') == 1 else 'u'; fc = s.get('baseColorFactor') or s.get('diffuseColor') or [1, 1, 1, 1]; d = s.get('detailScale') or [1, 1]; f = s.get('baseColorMap') or s.get('colorMap'); c = (*fc[:3], 1); tb = None
    if m in ('generic_rallyparts', 'vivace_int_stripped'): c = (.008, .008, .009, 1); f = None
    if f: tb = tex(f, 0, uv('baseColorMap')); c = mix('MULTIPLY', tb.outputs[0], c, 1)
    if s.get('detailMap'): c = mix('LINEAR_LIGHT', c, tex(s['detailMap'], 1, uv('detailMap'), d).outputs[0], .5*float(s.get('detailBaseColorMapStrength', 1)))
    if s.get('ambientOcclusionMap'): c = mix('MULTIPLY', c, tex(s['ambientOcclusionMap'], 1, uv('ambientOcclusionMap')).outputs[0], .7)
    if isinstance(c, tuple): B.inputs['Base Color'].default_value = c
    else: L(c, B.inputs['Base Color'])
    for k, e, de in (('roughness', 'Roughness', .5), ('metallic', 'Metallic', 0)):
        fa = float(s.get(k + 'Factor', 1 if s.get(k + 'Map') else de))
        if s.get(k + 'Map'): n = nt.nodes.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; L(tex(s[k + 'Map'], 1, uv(k + 'Map')).outputs[0], n.inputs[0]); n.inputs[1].default_value = fa; L(n.outputs[0], B.inputs[e])
        else: B.inputs[e].default_value = fa
    B.inputs['Coat Weight'].default_value = float(s.get('clearCoatFactor', 0) or 0); B.inputs['Coat Roughness'].default_value = float(s.get('clearCoatRoughnessFactor', .05) or .05)
    if s.get('opacityMap'): L(tex(s['opacityMap'], 1, uv('opacityMap')).outputs[0], B.inputs['Alpha'])
    elif q.get('transparent') and tb and tb.image.channels == 4: L(tb.outputs[1], B.inputs['Alpha'])
    elif q.get('transparent') and s.get('opacityFactor') is not None: B.inputs['Alpha'].default_value = float(s['opacityFactor'])
    N = []
    for k, st, e, u in ((s.get('normalMap'), s.get('normalMapStrength', 1), None, uv('normalMap')), (s.get('detailNormalMap'), s.get('detailNormalMapStrength', 1), d, 'v' if s.get('normalDetailMapUseUV') == 1 else 'u')):
        if not k: continue
        n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = u; n.inputs['Strength'].default_value = min(float(st or 1), 1.5); se = nt.nodes.new('ShaderNodeSeparateColor'); co = nt.nodes.new('ShaderNodeCombineColor'); L(tex(k, 1, u, e).outputs[0], se.inputs[0]); L(se.outputs[0], co.inputs[0]); L(se.outputs[1], co.inputs[1]); co.inputs[2].default_value = 1; L(co.outputs[0], n.inputs['Color']); N.append(n.outputs[0])
    if len(N) == 2: k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'ADD'; L(N[0], k.inputs[0]); L(N[1], k.inputs[1]); w = nt.nodes.new('ShaderNodeVectorMath'); w.operation = 'NORMALIZE'; L(k.outputs[0], w.inputs[0]); N = [w.outputs[0]]
    if N: L(N[0], B.inputs['Normal'])
    if not q.get('deux'): dos(a)
    MM[m] = a; return a
def dos(a):                                                                               # comme le jeu : le dos des faces ne s'affiche pas
    nt = a.node_tree; o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); de = o.inputs[0].links[0].from_socket; x = nt.nodes.new('ShaderNodeMixShader'); ge = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(ge.outputs['Backfacing'], x.inputs[0]); nt.links.new(de, x.inputs[1]); nt.links.new(tr.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0])
def voiture(cfg, dx=0, dy=0, tour=0):
    Z = np.load(T + 'scene_%s.npz' % cfg); par = bpy.data.objects.new(cfg, None); sc.collection.objects.link(par); bas = 9
    for k in Z.files:
        if k[-1] != 'p': continue
        _, n, m, pi, _ = k.split('|')
        if pi.startswith('occupant_') or m in ('glass_invisible', 'glass_cracks') or n.endswith('_dmg') or 'glass' in n and n.endswith('_int'): continue
        p = Z[k]; b = k[:-1]; t = len(p)//3; me = bpy.data.meshes.new(n); me.from_pydata(p.tolist(), [], np.arange(3*t).reshape(-1, 3).tolist())
        if pi.startswith('tire_'): bas = min(bas, p[:, 2].min())
        for c in 'uv': u = np.nan_to_num(Z[b + c]).astype(np.float32); u = Z[b + 'u'] if c == 'v' and not np.isfinite(Z[b + 'v']).any() else u; me.uv_layers.new(name=c).data.foreach_set('uv', u.ravel())
        me.shade_smooth(); me.normals_split_custom_set(Z[b + 'n'].tolist()); me.materials.append(mat(m)); o = bpy.data.objects.new(n, me); o.parent = par; sc.collection.objects.link(o)
    par.location = (dx, dy, -bas); par.rotation_euler[2] = np.radians(tour); print(cfg, 'sol a', bas)
if VO == 'deux': voiture('gravel', -1.72, .2, 20); voiture('asphalt', 1.72, .2, -20)
else: voiture(VO)
# ---- studio : sol sombre satine, grandes boites a lumiere
def sol():
    bpy.ops.mesh.primitive_plane_add(size=80); a = bpy.data.materials.new('sol'); a.use_nodes = True; nt = a.node_tree; L = nt.links.new; B = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); B.inputs['Base Color'].default_value = (.030, .032, .035, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 9; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = .24; r.inputs[4].default_value = .33; L(tc.outputs['Object'], n.inputs[0]); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], B.inputs['Roughness'])
    f = nt.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 160; f.inputs['Detail'].default_value = 4; bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .12; bu.inputs['Distance'].default_value = .004; L(tc.outputs['Object'], f.inputs[0]); L(f.outputs[0], bu.inputs['Height']); L(bu.outputs[0], B.inputs['Normal']); bpy.context.object.data.materials.append(a)
sol(); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .058, .07, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35; la = 1.7 if VO == 'deux' else 1
def lum(p, c, e, x, y, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.shape = 'RECTANGLE'; l.size = x; l.size_y = y; l.color = col; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; sc.collection.objects.link(o)
lum((0, -.3, 4.4), (0, 0, 0), 330*la, 2.6*la, 5.5); lum((7, -3, 2.4), (0, 0, .7), 330, 5, 1.4, (1, .97, .93)); lum((-7, -2, 2.4), (0, 0, .7), 300, 5, 1.4, (.90, .95, 1)); lum((0, -9, 2.8), (0, 0, .5), 420, 8*la, 1.8); lum((0, 7.5, 3.4), (0, 0, .9), 170, 8*la, 1.2, (.85, .93, 1))
VU = {'34av': ((4.55, -6.2, 1.35), (-.16, -.20, .60), 53), '34ar': ((4.7, 6.1, 1.65), (-.12, .2, .66), 53), 'profil': ((10.5, 0, .85), (0, 0, .66), 72), 'face2': ((0, -11.5, 1.5), (0, 0, .50), 62), 'roue': ((2.9, -2.35, .55), (.86, -1.30, .38), 58), 'avant': ((1.75, -4.3, 1.02), (.12, -1.7, .60), 55)}
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(A[0]); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); sc.render.resolution_x = int(A[1]); sc.render.resolution_y = int(int(A[1])*9/16); sc.render.image_settings.file_format = 'PNG'
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try: pr.compute_device_type = t; pr.get_devices(); assert any(d.type == t for d in pr.devices); sc.cycles.device = 'GPU'; [setattr(d, 'use', d.type == t) for d in pr.devices]; print('calcul', t); break
    except Exception: pass
for x in A[2:]: f, v = x.split('='); p, q, mm = VU[v]; co.location = p; co.rotation_euler = (mathutils.Vector(q) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
