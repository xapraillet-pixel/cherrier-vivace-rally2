# Aileron : appui, tenue sous l'effort de l'air, traversees hayon ferme et ouvert.   python Outils/ext_controle.py   (lancer montage.py avant)
import os, sys, math, itertools, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_jeu as J, controle as C, mesure_aero as MA
D = J.physique()['vivace_spoiler_works_rally2']; num = lambda x: 1e30 if x == 'FLT_MAX' else float(x)
W = {r[0]: np.array(r[1:4], float) for r in D['nodes'][1:] if isinstance(r, list)}; H = {'t1': (0, 1.37, 1.392), 't2': (0, 1.665, 1.332)}; [H.update({n + c: (s*x, y, z)}) for n, x, y, z in (('t1', .599, 1.36, 1.348), ('t2', .587, 1.558, 1.319), ('t3', .25, 1.912, 1.003)) for c, s in (('r', -1), ('l', 1))]; H = {k: np.array(v, float) for k, v in H.items()}
nn = list(W); ix = {n: i for i, n in enumerate(nn)}; K = np.zeros((36, 36)); c = {}; BM = []; RU = {}
for r in D['beams'][1:]:
    if isinstance(r, dict): c.update(r); continue
    a, b = r; pa, pb = W.get(a, H.get(a)), W.get(b, H.get(b)); d = pb - pa; l = np.linalg.norm(d); d /= l; k = num(c['beamSpring']); BM.append((a, b, d, k, num(c['beamDeform']), l)); RU[a, b] = num(c['beamStrength'])
    for n, m, s in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
        if n in ix and m in ix: K[3*ix[n]:3*ix[n] + 3, 3*ix[m]:3*ix[m] + 3] += s*k*np.outer(d, d)
v = np.linalg.eigvalsh(K); print('raideur la plus faible %.0f N/m (0 = mecanisme)' % v[0]); m = .36; print('modes propres (Hz)', np.round(np.sqrt(v[:5]/m)/2/math.pi, 1), ' stabilite max dt2.k/m = %.2f (limite 4)' % (v[-1]/m/2000**2))
def charge(kmh, g=0):                                                                    # appui et trainee mesures a 150 km/h, repartis sur les 8 noeuds de la lame
    F = np.zeros(36); q = (kmh/150)**2
    for n in nn:
        if n[2] in '12': F[3*ix[n] + 2] -= APPUI*q/8; F[3*ix[n] + 1] += TRAINEE*q/8
        F[3*ix[n] + 2] -= g*9.81*m
    return F
def aero(parts_nom):
    q = .5*1.2*(150/3.6)**2; X = W; s = z = 0; c = {}
    for r in D['triangles'][1:]:
        if isinstance(r, dict): c.update(r); continue
        o = {**c, **(r[3] if len(r) > 3 else {})}; P = [X[n] for n in r[:3]]; n = np.cross(P[1] - P[0], P[2] - P[0])/2; A = np.linalg.norm(n); n /= A; a = math.asin(min(abs(n[1]), 1)); u = np.array([n[0], 0, n[2]]); u /= np.linalg.norm(u) + 1e-9; s += u[2]*q*A*o.get('liftCoef', o['dragCoef'])/100*math.sin(2*a)*(-1 if n[1] < 0 else 1)*(a < o.get('stallAngle', .58)); z += q*A*o['dragCoef']/100*math.sin(a)**2; 
    return -s, z
APPUI, TRAINEE = aero(None); print('a 150 km/h : appui %.0f N, trainee %.0f N (aileron du jeu 241 N et 18 N, meme formule)' % (APPUI, TRAINEE))
for t, F in (('200 km/h', charge(200)), ('200 km/h + bosse 10 g', charge(200, 10)), ('bosse 25 g', charge(0, 25)), ('200 km/h + bosse 25 g', charge(200, 25)), ('atterrissage 40 g', charge(0, 40))):
    x = np.linalg.solve(K, F).reshape(-1, 3); r_ = max((abs(k*((x[ix[b]] if b in ix else 0*d) - (x[ix[a]] if a in ix else 0*d)) @ d)/RU[a, b], a, b) for a, b, d, k, f, l in BM if a in H or b in H); print('   attache la plus proche de la rupture %s-%s : marge x %.1f' % (r_[1], r_[2], 1/r_[0])); e = max((abs(k*((x[ix[b]] if b in ix else 0*d) - (x[ix[a]] if a in ix else 0*d)) @ d)/f, a, b) for a, b, d, k, f, l in BM); print('%-24s deplacement max %.1f mm, poutre la plus chargee %s-%s a %.0f %% du pli' % (t, 1000*np.linalg.norm(x, axis=1).max(), e[1], e[2], 100*e[0]))
# --- traversees : points du modele contre la voiture, puis hayon ouvert (charniere = t1r-t1l)
Z = np.load(I + '/../3D/ext_aileron.npz'); S = np.load('D:/rallye2_livree/scene.npz'); Q = np.concatenate([Z[k] for k in Z.files if k.endswith('|p')]); f = lambda t: np.concatenate([S[k].reshape(-1, 3, 3) for k in S.files if k.endswith('|p') and t(k.split('|')[1])])
def coupe(A, B):                                                                         # aretes de A qui percent un triangle de B
    out = []; lo, hi = A.reshape(-1, 3).min(0) - .01, A.reshape(-1, 3).max(0) + .01; B = B[(B.max(1) > lo).all(1) & (B.min(1) < hi).all(1)]
    if not len(B): return np.zeros((0, 3))
    e1, e2 = B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]
    for i, j in ((0, 1), (1, 2), (2, 0)):
        for o, d in zip(A[:, i], A[:, j] - A[:, i]):
            h = np.cross(d, e2); a = (e1*h).sum(1); ok = abs(a) > 1e-14; a = np.where(ok, a, 1); s = o - B[:, 0]; u = (s*h).sum(1)/a; q = np.cross(s, e1); v = (q @ d)/a; t = (e2*q).sum(1)/a
            if (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)).any(): out.append(o + d*t[ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1)][0])
    return np.array(out).reshape(-1, 3)
hay = f(lambda n: 'tailgate' in n and not n.endswith('_dmg')); toit = f(lambda n: n in ('vivace_roof', 'vivace_body', 'vivace_rallyantenna', 'vivace_rallyantenna_base', 'vivace_roofscoop'))
p = coupe(Q, hay); print('contacts avec le hayon :', len(p), 'boite', p.min(0).round(3) if len(p) else '', p.max(0).round(3) if len(p) else ''); print('contacts avec le toit, hayon ferme :', len(coupe(Q, toit)))
o = np.array([0, 1.36, 1.348])
for a in range(15, 91, 15): c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]]); q = (Q - o) @ R.T + o; print('hayon ouvert %d degres : contacts avec le toit %d' % (a, len(coupe(q, toit))), end=' ; ')
sil = f(lambda n: n in ('vivace_roof', 'vivace_body')); print('\nsommet aileron %.3f m, toit %.3f, prise d air %.3f' % (Q[..., 2].max(), sil[..., 2].max(), f(lambda n: n == 'vivace_roofscoop')[..., 2].max()), '; arriere aileron y %.3f, pare-chocs %.3f' % (Q[..., 1].max(), f(lambda n: 'bumper' in n)[..., 1].max()))
