# Freins -> fichiers du jeu, dans 3D/montage_freins/ seulement (jamais dans Mod/).   python Outils/freins_jeu.py   apres freins.py, freins_cuisson.py, freins_textures.py
# Physique : les valeurs des freins deja montes (pieces du jeu et asphalte du mod) sont lues et recopiees telles quelles ; seuls les modeles et la table de rougeoiement changent.
import os, sys, json, uuid, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_export as EX, ext_rampe_jeu as ER; R = I + '/../'; OUT = R + '3D/montage_freins'; PRE = 'cherrier_rally2_'; os.makedirs(OUT, exist_ok=True)
MM, MD = PRE + 'brakes', PRE + 'brake_disc'
def maillages():
    M = {}
    for t in ('355', '300'):
        B = np.load(R + '3D/frein_%s.npz' % t)
        for o, n in (('disque', 'brake_disc'), ('bol', 'brake_hub'), ('etrier', 'brake_caliper')):
            m = B['o'] == o; P, N, U, K = B['p'][m].astype(float), B['n'][m].astype(float), B['u'][m].astype(float), B['k'][m]; mt = MD if o == 'disque' else MM; M['%s%s_%s_L' % (PRE, n, t)] = {mt: [P, N, U, U]}
            P2, N2, U2 = (P*(-1, 1, 1))[:, ::-1], (N*(-1, 1, 1))[:, ::-1], U[:, ::-1].copy()                      # cote droit : symetrique, avec le nom remis a l'endroit
            f = K == 'bosse'
            if f.any(): u = B['u'][B['k'] == 'bosse'].reshape(-1, 2); lo, hi = u.min(0), u.max(0); a = 0 if (hi - lo)[0] > (hi - lo)[1] else 1; U2[f, :, a] = lo[a] + hi[a] - U2[f, :, a]
            M['%s%s_%s_R' % (PRE, n, t)] = {mt: [P2, N2, U2, U2]}
    return M
def matieres():
    T = R + '3D/textures_freins/'; [shutil.copyfile(T + q, OUT + '/' + q) for q in os.listdir(T) if q.startswith(MM)]; t = lambda s: '/vehicles/vivace/%s_%s.png' % (MM, s)
    b = {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'metallicMap': t('m.data'), 'ambientOcclusionMap': t('ao.data')}
    g = {**b, 'emissiveFactor': [1, .32, .06], 'emissiveIntensityNits': 3000, 'emissiveMap': t('g.color')}                    # meme intensite que le disque du jeu, orange un peu plus rouge
    J = {n: {'name': n, 'mapTo': n, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + n)), 'Stages': [s, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5} for n, s in ((MM, b), (MD, b), (MD + '_glow', g))}
    json.dump(J, open(OUT + '/%s.materials.json' % MM, 'w', newline='\n'), indent=2); return set(J)
def pieces():
    X = jb.load_parts([R + 'Voiture du jeu']); X.update(jb.load_parts([R + 'Mod/cherrier_rally2/vehicles/vivace'])); D = {}
    for n, src, W, t, nom, val in (('vivace_brake_F_rally2_works_355', 'vivace_brake_F_rally2_asphalt', 'F', '355', 'Rally2 Works Asphalt Front Brakes (355 mm)', 1900), ('vivace_brake_F_rally2_works_300', 'vivace_brake_F_rally', 'F', '300', 'Rally2 Works Gravel Front Brakes (300 mm)', 1500), ('vivace_brake_R_rally2_works_300', 'vivace_brake_R_rally', 'R', '300', 'Rally2 Works Rear Brakes (300 mm)', 1500)):
        s = copy.deepcopy(X[src]); assert set(s) <= {'information', 'slotType', 'slots2', 'flexbodies', 'variables', 'pressureWheels', 'part', '_src', '_file'} or print('cles', set(s)); y = -1.342 if W == 'F' else 1.338; fx = [['mesh', '[group]:', 'nonFlexMaterials']]
        for c, sg in (('R', -1), ('L', 1)):
            po = {'pos': {'x': sg*.7945, 'y': y, 'z': .32}, 'scale': {'x': 1, 'y': 1, 'z': 1}, 'rot': {'x': 0, 'y': 0, 'z': 0}}; ro = ['wheel_' + W + c, 'wheelhub_' + W + c]; hu = ['vivace_hub_F' + c if W == 'F' else 'vivace_hub_R', 'wheelhub_' + W + c]
            fx += [['%sbrake_hub_%s_%s' % (PRE, t, c), ro, [], po], ['%sbrake_disc_%s_%s' % (PRE, t, c), ro, [], {**po, 'materialOverride': [[MD, '%s_%s%s' % (MD, W, c)]]}], ['%sbrake_caliper_%s_%s' % (PRE, t, c), hu, [], po]]
        d = {'information': {'authors': 'Raceware', 'name': nom, 'value': val}, 'slotType': s['slotType'], 'slots2': s['slots2'], 'flexbodies': fx}
        if 'variables' in s: d['variables'] = s['variables']
        d['glowMap'] = {'%s_%s%s' % (MD, W, c): {'simpleFunction': {'brakeGlow_%s%s' % (W, c): 1}, 'off': MD, 'on': MD + '_glow', 'materialEmissiveScaling': {'on_max': 1.0}} for c in 'RL'}; d['pressureWheels'] = s['pressureWheels']; D[n] = d
    return D
if __name__ == '__main__':
    M = maillages(); ms, nv = EX.dae(M, OUT + '/%s.dae' % MM); J = matieres(); D = pieces(); ER.ecrit(D, OUT + '/vivace_rally2_brakes.jbeam'); n = {f: sum(len(q[0]) for q in g.values()) for f, g in M.items()}; q = lambda t: 2*sum(v for k, v in n.items() if '_%s_L' % t in k)
    json.dump({'triangles': n, 'voiture': {'gravel': 2*q('300'), 'asphalt': q('355') + q('300')}}, open(OUT + '/triangles.json', 'w'), indent=1)
    json.dump({'gravel': {'vivace_brake_F': 'vivace_brake_F_rally2_works_300', 'vivace_brake_R': 'vivace_brake_R_rally2_works_300'}, 'asphalt': {'vivace_brake_F': 'vivace_brake_F_rally2_works_355', 'vivace_brake_R': 'vivace_brake_R_rally2_works_300'}}, open(OUT + '/configuration.json', 'w'), indent=1)
    print(n, 'voiture terre', 2*q('300'), 'asphalte', q('355') + q('300'), '| sommets', nv, '| matieres', ms); assert max(2*q('300'), q('355') + q('300')) <= 4000
