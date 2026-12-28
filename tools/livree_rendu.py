# Photos de studio de la livree.   blender -b -P Outils/livree_rendu.py -- <planche.png> <dossier de sortie> <vue,vue...> [echantillons] [largeur]
import bpy, json, sys, os, numpy as np, mathutils
T = 'D:/rallye2_livree/'; A = sys.argv[sys.argv.index('--') + 1:]; PL, SOR, VUES = A[0], A[1], A[2].split(','); ECH = int(A[3]) if len(A) > 3 else 32; LX = int(A[4]) if len(A) > 4 else 1500
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Q = json.load(open(T + 'mats.json')); Z = np.load(T + (A[5] if len(A) > 5 else 'scene.npz')); MM = {}
def mat(m):
    if m in MM: return MM[m]
    a = bpy.data.materials.new(m); a.use_nodes = True; nt = a.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = Q.get(m, {}); L = nt.links.new
    def tex(f, nc, uv='u'):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; L(u.outputs[0], t.inputs[0]); return t
    if m == 'vivace':                                                                     # comme le jeu : fond d'origine, puis peinture (UV1) la ou le masque de peinture est blanc
        c = tex(T + 'tex/vivace_main_c.data.png', 1); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; L(c.outputs[0], x.inputs[0]); L(tex(T + 'tex/vivace_main_b.color.png', 0).outputs[0], x.inputs[6]); L(tex(PL, 0, 'v').outputs[0], x.inputs[7]); z = nt.nodes.new('ShaderNodeMix'); z.data_type = 'RGBA'; L(tex(T + 'tex/vivace_main_m.data.png', 1).outputs[0], z.inputs[0]); L(x.outputs[2], z.inputs[6]); z.inputs[7].default_value = (.008, .008, .009, 1); L(z.outputs[2], b.inputs['Base Color'])
        r = nt.nodes.new('ShaderNodeMix'); L(c.outputs[0], r.inputs[0]); L(tex(T + 'tex/vivace_main_r.data.png', 1).outputs[0], r.inputs[2]); r.inputs[3].default_value = .42; L(r.outputs[0], b.inputs['Roughness']); L(c.outputs[0], b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .04; nm = T + 'tex/vivace_main_nm.normal.png'
        L(tex(T + 'tex/vivace_main_o.data.png', 1).outputs[0], b.inputs['Alpha']) if 0 else None
    elif m == 'cherrier_rally2_banner': L(tex(PL.replace('planche_', 'bandeau_') if 'planche_' in PL else T + 'bandeau.png', 0).outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .3; nm = None
    elif m == 'prise_peinte': b.inputs['Base Color'].default_value = (*json.load(open(PL.replace('planche_', 'c1_').replace('.png', '.json'))), 1); b.inputs['Roughness'].default_value = .3; nm = None
    elif m in ('generic_rallyparts', 'vivace_int_stripped'):                              # suivent la couleur 1 de la configuration : noir
        b.inputs['Base Color'].default_value = (.008, .008, .009, 1); b.inputs['Roughness'].default_value = .3; nm = q.get('normalMap')
    elif 'glass' in m and 'light' not in m:
        b.inputs['Base Color'].default_value = (.012, .014, .015, 1); b.inputs['Roughness'].default_value = .03; b.inputs['Alpha'].default_value = .86; nm = None
    else:
        f = q.get('baseColorMap') or q.get('colorMap'); nm = q.get('normalMap'); col = q.get('col')
        if f: L(tex(f, 0).outputs[0], b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value = tuple(col[:3]) + (1,) if col else (.03, .03, .032, 1)
        b.inputs['Roughness'].default_value = .5
        if 'roughnessMap' in q: L(tex(q['roughnessMap'], 1).outputs[0], b.inputs['Roughness'])
        if 'metallicMap' in q: L(tex(q['metallicMap'], 1).outputs[0], b.inputs['Metallic'])
        if 'opacityMap' in q: L(tex(q['opacityMap'], 1).outputs[0], b.inputs['Alpha'])
    if nm:
        n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'u'; s = nt.nodes.new('ShaderNodeSeparateColor'); c = nt.nodes.new('ShaderNodeCombineColor'); L(tex(nm, 1).outputs[0], s.inputs[0]); L(s.outputs[0], c.inputs[0]); L(s.outputs[1], c.inputs[1]); c.inputs[2].default_value = 1; L(c.outputs[0], n.inputs['Color']); L(n.outputs[0], b.inputs['Normal'])
    MM[m] = a; return a
sol = 9
for k in Z.files:
    if k[-1] != 'p': continue
    i, n, m, pi, _ = k.split('|')
    if m in ('glass_invisible', 'glass_cracks') or n.endswith('_dmg') or n.endswith('_int') and 'glass' in n: continue
    p = Z[k]; b = k[:-1]; me = bpy.data.meshes.new(n); t = len(p)//3; me.from_pydata(p.tolist(), [], np.arange(3*t).reshape(-1, 3).tolist())
    if 'tire' in n: sol = min(sol, p[:, 2].min())
    for c in 'uv':
        l = me.uv_layers.new(name=c); l.data.foreach_set('uv', np.nan_to_num(Z[b + c]).astype(np.float32).ravel())
    me.shade_smooth(); me.normals_split_custom_set(Z[b + 'n'].tolist()); me.materials.append(mat(m)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
sol = 0 if sol > 5 else sol
def simple(n, c, r):
    a = bpy.data.materials.new(n); a.use_nodes = True; b = next(x for x in a.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return a
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, sol)); bpy.context.object.data.materials.append(simple('sol', (.16, .165, .17), .38))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .31, .33, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def lum(p, c, e, s, sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; l.shape = 'RECTANGLE'; l.size_y = sy or s; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lum((0, 0, 4.6), (0, 0, 0), 190, 2.2, 6); lum((6, -1.5, 2.6), (0, 0, .6), 210, 6, 1.3); lum((-6, 1, 2.6), (0, 0, .6), 210, 6, 1.3); lum((0, -7.5, 3.6), (0, 0, .6), 230, 7, 2.6); lum((0, 7.5, 3.8), (0, 0, .7), 230, 7, 2.6)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co
# vue : position, cible, focale (negatif = projection plate, largeur en metres), hauteur / largeur
V = {'34av': ((4.3, -5.6, 1.75), (0, -.15, .62), 58, .6), '34avd': ((-4.3, -5.6, 1.75), (0, -.15, .62), 58, .6), '34ar': ((4.5, 5.6, 1.9), (0, .1, .66), 58, .6), 'profil': ((9, 0, .85), (0, 0, .72), 72, .42), 'profild': ((-9, 0, .85), (0, 0, .72), 72, .42), 'face': ((0, -8, 1.15), (0, 0, .7), 105, .62), 'dos': ((0, 8, 1.25), (0, 0, .72), 105, .62), 'dessus': ((2.6, -4.6, 5.0), (0, -.1, .6), 56, .66), 'plan': ((0, -.05, 12), (0, -.05, 0), -4.8, .5),
     'pcapot': ((1.0, -3.6, 2.0), (0, -1.45, .8), 50, .62), 'pporte': ((3.2, .5, .75), (.8, .35, .55), 45, .62), 'pbas': ((2.6, -.45, .55), (.8, -.35, .38), 50, .5), 'par': ((3.1, 2.6, 1.1), (.7, 1.45, .72), 48, .62), 'ptoit': ((1.6, 3.4, 2.6), (0, .9, 1.2), 50, .62), 'phayon': ((.9, 4.6, 1.2), (0, 2, .75), 60, .62), 'orthoG': ((9, 0, .7), (0, 0, .7), -4.7, .36), 'orthoF': ((0, -9, .7), (0, 0, .7), -2.2, .75), 'orthoR': ((0, 9, .7), (0, 0, .7), -2.2, .75)}
sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; os.makedirs(SOR, exist_ok=True)
try:
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: pr.compute_device_type = t; pr.get_devices(); assert any(d.type == t for d in pr.devices); sc.cycles.device = 'GPU'; [setattr(d, 'use', True) for d in pr.devices]; print('calcul', t); break
        except Exception: pass
except Exception as e: print('processeur', e)
for v in VUES:
    p, cib, mm, r = V[v]; co.location = p
    co.rotation_euler = (mathutils.Vector(cib) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler() if v != 'plan' else (0, 0, 1.5707963)
    c.type = 'ORTHO' if mm < 0 else 'PERSP'
    if mm < 0: c.ortho_scale = -mm
    else: c.lens = mm
    sc.render.resolution_x = LX; sc.render.resolution_y = int(LX*r); sc.render.filepath = os.path.join(SOR, 'livree_' + v + '.jpg'); bpy.ops.render.render(write_still=True)
