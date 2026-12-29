# Presentation complete de la Raceware : hall sombre, tubes de lumiere, carres de la livree peints au sol. Tous les angles et les details, 1 920 px.
#   Les deux versions, terre et asphalte, dans la meme scene (le pilote d'essai, 29/12/2026 : cote a cote plutot que 45 images separees). Faire d'abord presentation_scene.py pour les deux.
#   python Outils/blender_file.py -b -P Outils/images_raceware.py -- <echantillons> <largeur> <dossier> [vue ...]      (sans vue : toutes)
# Idees regardees le 29/12/2026 (rien de copie) : Lancia Delta S4 « Unsolicited Liveries » (decor de la couleur de la livree), « Ford Racing Rally Livery Concept » (sol mouille, vues du dessus), sur Behance.
import os, sys, math; I = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('LIV', 'raceware'); s0 = open(I + '/images_simples.py', encoding='utf8').read(); s0 = s0[:s0.index("bpy.ops.mesh.primitive_plane_add(size=400)")]
assert s0.count("voiture(VO)") == 1; s0 = s0.replace("voiture(VO)", "voiture('gravel'); voiture('asphalt')"); os.environ['VOIT'] = 'deux'; exec(compile(s0, 'simples', 'exec')); V3 = mathutils.Vector; import numpy as np
# ---- sol : LE damier de la livree (decos_dessin.py, raceware : memes carres penches, memes lignes qui sautent, memes quatre jaunes), agrandi cinq fois ; il s'efface sous la voiture, sinon le jaune la noie et la teinte
m_ = 32.; n = 4096; CA, S_RW = .23, .518; TONS = (1, .80, .41, .095); had = lambda a, b, g: (lambda v: v - np.floor(v))(np.sin(a*127.1 + b*311.7 + g*74.7)*43758.5453)
def champ_sol(u, v, a, b): e = np.hypot(v/a, (u - .1)/b); return 1.25 - abs(v*.80 + u*.60 - .3)/1.9 - 2.2*np.clip(1.22 - e, 0, 1)/.45*.5 - np.clip(np.hypot(u, v) - 6.5, 0, 9)*.22
def image_sol(a, b):
    C = np.zeros((n, n, 4), np.float32); C[..., 3] = 1
    for du in (.25, .75):
        for dv in (.25, .75):
            v = (np.arange(n) + dv)*m_/n - m_/2; u = ((np.arange(n) + du)*m_/n - m_/2)[:, None]; v = np.broadcast_to(v, (n, n)); j_ = np.floor(v/CA); i_ = np.floor((u - S_RW*v)/CA); vc = (j_ + .5)*CA; uc = (i_ + .5)*CA + S_RW*vc; g = np.floor(j_/2); saut = np.where(had(g, 0, 3) < .45, (had(g, 1, 5) - .5)*.42*5, 0); lg = 1 + np.floor(had(j_, 2, 7)*3.2); k = champ_sol(uc + saut, vc, a, b)
            e = k - .5*((3*i_ + 5*j_) % 8 + .5)/8 - .5*had(np.floor(i_/lg), j_, 11); r = np.where(e > .30, 0, np.where(e > .15, 1, np.where(e > .02, 2, np.where(e > -.07, 3, 4)))); r = np.where((r == 0) & (had(np.floor(i_/lg), j_, 23) < .22*np.clip((2.6 - k)/1.4, 0, 1)), 1, r)
            C[..., :3] += np.array([[.60*q, .68*q, .006*q] for q in TONS] + [[.021, .022, .025]], np.float32)[r]/4
    img = bpy.data.images.new('sol', C.shape[1], C.shape[0], float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.pixels.foreach_set(C.ravel()); return img
SOL = {q: image_sol(*w_) for q, w_ in (('seule', (1.35, 2.6)), ('deux', (2.9, 2.9)), ('file', (1.35, 5.2)))}
def matiere(nom, col, r, coat=0): a = bpy.data.materials.new(nom); a.use_nodes = True; B = next(x for x in a.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); B.inputs['Base Color'].default_value = (*col, 1); B.inputs['Roughness'].default_value = r; B.inputs['Coat Weight'].default_value = coat; B.inputs['Coat Roughness'].default_value = .12; return a, B
bpy.ops.mesh.primitive_plane_add(size=m_); a, B = matiere('sol', (.02, .02, .02), .42, .35); nt = a.node_tree; t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = SOL['seule']; nt.links.new(t_.outputs[0], B.inputs['Base Color']); bpy.context.object.data.materials.append(a)
tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 8; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = .35, .65, .30, .50; nt.links.new(tc.outputs['Object'], nz.inputs[0]); nt.links.new(nz.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], B.inputs['Roughness'])
# ---- murs et tubes
mur, _ = matiere('mur', (.030, .031, .036), .6); bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=17.5, depth=9, location=(0, 0, 4.5), end_fill_type='NOTHING'); bpy.context.object.data.materials.append(mur)
def lueur(nom, f, col=(1, 1, 1)): a = bpy.data.materials.new(nom); a.use_nodes = True; nt = a.node_tree; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = f; nt.links.new(e.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0]); return a
bl, ja = lueur('tube', 9, (.93, .97, 1)), lueur('tube_jaune', 5, (.86, 1, .02))
for i in range(28):
    u = 2*math.pi*(i + .5)/28
    for du, w_, m__, h in ((0, .10, ja if i % 4 == 1 else bl, 4.2),):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(17.0*math.cos(u + du), 17.0*math.sin(u + du), .6 + h/2), rotation=(0, 0, u + du)); o = bpy.context.object; o.scale = (.05, w_, h); o.data.materials.append(m__)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .65, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .10
