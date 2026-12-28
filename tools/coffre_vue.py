# Images du coffre pour un choix de roues, vraies textures.   python Outils/blender_file.py -b -P Outils/coffre_vue.py -- sortie.jpg terre|route nb_roues rampe(0/1) vue echantillons
import bpy, sys, os, numpy as np, mathutils
a = sys.argv[sys.argv.index('--') + 1:]; SORTIE, SOL, NB, RAMPE, VUE, ECH = a[0], a[1], int(a[2]), int(a[3]), a[4], a[5]; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); s = open(I + '/outil_vues.py', encoding='utf8').read()
sys.argv = [sys.argv[0], '--', ECH]                                                       # meme decor que outil_vues.py
s = s.replace("obj('outils', D['p'], D['n'], mat('outils', 'textures_outil', 'tools'), D['u'])", "_g = ~np.isin(D['k'], [i for i, n in enumerate(D['nom']) if str(n) in ('cric', 'sangles_roue')]); MO = mat('outils', 'textures_outil', 'tools'); obj('outils', D['p'][_g], D['n'][_g], MO, D['u'][_g])").replace("if k.endswith('|p') and ('tire' in k or 'wheel' in k): obj(", "if False: obj(")
exec(compile(s, 'outil_vues', 'exec')); import coffre_options as K
def cuit(n): q = K.outils(n); obj(n, *[np.concatenate([x[j] for x in q]) for j in (1, 2)], MO, np.concatenate([x[3] for x in q]))
C = np.load('D:/rallye2_coffre/coffre.npz')
LA = mat('lamps', 'textures_rampe', 'lamps'); RM = {'lamps': LA, 'lamps_carbon': LA, 'lamp_optic_off': LA, 'tools': MO}
def pose(n, d=(0, 0, 0)):
    for k in C.files:
        if k.endswith('|p') and k.split('|')[0] == K.PRE + n:
            m = k.split('|')[2].replace(K.PRE, '')
            if m in RM: obj(n + m, C[k] + np.array(d, np.float32), C[k[:-1] + 'n'], RM[m], C[k[:-1] + 'u'])
if NB < 2: cuit('cric')
else: pose('tool_jack_forward')
if NB == 1: cuit('sangles_roue')
if NB == 2: pose('spare_straps_high')
# vraies jantes et vrais pneus de la voiture, avec leurs textures, face visible vers le haut
def roue_tex(n, pre, noms):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    for e, f in zip(('Base Color', 'Roughness', 'Normal'), noms):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(pre + f)); t.image.colorspace_settings.name = 'sRGB' if e == 'Base Color' else 'Non-Color'; o_ = t.outputs[0]
        if e == 'Normal': q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(o_, q.inputs['Color']); o_ = q.outputs[0]
        nt.links.new(o_, b.inputs[e])
    return m
AS = SOL != 'terre'; J_ = np.load(I + '/../3D/jante_%s.npz' % ('asphalte' if AS else 'terre')); Q_ = np.load('D:/rallye2_jantes/pneu18.npz' if AS else 'D:/rallye2_ext/pneu/pneu.npz')
jante = roue_tex('jante', I + '/../3D/textures_jantes/cherrier_rally2_wheel_%s_' % ('tarmac' if AS else 'gravel'), ('b.color.png', 'r.data.png', 'nm.normal.png')); pneu = roue_tex('pneu', 'D:/rallye2_jantes/tarmac_' if AS else 'D:/rallye2_ext/pneu/tire_01j_', ('b_color.png', 'r_data.png', 'nm_normal.png'))
haut = lambda a_: np.stack([-np.asarray(a_).reshape(-1, 3)[:, 2], np.asarray(a_).reshape(-1, 3)[:, 1], np.asarray(a_).reshape(-1, 3)[:, 0]], 1)      # rot y = -90
for i in range(NB):
    d = np.array((0, K.CY + K.DY*i, K.ZR['asphalt' if AS else 'gravel'] + K.DZ*i)); [obj('r%d%s' % (i, n), haut(q['p']) + d, haut(q['n']), m, q['u']) for n, q, m in (('jante', J_, jante), ('pneu', Q_, pneu))]
if RAMPE: pose('light_pod_stowed', (0, *K.POSE[NB])); pose('light_pod_ties_%d' % NB)
V = {'ouvert': ((.05, 2.45, 1.50), (0, 1.25, .72), 30, 1500, 1000), 'pres': ((.62, 2.30, 1.35), (0, 1.45, .86), 42, 1400, 950), 'attache': ((-.10, 2.05, 1.30), (.42, 1.45, .84), 45, 1400, 950), 'arceau': ((.05, 2.10, 1.25), (.40, 1.05, .97), 50, 1200, 950), 'profil': ((1.9, 1.55, 1.02), (0, 1.42, .86), 50, 1400, 950)}
p, t, mm, rx, ry = V[VUE]; cm.location = p; cm.rotation_euler = (V3(t) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; c.clip_start = .3 if VUE != 'profil' else .95; sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = SORTIE; bpy.ops.render.render(write_still=True)
