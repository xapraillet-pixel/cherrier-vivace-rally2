# Rampe, capot n°2, pare-chocs a conduits, phares d'angle, ecopes -> fichiers du jeu dans 3D/montage_rampe/ (jamais dans Mod/).   python Outils/ext_rampe_jeu.py
# S'ajoute a 3D/montage_ext (panneaux) : le capot n°2 reprend le modele du capot n°1, sans doublon. Physique de la rampe = celle du jeu (vivace_rallylights_LED), masse et raideur baissees ensemble.
# Masses : la vraie rampe a 4 blocs pese 2,5 kg complete (fiche du fabricant), 4,1 kg ici avec pattes, tirants et faisceau (suppose) ; un phare d'angle 0,67 kg + pattes = 0,84 kg.
import os, sys, json, uuid, shutil, copy, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_export as EX, ext_attaches as AT
R = os.path.join(I, '..'); OUT = os.path.join(R, '3D', 'montage_rampe'); os.makedirs(OUT, exist_ok=True); PRE = 'cherrier_rally2_'; K_RAMPE = .28; TX = R + '/3D/textures_rampe/'
Q, U = np.load(R + '/3D/ext_rampe.npz'), np.load(R + '/3D/ext_rampe_uv.npz'); PATCH = (4.5/256, 1 - 4.5/256)          # pastille jaune des diodes, coin vide de la planche
def maillages():
    M = {}
    def met(nom, m, *q): M.setdefault(PRE + nom, {}).setdefault(m, []).append(q)
    for k in [k[:-2] for k in Q.files if k.endswith('|p')]:
        o, m = k.split('|'); g, c = o.rsplit('_', 1); P, N, u = [Q[k + '|' + x].astype(float) for x in 'pnu']
        if g == 'bumper': met('bumper_F_ducted', 'vivace', P, N, u, Q[k + '|v'].astype(float)); continue
        nom = {'pod': 'light_pod', 'podc': 'light_pod', 'mounts': 'hood_lamp_mounts', 'mountsc': 'hood_lamp_mounts', 'duct': 'brake_ducts', 'hubf': 'brake_scoop_F' + c, 'hubr': 'brake_scoop_R' + c, 'corner': 'corner_light_' + c}[g]
        if m == 'carbon': met(nom, PRE + 'lamps_carbon', P, N, U[k], u*.040)
        elif m == 'quinc': met(nom, PRE + 'lamps', P, N, U[k], U[k])
        elif m == 'maille': met(nom, PRE + 'mesh', P, N, u, u)
        elif m == 'verre': v = np.stack((P[..., 0]/.30, P[..., 2]/.30), -1); met(nom + '_glass', PRE + 'lamp_glass', P, N, v, v)
        elif m == 'led': v = np.tile(PATCH, (*P.shape[:2], 1)); met(nom + '_optics', PRE + ('corner_optic' if g == 'corner' else 'lamp_optic'), P, N, v, v)
        elif m == 'chrome':
            t = (abs(P[..., 2].mean(1) - .400) > .086) if g == 'corner' else np.zeros(len(P), bool)
            for w, n_, a in ((t, nom, 'lamps'), (~t, nom + '_optics', 'corner_optic' if g == 'corner' else 'lamp_optic')):
                if w.any(): met(n_, PRE + a, P[w], N[w], U[k][w], U[k][w])
    for s in ('tole_bumper_skirt_a_F',):                                                  # le reste du pare-chocs ; la lame avant est une piece a part de la session Exterieur (cherrier_rally2_splitter)
        for k in [k for k in EX.W.Z if k.split('|')[0] == s]: m, *q = EX.attr(k); met('bumper_F_ducted', m, *q)
    H = np.load(R + '/3D/ext_tuyau.npz'); [met('brake_hose_F' + c, PRE + 'brake_hose', *(([H['p'], H['n'], H['u'], H['u']]) if c == 'L' else [(H['p']*[-1, 1, 1])[:, ::-1], (H['n']*[-1, 1, 1])[:, ::-1], H['u'][:, ::-1], H['u'][:, ::-1]])) for c in 'LR']      # tuyau : ext_tuyau.py
    for n, g in M.items():
        for m in g:
            q = [np.concatenate(a) for a in zip(*g[m])]; f = np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]); ok = np.linalg.norm(f, axis=1) > 1e-10; q = [a[ok] for a in q]; q[1] = EX.uni(q[1]); assert all(np.isfinite(a).all() for a in q), (n, m); g[m] = q
    g = M[PRE + 'bumper_F_ducted']; g.update({m: EX.plats(g[m]) for m in list(g)}); EX.noircit(g)                       # triangles aplatis et interieur blanc : comme les panneaux (J9, J10)
    return M
