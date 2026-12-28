# Pneu neige -> fichiers du jeu, dans 3D/montage_pneus_neige/ seulement (jamais dans Mod/).   python Outils/neige_jeu.py   apres neige_modele.py et neige_textures.py ; puis neige_config.py <copie>
# Physique : pneu terre du jeu tire_F/R_205_65_15_rally recopie (memes points, poutres, largeur, raideurs, emplacement) ; seuls l'adherence, le rayon (-2 mm), la masse des clous, le nom et le maillage changent.
import os, sys, json, uuid, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_export as EX, ext_rampe_jeu as ER; R = I + '/../'; OUT = R + '3D/montage_pneus_neige'; PRE = 'cherrier_rally2_tire_snow'; os.makedirs(OUT, exist_ok=True)
CLOUS, G_CLOU = 384, .00275                                                                    # 4 g au plus (reglement Suede 2025) ; 2,75 g suppose
PNEU = {W: 'tire_%s_205_65_15_cherrier_rally2_snow' % W for W in 'FR'}; ACCROCHE = 1.15          # valeur de base du reglage « Stud Grip »
# Pneu terre du jeu : 1.0 / 1.05 / tread .75 / noLoad 1.255 / pente 5.1e-5 / fullLoad .55 / softness 1.0 / stribeck 1.5
# treadCoef 1 : maximum, se multiplie par la rugosite du sol (neige .55 a .65, glace .5, asphalte 0) = seul levier qui aide la neige sans aider la route.
# noLoad et pente : meme adherence que le pneu terre a 825 N par point, mais elle tombe plus vite en surcharge, comme les pneus tout-terrain du jeu (1.28 a 1.42, .00012) : la route charge plus les roues exterieures que la neige.
def reglage(W): v = '$cr2_studgrip_' + W; return {'frictionCoef': v, 'slidingFrictionCoef': '$=%s*1.087' % v, 'stribeckExponent': 1.75, 'stribeckVelMult': 1.3, 'treadCoef': 1.0, 'noLoadCoef': 1.337, 'loadSensitivitySlope': .00015, 'fullLoadCoef': .5, 'softnessCoef': .7}
def pieces():
    X = jb.load_parts([R + 'Voiture du jeu']); D = {}
    for W, mot in (('F', 'Front'), ('R', 'Rear')):
        d = {k: v for k, v in copy.deepcopy(X['tire_%s_205_65_15_rally' % W]).items() if k[0] != '_'}; d['information'] = {'authors': 'Raceware', 'name': '205/65R15 Gripall ForesTRAC-S384 Studded Snow %s Tires' % mot, 'value': 420}
        for r in d['flexbodies'][1:]: r[0] = PRE + r[0][-2:]; r[3]['scale'] = {'x': 1, 'y': 1, 'z': 1}
        d['variables'].append(['$cr2_studgrip_' + W, 'range', '', 'Wheels', ACCROCHE, .9, 1.5, 'Stud Grip', 'Studded tire grip multiplier. The real target is gravel-like grip on packed snow. Also affects asphalt.', {'subCategory': mot, 'stepDis': .01}])
        q = reglage(W); vus = set()
        for r in d['pressureWheels'][1:]:
            for k in list(r):
                if k in q: r[k] = q[k]; vus.add(k)
                if k == 'radius': r[k] = .324                                                  # 648 mm, Hankook 160/650R15 (pneu terre du jeu : 652) ; 331 mm au bout des clous
                if k == 'nodeWeight': r[k] = round(r[k] + CLOUS*G_CLOU/32, 4)                   # 2 x 16 points de bande
        reste = {k: v for k, v in q.items() if k not in vus}; d['pressureWheels'] += [{k: v} for k, v in reste.items()]; D[PNEU[W]] = d
    return D
def secours(D):                                                                                # une et deux roues de secours neige : meme piece que coffre_options.py, avec notre pneu
    import coffre_options as K; S = {}; j = json.load(open(R + '3D/montage_jantes/configuration.json'))['gravel']['wheel_R_5']; J = jb.load_parts([R + '3D/montage_jantes'])[j]; m = J['flexbodies'][1][0]
    K.ROUES['gravel'] = [(m, (1, 1, 1)), (PRE + '_L', (1, 1, 1))]; K.MASSE['gravel'] = round(K.MASSE['gravel'] + CLOUS*G_CLOU, 3)
    for n, nom in ((1, 'cherrier_rally2_boot_1_spare_snow'), (2, 'cherrier_rally2_boot_2_spares_snow')): d = K.coffre(n, 'gravel'); d['information']['name'] = d['information']['name'].replace('Gravel 7x15', 'Studded Snow 7x15'); S[nom] = d
    return S
if __name__ == '__main__':
    M = {}
    for s in 'LR': B = np.load(R + '3D/neige_%s.npz' % s); P, N, U = [B[k].astype(float) for k in 'pnu']; M[PRE + '_' + s] = {PRE: [P, N, U, U]}
    ms, nv = EX.dae(M, OUT + '/cherrier_rally2_tires_snow.dae'); T = R + '3D/textures_neige/'; [shutil.copyfile(T + q, OUT + '/' + q) for q in os.listdir(T)]; t = lambda q: '/vehicles/vivace/%s_%s.png' % (PRE, q)
    json.dump({PRE: {'name': PRE, 'mapTo': PRE, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + PRE)), 'Stages': [{'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'metallicMap': t('m.data'), 'ambientOcclusionMap': t('ao.data')}, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5}}, open(OUT + '/cherrier_rally2_tires_snow.materials.json', 'w', newline='\n'), indent=2)
    D = pieces(); ER.ecrit({**D, **secours(D)}, OUT + '/vivace_rally2_tires_snow.jbeam')
    # les deux configurations actuelles gardent leur pneu et leur roue de secours : sans ces lignes, montage.py prendrait tout seul la premiere piece nouvelle de l'emplacement
    json.dump({'gravel': {**{'tire_%s_15x7' % W: 'tire_%s_205_65_15_rally' % W for W in 'FR'}, 'vivace_trunk_load': 'vivace_spare_rally2_gravel'}, 'asphalt': {'vivace_trunk_load': 'vivace_spare_rally2_asphalt'}}, open(OUT + '/configuration.json', 'w'), indent=1)
    n = {k: len(g[PRE][0]) for k, g in M.items()}; json.dump({'triangles': n}, open(OUT + '/triangles.json', 'w'), indent=1); print(n, 'sommets', nv, 'matieres', ms, '| pieces', list(D))
