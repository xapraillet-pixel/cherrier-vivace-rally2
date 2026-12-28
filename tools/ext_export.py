# Exterieur -> modele .dae, matieres et textures, dans 3D/montage_ext/ (jamais dans Mod/).   python Outils/ext_export.py   apres ext_uv, ext_cuisson, ext_planche
# Ecrit aussi D:/rallye2_livree/scene_ext.npz : la voiture montee avec ces modeles, pour ext_rendu.py et la livree.
import os, sys, json, uuid, shutil, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_jbeam as X, ext_uv as W, ext_pieces as EP
R = os.path.join(I, '..'); OUT = os.path.join(R, '3D', 'montage_ext'); PRE = 'cherrier_rally2_'; UVP, UVT = np.load(R + '/3D/ext_uv.npz'), np.load(R + '/3D/ext_uv_planche.npz'); MAT = {'peinture': 'vivace', 'noir': PRE + 'trim', 'metal': PRE + 'trim', 'verrou': PRE + 'trim', 'carbon': PRE + 'trim_carbon', 'plexi': PRE + 'window', 'maille': PRE + 'mesh'}
uni = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def attr(k):                                                                              # positions, normales, UV0, UV1 d'un morceau
    P, N, U = W.Z[k]; m = k.split('|')[1]; mt = MAT.get(m)
    if m == 'peinture': return mt, P, N, UVP[k + '|u'], UVP[k + '|v']
    if m == 'miroir':                                                                     # meme sens que les miroirs du jeu : celui de droite est tourne d'un demi-tour
        s = 1 if P[..., 0].mean() > 0 else -1; c = (P.reshape(-1, 3).max(0) + P.reshape(-1, 3).min(0))/2; e = .92/np.ptp(P[..., 0]); u = np.stack((-(P[..., 0] - c[0])*e*s + .5, (P[..., 2] - c[2])*e*s + .5), -1); return ('mirror_CE' if s > 0 else 'mirror_CX'), P, N, u, u
    if m in ('plexi', 'maille'): return mt, P, N, U, U
    if m == 'verrou': q = UVT['verrou']; o, a, b = q[0][0], q[0][1] - q[0][0], q[0][2] - q[0][1]; u = o + U[..., :1]*a + U[..., 1:]*b; return mt, P, N, u, U*.136
    if m == 'carbon': return mt, P, N, UVT[k], U*EP.CARREAU                                # UV1 en metres : la trame de carbone garde sa taille
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ij = np.array([(1, 2), (0, 2), (0, 1)])[abs(n).argmax(1)]; return mt, P, N, UVT[k], np.take_along_axis(P, ij[:, None, :].repeat(3, 1), 2)
def grille_basse():                                                                       # grille basse du jeu, pour les images seulement : en vrai la grille Raceware (3D/montage_calandre) prend sa place
    q = next(q for q in W.G['vivace_bumper_skirt_a_F'] if q[0] == 'vivace_grille'); return ('vivace_grille', *[np.asarray(a, float).reshape(-1, 3, a.shape[-1]) for a in q[1:5]])
def maillages():
    M = {}
    for nom, (src, f) in X.MESH.items():
        L = {}
        for s in src:
            for k in [k for k in W.Z if k.split('|')[0] == s]:
                mt, *q = attr(k)
                if f is not None: g = f(q[0].mean(1)); q = [a[g] for a in q]
                if len(q[0]): L.setdefault(mt, []).append(q)
        M[nom] = {m: [np.concatenate(a) for a in zip(*q)] for m, q in L.items()}
        for m, q in M[nom].items():
            a = np.linalg.norm(np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]), axis=1) > 1e-10; q[:] = [x[a] for x in q]; q[1] = uni(q[1]); assert all(np.isfinite(x).all() for x in q), (nom, m)
            f = np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]); b = (f*q[1].sum(1)).sum(1) < 0
            if b.any(): q[1] = q[1].copy(); q[1][b] = uni(f)[b][:, None]                  # bas de caisse raccourci : quelques faces aplaties gardaient l'ancienne normale
    for f, g in M.items():
        for m in list(g): g[m] = plats(g[m])
        if DEDANS in f and f[len(DEDANS):] in ('bumper_F', 'bumper_R', 'sill_L', 'sill_R'): noircit(g)
        # trappe a essence (ext_trappe.py) retiree le 28/12/2026 : reservoir dans l'habitacle (le pilote d'essai), aucune trappe sur les photos
        if 'wheelhouse_rear' in f: envers(g, PRE + 'trim', slice(None))                      # ecran de passage de roue : d'en dessous on voyait la protection arriere au travers (J8)
        if 'door_R' in f: double(g, 1 if f.endswith('L') else -1)
    return M