def verre_casse():
    """glace felee, a nous : celle du jeu est une planche a plusieurs phares, dont des rouges, qui tombait au hasard sur nos UV"""
    n = 512; rg = np.random.default_rng(5); y, x = np.mgrid[:n, :n]/n; d = lambda a, b: np.hypot((x - a + .5) % 1 - .5, (y - b + .5) % 1 - .5); c = rg.random((46, 2)); c[:22] = (np.array([[.36, .55]]) + rg.normal(size=(22, 2))*.13) % 1                       # eclats plus petits autour de l'impact ; se raccorde aux bords
    D = np.array([d(*q) for q in c]); o = np.argsort(D, 0)[:2]; a, b = np.take_along_axis(D, o, 0); e = b - a; i = o[0]; st = lambda p, q, v: (lambda t: t*t*(3 - 2*t))(np.clip((v - p)/(q - p), 0, 1)); fente = st(.0075, .0015, e); halo = st(.03, .0, e); perdu = (rg.random(46) < .24)[i]; pen = rg.normal(size=(46, 2))[i]*.16; imp = np.exp(-(d(.36, .55)/.10)**2); gr = rg.random((n, n))
    al = np.where(perdu, 0, .13 + .16*halo + .60*fente + .35*imp*(gr > .45)); al = np.where(perdu & (fente > .2), .55*fente, al); co = np.clip(.10 + .62*fente + .20*halo + .45*imp*gr, 0, .85); N = np.stack((pen[..., 0]*(1 - fente), pen[..., 1]*(1 - fente), np.ones((n, n))), -1); N /= np.linalg.norm(N, axis=2)[..., None]; ru = np.clip(.06 + .5*fente + .5*imp*gr, 0, 1)
    for q, v in (('b.color', np.dstack((co*.97, co, co))), ('o.data', al), ('nm.normal', N*.5 + .5), ('r.data', ru)): Image.fromarray(np.uint8(np.clip(v, 0, 1)*255 + .5)).save(OUT + '/%slamp_glass_dmg_%s.png' % (PRE, q))
    t = lambda q: '/vehicles/vivace/%slamp_glass_dmg_%s.png' % (PRE, q); return {'baseColorMap': t('b.color'), 'opacityMap': t('o.data'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'roughnessFactor': 1, 'metallicFactor': 0, 'pixelSpecular': True}
def matieres():
    t = lambda s: '/vehicles/vivace/%slamps_%s.png' % (PRE, s)
    for q in ('nm.normal', 'r.data', 'm.data', 'ao.data'): shutil.copyfile(TX + PRE + 'lamps_%s.png' % q, OUT + '/%slamps_%s.png' % (PRE, q))
    b = Image.open(TX + PRE + 'lamps_b.color.png').convert('RGB'); n = b.width; k = n//32; b.paste((214, 190, 96), (0, 0, k, k)); b.save(OUT + '/%slamps_b.color.png' % PRE); a = np.asarray(Image.open(TX + PRE + 'lamps_ao.data.png').convert('L').resize((1024, 1024)), np.float32)/255; g = np.clip(np.repeat((.10 + .42*a**2)[..., None], 3, 2)*(1, .97, .92), 0, 1); g[:32, :32] = 1; Image.fromarray(np.uint8(g*255)).save(OUT + '/%slamps_g.color.png' % PRE)
    [shutil.copyfile(R + '/3D/textures_tuyau/' + q, OUT + '/' + q) for q in os.listdir(R + '/3D/textures_tuyau')]; th = lambda s: '/vehicles/vivace/%sbrake_hose_%s.png' % (PRE, s)
    base = {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'metallicMap': t('m.data'), 'ambientOcclusionMap': t('ao.data')}; d = lambda s: '/vehicles/vivace/%sdetail_carbon_%s.png' % (PRE, s)
    car = {**base, 'clearCoatFactor': .6, 'clearCoatRoughnessFactor': .08, 'detailMap': d('b.data'), 'detailMapUseUV': 1, 'detailBaseColorMapStrength': .024, 'detailNormalMap': d('nm.normal'), 'normalDetailMapUseUV': 1, 'detailNormalMapStrength': .8, 'detailScale': [31.25, 31.25]}; on = {**base, 'emissiveFactor': [1, 1, 1], 'emissiveIntensityNits': 10000, 'emissiveMap': t('g.color')}
    gl = {'baseColorFactor': [.03, .03, .035, 1], 'opacityFactor': .10, 'metallicFactor': 0, 'roughnessFactor': .05}; tr = {'castShadows': False, 'translucent': True, 'translucentBlendOp': 'PreMulAlpha', 'translucentRecvShadows': True, 'alphaRef': 0}
    J = {'lamps': (base, {}), 'lamps_carbon': (car, {'doubleSided': True}), 'lamp_optic': (base, {}), 'lamp_optic_off': (base, {}), 'lamp_optic_on': (on, {}), 'corner_optic': (base, {}), 'corner_optic_off': (base, {}), 'corner_optic_on': (on, {}), 'lamp_glass': (gl, tr), 'lamp_glass_dmg': (verre_casse(), {**tr, 'doubleSided': True}), 'hood_latch': (AT.planche(OUT), {}), 'brake_hose': ({'metallicFactor': 0, 'roughnessFactor': 1, 'baseColorMap': th('b.color'), 'normalMap': th('nm.normal'), 'roughnessMap': th('r.data'), 'ambientOcclusionMap': th('ao.data')}, {})}
    json.dump({PRE + n: {'name': PRE + n, 'mapTo': PRE + n, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + PRE + n)), 'Stages': [s, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5, **x} for n, (s, x) in J.items()}, open(OUT + '/%slamps.materials.json' % PRE, 'w', newline='\n'), indent=2); return set(PRE + n for n in J)
