# Jantes livrees, relues dans 3D/montage_jantes/ : physique identique au jeu, pose, freins livres, pneu, faces, noms.   python Outils/jantes_livraison.py
import os, sys, re, json, glob, zipfile, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, marge_roues as m; from freins_proche import proche; R = I + '/../'; S = R + '3D/montage_jantes/'; bad = 0
def dit(ok, *t): global bad; bad += not ok; print('  ok ' if ok else '  !! ', *t)
def lire(f):
    t = open(f, encoding='utf8').read(); G = {}
    for g in re.finditer(r'(?s)<geometry id="([^"]+)-mesh".*?</geometry>', t):
        a = {q: np.array(re.search(r'-%s-a"[^>]*>([^<]*)<' % q, g[0])[1].split(), float) for q in ('pos', 'nor')}; i = np.concatenate([np.array(x.split(), int) for x in re.findall(r'<p>([^<]*)<', g[0])]); G[g[1]] = [a[q].reshape(-1, 3)[i].reshape(-1, 3, 3) for q in ('pos', 'nor')]
    return G
RZ = np.array((-1., -1, 1)); M, F, G = lire(S + 'cherrier_rally2_wheels.dae'), lire(R + '3D/montage_freins/cherrier_rally2_brakes.dae'), m.maillages(); X = jb.load_parts([R + 'Voiture du jeu']); D = jb.load_parts([S]); C = json.load(open(S + 'configuration.json')); BR = jb.load_parts([R + '3D/montage_freins']); CB = json.load(open(R + '3D/montage_freins/configuration.json')); V = m.jb.load_parts([R + 'Voiture du jeu', m.c.M])
def prof(P, p=.0015): q = m.seme(P.astype(np.float32), p); return np.stack((q[:, 0], np.hypot(q[:, 1], q[:, 2])), 1)
def ecart(a, b): a, b = [np.unique(np.round(q/.0004).astype(int), axis=0)*.0004 for q in (a, b)]; return proche(a, b)[0]*1000      # 50 = 50 ou plus ; a 0,4 mm pres
def vue(P, v, H=400):
    v = np.array(v, float); v /= np.linalg.norm(v); a = np.cross(v, (0, 0, 1.) if abs(v[2]) < .9 else (0, 1., 0)); a /= np.linalg.norm(a); b = np.cross(v, a); pas = .72/H; q = np.stack((P @ a, P @ b, P @ v), -1); Z = np.full((H, H), -9.); K = np.full((H, H), -1)
    for k, t in enumerate(q):
        u = t[:, :2]/pas + H/2; x0, y0 = np.maximum(np.floor(u.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(u.max(0)).astype(int) + 1, H); e1, e2 = u[1] - u[0], u[2] - u[0]; de = e1[0]*e2[1] - e1[1]*e2[0]
        if abs(de) < 1e-6 or x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; dx, dy = xx + .5 - u[0, 0], yy + .5 - u[0, 1]; s = (dx*e2[1] - dy*e2[0])/de; w = (e1[0]*dy - e1[1]*dx)/de; g = (s >= 0) & (w >= 0) & (s + w <= 1); z = t[0, 2] + s*(t[1, 2] - t[0, 2]) + w*(t[2, 2] - t[0, 2]); g &= z > Z[y0:y1, x0:x1]; Z[y0:y1, x0:x1][g] = z[g]; K[y0:y1, x0:x1][g] = k
    return K, v
for sol, src in (('gravel', 'wheel_27a_15x7'), ('asphalt', 'wheel_11a_18x8')):
    pc = jb.parse(open('%s/rally2_%s.pc' % (m.c.M, sol), encoding='utf8').read())['parts']
    for W in 'FR':
        n = C[sol]['wheel_%s_5' % W]; d, o = D[n], X['%s_%s' % (src, W)]; print(n); ph = lambda q: {k: v for k, v in q.items() if k[0] != '_' and k not in ('information', 'flexbodies')}; dit(ph(d) == ph(o), 'physique, emplacement et pneu identiques a', src + '_' + W, sorted(ph(d)))
        ti = V[pc['tire_%s_%s' % (W, '15x7' if sol == 'gravel' else '18x8')]]; br = BR[CB[sol]['vivace_brake_' + W]]; y = -1.342 if W == 'F' else 1.338
        for c, sg in (('R', -1), ('L', 1)):
            r = next(r for r in d['flexbodies'][1:] if 'wheel_' + W + c in r[1]); ro = next(q for q in o['flexbodies'][1:] if 'wheel_' + W + c in q[1]); dit(r[1] == ro[1] and r[3]['pos'] == ro[3]['pos'] and r[3]['rot'] == ro[3]['rot'], c, 'meme pose que le jeu, demi-tour z', r[3]['rot']['z'])
            po = lambda P, r, dx=.38: P*np.array([r[3]['scale'][k] for k in 'xyz'])*(RZ if r[3]['rot']['z'] else 1) + np.array((sg*dx + r[3]['pos']['x'], r[3]['pos']['y'] + y, r[3]['pos']['z'] + .32)); P, N = M[r[0]]; A = po(P, r); Nn = N*(RZ if r[3]['rot']['z'] else 1)
            t = next(q for q in ti['flexbodies'][1:] if 'wheel_' + W + c in q[1]); T = po(G[t[0]], t); cen = np.array((0, y, .32)); J0 = po(G[src], ro); fr = [q for q in br['flexbodies'][1:] if q[0][-1] == c]; E = {q[0].split('_')[3]: F[q[0]][0] + np.array([q[3]['pos'][k] for k in 'xyz']) for q in fr}
            n_ = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); dit(((n_*Nn.sum(1)).sum(1) >= 0).all(), c, 'normales'); pa, pt, pj = prof(A - cen), prof(T - cen), prof(J0 - cen)
            print('     etrier/jante %.1f mm (jante du jeu %.1f), disque/jante %.1f, moyeu/jante %.1f' % (ecart(prof(E['caliper'] - cen), pa), ecart(prof(E['caliper'] - cen), pj), ecart(prof(E['disc'] - cen), pa), ecart(prof(E['hub'] - cen), pa)))
            bo = lambda q: 'x %.1f a %.1f, rayon max %.1f' % (abs(q[:, 0]).min()*1e3, abs(q[:, 0]).max()*1e3, q[:, 1].max()*1e3); print('     jante', bo(pa), '| jeu', bo(pj), '| pneu', 'x %.1f a %.1f, rayon min %.1f' % (abs(pt[:, 0]).min()*1e3, abs(pt[:, 0]).max()*1e3, pt[:, 1].min()*1e3))
            if W == 'F':
                Y = np.concatenate((A, T, *E.values())) - cen - (sg*.86, 0, 0); f = np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]); h = {}
                for v in [q for q in np.ndindex(3, 3, 3) if q != (1, 1, 1)]:
                    v = np.array(v) - 1; K, w = vue(Y, v); g = K[(K >= 0) & (K < len(A))]; k = int(((f[g] @ w) < 0).sum())
                    if k: h[' '.join(map(str, v*(sg, 1, 1)))] = '%.1f cm2' % (k*(.18**2))
                print('     faces de dos de la jante, roue montee (1er chiffre 1 = vu de l\'exterieur) :', h or 'aucune')
Jm = json.load(open(S + 'cherrier_rally2_wheels.materials.json')); jeu, mj = set(), set()
for z in ('vivace', 'common'):
    q = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/%s.zip' % z)
    for n in q.namelist():
        if n.endswith('.dae'): jeu |= set(re.findall(r'<node [^>]*name="([^"]+)"', q.read(n).decode('utf8', 'ignore')))
        if n.endswith('materials.json'): mj |= set(re.findall(r'"(?:mapTo|name)"\s*:\s*"([^"]+)"', q.read(n).decode('utf8', 'ignore')))
dit(not (set(M) & jeu or set(Jm) & mj or set(D) & set(V)), 'noms libres'); dit(all(os.path.exists(S + os.path.basename(v)) for q in Jm.values() for s in q['Stages'] for v in s.values() if isinstance(v, str)), 'textures presentes'); dit(not re.search(r'xav|C:/|C:\\|Users', ''.join(open(f, encoding='utf8').read() for f in glob.glob(S + '*') if not f.endswith('.png')), re.I), 'ni prenom ni chemin'); print('DEFAUTS :', bad)