def lum(p, c, e, x, y, col=(1, 1, 1), refl=True):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.shape = 'RECTANGLE'; l.size = x; l.size_y = y; l.color = col; o = bpy.data.objects.new('l', l); o.location = p; o.rotation_euler = (V3(c) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = refl; sc.collection.objects.link(o)
for x in (-1.5, 1.5): lum((x, 0, 5.2), (x*.3, 0, 0), 190, .9, 6.5); RA = [o_ for o_ in bpy.data.objects if o_.type == 'LIGHT']
for x in (-3.3, 3.3): lum((x, 0, 5.2), (x*.6, 0, 0), 190, .9, 6.5)
RB = [o_ for o_ in bpy.data.objects if o_.type == 'LIGHT' and o_ not in RA]                                     # deux longues rampes : les lignes de la caisse se lisent dans leur reflet
lum((6.5, -6.5, 3.2), (0, 0, .5), 330, 4, 2.5, (1, .98, .95), False); lum((-6.5, -6.5, 3.2), (0, 0, .5), 290, 4, 2.5, (.94, .97, 1), False); lum((6, 7, 3.4), (0, 0, .6), 310, 4, 2.5, (.95, .98, 1), False); lum((-6, 7, 3.4), (0, 0, .6), 270, 4, 2.5, (1, .98, .95), False); lum((0, .1, 1.27), (0, -.5, .3), 9, .7, .5, refl=False)
# ---- vues : disposition, position, cible, objectif mm, ouverture (0 = tout net). G terre seule, A asphalte seule ; D cote a cote, V et R en pointe, F a la file
DI = {'G': dict(gravel=(0, 0, 0)), 'A': dict(asphalt=(0, 0, 0)), 'D': dict(gravel=(-1.42, 0, 0), asphalt=(1.42, 0, 0)), 'V': dict(gravel=(-1.75, .1, 20), asphalt=(1.75, .1, -20)), 'R': dict(gravel=(1.75, -.1, 20), asphalt=(-1.75, -.1, -20)), 'F': dict(gravel=(0, -2.45, 0), asphalt=(0, 2.45, 0))}
# On presente la voiture en asphalte (le pilote d'essai, 29/12/2026 : plus de courses sur asphalte) ; la terre n'est que sur les images a deux et pour sa roue
VU = {'01_duo': ('D', (6.6, -8.4, 1.35), (.10, -.25, .62), 58, 0), '02_duo_front': ('V', (0, -9.6, 1.25), (0, -.3, .62), 52, 0),
      '03_hero': ('A', (4.3, -6.6, .95), (.05, -.10, .60), 52, 0), '04_front': ('A', (0, -9.0, 1.0), (0, 0, .62), 70, 0), '05_front_right': ('A', (-4.6, -6.4, 1.25), (0, -.1, .62), 52, 0), '06_side_left': ('A', (10.5, .1, .85), (0, .1, .66), 66, 0), '07_side_right': ('A', (-10.5, .1, .85), (0, .1, .66), 66, 0), '08_rear_left': ('A', (4.7, 6.3, 1.25), (0, .15, .64), 52, 0), '09_rear': ('A', (0, 9.0, 1.15), (0, 0, .68), 70, 0), '10_rear_right': ('A', (-4.4, 6.6, 2.2), (0, .1, .62), 52, 0),
      '11_top': ('A', (0, .05, 11.5), (0, .05, 0), 66, 0), '12_high_front': ('A', (3.1, -5.6, 5.1), (.05, -.15, .4), 43, 0), '13_high_rear': ('A', (-2.8, 6.0, 4.9), (0, .15, .4), 43, 0),
      '14_nose': ('A', (1.15, -3.7, .62), (.10, -2.0, .52), 50, 4), '15_headlight': ('A', (1.55, -3.0, .95), (.66, -1.85, .66), 70, 4), '16_hood': ('A', (.55, -3.0, 1.75), (.02, -1.45, .86), 42, 5), '17_roof_scoop': ('A', (1.05, -1.75, 1.95), (.05, -.05, 1.38), 60, 5), '18_front_wheel': ('A', (2.7, -2.15, .50), (.80, -1.32, .40), 60, 4), '19_rear_wheel': ('A', (2.7, 2.15, .52), (.80, 1.36, .37), 55, 4), '20_gravel_wheel': ('G', (2.7, -2.15, .50), (.80, -1.32, .40), 60, 4),
      '21_door': ('A', (3.1, .15, 1.0), (.75, .72, .72), 45, 5), '22_crew': ('A', (2.15, .55, 1.22), (.62, .75, 1.10), 60, 4), '23_wing': ('A', (1.7, 3.3, 1.75), (.15, 1.85, 1.38), 55, 4), '24_tailgate': ('A', (.75, 4.3, 1.05), (.02, 2.0, .70), 52, 4), '25_cockpit': ('A', (-.02, .02, 1.17), (.16, -.85, .70), 17, 0), '26_driver_view': ('A', (.36, .16, 1.13), (.30, -.8, .78), 17, 0)}
SANS_RAMPE, SANS_TUBE = ('11', '12', '13', '16'), ('06', '07', '21', '22'); bpy.context.view_layer.update(); PAR = {q: bpy.data.objects[q] for q in ('gravel', 'asphalt')}; BAS = {q: o_.location[2] for q, o_ in PAR.items()}; LAMPE = next(o_ for o_ in bpy.data.objects if o_.type == 'LIGHT' and o_.data.energy == 9); TU = [o_ for o_ in bpy.data.objects if o_.type == 'MESH' and o_.data.materials and o_.data.materials[0] and o_.data.materials[0].name.startswith('tube')]
TOURNE = {'01': 1.13, '06': 3.88, '07': -4.07}                                          # degres : un tube derriere les vitres passait sur les noms
def dispose(v):
    d = VU[v][0]; t_.image = SOL['seule' if d in 'GA' else 'file' if d == 'F' else 'deux']
    for q, o_ in PAR.items():
        for e_ in o_.children: e_.hide_render = q not in DI[d]
        if q in DI[d]: x_, y_, a_ = DI[d][q]; o_.location = (x_, y_, BAS[q]); o_.rotation_euler[2] = math.radians(a_)
    for o_ in RA + RB: o_.visible_glossy = v[:2] not in SANS_RAMPE
    for o_ in RB: o_.hide_render = d in 'GAF'
    for o_ in TU: o_.hide_render = v[:2] in ('21', '22')                                  # vus a travers les deux vitres, juste derriere les noms
    for o_ in TU: o_.visible_glossy = v[:2] not in SANS_TUBE; g_ = math.radians(TOURNE.get(v[:2], 0)); x_, y_, z_, r_ = o_['pose'] if 'pose' in o_ else (*o_.location, o_.rotation_euler[2]); o_['pose'] = (x_, y_, z_, r_); o_.location = (x_*math.cos(g_) - y_*math.sin(g_), x_*math.sin(g_) + y_*math.cos(g_), z_); o_.rotation_euler[2] = r_ + g_
    LAMPE.hide_render = d not in 'GA'
c = bpy.data.cameras.new('c'); c.clip_start = .02; co = bpy.data.objects.new('c', c)
for a_ in bpy.data.materials:                                                             # ecrans allumes : vraie image de l'affichage de la voiture (page du site, canvas « c »)
    if a_.name.startswith('cherrier_rally2_screen'): print('ecran', a_.name); a_.use_nodes = True; nt = a_.node_tree; nt.nodes.clear(); i_ = nt.nodes.new('ShaderNodeTexImage'); i_.image = bpy.data.images.load(I + '/site_rally2/ecran.png', check_existing=True); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs[1].default_value = 1; nt.links.new(i_.outputs[0], e_.inputs[0]); nt.links.new(e_.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
sc.collection.objects.link(co); sc.camera = co; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(A[0]); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); sc.render.resolution_x = int(A[1]); sc.render.resolution_y = int(int(A[1])*9/16); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; sc.render.use_persistent_data = True
pr = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try: pr.compute_device_type = t; pr.get_devices(); assert any(d.type == t for d in pr.devices); sc.cycles.device = 'GPU'; [setattr(d, 'use', d.type == t) for d in pr.devices]; print('calcul', t); break
    except Exception: pass
os.makedirs(A[2], exist_ok=True)
for v in A[3:] or list(VU):
    dispose(v); _, p, q, mm, f = VU[v]; co.location = p; co.rotation_euler = (0, 0, math.pi/2) if v == '11_top' else (V3(q) - V3(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; c.dof.use_dof = f > 0; c.dof.focus_distance = (V3(q) - V3(p)).length; c.dof.aperture_fstop = f or 8; sc.render.filepath = os.path.abspath(os.path.join(A[2], v + '.jpg')); bpy.ops.render.render(write_still=True)