TETE = ['mesh', '[group]:', 'nonFlexMaterials']; OPT, VER = PRE + 'lamp_optic', PRE + 'lamp_glass'; SL2 = ['name', 'allowTypes', 'denyTypes', 'default', 'description']
def eclaire(gr, *L, OPT=OPT):                                                                       # optique et glace d'un phare : eteintes et felees au choc
    o = [{'deformGroup': gr, 'deformMaterialBase': OPT + '_off', 'deformMaterialDamaged': OPT + '_off'}] + [[PRE + n + '_optics', [g]] for n, g in L]; o += [{'deformGroup': gr, 'deformMaterialBase': VER, 'deformMaterialDamaged': VER + '_dmg'}] + [[PRE + n + '_glass', [g], [], {'deformSound': 'event:>Destruction>Vehicle>Glass>glassbreaksound3', 'deformVolume': .5}] for n, g in L]; return o + [{'deformGroup': ''}]
COP = PRE + 'corner_optic'; LUC = {COP: {'simpleFunction': 'fog', 'off': COP + '_off', 'on': COP + '_on'}}; LUM = {OPT: {'simpleFunction': 'fog', 'off': OPT + '_off', 'on': OPT + '_on'}}
def pieces():
    X = jb.load_parts([os.path.join(R, '3D', 'montage_ext')]); OFF = jb.load_parts([os.path.join(R, 'Voiture du jeu', 'vehicles')]); D = {}; prop = lambda d: {k: v for k, v in d.items() if k not in ('_file', '_off')}
    # rampe
    d = prop(copy.deepcopy(OFF['vivace_rallylights_LED'])); d['information'] = {'authors': 'Raceware', 'name': 'Rally2 Works Carbon Light Pod', 'value': 1650}; gr = PRE + 'light_pod'
    d['slots2'] = [SL2, [PRE + 'light_pod_bulb', ['led_headlight_white_30W'], [], 'led_headlight_white_30W', 'LED Light Unit', {'coreSlot': True, 'variables': {'$electric': 'fog', '$nodeRef': 'flb2', '$nodeX': 'flb1', '$nodeY': 'flb2r', '$deformGroup': 'rallylights', '$posX': 0., '$posY': -2.150, '$posZ': .865, '$rotX': 0, '$rotY': 0, '$rotZ': 180, '$lightRange': 300, '$intensityMod': 60000, '$shadowEnable': 1}}]]
    d['flexbodies'] = [TETE] + eclaire('rallylights', ('light_pod', gr)) + [[gr, [gr]]]; d['glowMap'] = LUM; d.pop('hoodCatchCoupler', None); d.update({k: {'$+openForceMagnitude': 15, '$+closeForceMagnitude': 15} for k in ('hoodLatchCouplerR', 'hoodLatchCouplerL')})
    C = {'flb1': (0, -2.050, .932), 'flb1l': (.300, -2.020, .928), 'flb2': (0, -2.128, .826), 'flb2l': (.300, -2.100, .826), 'flb3': (0, -1.800, .912), 'flb3l': (.290, -1.800, .904), 'flb4': (0, -1.930, .860), 'flb5': (0, -2.000, .600)}
    for r in d['nodes'][1:]:
        if isinstance(r, list): s = r[0].endswith('r'); c = C[r[0][:-1] + 'l' if s else r[0]]; r[1:4] = [-c[0] if s else c[0], *c[1:]]
        else:
            if 'nodeWeight' in r: r['nodeWeight'] = round(r['nodeWeight']*K_RAMPE, 3)
            if r.get('group'): r['group'] = gr
    for r in d['beams'][1:]:
        for x in [r] if isinstance(r, dict) else [y for y in r if isinstance(y, dict)]:
            for c in ('beamSpring', 'beamDamp'):
                if isinstance(x.get(c), float): x[c] = round(x[c]*K_RAMPE, 2)
            if x.get('beamDeform') in (5000., 10000.): x['beamDeform'] *= .5
            if x.get('beamStrength') == 20000.: x['beamStrength'] = 10000.
    i = [k for k, r in enumerate(d['beams']) if isinstance(r, list) and r[0] == 'h7']; assert len(i) == 2; d['beams'][i[-1] + 1:i[-1] + 1] = [['h7' + d['beams'][k][1][-1], *d['beams'][k][1:]] for k in i]                       # poussoirs : nos capots ont un point par attache (h7r, h7l), celui du jeu garde h7
    D['vivace_rallylights_works_rally2'] = d
    # capot n°2 : celui des panneaux, plus les attaches
    d = AT.capot(prop(copy.deepcopy(X['vivace_hood_works_rally2'])), AT.maillages()[1]); d['information']['name'] = 'Rally2 Works Vented Hood (Night Stage)'; d['information']['value'] = 1680; g = next(r[1] for r in d['flexbodies'] if isinstance(r, list) and r[0] == PRE + 'hood'); d['flexbodies'].append([PRE + 'hood_lamp_mounts', g]); n_ = 0
    for r in d['slots2'][1:]:
        if r[0] == 'vivace_rallylights': r[3] = 'vivace_rallylights_works_rally2'; n_ += 1
    assert n_ == 1; D['vivace_hood_works_rally2_night'] = d
    # pare-chocs a conduits de frein
    d = prop(copy.deepcopy(X['vivace_bumper_F_works_rally2'])); d['information']['name'] = 'Rally2 Works Front Bumper (Brake Ducts)'; d['information']['value'] = 4650; r = next(r for r in d['flexbodies'] if r[0] == PRE + 'bumper_F'); r[0] = PRE + 'bumper_F_ducted'; d['flexbodies'].append([PRE + 'brake_ducts', ['vivace_bumper_F']]); d['slots2'] += [[PRE + 'corner_lights', [PRE + 'corner_lights'], [], '', 'Corner Lights'], [PRE + 'brake_scoops', [PRE + 'brake_scoops'], [], PRE + 'brake_scoops_works', 'Brake Cooling Scoops']]; [r_.__setitem__(3, 'vivace_grille_wide_works_rally2_grey') for r_ in d['slots2'][1:] if r_[0] == 'vivace_grille_wide']; D['vivace_bumper_F_works_rally2_ducts'] = d      # la grille basse du jeu n'y est plus : celle au logo Raceware vient avec la calandre
    # phares d'angle : trois points chacun, en triangle bien ouvert (a 38 mm de profondeur le jeu refusait le modele : « VY node not found », essai du 28/12/2026), tenus par quatre points du pare-chocs, cassables
    P = [['id', 'posX', 'posY', 'posZ'], {'collision': True}, {'selfCollision': False}, {'nodeMaterial': '|NM_METAL'}, {'frictionCoef': .6}, {'nodeWeight': .28}]; B = [['id1:', 'id2:'], {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1.0, 'beamShortBound': 1.0}]; S = [SL2]
    for c, s, z in (('L', 'l', 1), ('R', 'r', -1)):
        a, b, e = ('clt' + s, 'clb' + s, 'clr' + s); P += [{'group': PRE + 'corner_light_' + c}, [a, z*.813, -2.000, .498], [b, z*.813, -2.000, .302], [e, z*.803, -1.895, .400]]; q = 'corner_light_' + c
        B += [{'beamSpring': 201000, 'beamDamp': 10}, {'beamDeform': 4000, 'beamStrength': 'FLT_MAX'}, {'deformGroup': q, 'deformationTriggerRatio': .01}, [a, b], [b, e], [a, e], {'beamSpring': 101000, 'beamDamp': 8}, {'beamDeform': 1500, 'beamStrength': 4000}, {'breakGroup': q}] + [[u, v] for u in (a, b, e) for v in ('fb2' + 2*s, 'fb3' + 2*s, 'fff9' + s, 'fff10' + s)] + [{'breakGroup': ''}, {'deformGroup': '', 'deformationTriggerRatio': ''}]
        S.append([PRE + 'corner_bulb_' + c, ['led_foglight_white_20W'], [], 'led_foglight_white_20W', 'Corner LED Unit ' + c, {'coreSlot': True, 'variables': {'$electric': 'fog', '$nodeRef': b, '$nodeX': a, '$nodeY': e, '$deformGroup': q, '$breakGroup': q, '$posX': z*.826, '$posY': -2.045, '$posZ': .400, '$rotX': 0, '$rotY': 0, '$rotZ': 180 - 14*z, '$lightRange': 80, '$intensityMod': 17000, '$shadowEnable': 0}}])
    D[PRE + 'corner_lights_works'] = {'information': {'authors': 'Raceware', 'name': 'Rally2 Works Vertical Corner Lights', 'value': 620}, 'slotType': PRE + 'corner_lights', 'slots2': S, 'flexbodies': [TETE] + sum([eclaire('corner_light_' + c, ('corner_light_' + c, PRE + 'corner_light_' + c), OPT=COP) + [[PRE + 'corner_light_' + c, [PRE + 'corner_light_' + c]]] for c in 'LR'], []), 'glowMap': LUC, 'nodes': P + [{'group': ''}], 'beams': B}
    D[PRE + 'brake_scoops_works'] = {'information': {'authors': 'Raceware', 'name': 'Rally2 Works Carbon Brake Scoops', 'value': 480}, 'slotType': PRE + 'brake_scoops', 'flexbodies': [TETE] + [[PRE + 'brake_scoop_F' + c, ['vivace_hub_F' + c]] for c in 'LR'] + [[PRE + 'brake_hose_F' + c, ['vivace_hub_F' + c]] for c in 'LR'] + [[PRE + 'brake_scoop_R' + c, ['vivace_hub_R']] for c in 'LR']}
    return D
