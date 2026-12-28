# Deformation de l'arceau au choc, hors jeu : voiture officielle (gravel_SQ) contre la notre, memes chocs. Lit les vrais jbeam (pli, casse, limites) et colle le modele 3D aux points comme le jeu
# (point le plus proche et deux voisins). Limites : pas de contact entre pieces, pneus absents. Sert a comparer deux arceaux, pas a prevoir le rendu exact.   python Outils/arceau_choc.py [cas ...]
import os, sys, re, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import montage as M, controle as C, jb
R = os.path.join(I, '..'); OFF = os.path.join(R, 'Voiture du jeu', 'vehicles', 'vivace'); S = 'D:/rallye2_choc/'; num = jb.num; INF = 1e30
CAS = {'toit': 'a l\'envers a 30 km/h, a plat', 'angle': 'a l\'envers a 40 km/h, sur l\'angle avant gauche', 'poteau': 'poteau dans la porte gauche a 50 km/h', 'tonneau': 'sur l\'arete gauche du toit a 45 km/h', 'mur': 'mur de face a 80 km/h'}
def liste(v): return v if isinstance(v, list) else [v]
def voiture(pc, anc=None):
    if anc: garde = C.P['vivace_rollcage_works_rally2']; C.P['vivace_rollcage_works_rally2'] = anc
    O = jb.assemble(C.P, pc['parts'], 'vivace'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); T = [q[:3] for p in O for q in (C.P[p].get('triangles') or [])[1:] if isinstance(q, list) and len(q) > 2 and all(isinstance(z, str) and z in nd for z in q[:3])]
    if anc: C.P['vivace_rollcage_works_rally2'] = garde
    return nd, bm, T, O
