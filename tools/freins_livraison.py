# Freins livres : lus dans 3D/montage_freins/ (dae + jbeam), poses comme le jeu, puis place comparee aux freins actuels, sens des faces, matieres et noms.   python Outils/freins_livraison.py
import os, sys, re, json, glob, zipfile, xml.etree.ElementTree as ET, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; R = I + '/../'; S = R + '3D/montage_freins/'; NS = '{http://www.collada.org/2005/11/COLLADASchema}'; bad = 0
def dit(ok, *t): global bad; bad += not ok; print('  ok ' if ok else '  !! ', *t)
def lire(x):
    X = ET.fromstring(x); G = {}
    for g in X.iter(NS + 'geometry'):
        a = {s.get('id'): np.array(s.find(NS + 'float_array').text.split(), float) for s in g.iter(NS + 'source') if s.find(NS + 'float_array') is not None}; L = []
        for t in g.iter(NS + 'triangles'):
            q = {e.get('semantic') + e.get('set', ''): (e.get('source')[1:], int(e.get('offset'))) for e in t.findall(NS + 'input')}; st = 1 + max(o for _, o in q.values()); i = np.array(t.find(NS + 'p').text.split(), int).reshape(-1, st)
            v = next(e for e in g.iter(NS + 'vertices')); ps = v.find(NS + 'input').get('source')[1:]; P = a[ps].reshape(-1, 3)[i[:, q['VERTEX'][1]]].reshape(-1, 3, 3); N = a[q['NORMAL'][0]].reshape(-1, 3)[i[:, q['NORMAL'][1]]].reshape(-1, 3, 3) if 'NORMAL' in q else None; L.append((t.get('material'), P, N))
        G[g.get('id')] = L
    return {n.get('name'): sum((G[i.get('url')[1:]] for i in n.iter(NS + 'instance_geometry')), []) for n in X.iter(NS + 'node') if n.find(NS + 'instance_geometry') is not None}
