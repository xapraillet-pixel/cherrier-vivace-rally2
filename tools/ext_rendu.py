# Exterieur avec les VRAIES textures et la livree (UV0 et UV1 de l'export).   python Outils/blender_file.py -b -P Outils/ext_rendu.py -- <planche livree> <echantillons> <largeur> sortie=vue ...
import sys, os, re
I = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; S = open(I + '/livree_rendu.py', encoding='utf8').read(); sys.argv = ['x', '--', a[0], '.', 'x', a[1], a[2], os.environ.get('SCENE', 'scene_ext.npz')]; M_ = os.path.abspath(I + '/../3D/montage_ext').replace('\\', '/') + '/cherrier_rally2_'; H_ = os.path.abspath(I + '/../3D').replace('\\', '/')
p1, p2 = S.split('sol = 9\n', 1)
for u_, v_ in (("L(tex(T + 'tex/vivace_main_m.data.png', 1).outputs[0], z.inputs[0])", "k_ = tex(M_ + 'works_trim_o.data.png', 1).outputs[0]; L(k_, z.inputs[0]); g_ = nt.nodes.new('ShaderNodeMath'); g_.operation = 'SUBTRACT'; g_.use_clamp = True; L(tex(T + 'tex/vivace_main_m.data.png', 1).outputs[0], g_.inputs[0]); L(k_, g_.inputs[1]); L(g_.outputs[0], b.inputs['Metallic'])"),
               ("L(r.outputs[0], b.inputs['Roughness'])", "h_ = nt.nodes.new('ShaderNodeMix'); L(k_, h_.inputs[0]); L(r.outputs[0], h_.inputs[2]); h_.inputs[3].default_value = .38; L(h_.outputs[0], b.inputs['Roughness'])")): assert p1.count(u_) == 1, u_; p1 = p1.replace(u_, v_)      # vrai metal de la planche du jeu, et notre couche noire sur les baguettes
exec(p1)
def pbr(nom, b=None, nm=None, r=None, m=None, ao=None, o=None, cc=0, detail=None, rf=.5, col=(.02,)*3):
    a_ = bpy.data.materials.new(nom); a_.use_nodes = True; nt = a_.node_tree; B = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    def tex(f, nc, uv='u', ech=None):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = uv; s = u.outputs[0]
        if ech: q = nt.nodes.new('ShaderNodeVectorMath'); q.operation = 'SCALE'; q.inputs['Scale'].default_value = ech; L(s, q.inputs[0]); s = q.outputs[0]
        L(s, t.inputs[0]); return t.outputs[0]
    B.inputs['Base Color'].default_value = (*col, 1); B.inputs['Roughness'].default_value = rf; B.inputs['Coat Weight'].default_value = cc; B.inputs['Coat Roughness'].default_value = .08
    if b:
        c = tex(b, 0)
        if detail: d = tex(detail[0], 1, 'v', detail[2]); k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'LINEAR_LIGHT'; k.inputs[0].default_value = .024; L(c, k.inputs[6]); L(d, k.inputs[7]); c = k.outputs[2]
        if ao: k = nt.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = .6; L(c, k.inputs[6]); L(tex(ao, 1), k.inputs[7]); c = k.outputs[2]
        L(c, B.inputs['Base Color'])
    if r: L(tex(r, 1), B.inputs['Roughness'])
    if m: L(tex(m, 1), B.inputs['Metallic'])
    if o: L(tex(o, 1), B.inputs['Alpha'])
    if nm or detail: n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'v' if detail else 'u'; n.inputs['Strength'].default_value = .8 if detail else 1; L(tex(detail[1], 1, 'v', detail[2]) if detail else tex(nm, 1), n.inputs['Color']); L(n.outputs[0], B.inputs['Normal'])
    return a_