def rot(ax, a): c, s = np.cos(a), np.sin(a); i, j = [(1, 2), (2, 0), (0, 1)][ax]; m = np.eye(3); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
def choc(V, cas, T=.30, dt=.0005, suivi=None):
    nd, bm, tri, _ = V; N = list(nd); ix = {n: i for i, n in enumerate(N)}; X0 = np.array([nd[n]['pos'] for n in N], float); m = np.array([max(nd[n]['w'], .3) for n in N]); libre = np.array([nd[n]['p'].get('collision') is not False for n in N])
    for n in ('fw1l', 'fw1ll', 'fw1r', 'fw1rr', 'rw1l', 'rw1ll', 'rw1r', 'rw1rr'):
        if n in ix: m[ix[n]] += 9
    B = []; G = {}
    for a, b, c, p in bm:
        if a not in ix or b not in ix: continue
        L = np.linalg.norm(X0[ix[a]] - X0[ix[b]])
        if L < 1e-4: continue
        t = str(c.get('beamType', '|NORMAL')); k = num(c.get('beamSpring'), jb.DEF['beamSpring']); d = num(c.get('beamDamp'), jb.DEF['beamDamp']); r = L*num(c.get('beamPrecompression'), 1.) if num(c.get('beamPrecompressionTime'), 0) == 0 else L; lo, hi, kl = 0, INF, 0
        if 'BOUNDED' in t: s, l = c.get('shortBoundRange'), c.get('longBoundRange'); lo = r - (s if isinstance(s, float) else r*num(c.get('beamShortBound'), 1.)); hi = r + (l if isinstance(l, float) else r*num(c.get('beamLongBound'), 1.)); kl = num(c.get('beamLimitSpring'), 0)
        if 'ANISOTROPIC' in t: k = max(k, num(c.get('springExpansion'), 0))
        g = [q for q in liste(c.get('breakGroup') or []) if q]; [G.setdefault(q, []).append(len(B)) for q in g]; lm = c.get('deformLimitExpansion'); lm = lm if isinstance(lm, float) else c.get('deformLimit')
        B.append((ix[a], ix[b], k, d, r, L, lo, hi, kl, num(c.get('beamDeform'), 220000.) or INF, num(c.get('beamStrength'), INF) or INF, 'SUPPORT' in t, g, lm if isinstance(lm, float) else INF))
    A, Bb = (np.array([q[i] for q in B]) for i in (0, 1)); K, D, L0, Li, LO, HI, KL, DF, ST = (np.array([q[i] for q in B], float) for i in range(2, 11)); SU = np.array([q[11] for q in B]); LM = np.array([q[13] for q in B]); al = np.ones(len(B), bool); mr = m[A]*m[Bb]/(m[A] + m[Bb]); r0 = L0.copy()
    c0 = X0.mean(0); Q = np.eye(3); v = 0
    if cas == 'toit': Q = rot(1, np.pi); v = 30
    if cas == 'angle': Q = rot(0, -.30) @ rot(1, np.pi + .30); v = 40
    if cas == 'tonneau': Q = rot(1, np.pi - .75) ; v = 45
    if cas == 'pose': v = .5*3.6                                                          # voiture a l'endroit, lachee de 1 cm (chandelles)
    if cas.split(':')[0] in ('poteau', 'mur'): v = {'poteau': 50, 'mur': 80}[cas.split(':')[0]]
    X = (X0 - c0) @ Q.T; W = np.zeros_like(X); sol = cas in ('toit', 'angle', 'tonneau', 'pose'); cas, *yp = cas.split(':'); yp = [float(q) for q in yp] or [.05]
    if sol: z0 = X[:, 2].min() - .005; W[:, 2] = -v/3.6
    elif cas == 'mur': X = X0 - c0; mur = X[:, 1].min() - .005; W[:, 1] = -v/3.6
    else:                                                                                 # poteau de 20 cm, au droit du baquet ; il touche les triangles de collision
        X = X0 - c0; W[:, 0] = v/3.6; TI = []; TW = []
        for q in tri:
            i = [ix[z] for z in q]; n = max(2, int(max(np.linalg.norm(X0[i[a]] - X0[i[b]]) for a, b in ((0, 1), (1, 2), (2, 0)))/.06)); [(TI.append(i), TW.append((a/n, b/n, 1 - (a + b)/n))) for a in range(n + 1) for b in range(n + 1 - a)]
        TI, TW = np.array(TI), np.array(TW); py = yp[0] - c0[1]; P = np.einsum('ij,ijk->ik', TW, X[TI]); px = P[np.abs(P[:, 1] - py) < .10, 0].max() + .11
    E0 = (m*(W**2).sum(1)).sum()/2; fmt = []
    for it in range(int(T/dt)):
        d = X[Bb] - X[A]; L = np.maximum(np.linalg.norm(d, axis=1), 1e-6); u = d/L[:, None]; vr = ((W[Bb] - W[A])*u).sum(1); e = L - L0; fs = np.where(SU & (e > 0), 0, K*e); ov = np.where(L > HI, L - HI, np.where(L < LO, L - LO, 0)); fs = fs + KL*ov
        ex = np.abs(fs) - DF; y = (ex > 0) & al & ~((fs > 0) & (L0 > LM*r0)); ke = np.where(ov != 0, K + KL, K) + 1e-9; dl = np.where(y, np.sign(fs)*ex/ke, 0); L0 += dl; LO += dl; HI += np.where(HI < INF/2, dl, 0); br = list(np.flatnonzero(al & (np.abs(fs) > ST))); fs = np.where(y, np.sign(fs)*DF, fs)
        while br:
            i = br.pop()
            if al[i]: al[i] = False; br += [j for g in B[i][12] for j in G[g] if al[j]]
        f = fs + mr*(1 - np.exp(-D*dt/mr))/dt*vr; f = np.where(al & ~(SU & (e > 0)), f, 0)[:, None]*u; F = np.zeros_like(X); np.add.at(F, A, f); np.add.at(F, Bb, -f)
        if sol: F[:, 2] -= 9.81*m
        W += F/m[:, None]*dt
        if cas == 'pose':                                                                 # frottement de Coulomb, 0,6
            h = np.flatnonzero((X[:, 2] < z0) & libre); v1 = np.maximum(W[h, 2], np.minimum((z0 - X[h, 2])*60, .3)); dv = .6*(v1 - W[h, 2]); W[h, 2] = v1; g = np.linalg.norm(W[h, :2], axis=1); W[h, :2] *= (np.maximum(g - dv, 0)/np.maximum(g, 1e-9))[:, None]
        elif sol or cas == 'mur':
            ax = 2 if sol else 1; h = (X[:, ax] < (z0 if sol else mur)) & libre; W[h, ax] = np.maximum(W[h, ax], np.minimum(((z0 if sol else mur) - X[h, ax])*60, 1.)); t = [i for i in range(3) if i != ax]; W[np.ix_(h, t)] *= .985
        else:
            P = np.einsum('ij,ijk->ik', TW, X[TI])[:, :2] - (px, py); rr = np.hypot(*P.T); h = np.flatnonzero(rr < .10)
            if len(h):
                n = P[h]/np.maximum(rr[h], 1e-6)[:, None]; n[n[:, 0] > 0] *= -1; vq = np.einsum('ij,ijk->ik', TW[h], W[TI[h]])[:, :2]; dv = np.maximum(np.minimum((.10 - rr[h])*60, 2.) - (vq*n).sum(1), 0); i = TI[h]; w = TW[h]; me = 1/(w**2/m[i]).sum(1); J = np.zeros((len(m), 2)); ct = np.zeros(len(m))
                for q in range(3): np.add.at(J, i[:, q], (me*dv*w[:, q]/m[i[:, q]])[:, None]*n); np.add.at(ct, i[:, q], w[:, q])
                W[:, :2] += J/np.maximum(ct, 1)[:, None]
        X = X + W*dt
        if suivi: suivi(it*dt, N, X, W, F, fs*al, B, z0 if sol else 0)
        if not np.isfinite(X).all(): print('   DIVERGE', cas, it*dt); return None
    c = al & (np.abs(L0/r0 - 1) > .002); Y = X; b = [i for i, n in enumerate(N) if 'vivace_body' in liste(nd[n]['p'].get('group'))]; a, k = X0[b], Y[b]                          # on ramene la voiture droite : plancher recale au mieux
    p = [i for i, n in enumerate(N) if n[:2] in ('f1', 'f2', 'f3', 'f4', 'r1', 'r2') and i in set(b)] or b; ca, cb = X0[p].mean(0), Y[p].mean(0); U, _, Vt = np.linalg.svd((X0[p] - ca).T @ (Y[p] - cb)); dgn = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]); O = U @ dgn @ Vt; Z = (Y - cb) @ O.T + ca
    return dict(N=N, X0=X0, X=Z, plie=int(c.sum()), casse=int((~al).sum()), E=(m*(W**2).sum(1)).sum()/2/E0, B=np.c_[A, Bb], al=al, brut=X, sol=z0 if sol else 0)
