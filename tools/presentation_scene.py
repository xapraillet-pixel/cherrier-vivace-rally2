# Voiture REELLEMENT livree (toutes les pieces de la configuration) avec ses matieres, pour les images de presentation.   python Outils/presentation_scene.py <dossier vivace assemble> gravel|asphalt -> D:/rallye2_pres/scene_<version>.npz et mats.json
import sys, os, io, re, json, zipfile, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, hab_scene as H, livree_scene as S
V, cfg = sys.argv[1:3]; T = 'D:/rallye2_pres/'; os.makedirs(T + 'tex', exist_ok=True)
ZR = dict(gravel=(.281, .276), asphalt=(.335, .333), snow=(.281, .276), service=(.281, .276))[cfg]                                 # hauteur des moyeux a l'arret : terre mesuree avant ; asphalte = equilibre des ressorts (70 000 et 52 000 N/m, precharge 30 et 32 mm)
P = jb.load_parts([os.path.join(H.VEH, 'vehicles'), os.path.join(H.VEH, 'common_jbeam'), V]); pc = json.load(open(V + '/rally2_%s.pc' % cfg)); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars'])
ZC, ZV = zipfile.ZipFile(H.JEU + 'common.zip'), zipfile.ZipFile(H.JEU + 'vivace.zip'); NC, NV = ZC.namelist(), ZV.namelist(); D = {}; i = 0; manque = []; pos = []
def nom_(n): m = re.findall(r"'((?:vivace|ardente)_\w+)'", n) if n[0] == '$' else 0; return m[0] if m else n
for p in O:
    for r in P[p].get('flexbodies', [])[1:]:
        if isinstance(r, list): pos.append((p, nom_(r[0]), next((x for x in r if isinstance(x, dict) and 'pos' in x), None), next((x['materialOverride'] for x in r if isinstance(x, dict) and 'materialOverride' in x), []), None))
    for r in P[p].get('props', [])[1:]:
        if isinstance(r, list) and r[1] not in ('SPOTLIGHT', 'POINTLIGHT') and all(q in nd for q in r[2:5]): pos.append((p, nom_(r[1]), None, [], r))
voulus = {q[1] for q in pos}; G = {}
def lit(b):
    if any(('name="%s"' % n).encode() in b for n in voulus - set(G)): [G.setdefault(k, q) for k, q in S.charge(b).items() if k in voulus]
for f in sorted(os.listdir(V)):
    if f.lower().endswith('.dae'): lit(open(V + '/' + f, 'rb').read())
for Z, N in ((ZV, NV), (ZC, NC)):
    for f in N:
        if f.lower().endswith('.dae') and voulus - set(G): lit(Z.read(f))
SI = {'FL': (.368, .05, .35), 'FR': (-.368, .05, .35)}
def pose(p, n, R, t, ov, prop=0):
    global i
    if n not in G: manque.append((p, n)); return
    if prop:                                                                              # organe mobile dont le repere sort de la voiture : mal place par ce calcul, on ne le montre pas
        q = np.concatenate([x[1] for x in G[n]]) @ R.T + t; k = np.concatenate([x[1] for x in G[n]])
        print('organe', p, n, q.min(0).round(2), q.max(0).round(2))
        if (q.min(0) < (-.95, -2.0, .05)).any() or (q.max(0) > (.95, 1.95, 1.36)).any(): print('   ecarte'); return
    ov = dict(ov)
    for m, q, nn, a, b in G[n]:
        m = ov.get(m, m); s = np.linalg.det(R) < 0; X = [q @ R.T + t, nn @ np.linalg.inv(R), a, b]
        if s: X = [x.reshape(-1, 3, x.shape[-1])[:, ::-1].reshape(-1, x.shape[-1]) for x in X]
        for c, x in zip('pnuv', X): D['%d|%s|%s|%s|%s' % (i, n, m, p, c)] = x.astype(np.float32)
        i += 1
