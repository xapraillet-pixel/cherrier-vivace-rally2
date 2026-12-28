# La jante a nous dans le calcul de reference marge_roues.py : avant et arriere, repos, comprime, detendu, braque a fond.   python Outils/ext_jante_marge.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import marge_roues as m
G = dict(m.maillages()); J = np.load(I + '/../3D/ext_jante.npz')['p'].astype(np.float32); R = {}
for q in ('jeu', 'nous'):
    if q == 'nous': G['wheel_27a_15x7'] = J/np.array([1.115, 1, 1], np.float32)          # place() remet l'echelle 1,115 du jbeam officiel : on l'annule
    R[q] = m.analyse('rally2_gravel', 0., G)
for k in sorted(k for k in R['nous'] if len(k) == 4 and k[2] == 'roue' and any(s in k[1] for s in ('brake', 'tierod', 'toelink', 'lowerarm', 'hub', 'coilover'))):
    a, b = R['nous'][k][0]*1000, R['jeu'][k][0]*1000
    if a < 30: print('%-8s %-32s %-18s nous %4.0f mm   jante du jeu %4.0f mm %s' % (k[0], k[1], k[3], a, b, 'MOINS BIEN' if a < b - .5 else ''))