DEDANS = PRE
def plats(q):                                                                             # triangles aplatis (moins de 0,2 mm de haut) : le jeu en tirait des traits de 30 cm devant le pare-chocs (J9, essai du 28/12/2026)
    e = np.linalg.norm(q[0] - np.roll(q[0], 1, 1), axis=2).max(1); a = np.linalg.norm(np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]), axis=1); b = a/np.maximum(e, 1e-9) > 2e-4; return [x[b] for x in q]
def uv_noir(n): k = max((k for k in UVT.files if k.startswith('ecran_')), key=lambda k: len(UVT[k])); u = UVT[k]; i = np.abs(np.cross(np.r_['-1,3', (u[:, 1] - u[:, 0]), np.zeros((len(u), 1))], np.r_['-1,3', (u[:, 2] - u[:, 0]), np.zeros((len(u), 1))])[:, 2]).argmax(); return np.tile(u[i].mean(0), (n, 3, 1))
def ajoute(g, q): t = PRE + 'trim'; g[t] = [np.concatenate(a) for a in zip(g[t], q)] if t in g else list(q)
def noircit(g):                                                                           # faces interieures sans place dans la livree : noir de nos pieces, plus la peinture 1 (bandes blanches quand le pare-chocs casse, J10)
    q = g['vivace']; b = (abs(q[3]).max((1, 2)) < .004) if len(q[3]) else np.zeros(0, bool)
    if b.any(): ajoute(g, [q[0][b], q[1][b], uv_noir(b.sum()), q[0][b][..., 1:]]); g['vivace'] = [x[~b] for x in q]
def double(g, s):                                                                         # tole exterieure a une face : porte ouverte on voyait au travers et il ne restait que son rebord (J9, image 6). Envers noir la ou rien ne la double
    q = g['vivace']; c = q[0].mean(1); n = np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]); n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; envers(g, 'vivace', (c[:, 1] > .30) & (c[:, 2] < .88) & (n[:, 0]*s > .02))
def envers(g, m, o):                                                                      # deuxieme face, 1,5 mm derriere, noire
    P = g[m][0][o]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; R_ = (P - n[:, None]*.0015)[:, ::-1]; print('envers : %d triangles' % len(R_)); ajoute(g, [R_, np.repeat(-n[:, None], 3, 1), uv_noir(len(R_)), R_[..., 1:]])
fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in (np.round(np.asarray(a, float), 5) + 0.).ravel())
def geo(f, G):
    X_ = {m: np.round(np.concatenate([a.reshape(-1, a.shape[-1]) for a in q], 1), 5) + 0. for m, q in G.items()}; V, i = np.unique(np.concatenate(list(X_.values())), axis=0, return_inverse=True); i = i.ravel(); tri = ins = ''; a = 0
    src = lambda sid, a, nm: '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, sid, f, sid, a.size, fm(a), f, sid, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
    for m, x in X_.items(): j = i[a:a + len(x)]; a += len(x); tri += '<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/><input semantic="TEXCOORD" source="#%s-uv2" offset="0" set="1"/><p>%s</p></triangles>\n' % (m, len(j)//3, f, f, f, f, ' '.join(map(str, j))); ins += '<instance_material symbol="%s-material" target="#%s-material"/>' % (m, m)
    return '<geometry id="%s-mesh" name="%s"><mesh>\n%s%s%s%s<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n%s</mesh></geometry>\n' % (f, f, src('pos', V[:, :3], 'XYZ'), src('nor', V[:, 3:6], 'XYZ'), src('uv', V[:, 6:8], 'ST'), src('uv2', V[:, 8:], 'ST'), f, f, tri), '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common>%s</technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, ins), len(V)
def dae(M, sortie):
    G = [geo(f, g) for f, g in M.items()]; ms = sorted({m for g in M.values() for m in g}); C = ''.join('<effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.2 0.2 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect>' % m for m in ms); K = ''.join('<material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material>' % (m, m, m) for m in ms)
    open(sortie, 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-27T00:00:00</created><modified>2026-12-27T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects>%s</library_effects>\n<library_materials>%s</library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (C, K, ''.join(g[0] for g in G), ''.join(g[1] for g in G))); return ms, sum(g[2] for g in G)
def matieres():
    t = lambda s: '/vehicles/vivace/%s%s.png' % (PRE, s); T = R + '/3D/textures_trim/'; V = R + '/3D/textures_vitres/' + PRE
    for q in os.listdir(T): shutil.copyfile(T + q, os.path.join(OUT, q))
    a = Image.open(V + 'window_b.color.png'); a.convert('RGB').save(OUT + '/%swindow_b.color.png' % PRE); a.getchannel('A').save(OUT + '/%swindow_o.data.png' % PRE); [shutil.copyfile(V + 'window_' + q, OUT + '/%swindow_%s' % (PRE, q)) for q in ('nm.normal.png', 'r.data.png')]; a = Image.open(V + 'mesh_b.color.png'); a.convert('RGB').resize((64, 64)).save(OUT + '/%smesh_b.color.png' % PRE); a.getchannel('A').save(OUT + '/%smesh_o.data.png' % PRE)
    trim = {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('trim_b.color'), 'normalMap': t('trim_nm.normal'), 'roughnessMap': t('trim_r.data'), 'metallicMap': t('trim_m.data'), 'ambientOcclusionMap': t('trim_ao.data')}; car = {**trim, 'clearCoatFactor': .6, 'clearCoatRoughnessFactor': .08, 'detailMap': t('detail_carbon_b.data'), 'detailMapUseUV': 1, 'detailBaseColorMapStrength': .024, 'detailNormalMap': t('detail_carbon_nm.normal'), 'normalDetailMapUseUV': 1, 'detailNormalMapStrength': .8, 'detailScale': [31.25, 31.25]}
    J = {'trim': (trim, {}), 'trim_carbon': (car, {}), 'window': ({'baseColorMap': t('window_b.color'), 'opacityMap': t('window_o.data'), 'normalMap': t('window_nm.normal'), 'roughnessMap': t('window_r.data'), 'metallicFactor': 0, 'roughnessFactor': 1, 'pixelSpecular': True}, {'alphaRef': 0, 'castShadows': False, 'doubleSided': True, 'translucent': True, 'translucentBlendOp': 'PreMulAlpha', 'translucentRecvShadows': True}), 'mesh': ({'baseColorMap': t('mesh_b.color'), 'opacityMap': t('mesh_o.data'), 'metallicFactor': 0, 'roughnessFactor': .45}, {'alphaRef': 100, 'alphaTest': True, 'doubleSided': True})}
    json.dump({PRE + n: {'name': PRE + n, 'mapTo': PRE + n, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + PRE + n)), 'Stages': [s, {}, {}, {}], 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'version': 1.5, **x} for n, (s, x) in J.items()}, open(OUT + '/%spanels.materials.json' % PRE, 'w', newline='\n'), indent=2)
