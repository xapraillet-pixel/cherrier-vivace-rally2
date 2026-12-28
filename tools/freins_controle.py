# Place des freins, repos : distance de l'etrier et du disque a la jante, au porte-moyeu, au train et aux ecopes.   python Outils/freins_controle.py [355]
# La jante tourne : on la prend en volume de revolution (profil rayon / x). L'etrier est fixe au porte-moyeu : braquage et debattement ne changent que la distance au train.
import os, sys, re, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import marge_roues as m
F_ = sys.argv[1] if len(sys.argv) > 1 else '355'; B = np.load(I + '/../3D/frein_%s.npz' % F_); J = np.load(I + '/../3D/jante_%s.npz' % ('asphalte' if F_ == '355' else 'terre')); s = lambda t, p=.002: m.seme(np.asarray(t, float).reshape(-1, 3, 3), p)
from freins_proche import proche
rx = lambda p: np.c_[p[:, 0], np.hypot(p[:, 1], p[:, 2]), 0*p[:, 0]]; un = lambda p: p[np.unique((p/.001).round().astype(int), axis=0, return_index=True)[1]]
E, D, L = (s(B['p'][B['o'] == k]) for k in ('etrier', 'disque', 'bol')); jr = un(rx(s(J['p']))); f = lambda n, q: print('%-46s %6.1f mm  en %s' % (n, q[0]*1000, q[1]))
f('etrier / jante (en rotation)', proche(un(rx(E)), jr)); f('disque / jante (en rotation)', proche(un(rx(D)), jr))
corps = s(B['p'][(B['o'] == 'etrier') & (B['k'] != 'patin')]); f('etrier hors plaquettes / disque (en rotation)', proche(un(rx(corps)), un(rx(D)))); f('etrier / bol (en rotation)', proche(un(rx(E)), un(rx(L))))
Z = np.load('D:/rallye2_livree/scene.npz'); V = {}
for k in Z.files:
    if k.endswith('|p') and any(q in k for q in ('hub_race_FL', 'coilover_FL', 'lowerarm_race_FL', 'tierod_race_L')): V.setdefault(k.split('|')[1], []).append(Z[k].reshape(-1, 3, 3) - (.8595, -1.342, .32))
t = open(I + '/../3D/montage_rampe/cherrier_rally2_lamps.dae').read()
for g in re.findall(r'(?s)<geometry id="([^"]*brake_(?:scoop|hose)_FL[^"]*)".*?<float_array[^>]*>([^<]*)<', t): pass
for n in ('cherrier_rally2_brake_scoop_FL', 'cherrier_rally2_brake_hose_FL'):
    a = t.index('<geometry id="%s' % n); g = t[a:t.index('</geometry>', a)]; P = np.fromstring(re.search(r'<float_array[^>]*>([^<]*)<', g).group(1), sep=' ').reshape(-1, 3); T = []
    for q in re.finditer(r'(?s)<triangles.*?</triangles>', g): st = 1 + max(int(x) for x in re.findall(r'offset="(\d+)"', q.group(0))); T.append(P[np.fromstring(re.search(r'<p>([^<]*)<', q.group(0)).group(1), sep=' ', dtype=int)[::st]])
    V[n] = [np.concatenate(T).reshape(-1, 3, 3) - (.8595, -1.342, .32)]
for n, q in V.items():
    q = s(np.concatenate(q)); q = q[np.linalg.norm(q, axis=1) < .32]
    if len(q): f('etrier / ' + n, proche(E, q)); f('disque+bol en rotation / ' + n, proche(un(rx(np.r_[D, L])), un(rx(q))))
