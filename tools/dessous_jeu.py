# Dessous -> fichiers du jeu, dans Mod/ : modele .dae, matiere, textures, pieces vivace_rally2_underbody.jbeam.   python Outils/dessous_jeu.py
import os, sys, json, shutil, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
R = os.path.join(I, '..'); OUT = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); PRE = 'cherrier_rally2_'
Y_ARR = 1.60
# physique : celle des protections deja montees (gen_rally2.py), aucun noeud ni poutre en plus ; changent les modeles, la matiere des zones composite et la derniere rangee arriere
# Boulons : nos toles pesent 70 a 75 % de celles du jeu et leurs poutres sont adoucies d'autant, mais les boulons gardaient la resistance d'origine (pli 12,5 kN, casse 45 kN), donc rien ne lachait.
# Valeurs : dessous_choc.py, reception a 4 m/s apres la suspension = 21,6 kN au plus devant, 11,4 au plancher, 10,2 derriere. Les appuis partent avec le groupe de boulons de leur point (breakGroupType 1), sinon ils repoussent la tole arrachee.
# Essai du pilote d'essai le 28/12/2026 : impossibles a arracher (J8). MONTAGE=1 python Outils/dessous_jeu.py physique ecrit la version plus tendre dans 3D/montage_ext/, sans toucher a Mod/.
TENDRE = {'F': (4200, 10500, .45), 'M': (3400, 8500, .45), 'R': (3400, 8500, .45)}      # pli, rupture (2,5 fois le pli), raideur des boulons seuls
def casse(d, pli, rompt, raide=1.):
    loc = {r[0] for r in d['nodes'][1:] if isinstance(r, list)}; o = {}; G = {}; n = 0
    for r in d['beams'][1:]:
        if isinstance(r, dict):
            if r.get('beamStrength') == 45000: r['beamStrength'] = rompt; n += 1
            if r.get('beamDeform') == 12500: r['beamDeform'] = pli
            o.update(r)
        elif o.get('breakGroup') and (r[0] in loc) != (r[1] in loc): G.setdefault(r[0] if r[0] in loc else r[1], o['breakGroup'])
    o = {}; assert n; X = {r[0]: np.array(r[1:4], float) for r in d['nodes'][1:] if isinstance(r, list)}
    for r in d['beams'][1:]:
        if isinstance(r, dict): o.update(r)
        elif o.get('beamType') == '|SUPPORT':
            k = r[0] if r[0] in loc else r[1]; g = G.get(k) or G[min(G, key=lambda q: np.linalg.norm(X[q] - X[k]))]; r.append({'breakGroup': g, 'breakGroupType': 1})
    if raide != 1.:                                                                       # raideur : seulement les liens casses par les boulons, les appuis gardent la leur
        o, L = {}, d['beams'][:1]
        for r in d['beams'][1:]:
            if isinstance(r, dict): o.update(r); L.append(r); continue
            e = r[-1] if isinstance(r[-1], dict) else {}
            if o.get('beamStrength') == rompt and (r[0] in loc) != (r[1] in loc): r = r + [{'beamSpring': round(o['beamSpring']*raide)}] if not e else [*r[:-1], {**e, 'beamSpring': round(o['beamSpring']*raide)}]
            L.append(r)
        d['beams'] = L
    return d