t = {k: M_ + 'trim_' + v + '.png' for k, v in dict(b='b.color', nm='nm.normal', r='r.data', m='m.data', ao='ao.data').items()}; D_ = (H_ + '/textures_hab/cherrier_rally2_detail_carbon_b.data.png', H_ + '/textures_hab/cherrier_rally2_detail_carbon_nm.normal.png', 31.25); P_ = 'cherrier_rally2_'
MM[P_ + 'trim'] = pbr('trim', **t); MM[P_ + 'trim_carbon'] = pbr('ca', cc=.6, detail=D_, **t); MM[P_ + 'window'] = pbr('wi', **{k: M_ + 'window_' + v + '.png' for k, v in dict(b='b.color', nm='nm.normal', r='r.data', o='o.data').items()}); MM[P_ + 'mesh'] = pbr('me', M_ + 'mesh_b.color.png', o=M_ + 'mesh_o.data.png', rf=.45); MM[P_ + 'trim_carbon_aileron'] = pbr('ai', *[H_ + '/textures_ext/cherrier_rally2_exterior_' + q for q in ('b.color.png', 'nm.normal.png', 'r.data.png')], cc=.6, detail=D_); MM[P_ + 'aileron_peint'] = pbr('ap', rf=.35, cc=1, col=(.008, .008, .009))
q_ = lambda d, n, **k: {**{x: H_ + '/%s/cherrier_rally2_%s_%s.png' % (d, n, y) for x, y in dict(b='b.color', nm='nm.normal', r='r.data').items()}, **k}      # pieces de montage_rampe et calandres (ext_reuni.py)
lp = q_('montage_rampe', 'lamps', m=H_ + '/montage_rampe/cherrier_rally2_lamps_m.data.png', ao=H_ + '/montage_rampe/cherrier_rally2_lamps_ao.data.png'); [MM.__setitem__(P_ + n, pbr(n, **lp)) for n in ('lamps', 'lamp_optic', 'corner_optic')]; MM[P_ + 'lamps_carbon'] = pbr('lc', cc=.6, detail=D_[:2] + (25.,), **lp); MM[P_ + 'brake_hose'] = pbr('ho', **q_('montage_rampe', 'brake_hose')); MM[P_ + 'grille_upper'] = pbr('mesh_gu', **q_('montage_calandre_haut', 'grille_upper', o=H_ + '/montage_calandre_haut/cherrier_rally2_grille_upper_o.data.png')); MM[P_ + 'grille_lower'] = pbr('mesh_gl', **q_('montage_calandre', 'grille_mesh', o=H_ + '/montage_calandre/cherrier_rally2_grille_mesh_a.data.png'))
gl = MM[P_ + 'lamp_glass'] = pbr('glass_lamp', rf=.05, col=(.03, .03, .035)); next(n for n in gl.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .1
mi = pbr('mi', rf=.02, col=(.85,)*3); next(n for n in mi.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Metallic'].default_value = 1; MM['mirror_CE'] = MM['mirror_CX'] = mi
p2 = p2.replace("sol = 0 if sol > 5 else sol", "sol = -.045"); i = p2.index('c = bpy.data.cameras.new'); exec('sol = 9\n' + p2[:i]); import numpy as np
def objet(P, N, U, m):
    P = np.asarray(P, float).reshape(-1, 3); me = bpy.data.meshes.new('r'); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist()); [me.uv_layers.new(name=c).data.foreach_set('uv', np.asarray(U, np.float32).ravel()) for c in 'uv']; me.normals_split_custom_set(np.asarray(N, float).reshape(-1, 3).tolist()); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('r', me))
J, W, F = np.load(H_ + '/ext_jante.npz'), np.load('D:/rallye2_ext/pneu/pneu.npz'), np.load('D:/rallye2_ext/frein.npz'); MJ = pbr('ja', *[H_ + '/textures_jante/cherrier_rally2_wheel_' + q for q in ('b.color.png', 'nm.normal.png', 'r.data.png')]); MP = pbr('pn', *['D:/rallye2_ext/pneu/tire_01j_' + q for q in ('b_color.png', 'nm_normal.png', 'r_data.png')]); MR, MG = pbr('ro', rf=.35, col=(.45, .015, .012)), pbr('gr', rf=.4, col=(.25,)*3)
for y, zr in ((-1.342, .281), (1.338, .276)):
    for s in (1, -1):
        q = np.array((s, s, 1.)); o = np.array((s*.8595, y, zr)); objet(J['p'].reshape(-1, 3)*q + o, J['n'].reshape(-1, 3)*q, J['u'], MJ); objet(W['p'].reshape(-1, 3)*q + o, W['n'].reshape(-1, 3)*q, W['u'], MP)
        for k in F.files:
            if k.endswith('|p'): f = F[k].reshape(-1, 3); objet(f*q + (0, y, zr), F[k[:-1] + 'n'].reshape(-1, 3)*q, np.zeros((len(f), 2)), MR if 'caliper' in k else MG)
