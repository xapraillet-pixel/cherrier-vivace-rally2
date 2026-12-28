# Nos pieces de TOUTES les sessions entre elles et contre la voiture, a lancer apres montage.py.   python Outils/blender_file.py -b -P Outils/montage_contacts.py -- [gravel|asphalt]
# Calcul de triangles qui se croisent : une piece entierement a l'interieur d'une autre n'est pas vue. Les images et les coupes restent obligatoires (CLAUDE.md, 3).
import os, sys, glob, json, re, itertools, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, controle as C, moteur_scene as S, montage as M; import xml.etree.ElementTree as ET; from mathutils.bvhtree import BVHTree
c = (sys.argv[sys.argv.index('--') + 1:] or ['gravel'])[0] if '--' in sys.argv else 'gravel'; T = M.T; N = S.N
C.P.update(jb.load_parts([T])); pc = json.load(open('%s/montage_%s.pc' % (T, c))); O = jb.assemble(C.P, pc['parts'], 'vivace'); fl = {}; pr = set(); INS = {}
for p, off in M.instances(pc['parts']): INS.setdefault(p, []).append(np.array([sum(o.get(a, 0) for o in off) for a in 'xyz'], float))
for p in O:
    for q in C.P[p].get('flexbodies', [])[1:]:
        if isinstance(q, list): fl[M.nom(q[0])] = (p, [x for x in q[2:] if isinstance(x, dict) and any(isinstance(d, str) or any(not isinstance(v, float) or abs(v) > 1e-6 for v in d.values()) for d in (x.get('pos', {}), x.get('rot', {})))])
    for q in C.P[p].get('props', [])[1:]:
        if isinstance(q, list): pr.add(q[1])
A = {}; saute = []
for f in glob.glob(T + '/**/*.dae', recursive=True):
    r = ET.parse(f).getroot(); G = {g.get('id'): g for g in r.iter(N + 'geometry')}
    for nd in r.iter(N + 'node'):
        n = nd.get('name'); ig = nd.findall(N + 'instance_geometry')
        if not ig: continue
        if n in pr or n not in fl or fl[n][1]: saute.append(n); continue
        m = nd.find(N + 'matrix'); X = np.array(m.text.split(), float).reshape(4, 4) if m is not None else np.eye(4); g_ = np.concatenate([l[1] for i in ig for l in S.lire(G[i.get('url')[1:]], X)]).reshape(-1, 3, 3); D_ = INS.get(fl[n][0], [np.zeros(3)])
        for j, d in enumerate(D_): A[n + ('' if len(D_) == 1 else ' %d' % (j + 1))] = (os.path.basename(f), g_ + d)
V = np.load('D:/rallye2_tmp/voiture.npz'); J = {}
for k in V.files:
    n = k.split('|')[1]
    if k.endswith('|p') and n in fl and n not in A and 'logo' not in n: J.setdefault(n, []).append(V[k].reshape(-1, 3, 3))
J = {n: ('jeu', np.concatenate(l)) for n, l in J.items()}; arb = {n: BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(3*len(t)).reshape(-1, 3).tolist()) for n, (_, t) in {**A, **J}.items()}
print('a nous %d, du jeu %d, non controles (animes ou deplaces) : %s' % (len(A), len(J), sorted(saute))); L = []
for a, b in list(itertools.combinations(A, 2)) + [(a, b) for a in A for b in J]:
    o = arb[a].overlap(arb[b])
    if o:
        t = A[a][1][sorted({i for i, _ in o})].reshape(-1, 3); bo = {**A, **J}[b][1][sorted({j for _, j in o})].reshape(-1, 3); u, v = np.maximum(t.min(0), bo.min(0)), np.minimum(t.max(0), bo.max(0)); L.append((len(o), a, b, u, v))
for n, a, b, u, v in sorted(L, key=lambda x: -x[0]): print('%5d %-32s / %-32s x%5.2f/%5.2f y%5.2f/%5.2f z%4.2f/%4.2f %s' % (n, a, b, u[0], v[0], u[1], v[1], u[2], v[2], 'ENTRE SESSIONS' if b in A and A[a][0] != A[b][0] else ''))
print('fini : %d couples qui se croisent' % len(L))
