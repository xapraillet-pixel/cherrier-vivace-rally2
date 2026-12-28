# Ajoute roues et pneus (common.zip) + textures des matieres non peintes a D:/rallye2_livree      python Outils/livree_roues.py
import sys, os, io, json, zipfile, numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import jb, hab_scene as H, livree_scene as S
T = S.TMP; os.makedirs(T + 'tex', exist_ok=True); D = dict(np.load(T + 'scene.npz')); D = {k: v for k, v in D.items() if not k.startswith('r')}
P = jb.load_parts([os.path.join(H.VEH, 'vehicles'), os.path.join(H.VEH, 'common_jbeam'), H.MOD]); pc = json.load(open(os.path.join(H.MOD, 'rally2_gravel.pc'))); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars'])
C = zipfile.ZipFile(H.JEU + 'common.zip'); V = zipfile.ZipFile(H.JEU + 'vivace.zip'); vo = {'wheel_27a_15x7', 'tire_01j_15x7_26_L', 'tire_01j_15x7_26_R'}; G = {}
for i in C.infolist():
    if i.filename.lower().endswith('.dae') and ('wheel' in i.filename.lower() or 'tire' in i.filename.lower()):
        b = C.read(i)
        if any(('name="%s"' % n).encode() in b for n in vo): print(i.filename); q = S.charge(b); G.update({n: q[n] for n in vo if n in q})
print({n: [(m, p.min(0).round(3).tolist(), p.max(0).round(3).tolist()) for m, p, *_ in L] for n, L in G.items()})
w = {n: x['pos'] for n, x in nd.items() if n[:2] in ('fw', 'rw') and len(n) <= 6}; print({k: np.round(x, 3).tolist() for k, x in w.items()})
j = 0
for c, (a, b) in {'FR': ('fw1r', 'fw1rr'), 'FL': ('fw1l', 'fw1ll'), 'RR': ('rw1r', 'rw1rr'), 'RL': ('rw1l', 'rw1ll')}.items():
    if a not in nd: print('pas de noeud', a); continue
    o = (np.array(nd[a]['pos']) + np.array(nd[b]['pos']))/2; s = 1 if c[1] == 'L' else -1
    for n in ('wheel_27a_15x7', 'tire_01j_15x7_26_' + c[1]):
        for m, p, nn, u, _ in G[n]:
            if n[0] == 'w' and s < 0: R = np.diag([-1, -1, 1]); p, nn = p @ R, nn @ R
            k = 'r%d|%s|%s|%s|' % (j, n, m, c); j += 1
            for q, x in zip('pnuv', (p + o, nn, u, u)): D[k + q] = x.astype(np.float32)
np.savez(T + 'scene.npz', **D)
MJ = {}; noms = {}
for z in (C, V):
    for f in z.namelist():
        noms.setdefault(f.lower().rsplit('.', 1)[0], []).append((z, f))
        if f.endswith('materials.json') and ('ardente' not in f):
            try: MJ.update({v.get('mapTo') or v.get('name') or k: v for k, v in jb.parse(z.read(f).decode('utf8')).items() if isinstance(v, dict)})
            except Exception as e: print('illisible', f, e)
Q = {}
for m in {k.split('|')[2] for k in D}:
    e = MJ.get(m); q = {}
    if e:
        s = e.get('Stages', [{}])[0]; q = {'col': s.get('baseColorFactor'), 'metal': s.get('metallicFactor'), 'rough': s.get('roughnessFactor')}
        for c in ('baseColorMap', 'normalMap', 'roughnessMap', 'metallicMap', 'opacityMap', 'colorMap'):
            t = s.get(c); h = noms.get((t or '').lower().lstrip('/').rsplit('.', 1)[0])
            if h:
                f = T + 'tex/' + h[0][1].split('/')[-1].rsplit('.', 1)[0] + '.png'
                if not os.path.exists(f):
                    im = Image.open(io.BytesIO(h[0][0].read(h[0][1]))); im = im if im.mode in ('L', 'RGB', 'RGBA') else im.convert('RGB'); im.thumbnail((2048, 2048)); im.save(f)
                q[c] = f
    Q[m] = q
for n in ('vivace_main_b.color', 'vivace_main_c.data', 'vivace_main_nm.normal', 'vivace_main_r.data', 'vivace_main_m.data', 'vivace_main_o.data', 'vivace_logo_o.data'):
    h = noms['vehicles/vivace/' + n][0]; im = Image.open(io.BytesIO(h[0].read(h[1]))); (im if im.mode in ('L', 'RGB', 'RGBA') else im.convert('RGB')).save(T + 'tex/' + n + '.png')
json.dump(Q, open(T + 'mats.json', 'w'), indent=1); print({m: sorted(q) for m, q in Q.items()})
