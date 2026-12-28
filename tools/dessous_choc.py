# Protections a la reception d'un saut : force maximale dans chaque attache, calcul ELASTIQUE (sans pli, donc plus severe que le jeu). Caisse = bloc rigide, sol dur, seule la protection touche.
# Dit si une protection tient une reception ; ne dit PAS quand elle s'arrache dans le jeu.   python Outils/dessous_choc.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, montage as Mo
C = Mo.C; N = Mo.prepare(); pc = jb.parse(open(Mo.T + '/rally2_gravel.pc', encoding='utf8').read()); _, _, O = Mo.monter(pc, N); nd = jb.build(C.P, O, pc.get('vars'))[0]
P = jb.parse(open(os.path.join(I, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace', 'vivace_rally2_underbody.jbeam'), encoding='utf8').read())
def essai(p, M, v, T=.06):
    d = P[p]; X, m, K, a, b, o = {}, {}, [], [], [], {}
    for r in d['nodes'][1:]:
        if isinstance(r, dict): o.update(r)
        else: X[r[0]] = np.array(r[1:4], float); m[r[0]] = {**o, **(r[-1] if isinstance(r[-1], dict) else {})}['nodeWeight']
    loc = list(X); o = {}
    for r in d['beams'][1:]:
        if isinstance(r, dict): o.update(r); continue
        if any(n not in X and n not in nd for n in r[:2]): continue
        K.append((o['beamSpring'], o['beamDamp'], o.get('beamType') == '|SUPPORT', (r[0] in m) + (r[1] in m) == 1, o['beamStrength'])); a.append(r[0]); b.append(r[1])
        for n in r[:2]: X.setdefault(n, np.array(nd[n]['pos'], float))
    ids = {n: i for i, n in enumerate(X)}; x = np.array(list(X.values())); x[:, 2] -= min(X[n][2] for n in loc); n0 = len(loc); W = np.array([m[n] for n in loc]); A = np.array([ids[n] for n in a]); B = np.array([ids[n] for n in b]); k, c = [np.array([q[i] for q in K], float) for i in (0, 1)]; sup = np.array([q[2] for q in K]); att = np.array([q[3] for q in K]) & ~sup
    L0 = np.linalg.norm(x[A] - x[B], axis=1); V = np.zeros_like(x); V[:, 2] = -v; dt = 1.2e-5; mx = np.zeros(len(K)); bas = 0
    for _ in range(int(T/dt)):
        e = x[B] - x[A]; L = np.linalg.norm(e, axis=1); u = e/L[:, None]; F = k*(L - L0) + c*((V[B] - V[A])*u).sum(1); F = np.where(sup & (L > L0), 0, F); mx = np.maximum(mx, np.abs(F)); G = np.zeros_like(x); np.add.at(G, A, F[:, None]*u); np.add.at(G, B, -F[:, None]*u)
        V[:n0] += (G[:n0]/W[:, None] - [0, 0, 9.81])*dt; V[n0:, 2] += (G[n0:, 2].sum()/M - 9.81)*dt; s = (x[:n0, 2] <= 0) & (V[:n0, 2] < 0); V[:n0][s] = 0; x += V*dt; bas = max(bas, -x[n0:, 2].min())
        if V[n0, 2] > 0: break
    return mx[att].max(), np.sort(mx[att])[::-1][:3], mx[sup].max(), V[n0, 2]
if __name__ == '__main__':
    for p, M in (('vivace_underguard_F_rally2_gravel', 750), ('vivace_underguard_M_rally2', 1400), ('vivace_underguard_R_rally2_gravel', 600)):
        for v in (1, 2, 3, 4, 6): r = essai(p, M, v); print('%-36s vitesse restante %d m/s (chute de %.2f m sans suspension) : attache la plus chargee %5.1f kN, appui %5.1f kN' % (p, v, v*v/19.62, r[0]/1000, r[2]/1000))
