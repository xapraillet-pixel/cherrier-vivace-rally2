# Voiture montee (configuration terre) avec UV0 et UV1 -> D:/rallye2_livree/scene.npz     python Outils/livree_scene.py [gravel|asphalt]
import sys, os, re, json, zipfile, numpy as np, xml.etree.ElementTree as ET
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import jb, hab_scene as H
N = H.N; TMP = 'D:/rallye2_livree/'
def charge(flux):
    r = ET.fromstring(flux); geo = {g.get('id'): g for g in r.iter(N + 'geometry')}; out = {}
    def lit(g, X):
        me = g.find(N + 'mesh'); S = {q.get('id'): np.array((q.find(N + 'float_array').text or '').split(), float).reshape(-1, int(q.find('.//' + N + 'accessor').get('stride'))) for q in me.findall(N + 'source') if q.find(N + 'float_array') is not None}
        vp = me.find(N + 'vertices/' + N + 'input[@semantic="POSITION"]').get('source')[1:]; L = []
        for t in me.findall(N + 'triangles') + me.findall(N + 'polylist'):
            inp = t.findall(N + 'input'); st = max(int(i.get('offset')) for i in inp) + 1; ix = np.array((t.find(N + 'p').text or '').split(), int).reshape(-1, st); p = n = None; U = {}
            if not len(ix): continue
            if t.tag == N + 'polylist':
                vc = np.array(t.find(N + 'vcount').text.split(), int); o = np.r_[0, np.cumsum(vc)[:-1]]; ix = ix[np.concatenate([np.array([(a, a + k, a + k + 1) for k in range(1, c - 1)]).ravel() for a, c in zip(o, vc)])]
            for i in inp:
                v = lambda: S[i.get('source')[1:]][ix[:, int(i.get('offset'))]]
                if i.get('semantic') == 'VERTEX': p = S[vp][ix[:, int(i.get('offset'))]]
                elif i.get('semantic') == 'NORMAL': n = v()
                elif i.get('semantic') == 'TEXCOORD': U[int(i.get('set') or 0)] = v()[:, :2]
            U = [U[k] for k in sorted(U)]; n = n @ np.linalg.inv(X[:3, :3]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            L.append(((t.get('material') or 'x').replace('-material', ''), p @ X[:3, :3].T + X[:3, 3], n, U[0] if U else np.zeros((len(p), 2)), U[1] if len(U) > 1 else np.full((len(p), 2), np.nan)))
        return L
    def marche(nd, X):
        m = nd.find(N + 'matrix'); X = X @ np.array(m.text.split(), float).reshape(4, 4) if m is not None else X
        for i in nd.findall(N + 'instance_geometry'): out.setdefault(nd.get('name'), lit(geo[i.get('url')[1:]], X))
        for c in nd.findall(N + 'node'): marche(c, X)
    for sc in r.iter(N + 'visual_scene'):
        for nd in sc.findall(N + 'node'): marche(nd, np.eye(4))
    return out
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True); cfg = (sys.argv + ['gravel'])[1]
    P = jb.load_parts([os.path.join(H.VEH, 'vehicles'), os.path.join(H.VEH, 'common_jbeam'), H.MOD]); pc = json.load(open(os.path.join(H.MOD, 'rally2_%s.pc' % cfg))); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars'])
    G = charge(zipfile.ZipFile(H.JEU + 'vivace.zip').read('vehicles/vivace/vivace.dae')); D = {}; i = 0; man = set()
    for p in O:
        for r in P[p].get('flexbodies', [])[1:]:
            if not isinstance(r, list): continue
            n = r[0]
            if n[0] == '$': m = re.findall(r"'((?:vivace|ardente)_\w+)'", n); n = m[0] if m else n
            if n not in G: man.add((p, n)); continue
            if any(isinstance(x, dict) and 'pos' in x for x in r): print('deplace :', p, n, r[2:]); continue
            for m, q, nn, u0, u1 in G[n]:
                k = '%d|%s|%s|%s|' % (i, n, m, p); i += 1
                for s, a in zip('pnuv', (q, nn, u0, u1)): D[k + s] = a.astype(np.float32)
    np.savez(TMP + 'scene.npz', **D); print(i, 'morceaux'); print('absents', sorted(man))
    for k in D:
        if k.endswith('|p') and k.split('|')[2] == 'vivace':
            v = D[k[:-1] + 'v']; ok = np.isfinite(v).all(); print(k.split('|')[1], len(D[k])//3, 'uv1', v.min(0).round(2) if ok else 'AUCUN', v.max(0).round(2) if ok else '', 'y', D[k][:, 1].min().round(2), D[k][:, 1].max().round(2))
