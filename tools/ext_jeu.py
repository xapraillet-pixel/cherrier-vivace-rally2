# Exterieur -> fichiers du jeu, dans Mod/ : modele .dae, matiere, planche de textures, piece vivace_rally2_exterior.jbeam.   python Outils/ext_jeu.py
# Aileron : 12 noeuds au lieu de 22. Raideurs, amortissement, plis et rupture = ceux de l'aileron rallye du jeu (vivace_spoiler_rally).
import os, sys, json, shutil, uuid, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_aileron as A, dessous_jeu as DJ
R = os.path.join(I, '..'); OUT = DJ.OUT; PRE = DJ.PRE; NOM = PRE + 'rear_wing'; MAT = PRE + 'exterior'; KB = 301000; PORTANCE = 181.                          # meme appui que l'aileron precedent (241 N a 150 km/h, mesure_aero.py)
def physique():
    xb, xt = A.XB, A.DEMI; q = lambda x, s: [round(float(v), 3) for v in A.dessus(x, s)]; N = [['id', 'posX', 'posY', 'posZ'], {'collision': True}, {'selfCollision': True}, {'nodeMaterial': '|NM_PLASTIC'}, {'frictionCoef': .5}, {'group': 'cherrier_rally2_rear_wing'}, {'nodeWeight': .36}]
    for c, s in (('r', -1), ('l', 1)):
        for n, x, t in (('cwg1' + c, xb, .03), ('cwg2' + c, xb, 1.), ('cwg1' + 2*c, xt, .03), ('cwg2' + 2*c, xt, 1.)): N.append([n, round(s*x, 3), *q(x, t)])
        a = q(xt, 0); N.append(['cwg3' + 2*c, round(s*(xt + .012), 3), round(a[0] + .11, 3), round(a[1] - .055, 3)]); N.append(['cwg4' + c, round(s*xb, 3), 1.605, 1.345, {'selfCollision': False}])
    N.append({'group': ''}); B = [['id1:', 'id2:'], {'beamType': '|NORMAL', 'beamLongBound': 1.0, 'beamShortBound': 1.0}, {'beamSpring': 301000, 'beamDamp': 40}, {'beamDeform': 6000, 'beamStrength': 55000}, {'deformLimitExpansion': 1.2}]
    def deux(l): return [[a.replace('*', c), b.replace('*', c)] for c in 'rl' for a, b in l]
    B += [['cwg1r', 'cwg1l'], ['cwg2r', 'cwg2l'], ['cwg4r', 'cwg4l']] + deux([('cwg1*', 'cwg2*'), ('cwg1**', 'cwg2**'), ('cwg1*', 'cwg1**'), ('cwg2*', 'cwg2**'), ('cwg4*', 'cwg1*'), ('cwg4*', 'cwg2*'), ('cwg3**', 'cwg1**'), ('cwg3**', 'cwg2**')])
    B += [{'beamDeform': 3000, 'beamStrength': 55000}, {'deformLimitExpansion': ''}, ['cwg1r', 'cwg2l'], ['cwg1l', 'cwg2r'], ['cwg4r', 'cwg1l'], ['cwg4l', 'cwg1r'], ['cwg4r', 'cwg2l'], ['cwg4l', 'cwg2r']] + deux([('cwg1*', 'cwg2**'), ('cwg2*', 'cwg1**'), ('cwg3**', 'cwg1*'), ('cwg3**', 'cwg2*'), ('cwg4*', 'cwg1**'), ('cwg4*', 'cwg2**'), ('cwg4*', 'cwg3**')])
    for c in 'rl':
        # huit attaches par cote au lieu de 17 : avec 17 a 8 kN l'aileron ne partait jamais au choc (essai en jeu). Dans un breakGroup, la premiere qui casse libere tout le cote
        B += [{'beamSpring': KB, 'beamDamp': 30}, {'beamDeform': 1800, 'beamStrength': 4500}, {'breakGroup': 'spoiler_' + c.upper()}] + [['cwg4' + c, 't1'], ['cwg4' + c, 't1' + c], ['cwg1' + c, 't2'], ['cwg1' + c, 't2' + c]] + [{'beamSpring': 101000, 'beamDamp': 20}, {'beamDeform': 1200, 'beamStrength': 3500}, ['cwg2' + c, 't3' + c], ['cwg2' + c, 't2' + c], ['cwg1' + 2*c, 't2' + c], ['cwg3' + 2*c, 't3' + c]]
    B += [{'breakGroup': ''}, {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1.0, 'beamShortBound': 1.0}, {'deformLimitExpansion': 1.2}]; L = {'liftCoef': PORTANCE, 'stallAngle': .35}
    T = [['id1:', 'id2:', 'id3:'], {'group': 'cherrier_rally2_rear_wing'}, {'dragCoef': 42.5}] + [t + [dict(L)] for t in (['cwg2rr', 'cwg1rr', 'cwg2r'], ['cwg2r', 'cwg1rr', 'cwg1r'], ['cwg2r', 'cwg1r', 'cwg2l'], ['cwg2l', 'cwg1r', 'cwg1l'], ['cwg2l', 'cwg1l', 'cwg1ll'], ['cwg1ll', 'cwg2ll', 'cwg2l'])]
    T += [{'dragCoef': 34}, ['cwg2rr', 'cwg3rr', 'cwg1rr'], ['cwg2ll', 'cwg1ll', 'cwg3ll'], {'group': ''}]
    return {'vivace_spoiler_works_rally2': {'information': {'authors': 'Raceware', 'name': 'Rally2 Works Rear Wing', 'value': 2900}, 'slotType': 'vivace_spoiler', 'flexbodies': [['mesh', '[group]:', 'nonFlexMaterials'], [NOM, ['cherrier_rally2_rear_wing']]], 'nodes': N, 'beams': B, 'triangles': T}}