for p, n, o, ov, pr in pos:
    if pr is not None and isinstance(pr[-1], dict) and 'baseTranslationGlobal' in pr[-1]:       # position donnee dans le repere de la voiture (leviers d'attaches, tirettes) : ignoree avant le 29/12/2026, leviers du hayon absents
        g_, r_ = pr[-1]['baseTranslationGlobal'], pr[-1].get('baseRotationGlobal', {}); assert not any(r_.values()), (n, r_); pose(p, n, np.eye(3), np.array([g_[k_] for k_ in 'xyz'], float), ov); continue
    if pr is not None:
        R, F, t = H.repere(nd, *pr[2:5], pr[5]); b = pr[-1].get('baseTranslation') if isinstance(pr[-1], dict) else None; pose(p, n, R, t + (F @ np.array([b['x'], b['y'], b['z']]) if b else 0), ov, 1); continue
    f = lambda k, d: np.array([jb.num((o.get(k) if isinstance(o.get(k), dict) else {}).get(a, d), d) for a in 'xyz']); R, t = np.eye(3), np.zeros(3)
    if o: R = H.ry(np.radians(f('rot', 0)[1])) @ H.rx(np.radians(f('rot', 0)[0])) @ H.rz(np.radians(f('rot', 0)[2])) @ np.diag(f('scale', 1)); t = f('pos', 0)
    ar = '_R_' in p or p.endswith('_R')
    if p.startswith(('wheel_', 'tire_')): t = np.array([t[0] + np.sign(t[0])*.38, 1.338 if ar else -1.342, ZR[ar]])
    elif p.startswith('vivace_brake_') and o: t = t + [0, 0, ZR[ar] - .32]
    if p == 'cherrier_rally2_race_seat':                                                  # un seul modele, pose dans les deux emplacements : deplacements de chaque emplacement, comme jb.build
        for q in O:
            for s_, d_, o_ in jb.slots_of(P[q]):
                if pc['parts'].get(s_, d_) != p: continue
                m_ = o_.get('nodeMove', {}); a_ = np.radians(-o_.get('nodeRotate1', {}).get('x', 0)); Rs = np.array([[1, 0, 0], [0, np.cos(a_), np.sin(a_)], [0, -np.sin(a_), np.cos(a_)]])
                pose(p, n, Rs @ R, Rs @ t + np.array([m_.get(k_, 0) for k_ in 'xyz'], float), ov)
        continue
    pose(p, n, R, t, ov)
np.savez(T + 'scene_%s.npz' % cfg, **D); us = {k.split('|')[2] for k in D}; print(i, 'morceaux,', sum(len(D[k]) for k in D if k[-1] == 'p')//3, 'triangles ; introuvables', sorted(set(manque)))
# ---- matieres
J = {}
def matj(b):
    try: q = json.loads(re.sub(r',(\s*[}\]])', r'\1', b.decode('utf8', 'replace')))
    except Exception: return
    for k, m in q.items():
        if isinstance(m, dict) and 'Stages' in m: J.setdefault(m.get('mapTo') or k, m); J.setdefault(k, m)
for f in os.listdir(V):
    if f.endswith('.materials.json'): matj(open(V + '/' + f, 'rb').read())
for Z, N in ((ZV, NV), (ZC, NC)): [matj(Z.read(f)) for f in N if f.endswith('.materials.json')]
base = lambda x: os.path.splitext(x)[0].lower(); IX = {base(f): (Z, f) for Z, N in ((ZC, NC), (ZV, NV)) for f in N if f.lower().endswith(('.dds', '.png'))}; Q = {}; abs_ = set()
def image(f):
    k = base(f.lstrip('/')); d = os.path.join(V, os.path.basename(f)); d = d if os.path.exists(d) else None
    if d: return d.replace('\\', '/')
    if k not in IX: abs_.add(f); return None
    o = T + 'tex/' + os.path.basename(k) + '.png'
    if not os.path.exists(o): im = Image.open(io.BytesIO(IX[k][0].read(IX[k][1]))); im.save(o) if im.mode in ('L', 'RGB', 'RGBA') else im.convert('RGBA').save(o)
    return o
for m in sorted(us):
    if m not in J: print('matiere inconnue', m); continue
    Q[m] = dict(etages=[{a: (image(b) if a.endswith('Map') and isinstance(b, str) and b[:1] != '@' else b) for a, b in s.items()} for s in J[m]['Stages'] if s], transparent=J[m].get('translucent') or J[m].get('alphaTest'), deux=J[m].get('doubleSided'))
for m in J:                                                                               # livrees a nous : peinture, bandeau, numeros, equipages (images_simples.py)
    if '.cherrier_rally2_' in m and '.skin' in m: Q[m] = dict(etages=[{a: (image(b) if a.endswith('Map') and isinstance(b, str) and b[:1] != '@' else b) for a, b in s.items()} for s in J[m]['Stages'] if s], transparent=J[m].get('translucent') or J[m].get('alphaTest'), deux=J[m].get('doubleSided'))
W = json.load(open(T + 'mats.json')) if os.path.exists(T + 'mats.json') else {}; W.update(Q); json.dump(W, open(T + 'mats.json', 'w'), indent=1); print('textures introuvables', sorted(abs_)); c = {}
for m in Q:
    for s in Q[m]['etages']:
        for a in s: c.setdefault(a, []).append(m)
print({a: len(b) for a, b in c.items()}); print('peintes', c.get('instanceDiffuse'), c.get('colorPaletteMap'))