def ecrit(D, f):                                                                          # une ligne par point ou poutre, comme les fichiers du jeu
    j = lambda x: json.dumps(x); o = '{\n'
    for n, d in D.items():
        o += '"%s": {\n' % n
        for k, v in d.items(): o += '    "%s": ' % k + ('[\n' + ''.join('        %s,\n' % j(r) for r in v) + '    ],\n' if isinstance(v, list) else j(v) + ',\n')
        o += '},\n'
    open(f, 'w', newline='\n', encoding='utf8').write(o + '}\n')
if __name__ == '__main__':
    M = maillages(); A_, h_ = AT.maillages(); M.update({PRE + n: g for n, g in A_.items()}); np.savez(R + '/3D/ext_attaches.npz', h=h_, leve=AT.LEVE, **{n + '|' + c: q for n, g in A_.items() for c, q in zip('pnu', g[AT.MAT])}); json.dump(AT.ACTIONS, open(OUT + '/%shood.interaction.json' % PRE, 'w', newline='\n'), indent=2); ms, nv = EX.dae(M, OUT + '/%slamps.dae' % PRE); j = matieres(); D = pieces(); ecrit(D, OUT + '/vivace_rally2_lamps.jbeam'); json.dump({'vivace_hood': 'vivace_hood_works_rally2_night', 'vivace_rallylights': 'vivace_rallylights_works_rally2', 'vivace_bumper_F': 'vivace_bumper_F_works_rally2_ducts', 'vivace_grille_wide': 'vivace_grille_wide_works_rally2_grey', PRE + 'corner_lights': PRE + 'corner_lights_works', PRE + 'brake_scoops': PRE + 'brake_scoops_works'}, open(OUT + '/configuration.json', 'w'), indent=1)
    n = {f: sum(len(q[0]) for q in g.values()) for f, g in M.items()}; json.dump({'triangles': n}, open(OUT + '/triangles.json', 'w'), indent=1); [print('%-46s %5d' % a) for a in n.items()]; print('matieres', ms, '| sommets', nv); connus = set(json.load(open(R + '/3D/montage_ext/cherrier_rally2_panels.materials.json'))) | j | {'vivace'}; print('matieres venues d ailleurs :', set(ms) - connus)
    print(sum(os.path.getsize(OUT + '/' + q) for q in os.listdir(OUT))//1024, 'Ko')
