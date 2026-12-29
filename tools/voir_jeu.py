# Voiture assemblee vue comme le jeu la dessine (faces a un seul cote invisibles de dos), sans Blender ni BeamNG : pour verifier trous, couleurs et envers. Lumiere simplifiee, vitres enlevees.
#   python Outils/voir_jeu.py <vivace assemble> <config.pc> sortie.png  ox oy oz  cx cy cz  zoom [largeur] [sans=motif,motif] [seul=motif,...]
import os, sys, re, glob, json, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = I + '/../'; OFF = R + 'Voiture du jeu/vehicles/vivace/'; Image.MAX_IMAGE_PIXELS = None
class Dae:                                                                                # lecture rapide : adresses des morceaux relevees une fois
    memo = {}
    def __new__(c, f):
        if f not in c.memo: c.memo[f] = super().__new__(c)
        return c.memo[f]
    def __init__(s, f):
        if hasattr(s, 't'): return
        t = s.t = open(f, encoding='utf8', errors='ignore').read(); s.g = {m[1]: m.start() for m in re.finditer(r'<geometry id="([^"]+)"', t)}; s.n = {}
        for m in re.finditer(r'<node\b[^>]*\bname="([^"]+)"[^>]*>', t):
            b = t[m.end():m.end() + 700]; g = re.search(r'instance_geometry url="#([^"]+)"', b); k = re.search(r'<node\b', b)
            if g and (not k or k.start() > g.start()): x = re.search(r'<matrix[^>]*>([^<]*)', b); s.n[m[1]] = (g[1], np.array(x[1].split(), float).reshape(4, 4) if x and x.start() < g.start() else np.eye(4))
    def lit(s, nom):                                                                      # {matiere: [P, N, U0, U1]} triangles deplies
        g, M = s.n[nom]; a = s.g[g]; b = s.t[a:s.t.index('</geometry>', a)]; S = {}
        for x in re.finditer(r'<source id="([^"]+)".*?<float_array[^>]*>([^<]*)</float_array>.*?stride="(\d+)"', b, re.S): S[x[1]] = np.array(x[2].split(), float).reshape(-1, int(x[3]))
        pos = S[re.search(r'<input semantic="POSITION" source="#([^"]+)"', b)[1]]; o = {}
        for x in re.finditer(r'<triangles\b.*?</triangles>', b, re.S):
            L = [(re.search(r'semantic="(\w+)"', i)[1], re.search(r'source="#([^"]+)"', i)[1], int(re.search(r'offset="(\d+)"', i)[1])) for i in re.findall(r'<input[^>]*>', x[0])]; q = re.search(r'<p>([^<]*)', x[0]); q = np.array(q[1].split(), int).reshape(-1, 3, max(i[2] for i in L) + 1) if q else np.zeros((0, 3, 1), int)
            if not len(q): continue
            uv = [S[i[1]][q[:, :, i[2]]][..., :2] for i in L if i[0] == 'TEXCOORD'] or [np.zeros((len(q), 3, 2))]; P = pos[q[:, :, next(i[2] for i in L if i[0] == 'VERTEX')]] @ M[:3, :3].T + M[:3, 3]; N = next((S[i[1]][q[:, :, i[2]]] for i in L if i[0] == 'NORMAL'), None); N = N @ M[:3, :3].T if N is not None else np.repeat(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, None], 3, 1)
            k = re.search(r'material="([^"]+)"', x[0])[1]; k = k[:-9] if k.endswith('-material') else k; v = [P, N, uv[0], uv[min(1, len(uv) - 1)]]; o[k] = v if k not in o else [np.concatenate(z) for z in zip(o[k], v)]
        return o
def daes(V): return [Dae(f) for f in sorted(glob.glob(V + '/*.dae')) + [OFF + 'vivace.dae']]
def scene(V, pc):                                                                         # [(maillage, matiere, P, N, U0, U1)]
    import choc_compare as K, contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): (nd, bm, T, O), P = K.charge(V, pc)
    D = daes(V); L = []; abs_ = []
    for p in O:
        for r in (P[p].get('flexbodies') or [])[1:]:
            if not isinstance(r, list): continue
            d = next((d for d in D if r[0] in d.n), None)
            if d is None: abs_.append(r[0]); continue
            o = next((x for x in r[2:] if isinstance(x, dict)), {}); f = lambda k, z: np.array([float(o.get(k, {}).get(a, z)) if isinstance(o.get(k, {}).get(a, z), (int, float)) else z for a in 'xyz']); a = np.radians(f('rot', 0)); c, s = np.cos(a), np.sin(a)
            X = np.array([[1, 0, 0], [0, c[0], -s[0]], [0, s[0], c[0]]]); Y = np.array([[c[1], 0, s[1]], [0, 1, 0], [-s[1], 0, c[1]]]); Z = np.array([[c[2], -s[2], 0], [s[2], c[2], 0], [0, 0, 1]]); M = Z @ Y @ X
            for m, q in d.lit(r[0]).items(): L.append((r[0], m, (q[0]*f('scale', 1)) @ M.T + f('pos', 0), q[1] @ M.T, q[2], q[3]))
    if abs_: print('maillages ailleurs dans le jeu, non dessines :', len(abs_))
    return L
