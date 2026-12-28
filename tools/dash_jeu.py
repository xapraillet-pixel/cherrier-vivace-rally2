# Planche, ecrans, boutons -> fichiers du jeu, dans Mod/ : modele .dae, matieres, textures, piece vivace_rally2_dash.jbeam.   python Outils/dash_jeu.py
import os, sys, json, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, dash_modele as B, boutons as BO
R = os.path.join(I, '..'); OUT = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); PRE = 'cherrier_rally2_'
MA = {'dash': PRE + 'dash', 'flock': PRE + 'flock', 'ecran': PRE + 'screen'}; NOM = {'planche': 'dashboard', 'ecran_pilote': 'display_driver', 'ecran_central': 'display_centre', 'boitier_boutons': 'control_panel', 'calculateur': 'ecu_box', 'boitier_puissance': 'power_unit', 'faisceaux': 'cabin_loom'}
GR = {'planche': ['vivace_dash'], 'ecran_pilote': ['vivace_dash'], 'ecran_central': ['vivace_dash'], 'boitier_boutons': ['vivace_floor'], 'calculateur': ['vivace_dash'], 'boitier_puissance': ['vivace_floor'], 'faisceaux': ['vivace_dash', 'vivace_floor']}
D = np.load(os.path.join(R, '3D', 'dash_final.npz')); G = {}
for k in [k[:-2] for k in D.files if k.endswith('|p')]: _, p, m = k.split('|'); G.setdefault(p, {}).setdefault(m, []).append([np.asarray(D[k + '|' + c], float).reshape(-1, 3 if c in 'pn' else 2) if k + '|' + c in D.files else None for c in 'pnuv'])
assert set(G) == set(NOM), set(G) ^ set(NOM)
fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel()); g_ = n_ = ''; tot = som = 0
def src(f, sid, a, nm): return '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
for p, ms in G.items():
    f = PRE + NOM[p]; L = []; deux = any(x[3] is not None for l in ms.values() for x in l)
    for m, l in ms.items():
        P, N, U = [np.concatenate([x[i] for x in l]) for i in range(3)]; V2 = np.concatenate([x[3] if x[3] is not None else x[2] for x in l]); L.append((m, np.hstack((P, N, U, V2))))
    X = np.round(np.concatenate([x for _, x in L]), 5) + 0.; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); assert np.isfinite(V).all(); tot += len(X)//3; som += len(V); a = 0; tri = ''; ins = ''
    for m, x in L:
        j = i[a:a + len(x)]; a += len(x); assert m == 'flock' or 0 <= x[:, 6:8].min() and x[:, 6:8].max() <= 1
        tri += '<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/>%s<p>%s</p></triangles>\n' % (MA[m], len(j)//3, f, f, f, '<input semantic="TEXCOORD" source="#%s-uv2" offset="0" set="1"/>' % f if deux else '', ' '.join(map(str, j)))
        ins += '<instance_material symbol="%s-material" target="#%s-material"/>' % (MA[m], MA[m])
    g_ += '<geometry id="%s-mesh" name="%s"><mesh>\n%s%s%s%s<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n%s</mesh></geometry>\n' % (f, f, src(f, 'pos', V[:, :3], 'XYZ'), src(f, 'nor', V[:, 3:6], 'XYZ'), src(f, 'uv', V[:, 6:8], 'ST'), src(f, 'uv2', V[:, 8:], 'ST') if deux else '', f, f, tri)
    n_ += '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common>%s</technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, ins)
    print('%-34s %5d triangles %5d points  %s%s' % (f, len(X)//3, len(V), ', '.join(ms), '  2 UV' if deux else ''))
C = ''.join('<effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.2 0.2 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect>' % m for m in MA.values()); M_ = ''.join('<material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material>' % (m, m, m) for m in MA.values())
open(os.path.join(OUT, 'cherrier_rally2_dash.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-26T00:00:00</created><modified>2026-12-26T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (C, M_, g_, n_))
print('total', tot, 'triangles', som, 'points')
# matieres
T = lambda n, s: '/vehicles/vivace/%s%s_%s.png' % (PRE, n, s); mat = lambda n, st, pid, **k: {'name': n, 'mapTo': n, 'class': 'Material', 'persistentId': pid, 'Stages': [st, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5, **k}
def copie(a, b, demi):                                                                    # cartes de matiere sans dessin fin : 1 024 px, comme les cartes de la voiture du jeu ; couleur et relief restent a 2 048
    if demi:
        from PIL import Image; Image.open(a).resize((1024, 1024), Image.BOX).save(b)
    else: shutil.copyfile(a, b)
for f in sorted(os.listdir(os.path.join(R, '3D', 'textures_dash'))): copie(os.path.join(R, '3D', 'textures_dash', f), os.path.join(OUT, f), f.endswith(('dash_m.data.png',)))
ecr = lambda n: {'baseColorFactor': [.02, .02, .02, 1], 'emissive': True, 'emissiveFactor': [1, 1, 1], 'emissiveIntensityNits': n, 'emissiveMap': '@cherrier_rally2_screen', 'metallicFactor': 0, 'roughnessFactor': .16}
MT = {MA['dash']: mat(MA['dash'], {'baseColorMap': T('dash', 'b.color'), 'normalMap': T('dash', 'nm.normal'), 'roughnessMap': T('dash', 'r.data'), 'metallicMap': T('dash', 'm.data'), 'ambientOcclusionMap': T('dash', 'ao.data'), 'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True}, 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c301'),
      MA['flock']: mat(MA['flock'], {'baseColorMap': T('flock', 'b.color'), 'normalMap': T('flock', 'nm.normal'), 'roughnessMap': T('flock', 'r.data'), 'ambientOcclusionMap': T('dash', 'ao.data'), 'ambientOcclusionMapUseUV': 1, 'metallicFactor': 0, 'roughnessFactor': 1}, 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c302'),
      MA['ecran']: mat(MA['ecran'], ecr(1000), 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c303', castShadows=False), MA['ecran'] + '_dim': mat(MA['ecran'] + '_dim', ecr(200), 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c304', castShadows=False),
      MA['ecran'] + '_broken': mat(MA['ecran'] + '_broken', {'baseColorFactor': [.03, .03, .03, 1], 'metallicFactor': .3, 'roughnessFactor': .45}, 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c305', castShadows=False), MA['ecran'] + '_off': mat(MA['ecran'] + '_off', {'baseColorFactor': [.02, .02, .02, 1], 'metallicFactor': 0, 'roughnessFactor': .16}, 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c306', castShadows=False)}
lum = lambda c: '/vehicles/vivace/vivace_lights_%s.png' % c                                 # clignotant allume : textures du jeu appelees par leur nom, rien de copie. 15 000 nits dans le jeu ; ici 60 000, le verre du clignotant arriere n'emet que 7 % de la valeur
MT[PRE + 'signal_on'] = mat(PRE + 'signal_on', {'baseColorMap': lum('d.color'), 'emissiveFactor': [1, .4811, 0], 'emissiveIntensityNits': 60000, 'emissiveMap': lum('g.color'), 'metallicFactor': 1, 'metallicMap': lum('s.color'), 'normalMap': lum('n.normal'), 'roughnessMap': lum('r.color'), 'pixelSpecular': True}, 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c307', dynamicCubemap=True, translucent=True)
json.dump(MT, open(os.path.join(OUT, 'cherrier_rally2_dash.materials.json'), 'w', newline='\n'), indent=2)
# piece : architecture de vivace_dash_race. Masse portee par les 5 noeuds de planche, supposee : planche composite floquee 5,0 ; ecrans 1,3 ; boutons 1,1 ; calculateur 1,1 ; puissance 0,7 ; faisceaux 4,3 ; colonne et son support 4,0 = 17,5 kg
MASSE = 17.5; K = MASSE/20; d = copy.deepcopy(jb.parse(open(os.path.join(OFF, 'vivace_interior_race.jbeam'), encoding='utf8').read())['vivace_dash_race'])
d['information'] = {'authors': 'Raceware (from BeamNG parts)', 'name': 'Rally2 Works Dashboard', 'value': 14000}
d['slots2'] = [q for q in d['slots2'] if q[0] not in ('vivace_gauges', 'vivace_shiftlight', 'vivace_driving_school_pedals')]
[q.__setitem__(3, 'soundscape_horn_7') for q in d['slots2'] if q[0] == 'soundscape_horn']                          # klaxon grave a deux tons (J11), aussi dans gen_rally2.py
garde = [q for q in d['flexbodies'] if q[0] in ('mesh', 'vivace_int_stripped', 'vivace_grp_mirror', 'vivace_grp_mirror_holder', 'vivace_int_stripped_roof')]; assert len(garde) == 5
fx = lambda p: [PRE + NOM[p], GR[p]]
d['flexbodies'] = garde + [fx(p) for p in NOM if 'ecran' not in p] + [{'deformGroup': 'display_break', 'deformMaterialBase': MA['ecran'], 'deformMaterialDamaged': MA['ecran'] + '_broken'}, fx('ecran_pilote'), fx('ecran_central'), {'deformGroup': ''}]
for q in d['nodes']:
    if isinstance(q, dict) and q.get('nodeWeight') == 4: q['nodeWeight'] = 4*K
for q in d['beams']:
    if isinstance(q, dict):
        if q.get('beamSpring') == 4001000: q.update(beamSpring=4001000*K, beamDamp=150*K)
        if q.get('beamDeform') == 12000: q['beamDeform'] = 12000*K
d.pop('props'); O, N_ = B.OB, B.NB; x, y, z = B.base(N_, -B.Y); W = lambda a, b, h: [round(float(v), 4) for v in O + z*(.011 + h) + x*a + y*b]
BT = [('hazard', -.066, .054, 'common:toggle_hazard_signal'), ('starter', -.030, .054, 'cherrier_r2_start'), ('flash', .030, .054, 'common:highbeam'), ('headlights', .068, .036, 'common:toggle_headlights'), ('highbeam', .070, .004, 'cherrier_r2_highbeam'), ('dim', .070, -.028, 'cherrier_r2_dim'),
      ('als', -.072, .018, 'cherrier_r2_als'), ('master', -.0815, -.032, 'cherrier_r2_master'), ('ignition', .072, -.056, 'cherrier_r2_ignition'), ('left', -.040, .026, 'common:toggle_left_signal'), ('right', -.0135, .026, 'common:toggle_right_signal'), ('foglights', .0135, .026, 'cherrier_r2_lightpod'), ('horn', .040, .026, 'common:horn'),
      ('road', -.040, .001, 'cherrier_r2_screen_road'), ('stage', -.040, -.024, 'cherrier_r2_screen_stage'), ('wet', -.040, -.049, 'cherrier_r2_wet'), ('bias_front', -.0135, .001, 'cherrier_r2_bias_front'), ('bias_rear', -.0135, -.024, 'cherrier_r2_bias_rear'), ('display_up', .0135, .001, 'cherrier_r2_screen'), ('display_down', .0135, -.024, 'cherrier_r2_screen_back'),
      ('trip', .040, .001, 'cherrier_r2_trip'), ('peak', .040, -.024, 'cherrier_r2_peak'), ('launch', -.0135, -.049, 'cherrier_r2_launch'), ('warm', .0135, -.049, 'cherrier_r2_screen_warm'), ('page', .040, -.049, 'cherrier_r2_page')]
zero = lambda: {'x': 0, 'y': 0, 'z': 0}; act = {a for f in ('cherrier_rally2', 'cherrier_rally2_dash') for a in json.load(open(os.path.join(OUT, f + '.interaction.json')))['actions']}
assert all(a.startswith('common:') or a in act for *_, a in BT)
N_J = {}
for f in ('vivace_body.jbeam',):
    for q in BO.lire(f).values(): N_J = {**BO.points(q), **N_J}
REF = ('f2r', 'f2l', 'f3r'); assert BO.droit(N_J, REF) < .001                              # plancher, meme groupe que le boitier ; meme ecriture que les boutons officiels
d['triggers2'] = [BO.ENTETE] + [BO.zone(N_J, REF, 'cr2_' + n, W(a, b, .006), .013) for n, a, b, _ in BT]
LP = [-.436, -.296, 1.103]; d['triggers2'].append(BO.zone(N_J, REF, 'cr2_maplight', LP, .030))      # lampe du copilote (hab_cabine.py lampe) : on clique sur la lampe elle-meme
d['triggerEventLinks2'] = [['triggerId:triggers2', 'triggerInput', 'inputAction']] + [['cr2_' + n, 'action0', a] for n, _, _, a in BT] + [['cr2_maplight', 'action0', 'cherrier_r2_maplight']]
d['props'] = [['func', 'mesh', 'idRef:', 'idX:', 'idY:', 'baseRotation', 'rotation', 'translation', 'min', 'max', 'offset', 'multiplier'],      # architecture de la lampe de plafond du jeu ; 90 = vers le bas, 113 = vers les genoux du copilote
    ['cr2_maplight', 'SPOTLIGHT', *REF, zero(), zero(), zero(), 0, 0, 0, 1, {'baseTranslationGlobal': dict(zip('xyz', LP)), 'baseRotationGlobal': {'x': 113, 'y': 0, 'z': 0}, 'lightRange': 1.5, 'lightInnerAngle': 0, 'lightOuterAngle': 110, 'lightIntensityCd': 400, 'lightColor': {'r': 255, 'g': 214, 'b': 170, 'a': 255}, 'lightCastShadows': False, 'flareScale': 0, 'flareName': '', 'cookieName': 'art/special/BNG_light_cookie_headlight.dds', 'lightScaling': {}}]]
d['controller'] = [['fileName'], ['cherrier_rally2_dash', {'name': 'cherrier_rally2_dash'}], ['gauges/genericGauges', {'name': 'gauge'}], ['gauges/customModules/environmentData'], ['gauges/customModules/combustionEngineData']]
d['cherrier_rally2_dash'] = {'mode': '$r2_screen', 'launchRPM': '$r2_launch', 'brakeRate': '$r2_warm'}
d['gauge'] = {'configuration': {'materialName': '@cherrier_rally2_screen', 'htmlPath': 'local://local/vehicles/vivace/cherrier_rally2_dash/screen.html', 'displayWidth': 640, 'displayHeight': 640},
    'displayData': {'electrics': ['ignitionLevel', 'engineRunning', 'rpmTacho', 'wheelspeed', 'gear', 'turboBoost', 'alsActive', 'alsState', 'watertemp', 'oiltemp', 'fuelVolume', 'fuel', 'lowfuel', 'checkengine', 'parkingbrake', 'lowhighbeam', 'lowbeam', 'highbeam', 'throttle', 'brake', 'trip', 'signal_left_input', 'signal_right_input', 'cr2_mode', 'cr2_page', 'cr2_dim', 'cr2_trip', 'cr2_peak', 'cr2_map', 'cr2_bias', 'cr2_launch', 'cr2_launchRPM', 'cr2_warm', 'cr2_progress', 'cr2_brakeF', 'cr2_brakeR', 'cr2_alert', 'cr2_alertCount', 'cr2_alertNew'],
                    'customModules': [['moduleName', 'property'], ['environmentData', 'time'], ['environmentData', 'temperature'], ['combustionEngineData', 'currentPower']]}}
d['glowMap'] = {MA['ecran']: {'simpleFunction': {'ignitionLevel': .1, 'lowhighbeam': 1}, 'off': MA['ecran'] + '_off', 'on': MA['ecran'], 'on_intense': MA['ecran'] + '_dim'},
    # clignotants plus forts : ceux du jeu se voient mal en plein jour a l'arriere (J14). Memes maillages et memes reglages, seule la matiere allumee est a nous
    **{'vivace_signal_' + c: {'simpleFunction': {'signal_' + c: .49}, 'off': 'vivace_lights', 'on': 'cherrier_rally2_signal_on', 'on_intense': 'cherrier_rally2_signal_on'} for c in 'LR'}}
d['variables'] = [['name', 'type', 'unit', 'category', 'default', 'min', 'max', 'title', 'description'], ['$r2_screen', 'range', '/ 3', 'Rally2 Displays', 1, 1, 3, 'Display At Start (1 Road, 2 Warm-Up, 3 Stage)', 'Mode shown when the car appears', {'minDis': 1, 'maxDis': 3, 'stepDis': 1}],
    ['$r2_launch', 'range', 'rpm', 'Rally2 Displays', 4500, 3000, 6000, 'Launch Control Revs', 'Revs held on the start line', {'stepDis': 100}], ['$r2_warm', 'range', 'K/s', 'Rally2 Displays', 1.8, 1, 6, 'Brake Warm-Up Rate', '1.8 is realistic, higher is quicker', {'stepDis': .2}]]
d['actionsEnabled'] = [['id']] + [[a] for a in ('cherrier_r2_screen', 'cherrier_r2_launch', 'cherrier_r2_screen_road', 'cherrier_r2_screen_warm', 'cherrier_r2_screen_stage', 'cherrier_r2_screen_back', 'cherrier_r2_page', 'cherrier_r2_dim', 'cherrier_r2_trip', 'cherrier_r2_peak', 'cherrier_r2_highbeam', 'cherrier_r2_notes_earlier', 'cherrier_r2_notes_later')]     # les deux derniers : boutons du volant
d['actionsEnabled'] += [[a] for a in sorted({a for *_, a in BT if not a.startswith('common:')} | {'cherrier_r2_maplight'}) if [a] not in d['actionsEnabled']]   # sans quoi la touche s'affiche et ne fait rien
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    if isinstance(o, float): return round(o, 6)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
L = ['{', '"vivace_dash_works_rally2": {']
for c, v in net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
open(os.path.join(OUT, 'vivace_rally2_dash.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['},', '}']) + '\n'); print('piece : vivace_dash_works_rally2')
