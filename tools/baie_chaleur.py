# Collecteur et turbine qui rougissent : carte de lumiere, matieres, modele et piece, a partir des fichiers de baie_jeu.py.   python Outils/baie_chaleur.py   -> 3D/montage_chaleur/
# Meme modele, memes UV, aucun triangle en plus : seuls les triangles chauds changent de matiere. Le calcul des temperatures est dans lua/controller/cherrier_rally2_heat.lua
import os, sys, re, json, copy, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import baie_moteur as B, baie_outils as O
V = os.path.join(I, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); S = os.path.join(I, '..', '3D', 'montage_chaleur'); os.makedirs(S, exist_ok=True); A_ = '/vehicles/vivace/'; MA = 'cherrier_rally2_engine_bay'; PX = 1024; SS = 2
TUBES, REUNION, TURBINE, SORTIE, DESCENTE = (1, 2, 3, 4), 6, 5, 7, 14; ZONE = {**{k: 'cherrier_rally2_header' for k in TUBES + (REUNION,)}, **{k: 'cherrier_rally2_turbine' for k in (TURBINE, SORTIE, DESCENTE)}}
p = next(p for p in B.tout() if p.nom == 'echappement'); C, K = [], []
for i, q in enumerate(p.L): t = np.asarray(q.t[0]).reshape(-1, 3, 3); C.append(t.mean(1)); K += [i]*len(t)
C, K = np.concatenate(C), np.array(K)
def morceau(P): d = np.concatenate([np.linalg.norm(P.mean(1)[a:a + 400, None] - C[None], axis=2) for a in range(0, len(P), 400)]); return np.where(d.min(1) < 1e-4, K[d.argmin(1)], -1)
np.save('D:/rallye2_tmp/zones_chaudes.npy', np.isin(morceau(np.load(I + '/../3D/moteur_rally2_final.npz')['4|echappement|m|p'].reshape(-1, 3, 3).astype(float)), list(ZONE)))      # pour baie_chaleur_vue.py
# --- modele : le maillage du turbo est coupe en trois matieres
x = open(V + '/cherrier_rally2_engine_bay.dae', encoding='utf8').read(); a = x.index('<geometry id="cherrier_rally2_turbo-mesh"'); b = x.index('</geometry>', a); g = x[a:b]; f_ = lambda s: np.array(re.search(r'<float_array id="cherrier_rally2_turbo-%s-a"[^>]*>([^<]*)<' % s, g).group(1).split(), float)
P, U = f_('pos').reshape(-1, 3), f_('uv').reshape(-1, 2); m = re.search(r'<triangles material="([^"]+)" count="\d+">(.*?)<p>([^<]*)</p></triangles>', g, re.S); F = np.array(m.group(3).split(), int).reshape(-1, 3); k = morceau(P[F]); mt = np.array([ZONE.get(i, MA) for i in k]); L = [MA] + sorted(set(ZONE.values()))
g = g.replace(m.group(0), '\n'.join('<triangles material="%s-material" count="%d">%s<p>%s</p></triangles>' % (n, (mt == n).sum(), m.group(2), ' '.join(map(str, F[mt == n].ravel()))) for n in L)); y = x[:a] + g + x[b:]
i = y.index('<node id="cherrier_rally2_turbo"'); j = y.index('</node>', i); n_ = y[i:j]; im = re.search(r'<instance_material symbol="%s-material" target="#%s-material"/>' % (MA, MA), n_).group(0); y = y[:i] + n_.replace(im, ''.join(im.replace(MA, n) for n in L)) + y[j:]
ma = re.search(r'<material id="%s-material".*?</material>' % MA, y, re.S).group(0); y = y.replace(ma, ma + ''.join(ma.replace('id="%s-material" name="%s"' % (MA, MA), 'id="%s-material" name="%s"' % (n, n)) for n in L[1:])); open(S + '/cherrier_rally2_engine_bay.dae', 'w', encoding='utf8', newline='\n').write(y); print({n: int((mt == n).sum()) for n in L}, 'triangles, total inchange', len(F))
# --- lumiere : calculee en chaque point de la surface, a sa vraie place sur la piece
N = PX*SS; PO = np.zeros((N, N, 3)); QU = np.full((N, N), -1)
for t, i in zip(F[mt != MA], k[mt != MA]):
    u = U[t]*[N, -N] + [0, N]; lo, hi = np.maximum(np.floor(u.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(u.max(0)).astype(int) + 2, N); X, Y = np.meshgrid(np.arange(lo[0], hi[0]) + .5, np.arange(lo[1], hi[1]) + .5); e, f = u[1] - u[0], u[2] - u[0]; d = e[0]*f[1] - e[1]*f[0]
    if abs(d) < 1e-9: continue
    s = ((X - u[0, 0])*f[1] - (Y - u[0, 1])*f[0])/d; w = ((Y - u[0, 1])*e[0] - (X - u[0, 0])*e[1])/d; o = (s >= -.02) & (w >= -.02) & (s + w <= 1.02); r = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; PO[r][o] = (P[t[0]] + s[..., None]*(P[t[1]] - P[t[0]]) + w[..., None]*(P[t[2]] - P[t[0]]))[o]; QU[r][o] = i
src = open(I + '/baie_moteur.py', encoding='utf8').read(); e_ = src[src.index('def echappement'):src.index('def ovale')]; ns = dict(vars(B)); ns.update(CYL=B.CYL); PR = eval(re.search(r'PR = (\[\[.*?\]\])\n', e_, re.S).group(1), ns); ct = B.TU - B.AX*.052; e0 = ct - B.AX*.046
DP = [tuple(e0), tuple(e0 - B.AX*.018), (-.098, -1.284, .648), (-.108, -1.318, .600), (-.092, -1.352, .542), (-.045, -1.362, .488), (.010, -1.350, .460), (.054, -1.312, .452), (.073, -1.285, .451)]
W = np.zeros((N, N)); po = lambda s, c, l: np.exp(-((s - c)/l)**2)
def long(i, pts):
    c = O.courbe(pts, .003); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; T = np.gradient(c, s, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; ku = np.gradient(T, s, axis=0); M = QU == i; Q = PO[M]; j = np.concatenate([np.linalg.norm(Q[a:a + 4000, None] - c[None], axis=2).argmin(1) for a in range(0, len(Q), 4000)]); d = Q - c[j]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    lis = lambda v: np.convolve(np.pad(v, 6, 'edge'), np.ones(13)/13, 'valid'); kk = np.clip(lis(np.linalg.norm(ku, axis=1))*.026, 0, 1); return M, s[j], s[-1], kk[j], -(d*ku[j]).sum(1)/(np.linalg.norm(ku[j], axis=1) + 1e-6)
for i, pts in zip(TUBES, PR):                                                            # bride froide ; gaz le plus chaud juste apres ; exterieur des coudes ; reunion ; colliers plus froids
    M, s, l, cou, ext = long(i, pts); w = .34 + .30*po(s, .032, .030) + .42*cou*(.55 + .45*ext) + .34*po(s, l, .050); w *= .25 + .75*np.clip((s - .002)/.020, 0, 1)
    for f in (.02, .30, .62, .93): w *= 1 - .45*po(s, f*l, .0050)
    W[M] = w
M, s, l, cou, ext = long(DESCENTE, DP); W[M] = (.62*np.exp(-s/.085) + .05)*(1 + .5*cou*ext)*(1 - .4*po(s, .12*l, .005))
M = QU == REUNION; q = PO[M]; W[M] = .80 + .16*po(q[:, 0], -.090, .025) - .30*po(q[:, 0], -.122, .006)
M = QU == TURBINE; d = PO[M] - ct; ax = d @ B.AX; ra = np.linalg.norm(d - ax[:, None]*B.AX, axis=1); h = PO[M][:, 2]; W[M] = .44 + .34*np.clip((ra - .030)/.040, 0, 1) + .22*np.clip((h - .69)/.07, 0, 1) - .22*np.clip(ax/.030, 0, 1)
M = QU == SORTIE; d = PO[M] - ct; ax = -(d @ B.AX); W[M] = .46 - .20*np.clip((ax - .012)/.036, 0, 1)
idx = np.rint(np.load('D:/rallye2_tmp/cuit_rmi.npy')[::-1, :, 2]*64).astype(int); NM = list(B.MAT); idx = np.repeat(np.repeat(idx, max(N//len(idx), 1), 0), max(N//len(idx), 1), 1)[:N, :N]; W[np.isin(idx, [NM.index(z) for z in ('inox', 'usine')]) & (QU >= 0)] *= .22     # colliers et ecrous : acier poli, serre a froid
def tache(e, g):                                                                         # irregularites dans l'espace, donc sans couture entre les morceaux de planche
    r = np.random.default_rng(g); T = np.pad(r.random((14, 14, 14)), ((0, 1),)*3, 'wrap'); z = (PO[QU >= 0]/e) % 14; a = np.floor(z).astype(int); f = z - a; f = f*f*(3 - 2*f); v = 0
    for c in np.ndindex(2, 2, 2): v = v + T[tuple((a + c).T)]*np.prod(np.where(c, f, 1 - f), 1)
    return v*2 - 1
M = QU >= 0; b = np.asarray(Image.open(V + '/cherrier_rally2_engine_b.color.png').convert('L').resize((N, N)), float); flou = np.asarray(Image.fromarray(b.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), float)
W[M] *= 1 + .30*tache(.030, 1) + .20*tache(.011, 2) + .12*tache(.0045, 3); W[M] *= np.clip(1 + .25*(flou - b)[M]/40, .75, 1.2); W = np.clip(W, 0, 1)**1.7          # le metal noirci rayonne un peu plus que le metal clair
R = np.stack((W, W*(.25 + .75*W), W*(.08 + .92*W**2)), -1); pl = M.copy()                # points les plus chauds : plus orange ; zones tiedes : rouge sombre
for _ in range(6*SS):
    for ax_, s_ in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(pl, s_, ax_) & ~pl; R[r] = np.roll(R, s_, ax_)[r]; pl |= r
R = R.reshape(PX, SS, PX, SS, 3).mean((1, 3)); Image.fromarray(np.rint(255*np.where(R <= .0031308, R*12.92, 1.055*np.clip(R, 1e-9, 1)**(1/2.4) - .055)).astype(np.uint8)).save(S + '/cherrier_rally2_engine_glow.color.png'); print('lumiere : moyenne %.2f, tubes %.2f, volute %.2f' % (W[M].mean(), W[np.isin(QU, TUBES)].mean(), W[QU == TURBINE].mean()))
# --- matieres et piece
J = json.load(open(V + '/cherrier_rally2_engine_bay.materials.json', encoding='utf8'))
def mat(n, pid, **k): q = copy.deepcopy(J[MA]); q.update(name=n, mapTo=n, persistentId=pid); q['Stages'][0].update(k); J[n] = q
for n, i in zip(L[1:], ('b1c6a0f2-5f0e-4b57-9d39-6a0d2f7f1c21', 'b1c6a0f2-5f0e-4b57-9d39-6a0d2f7f1c22')): mat(n, i)
mat('cherrier_rally2_engine_glow', 'b1c6a0f2-5f0e-4b57-9d39-6a0d2f7f1c23', emissiveMap=A_ + 'cherrier_rally2_engine_glow.color.png', emissiveFactor=[1, .24, .03], emissiveIntensityNits=3000)     # meme luminosite maximale que les disques de frein du jeu
json.dump(J, open(S + '/cherrier_rally2_engine_bay.materials.json', 'w', encoding='utf8', newline='\n'), indent=2)
t = open(V + '/vivace_rally2_enginebay.jbeam', encoding='utf8').read(); a = t.index('"vivace_enginebay_rally2": {'); b = t.index('\n},', a); assert 'cherrier_rally2_heat' not in t[a:b]
t = t[:b] + '''
    "controller": [
        ["fileName"],
        ["cherrier_rally2_heat", {"name": "cherrier_rally2_heat"}],
    ],
    "glowMap": {
''' + ''.join('        "%s": {"simpleFunction": "%s", "off": "%s", "on": "cherrier_rally2_engine_glow"},\n' % (n, n.replace('cherrier_rally2', 'cr2_heat'), MA) for n in L[1:]) + '    },' + t[b:]; open(S + '/vivace_rally2_enginebay.jbeam', 'w', encoding='utf8', newline='\n').write(t); import jb; print('piece relue :', [k for k in jb.parse(t)['vivace_enginebay_rally2']])