def ecrit(D):
    L = ['{']
    for n, d in D.items():
        L.append('"%s": {' % n)
        for c, v in DJ.net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
        L.append('},')
    open(os.path.join(OUT, 'vivace_rally2_exterior.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n')
def uv_peinture(P):                                                                      # plaques peintes : couleur et livree prises au coin du becquet, juste devant ; elles ne peuvent donc pas jurer avec lui
    Z = np.load('D:/rallye2_livree/scene.npz'); k = next(k[:-1] for k in Z.files if '|vivace_tailgate_spoiler|vivace|' in k and k.endswith('p')); p, n, u, v = [Z[k + c].reshape(-1, 3, d) for c, d in (('p', 3), ('n', 3), ('u', 2), ('v', 2))]; U, V = np.zeros(P.shape[:2] + (2,)), np.zeros(P.shape[:2] + (2,)); o = np.asarray(Image.open(R + '/Voiture du jeu/vehicles/vivace/vivace_main_o.data.dds').convert('L'))
    for s in (1, -1):
        c = p.mean(1); d = np.linalg.norm(c - [s*.52, 1.50, 1.335], axis=1); d[(n.mean(1)[:, 2] < .8)] = 9; i = d.argmin(); m = P[..., 0].mean(1)*s > 0; e = (P[m][..., 1:] - P[m][..., 1:].mean((0, 1)))/.25
        for W, w in ((U, u), (V, v)): W[m] = w[i].mean(0) + (e[..., :1]*(w[i, 1] - w[i, 0]) + e[..., 1:]*(w[i, 2] - w[i, 0]))*.12
        q = u[i].mean(0) % 1; print('peinture cote', s, 'uv', u[i].mean(0).round(3), 'livree', v[i].mean(0).round(3), 'opacite de la texture', o[int((1 - q[1])*(len(o) - 1)), int(q[0]*(o.shape[1] - 1))])
    return U, V
def modele():
    G = A.modele(); G['peinture'][2:] = uv_peinture(G['peinture'][0]); M = {'carbon': MAT, 'peinture': 'vivace'}; fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel()); X = {k: np.round(np.concatenate([np.asarray(a, float).reshape(-1, a.shape[-1]) for a in v], 1), 5) + 0. for k, v in G.items()}
    V, i = np.unique(np.concatenate(list(X.values())), axis=0, return_inverse=True); i = i.ravel(); f = NOM; assert np.isfinite(V).all(); assert X['carbon'][:, 6:8].min() >= 0 and X['carbon'][:, 6:8].max() <= 1
    src = lambda sid, a, nm: '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm)); tri = ins = ''; a = 0
    for k, x in X.items(): j = i[a:a + len(x)]; a += len(x); tri += '<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/><input semantic="TEXCOORD" source="#%s-uv2" offset="0" set="1"/><p>%s</p></triangles>\n' % (M[k], len(j)//3, f, f, f, f, ' '.join(map(str, j))); ins += '<instance_material symbol="%s-material" target="#%s-material"/>' % (M[k], M[k])
    C = ''.join('<effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.2 0.2 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect>' % m for m in M.values()); M_ = ''.join('<material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material>' % (m, m, m) for m in M.values())
    g = '<geometry id="%s-mesh" name="%s"><mesh>\n%s%s%s%s<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n%s</mesh></geometry>\n' % (f, f, src('pos', V[:, :3], 'XYZ'), src('nor', V[:, 3:6], 'XYZ'), src('uv', V[:, 6:8], 'ST'), src('uv2', V[:, 8:], 'ST'), f, f, tri); n = '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common>%s</technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, ins)
    open(os.path.join(OUT, MAT + '.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-27T00:00:00</created><modified>2026-12-27T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (C, M_, g, n)); print(f, sum(map(len, X.values()))//3, 'triangles', len(V), 'points')
    t = lambda s: '/vehicles/vivace/%s.png' % s; TX = os.path.join(R, '3D', 'textures_ext'); [shutil.copyfile(os.path.join(TX, q), os.path.join(OUT, q)) for q in os.listdir(TX)]; mm, kc, kn = 32, .0240, .8; e = round(1000/mm, 3)                       # carbone : memes valeurs que l'habitacle (hab_modele.DETAILS)
    st = {'baseColorMap': t(MAT + '_b.color'), 'normalMap': t(MAT + '_nm.normal'), 'roughnessMap': t(MAT + '_r.data'), 'metallicFactor': 0, 'roughnessFactor': 1, 'pixelSpecular': True, 'detailMap': t(PRE + 'detail_carbon_b.data'), 'detailMapUseUV': 1, 'detailBaseColorMapStrength': kc, 'detailNormalMap': t(PRE + 'detail_carbon_nm.normal'), 'normalDetailMapUseUV': 1, 'detailNormalMapStrength': kn, 'detailScale': [e, e]}
    json.dump({MAT: {'name': MAT, 'mapTo': MAT, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + MAT)), 'Stages': [st, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}}, open(os.path.join(OUT, MAT + '.materials.json'), 'w', newline='\n'), indent=2)
if __name__ == '__main__':
    D = physique(); ecrit(D); d = next(iter(D.values())); print('noeuds', sum(isinstance(r, list) for r in d['nodes']) - 1, 'poutres', sum(isinstance(r, list) for r in d['beams']) - 1)
    if 'physique' not in sys.argv: modele()
