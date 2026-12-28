# Baie moteur -> fichiers du jeu, dans Mod/ : modele .dae, matiere, textures, pieces a nous (radiateur, baie).   python Outils/baie_jeu.py
import os, sys, json, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from baie_ensembles import GROUPES
R = os.path.join(I, '..'); OUT = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); MA = 'cherrier_rally2_engine_bay'; PRE = 'cherrier_rally2_'
D = np.load(os.path.join(R, '3D', 'moteur_rally2_final.npz')); G = {}
for k in [k[:-2] for k in D.files if k.endswith('|p')]:
    e = D[k + '|e']
    for g in np.unique(e): m = np.repeat(e == g, 3); G.setdefault(str(g), []).append([D[k + '|' + c][m] for c in 'pnu'])
G = {g: [np.concatenate(x) for x in zip(*L)] for g, L in G.items()}; assert set(G) == set(GROUPES), set(G) ^ set(GROUPES)
PIV = {'radfan': (.005, -1.876, .556)}                                                   # le ventilateur tourne autour de son moyeu
fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel()); g_ = n_ = ''; tot = som = 0
for g, (P, N, U) in sorted(G.items()):
    c = np.array(PIV.get(g, (0, 0, 0))); X = np.round(np.hstack((P - c, N, U)), 5) + 0.; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); f = PRE + g; tot += len(P)//3; som += len(V); assert np.isfinite(V).all() and U.min() >= 0 and U.max() <= 1
    g_ += '<geometry id="%s-mesh" name="%s"><mesh>\n' % (f, f)
    for sid, a, nm in (('pos', V[:, :3], 'XYZ'), ('nor', V[:, 3:6], 'XYZ'), ('uv', V[:, 6:], 'ST')): g_ += '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
    g_ += '<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/><p>%s</p></triangles>\n</mesh></geometry>\n' % (f, f, MA, len(i)//3, f, f, f, ' '.join(map(str, i)))
    n_ += '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 %g 0 1 0 %g 0 0 1 %g 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common><instance_material symbol="%s-material" target="#%s-material"/></technique_common></bind_material></instance_geometry></node>\n' % (f, f, *c, f, f, MA, MA)
    print('%-30s %5d triangles %5d points' % (f, len(P)//3, len(V)))
open(os.path.join(OUT, 'cherrier_rally2_engine_bay.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-26T00:00:00</created><modified>2026-12-26T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects><effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.6 0.6 0.6 1</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>\n<library_materials><material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material></library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (MA, MA, MA, MA, g_, n_))
print('total', tot, 'triangles', som, 'points')
T = {'baseColorMap': 'b.color', 'normalMap': 'nm.normal', 'roughnessMap': 'r.data', 'metallicMap': 'm.data', 'ambientOcclusionMap': 'ao.data'}; st = {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True}
for k, s in T.items(): f = 'cherrier_rally2_engine_%s.png' % s; shutil.copyfile(os.path.join(R, '3D', 'textures_moteur', f), os.path.join(OUT, f)); st[k] = '/vehicles/vivace/' + f
json.dump({MA: {'name': MA, 'mapTo': MA, 'class': 'Material', 'persistentId': '6d1f0f52-7c1e-4b0a-9a0e-2a7c5f0e9b11', 'Stages': [st, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}}, open(os.path.join(OUT, 'cherrier_rally2_engine_bay.materials.json'), 'w', newline='\n'), indent=2)
# pieces a nous : memes noeuds et memes valeurs que celles du jeu, seul l'habillage change
S = {}
for f in ('vivace_radiator', 'vivace_suspension_F', 'vivace_transfercase', 'vivace_body'): S.update(jb.parse(open(os.path.join(OFF, f + '.jbeam'), encoding='utf8').read()))
def piece(src, nom, **k): d = copy.deepcopy(S[src]); d['information'].update({'authors': 'Raceware (from BeamNG parts)', 'name': nom}); d.update(k); return {c: v for c, v in d.items() if v is not None}          # baie : dans l'emplacement de la barre anti-rapprochement, sans sa poutre (la Skoda n'en a pas)
def fx(*L): return [['mesh', '[group]:', 'nonFlexMaterials']] + [[PRE + g, GROUPES[g]] for g in L]
r = piece('vivace_radiator_ultra', 'Rally2 Radiator', flexbodies=fx('radiator')); a, b = r['props'][:2]; b = copy.deepcopy(b); b[1] = PRE + 'radfan'; r['props'] = [a, b]
t = piece('vivace_transfer_case_AWD_rally', 'Rally2 Transfer Case'); t['flexbodies'] = [q for q in t['flexbodies'] if not (isinstance(q, list) and q[0] == 'vivace_transfercase')]
c = piece('vivace_body', 'Rally2 Body'); n = len(c['flexbodies']); c['flexbodies'] = [q for q in c['flexbodies'] if not (isinstance(q, list) and 'vivace_engbay' in str(q[0]))]; assert len(c['flexbodies']) == n - 1   # caisse du jeu, sans son decor de baie moteur
P_ = {'vivace_body_rally2': c, 'vivace_radiator_rally2': r, 'vivace_enginebay_rally2': piece('vivace_strut_bar', 'Rally2 Engine Bay', flexbodies=fx('enginebay', 'hoses'), beams=None), 'vivace_transfer_case_AWD_rally2': t}; L = ['{']
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
for k, d in P_.items():
    L.append('%s: {' % json.dumps(k))
    for c, v in net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
    L.append('},')
open(os.path.join(OUT, 'vivace_rally2_enginebay.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n'); print('pieces :', list(P_))
