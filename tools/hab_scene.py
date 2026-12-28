# Scene de reference de l'habitacle (voiture du jeu montee) -> D:/rallye2_hab/scene.npz     python Outils/hab_scene.py
# Sert a mesurer et a photographier. Rien de ce fichier n'est livre dans le mod.
import sys, os, re, json, zipfile, io, numpy as np, xml.etree.ElementTree as ET
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import jb
N = '{http://www.collada.org/2005/11/COLLADASchema}'; TMP = 'D:/rallye2_hab/'; JEU = 'D:/BeamNG.drive/content/vehicles/'
VEH = os.path.join(ICI, '..', 'Voiture du jeu'); MOD = os.path.join(ICI, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace')
rad = np.radians
def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
unit = lambda v: v/np.linalg.norm(v)
def charge(flux, voulus=None):
    r = ET.fromstring(flux); geo = {g.get('id'): g for g in r.iter(N + 'geometry')}; out = {}
    def lit(g, X):
        me = g.find(N + 'mesh'); S = {q.get('id'): np.array(q.find(N + 'float_array').text.split(), float).reshape(-1, int(q.find('.//' + N + 'accessor').get('stride'))) for q in me.findall(N + 'source') if q.find(N + 'float_array') is not None}
        vp = me.find(N + 'vertices/' + N + 'input[@semantic="POSITION"]').get('source')[1:]; L = []
        for t in me.findall(N + 'triangles') + me.findall(N + 'polylist') + me.findall(N + 'polygons'):
            inp = t.findall(N + 'input'); st = max(int(i.get('offset')) for i in inp) + 1; ix = np.array(' '.join(q.text for q in t.findall(N + 'p')).split(), int).reshape(-1, st); p = n = None
            if t.tag == N + 'polylist':
                vc = np.array(t.find(N + 'vcount').text.split(), int); o = np.r_[0, np.cumsum(vc)[:-1]]; ix = ix[np.concatenate([np.array([(a, a + k, a + k + 1) for k in range(1, c - 1)]).ravel() for a, c in zip(o, vc)])]
            for i in inp:
                if i.get('semantic') == 'VERTEX': p = S[vp][ix[:, int(i.get('offset'))]]
                elif i.get('semantic') == 'NORMAL': n = S[i.get('source')[1:]][ix[:, int(i.get('offset'))]]
            n = n @ np.linalg.inv(X[:3, :3]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; L.append(((t.get('material') or 'x').replace('-material', ''), p @ X[:3, :3].T + X[:3, 3], n))
        return L
    def marche(nd, X):
        m = nd.find(N + 'matrix'); X = X @ np.array(m.text.split(), float).reshape(4, 4) if m is not None else X
        for i in nd.findall(N + 'instance_geometry'):
            if voulus is None or nd.get('name') in voulus: out.setdefault(nd.get('name'), lit(geo[i.get('url')[1:]], X))
        for c in nd.findall(N + 'node'): marche(c, X)
    for sc in r.iter(N + 'visual_scene'):
        for nd in sc.findall(N + 'node'): marche(nd, np.eye(4))
    return out
def repere(nd, ref, x, y, base):                                                         # verifie sur le jeu : (90, 0, 0) = repere voiture ; volant (0, 90, 180) = x a gauche, y vers le BAS, z vers le pilote
    P = lambda n: np.array(nd[n]['pos']); a = unit(P(x) - P(ref)); b = P(y) - P(ref); b = unit(b - a*(a @ b)); c = np.cross(a, b)
    return np.stack((a, b, c), 1) @ rx(-rad(90)) @ ry(-rad(base['y'])) @ rz(rad(base['z'])) @ rx(rad(base['x'])), np.stack((a, b, -c), 1), P(ref)
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True); P = jb.load_parts([os.path.join(VEH, 'vehicles'), os.path.join(VEH, 'common_jbeam'), MOD]); pc = json.load(open(os.path.join(MOD, 'rally2_gravel.pc'))); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc['vars'])
    Z = zipfile.ZipFile(JEU + 'common.zip'); ZV = zipfile.ZipFile(JEU + 'vivace.zip'); G = charge(ZV.read('vehicles/vivace/vivace.dae'))
    for n in ('racinginterior/generic_racing_interior.dae', 'racinginterior/digidash/digidash.dae', 'racinginterior/seats.dae', 'racinginterior/steeringwheel/racingwheel.dae', 'racingseat/racingseat.dae', 'steeringwheels.DAE'):
        for k, q in charge(Z.read('vehicles/common/' + n)).items(): G.setdefault(k, q)
    D = {}; i = 0; manque = []
    def pose(nom, R, T, piece):
        global i
        if nom not in G: manque.append((piece, nom)); return
        for m, p, n in G[nom]: Q = p @ R.T + T; D['%d|%s|%s|%s|p' % (i, nom, m, piece)] = Q.astype(np.float32); D['%d|%s|%s|%s|n' % (i, nom, m, piece)] = (n @ np.linalg.inv(R)).astype(np.float32); i += 1
    SIEGE = {'FL': (.368, .05, .35), 'FR': (-.368, .05, .35)}
    for p in O:
        for r in P[p].get('flexbodies', [])[1:]:
            if not isinstance(r, list): continue
            n = r[0]
            if n[0] == '$': m = re.findall(r"'((?:vivace|ardente)_\w+)'", n); n = m[0] if m else n
            o = next((x for x in r if isinstance(x, dict) and 'pos' in x), None); f = lambda k, d: np.array([jb.num((o.get(k) if isinstance(o.get(k), dict) else {}).get(a, d), d) for a in 'xyz'])
            if o: R = ry(rad(f('rot', 0)[1])) @ rx(rad(f('rot', 0)[0])) @ rz(rad(f('rot', 0)[2])) @ np.diag(f('scale', 1)); T = f('pos', 0)
            else: R, T = np.eye(3), np.zeros(3)
            for dec in ([np.array(q) for q in SIEGE.values()] if p.startswith('seat_race') else [np.zeros(3)]): pose(n, R, T + dec, p)
        for r in P[p].get('props', [])[1:]:
            if not isinstance(r, list) or r[1] in ('SPOTLIGHT', 'POINTLIGHT') or not all(q in nd for q in r[2:5]): continue
            R, F, o = repere(nd, *r[2:5], r[5]); b = r[-1].get('baseTranslation') if isinstance(r[-1], dict) else None; pose(re.findall(r"'(vivace_\w+)'", r[1])[0] if r[1][0] == '$' else r[1], R, o + (F @ np.array([b['x'], b['y'], b['z']]) if b else 0), p)
    np.savez(TMP + 'scene.npz', **D); json.dump({n: [list(x['pos']), x['w'], x['part'], x['p'].get('group')] for n, x in nd.items()}, open(TMP + 'noeuds.json', 'w')); print(i, 'morceaux ; introuvables :', sorted(set(manque)))
