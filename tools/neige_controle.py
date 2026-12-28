# Pneu neige monte sur une version assemblee : position finale (nodeOffset compris), sens du texte et de la bande, physique, poids, stabilite, et marge avec freins, bras, ailes (repos, comprime, detendu, braque a fond).
#   python Outils/neige_controle.py <dossier vehicles/vivace d'une copie>   apres neige_config.py ; compare la configuration neige a la terre
import os, sys, glob, json, re, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import controle as C, jb, marge_roues as m, livree_scene as S, neige_jeu as J, montage as MO; V = sys.argv[1]
C.P.update(jb.load_parts([V])); C.M = V; G = dict(m.maillages())
for f in glob.glob(V + '/**/*.dae', recursive=True):
    try: q = S.charge(open(f, 'rb').read())
    except Exception as e: print('non lu', os.path.basename(f), e); continue
    G.update({n: np.concatenate([l[1] for l in L]).reshape(-1, 3, 3).astype(np.float32) for n, L in q.items() if L})
print('== physique : points et poutres du pneu, terre contre neige'); R = {}
for c in ('rally2_gravel', 'rally2_snow'):
    pc = jb.parse(open('%s/%s.pc' % (V, c), encoding='utf8').read()); O = jb.assemble(C.P, pc['parts'], 'vivace'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); print(c, len(O), 'pieces', len(nd), 'points', len(bm), 'poutres'); C.voiture('%s/%s.pc' % (V, c)); R[c] = (O, v)
O, v = R['rally2_snow']; terre = {k: x for k, x in ((k, x) for r in C.P['tire_F_205_65_15_rally']['pressureWheels'][1:] if isinstance(r, dict) for k, x in r.items())}
for W in 'FR':
    q = {k: x for r in C.P[J.PNEU[W]]['pressureWheels'][1:] if isinstance(r, dict) for k, x in r.items()}; print(W, 'change :', {k: (terre.get(k), jb.resolve(x, v)) for k, x in q.items() if terre.get(k) != x and 'pressure' not in str(x)})
print('== triangles par configuration')
for c, (O, v) in R.items():
    n = 0; man = []; js = json.load(open(MO.CACHE)) if os.path.exists(MO.CACHE) else {}
    for p, off in [(p, 0) for p in O]:
        for r in C.P[p].get('flexbodies', [])[1:]:
            if isinstance(r, list) and ('wheel' in r[0] or 'tire' in r[0]) and r[0] in G: n += len(G[r[0]])
    print('  ', c, 'roues, pneus et secours', n)
for d in C.P.values():                                                                        # marge_roues reconnait la roue a son nom : wheel_... et tire_...
    for r in d.get('flexbodies', [])[1:]:
        if isinstance(r, list) and re.match('cherrier_rally2_(wheel_|tire_)', r[0]): G[r[0][16:]] = G[r[0]]; r[0] = r[0][16:]
print('== marges en mm : neige, terre'); A = {c: m.analyse(c, 0., G, parle=False) for c in R}
for b in ('avant', 'arriere'): print(b, 'pneu neige', [x.round(1).tolist() for x in A['rally2_snow'][b, 'roue']], '| terre', [x.round(1).tolist() for x in A['rally2_gravel'][b, 'roue']])
X, Y = A['rally2_snow'], A['rally2_gravel']; L = [(X[k][0]*1000, Y[k][0]*1000 if k in Y else 999, k) for k in X if len(k) == 4 and k[2] == 'pneu']
for a, b, k in sorted(L, key=lambda x: x[0]):
    if a < 30 or a < b - 3 and a < 45: print('   %-8s %-40s %-18s neige %4.0f   terre %4.0f %s' % (k[0], k[1], k[3], a, b, 'MOINS BIEN' if a < b - .5 else ''))
