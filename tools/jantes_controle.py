# Place des deux jantes : appui sur le moyeu, pneu, et marge avec freins, direction et suspension (repos, comprime, detendu, braque a fond), comparee a la jante du jeu.   python Outils/jantes_controle.py
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import marge_roues as m, jantes as J
G = dict(m.maillages())
for nom, cfg, jeu, ex, pneu in (('terre', 'rally2_gravel', 'wheel_27a_15x7', 1.115, 'tire_01j_15x7_26_R'), ('asphalte', 'rally2_asphalt', 'wheel_11a_18x8', 1., 'tire_rally_tarmac_235_40_18')):
    d = np.load(I + '/../3D/jante_%s.npz' % nom); p = d['p'].astype(np.float32); q = m.seme(p, .0015)*1000; r = np.hypot(q[:, 1], q[:, 2]); print('==', nom, len(p), 'triangles sur', J.BUDGET, '| rayon %.1f mm, largeur %.1f a %.1f' % (r.max(), q[:, 0].min(), q[:, 0].max()))
    print('   dos du moyeu a x = %.1f (face du moyeu a 44)' % q[r < 70, 0].min(), '| triangles plats :', int((np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) < 1e-10).sum()), '| normales a l\'envers :', int((np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])*d['n'].sum(1)).sum(1).__lt__(0).sum()), '| UV hors planche :', int(((d['u'] < 0) | (d['u'] > 1)).any((1, 2)).sum()))
    R = {}
    for k in ('jeu', 'nous'):
        g = dict(G)
        if k == 'nous': g[jeu] = p/np.array([ex, 1, 1], np.float32)
        R[k] = m.analyse(cfg, 0., g, parle=False)
    L = [(R['nous'][k][0]*1000, R['jeu'][k][0]*1000, k) for k in R['nous'] if len(k) == 4 and k[2] == 'roue']
    for a, b, k in sorted(L, key=lambda x: x[0])[:60]:
        if a < 25 or a < b - 3 and a < 40: print('   %-8s %-32s %-18s nous %4.0f mm   jeu %4.0f mm %s' % (k[0], k[1], k[3], a, b, 'MOINS BIEN' if a < b - .5 else ''))