M = lire(open(S + 'cherrier_rally2_brakes.dae', encoding='utf8').read()); D = jb.load_parts([S]); J = json.load(open(S + 'cherrier_rally2_brakes.materials.json')); print(len(M), 'maillages', len(D), 'pieces')
for n, d in D.items():
    print(n); y = -1.342 if '_F_' in n else 1.338; ray = .1775 if '355' in n else .150; T = {'L': [], 'R': []}
    for r in d['flexbodies'][1:]:
        if r[0] not in M: dit(False, 'maillage absent', r[0]); continue
        p = r[3]['pos']; P = np.concatenate([q[1] for q in M[r[0]]]) + (p['x'], p['y'], p['z']); N = np.concatenate([q[2] for q in M[r[0]]]); T[r[0][-1]].append((r[0], P, N))
        for o, w in r[3].get('materialOverride', []): dit(any(o == q[0].replace('-material', '') for q in M[r[0]]) and w in d['glowMap'] and d['glowMap'][w]['on'] in J and d['glowMap'][w]['off'] in J, 'rougeoiement', r[0], '->', w)
    for c, L in T.items():
        dk = next(P for m, P, N in L if '_disc_' in m); lo, hi = dk.min((0, 1)), dk.max((0, 1)); m_ = (lo + hi)/2; sg = -1 if c == 'R' else 1; dit(abs(m_[1] - y) < .001 and abs(m_[2] - .32) < .001 and abs(hi[2] - lo[2] - 2*ray) < .003, c, 'disque x %d a %d, centre y %.3f z %.3f, diametre %d mm' % (lo[0]*1e3, hi[0]*1e3, m_[1], m_[2], (hi[2] - lo[2])*1e3)); dit(.845 < sg*m_[0] < .885, c, 'disque du jeu : 853 a 877 mm')
        # faces de dos vues de l'exterieur : image a plat dans 26 directions, la face la plus proche doit etre de face
        P = np.concatenate([q[1] for q in L]); W = np.concatenate([[q[0].split('_')[3]]*len(q[1]) for q in L]); P = P - P.mean((0, 1)); n_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); mn = np.concatenate([q[2] for q in L]).mean(1); dit((np.einsum('ij,ij->i', n_, mn) < 0).sum() == 0, c, 'normales contraires', int((np.einsum('ij,ij->i', n_, mn) < 0).sum())); tot = {}
        for v in [np.array(q, float) for q in np.ndindex(3, 3, 3) if q != (1, 1, 1)]:
            v = v - 1; v /= np.linalg.norm(v); a = np.cross(v, (0, 0, 1.) if abs(v[2]) < .9 else (0, 1., 0)); a /= np.linalg.norm(a); b = np.cross(v, a); H = 300; pas = .44/H; q = np.stack((P @ a, P @ b, P @ v), -1); Z = np.full((H, H), -9.); id_ = np.full((H, H), -1)
            for k, t in enumerate(q):
                u = t[:, :2]/pas + H/2; x0, y0 = np.maximum(np.floor(u.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(u.max(0)).astype(int) + 1, H); e1, e2 = u[1] - u[0], u[2] - u[0]; de = e1[0]*e2[1] - e1[1]*e2[0]
                if abs(de) < 1e-6 or x1 <= x0 or y1 <= y0: continue
                yy, xx = np.mgrid[y0:y1, x0:x1]; dx, dy = xx + .5 - u[0, 0], yy + .5 - u[0, 1]; s = (dx*e2[1] - dy*e2[0])/de; w = (e1[0]*dy - e1[1]*dx)/de; g = (s >= 0) & (w >= 0) & (s + w <= 1); z = t[0, 2] + s*(t[1, 2] - t[0, 2]) + w*(t[2, 2] - t[0, 2]); g &= z > Z[y0:y1, x0:x1]; Z[y0:y1, x0:x1][g] = z[g]; id_[y0:y1, x0:x1][g] = k
            vu = id_ >= 0; dos = vu & ((n_ @ v)[id_] < 0)
            if vu.sum(): f = dos.sum()/vu.sum(); tot[tuple((v > .1).astype(int) - (v < -.1))] = (round(100*f, 1), {str(k): int((W[id_[dos]] == k).sum()) for k in np.unique(W[id_[dos]])} if dos.any() else {})
        pire = sorted(tot.items(), key=lambda t: -t[1][0])[:4]; print('  info', c, 'faces de dos, frein seul sans la voiture autour, pire direction', float(pire[0][1][0]), '% (monte : freins_dos.py)')
mats = {q[0].replace('-material', '') for g in M.values() for q in g}; dit(mats <= set(J), 'matieres', sorted(mats)); T = {v for q in J.values() for s in q['Stages'] for v in s.values() if isinstance(v, str)}; dit(all(os.path.exists(S + os.path.basename(t)) for t in T), len(T), 'textures presentes'); jeu, mj, pj = set(), set(), set(jb.load_parts([R + 'Voiture du jeu', R + 'Mod/cherrier_rally2/vehicles/vivace']))
for z in ('vivace', 'common'):
    q = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/%s.zip' % z)
    for n in q.namelist():
        if n.endswith('.dae'): jeu |= set(re.findall(r'<node [^>]*name="([^"]+)"', q.read(n).decode('utf8', 'ignore')))
        if n.endswith('materials.json'): mj |= set(re.findall(r'"(?:mapTo|name)"\s*:\s*"([^"]+)"', q.read(n).decode('utf8', 'ignore')))
dit(not set(M) & jeu and not set(J) & mj and not set(D) & pj, 'noms deja pris :', set(M) & jeu | set(J) & mj | set(D) & pj); t = ''.join(open(f, encoding='utf8').read()[:9000] for f in glob.glob(S + '*.*') if not f.endswith('.png')); dit(not re.search(r'xav|C:/|C:\\|Users', t, re.I), 'ni prenom ni chemin'); print('DEFAUTS :', bad)
