# Images simples facon Civetta (fond gris, soleil), 1 600 x 900, et miniatures du menu.   VOIT=gravel|asphalt|snow|service LIV=works|raceware|oilex|blastr|unlimited python Outils/blender_file.py -b -P Outils/images_simples.py -- <echantillons> <largeur> sortie.png=vue ...
# Faire d'abord : python Outils/presentation_scene.py <vivace assemble> <version>
import os, sys, re; I = os.path.dirname(os.path.abspath(__file__)); s = open(I + '/presentation_rendu.py', encoding='utf8').read(); LIV = os.environ.get('LIV', 'works'); FOND = os.environ.get('FOND', 'jour')
i = s.index('def voiture('); j = s.index("if VO == 'deux'"); k = s.index("VU = {"); exec(compile(s[:i], 'rendu', 'exec')); base_mat = mat; SK = '.cherrier_rally2_' + LIV
PEINT = json.load(open(os.environ['PEINT'])) if os.environ.get('PEINT') else [(.145, .337, .0056), (.0052, .0056, .0067), (.855, .871, .863)]                       # vert, noir, blanc de l'usine, en lineaire
def peinture(m, q):
    a = bpy.data.materials.new(m); a.use_nodes = True; nt = a.node_tree; L = nt.links.new; B = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new
    def tex(f, nc, uv): t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; u = N('ShaderNodeUVMap'); u.uv_map = uv; L(u.outputs[0], t.inputs[0]); return t
    def mix(mode, x, y, f, clamp=0):
        k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = mode
        for e, z in ((0, f), (6, x), (7, y)):
            if hasattr(z, 'is_output'): L(z, k.inputs[e])
            elif e == 0: k.inputs[0].default_value = z
            else: k.inputs[e].default_value = (*z[:3], 1)
        return k.outputs[2]
    def val(x, y, f):
        k = N('ShaderNodeMix'); k.data_type = 'FLOAT'
        for e, z in ((0, f), (2, x), (3, y)):
            if hasattr(z, 'is_output'): L(z, k.inputs[e])
            else: k.inputs[e].default_value = z
        return k.outputs[0]
    uv = lambda e, *K: 'v' if any(e.get(x) == 1 for x in K) else 'u'; col = (.3, .3, .3); rg, me_, co = .5, 0., 0.
    for n, e in enumerate(q['etages']):
        c = e.get('baseColorFactor', (1, 1, 1)); R_, M_, C_ = float(e.get('roughnessFactor', .4)), float(e.get('metallicFactor', 0)), float(e.get('clearCoatFactor', 0) or 0)
        if e.get('baseColorMap'): c = mix('MULTIPLY', tex(e['baseColorMap'], 0, uv(e, 'diffuseMapUseUV', 'baseColorMapUseUV')).outputs[0], c, 1)
        if e.get('colorPaletteMap'):
            p = N('ShaderNodeSeparateColor'); L(tex(e['colorPaletteMap'], 1, uv(e, 'colorPaletteMapUseUV')).outputs[0], p.inputs[0]); w = PEINT[0]; w = mix('MIX', w, PEINT[1], p.outputs[1]); w = mix('MIX', w, PEINT[2], p.outputs[2]); c = mix('MULTIPLY', c, w, 1) if hasattr(c, 'is_output') else w; R_, M_, C_ = .38, val(.45, 0., p.outputs[1]), 1.; M_ = val(M_, 0., p.outputs[2])
        elif e.get('baseColorMap') and 'cherrier' in e['baseColorMap']: R_, M_, C_ = .35, 0., 1.
        if n == 0 and not e.get('opacityMap') and e.get('metallicMap'): R_, M_ = tex(e['roughnessMap'], 1, 'u').outputs[0], tex(e['metallicMap'], 1, 'u').outputs[0]
        f = tex(e['opacityMap'], 1, uv(e, 'opacityMapUseUV')).outputs[0] if e.get('opacityMap') else 1.
        if n == 0: col, rg, me_, co = c, R_, M_, C_
        else: col, rg, me_, co = mix('MIX', col, c, f), val(rg, R_, f), val(me_, M_, f), val(co, C_, f)
    ao = q['etages'][0].get('ambientOcclusionMap')
    if ao: col = mix('MULTIPLY', col, tex(ao, 1, 'u').outputs[0], .8)
    for z, e in ((col, 'Base Color'), (rg, 'Roughness'), (me_, 'Metallic'), (co, 'Coat Weight')):
        if hasattr(z, 'is_output'): L(z, B.inputs[e])
        else: B.inputs[e].default_value = (*z, 1) if isinstance(z, tuple) else z
    B.inputs['Coat Roughness'].default_value = .05; nm = q['etages'][0].get('normalMap')
    if nm:
        n = N('ShaderNodeNormalMap'); n.uv_map = 'u'; se, cc = N('ShaderNodeSeparateColor'), N('ShaderNodeCombineColor'); L(tex(nm, 1, 'u').outputs[0], se.inputs[0]); L(se.outputs[0], cc.inputs[0]); L(se.outputs[1], cc.inputs[1]); cc.inputs[2].default_value = 1; L(cc.outputs[0], n.inputs['Color']); L(n.outputs[0], B.inputs['Normal'])
    return a
