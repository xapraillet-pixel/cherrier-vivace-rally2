# Vitres et lampes, retours du pilote d'essai du 29/12/2026. Pose sur une version assemblee par envoi_complet.py, jamais sur Mod/.   python Outils/vitres_lots.py <vivace assemble> [essai]
# Vitres laterales en polycarbonate : solides, mais elles sortent entieres quand on les pousse vers l'exterieur (coup de pied pour sortir de la voiture). Lunette arriere en verre. Lampes d'angle plus faciles a arracher.
import os, sys, re, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
num = jb.num; MASSE = .40                                                                 # par point, 3 points : 1,2 kg, plaque de 0,30 m2 en 3 mm a 1 200 kg/m3
VI = {'F': dict(pts=((-.44, .985), (.21, 1.03), (.08, 1.30)), cadre=('d7', 'd8', 'd9', 'd10', 'd11', 'd12', 'd13'), appui='d14', pli=1500, casse=0), 'R': dict(pts=((.42, 1.055), (1.02, 1.045), (.72, 1.31)), cadre=('d20', 'd21', 'd22', 'd23', 'd24', 'd25', 'd26', 'd27'), appui='d28', pli=1200, casse=0)}
SORTIE = {'F': 1700., 'R': 1300.}                                                         # effort vers l'exterieur qui l'ejecte (N) : un coup de pied en donne 2 000 a 4 000, l'air a 200 km/h en aspire 570
RAIDE = 60000
def poutres(nd, X, z, s, casse):                                                          # liens de la vitre : cadre le plus proche, plus appui interieur qui ne resiste qu'a l'enfoncement
    B = []
    for i, x in enumerate(X):
        v = sorted((np.linalg.norm(np.subtract(nd[n + s], x)), n + s) for n in VI[z]['cadre'])[:3]; B += [(i, n, 'N') for _, n in v]
        B += [(i, VI[z]['appui'] + s, 'N'), (i, VI[z]['appui'] + s, 'S')]
    return B
def tenue(nd, X, B, z, s, casse, sens, F=None):                                           # effort applique au milieu de la vitre, cadre fixe : valeur ou un lien casse
    X0 = np.array(X, float); n = np.cross(X0[1] - X0[0], X0[2] - X0[0]); n /= np.linalg.norm(n); n = n*np.sign(n[0])*(1 if s == 'l' else -1)*sens; x = X0.copy(); W = 0*x; m = MASSE; L = {}; P = [(i, np.array(nd[q], float), t, np.linalg.norm(X0[i] - nd[q])) for i, q, t in B]; r0 = [(a, b, np.linalg.norm(X0[a] - X0[b])) for a, b in ((0, 1), (1, 2), (0, 2))]; dt = 1/8000
    for it in range(12000):
        f = 6000*it/12000; A = np.tile(n*f/3, (3, 1))
        for i, q, t, l in P:
            d = q - x[i]; k = np.linalg.norm(d); e = k - l
            if t == 'S' and e > 0: continue
            T = (RAIDE*4 if t == 'S' else RAIDE)*e; A[i] += d/k*T
            if t == 'N' and abs(T) > casse: return f, 1000*np.linalg.norm(x - X0, axis=1).max()
        for a, b, l in r0: d = x[b] - x[a]; k = np.linalg.norm(d); g = d/k*200000*(k - l); A[a] += g; A[b] -= g
        W = (W + A/m*dt)*.985; x = x + W*dt
    return 6000, 1000*np.linalg.norm(x - X0, axis=1).max()
