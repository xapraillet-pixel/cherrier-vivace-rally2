# Roue de secours cloutee dans le coffre : distances aux autres pieces, contre la roue terre du jeu.   python Outils/neige_secours.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I)
import coffre_controle as Q; K = Q.K
def tourne(p): return np.stack([-p[..., 2], p[..., 1], p[..., 0]], -1)                     # rot y = -90, comme dans le jbeam
J = tourne(np.load(I + '/../3D/jante_terre.npz')['p'].reshape(-1, 3, 3).astype(float)); T = tourne(np.load(I + '/../3D/neige_L.npz')['p'].astype(float))
def neige(i): return Q.vox(Q.dens(np.concatenate([J, T])) + [0, K.CY + K.DY*i, K.ZR['gravel'] + K.DZ*i], .004)
def liste(n, f):
    E = {'cric': Q.M['tool_jack' if n < 2 else 'tool_jack_forward'], 'sangles': Q.M['spare_straps' if n == 1 else 'spare_straps_high']}
    y, z = K.POSE[n]; E['rampe'] = Q.M['light_pod_stowed'] + [0, y, z]; E['attaches rampe'] = Q.M['light_pod_ties_%d' % n]
    R = {'roue %d' % (i + 1): f(i) for i in range(n)}; L = {}
    for a, p in R.items():
        for c, q in list(Q.P.items()) + list(E.items()) + [x for x in R.items() if x[0] > a]: d, o = Q.proche(p, q); L[a, c] = (round(d*1000), o)
    return L
for n in (1, 2):
    s, t = liste(n, neige), liste(n, lambda i: Q.roue('gravel', i)); print('==', n, 'roue(s) de secours : mm neige, mm terre')
    for k in sorted(s, key=lambda k: s[k][0]):
        if s[k][0] < 25: print('  %3d %3d  %s / %-32s %s' % (s[k][0], t[k][0], *k, s[k][1]))
