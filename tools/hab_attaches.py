# Attaches des outils : points existants, frequence, amortissement, acceleration qui plie puis arrache le sac, distance aux triangles de collision.   python Outils/hab_attaches.py
import sys, os, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, controle as C, montage as M
N_ = M.prepare(); pc = json.load(open(M.T + '/rally2_gravel.pc', encoding='utf8')); PA, _, O = M.monter(pc, N_); O = jb.assemble(C.P, PA, 'vivace'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); DT = 5e-4
Q = {k: np.array(d['pos'], float) for k, d in nd.items()}; m = {k: float(d['p'].get('nodeWeight') or 0) for k, d in nd.items()}; P = C.P['cherrier_rally2_tools']; st = {}; B = []
for r in P['beams'][1:]:
    if isinstance(r, dict): st.update(r)
    else:
        assert r[0] in Q and r[1] in Q, ('point absent', r); B.append((*r, st['beamSpring'], st['beamDamp'], st['beamDeform'], st['beamStrength'], st.get('breakGroup')))
print(len([r for r in P['nodes'][1:] if isinstance(r, list)]), 'noeuds', len(B), 'poutres, masse %.2f kg' % sum(m[r[0]] for r in P['nodes'][1:] if isinstance(r, list)))
for n in [r[0] for r in P['nodes'][1:] if isinstance(r, list)]:
    K = np.zeros((3, 3)); Z = np.zeros((3, 3))
    for a, b, k, c, *_ in B:
        if n in (a, b): u = Q[b] - Q[a]; u /= np.linalg.norm(u); K += k*np.outer(u, u); Z += c*np.outer(u, u)
    w = np.linalg.eigvalsh(K); print('  %-7s %.2f kg  %3.0f a %3.0f Hz   amortissement c.dt/m %.2f' % (n, m[n], *np.sqrt(np.maximum(w[[0, 2]], 0)/m[n])/2/np.pi, np.linalg.eigvalsh(Z)[2]*DT/m[n]))
S = [r[0] for r in P['nodes'][1:] if isinstance(r, list) and r[0].startswith('cr2tb')]; ix = {n: i for i, n in enumerate(S)}
K = np.zeros((12, 12))
for a, b, k, *_ in B:
    if a in ix or b in ix:
        u = Q[b] - Q[a]; u /= np.linalg.norm(u); g = np.zeros(12)
        if a in ix: g[3*ix[a]:3*ix[a]+3] -= u
        if b in ix: g[3*ix[b]:3*ix[b]+3] += u
        K += k*np.outer(g, g)
for nom, d in (('avant', (0, 1, 0)), ('arriere', (0, -1, 0)), ('gauche', (1, 0, 0)), ('haut (tonneau)', (0, 0, 1)), ('bas (saut)', (0, 0, -1))):
    f = np.concatenate([m[n]*9.81*np.array(d, float) for n in S]); x = np.linalg.solve(K, f); L = []
    for a, b, k, c, de, stg, gr in B:
        if gr and (a in ix): u = Q[b] - Q[a]; u /= np.linalg.norm(u); F = abs(k*(u @ x[3*ix[a]:3*ix[a]+3])); L.append((de/F, stg/F))
    print('  sac, %-15s plie a %3.0f g, arrache a %3.0f g ; jeu %.1f mm a 10 g' % (nom, min(l[0] for l in L), min(l[1] for l in L), 10000*np.abs(x).max()))
TR = []
for p in O:
    if p == 'cherrier_rally2_tools': continue
    for r in C.P[p].get('triangles', [])[1:]:
        if isinstance(r, list) and all(isinstance(x, str) and x in Q for x in r[:3]): TR.append((p, r[:3]))
sys.argv = sys.argv[:1]; import hab_camera
X = np.array([[Q[x] for x in t] for _, t in TR])
for n in S: d, i = hab_camera.distance([Q[n]], X)[0]; print('  %s a %.0f mm du triangle de collision le plus proche (%s)' % (n, d*1000, TR[i]))
