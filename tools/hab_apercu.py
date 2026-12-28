# blender -b -P Outils/hab_apercu.py -- detail|leger|final echantillons vue...  (0 echantillon = capture instantanee : a preferer, le PC chauffe)     vues « seul_* » : sans la voiture ; piece:nom pour n'en montrer qu'une
import bpy, sys, os, numpy as np, mathutils
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import hab_modele as B; from hab_liste import OTE, DASH
a = sys.argv[sys.argv.index('--') + 1:]; MODE, ECH = a[0], int(a[1]); SEUL = [x[6:] for x in a[2:] if x.startswith('piece:')]; VUES = [x for x in a[2:] if ':' not in x]; TMP = 'D:/rallye2_hab/'; TX = os.path.join(ICI, '..', '3D', 'textures_hab')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MM = {}
def mat(m):
    if m in MM: return MM[m]
    w = bpy.data.materials.new(m); w.use_nodes = True; nt = w.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); S = lambda k, v: setattr(b.inputs[k], 'default_value', v)
    if m.startswith('FINAL'):
        z = m[6:]; de = z.split('_')[1] if '_' in z else None; L_ = nt.links.new
        def tex(f, nc, uv='u', ech=1.):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TX, 'cherrier_rally2_%s.png' % f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; g = nt.nodes.new('ShaderNodeUVMap'); g.uv_map = uv; s = nt.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = ech; L_(g.outputs[0], s.inputs[0]); L_(s.outputs[0], t.inputs[0]); return t.outputs[0]
        def ma(op, *e):
            n = nt.nodes.new('ShaderNodeVectorMath'); n.operation = op
            for i, v in enumerate(e):
                if isinstance(v, tuple): n.inputs[i].default_value = v
                else: L_(v, n.inputs[i])
            return n.outputs[0]
        co, no = tex('cockpit_b.color', 0), tex('cockpit_nm.normal', 1)
        if de:
            mm, kc, kn = B.DETAILS[de]; co = ma('MAXIMUM', ma('MULTIPLY_ADD', tex('detail_%s_b.data' % de, 1, 'v', 1000/mm), (2*kc,)*3, ma('SUBTRACT', co, (kc,)*3)), (0, 0, 0)); no = ma('MULTIPLY_ADD', tex('detail_%s_nm.normal' % de, 1, 'v', 1000/mm), (kn, kn, 0), ma('SUBTRACT', no, (.5*kn, .5*kn, 0)))
        L_(ma('MULTIPLY', co, ma('MULTIPLY_ADD', tex('cockpit_ao.data', 1), (.5,)*3, (.5,)*3)), b.inputs['Base Color']); L_(tex('cockpit_r.data', 1), b.inputs['Roughness']); L_(tex('cockpit_m.data', 1), b.inputs['Metallic']); n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'u'; L_(no, n.inputs['Color']); L_(n.outputs[0], b.inputs['Normal'])
    elif m.startswith('DASH_') and m != 'DASH_ecran':
        for f, e, nc in (('b.color', 'Base Color', 0), ('r.data', 'Roughness', 1), ('nm.normal', 'Normal', 1)):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ICI, '..', '3D', 'textures_dash', 'cherrier_rally2_%s_%s.png' % (m[5:], f))); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; o = t.outputs[0]
            if e == 'Normal': n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o, n.inputs['Color']); o = n.outputs[0]
            nt.links.new(o, b.inputs[e])
    elif m == 'COQUE':
        for f, e, nc in (('b.color', 'Base Color', 0), ('r.data', 'Roughness', 1), ('nm.normal', 'Normal', 1)):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ICI, '..', '3D', 'textures_coque', 'cherrier_rally2_shell_%s.png' % f)); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; o = t.outputs[0]
            if e == 'Normal': n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o, n.inputs['Color']); o = n.outputs[0]
            nt.links.new(o, b.inputs[e])
    elif m in B.MAT: c, me, r, _ = B.MAT[m]; S('Base Color', (*c, 1)); S('Metallic', me); S('Roughness', r)
    elif m == 'vivace': S('Base Color', (.55, .56, .57, 1)); S('Roughness', .3)
    elif m == 'wheel_27a': S('Base Color', (.7, .7, .7, 1)); S('Roughness', .35)
    elif m == 'vivace_int_stripped' or m == 'rollcage': S('Base Color', (.33, .34, .36, 1)); S('Metallic', .35); S('Roughness', .42)
    else: S('Base Color', (.03, .03, .032, 1)); S('Roughness', .6)
    MM[m] = w; return w