def lire(q): return jb.parse(open(q, encoding='utf8').read())
def vitres(V, D, nd, bavard=True):
    import voir_jeu as G; d = G.Dae(V + '/cherrier_rally2_panels.dae'); o = {}
    for z in 'FR':
        Q = np.concatenate([x[0] for x in d.lit('cherrier_rally2_window_%sL' % z).values()]).reshape(-1, 3); c = np.linalg.lstsq(np.c_[np.ones(len(Q)), Q[:, 1:], Q[:, 2]**2], Q[:, 0], rcond=None)[0]; X = [(float(np.dot(c, (1, y, h, h*h))), y, h) for y, h in VI[z]['pts']]; B = poutres(nd, X, z, 'l', 0); lo, hi = 200., 6000.
        for _ in range(12):
            m = (lo + hi)/2; lo, hi = (m, hi) if tenue(nd, X, B, z, 'l', m, 1)[0] < SORTIE[z] else (lo, m)
        casse = int(round(hi, -1)); print('vitre %s : lien %d N ; ejectee vers l\'exterieur a %.0f N, vers l\'interieur a %.0f N ; jeu a l\'effort de l\'air 570 N compris' % (z, casse, tenue(nd, X, B, z, 'l', casse, 1)[0], tenue(nd, X, B, z, 'l', casse, -1)[0]))
        for s, S in (('l', 'L'), ('r', 'R')):
            p = D['vivace_doorglass_%s%s_works_rally2' % (z, S)]; k = 1 if s == 'l' else -1; g = 'cherrier_rally2_window_%s%s' % (z, S); w = ['cr2w%s%d%s' % (z.lower(), i + 1, s) for i in range(3)]; bg = 'doorwindow_%s%s' % (z, S)
            for r in p['flexbodies']:
                if isinstance(r, list) and r[0] in (g, 'cherrier_rally2_crew_%s%s' % (z, S)): r[1] = [g]
            p['nodes'] += [{'nodeMaterial': '|NM_PLASTIC', 'frictionCoef': .5}, {'nodeWeight': MASSE}, {'collision': True}, {'selfCollision': False}, {'group': g}] + [[n, round(k*x[0], 4), x[1], x[2]] for n, x in zip(w, X)] + [{'group': ''}, {'selfCollision': True}]
            b = [{'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}, {'deformLimitExpansion': ''}, {'beamSpring': 200000, 'beamDamp': 12}, {'beamDeform': 30000, 'beamStrength': 'FLT_MAX'}, [w[0], w[1]], [w[1], w[2]], [w[0], w[2]], {'breakGroup': bg}, {'beamSpring': RAIDE, 'beamDamp': 15}, {'beamDeform': casse*3, 'beamStrength': casse}]
            f = lambda n: n[:-1] + s; b += [[w[i], f(n)] for i, n, t in B if t == 'N'] + [{'beamType': '|SUPPORT', 'beamLongBound': 4}, {'beamSpring': RAIDE*4}, {'beamDeform': 20000, 'beamStrength': 40000}] + [[w[i], f(n), {'breakGroupType': 1}] for i, n, t in B if t == 'S']; p['beams'] += b + [{'breakGroup': ''}, {'beamType': '|NORMAL', 'beamLongBound': 1}]
def jours(V, large=.013, rentre=.003):                                                    # jour de 2 a 4 mm entre la vitre et le cadre : le bord noir passe derriere le cadre, comme une plaque vissee
    import voir_jeu as G, dae_outils as DO; f = V + '/cherrier_rally2_panels.dae'; d = G.Dae(f); t = open(f, encoding='utf8').read(); tot = 0
    for nom in ('window_FL', 'window_FR', 'window_RL', 'window_RR'):
        P, N, U, U2 = d.lit('cherrier_rally2_' + nom)['cherrier_rally2_window']; X, i = np.unique(P.reshape(-1, 3).round(5), axis=0, return_inverse=True); F = i.ravel().reshape(-1, 3); q = np.concatenate((F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]])); c = np.concatenate([np.stack((np.arange(len(F)), np.full(len(F), k)), 1) for k in range(3)]); _, j, n = np.unique(np.sort(q, 1), axis=0, return_inverse=True, return_counts=True); lib = np.flatnonzero(n[j.ravel()] == 1); suiv = {}
        for k in lib: suiv.setdefault(q[k, 0], []).append(k)
        best, reste = [], set(lib)
        while reste:                                                                      # boucles de bords libres : on garde la plus grande, le tour de la vitre
            k = reste.pop(); b = [k]
            while True:
                r = next((x for x in suiv.get(q[b[-1], 1], []) if x in reste), None)
                if r is None: break
                reste.remove(r); b.append(r)
            y = X[q[b, 0]][:, 1:]; a = abs(np.sum(y[:, 0]*np.roll(y[:, 1], -1) - y[:, 1]*np.roll(y[:, 0], -1)))/2
            if q[b[-1], 1] == q[b[0], 0] and a > (best[0] if best else 0): best = [a, b]
        a, b = best; m = len(b); s = np.sign(X[:, 0].mean()); A = X[q[b, 0]]; T = c[b]; no = N[T[:, 0], T[:, 1]]; uv = U[T[:, 0], T[:, 1]]; u2 = U2[T[:, 0], T[:, 1]]; pl = np.linalg.lstsq(np.c_[X[:, 1:], np.ones(len(X)), X[:, 2]**2], X[:, 0], rcond=None)[0]; ce = A.mean(0); tg = [(lambda v: v/max(np.linalg.norm(v), 1e-9))(A[(k + 1) % m] - A[k])[1:] for k in range(m)]
        ou = np.array([[t[1], -t[0]] for t in tg]); ou *= np.sign(np.sum(ou*(A[:, 1:] - ce[1:]), 1).sum()); d2 = ou + np.roll(ou, 1, 0); d2 /= np.maximum(np.sum(d2*ou, 1, keepdims=True), .6); B = A.copy(); B[:, 1:] += d2*large; B[:, 0] += (B[:, 1] - A[:, 1])*pl[0] + (B[:, 2] - A[:, 2])*(pl[1] + 2*pl[3]*A[:, 2]) - s*(rentre + .006*np.clip((A[:, 2] - 1.10)/.15, 0, 1))
        Pn = np.concatenate((A, B)); Fn = []
        for k in range(m):
            l = (k + 1) % m
            for z in ((k, l, m + l), (k, m + l, m + k)): v = Pn[list(z)]; Fn.append(z if np.cross(v[1] - v[0], v[2] - v[0]) @ no[k] > 0 else z[::-1])
        t = DO.ajoute(t, 'cherrier_rally2_' + nom, 'cherrier_rally2_window', Pn, np.tile(no, (2, 1)), np.tile(uv, (2, 1)), Fn, np.tile(u2, (2, 1))); tot += len(Fn); print('  %s : tour de %d points, %.3f m2' % (nom, m, a))
    open(f, 'w', encoding='utf8', newline='\n').write(t); print('jours des vitres fermes :', tot, 'triangles')