def matieres(V):
    J = {}; [J.update(json.load(open(f, encoding='utf8'))) for f in glob.glob(OFF + '*.materials.json') + sorted(glob.glob(V + '/*.materials.json'))]; return J
SK = {'vivace': ('vivace.skin.cherrier_rally2_works',), 'vivace_int_stripped': ('vivace_int_stripped.skin_interior.cherrier_rally2',)}
PEINT = np.array([(.13, .33, .012), (.008, .01, .02), (.80, .80, .80)])
_t = {}
def tex(V, f, lin):
    k = (f, lin)
    if k not in _t:
        n = os.path.basename(f); c = next((x for x in (V + '/' + n, OFF + n, OFF + os.path.splitext(n)[0] + '.dds') if os.path.exists(x)), None)
        if c is None: _t[k] = None
        else:
            im = Image.open(c); im = im.convert('RGB'); im.thumbnail((4096, 4096)); a = np.asarray(im, np.float32)[..., :3]/255; _t[k] = np.where(a <= .04045, a/12.92, ((a + .055)/1.055)**2.4) if lin else a
    return _t[k]
def ech(im, u): h, w = im.shape[:2]; return im[((1 - u[:, 1] % 1)*h).astype(int) % h, ((u[:, 0] % 1)*w).astype(int) % w]
def couleur(V, J, m, u0, u1):                                                             # couches de matiere : couleur de base, puis couleurs de peinture par le masque
    j = J.get(next((s for s in SK.get(m, ()) if s in J), m)) or next((J[k] for k in J if J[k].get('mapTo') == m), None); c = np.full((len(u0), 3), .25)
    if j is None: return c*(.12 if re.search('tire|trim|rubber|black', m) else 1)
    for e in j['Stages']:
        if not any(k in e for k in ('baseColorMap', 'colorMap', 'baseColorFactor', 'colorPaletteMap')): continue
        u = u1 if e.get('diffuseMapUseUV') else u0; b = np.array((e.get('baseColorFactor') or e.get('diffuseColor') or [1, 1, 1])[:3], float)*np.ones((len(u0), 3)); t = tex(V, e.get('baseColorMap') or e.get('colorMap') or '-', 1)
        if t is not None: b = b*ech(t, u)
        elif e.get('baseColorMap') and not e.get('colorPaletteMap'): b = b*.3
        p = tex(V, e['colorPaletteMap'], 0) if e.get('colorPaletteMap') else None
        if p is not None: w = ech(p, u1 if e.get('colorPaletteMapUseUV') else u0); w = w/(w.sum(1, keepdims=True) + 1e-10); b = b*(1 - w.sum(1, keepdims=True).clip(0, 1)) + (w[:, :, None]*PEINT[None]).sum(1)*(b if e.get('baseColorMap') else 1)
        o = tex(V, e['opacityMap'], 0) if e.get('opacityMap') else None; a = ech(o, u0)[:, :1] if o is not None else 1.; c = c*(1 - a) + b*a
    return c
def trame(E, W, H, plan=.03):
    zb = np.full((H, W), np.inf, np.float32); it = np.full((H, W), -1, np.int32); q = E[..., :2]; a = np.ceil(q.min(1) - .5).astype(int); b = np.floor(q.max(1) - .5).astype(int); ar = (q[:, 1, 0] - q[:, 0, 0])*(q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0])*(q[:, 1, 1] - q[:, 0, 1])
    ok = (E[..., 2].min(1) > plan) & (b >= a).all(1) & (b >= 0).all(1) & (a[:, 0] < W) & (a[:, 1] < H) & (abs(ar) > 1e-9)
    for t in np.flatnonzero(ok):
        x0, x1, y0, y1 = max(a[t, 0], 0), min(b[t, 0] + 1, W), max(a[t, 1], 0), min(b[t, 1] + 1, H); X = np.arange(x0, x1) + .5; Y = (np.arange(y0, y1) + .5)[:, None]; p = E[t]
        u = ((X - p[0, 0])*(p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0])*(Y - p[0, 1]))/ar[t]; v = ((p[1, 0] - p[0, 0])*(Y - p[0, 1]) - (X - p[0, 0])*(p[1, 1] - p[0, 1]))/ar[t]; w = 1 - u - v; m = (u >= 0) & (v >= 0) & (w >= 0)
        if m.any(): z = 1/(w/p[0, 2] + u/p[1, 2] + v/p[2, 2]); s = zb[y0:y1, x0:x1]; m &= z < s; s[m] = z[m]; it[y0:y1, x0:x1][m] = t
    return zb, it
