# Jantes terre et asphalte -> fichiers du jeu, dans 3D/montage_jantes/ seulement (jamais dans Mod/).   python Outils/jantes_jeu.py   apres jantes.py et jantes_textures.py
# Physique : pieces du jeu recopiees telles quelles (points, poutres, rayon, largeur, deport, raideurs, emplacement du pneu) ; seuls le nom et le maillage changent.
# Meme origine que les jantes du jeu (centre de roue) : meme pose. A droite, demi-tour autour de z comme le jeu : pas de miroir, donc texte a l'endroit.
import os, sys, json, uuid, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_export as EX, ext_rampe_jeu as ER; R = I + '/../'; OUT = R + '3D/montage_jantes'; PRE = 'cherrier_rally2_wheel_'; os.makedirs(OUT, exist_ok=True)
J = {'gravel': ('terre', 'wheel_27a_15x7', '15x7', 'Cherrier Rally 12-Hole Gravel'), 'tarmac': ('asphalte', 'wheel_11a_18x8', '18x8', 'Cherrier Rally 10-Spoke Asphalt')}
def nom(s, W): return 'wheel_cherrier_rally2_%s_%s_%s' % (s, J[s][2], W)
def pieces():
    X = jb.load_parts([R + 'Voiture du jeu']); D = {}
    for s, (f, src, t, n) in J.items():
        for W, mot in (('F', 'Front'), ('R', 'Rear')):
            d = {k: v for k, v in copy.deepcopy(X['%s_%s' % (src, W)]).items() if k[0] != '_'}; d['information'] = {'authors': 'Raceware', 'name': '%s %s %s Wheels' % (t, n, mot), 'value': 1400 if s == 'tarmac' else 1100}
            fx = [r for r in d['flexbodies'][1:]]; assert len(fx) == 2 and all(r[0] == src for r in fx)
            for r in fx: r[0] = PRE + s; r[3]['scale'] = {'x': 1, 'y': 1, 'z': 1}
            D[nom(s, W)] = d
    return D
if __name__ == '__main__':
    M = {}; mt = {}
    for s, (f, *_) in J.items(): B = np.load(R + '3D/jante_%s.npz' % f); P, N, U = [B[k].astype(float) for k in 'pnu']; M[PRE + s] = {PRE + s: [P, N, U, U]}
    ms, nv = EX.dae(M, OUT + '/cherrier_rally2_wheels.dae'); T = R + '3D/textures_jantes/'; [shutil.copyfile(T + q, OUT + '/' + q) for q in os.listdir(T) if q.startswith(PRE)]
    for s in J:
        n = PRE + s; t = lambda q: '/vehicles/vivace/%s_%s.png' % (n, q)
        mt[n] = {'name': n, 'mapTo': n, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + n)), 'Stages': [{'metallicFactor': 0, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data')}, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5}
    json.dump(mt, open(OUT + '/cherrier_rally2_wheels.materials.json', 'w', newline='\n'), indent=2); 
    if '--jbeam' in sys.argv or not os.path.exists(OUT + '/vivace_rally2_wheels.jbeam'): ER.ecrit(pieces(), OUT + '/vivace_rally2_wheels.jbeam')      # le JBeam des roues appartient a la session Physique : pas reecrit sans --jbeam
    json.dump({c: {'wheel_%s_5' % W: nom(s, W) for W in 'FR'} for c, s in (('gravel', 'gravel'), ('asphalt', 'tarmac'))}, open(OUT + '/configuration.json', 'w'), indent=1); n = {k: len(q[0]) for k, g in M.items() for q in g.values()}; json.dump({'triangles': n}, open(OUT + '/triangles.json', 'w'), indent=1); print(n, 'sommets', nv, 'matieres', ms)
