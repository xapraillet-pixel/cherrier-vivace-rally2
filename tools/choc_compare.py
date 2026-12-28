# Memes chocs, voiture de rallye officielle (gravel_SQ) contre la notre : deplacement et froissement zone par zone. Hors jeu : compare, ne predit pas.
#   python Outils/choc_compare.py <vivace assemble> [cas ...]      cas : face50 face80 angle50 arriere50 poteau50 petit15 petit25 ...
import sys, os, re, json, inspect, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, arceau_choc as A
R = I + '/../'; OFF = R + 'Voiture du jeu/vehicles/vivace'
s = inspect.getsource(A.choc)
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r("v = {'poteau': 50, 'mur': 80}[cas.split(':')[0]]", "v = VM")
r("X = X0 - c0; mur = X[:, 1].min() - .005", "X = (X0 - c0) @ rot(2, ROT).T; mur = X[:, 1].min() - .005; LIM = X[:, 0].min() + PART*np.ptp(X[:, 0])")
r("mur)) & libre", "mur)) & libre & (sol or X[:, 0] < LIM)" if False else "mur)) & libre; h = h if sol else h & (X[:, 0] < LIM)")
r("return dict(N=N,", "return dict(pli=np.abs(L0/r0 - 1), N=N,")
exec(s, A.__dict__)
CAS = {'petit': (0, 1.01), 'face': (0, 1.01), 'angle': (0, .4), 'arriere': (np.pi, 1.01), 'arangle': (np.pi, .4), 'cote': (np.pi/2, 1.01)}
def lancer(car, cas):
    n, v = re.match(r'(\D+)(\d+)', cas).groups(); A.VM = float(v)
    if n == 'poteau': A.ROT, A.PART = 0, 1.01; return A.choc(car, 'poteau', T=.2)
    A.ROT, A.PART = CAS[n]; return A.choc(car, 'mur', T=.2)
def charge(V, pc, extra=None):
    P = jb.load_parts([R + 'Voiture du jeu/vehicles', R + 'Voiture du jeu/common_jbeam'] + ([V] if V else [])); q = jb.parse(open(pc, encoding='utf8').read()); O = jb.assemble(P, q['parts'], 'vivace')
    nd, bm, _ = jb.build(P, O, q.get('vars')); T = [t[:3] for p in O for t in (P[p].get('triangles') or [])[1:] if isinstance(t, list) and len(t) > 2 and all(isinstance(z, str) and z in nd for z in t[:3])]
    ver = {}                                                                              # verrous (portes, capot, hayon) : dans le jeu ce sont des coupleurs, ici les deux points n'en font qu'un, donc un verrou ne lache jamais
    for p in O:
        for k in P[p].values():
            if isinstance(k, dict) and isinstance(k.get('couplerNodes'), list):
                for q in k['couplerNodes'][1:]:
                    if q[0] in nd and q[1] in nd and np.linalg.norm(np.subtract(nd[q[0]]['pos'], nd[q[1]]['pos'])) < .03: ver[q[1]] = q[0]
    for b, a in ver.items(): nd[a]['p'] = {**nd[a]['p'], 'group': A.liste(nd[a]['p'].get('group')) + A.liste(nd[b]['p'].get('group'))}; nd[a]['w'] += nd[b]['w']; del nd[b]
    bm = [(ver.get(b[0], b[0]), ver.get(b[1], b[1]), *b[2:]) for b in bm]; T = [[ver.get(z, z) for z in t] for t in T]; print('verrous', ver)
    bm = [b for b in bm if b[0] in nd and b[1] in nd and np.linalg.norm(np.subtract(nd[b[0]]['pos'], nd[b[1]]['pos'])) >= 1e-4]; return (nd, bm, T, O), P