def mat(m):
    if m in MM: return MM[m]
    for k_ in (m + '.skin' + SK, m + '.skin_sunstrip' + SK):
        if k_ in Q:
            if m in ('vivace', 'branded_sunstrip'): a = MM[m] = peinture(m, Q[k_]); dos(a); return a
            Q[m] = Q[k_]
    return base_mat(m)
q_ = s[i:j]; a_ = "p = Z[k]; b = k[:-1]"; assert q_.count(a_) == 1      # pare-brise : la face du dedans, collee a celle du dehors, faisait un grain sale
q_ = q_.replace("Z = np.load(T + 'scene_%s.npz' % cfg)", "Z = dict(np.load(T + 'scene_%s.npz' % cfg))").replace('Z.files', 'list(Z)').replace(a_, "de_ = dehors(Z[k]) if 'glass' in m or 'window' in m else slice(None); Z.update({k[:-1] + c: Z[k[:-1] + c].reshape(-1, 3, Z[k[:-1] + c].shape[-1])[de_].reshape(-1, Z[k[:-1] + c].shape[-1]) for c in 'pnuv'}); " + a_)
def dehors(P):
    T_ = P.reshape(-1, 3, 3); g = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); d = (g*(T_.mean(1) - (0, .2, .55))).sum(1) > 0; return d if d.any() else slice(None)
q_ = q_.replace("if pi.startswith('occupant_')", "if n.startswith('licenseplate') or pi.startswith('occupant_')", 1)      # plaque du jeu : vide hors du jeu
exec(compile(q_, 'rendu', 'exec')); voiture(VO)
for o in bpy.data.objects:                                                                # vitres a double paroi : leur ombre l'une sur l'autre faisait un grain sale
    if o.type == 'MESH' and re.search('glass|window', o.data.materials[0].name): o.visible_shadow = False
if VO == 'service':                                                                       # sur chandelles : le sol est sous leurs pieds, pas sous les pneus
    b = min((o.matrix_world @ mathutils.Vector(c))[2] for o in bpy.data.objects if o.type == 'MESH' and 'stand' in o.name for c in o.bound_box); p_ = bpy.data.objects['service']; bpy.context.view_layer.update(); b = min((o.matrix_world @ mathutils.Vector(c))[2] for o in bpy.data.objects if o.type == 'MESH' and 'stand' in o.name for c in o.bound_box); p_.location[2] -= b
bpy.ops.mesh.primitive_plane_add(size=400); a = bpy.data.materials.new('sol'); a.use_nodes = True; B = next(n for n in a.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bpy.context.object.data.materials.append(a)
def lum(p, c, e, x, y, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.shape = 'RECTANGLE'; l.size = x; l.size_y = y; l.color = col; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; sc.collection.objects.link(o)
if FOND == 'jour':
    B.inputs['Base Color'].default_value = (.17, .19, .235, 1); B.inputs['Roughness'].default_value = .85; bg.inputs[0].default_value = (.62, .72, .90, 1); bg.inputs[1].default_value = .42
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; l.angle = .02; l.color = (1, .96, .90); o = bpy.data.objects.new('s', l); o.rotation_euler = mathutils.Vector((.50, .35, -.80)).to_track_quat('-Z', 'Y').to_euler(); o.rotation_euler = mathutils.Vector((-.55, .55 if 'ar' not in A[2].split('=')[1] else -.45, -.72)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); lum((0, 0, 7), (0, 0, 0), 110, 5, 7); [setattr(o_, 'visible_glossy', False) for o_ in bpy.data.objects if o_.type == 'LIGHT' and o_.data.type == 'AREA']      # son reflet grenait le pare-brise
else:                                                                                     # studio du menu du jeu : gris violace sombre, lumiere douce
    B.inputs['Base Color'].default_value = (.055, .054, .075, 1); B.inputs['Roughness'].default_value = .55; bg.inputs[0].default_value = (.20, .20, .27, 1); bg.inputs[1].default_value = .40; nt = w.node_tree; lp, mx, b2 = nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.0165, .0165, .0225, 1); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD').inputs[0]); lum((0, -.3, 4.6), (0, 0, 0), 230, 2.6, 5.5); lum((7, -4, 3), (0, 0, .7), 280, 5, 2); lum((-7, -3, 3), (0, 0, .7), 260, 5, 2); lum((0, -9, 3), (0, 0, .5), 260, 8, 2)
t = s[k:]; t = t.replace("VU = {", "VU = {'avant_s': ((5.0, -6.3, 3.35), (.05, -.12, .60), 47), 'arriere_s': ((5.0, 6.3, 3.35), (.05, .12, .62), 47), 'menu': ((-5.6, -6.6, 1.75), (0, -.05, .66), 63), 'nez': ((1.7, -5.2, 1.35), (.05, -1.5, .62), 52), 'flanc_s': ((10.0, 0, 1.6), (0, 0, .62), 70), 'dessus': ((3.0, -5.2, 5.2), (0, -.1, .5), 48), ", 1)
t = t.replace("'AgX - Medium High Contrast'", "'None'").replace("'AgX'", "'Standard'"); exec(compile(t, 'rendu', 'exec'))
