# Habitacle et coffre -> fichiers du jeu, dans Mod/ : modele, matieres, textures, pieces.   python Outils/hab_export.py
import os, sys, json, shutil, copy, uuid, re, zipfile, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, boutons, hab_modele as B, hab_sieges as HS, hab_volant as HV, hab_leviers as HL, hab_cabine as HC, hab_pedales as HP; from hab_outils import unit, A
R = os.path.join(I, '..'); OUT = os.environ.get('SORTIE') or os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); PRE = 'cherrier_rally2_'; TX = os.path.join(R, '3D', 'textures_hab')
# maillage du mod : pieces du modele. Un maillage = un seul ensemble physique
MESH = {'steering_wheel': ('volant',), 'steering_column': ('colonne',), 'shift_lever': ('levier_vitesses',), 'handbrake_lever': ('frein_main',), 'lever_stand': ('socle_leviers',), 'seat': ('baquet_G',), 'seat_mount_L': ('support_G',), 'seat_mount_R': ('support_D',), 'belts_L': ('harnais_G',), 'belts_R': ('harnais_D',),
        'cage_fittings': ('barre_harnais', 'lampe', 'mousse_G', 'mousse_D'), 'rear_net_L': ('filet_ARG',), 'rear_net_R': ('filet_ARD',), 'cabin_kit': ('repose_pilote', 'repose_copilote', 'lave_glace', 'extincteur_main', 'extincteur_auto', 'coupe_sangles'), 'door_card_FL': ('porte_AVG',), 'door_card_FR': ('porte_AVD',), 'door_card_RL': ('porte_ARG',), 'door_card_RR': ('porte_ARD',), 'tool_jack': ('cric',), 'tool_kit': ('visseuse', 'cle', 'bidons', 'rechanges', 'triangle'), 'tool_bag': ('trousse',), 'spare_straps': ('sangles_roue',), 'pedal_box': ('socle_pedalier',), 'pedal_throttle': ('pedale_gaz',), 'pedal_brake': ('pedale_frein',), 'pedal_clutch': ('pedale_embrayage',)}
WR = np.stack((-HV.R, -HV.U, HV.N))                                                      # volant : x = +x voiture, y = vers le bas, z = vers le pilote
REP = {'steering_wheel': (HV.HUB, WR), 'shift_lever': (HL.PIV_V, np.eye(3)), 'handbrake_lever': (HL.PIV_F, np.eye(3)), 'seat': (A(.368, .05, .35 - HS.PI_BAS), np.eye(3)), **{'pedal_' + a: (HP.PIV[b], np.eye(3)) for a, b in (('throttle', 'gaz'), ('brake', 'frein'), ('clutch', 'embrayage'))}}
D = np.load(os.path.join(R, '3D', 'hab_final.npz')); PC = {}
for k in D.files:
    if k.endswith('|p'): _, n, z, _ = k.split('|'); PC.setdefault(n, {}).setdefault(z, []).append([D[k[:-1] + c] for c in 'pnuv'])