def pieces():
    B = jb.parse(open(os.path.join(OUT, 'vivace_rally2_body.jbeam'), encoding='utf8').read()); T = jb.parse(open(os.path.join(OFF, 'vivace_fueltank.jbeam'), encoding='utf8').read()); o = {}; U = lambda n: PRE + 'underbody_' + n
    def fait(src, nom, titre, valeur, fb): d = copy.deepcopy(src); d['information'] = {'authors': 'Raceware (from BeamNG parts)', 'name': titre, 'value': valeur}; d['flexbodies'] = [['mesh', '[group]:', 'nonFlexMaterials']] + fb; o[nom] = d
    av, ar = [U('guard_front'), ['vivace_skidplate_F']], [U('guard_rear'), ['vivace_skidplate_R']]; c = lambda n, g: [U(n), [g]]
    F, A_ = B['vivace_skidplate_rally_F_rally2'], B['vivace_skidplate_rally_R_rally2']
    # levre avant et bords exterieurs du plancher en composite : matiere, frottement .5 et sol 'plastic' des caches du jeu (vivace_undertray, etkc_undertray). Tunnel, bandes d'usure et pont restent en metal, donc etincelles la seulement
    M = B['vivace_skidplate_rally_M_rally2']; comp = {'nodeMaterial': '|NM_PLASTIC', 'frictionCoef': .5}
    def matiere(d, noms):
        v = [r for r in d['nodes'] if isinstance(r, list) and r[0] in noms]; assert len(v) == len(noms); [r.append(dict(comp)) for r in v]
    F, M, A_ = [casse(copy.deepcopy(q), *s) for q, s in zip((F, M, A_), TENDRE.values() if os.environ.get('MONTAGE') else ((10000, 25000), (8500, 22000), (8500, 22000)))]; matiere(F, {'skid1l', 'skid1', 'skid1r'}); bords = {'mskid%d%s' % (i, c) for i in range(1, 5) for c in ('ll', 'rr')}; matiere(M, bords)
    t = M['triangles']; cote = [r for r in t if isinstance(r, list) and bords & set(r)]; assert len(cote) == 12; M['triangles'] = [r for r in t if r not in cote] + [{'groundModel': 'plastic'}] + cote + [{'groundModel': 'metal'}]
    n = [r for r in A_['nodes'] if isinstance(r, list) and r[0].startswith('rskid2')]; assert len(n) == 3
    for r in n: r[2] = Y_ARR                                                              # derniere rangee reculee : notre tole depasse celle du jeu vers l'arriere
    fait(F, 'vivace_underguard_F_rally2_gravel', 'Rally2 Works Engine Guard (Gravel, Arm and Hub Shields)', 2100, [av, c('arm_fl', 'vivace_lowerarm_F'), c('arm_fr', 'vivace_lowerarm_F'), c('hub_fl', 'vivace_hub_FL'), c('hub_fr', 'vivace_hub_FR')])
    fait(F, 'vivace_underguard_F_rally2_asphalt', 'Rally2 Works Engine Guard (Asphalt)', 1500, [av])
    fait(M, 'vivace_underguard_M_rally2', 'Rally2 Works Floor and Sill Guard', 2400, [[U('guard_floor'), ['vivace_skidplate_M']]])
    fait(A_, 'vivace_underguard_R_rally2_gravel', 'Rally2 Works Differential Guard (Gravel, Arm Shields)', 1500, [ar, c('arm_rl', 'vivace_lowerarm_R'), c('arm_rr', 'vivace_lowerarm_R')])
    fait(A_, 'vivace_underguard_R_rally2_asphalt', 'Rally2 Works Differential Guard (Asphalt)', 1200, [ar])
    fait(T['vivace_fueltank'], 'vivace_fueltank_works_rally2', 'Rally2 Works Fuel Cell in Composite Shell', 5200, [[U('tank'), ['vivace_body']]])
    r = o['vivace_fueltank_works_rally2']; r['mainTank']['fuelCapacity'] = 82.5; q = next(x for x in r['variables'] if isinstance(x, list) and x[0] == '$fuel'); q[6] = 82.5   # contenance de la Skoda Fabia RS Rally2 (dossier de presse) ; accord du pilote d'essai le 27/12/2026
    return o
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    if isinstance(o, float): return round(o, 6)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
def ecrit(D):
    L = ['{']
    for n, d in D.items():
        L.append('"%s": {' % n)
        for c, v in net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
        L.append('},')
    open(os.path.join(os.path.join(R, '3D', 'montage_ext') if os.environ.get('MONTAGE') else OUT, 'vivace_rally2_underbody.jbeam'), 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n'); print('pieces :', ', '.join(D))
def copie(a, b, demi):                                                                    # cartes de matiere sans dessin fin : 1 024 px, comme les cartes de la voiture du jeu ; couleur et relief restent a 2 048
    if demi:
        from PIL import Image; Image.open(a).resize((1024, 1024), Image.BOX).save(b)
    else: shutil.copyfile(a, b)
def modele():
    global MA, NOM, G
    MA = {'underbody': PRE + 'underbody'}; D = np.load(os.path.join(R, '3D', 'dessous_final.npz')); G = {}
    for k in D.files:
        if k.endswith('|p'): G.setdefault(k.split('|')[1], {}).setdefault('underbody', []).append([np.asarray(D[k[:-1] + c], float).reshape(-1, 3 if c in 'pn' else 2) if c != 'v' else None for c in 'pnuv'])
    NOM = {n: 'underbody_' + n.lower() for n in G}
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
    open(os.path.join(OUT, 'cherrier_rally2_underbody.dae'), 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-26T00:00:00</created><modified>2026-12-26T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (C, M_, g_, n_))
    print('total', tot, 'triangles', som, 'points')
    T = lambda s: '/vehicles/vivace/%sunderbody_%s.png' % (PRE, s); TX = os.path.join(R, '3D', 'textures_dessous')
    for f in sorted(os.listdir(TX)): copie(os.path.join(TX, f), os.path.join(OUT, f), f.endswith(('_ao.data.png', '_m.data.png', '_r.data.png')))
    json.dump({MA['underbody']: {'name': MA['underbody'], 'mapTo': MA['underbody'], 'class': 'Material', 'persistentId': '5f0c7f0a-6c1b-4f7a-9c1d-7e2b93a4d602', 'Stages': [{'baseColorMap': T('b.color'), 'normalMap': T('nm.normal'), 'roughnessMap': T('r.data'), 'metallicMap': T('m.data'), 'ambientOcclusionMap': T('ao.data'), 'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True}, {}, {}, {}], 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}}, open(os.path.join(OUT, 'cherrier_rally2_underbody.materials.json'), 'w', newline='\n'), indent=2)
if __name__ == '__main__':
    ecrit(pieces())
    if 'physique' not in sys.argv and not os.environ.get('MONTAGE'): modele()