# ---------------------------------------------------------------- le modele 3D suit les points
def maille(f, nom):
    t = open(f, encoding='utf8', errors='ignore').read(); n = re.search(r'<node\b[^>]*\bname="%s"[^>]*>(.*?)</node>' % re.escape(nom), t, re.S); g = re.search(r'instance_geometry url="#([^"]+)"', n[1])[1]; mt = re.search(r'<matrix[^>]*>([^<]*)', n[1]); mt = np.array(mt[1].split(), float).reshape(4, 4) if mt else np.eye(4)
    b = t[t.index('<geometry id="%s"' % g):]; b = b[:b.index('</geometry>')]; sid = re.search(r'<input semantic="POSITION" source="#([^"]+)"', b)[1]; P = np.array(re.search(r'<source id="%s".*?<float_array[^>]*>([^<]*)' % re.escape(sid), b, re.S)[1].split(), float).reshape(-1, 3); F = []
    for x in re.findall(r'<(?:triangles|polylist)\b.*?</(?:triangles|polylist)>', b, re.S): st = max(map(int, re.findall(r'offset="(\d+)"', x))) + 1; o = int(re.search(r'semantic="VERTEX"[^>]*offset="(\d+)"', x)[1]) if re.search(r'semantic="VERTEX"[^>]*offset', x) else 0; F.append(np.array(re.search(r'<p>([^<]*)', x)[1].split(), int).reshape(-1, 3, st)[:, :, o])
    P = P @ mt[:3, :3].T + mt[:3, 3]; P, i = np.unique(P.round(5), axis=0, return_inverse=True); return P, i.ravel()[np.vstack(F)]
def accroche(Y, A, mode='doc'):                                                            # doc BeamNG (Flexbodies) : point le plus proche, puis deux voisins a environ 90 degres, les plus proches possible, et un 4e si possible
    d2 = ((Y[:, None] - A[None])**2).sum(2); o = np.argsort(d2, 1)[:, :12]; i = o[:, 0]
    u = A[o[:, 1:]] - A[i][:, None]; u /= np.linalg.norm(u, axis=2, keepdims=True); r = np.sqrt(np.take_along_axis(d2, o[:, 1:], 1)); best = np.full(len(Y), 1e9); a, b = o[:, 1].copy(), o[:, 2].copy(); m = u.shape[1]
    for p in range(m):
        for q in range(p + 1, m):
            c = np.abs((u[:, p]*u[:, q]).sum(1)); k = (r[:, p] + r[:, q])*(1 + (3 if mode == 'doc' else 1)*c**2) + np.where(c > .9, 5, 0); w = k < best; best[w] = k[w]; a[w] = o[w, p + 1]; b[w] = o[w, q + 1]
    return i, a, b
def peau(Y, D, nd, grp, mode='doc'):                                                      # position deformee de points quelconques, colles aux points du groupe
    I_ = np.array([i for i, n in enumerate(D['N']) if set(grp) & set(liste(nd[n]['p'].get('group')))]); A, B = D['X0'][I_], D['X'][I_]; i, j, k = accroche(Y, A, mode)
    def rep(P): a = P[j] - P[i]; b = P[k] - P[i]; n = np.cross(a, b); return np.stack([a, b, n/np.sqrt(np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)], 2)
    return B[i] + np.einsum('nij,nj->ni', rep(B), np.linalg.solve(rep(A), (Y - A[i])[:, :, None])[:, :, 0])
