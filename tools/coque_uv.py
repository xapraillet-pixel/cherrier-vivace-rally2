# Tole interieure de la voiture du jeu (vivace_int_stripped) avec ses UV, lue dans le jeu ; rien de ce fichier n'est livre.  -> D:/rallye2_hab/coque_uv.npz
import zipfile, numpy as np, xml.etree.ElementTree as ET
N = '{http://www.collada.org/2005/11/COLLADASchema}'
def lire(noms=('vivace_int_stripped', 'vivace_int_stripped_roof', 'vivace_tailgate_int')):
    r = ET.fromstring(zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/vivace.zip').read('vehicles/vivace/vivace.dae')); geo = {g.get('id'): g for g in r.iter(N + 'geometry')}; O = {}
    for nd in r.iter(N + 'node'):
        if nd.get('name') not in noms: continue
        i = nd.find(N + 'instance_geometry'); m = nd.find(N + 'matrix'); X = np.array(m.text.split(), float).reshape(4, 4) if m is not None else np.eye(4); me = geo[i.get('url')[1:]].find(N + 'mesh')
        S = {q.get('id'): np.array(q.find(N + 'float_array').text.split(), float).reshape(-1, int(q.find('.//' + N + 'accessor').get('stride'))) for q in me.findall(N + 'source') if q.find(N + 'float_array') is not None}; vp = me.find(N + 'vertices/' + N + 'input[@semantic="POSITION"]').get('source')[1:]
        for t in me.findall(N + 'triangles') + me.findall(N + 'polylist'):
            if 'stripped' not in (t.get('material') or ''): continue
            inp = t.findall(N + 'input'); st = max(int(k.get('offset')) for k in inp) + 1; ix = np.array(t.find(N + 'p').text.split(), int).reshape(-1, st)
            if t.tag == N + 'polylist': vc = np.array(t.find(N + 'vcount').text.split(), int); o = np.r_[0, np.cumsum(vc)[:-1]]; ix = ix[np.concatenate([np.array([(a, a + k, a + k + 1) for k in range(1, c - 1)]).ravel() for a, c in zip(o, vc)])]
            D = {}
            for k in inp:
                s, o = k.get('semantic'), int(k.get('offset'))
                if s == 'VERTEX': D['p'] = S[vp][ix[:, o]] @ X[:3, :3].T + X[:3, 3]
                elif s == 'NORMAL': D['n'] = S[k.get('source')[1:]][ix[:, o]] @ np.linalg.inv(X[:3, :3])
                elif s == 'TEXCOORD' and k.get('set', '0') == '0': D['u'] = S[k.get('source')[1:]][ix[:, o]][:, :2]
            for a, b in D.items(): O.setdefault((nd.get('name'), a), []).append(b)
    return {k: np.concatenate(v) for k, v in O.items()}
if __name__ == '__main__':
    O = lire(); np.savez('D:/rallye2_hab/coque_uv.npz', **{'|'.join(k): v for k, v in O.items()})
    for n in sorted({k[0] for k in O}):
        p, u = O[n, 'p'].reshape(-1, 3, 3), O[n, 'u'].reshape(-1, 3, 2); a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)/2; b = (u[:, 1, 0] - u[:, 0, 0])*(u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0])*(u[:, 1, 1] - u[:, 0, 1]); ok = a > 1e-6; d = np.sqrt(abs(b[ok])/2/a[ok])*2048/1000
        c = p.mean(1)[ok]; av = (c[:, 1] < -.3)&(c[:, 2] < .45); print('%-26s %5d tri, x %.2f/%.2f, points par mm : mediane %.2f, plancher avant %.2f ; UV %s/%s ; moitie retournee %.2f' % (n, len(p), p[..., 0].min(), p[..., 0].max(), np.median(d), np.median(d[av]) if av.any() else 0, u.min((0, 1)).round(2), u.max((0, 1)).round(2), (b[ok] < 0).mean()))
