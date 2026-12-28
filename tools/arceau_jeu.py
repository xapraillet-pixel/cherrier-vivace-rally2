# Arceau -> fichiers du jeu, dans Mod/ : modele .dae, matiere, textures, piece vivace_rally2_cage.jbeam.   python Outils/arceau_jeu.py
import os, sys, json, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
R = os.path.join(I, '..'); OUT = os.environ.get('SORTIE') or os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); PRE = 'cherrier_rally2_'; PIECE = 'vivace_rollcage_works_rally2'
# ---------------------------------------------------------------- physique : exactement celle de vivace_rollcage (un point de 34 kg, 70 poutres de caisse, pli 30 kN).
# L'essai du 27/12/2026 a montre que notre arceau a 17 points se deformait mal : la caisse porte deja la forme, des points legers en plus la tirent de travers.
def piece():
    d = copy.deepcopy(jb.parse(open(os.path.join(OFF, 'vivace_rollcage.jbeam'), encoding='utf8').read())['vivace_rollcage']); d['information'] = {'authors': 'Raceware (from BeamNG parts)', 'name': 'Rally2 Works Roll Cage', 'value': 16500}
    d['flexbodies'] = [['mesh', '[group]:', 'nonFlexMaterials'], [PRE + 'cage', ['vivace_rollcage', 'vivace_body']]]
    d['slots2'] += [[k, [k], [], k, t] for k, t in (('cherrier_rally2_cabin_kit', 'Cabin Equipment'), ('cherrier_rally2_tools', 'Boot Tools'))]       # pieces de vivace_rally2_cockpit.jbeam
    return d
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    if isinstance(o, float): return round(o, 6)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
def ecrit(d):
    L = ['{', '"%s": {' % PIECE]
    for c, v in net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
    open(os.path.join(OUT, 'vivace_rally2_cage.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['},', '}']) + '\n'); print('piece :', PIECE)
def copie(a, b, demi):                                                                    # cartes de matiere sans dessin fin : 1 024 px, comme les cartes de la voiture du jeu ; couleur et relief restent a 2 048
    if demi:
        from PIL import Image; Image.open(a).resize((1024, 1024), Image.BOX).save(b)
    else: shutil.copyfile(a, b)
def modele():
    global MA, NOM, G
    MA = {'cage': PRE + 'cage'}; NOM = {'cage': 'cage'}; D = np.load(os.path.join(R, '3D', 'arceau_final.npz')); G = {'cage': {'cage': [[np.asarray(D[k[:-1] + c], float).reshape(-1, 3 if c in 'pn' else 2) if c != 'v' else None for c in 'pnuv'] for k in D.files if k.endswith('|p')]}}
    fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel()); g_ = n_ = ''; tot = som = 0
    def src(f, sid, a, nm): return '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
    for p, ms in G.items():
        f = PRE + NOM[p]; L = []; deux = any(x[3] is not None for l in ms.values() for x in l)
        for m, l in ms.items():
            P, N, U = [np.concatenate([x[i] for x in l]) for i in range(3)]; V2 = np.concatenate([x[3] if x[3] is not None else x[2] for x in l]); L.append((m, np.hstack((P, N, U, V2))))
        X = np.round(np.concatenate([x for _, x in L]), 5) + 0.; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); assert np.isfinite(V).all(); tot += len(X)//3; som += len(V); a = 0; tri = ''; ins = ''
        for m, x in L:
            j = i[a:a + len(x)]; a += len(x); assert 0 <= x[:, 6:8].min() and x[:, 6:8].max() <= 1
            tri += '<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/>%s<p>%s</p></triangles>\n' % (MA[m], len(j)//3, f, f, f, '<input semantic="TEXCOORD" source="#%s-uv2" offset="0" set="1"/>' % f if deux else '', ' '.join(map(str, j)))
            ins += '<instance_material symbol="%s-material" target="#%s-material"/>' % (MA[m], MA[m])
        g_ += '<geometry id="%s-mesh" name="%s"><mesh>\n%s%s%s%s<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n%s</mesh></geometry>\n' % (f, f, src(f, 'pos', V[:, :3], 'XYZ'), src(f, 'nor', V[:, 3:6], 'XYZ'), src(f, 'uv', V[:, 6:8], 'ST'), src(f, 'uv2', V[:, 8:], 'ST') if deux else '', f, f, tri)
        n_ += '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common>%s</technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, ins)
        print('%-34s %5d triangles %5d points  %s%s' % (f, len(X)//3, len(V), ', '.join(ms), '  2 UV' if deux else ''))
    C = ''.join('<effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.2 0.2 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect>' % m for m in MA.values()); M_ = ''.join('<material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material>' % (m, m, m) for m in MA.values())
    open(os.path.join(OUT, 'cherrier_rally2_cage.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-26T00:00:00</created><modified>2026-12-26T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (C, M_, g_, n_))
    print('total', tot, 'triangles', som, 'points')
    T = lambda s: '/vehicles/vivace/%scage_%s.png' % (PRE, s); TX = os.path.join(R, '3D', 'textures_arceau')
    for f in sorted(os.listdir(TX)): copie(os.path.join(TX, f), os.path.join(OUT, f), f.endswith(('_m.data.png', '_r.data.png')))
    json.dump({MA['cage']: {'name': MA['cage'], 'mapTo': MA['cage'], 'class': 'Material', 'persistentId': 'b2a4b0c6-0d6e-4c52-9b7e-51d8f1a4c311', 'Stages': [{'baseColorMap': T('b.color'), 'normalMap': T('nm.normal'), 'roughnessMap': T('r.data'), 'metallicMap': T('m.data'), 'ambientOcclusionMap': T('ao.data'), 'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True}, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}}, open(os.path.join(OUT, 'cherrier_rally2_cage.materials.json'), 'w', newline='\n'), indent=2)
if __name__ == '__main__':
    ecrit(piece())
    if 'physique' not in sys.argv: modele()