for m_ in bpy.data.materials:                                                             # comme le jeu : le dos des faces ne s'affiche pas
    if not m_.use_nodes or any(k in m_.name for k in ('glass', 'window', 'mesh', 'light', 'crew')) or not any(ob.name.startswith(('cherrier_rally2', 'vivace')) or m_.name.startswith(('cherrier_rally2', 'vivace')) for ob in bpy.data.objects if ob.type == 'MESH' and m_.name in ob.data.materials): continue
    nt = m_.node_tree; s_ = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if s_ is None or not s_.inputs[0].links: continue
    x_ = nt.nodes.new('ShaderNodeMixShader'); g_ = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); de = s_.inputs[0].links[0].from_socket; nt.links.new(g_.outputs['Backfacing'], x_.inputs[0]); nt.links.new(de, x_.inputs[1]); nt.links.new(tr.outputs[0], x_.inputs[2]); nt.links.new(x_.outputs[0], s_.inputs[0])
exec('V = ' + re.search(r"^V = (\{.*\})$", open(I + '/ext_apercu.py', encoding='utf8').read(), re.M).group(1)); V['c_coin'] = ((2.5, 3.5, 1.05), (.86, 1.80, .62), 90); V['c_34'] = ((2.9, 5.4, 1.35), (.25, 1.45, .62), 58); V['c_profil'] = ((6.5, 1.5, .75), (.9, 1.5, .55), 105); V['c_dessous'] = ((2.0, 3.1, .16), (.80, 1.72, .45), 60); V['c_droite'] = ((-2.55, 3.35, 1.25), (-.90, 1.50, .55), 62); V['r_toit'] = ((.10, -1.35, 1.72), (0, -.24, 1.41), 85); V['r_ret'] = ((1.22, 1.02, .74), (.955, 1.75, .58), 40); V['r_coin'] = ((1.75, -3.35, .72), (.74, -1.95, .43), 70); c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.clip_start = .01; sc.camera = o
V['l_trappe'] = ((-2.3, 2.0, 1.35), (-.75, 1.40, 1.02), 120); V['l_droite'] = ((-3.6, 3.9, 1.35), (-.6, 1.0, .75), 60); V['l_porte'] = ((1.75, -3.9, 1.75), (.80, -.6, .75), 60)
if os.environ.get('VERNIS'):                                                               # meme calcul que le jeu : vernis multiplie par clearCoatFactor
    for m_ in bpy.data.materials:
        if not m_.use_nodes: continue
        for l_ in [l_ for l_ in m_.node_tree.links if l_.to_socket.name == 'Coat Weight']: k_ = m_.node_tree.nodes.new('ShaderNodeMath'); k_.operation = 'MULTIPLY'; k_.inputs[1].default_value = float(os.environ['VERNIS']); s_ = l_.from_socket; d_ = l_.to_socket; m_.node_tree.links.new(s_, k_.inputs[0]); m_.node_tree.links.new(k_.outputs[0], d_)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(a[1]); sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 16; sc.render.resolution_x = int(a[2]); sc.render.resolution_y = int(int(a[2])*.7); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
for x in a[3:]: f, v = x.split('='); v = V[v]; o.location = v[0]; o.rotation_euler = (mathutils.Vector(v[1]) - mathutils.Vector(v[0])).to_track_quat('-Z', 'Y').to_euler(); c.lens = v[2]; sc.render.filepath = os.path.abspath(f); bpy.ops.render.render(write_still=True)
