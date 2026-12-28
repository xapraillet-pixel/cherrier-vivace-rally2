# Jeux autour des nouvelles pieces exterieures (mm) : pot, moteur, aile, vitre, porte ouverte, pneu.   python Outils/ext_pieces_controle.py
import os, sys, pickle, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import marge_roues as m
E = np.load(I + '/../3D/ext_pieces.npz'); Z = np.load('D:/rallye2_livree/scene.npz'); G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb')); S = lambda f: np.concatenate([E[k].reshape(-1, 3, 3) for k in E.files if k.endswith('|p') and f(k)]); g = lambda n: np.concatenate([q[1].reshape(-1, 3, 3) for q in G[n]])
def dist(a, b, pas=.004):
    a, b = m.seme(a.astype(np.float32), pas), m.seme(b.astype(np.float32), pas); lo, hi = np.maximum(a.min(0), b.min(0)) - .12, np.minimum(a.max(0), b.max(0)) + .12; a, b = a[((a > lo) & (a < hi)).all(1)], b[((b > lo) & (b < hi)).all(1)]
    if not len(a) or not len(b): return '> 120'
    d, q = 9, None
    for i in range(0, len(a), 400):
        x = np.linalg.norm(a[i:i+400, None] - b[None], axis=2); k = x.argmin(); 
        if x.flat[k] < d: d, q = x.flat[k], a[i + k//x.shape[1]]
    return '%.0f a (%.2f %.2f %.2f)' % (d*1000, *q)
print('pot / echancrure      ', dist(g('vivace_exhaust_race')[lambda t: t] if 0 else g('vivace_exhaust_race'), S(lambda k: k.startswith(('bas_arriere', 'parechocs')))))
eng = {k: Z[k].reshape(-1, 3, 3) for k in Z.files if k.endswith('|p') and Z[k].size and Z[k].reshape(-1, 3)[:, 1].min() < -1.1 and not any(s in k for s in ('hood', 'fender', 'bumper', 'body', 'windshield', 'wiper', 'logo', 'headlight'))}
v = S(lambda k: k.startswith('sorties')); r = []
for k, t in eng.items():
    t = t[((t.max(1) > v.reshape(-1, 3).min(0) - .06) & (t.min(1) < v.reshape(-1, 3).max(0) + .06)).all(1)]
    if len(t): r.append((dist(v, t), k.split('|')[1]))
print('sorties / dessous capot', sorted(r, key=lambda x: float(x[0].split()[0].replace('>', '999')))[:4] or 'rien a moins de 60')
f = I + '/../3D/moteur_rally2_final.npz'; M = np.load(f, allow_pickle=True); print('fichier moteur', M.files[:6])
rt = S(lambda k: k.startswith('retros0_L')); print('retro / vitre avant   ', dist(rt[(rt[:, :, 0] > .80).all(1)], S(lambda k: k.startswith('vitres0_L')))); print('retro / porte         ', dist(rt[(rt[:, :, 0] > .81).all(1)], g('vivace_door_FL'))); print('retro x max %.0f mm' % (rt[:, :, 0].max()*1000))
w = np.load('D:/rallye2_ext/pneu/pneu.npz')['p'].reshape(-1, 3, 3)*(1, 1, 1) + (.8595, 1.338, .32); print('bas noir / pneu arriere', dist(S(lambda k: k.startswith('bas_arriere')), w))
b = S(lambda k: k.startswith(('bas_arriere', 'parechocs'))).reshape(-1, 3); k = b[:, 1] > 1.9; print('angle de fuite %.0f degres' % np.degrees(np.arctan2(b[k, 2].min(), b[k & (b[:, 2] < .22), 1].max() - 1.338 - .10)))
