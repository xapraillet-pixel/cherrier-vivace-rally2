# Tenue des baquets : a combien de g la premiere poutre plie, et de combien le baquet reste deplace apres un choc. Occupant de 89 kg.
#   python Outils/siege_tenue.py <dossier vivace du mod> [cockpit.jbeam a essayer]
# Le plancher est suppose rigide (points de caisse fixes). Le jeu ajoute ses propres mouvements de caisse : c'est une comparaison, pas une prevision.
import sys, os, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
R = I + '/../'; V = sys.argv[1]; OFF = R + 'Voiture du jeu/vehicles/vivace'; num = jb.num
def lit(mod):
    P = jb.load_parts([R + 'Voiture du jeu/vehicles', R + 'Voiture du jeu/common_jbeam'] + ([V] if mod else []))
    if mod and len(sys.argv) > 2: P.update(jb.parse(open(sys.argv[2], encoding='utf8').read()))
    f = V + '/rally2_gravel.pc' if mod else OFF + '/gravel_SQ.pc'; pc = jb.parse(open(f, encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); return P, pc, jb.build(P, O, pc.get('vars'))
def siege(P, pc, nd, c):
    mont = pc['parts'].get('vivace_seat_F' + c); base = next(r for r in P[mont]['slots2'][1:] if r[0] == 'race_seat_F' + c); s = pc['parts'].get('race_seat_F' + c) or base[3]; mv = base[5]['nodeMove']; mv = np.array([mv['x'], mv['y'], mv['z']], float)
    rot = base[5].get('nodeRotate1') or base[5].get('nodeRotate'); rx = np.radians((rot or {}).get('x', 0)); M = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    N = {}; d = {}; f = lambda q: q.split("'")[1] + 'F' + c if q[0] == '$' else q
    for r in P[s]['nodes'][1:]:
        if isinstance(r, dict): d.update(r)
        else: e = {**d, **next((x for x in r[4:] if isinstance(x, dict)), {})}; N[f(r[0])] = [M @ np.array(r[1:4], float) + mv, float(e['nodeWeight'])]
    B = []
    for p in (s, mont):
        d = {}
        for r in P[p]['beams'][1:]:
            if isinstance(r, dict): d.update(r); continue
            a, b = f(r[0]), f(r[1]); e = {**d, **next((x for x in r[2:] if isinstance(x, dict)), {})}
            if (a in N or b in N) and all(q in N or q in nd for q in (a, b)): B.append((a, b, float(e['beamSpring']), float(e['beamDamp']), num(e.get('beamDeform'), 1e30), 'SUPPORT' in str(e.get('beamType')), num(e.get('beamPrecompression'), 1.)))
    return N, B
def essai(N, B, nd, u, g, tenu=.06, occ=89., dt=.00025):                       # impulsion en demi-sinus dans le repere de la caisse ; renvoie deplacement restant (mm) et maxi
    k = list(N); X0 = np.array([N[q][0] for q in k]); m = np.array([N[q][1] for q in k]); w = np.array([0 if q.endswith('4_F' + q[-1]) else (1/6) for q in k])*occ
    ext = sorted({q for b in B for q in b[:2] if q not in N}); XE = np.array([nd[q]['pos'] for q in ext], float).reshape(-1, 3); al = k + ext; ix = {q: i for i, q in enumerate(al)}; A = np.array([ix[b[0]] for b in B]); C = np.array([ix[b[1]] for b in B]); K, D, DF, PR = (np.array([b[i] for b in B]) for i in (2, 3, 4, 6)); SU = np.array([b[5] for b in B])
    X = np.vstack([X0, XE]); X00 = X.copy(); L0 = np.linalg.norm(X[C] - X[A], axis=1); L0 = np.where(SU, L0*PR, L0); W = np.zeros_like(X); mt = np.r_[m + w, np.full(len(ext), 1e12)]; mx = 0; cr = max(np.sqrt(4*K[(A == i) | (C == i)].sum()/m[i])*.0005 for i in range(len(k)))/2
    for it in range(int((tenu + .25)/dt)):
        t = it*dt; d = X[C] - X[A]; L = np.linalg.norm(d, axis=1); n = d/L[:, None]; f = K*(L - L0) + 0; ex = np.abs(f) - DF; y = (ex > 0) & ~(SU & (L > L0)); L0 += np.where(y, np.sign(f)*ex/np.maximum(K, 1), 0); f = np.clip(f, -DF, DF) + D*((W[C] - W[A])*n).sum(1); f = np.where(SU & (L > L0), 0, f)
        F = np.zeros_like(X); np.add.at(F, A, f[:, None]*n); np.add.at(F, C, -f[:, None]*n); a = F/mt[:, None]; a[:len(k)] += 9.81*g*np.sin(np.pi*t/tenu)*u if t < tenu else 0; a[len(k):] = 0; W = W + a*dt; X = X + W*dt; mx = max(mx, np.linalg.norm(X[:6] - X00[:6], axis=1).max())
    return 1000*np.linalg.norm(X[:6] - X00[:6], axis=1).max(), 1000*mx, cr
AX = {'saut (vers le bas)': (0, 0, -1), 'rebond (vers le haut)': (0, 0, 1), 'choc de face': (0, -1, 0), 'choc arriere': (0, 1, 0), 'choc de cote': (1, 0, 0)}
if __name__ == '__main__':
    for nom, mod in (('JEU', 0), ('NOUS', 1)):
        P, pc, (nd, bm, _) = lit(mod)
        for c in 'LR':
            N, B = siege(P, pc, nd, c); print('%s baquet F%s : %d attaches et poutres, %.1f kg' % (nom, c, len(B), sum(q[1] for q in N.values())))
            for a, u in AX.items(): r = [essai(N, B, nd, np.array(u, float), g) for g in (5, 10, 20, 40)]; print('   %-22s reste deplace apres 5 / 10 / 20 / 40 g : %s mm   (maxi %s) stabilite %.2f' % (a, ' / '.join('%4.0f' % q[0] for q in r), ' / '.join('%4.0f' % q[1] for q in r), r[0][2]))
