# Capture simple d'une piece, sans rendu (une seconde, ne chauffe pas) : detail | leger.     blender -b -P Outils/hab_capture.py -- detail|leger piece vue...
import bpy, sys, os, numpy as np, mathutils
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B, hab_outils as H; from hab_liste import OTE, DASH
a = sys.argv[sys.argv.index('--') + 1:]; MODE, NOM, VUES = a[0], a[1], a[2:]; TMP = 'D:/rallye2_hab/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MM = {}
def mat(c, me, r):
    k = (c, me, r)
    if k not in MM: w = bpy.data.materials.new('m'); w.diffuse_color = (*[min(1, v*(1.15 if me else 1.25) + .004) for v in c], 1); w.metallic = me*.35; w.roughness = min(1, max(.22, r)); MM[k] = w
    return MM[k]
def obj(P, F, m, N=None):
    me = bpy.data.meshes.new('o'); P = np.asarray(P, float).reshape(-1, 3); me.from_pydata(P.tolist(), [], np.asarray(F).reshape(-1, 3).tolist()); me.materials.append(m); o = bpy.data.objects.new('o', me); sc.collection.objects.link(o)
    if N is None: me.shade_smooth(); me.set_sharp_from_angle(angle=.7)
    else: me.normals_split_custom_set(np.asarray(N).reshape(-1, 3).tolist())
    return o
dans = [v for v in VUES if v.startswith('auto_')]; ob = []
for p in B.tout(None if dans else (NOM,)):
    if p.nom.startswith('porte_AR') and dans: continue                                    # portes arriere ouvertes
    for q in p.L:
        if MODE == 'leger' or p.nom != NOM: o = obj(q.t[0], np.arange(3*len(q.t[0])), mat(*B.MAT[q.mats[0]][:3]), q.t[1]); ob += [o] if p.nom == NOM else []; continue
        for s in getattr(q, 'SG', []): H.signe_forme(q, *s, .0009)
        for m, V, F in q.H: ob.append(obj(V, F, mat(*B.MAT[m][:3])))
if dans:
    import arceau_modele as AM; gris = mat((.42, .43, .45), .3, .45); S = dict(np.load(TMP + 'roue.npz')); S.update(np.load(TMP + 'scene.npz'))
    for k in S:
        if not k.endswith('|p'): continue
        _, n, m, _, _ = k.split('|')
        if n.startswith(OTE + DASH + ('vivace_driveshaft', 'vivace_rollcage', 'vivace_door_R', 'vivace_tailgate', 'vivace_hatch', 'vivace_spoiler', 'vivace_mirror')) or 'glass' in m or 'invisible' in m or 'character' in n: continue
        obj(S[k], np.arange(S[k].size//3), mat((.22, .42, .02), 0, .3) if m == 'vivace' else mat((.05, .05, .055), 0, .7) if 'tire' in n or 'tire' in m else mat((.5, .5, .5), .2, .4) if 'wheel' in m else gris if 'int' in m else mat((.05, .05, .05), 0, .6), S[k[:-1] + 'n'])
    for p in AM.tout():
        for q in p.L: obj(q.t[0], np.arange(3*len(q.t[0])), gris if q.mats[0] == 'peinture' else mat((.03, .03, .03), 0, .7), q.t[1])
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .01; sc.render.engine = 'BLENDER_WORKBENCH'; h = sc.display.shading; h.light = 'STUDIO'; h.studio_light = 'studio.sl' if False else h.studio_light; h.color_type = 'MATERIAL'; h.show_specular_highlight = True; h.show_cavity = True; h.cavity_type = 'BOTH'; h.cavity_ridge_factor = .6; h.cavity_valley_factor = 1.2; h.curvature_ridge_factor = .4; h.curvature_valley_factor = .7; h.show_shadows = True; h.shadow_intensity = .25; sc.display.render_aa = '16'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = .35
w = bpy.data.worlds.new('w'); w.color = (.60, .61, .62); sc.world = w; V3 = mathutils.Vector
# vue : (camera, cible, haut, objectif mm, largeur, hauteur)
V = {'cric_photo': ((-.02, 1.35, 1.80), (.020, 1.02, .937), (-1, 0, 0) if False else (1, 0, 0), 66, 700, 1200), 'cric_tete': ((.30, 1.40, 1.22), (.185, 1.05, .93), (0, 0, 1), 50, 1200, 900), 'cric_bride': ((-.12, 1.42, 1.22), (-.090, 1.06, .945), (0, 0, 1), 48, 1200, 900), 'cric_dos': ((.16, 1.62, 1.32), (.05, 1.06, .93), (0, 0, 1), 48, 1200, 800),
     'auto_coffre': ((0, 2.10, 1.30), (0, 1.05, .82), (0, 0, 1), 27, 1500, 960), 'auto_porte': ((1.15, .62, 1.18), (.0, 1.00, .80), (0, 0, 1), 32, 1500, 960), 'auto_porte_d': ((-1.05, .55, 1.10), (.0, 1.02, .78), (0, 0, 1), 30, 1500, 960)}
for v in VUES:
    p, t, u, mm, rx, ry = V[v]; z = (V3(p) - V3(t)).normalized(); x = V3(u).cross(z).normalized(); y = z.cross(x); co.matrix_world = mathutils.Matrix((x, y, z)).transposed().to_4x4(); co.location = p; c.lens = mm; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = TMP + 'capture_%s_%s.png' % (MODE, v); bpy.ops.render.render(write_still=True)
