# Roues de secours (pieces du jeu) posees dans la scene, pour mesurer et photographier -> D:/rallye2_hab/roue.npz
import sys, zipfile, re, numpy as np; from hab_scene import *
Z = zipfile.ZipFile(JEU + 'common.zip'); noms = {'wheel_27a_15x7': (1.115, 1, 1), 'tire_01j_15x7_26_L': (1.055, .995, .995)}; D = {}
for f in Z.namelist():
    if not f.lower().endswith('.dae') or not re.search('wheel|tire', f, re.I): continue
    b = Z.read(f); v = [n for n in noms if n.encode() in b]
    if not v: continue
    for n, q in charge(b, set(v)).items():
        if n in D: continue
        for i, (m, p, no) in enumerate(q): R = ry(rad(90)) @ np.diag(noms[n]); D['%s|%s|%s|roue|p' % (900 + len(D), n, m)] = (p @ R.T + [0, 1.42, .7]).astype(np.float32); D['%s|%s|%s|roue|n' % (900 + len(D) - 1, n, m)] = (no @ np.linalg.inv(R)).astype(np.float32); print(f, n, m, len(p)//3)
np.savez(TMP + 'roue.npz', **D); a = np.linspace(0, 1, 8); B = np.array([(1-u, u*(1-v), u*v) for u in a for v in a]); P = np.concatenate([np.einsum('ij,kjl->kil', B, D[k].reshape(-1, 3, 3)).reshape(-1, 3) for k in D if k.endswith('|p')]); r = np.hypot(P[:, 0], P[:, 1] - 1.42)
for q in np.arange(0, .34, .02): m = (r >= q) & (r < q + .02); print('r%.2f z %.3f..%.3f' % (q, P[m][:, 2].min(), P[m][:, 2].max()) if m.any() else 'vide')
