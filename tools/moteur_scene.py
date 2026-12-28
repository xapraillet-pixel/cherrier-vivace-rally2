# Voiture montee (config terre) -> D:/rallye2_tmp/voiture.npz : triangles, normales, uv par maillage et matiere, plus le compte par piece.   python Outils/moteur_scene.py
import sys, os, json, re, numpy as np, xml.etree.ElementTree as ET
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
RAC = os.path.join(I, '..'); VJ = os.path.join(RAC, 'Voiture du jeu'); MOD = os.path.join(RAC, 'Mod/cherrier_rally2/vehicles/vivace'); TMP = 'D:/rallye2_tmp/'; N = '{http://www.collada.org/2005/11/COLLADASchema}'
def voulus():
    P = jb.load_parts([os.path.join(VJ, 'vehicles/vivace'), os.path.join(VJ, 'common_jbeam/vehicles/common'), MOD]); pc = json.load(open(os.path.join(MOD, 'rally2_gravel.pc'))); W = {}
    for p in jb.assemble(P, pc['parts'], 'vivace'):
        for r in P[p].get('flexbodies', [])[1:]:
            if isinstance(r, list): W.setdefault({'vivace_radsup': 'vivace_radsupport', 'vivace_skidplat': 'vivace_skidplate_M', 'vivace_engbay': 'vivace_engbay', 'vivace_subframe': 'vivace_subframe_R_race', 'vivace_halfshaft_F': 'vivace_halfshaft_F', 'vivace_halfshaft_R': 'vivace_halfshaft_R'}.get(next((k for k in ('vivace_radsup', 'vivace_skidplat', 'vivace_engbay', 'vivace_subframe', 'vivace_halfshaft_F', 'vivace_halfshaft_R') if r[0][0] == '$' and "'" + k in r[0]), 0), r[0]), (p, r[1], [x for x in r[2:] if isinstance(x, dict) and 'pos' in x]))
    return P, pc, W
def lire(g, X):
    me = g.find(N + 'mesh'); S = {q.get('id'): q for q in me.findall(N + 'source')}; C = {}; L = []
    def src(i):
        if i not in C: s = S[i]; C[i] = np.array(s.find(N + 'float_array').text.split(), np.float32).reshape(-1, int(s.find('.//' + N + 'accessor').get('stride')))
        return C[i]
    vp = me.find(N + 'vertices/' + N + 'input[@semantic="POSITION"]').get('source')[1:]
    for t in me.findall(N + 'triangles'):
        if t.find(N + 'p') is None or not t.find(N + 'p').text: continue
        inp = t.findall(N + 'input'); st = max(int(i.get('offset')) for i in inp) + 1; ix = np.array(t.find(N + 'p').text.split(), np.int32).reshape(-1, st); uv = nn = None
        for i in inp:
            o, s = int(i.get('offset')), i.get('semantic')
            if s == 'VERTEX': p = src(vp)[ix[:, o]]
            elif s == 'NORMAL': nn = src(i.get('source')[1:])[ix[:, o]]
            elif s == 'TEXCOORD' and uv is None: uv = src(i.get('source')[1:])[ix[:, o]][:, :2]
        L.append((t.get('material', '').replace('-material', ''), p@X[:3, :3].T + X[:3, 3], nn@X[:3, :3].T, uv))
    return L
if __name__ == '__main__':
    P, pc, W = voulus(); geo = {}; out = {}
    r = ET.parse(os.path.join(VJ, 'vehicles/vivace/vivace.dae')).getroot(); geo = {g.get('id'): g for g in r.iter(N + 'geometry')}
    def walk(nd, X):
        m = nd.find(N + 'matrix'); X = X@np.array(m.text.split(), float).reshape(4, 4) if m is not None else X; n = nd.get('name')
        for i in nd.findall(N + 'instance_geometry'):
            if n in W and n not in out: out[n] = lire(geo[i.get('url')[1:]], X)
        for c in nd.findall(N + 'node'): walk(c, X)
    for sc in r.iter(N + 'visual_scene'):
        for nd in sc.findall(N + 'node'): walk(nd, np.eye(4))
    D = {}; k = 0; T = []
    for n, L in out.items():
        V = np.concatenate([l[1] for l in L]); T.append((sum(len(l[1]) for l in L)//3, n, W[n][0], V.min(0), V.max(0), sorted({l[0] for l in L}), W[n][1]))
        for m, p, nn, uv in L:
            for c, v in zip('pnu', (p, nn, uv if uv is not None else np.zeros((len(p), 2)))): D['%d|%s|%s|%s' % (k, n, m, c)] = np.asarray(v, np.float32)
            k += 1
    np.savez(TMP + 'voiture.npz', **D)
    for t, n, p, a, b, m, g in sorted(T, key=lambda x: x[3][1]):
        if a[1] < -.95: print('%6d %-34s %-38s x%5.2f/%5.2f y%5.2f/%5.2f z%4.2f/%4.2f %s %s' % (t, n, p, a[0], b[0], a[1], b[1], a[2], b[2], ','.join(m), g))
    print('total', sum(t[0] for t in T), 'manquent', sorted(set(W) - set(out)))