def obj(n, P, N, m, U=None, W=None):
    me = bpy.data.meshes.new(n); P = np.asarray(P).reshape(-1, 3); t = len(P)//3; me.from_pydata(P.tolist(), [], np.arange(3*t).reshape(-1, 3).tolist())
    if U is not None: uv = me.uv_layers.new(name='u'); uv.data.foreach_set('uv', U.astype(np.float32).ravel())
    if W is not None: uv = me.uv_layers.new(name='v'); uv.data.foreach_set('uv', W.astype(np.float32).ravel())
    if N is not None: me.normals_split_custom_set(np.asarray(N).reshape(-1, 3).tolist())
    me.materials.append(mat(m)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
if not all('seul' in v for v in VUES) or 'seul_coffre' in VUES:
    V = dict(np.load(TMP + 'roue.npz')); V.update({} if 'seul_coffre' in VUES else np.load(TMP + 'scene.npz')); V = type('T', (), {'files': list(V), '__getitem__': lambda t, k: V_[k]})() if False else V
    for k in V:
        if k.endswith('|p'):
            _, n, m, _, _ = k.split('|')
            if n.startswith(OTE + DASH + ('vivace_driveshaft', 'vivace_rollcage')) or 'glass' in m or 'invisible' in m or 'character' in n: continue
            if m == 'vivace_int_stripped' and os.path.exists(TMP + 'coque_uv.npz'): cq = np.load(TMP + 'coque_uv.npz'); obj(n, cq[n + '|p'], cq[n + '|n'], 'COQUE', cq[n + '|u']); continue
            obj(n, V[k], V[k[:-1] + 'n'], m)
if not all('seul' in v for v in VUES):                                                   # arceau et planche de bord des autres sessions, pour situer
    import arceau_modele as AM; B.MAT['arceau_peint'] = AM.MAT['peinture']; Z = np.load(os.path.join(ICI, '..', '3D', 'dash_final.npz'))
    for p in AM.tout():
        for q in p.L: obj('arceau', q.t[0], q.t[1], 'arceau_peint' if q.mats[0] == 'peinture' else 'mousse' if q.mats[0] == 'mousse' else 'noir')
    for k in Z.files:
        if k.endswith('|p'): obj(k, Z[k], Z[k[:-1] + 'n'], 'DASH_' + k.split('|')[2], Z[k[:-1] + 'u'])
if MODE == 'final':
    F = np.load(os.path.join(ICI, '..', '3D', 'hab_final.npz'))
    for k in F.files:
        if k.endswith('|p') and (not SEUL or k.split('|')[1] in SEUL): obj(k, F[k], F[k[:-1] + 'n'], 'FINAL_' + k.split('|')[2], F[k[:-1] + 'u'], F[k[:-1] + 'v'])
else:
    for p in B.tout(SEUL or None):
        for q in p.L:
            if MODE == 'leger': obj(p.nom, q.t[0], q.t[1], q.mats[0]); continue
            G = {}
            for m, V, F in q.H: G.setdefault(m, []).append((V, F))
            for m, L in G.items():
                o = np.cumsum([0] + [len(v) for v, _ in L]); me = bpy.data.meshes.new(p.nom); me.from_pydata(np.concatenate([v for v, _ in L]).tolist(), [], np.concatenate([f + k for (_, f), k in zip(L, o)]).tolist()); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); me.materials.append(mat(m)); sc.collection.objects.link(bpy.data.objects.new(p.nom, me))
if any(v in ('profil', 'pare_brise', 'seul_siege_f', 'seul_siege_cote', 'seul_casques') for v in VUES):                                    # deux equipiers casques, pour juger la place et la hauteur
    import hab_casque as HK, hab_sieges as HS; B.MAT.update({'casque_blanc': ((.62, .62, .62), 0, .22, None), 'combinaison': ((.035, .06, .13), 0, .85, None)})
    for ox in (HS.OX, -HS.OXD):
        for n_, P_, F_, m_ in HK.equipage(ox)[:3]: me = bpy.data.meshes.new(n_); me.from_pydata(P_.tolist(), [], F_.tolist()); me.shade_smooth(); me.materials.append(mat(m_)); sc.collection.objects.link(bpy.data.objects.new(n_, me))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.82, .86, .9, 1); bg.inputs[1].default_value = 1.1 if 'seul' in VUES[0] else 1.6
