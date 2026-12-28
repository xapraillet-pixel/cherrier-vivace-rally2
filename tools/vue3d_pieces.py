# Pieces et textures de la page 3D.   python Outils/vue3d_pieces.py -> D:/rallye2_vue3d/page (nos pieces seulement) et D:/rallye2_vue3d/caisse.json (panneaux du jeu : version locale uniquement, a ne jamais publier)
import os, json, base64, pickle, numpy as np, xml.etree.ElementTree as ET
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D3 = R + '/3D/'; MOD = R + '/Mod/cherrier_rally2/vehicles/vivace/'; OUT = 'D:/rallye2_vue3d/page/'; ECH = 2.5/32767
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def rec(z, n, m, P, N, U=None, W=None):                                                        # U : image de la matiere ; W : deuxieme image (ombres, sous la livree)
    P, N = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3); N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); p = np.round(P/ECH).astype('<i2'); q = np.round(N*127).astype('i1'); u, w = [np.zeros((len(p), 2), '<f4') if x is None else np.asarray(x, '<f4').reshape(-1, 2) for x in (U, W)]
    k = np.concatenate((p.astype('i8'), q.astype('i8'), np.round(u*65536).astype('i8'), np.round(w*65536).astype('i8')), 1); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); o = np.argsort(i); r = np.empty_like(o); r[o] = np.arange(len(o)); i, inv = i[o], r[inv]
    return dict(z=z, n=n, m=m, t=len(p)//3, p=b64(p[i]), q=b64(q[i]), u='' if U is None else b64(u[i]), i=b64(inv.astype('<u4')), **({} if W is None else {'w': b64(w[i])}))
L = []
def npz(f, zone, matiere, garde=lambda n: True):
    c = 'D:/rallye2_vue3d/%s_stable.npz' % f; Z = np.load(c if os.path.exists(c) else D3 + f + '.npz')      # _stable : copie gardee tant qu'une session refait la piece et que ses textures ne vont pas avec ; a supprimer ensuite
    for k in Z.files:
        if k.endswith('|p') and garde(k.split('|')[1]): _, n, m, _ = k.split('|'); L.append(rec(zone(n) if callable(zone) else zone, n, matiere(m), Z[k], Z[k[:-1] + 'n'], Z[k[:-1] + 'u']))
npz('moteur_rally2_final', 'moteur', lambda m: 'moteur'); npz('hab_final', 'habitacle', lambda m: 'cockpit'); npz('dash_final', 'dash', lambda m: m); npz('arceau_final', 'arceau', lambda m: 'cage'); npz('dessous_final', 'dessous', lambda m: 'dessous')
q = lambda x: '{http://www.collada.org/2005/11/COLLADASchema}' + x; SAN = 'D:/rallye2_sieges/a_monter/'; SAN = SAN if os.path.exists(SAN) else MOD      # nouvelles sangles : modele et planche d'outillage vont ensemble
t = ET.parse(SAN + 'cherrier_rally2_cockpit.dae').getroot(); G = {g.get('id'): g for g in t.iter(q('geometry'))}
for n in t.iter(q('node')):
    nom = (n.get('name') or '').replace('cherrier_rally2_', '')
    if not (nom.startswith('tool_') or nom in ('spare_straps', 'cabin_kit')): continue
    g = G[n.find(q('instance_geometry')).get('url')[1:]]; S = {s.get('id'): np.array(s.find(q('float_array')).text.split(), float).reshape(-1, int(s.find('.//' + q('accessor')).get('stride'))) for s in g.iter(q('source'))}; S[g.find('.//' + q('vertices')).get('id')] = S[g.find('.//' + q('vertices')).find(q('input')).get('source')[1:]]
    for T in g.iter(q('triangles')):
        if 'tools' not in T.get('material'): continue
        I = T.findall(q('input')); w = max(int(i.get('offset')) for i in I) + 1; X = np.array(T.find(q('p')).text.split(), int).reshape(-1, w); A = {}
        for i in I: A.setdefault(i.get('semantic'), S[i.get('source')[1:]][X[:, int(i.get('offset'))]])
        L.append(rec('coffre', nom, 'outils', A['VERTEX'], A['NORMAL'], A['TEXCOORD'][:, :2]))
def modele(f):                                                                                  # (piece, matiere, points, normales, UV0, UV1) d'un modele a nous
    t = ET.parse(f).getroot(); G = {g.get('id'): g for g in t.iter(q('geometry'))}
    for n in t.iter(q('node')):
        if n.find(q('instance_geometry')) is None: continue
        g = G[n.find(q('instance_geometry')).get('url')[1:]]; S = {s.get('id'): np.array(s.find(q('float_array')).text.split(), float).reshape(-1, int(s.find('.//' + q('accessor')).get('stride'))) for s in g.iter(q('source'))}; S[g.find('.//' + q('vertices')).get('id')] = S[g.find('.//' + q('vertices')).find(q('input')).get('source')[1:]]
        for T in g.iter(q('triangles')): I = T.findall(q('input')); w = max(int(i.get('offset')) for i in I) + 1; X = np.array(T.find(q('p')).text.split(), int).reshape(-1, w); yield (n.get('name').replace('cherrier_rally2_', ''), T.get('material').replace('-material', '').replace('cherrier_rally2_', ''), *[S[i.get('source')[1:]][X[:, int(i.get('offset'))]] for i in I])
RA = D3 + 'montage_rampe/cherrier_rally2_lamps'                                                 # rampe de phares, phares d'angle, conduits et ecopes de frein (session Capot avec rampe)
if os.path.exists(RA + '.dae'):
    t = ET.parse(RA + '.dae').getroot(); G = {g.get('id'): g for g in t.iter(q('geometry'))}
    for n in t.iter(q('node')):
        nom = (n.get('name') or '').replace('cherrier_rally2_', '')
        if n.find(q('instance_geometry')) is None or nom.startswith('bumper'): continue          # le pare-chocs est taille dans celui du jeu : version locale seulement, plus bas
        g = G[n.find(q('instance_geometry')).get('url')[1:]]; S = {s.get('id'): np.array(s.find(q('float_array')).text.split(), float).reshape(-1, int(s.find('.//' + q('accessor')).get('stride'))) for s in g.iter(q('source'))}; S[g.find('.//' + q('vertices')).get('id')] = S[g.find('.//' + q('vertices')).find(q('input')).get('source')[1:]]
        for T in g.iter(q('triangles')):
            I = T.findall(q('input')); w = max(int(i.get('offset')) for i in I) + 1; X = np.array(T.find(q('p')).text.split(), int).reshape(-1, w); A = {}
            for i in I: A.setdefault(i.get('semantic'), S[i.get('source')[1:]][X[:, int(i.get('offset'))]])
            m = T.get('material'); L.append(rec('rampe', nom.replace('_optics', '').replace('_glass', ''), 'verre_phare' if 'glass' in m else 'optique' if 'optic' in m else 'maille' if 'mesh' in m else 'durite' if 'hose' in m else 'lampes', A['VERTEX'], A['NORMAL'], A['TEXCOORD'][:, :2]))
PA = D3 + 'montage_ext/cherrier_rally2_panels.dae'; CP = []                                      # CP : tailles dans les panneaux du jeu, version locale seulement
def pose(n, m, P, N, U, V):
    loc = n.startswith(('bumper_R', 'door_', 'quarter', 'hood', 'sill', 'fender_F', 'bumper_F')) and (m == 'vivace' or n.startswith(('bumper_R', 'door_')) or m == 'vivace_grille') and 'latches' not in n and 'flare' not in n
    a = {'vivace': ('livree', V, U), 'trim': ('trim', U), 'trim_carbon': ('carbon_trim', V*31.25, U), 'window': ('plexi', U), 'mesh': ('maille', U), 'mirror_CE': ('miroir',), 'mirror_CX': ('miroir',), 'vivace_grille': ('noir',)}[m]; (CP if loc else L).append(rec('caisse' if loc else 'exterieur', n, a[0], P, N, *a[1:]))
for x in modele(PA):
    if x[0] == 'bumper_F' and x[1] == 'trim':                                                    # lame livree a l'envers le 27/12 : remise a l'endroit ici tant que le modele n'est pas corrige (sans effet ensuite)
        t = x[2].reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        if f[:, 1].sum() > 0: x = (*x[:2], *[(a if i != 1 else -a).reshape(-1, 3, a.shape[-1])[:, ::-1].reshape(-1, a.shape[-1]) for i, a in enumerate(x[2:])]); print('lame remise a l endroit dans la page')
    if not (x[0] == 'bumper_F' and x[1] != 'trim'): pose(*x)                                     # pare-chocs avant : celui de la rampe, ouvert pour les conduits de frein
for x in modele(RA + '.dae'):
    if x[0].startswith('bumper') and x[1] == 'vivace': pose(*x)                                  # sans la grille basse du jeu : elle cachait la grille Raceware
for x in modele(D3 + 'montage_freins/cherrier_rally2_brakes.dae'): L.append(rec('roues', x[0], 'freins', x[2], x[3], x[4]))             # disques, bols et etriers, centres sur la roue
Z = np.load(D3 + 'ext_aileron.npz'); [L.append(rec('exterieur', 'aileron', m, Z[m + '|p'], Z[m + '|n'], Z[m + '|v']*31.25 if m == 'carbon' else None)) for m in ('carbon', 'peinture')]
for f, n in (('jante_terre', 'terre'), ('jante_asphalte', 'asphalte')): Z = np.load(D3 + f + '.npz'); L.append(rec('roues', n, 'jante_' + n, Z['p'], Z['n'], Z['u'])); print(f, abs(Z['p'].reshape(-1, 3)).max(0))
CH = D3 + 'montage_calandre_haut/cherrier_rally2_grille_upper'; [L.append(rec('exterieur', 'calandre_haut', 'calandre_haut', x[2], x[3], x[4])) for x in modele(CH + '.dae')]
Z = np.load(D3 + 'ext_calandre.npz'); L.append(rec('exterieur', 'calandre', 'calandre', Z['p'], Z['n'], Z['u']))
ecrire = lambda f, X: open(f, 'w', encoding='utf8', newline='\n').write('[\n' + ',\n'.join(json.dumps(x, separators=(',', ':')) for x in X) + '\n]\n')
ecrire(OUT + 'pieces.json', L)
z = {}; [z.__setitem__(x['z'], z.get(x['z'], 0) + x['t']) for x in L]; print(z, sum(z.values()), 'triangles', os.path.getsize(OUT + 'pieces.json')//1024, 'Ko')
# textures : couleur, relief, et occlusion + rugosite + metal reunis
def jpg(src, dst, t, q_=82): i = Image.open(src).convert('RGB'); i = i.resize((min(t, i.width), min(t, i.height)), Image.LANCZOS) if i.width > t else i; i.save(OUT + dst, quality=q_, optimize=True)
def orm(p, dst, t=1024):
    c = []
    for s, d in (('ao', 255), ('r', 128), ('m', 0)): f = next((x for x in (p + '_%s.data.png' % s,) if os.path.exists(x)), None); c.append((Image.open(f).convert('L') if f else Image.new('L', (8, 8), d)).resize((t, t), Image.LANCZOS))
    Image.merge('RGB', c).save(OUT + dst, quality=80, optimize=True)
TX = {'lampes': (RA, 1024), 'durite': (D3 + 'montage_rampe/cherrier_rally2_brake_hose', 512), 'moteur': (MOD + 'cherrier_rally2_engine', 2048), 'cockpit': (SAN + 'cherrier_rally2_cockpit', 2048), 'outils': (SAN + 'cherrier_rally2_tools', 2048), 'dash': (MOD + 'cherrier_rally2_dash', 2048), 'flock': (MOD + 'cherrier_rally2_flock', 512), 'cage': (('D:/rallye2_arceau/a_monter/' if os.path.exists('D:/rallye2_arceau/a_monter/cherrier_rally2_cage_b.color.png') else MOD) + 'cherrier_rally2_cage', 1024), 'dessous': (MOD + 'cherrier_rally2_underbody', 1024), 'jante_terre': (D3 + 'textures_jantes/cherrier_rally2_wheel_gravel', 1024), 'jante_asphalte': (D3 + 'textures_jantes/cherrier_rally2_wheel_tarmac', 1024), 'trim': (D3 + 'montage_ext/cherrier_rally2_trim', 1024), 'freins': (D3 + 'montage_freins/cherrier_rally2_brakes', 1024)}
for k, (p, t_) in TX.items(): jpg(p + '_b.color.png', k + '_c.jpg', t_); jpg(p + '_nm.normal.png', k + '_n.jpg', min(t_, 1024), 86); orm(p, k + '_o.jpg', min(t_, 1024))
for a, b in (('window_b.color', 'plexi_c.png'), ('mesh_b.color', 'maille_c.png')): i = Image.open(D3 + 'textures_vitres/cherrier_rally2_%s.png' % a); print(a, i.size, i.mode, i.getextrema()); i.thumbnail((1024, 1024)); i.save(OUT + b, optimize=True)
CA = D3 + 'textures_calandre/cherrier_rally2_grille_mesh'; i = Image.open(CA + '_b.color.png').convert('RGB'); i.putalpha(Image.open(CA + '_a.data.png').convert('L')); i.save(OUT + 'calandre_c.png', optimize=True); jpg(CA + '_nm.normal.png', 'calandre_n.jpg', 2048, 86); jpg(CA + '_r.data.png', 'calandre_r.jpg', 1024)
i = Image.open(CH + '_b.color.png').convert('RGB'); i.putalpha(Image.open(CH + '_o.data.png').convert('L')); i.save(OUT + 'calandre_haut_c.png', optimize=True); jpg(CH + '_nm.normal.png', 'calandre_haut_n.jpg', 2048, 86); jpg(CH + '_r.data.png', 'calandre_haut_r.jpg', 1024)
jpg(MOD + 'cherrier_rally2_detail_carbon_b.data.png', 'carbone_c.jpg', 512); jpg(MOD + 'cherrier_rally2_detail_carbon_nm.normal.png', 'carbone_n.jpg', 512, 88); i = Image.open(D3 + 'logo_raceware.png'); i.thumbnail((720, 720)); i.save(OUT + 'raceware.png', optimize=True)
jpg(RA + '_g.color.png', 'lampes_g.jpg', 1024); jpg('D:/rallye2_ext/livree/planche_usine.png', 'livree_c.jpg', 4096, 88)
print(sum(os.path.getsize(OUT + f) for f in os.listdir(OUT))//1024, 'Ko en tout')
# --- version locale : panneaux du jeu, pour regarder la voiture entiere sur le PC
C = []; Z = np.load('D:/rallye2_livree/scene_ext.npz'); M = np.load('D:/rallye2_ext/monte.npz'); G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb'))
OTE = tuple(json.loads(str(M['_ote']))) + ('vivace_roofscoop', 'vivace_mirror_race', 'vivace_wing_rally', 'vivace_windshield_dmg', 'vivace_rallyantenna', 'vivace_hood', 'vivace_doorglass', 'character', 'glass_cracks', 'vivace_grp_windownet', 'vivace_bumper', 'vivace_int', 'vivace_dash', 'vivace_seat', 'vivace_steer', 'vivace_rollcage', 'vivace_engbay', 'vivace_engine')
for k in Z.files:
    if not k.endswith('|p') or k[0] == 'r': continue
    n, m = k.split('|')[1:3]
    if n.startswith(OTE + ('cherrier_', 'vivace_grille', 'vivace_mudflap')) or n in ('vivace_door_RL', 'vivace_door_RR') or n.endswith('_dmg') or m == 'glass_invisible' or not len(Z[k]) or m != 'vivace' and not any(s in m for s in ('glass', 'light')): continue
    C.append(rec('caisse', n, 'noir' if 'wiper' in n else 'verre' if 'glass' in m and 'light' not in m else 'feu' if any(s in m for s in ('taillight', 'brakelight', 'chmsl')) else 'livree' if m == 'vivace' else 'phare', Z[k], Z[k[:-1] + 'n'], *((Z[k[:-1] + 'v'], Z[k[:-1] + 'u']) if m == 'vivace' and 'wiper' not in n else ())))
for k in Z.files:                                                                              # toles interieures et dessous du jeu : sans eux on voit le coffre par les passages de roue
    if k.endswith('|p') and k[0] != 'r' and k.split('|')[1] in ('vivace_int_stripped', 'vivace_int_stripped_roof', 'vivace_underbody') and len(Z[k]): n = k.split('|')[1]; C.append(rec('caisse', n, 'noir' if 'under' in n else 'tole', Z[k], Z[k[:-1] + 'n']))
for n in ('vivace_mudflap_FL_rally', 'vivace_mudflap_FR_rally', 'vivace_mudflaps_RL_rally', 'vivace_mudflaps_RR_rally'):                      # la grille basse du jeu est remplacee par ext_calandre.py
    for m, p, nn, *_ in G[n]:
        C.append(rec('caisse', n, 'noir', p, nn))
C += CP
LOC = 'D:/rallye2_vue3d/textures_locales/'; os.makedirs(LOC, exist_ok=True); JV = R + '/Voiture du jeu/'; ou = lambda f: next(os.path.join(a, x) for a, _, b in os.walk(JV) for x in b if x.lower() == f)
g = lambda f, c='L': Image.open(ou(f)).convert('RGB').resize((2048, 2048), Image.LANCZOS) if c == 'RGB' else Image.open(ou(f)).convert('RGB').getchannel(0).resize((2048, 2048), Image.LANCZOS)
BG = Image.open(D3 + 'montage_ext/cherrier_rally2_works_trim_o.data.png').convert('L').resize((2048, 2048), Image.LANCZOS); mets = lambda i, v: Image.composite(Image.new('L', (2048, 2048), v), i, BG)      # baguettes de vitres noires de la livree
Image.merge('RGB', (g('vivace_main_ao.data.dds'), mets(g('vivace_main_r.data.dds'), 97), mets(g('vivace_main_c.data.dds'), 0))).save(LOC + 'caisse_o.jpg', quality=85); Image.merge('RGB', (mets(g('vivace_main_b.color.dds'), 28), mets(g('vivace_main_m.data.dds'), 0), Image.new('L', (2048, 2048)))).save(LOC + 'caisse_c.jpg', quality=85)      # images du jeu : ombres, rugosite, ou la peinture se pose ; gris de fond et metal (baguettes chromees) ; jamais dans page/
ecrire('D:/rallye2_vue3d/caisse.json', C); print('caisse locale', sum(x['t'] for x in C), 'triangles', len(C), 'morceaux', sorted({x['m'] for x in C}))