O_ = np.load('D:/rallye2_hab/outil_leger.npz')                                          # outillage et extincteurs : leur propre planche (outil_cuisson.py, outil_textures.py)
for n in B.OUTILLAGE: q = np.array([str(x) == n for x in O_['nom']])[O_['k']]; assert q.any(), n; PC[n] = {'tools': [[O_['p'][q].reshape(-1, 3), O_['n'][q].reshape(-1, 3), O_['u'][q].reshape(-1, 2), O_['u'][q].reshape(-1, 2)]]}
assert {q for m in MESH.values() for q in m} | {'baquet_D'} == set(PC), set(PC) ^ {q for m in MESH.values() for q in m}
fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel()); g_ = n_ = ''; tot = som = 0; MATS = set(); BB = {}; TRI = {}
for g, noms in MESH.items():
    f = PRE + g; Z = {}
    for n in noms:
        for z, l in PC[n].items(): Z.setdefault(PRE + z, []).extend(l)
    o, M = REP.get(g, (np.zeros(3), np.eye(3))); g_ += '<geometry id="%s-mesh" name="%s"><mesh>\n' % (f, f); tr = b_ = ''; BB[g] = []
    X = []; C = []
    for z in sorted(Z): P, N, U, W = (np.concatenate(x) for x in zip(*Z[z])); X.append(np.hstack(((P - o) @ M.T, N @ M.T, U, W))); C.append((z, len(P)))
    X = np.round(np.concatenate(X), 5) + 0.; assert np.isfinite(X).all() and X[:, 6:8].min() >= 0 and X[:, 6:8].max() <= 1; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); tot += len(X)//3; som += len(V); TRI[g] = len(X)//3; BB[g] = (V[:, :3].min(0).round(3).tolist(), V[:, :3].max(0).round(3).tolist())
    for sid, a, nm in (('pos', V[:, :3], 'XYZ'), ('nor', V[:, 3:6], 'XYZ'), ('uv0', V[:, 6:8], 'ST'), ('uv1', V[:, 8:], 'ST')): g_ += '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
    g_ += '<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n' % (f, f); k = 0
    for z, n in C:
        g_ += '<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv0" offset="0" set="0"/><input semantic="TEXCOORD" source="#%s-uv1" offset="0" set="1"/><p>%s</p></triangles>\n' % (z, n//3, f, f, f, f, ' '.join(map(str, i[k:k+n]))); k += n; MATS.add(z); b_ += '<instance_material symbol="%s-material" target="#%s-material"/>' % (z, z)
    g_ += '</mesh></geometry>\n'; n_ += '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common>%s</technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, b_)
    print('%-34s %5d triangles %5d points  %s' % (f, TRI[g], len(V), BB[g]))
MATS = sorted(MATS); ef = ''.join('<effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.6 0.6 0.6 1</color></diffuse></lambert></technique></profile_COMMON></effect>' % m for m in MATS); ma = ''.join('<material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material>' % (m, m, m) for m in MATS)
open(os.path.join(OUT, PRE + 'cockpit.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-26T00:00:00</created><modified>2026-12-26T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (ef, ma, g_, n_))
print('modele :', tot, 'triangles,', som, 'points ; en voiture avec le second baquet :', tot + TRI['seat'])
# matieres : une seule planche, plus un grain repete pour le tissu, la suedine, la mousse et le carbone
T = {'baseColorMap': 'cockpit_b.color', 'normalMap': 'cockpit_nm.normal', 'roughnessMap': 'cockpit_r.data', 'metallicMap': 'cockpit_m.data', 'ambientOcclusionMap': 'cockpit_ao.data'}; J = {}
TX_ = {'tools': 'textures_outil', 'shell': 'textures_coque'}
def tex(s): f = PRE + s + '.png'; shutil.copyfile(os.path.join(R, '3D', TX_.get(s.split('_')[0], 'textures_hab'), f), os.path.join(OUT, f)); return '/vehicles/vivace/' + f
for m in MATS:
    st = {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True}; outil = m.endswith('_tools'); st.update({k: tex(s.replace('cockpit', 'tools') if outil else s) for k, s in T.items()}); d = '' if outil else m.split('cockpit')[1][1:]
    if d: mm, kc, kn = B.DETAILS[d]; e = round(1000/mm, 3); st.update({'detailMap': tex('detail_%s_b.data' % d), 'detailMapUseUV': 1, 'detailBaseColorMapStrength': kc, 'detailNormalMap': tex('detail_%s_nm.normal' % d), 'normalDetailMapUseUV': 1, 'detailNormalMapStrength': kn, 'detailScale': [e, e]})
    J[m] = {'name': m, 'mapTo': m, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + m)), 'Stages': [st, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}
m = 'vivace_int_stripped.skin_interior.cherrier_rally2'                                  # tole interieure du jeu habillee par nous (coque_textures.py) : le nom matiere.emplacement.habillage est celui du jeu
J[m] = {'name': m, 'mapTo': m, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + m)), 'Stages': [{'metallicFactor': 0, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': tex('shell_b.color'), 'colorPaletteMap': tex('shell_p.color'), 'normalMap': tex('shell_nm.normal'), 'roughnessMap': tex('shell_r.data'), 'ambientOcclusionMap': tex('shell_ao.data')}, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5}
json.dump(J, open(os.path.join(OUT, PRE + 'cockpit.materials.json'), 'w', newline='\n'), indent=2); print('matieres :', MATS)
# pieces : architecture et valeurs des pieces du jeu, habillage a nous
S = {}
for f in ('vivace_seats', 'vivace_doors_F', 'vivace_steeringwheels', 'vivace_interior_race'): S.update(jb.parse(open(os.path.join(OFF, f + '.jbeam'), encoding='utf8').read()))
S.update({k: v for k, v in jb.parse(zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/common.zip').read('vehicles/common/racingseat/seat_race.jbeam').decode('utf8')).items() if k == 'seat_race_green'})
FX = ['mesh', '[group]:', 'nonFlexMaterials']; fx = lambda *L: [FX] + [[PRE + m, g] for m, g in L]; xyz = lambda *v: dict(zip('xyz', (round(float(q), 4) + 0. for q in v)))
def piece(src, nom, **k): d = copy.deepcopy(S[src]); d['information'].update({'authors': 'Raceware (from BeamNG parts)', 'name': nom}); d.update(k); return {c: v for c, v in d.items() if v is not None}
def neuf(nom, slot, val, **k): return {'information': {'authors': 'Raceware', 'name': nom, 'value': val}, 'slotType': slot, **k}
TL = ['triggerId:triggers2', 'triggerInput', 'inputAction']; z0 = xyz(0, 0, 0)
PTS = {}                                                                                 # points de la caisse et des portes du jeu : reperes des zones cliquables
for f in ('vivace_body', 'vivace_interior', 'vivace_doors_F'):
    for p in boutons.lire(f + '.jbeam').values(): PTS = {**boutons.points(p), **PTS}
VOLANT, SOL = ('dsh2l', 'dsh2r', 'dshl'), ('f2r', 'f2l', 'f3r'); PORTE = lambda c: ('d10' + c, 'd4' + c, 'd8' + c)
def zones(refs, L):                                                                      # (nom, position voiture, rayon, action clic gauche) ; ecrites comme celles du jeu (Outils/boutons.py)
    en = sorted({a for *_, a in L if a.startswith('cherrier_')}); z = {'triggers2': [boutons.ENTETE] + [boutons.zone(PTS, refs, n, np.asarray(p, float), r) for n, p, r, _ in L], 'triggerEventLinks2': [TL] + [[n, 'action0', a] for n, _, _, a in L]}
    return {**z, **({'actionsEnabled': [['id']] + [[a] for a in en]} if en else {})}      # sans actionsEnabled, la touche s'affiche et ne fait rien
F = lambda a, b: HV.W(a/1000, b/1000, .074); PH = S['vivace_steer_02c']['props'][0]; v = copy.deepcopy(S['vivace_steer_02c']['props'][-1]); v[1] = PRE + 'steering_wheel'; vu = {}
def nom_z(a): n = 'cr2w_' + re.sub(r'^(common:|cherrier_r2_)', '', a); vu[n] = vu.get(n, 0) + 1; return n + ('' if vu[n] == 1 else '_%d' % vu[n])
Zv = [(nom_z(a), F(x, y), .009, a) for _, x, y, _, a in HV.BOUTONS] + [(nom_z(a + '_dial'), F(x, y), .012, a) for x, y, _, a in HV.MOLETTES]
P_ = {'vivace_steer_rally2': piece('vivace_steer_02c', 'Rally2 Steering Wheel', flexbodies=fx(('steering_column', ['vivace_dash'])), props=[PH, v], **zones(VOLANT, Zv))}
noeud = {r[0]: np.array([float(x) for x in r[1:4]]) for r in S['vivace_shifter_race_sq']['nodes'][1:] if isinstance(r, list)}; o = noeud['st_1r']; bt = lambda q: {'baseTranslation': {'x': round(q[0] - o[0], 4), 'y': round(q[1] - o[1], 4), 'z': round(-(q[2] - o[2]), 4)}, 'optional': True}; ST = ['st_1r', 'st_1l', 'st_2r']
Lp = lambda fn, m, rot, a, b, q: [fn, PRE + m, *ST, xyz(90, 0, 0), xyz(rot, 0, 0), z0, a, b, 0, 1, bt(q)]
P_['vivace_shifter_race_rally2'] = piece('vivace_shifter_race_sq', 'Rally2 Sequential Shifter', slots2=None, flexbodies=fx(('lever_stand', ['vivace_floor', 'vivace_stand'])), props=[PH, Lp('sequentialLeverY', 'shift_lever', 4.5, -1, 1, HL.PIV_V)])
P_['vivace_handbrake_race_rally2'] = piece('vivace_handbrake_race_b', 'Rally2 Hydraulic Handbrake', slots2=None, props=[PH, Lp('parkingbrake', 'handbrake_lever', -11, 0, 1, HL.PIV_F)], **zones(SOL, [('cr2_handbrake', HL.TETE_F + A(0, -.01, -.06), .035, 'common:parkingbrake_temporary')]))
s = piece('seat_race_green', 'Rally2 Race Seat'); s['flexbodies'] = [FX, [PRE + 'seat', ["$='seat_race_'..$seatID"], [], {'pos': xyz(0, 0, 0)}]]; P_['cherrier_rally2_race_seat'] = s
o = s['slots2'][1][5]; o['nodeMove9'] = {'x': 0, 'y': '$= $cr2_seatCamY or -0.085', 'z': '$= $cr2_seatCamZ or 0.145'}; o['nodeRotate9'] = {'x': -13, 'y': 0, 'z': 0}; o['variables']['$occupant_camPitch'] = '$= $cr2_seatCamPitch or 13'      # oeil avance de 10 cm et releve : la camera ne traverse plus les ailes du baquet (Outils/hab_camera.py)
for c, t in (('L', 'Left'), ('R', 'Right')):
    b = piece('vivace_race_seat_F' + c, 'Rally2 Front %s Seat Mount' % t, flexbodies=fx(('seat_mount_' + c, ['seat_race_F' + c, 'vivace_floor']), ('belts_' + c, ['seat_race_F' + c, 'vivace_floor', 'vivace_rollcage'])))
    for r in b['slots2'][1:]: r[3] = 'cherrier_rally2_race_seat'
    b['slots2'][1][5]['nodeMove']['z'] = round(.35 - HS.PI_BAS, 4)
    if c == 'L': a_ = np.radians(13); b['slots2'][1][5]['variables'].update({'$cr2_seatCamY': round(-.085 - HS.CAM_HAUT*np.sin(a_), 4), '$cr2_seatCamZ': round(.145 + HS.CAM_HAUT*np.cos(a_), 4)})      # +3 cm a la verticale, dans le repere incline de 13 degres
    if c == 'R': o = b['slots2'][1][5]; o['nodeMove'] = xyz(-HS.OXD, HS.CO_T[1], HS.CO_T[2]); o['nodeRotate1'] = xyz(-HS.CO_ANGLE, 0, 0); o['variables'].update({'$cr2_seatCamPitch': 13 + HS.CO_ANGLE, '$seat_Node2lSelfCol': '$=false', '$seat_Node2rSelfCol': '$=false'})      # copilote plus bas, plus couche ; la tete et la camera restent droites (hab_sieges.py)
    P_['vivace_race_seat_F%s_rally2' % c] = b; q = c.lower(); sg = 1 if c == 'L' else -1
    P_['vivace_doorpanel_F%s_rally2' % c] = piece('vivace_doorpanel_F%s_race' % c, 'Rally2 Front %s Door Panel' % t, flexbodies=fx(('door_card_F' + c, ['vivace_door_F' + c])), **zones(PORTE(q), [('door_F%s_int' % c, (sg*.701, -.485, .820), .050, 'door_F' + c)]))
    P_['vivace_doorpanel_R%s_rally2' % c] = neuf('Rally2 Rear %s Door Panel' % t, 'vivace_doorpanel_R' + c, 300, flexbodies=fx(('door_card_R' + c, ['vivace_door_R' + c])))
o_, x_, y_ = A(-.372, -.587, .291), -A(1, 0, 0), unit(A(0, -.725, .69))
# Filets derriere les baquets : 4 points souples chacun, comme vivace_windownet_L du jeu a ses propres points. Colles a la caisse, ils se dechiraient au tonneau (Outils/arceau_choc.py).
FIL = {'cr2n1': ((.619, .500, .700), ('p4', 'p6', 'f8+', 'q4')), 'cr2n2': ((.512, 1.010, .800), ('f9', 'p9', 'q4', 'r3+')), 'cr2n3': ((.472, .930, 1.010), ('p9', 'rf3', 'p8', 'rf3.')), 'cr2n4': ((.545, .505, 1.225), ('rf2', 'p6', 'rc1.', 'p9'))}
pt = lambda n, c: n[:-1] if n[-1] == '.' else n[:-1] + 2*c if n[-1] == '+' else n + c
FN = [['id', 'posX', 'posY', 'posZ'], {'collision': False}, {'selfCollision': False}, {'nodeWeight': .5}]; FB = [['id1:', 'id2:'], {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}, {'beamDeform': 2500, 'beamStrength': 'FLT_MAX'}]
for c, sg in (('l', 1), ('r', -1)): FN += [{'group': PRE + 'rear_net_' + c.upper()}] + [[n + c, sg*x, y, z] for n, ((x, y, z), _) in FIL.items()]
FB += [{'beamSpring': 60000, 'beamDamp': 30}] + [[n + c, pt(q, c)] for c in 'lr' for n, (_, L_) in FIL.items() for q in L_] + [{'beamSpring': 40000, 'beamDamp': 25}] + [[a + c, b + c] for c in 'lr' for i, a in enumerate(FIL) for b in list(FIL)[i+1:]]
P_['cherrier_rally2_cabin_kit'] = neuf('Rally2 Cabin Equipment', 'cherrier_rally2_cabin_kit', 5200, nodes=FN + [{'group': ''}], beams=FB, flexbodies=fx(('cabin_kit', ['vivace_floor']), ('cage_fittings', ['vivace_rollcage', 'vivace_body']), ('rear_net_L', [PRE + 'rear_net_L']), ('rear_net_R', [PRE + 'rear_net_R'])), **zones(SOL, [('cr2f_' + a.split(':')[1], o_ + x_*u + y_*.284, .016, a) for u, _, a in HC.POUSSOIRS]))
P_['cherrier_rally2_skin_interior'] = neuf('Rally2 Painted Shell', 'skin_interior', 900, skinName='cherrier_rally2')
# Outils : architecture du jeu (hopper_floorjack, hopper_spare_oilbottles : une masse, cinq liens, modele colle a la caisse ; bolide_jerrycan : corps libre et breakGroup). Masses : 3D/hab_masses.json
# Lecons RW1 : peu de noeuds, poutres souples, masse et raideur ensemble, un breakGroup par attache cassable, rupture au moins 2 fois au-dessus du pli, un maillage = un ensemble physique.
def ligne(a, L): return [[a, b] for b in L]
BM = {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}
JK, KT = ('r3rr', 'r3ll', 'rs1r', 'rs1l', 'rc1'), ('f4r', 'f9rr', 'f8', 'rs1r', 'p4r'); SG_ = {'cr2tb1': ('f8', 'f9l', 'r1', 'p4l'), 'cr2tb2': ('f9ll', 'f4l', 'f8ll', 'p4l'), 'cr2tb3': ('f9l', 'r1', 'f4l', 'rs1l'), 'cr2tb4': ('f8', 'p4l', 'rs1l')}
SAC = {'cr2tb1': (.085, .665, .500), 'cr2tb2': (.435, .665, .500), 'cr2tb3': (.260, .930, .545), 'cr2tb4': (.260, .790, .625)}
P_['cherrier_rally2_tools'] = neuf('Rally2 Boot Tools', 'cherrier_rally2_tools', 2600, flexbodies=fx(('tool_jack', ['vivace_rollcage', 'vivace_body']), ('tool_kit', ['vivace_body']), ('tool_bag', ['cherrier_rally2_tool_bag']), ('spare_straps', ['vivace_spare_rally2', 'vivace_body'])),
    nodes=[['id', 'posX', 'posY', 'posZ'], {'group': ''}, {'collision': False}, {'selfCollision': False}, {'nodeWeight': 3.5}, ['cr2tj', .030, 1.21, .95], {'nodeWeight': 6.25}, ['cr2tk', -.240, .73, .490],
           {'collision': True}, {'selfCollision': True}, {'nodeMaterial': '|NM_RUBBER'}, {'frictionCoef': .7}, {'nodeWeight': 1}, {'group': 'cherrier_rally2_tool_bag'}, *[[n, *p] for n, p in SAC.items()], {'group': ''}],
    beams=[['id1:', 'id2:'], BM, {'beamSpring': 251000, 'beamDamp': 100}, {'beamDeform': 5000, 'beamStrength': 'FLT_MAX'}, *ligne('cr2tj', JK), *ligne('cr2tk', KT),
           {'beamSpring': 120000, 'beamDamp': 35}, {'beamDeform': 4000, 'beamStrength': 'FLT_MAX'}, *[[a, b] for k, a in enumerate(SAC) for b in list(SAC)[k+1:]],
           {'beamSpring': 60000, 'beamDamp': 30}, {'beamDeform': 650, 'beamStrength': 1500}, {'breakGroup': 'cherrier_rally2_tool_bag'}, *[[a, b] for a, L in SG_.items() for b in L], {'breakGroup': ''}],
    triangles=[['id1:', 'id2:', 'id3:'], {'dragCoef': 0}, {'groundModel': 'rubber'}, ['cr2tb1', 'cr2tb3', 'cr2tb2'], ['cr2tb1', 'cr2tb2', 'cr2tb4'], ['cr2tb2', 'cr2tb3', 'cr2tb4'], ['cr2tb3', 'cr2tb1', 'cr2tb4']])
pb = {r[0]: np.array([float(x) for x in r[1:4]]) for r in S['vivace_race_pedalbox']['nodes'][1:] if isinstance(r, list)}['pb_1r']
P_['vivace_race_pedalbox_rally2'] = piece('vivace_race_pedalbox', 'Rally2 Pedal Box', slots2=None, flexbodies=fx(('pedal_box', ['pedalbox'])), props=[PH] + [[f, PRE + 'pedal_' + f, 'pb_1r', 'pb_1l', 'pb_2r', xyz(90, 0, 0), xyz(8, 0, 0), z0, 0, 1, 0, 1, {'baseTranslation': {'x': round(q[0] - pb[0], 4), 'y': round(q[1] - pb[1], 4), 'z': round(-(q[2] - pb[2]), 4)}}] for f, q in (('throttle', HP.PIV['gaz']), ('brake', HP.PIV['frein']), ('clutch', HP.PIV['embrayage']))])      # course de 8 degres : celle du jeu
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
L = ['{']
for k, d in P_.items():
    L.append('%s: {' % json.dumps(k))
    for c, v in net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
    L.append('},')
open(os.path.join(OUT, 'vivace_rally2_cockpit.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n'); print('pieces :', list(P_))