def deux(V): return {'jeu': charge(None, OFF + '/gravel_SQ.pc')[0], 'nous': charge(V, V + '/rally2_gravel.pc')[0]}
ZONES = {'pare-chocs av': ('vivace_bumper_F', 'vivace_bumper_race_F'), 'lame av': ('vivace_lip_rally|cherrier_rally2_splitter', 'vivace_lip_rally'), 'calandre poutre': ('vivace_bumperbar_F', 'vivace_frontbeam'), 'capot': ('vivace_hood', 'vivace_hood_b'), 'aile av G': ('vivace_fender_FL', 'vivace_fender_cut_FL'), 'elarg av G': ('vivace_fenderflare_FL', 'vivace_fenderflare_race_FL'),
    'phare G': ('vivace_headlight_L', 'vivace_headlight_frame_L'), 'porte av G': ('vivace_door_FL', 'vivace_door_FL'), 'porte ar G': ('vivace_door_RL', 'vivace_door_RL'), 'bas de caisse G': ('vivace_sideskirt_L', 'vivace_sideskirt_race_L'), 'elarg ar G': ('vivace_fenderflare_RL', 'vivace_fenderflare_race_RL'), 'pare-chocs ar': ('vivace_bumper_R', 'vivace_bumper_race_R'), 'hayon': ('vivace_tailgate', 'vivace_tailgate_a'), 'aileron': ('vivace_spoiler_rally|cherrier_rally2_rear_wing', 'vivace_wing_rally'), 'feu ar G': ('vivace_taillight_L', 'vivace_taillight_L'),
    'pare-brise': ('vivace_windshield', 'vivace_windshield'), 'toit prise air': ('vivace_roofscoop', 'vivace_roofscoop'), 'caisse': ('vivace_body', 'vivace_body'), 'arceau': ('vivace_rollcage|vivace_body', 'vivace_rollcage'), 'moteur': ('vivace_engine', 'vivace_engine_i4'), 'boite': ('vivace_engine|vivace_transmission', 'vivace_transmission'), 'echangeur': ('vivace_intercooler', 'vivace_intercooler'), 'radiateur': ('vivace_radiator', 'vivace_radiator'), 'echappement': ('vivace_exhaust', 'vivace_exhaust_race'), 'protege av': ('vivace_skidplate_F', 'vivace_skidplate_F'), 'protege milieu': ('vivace_skidplate_M', 'vivace_skidplate_M')}
def groupe(x): return set(A.liste(x['p'].get('group')))
_m = {}
def points(n):
    if n not in _m: P = A.maille(OFF + '/vivace.dae', n)[0]; _m[n] = P[np.random.default_rng(1).permutation(len(P))[:500]]
    return _m[n]
def mesure(car, D, z):                                                                    # memes points de la piece officielle, colles aux points physiques de chaque voiture
    nd, bm = car[:2]; g = set(ZONES[z][0].split('|')); P = points(ZONES[z][1]); Z = A.peau(P, D, nd, g); d = np.linalg.norm(Z - P, axis=1)*1000; a, b = P - P.mean(0), Z - Z.mean(0); U, _, Vt = np.linalg.svd(a.T @ b); O = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt; f = np.linalg.norm(a @ O - b, axis=1)*1000
    dans = [bool(g & groupe(nd[q[0]])) + bool(g & groupe(nd[q[1]])) for q in bm]; att = [i for i, q in enumerate(dans) if q == 1 and jb.num(bm[i][2].get('beamStrength'), 1e30) < 1e20]; cas = [not D['al'][i] for i in att]
    return dict(depl=d.mean(), froisse=f.mean(), f95=np.percentile(f, 95), arrache=100*np.mean(cas) if att else 0, natt=len(att))
def degats(car, D):                                                                       # evenements que le jeu compte pour la panne : poutres au-dessus de leur seuil, et cassees
    r = {}
    for b, p, a in zip(car[1], D['pli'], D['al']):
        for g in A.liste(b[2].get('deformGroup')):
            if isinstance(g, str) and g.startswith(('mainEngine', 'radiator', 'gearbox', 'oil', 'cool')): e = r.setdefault(g, [0, 0, 0]); e[0] += 1; e[1] += p > max(jb.num(b[2].get('deformationTriggerRatio'), 1.), 1e-4); e[2] += not a
    return r
CS = ['petit15', 'petit25', 'face50', 'face80', 'angle50', 'arriere30', 'arriere50', 'arangle40', 'cote40', 'poteau50']
def tableau(C, cas=CS, detail=True):
    T = {}
    for c in cas:
        D = {k: lancer(v, c) for k, v in C.items()}
        if any(d is None for d in D.values()): print(c, 'diverge', [k for k in D if D[k] is None]); continue
        for z in ZONES: T[c, z] = {k: mesure(C[k], D[k], z) for k in C}
        T[c, 'degats'] = {k: degats(C[k], D[k]) for k in C}
    if detail:
        k0, k1 = list(C)[0], list(C)[-1]
        for c in cas:
            if (c, 'capot') not in T: continue
            print('== %s  (%s / %s)   deplacement mm | froissement moyen mm | p95 | attaches arrachees %%' % (c, k0, k1))
            for z in ZONES:
                a, b = T[c, z][k0], T[c, z][k1]
                if max(a['froisse'], b['froisse']) > 4 or max(a['arrache'], b['arrache']) > 5: print('  %-16s %5.0f %5.0f | %4.0f %4.0f | %4.0f %4.0f | %3.0f %3.0f %s' % (z, a['depl'], b['depl'], a['froisse'], b['froisse'], a['f95'], b['f95'], a['arrache'], b['arrache'], '<<' if abs(a['froisse'] - b['froisse']) > max(6, .35*a['froisse']) or abs(a['arrache'] - b['arrache']) > 30 else ''))
            print('  pannes', T[c, 'degats'])
    return T
if __name__ == '__main__': C = deux(sys.argv[1]); tableau(C, sys.argv[2:] or CS)