def lum(p, c, e, s, sy=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (mathutils.Vector(c) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); o.visible_camera = False
if 'seul' in VUES[0]:
    c0 = {'seul_sieges': (0, .1, .7), 'seul_coffre': (0, 1.4, .7)}.get(VUES[0], (.37, -.4, .85)); lum((c0[0] - 1.2, c0[1] + 1.5, c0[2] + 1.6), c0, 60, 1.); lum((c0[0] + 1.6, c0[1] + .6, c0[2] + .9), c0, 30, .8); lum((c0[0], c0[1] - 1.5, c0[2] + 1.4), c0, 35, .8)
else: lum((0, -.15, 1.30), (0, -.3, .4), 9, .9, .4); lum((0, .75, 1.32), (0, .8, .4), 7, .8, .5); lum((1.6, -.1, 1.5), (0, -.2, .7), 40, .8); lum((-1.6, .1, 1.5), (0, -.2, .7), 40, .8); lum((0, 3.0, 1.9), (0, 1.2, .7), 45, .8)
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .02
sc.render.engine = 'CYCLES'; sc.cycles.samples = ECH; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .6; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5
V = {'arriere': ((.10, -.30, 1.20), (-.42, .85, .70), 20, 1500, 1000), 'arriere_d': ((-.05, .52, 1.10), (-.72, .62, .72), 24, 1500, 1000), 'oeil_bas': ((.368, .058, 1.104), (.30, -.62, .30), 17, 1500, 1000), 'oeil_co': ((-.346, .057, 1.063), (-.30, -.80, .93), 17, 1500, 1000), 'oeil_centre': ((.368, .058, 1.104), (-.15, -.40, .40), 17, 1500, 1000), 'pilote': ((.368, .11, 1.11), (.28, -.8, .80), 19, 1500, 960), 'copilote': ((-.36, .16, 1.10), (.12, -.55, .62), 18, 1500, 960), 'passager': ((-.95, -.25, 1.12), (.25, .05, .68), 26, 1500, 960), 'volant': ((.30, -.02, 1.00), (.368, -.40, .87), 32, 1300, 1000), 'leviers': ((.42, .10, 1.02), (0, -.33, .66), 34, 1200, 1000),
     'pieds_co': ((-.30, .02, .98), (-.40, -.75, .42), 28, 1300, 950), 'coffre': ((0, 2.08, 1.16), (0, 1.15, .66), 22, 1500, 960), 'coffre_g': ((-.25, 2.15, 1.22), (.33, 1.05, .62), 32, 1400, 950), 'coffre_d': ((.25, 2.15, 1.22), (-.33, 1.05, .62), 32, 1400, 950), 'porte_g': ((-.10, .02, 1.05), (.75, -.25, .66), 24, 1300, 900), 'arriere': ((0, 1.10, 1.22), (0, -.2, .75), 20, 1500, 960),
     'seul_volant': ((.18, .22, 1.10), (.368, -.42, .86), 50, 1300, 1000), 'seul_volant_f': (tuple(A_ for A_ in (.368, .19, 1.085)), (.368, -.43, .858), 50, 1100, 1100), 'seul_volant_p': ((.34, -.13, .97), (.368, -.40, .872), 50, 1300, 1000), 'seul_volant_ar': ((.75, -.95, 1.05), (.368, -.50, .82), 50, 1200, 900), 'seul_leviers': ((.55, .25, .95), (0, -.32, .70), 50, 1000, 1200),
     'seul_porte_g': ((-.25, -.27, .74), (.74, -.27, .655), 40, 1500, 1050), 'seul_porte_d': ((.25, -.27, .74), (-.74, -.27, .655), 40, 1500, 1050), 'seul_filet': ((-.40, -.22, .72), (-.72, -.37, .52), 38, 1300, 1000), 'seul_pedales': ((.42, -.20, .66), (.368, -.68, .42), 45, 1300, 1050), 'seul_assise': ((.05, -.80, 1.0), (.37, -.05, .62), 50, 1300, 950),
     'pieds': ((.40, -.05, .98), (.365, -.68, .40), 30, 1400, 1000), 'porte_d': ((.02, -.05, 1.02), (-.72, -.33, .56), 26, 1500, 1000),
     'seul_sieges': ((-.95, -1.55, 1.30), (0, .10, .78), 42, 1400, 1100), 'seul_siege_f': ((0, -2.2, .98), (0, .1, .86), 50, 1500, 1000), 'seul_siege_cote': ((-2.4, .0, .84), (0, .06, .84), 50, 1500, 1000), 'oeil_pilote': ((.368, .058, 1.134), (.30, -1.2, 1.03), 20, 1500, 900), 'profil': ((-7.0, .05, 1.13), (0, .05, 1.06), 95, 1600, 900), 'pare_brise': ((0, -3.6, 1.42), (0, .1, 1.02), 70, 1600, 900), 'seul_casques': ((-1.05, -1.65, 1.45), (0, .08, .82), 45, 1400, 1050), 'seul_siege_ar': ((.9, 1.9, 1.25), (0, .3, .78), 42, 1400, 1100), 'seul_siege_p': ((.10, -.75, 1.15), (.40, .20, .85), 40, 1100, 1300), 'seul_coffre': ((.9, 2.7, 1.55), (0, 1.35, .68), 45, 1400, 1000), 'coffre_h': ((.0, 1.30, 1.22), (0, .74, .45), 20, 1500, 1000), 'seul_tout': ((-1.5, -1.6, 1.9), (0, .2, .7), 32, 1500, 1000)}
if not ECH:                                                                             # 0 echantillon = simple capture d'ecran (une seconde, ne chauffe pas)
    sc.render.engine = 'BLENDER_WORKBENCH'; h = sc.display.shading; h.light = 'STUDIO'; h.color_type = 'TEXTURE'; h.show_cavity = True; h.show_shadows = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = .9
for v in VUES: p, t, mm, rx, ry = V[v]; co.location = p; co.rotation_euler = (mathutils.Vector(t) - mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = TMP + '%s_%s.jpg' % (MODE, v); bpy.ops.render.render(write_still=True)
