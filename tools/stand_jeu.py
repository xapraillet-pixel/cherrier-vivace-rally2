# Chandelles d'assistance -> piece du jeu (emplacement optionnel, vide par defaut). Positions : 3D/points_levage.json.   python Outils/stand_jeu.py [dossier]      Suite : stand_essai.py
import os, sys, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_stand as H; L = {p['name']: p['mouth'] for p in json.load(open(I + '/../3D/points_levage.json'))['points']}
JEU_ = .018; MASSE = 4.66; PRE = 'cherrier_rally2_stand'; NOM = {'front_left': 'FL', 'front_right': 'FR', 'rear_left': 'RL', 'rear_right': 'RR'}
LOC = {'b1': (.004, -.185, -H.SOL + .001), 'b2': (.004, .185, -H.SOL + .001), 'b3': (.056, -.185, -H.SOL + .001), 'b4': (.056, .185, -H.SOL + .001), 't': (.030, 0, 0), 'p': (-.080, 0, 0)}
# points solides de la caisse : la broche (p) porte, le haut (t) empeche de pivoter
FIX = {'F': [('p', ('f1%s', 'f2%s', 'f5%s', 'f1%o')), ('t', ('f1%s', 'f2%s', 'f5%s'))], 'R': [('p', ('f4%s', 'f3%s', 'f9%s', 'f4%o')), ('t', ('f4%s', 'f3%s', 'f9%s'))]}
def piece(k=dict(interne=(900000, 60), fixe=(700000, 80), pli=60000, casse=30000)):
    N, B, F = [], [], []
    for n, m in L.items():
        g = 1 if m[0] > 0 else -1; c = 'l' if g > 0 else 'r'; e = NOM[n].lower(); o = np.array([m[0] + g*JEU_, m[1], m[2]]); G = PRE + '_' + NOM[n]; id_ = lambda q: 'cr2sd%s_%s' % (e, q)
        N.append({'group': G}); N += [[id_(q)] + [round(float(v), 4) for v in o + np.array(P)*[g, g, 1]] for q, P in LOC.items()]
        q = list(LOC); B += [{'beamSpring': k['interne'][0], 'beamDamp': k['interne'][1]}, {'beamDeform': k['pli'], 'beamStrength': 'FLT_MAX'}, {'breakGroup': ''}] + [[id_(a), id_(b)] for i, a in enumerate(q) for b in q[i+1:]]
        B += [{'beamSpring': k['fixe'][0], 'beamDamp': k['fixe'][1]}, {'beamDeform': k['pli'], 'beamStrength': k['casse']}, {'breakGroup': G}] + [[id_(a), f.replace('%s', c*2).replace('%o', c)] for a, fs in FIX[n[0].upper()] for f in fs]
        F.append([PRE, [G], [], {'pos': {'x': round(float(o[0]), 4), 'y': m[1], 'z': m[2]}, 'rot': {'x': 0, 'y': 0, 'z': 0 if g > 0 else 180}, 'scale': {'x': 1, 'y': 1, 'z': 1}}])
    return {PRE + 's': {'information': {'authors': 'Raceware', 'name': 'Service Stands', 'value': 295}, 'slotType': PRE + 's', 'flexbodies': [['mesh', '[group]:', 'nonFlexMaterials']] + F,
        'nodes': [['id', 'posX', 'posY', 'posZ'], {'frictionCoef': .6}, {'nodeMaterial': '|NM_METAL'}, {'collision': True}, {'selfCollision': False}, {'nodeWeight': round(MASSE/len(LOC), 4)}] + N + [{'group': ''}],
        'beams': [['id1:', 'id2:'], {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}] + B + [{'breakGroup': ''}]}}
def ecrire(P, f):
    def bloc(v, n):
        t = '    '*n
        if isinstance(v, dict) and n < 2: return '{\n' + ',\n'.join('%s    %s: %s' % (t, json.dumps(a), bloc(b, n + 1)) for a, b in v.items()) + '\n' + t + '}'
        if isinstance(v, list): return '[\n' + '\n'.join('%s    %s,' % (t, json.dumps(b)) for b in v) + '\n' + t + ']'
        return json.dumps(v)
    open(f, 'w', newline='\n').write(bloc(P, 0) + '\n')
def modele(D):                                                                           # maillage, matiere et textures
    import shutil; Q = np.load('D:/rallye2_hab/stand_leger.npz'); f = PRE; mt = PRE + 's'; X = np.round(np.hstack((Q['p'].reshape(-1, 3), Q['n'].reshape(-1, 3), Q['u'].reshape(-1, 2))), 5) + 0.; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in a.ravel()); g = ''
    for s, a, n in (('pos', V[:, :3], 'XYZ'), ('nor', V[:, 3:6], 'XYZ'), ('uv0', V[:, 6:8], 'ST')): g += '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, s, f, s, a.size, fm(a), f, s, len(a), len(n), ''.join('<param name="%s" type="float"/>' % q for q in n))
    g += '<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv0" offset="0" set="0"/><p>%s</p></triangles>\n' % (f, f, mt, len(i)//3, f, f, f, ' '.join(map(str, i)))
    open(D + '/' + mt + '.dae', 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-27T00:00:00</created><modified>2026-12-27T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects><effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.6 0.6 0.6 1</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>\n<library_materials><material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material></library_materials>\n<library_geometries><geometry id="%s-mesh" name="%s"><mesh>\n%s</mesh></geometry></library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene"><node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common><instance_material symbol="%s-material" target="#%s-material"/></technique_common></bind_material></instance_geometry></node></visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (mt, mt, mt, mt, f, f, g, f, f, f, f, mt, mt))
    J = json.load(open(I + '/../Mod/cherrier_rally2/vehicles/vivace/cherrier_rally2_cockpit.materials.json'))['cherrier_rally2_tools']; t = json.dumps(J).replace('cherrier_rally2_tools', mt); J = json.loads(t); import uuid; J['persistentId'] = str(uuid.uuid5(uuid.NAMESPACE_DNS, mt)); json.dump({mt: J}, open(D + '/' + mt + '.materials.json', 'w'), indent=2)
    for s in ('b.color', 'nm.normal', 'r.data', 'm.data', 'ao.data'): shutil.copyfile(I + '/../3D/textures_stand/%s_%s.png' % (mt, s), D + '/%s_%s.png' % (mt, s))
    print('modele', len(i)//3, 'triangles', len(V), 'points')
if __name__ == '__main__': D = sys.argv[1] if len(sys.argv) > 1 else 'D:/rallye2_sangles/mod'; os.makedirs(D, exist_ok=True); P = piece(); modele(D); ecrire(P, D + '/vivace_rally2_stands.jbeam'); q = P[PRE + 's']; print(sum(isinstance(x, list) for x in q['nodes']) - 1, 'noeuds', sum(isinstance(x, list) for x in q['beams']) - 1, 'poutres')
