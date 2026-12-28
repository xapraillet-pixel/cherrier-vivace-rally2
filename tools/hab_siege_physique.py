# Siege du copilote abaisse et couche : memes poutres que le jeu, nouvelles positions. Raideur, vibration et distances avant / apres.   python Outils/hab_siege_physique.py [vivace_rally2_cockpit.jbeam]
import sys, os, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, hab_sieges as H
R = I + '/../'; M = R + 'Mod/cherrier_rally2/vehicles/vivace'; F = [R + 'Voiture du jeu/vehicles', R + 'Voiture du jeu/common_jbeam', M]; P = jb.load_parts(F)
if len(sys.argv) > 1: P.update({k: v for k, v in jb.parse(open(sys.argv[1], encoding='utf8').read()).items()})
pc = json.load(open(M + '/rally2_gravel.pc')); O = jb.assemble(P, pc['parts'], 'vivace'); N, B, V = jb.build(P, O, pc['vars'])
def siege(part, c, pose):                                                                # noeuds du siege poses, poutres internes et attaches
    loc = {}; d = {}
    for r in P[part]['nodes'][1:]:
        if isinstance(r, dict): d.update(r)
        else: e = {**d, **next((x for x in r[4:] if isinstance(x, dict)), {})}; loc[r[0].split("'")[1] + 'F' + c] = (pose(np.array(r[1:4], float)), float(e['nodeWeight']))
    L = []
    for sec in (P[part], P['vivace_race_seat_F%s_rally2' % c]):
        d = {}
        for r in sec['beams'][1:]:
            if isinstance(r, dict): d.update(r)
            else:
                a, b = [(q.split("'")[1] + 'F' + c if q[0] == '$' else q) for q in r[:2]]
                if a in loc and (b in loc or b in N): L.append((a, b, float(d['beamSpring']), float(d['beamDamp']), d['beamType'], float(d['beamDeform'])))
    return loc, L
def bilan(nom, loc, L):
    k = list(loc); n = len(k); K = np.zeros((3*n, 3*n)); C = K.copy(); sup = [l for l in L if 'SUPPORT' in l[4]]
    for a, b, s, d, t, _ in L:
        if 'SUPPORT' in t: continue
        q = loc[b][0] if b in loc else np.array(N[b]['pos']); u = q - loc[a][0]; l = np.linalg.norm(u); u /= l; i = k.index(a)
        for M_, v in ((K, s), (C, d)):
            m = v*np.outer(u, u); M_[3*i:3*i+3, 3*i:3*i+3] += m
            if b in loc: j = k.index(b); M_[3*j:3*j+3, 3*j:3*j+3] += m; M_[3*i:3*i+3, 3*j:3*j+3] -= m; M_[3*j:3*j+3, 3*i:3*i+3] -= m
    m = np.repeat([loc[a][1] for a in k], 3); A_ = K/np.sqrt(np.outer(m, m)); w = np.sqrt(np.maximum(np.linalg.eigvalsh(A_), 0)); hz = w/2/np.pi
    cr = max((2*sum(l[2] for l in L if a in l[:2] and 'SUPPORT' not in l[4])/loc[a][1])**.5 for a in k)*.0005
    print('%-22s %d poutres, %d appuis ; vibration propre la plus basse %.0f Hz, puis %.0f ; critere de stabilite %.2f (instable a 2 ; valeurs du jeu) ; tete du siege poussee de cote par 1 000 N : %.1f mm' % (nom, len(L) - len(sup), len(sup), hz[0], hz[1], hz[-1]*2*np.pi*.0005, 1000*np.linalg.solve(K, np.eye(3*n)[3*k.index(next(q for q in k if '3l' in q))]*1000)[3*k.index(next(q for q in k if '3l' in q))]))
o = H.ORI; S = 'cherrier_rally2_race_seat'
for c, sg in (('L', 1), ('R', -1)):
    loc, L = siege(S, c, lambda q: q + o + [sg*H.OX, 0, 0]); bilan('F%s, place d\'avant' % c, loc, L)
loc, L = siege(S, 'L', lambda q: H.mv(q + o, 1) + [H.OX, 0, 0]); bilan('FL, plus bas', loc, L); print('   point bas du siege pilote z %.3f' % min(q[2] for q, _ in loc.values()))
nv = lambda q: H.mv(q + o, -1) + [-H.OXD, 0, 0]; loc, L = siege(S, 'R', nv); bilan('FR, plus bas et couche', loc, L)
for a, (q, m) in loc.items(): print('   %-16s %s' % (a, q.round(3)))
# collisions : noeuds qui touchent, contre toutes les surfaces de la voiture
T = []
for p in O:
    d = {}
    for r in P[p].get('triangles', [])[1:]:
        if isinstance(r, dict): d.update(r)
        elif all(isinstance(q, str) and q in N for q in r[:3]) and 'occupant' not in p and 'seat' not in p: T.append((p, [N[q]['pos'] for q in r[:3]]))
import hab_camera as CA
tr = np.array([t for _, t in T]); ex = lambda q: H.mv(q, -1)
libre = [('seatGeneric2%s_FR' % s) for s in 'lr']      # comme les noeuds bas de l'occupant : sans contact avec la caisse, par la variable prevue dans la piece du jeu
pts = [(a, q) for a, (q, _) in loc.items() if '4' not in a and a not in libre] + [(a.split("..'")[-1], ex(np.array(v['pos'])) + [0*1, 0, 0]) for a, v in N.items() if v['part'] == 'occupant_generic' and 'ref' not in a and not a.endswith(("'2l'", "'2r'"))]
pts = [(a, np.array([q[0] + (H.OX - H.OXD if a not in loc else 0), q[1], q[2]])) for a, q in pts]
r = [(d, a, T[i][0]) for (a, q), (d, i) in zip(pts, CA.distance(np.array([q for _, q in pts]), tr))]; print('noeuds du siege et de l\'occupant -> surfaces de la voiture :'); [print('   %5.0f mm  %-16s %s' % (1000*d, a, p)) for d, a, p in sorted(r)[:7]]
print('oeil %s ; occupant pose par notre lecteur, cote pilote : tete %s' % (np.round(H.mv(CA.oeil(x=-H.OXD), -1), 3), np.round(next(np.array(v['pos']) for a, v in N.items() if a.endswith("..'6'")), 3)))