def porte(D):                                                                             # porte arriere droite du jeu : 24 butees de plus que la gauche ; memes butees des deux cotes
    dr = lambda n: n[:len(n.rstrip('l'))] + 'r'*(len(n) - len(n.rstrip('l'))); G = {tuple(sorted(map(dr, r[:2]))) for r in D['vivace_door_RL_works_rally2']['beams'][1:] if isinstance(r, list)}
    for p in [D['vivace_door_RR_works_rally2']]:
        et, vus, B = {}, {}, []
        nb = {}
        for r in D['vivace_door_RL_works_rally2']['beams'][1:]:
            if isinstance(r, list): k = tuple(sorted(map(dr, r[:2]))); nb[k] = nb.get(k, 0) + 1
        for r in p['beams'][1:]:
            if isinstance(r, list):
                k = tuple(sorted(r[:2])); vus[k] = vus.get(k, 0) + 1
                if vus[k] > nb.get(k, 0): assert et.get('beamType') == '|SUPPORT', r; continue
            else: et.update(r)
            B.append(r)
        print('porte arriere droite :', sum(isinstance(r, list) for r in p['beams'][1:]), '->', sum(isinstance(r, list) for r in B), 'poutres'); p['beams'][1:] = B
def lampes(D):                                                                            # lampes d'angle : 4 000 N par patte, 12 pattes, rien ne les arrachait
    p = D['cherrier_rally2_corner_lights_works']; n = 0
    for r in p['beams']:
        if isinstance(r, dict) and r.get('beamStrength') == 4000: r['beamDeform'], r['beamStrength'] = 700, 1500; n += 1
    assert n == 2
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import choc_compare as K, contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): nd = {n: x['pos'] for n, x in K.charge(V, V + '/rally2_gravel.pc')[0][0].items()}
    q = V + '/vivace_rally2_panels.jbeam'; D = lire(q); vitres(V, D, nd); porte(D); ecrire(q, D); q = V + '/vivace_rally2_lamps.jbeam'; D = lire(q); lampes(D); ecrire(q, D); jours(V); print('vitres et lampes posees')
if __name__ == '__main__': poser(sys.argv[1])