def image(V, L, sortie, o, c, zoom=1.3, W=1200, H=None, SS=2, J=None, sans=(), seul=(), envers=True):
    J = J or matieres(V); H = H or int(W*.66); L = [l for l in L if not re.search('glass|_dmg|invis|mirror_CE$', l[1] + l[0]) and not any(re.search(s, l[0] + '|' + l[1]) for s in sans) and (not seul or any(re.search(s, l[0] + '|' + l[1]) for s in seul))]
    dbl = {k for k, v in J.items() if v.get('doubleSided')}; w, h = W*SS, H*SS; o, c = np.array(o, float), np.array(c, float); a = (c - o)/np.linalg.norm(c - o); dr = np.cross(a, (0, 0, 1) if abs(a[2]) < .98 else (0, 1, 0)); dr /= np.linalg.norm(dr); K = np.stack((dr, np.cross(dr, a), a)); f = zoom*w/2
    P = np.concatenate([l[2] for l in L]); G = np.repeat(np.arange(len(L)), [len(l[2]) for l in L]); D2 = np.array([l[1] in dbl for l in L])[G]; ng = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); dos = (ng*(o - P[:, 0])).sum(1) <= 0; k = (~dos | D2) if envers else np.ones(len(P), bool); loc = np.concatenate([np.arange(len(l[2])) for l in L])[k]; P, G, ng = P[k], G[k], ng[k]
    q = (P - o) @ K.T; z = np.maximum(q[..., 2], 1e-3); zb, it = trame(np.stack((w/2 + q[..., 0]/z*f, h/2 - q[..., 1]/z*f, q[..., 2]), -1), w, h); im = np.zeros((h, w, 3)); im[:] = (.55, .18, .55); ys, xs = np.where(it >= 0); t = it[ys, xs]; X = o + (np.stack(((xs + .5 - w/2)/f, -(ys + .5 - h/2)/f, np.ones(len(xs))), -1) @ K)*zb[ys, xs][:, None]
    p0, e1, e2 = P[t, 0], P[t, 1] - P[t, 0], P[t, 2] - P[t, 0]; r = X - p0; s = lambda x, y: (x*y).sum(1); d = s(e1, e1)*s(e2, e2) - s(e1, e2)**2 + 1e-18; bu = (s(e2, e2)*s(r, e1) - s(e1, e2)*s(r, e2))/d; bv = (s(e1, e1)*s(r, e2) - s(e1, e2)*s(r, e1))/d; B = np.stack((1 - bu - bv, bu, bv), 1)[..., None]; col = np.zeros((len(t), 3)); n = np.zeros((len(t), 3)); g = G[t]
    for i in np.unique(g): m = g == i; j = loc[t[m]]; n[m] = (L[i][3][j]*B[m]).sum(1); col[m] = couleur(V, J, L[i][1], (L[i][4][j]*B[m]).sum(1), (L[i][5][j]*B[m]).sum(1))
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; vu = o - X; vu /= np.linalg.norm(vu, axis=1)[:, None]; n = np.where((s(n, vu) < 0)[:, None], -n, n); lu = np.array((.35, .45, .82)); lum = .50 + .25*n[:, 2] + .55*np.clip(n @ lu, 0, 1) + .25*np.clip(s(n, vu), 0, 1)
    rg = np.random.default_rng(1); oc = np.zeros(len(t)); zi = np.where(np.isfinite(zb), zb, 99); zz = zb[ys, xs]
    for i in range(16): an, ra = rg.uniform(0, 6.283, len(t)), .06*np.sqrt(rg.random(len(t)))*f/zz; e = zz - zi[np.clip((ys + np.sin(an)*ra).astype(int), 0, h - 1), np.clip((xs + np.cos(an)*ra).astype(int), 0, w - 1)]; oc += (e > .005)*(e < .20)
    im[ys, xs] = col*(lum*np.clip(1.1 - oc/16, .3, 1))[:, None]; im = im.reshape(H, SS, W, SS, 3).mean((1, 3)); im = np.clip(np.where(im <= .0031308, im*12.92, 1.055*np.maximum(im, 1e-9)**(1/2.4) - .055), 0, 1); Image.fromarray((im*255).astype(np.uint8)).save(sortie)
    return L, it, G, loc
if __name__ == '__main__':
    v = sys.argv; n = [float(x) for x in v[4:11]]; W = int(v[11]) if len(v) > 11 and v[11].isdigit() else 1200; opt = {k: next((x[5:].split(',') for x in v if x.startswith(k + '=')), ()) for k in ('sans', 'seul')}; L = scene(v[1], v[2] if os.path.sep in v[2] or '/' in v[2] else v[1] + '/' + v[2]); image(v[1], L, v[3], n[:3], n[3:6], n[6], W, **opt); print(v[3])