def aretes(F): return np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
def mesure(P, F, D, nd, grp, mode='doc'):
    Z = peau(P, D, nd, grp, mode); E = aretes(F); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); l = np.linalg.norm(Z[E[:, 0]] - Z[E[:, 1]], axis=1); g = L > .04; mi = peau((P[E[g, 0]] + P[E[g, 1]])/2, D, nd, grp, mode); fl = np.linalg.norm(mi - (Z[E[g, 0]] + Z[E[g, 1]])/2, axis=1)*1000; dz = np.linalg.norm(Z - P, axis=1)*1000
    ct = L < .05; dech = np.abs(l - L)[ct]*1000                                             # petites aretes : si elles s'allongent, le tube se dechire
    return Z, dict(dechire=1000*np.mean(dech > 15), dech_max=dech.max(), deplace_max=dz.max(), deplace_moy=dz.mean(), raide_p95=np.percentile(fl, 95), raide_max=fl.max(), etire_p99=np.percentile(np.maximum(l/np.maximum(L, .004), L/np.maximum(l, .004))[L > .004], 99))
def cars():
    N = M.prepare(); C.P.update({k: v for k, v in jb.load_parts([OFF]).items() if k not in C.P}); jeu = jb.parse(open(OFF + '/gravel_SQ.pc', encoding='utf8').read()); pc = jb.parse(open(M.T + '/rally2_gravel.pc', encoding='utf8').read()); pc['parts'] = M.monter(pc, N)[0]; pc['parts']['vivace_windownet_L'] = ''; pc['parts']['vivace_antenna'] = ''
    G = 'C:/Users/%s/AppData/Local/BeamNG/BeamNG.drive/current/mods/unpacked/cherrier_rally2/vehicles/vivace/vivace_rally2_cage.jbeam' % os.environ.get('USERNAME', ''); anc = list(jb.parse(open(G, encoding='utf8').read()).values())[0] if os.path.exists(G) else None; V = {'jeu': voiture(jeu), 'nous': voiture(pc)}
    if anc: V['ancien'] = voiture(pc, anc)
    return V
MESH = {'jeu': [(OFF + '/vivace.dae', 'vivace_rollcage', ('vivace_rollcage', 'vivace_body'))], 'nous': [(M.MOD + '/cherrier_rally2_cage.dae', 'cherrier_rally2_cage', ('vivace_rollcage', 'vivace_body'))]}
if __name__ == '__main__':
    os.makedirs(S, exist_ok=True); V = cars(); cas = sys.argv[1:] or list(CAS); K = {k: maille(*MESH[k][0][:2]) for k in MESH}
    for k, (P, F) in K.items(): E = aretes(F); L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); print('%-6s %5d triangles, %5d points, aretes : mediane %.0f mm, p90 %.0f, p99 %.0f, max %.0f ; boite %s %s' % (k, len(F), len(P), *np.percentile(L*1000, (50, 90, 99, 100)), P.min(0).round(2), P.max(0).round(2)))
    for v, (nd, bm, tri, O) in V.items(): print('%-6s %d noeuds, %d poutres, %.0f kg, arceau %s' % (v, len(nd), len(bm), sum(x['w'] for x in nd.values()), [(n, x['w']) for n, x in nd.items() if 'vivace_rollcage' in liste(x['p'].get('group'))][:3]))
    for c in cas:
        print('==', c, ':', CAS[c])
        for v in V:
            D = choc(V[v], c)
            if D is None: continue
            np.savez(S + '%s_%s.npz' % (c, v), **{k: D[k] for k in ('N', 'X0', 'X', 'B', 'al')}); k = 'jeu' if v == 'jeu' else 'nous'; g = MESH[k][0][2]; Z, r = mesure(*K[k], D, V[v][0], g); q = lambda n: 1000*np.linalg.norm(D['X'][D['N'].index(n)] - D['X0'][D['N'].index(n)]); print('  %-6s poutres pliees %4d cassees %3d energie restante %3.0f %% | arceau : deplacement moyen %3.0f mm, max %3.0f ; trop raide p95 %4.1f mm, max %3.0f ; etirement p99 x%.2f | toit %s' % (v, D['plie'], D['casse'], 100*D['E'], r['deplace_moy'], r['deplace_max'], r['raide_p95'], r['raide_max'], r['etire_p99'], ' '.join('%s %.0f' % (n, q(n)) for n in ('rf1l', 'rf1r', 'rf2l', 'rf2r', 'f9l', 'rc1'))), flush=True)