def scene(M):
    S = np.load('D:/rallye2_livree/scene.npz'); O = np.load('D:/rallye2_ext/monte.npz'); ote = tuple(json.loads(str(O['_ote']))) + ('vivace_roofscoop', 'vivace_mirror', 'vivace_wing_rally', 'vivace_windshield_dmg', 'vivace_rallyantenna', 'vivace_hood', 'vivace_doorglass', 'character', 'glass_cracks', 'vivace_grp_windownet', 'vivace_bumper', 'vivace_door_RL', 'vivace_door_RR', 'vivace_mudflap', 'cherrier_rally2_rear_wing', 'wheel_27a', 'tire_01j', 'vivace_quarterpanels', 'vivace_fender'); D = {k: S[k] for k in S.files if not k.split('|')[1].startswith(ote)}; i = 900
    def pose(n, m, q): nonlocal i; i += 1; [D.__setitem__('%d|%s|%s|%s|%s' % (i, n, m, n, c), a.reshape(-1, a.shape[-1]).astype(np.float32)) for c, a in zip('pnuv', q)]
    [pose(n, m, q) for n, g in M.items() for m, q in g.items()]
    for n in ('vivace_grille_wide_a', 'vivace_mudflap_FL_rally', 'vivace_mudflap_FR_rally', 'vivace_mudflaps_RL_rally', 'vivace_mudflaps_RR_rally'): [pose(n, q[0], [np.asarray(a, float) for a in q[1:5]]) for q in W.G[n]]
    mt, *q = grille_basse(); pose('vivace_bumper_skirt_a_F', mt, q); A = np.load(R + '/3D/ext_aileron.npz'); pose('cherrier_rally2_rear_wing', PRE + 'trim_carbon_aileron', [A['carbon|' + c] for c in 'pnuv']); pose('cherrier_rally2_rear_wing', PRE + 'aileron_peint', [A['peinture|' + c] for c in 'pnuv'])
    np.savez('D:/rallye2_livree/scene_ext.npz', **D); print('scene', len(D)//4, 'morceaux')
if __name__ == '__main__':
    M = maillages(); ms, nv = dae(M, OUT + '/%spanels.dae' % PRE); matieres(); n = {f: sum(len(q[0]) for q in g.values()) for f, g in M.items()}; json.dump({'triangles': n, 'total': sum(n.values())}, open(OUT + '/triangles.json', 'w'), indent=1); print(len(M), 'maillages,', sum(n.values()), 'triangles,', nv, 'sommets, matieres', ms); scene(M)
