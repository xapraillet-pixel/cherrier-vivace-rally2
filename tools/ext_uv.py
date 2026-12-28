# UV des pieces exterieures. 1) UV0 et UV1 (livree) des pieces peintes, repris des panneaux du jeu ; 2) la liste des morceaux non peints pour la planche commune.
#   python Outils/ext_uv.py -> 3D/ext_uv.npz    suite : ext_cuisson.py (Blender), ext_planche.py, ext_export.py
import os, sys, pickle, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..')
G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb')); Z = {}
for f in ('ext_pieces.npz', 'ext_elargisseur.npz'):
    z = np.load(os.path.join(R, '3D', f))
    for k in z.files:
        if k.endswith('|p') and len(z[k]): b = k[:-1]; Z[b[:-1]] = [z[k].astype(float), z[b + 'n'].astype(float), z[b + 'u'].astype(float) if b + 'u' in z.files else None]
def source(*noms):                                                                        # panneaux du jeu : positions, normales, UV0, UV1, numero d'ilot de livree
    q = [np.concatenate([np.asarray(a).reshape(-1, 3, a.shape[-1]) for a in s]) for s in zip(*[x[1:5] for n in noms for x in G[n] if x[0] == 'vivace'])]; P, N, U, V = q
    pt = np.unique(np.round(np.concatenate((V.reshape(-1, 2), P.reshape(-1, 3)), 1), 5), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); par = np.arange(pt.max() + 1)
    def r(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in pt: par[r(a)] = r(b); par[r(b)] = r(c)
    ok = np.isfinite(V).all((1, 2)) & (abs((V[:, 1, 0] - V[:, 0, 0])*(V[:, 2, 1] - V[:, 0, 1]) - (V[:, 1, 1] - V[:, 0, 1])*(V[:, 2, 0] - V[:, 0, 0])) > 1e-9); return P, N, U, V, np.array([r(a) for a in pt[:, 0]]), ok
def bary(p, T, borne):                                                                    # coordonnees de p dans chaque triangle ; borne : ramene au point le plus proche
    e, f, q = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0], p - T[:, 0]; a, b, c, d, g = (e*e).sum(1), (e*f).sum(1), (f*f).sum(1), (q*e).sum(1), (q*f).sum(1); k = np.maximum(a*c - b*b, 1e-16); s, t = (c*d - b*g)/k, (a*g - b*d)/k; B = np.stack((1 - s - t, s, t), 1)
    if not borne: return B
    h = (B < 0).any(1); m = np.full(len(T), 9.); S = B.copy()
    for i, j in ((0, 1), (1, 2), (2, 0)): u = T[:, j] - T[:, i]; x = np.clip(((p - T[:, i])*u).sum(1)/np.maximum((u*u).sum(1), 1e-16), 0, 1); w = np.linalg.norm(T[:, i] + x[:, None]*u - p, axis=1); C = np.zeros_like(B); C[np.arange(len(T)), i], C[np.arange(len(T)), j] = 1 - x, x; z = h & (w < m); S[z], m[z] = C[z], w[z]
    return S
def exact(P, S, N):                                                                       # morceau d'un panneau du jeu : le triangle d'origine qui contient son centre, prolonge a plat
    U, V, pire = np.zeros(P.shape[:2] + (2,)), np.zeros(P.shape[:2] + (2,)), []
    c = P.mean(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; m = np.cross(S[0][:, 1] - S[0][:, 0], S[0][:, 2] - S[0][:, 0]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-20; lo, hi = S[0].min(1) - .06, S[0].max(1) + .06
    for i in range(len(P)):
        k = np.where(((c[i] > lo) & (c[i] < hi)).all(1) & (m @ n[i] > .2))[0]; k = k if len(k) else np.where((m @ n[i] > -.5))[0]; T = S[0][k]; B = bary(c[i], T, True); d = np.linalg.norm(np.einsum('ij,ijk->ik', B, T) - c[i], axis=1) + .002*(1 - m[k] @ n[i]) + .0005*~S[5][k]; j = k[d.argmin()]; pire.append(d.min())
        for h in range(3): b = np.clip(bary(P[i, h], S[0][j:j+1], False)[0], -3, 4); b /= b.sum(); U[i, h], V[i, h] = b @ S[2][j], b @ S[3][j]
    return U, V, np.array(pire)
def livree(P, N, S):                                                                      # piece a nous : livree du panneau du jeu qu'elle remplace, sans jamais sauter d'un ilot a l'autre dans un triangle
    V = np.zeros(P.shape[:2] + (2,)); g = S[4]; il = np.unique(g[S[5]]); m = np.cross(S[0][:, 1] - S[0][:, 0], S[0][:, 2] - S[0][:, 0]); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-20; n = N.mean(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-20; c = P.mean(1)
    for i in range(len(P)):
        k = np.where(S[5])[0]; B = bary(c[i], S[0][k], True); d = np.linalg.norm(np.einsum('ij,ijk->ik', B, S[0][k]) - c[i], axis=1) + .05*(1 - m[k] @ n[i]); a = g[k[d.argmin()]]; k = k[g[k] == a]
        for h in range(3): B = bary(P[i, h], S[0][k], True); q = np.einsum('ij,ijk->ik', B, S[0][k]); d = np.linalg.norm(q - P[i, h], axis=1) + .03*(1 - m[k] @ n[i]); j = d.argmin(); V[i, h] = B[j] @ S[3][k[j]] + 2e-4*np.array(((0, 0), (1, 0), (0, 1)))[h]     # jamais de triangle de surface nulle dans la livree
    return V
def deplie(P, nom):                                                                       # derriere les roues et sous la tole : la livree du jeu n'a pas de place pour ces surfaces, on prend le vide a droite de sa planche. Contour deroule a plat, meme echelle dans les deux sens
    sys.path.insert(0, I); import ext_elargisseur as EL; global CO
    if 'CO' not in globals(): c = EL.Bouclier(G).C; c = np.r_[c, [(.975, 1.725), (.975, 1.60)]]; CO = np.degrees(np.arctan2(c[:, 0], c[:, 1] - 1.30)), np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    for d, (u0, v0, y0, z0) in {'aile': (.004, .83, -1.69, .23), 'parechocs': (.114, .83, -1.88, .23), 'bas_porte': (.68, .93, .40, .23), 'porte': (.802, .84, .42, .30), 'cadre': (.802, .84, .42, .30), 'arriere': (.802, .84, .42, .30)}.items():      # elargisseurs vus de cote, d'un seul tenant, dans les vides de la planche ; porte, cadre et arriere se suivent
        if nom.startswith(d): u = u0 + .12*(P[..., 1] - y0); v = v0 + .24*(P[..., 2] - z0); return np.stack((u, v if (P[..., 0].mean() > 0) == (CG > 0) else 1 - v), -1) + 2e-4*np.array(((0, 0), (1, 0), (0, 1)))[None]
    s = np.interp(np.degrees(np.arctan2(abs(P[..., 0]), P[..., 1] - 1.30)), *CO); k = .24; q = 2e-4*np.array(((0, 0), (1, 0), (0, 1)))[None]
    if 'flanc' in nom:                                                                   # tranche avant, derriere la roue : deroulee a sa vraie largeur a la suite du flanc, au lieu de 2 pixels
        _, xl = EL.tranche(P); r = EL.tranche(P)[0].any(1)[:, None]; bd = np.interp(np.degrees(np.arctan2(xl, P[..., 1] - 1.30)), *CO); s = np.where(r, bd + np.maximum(xl - abs(P[..., 0]), 0), s)
    if 'flanc' in nom: v = .800 + k*(s - 1.02); u = .800 + k/2*(.85 - P[..., 2])
    else: v = .5 + k*s*np.sign(P[..., 0]); u = .905 + k/2*(.565 - P[..., 2]); return np.stack((u, v if CG > 0 else 1 - v), -1) + q
    return np.stack((u, v if (P[..., 0].mean() > 0) == (CG > 0) else 1 - v), -1) + q
def zone_neutre():                                                                        # carre de la planche du jeu sans relief, pleinement peint : nos pieces peintes s'y posent
    t = 'D:/rallye2_livree/tex/vivace_main_'; a = lambda n: np.asarray(Image.open(t + n).convert('RGB'), np.float32); z = __import__('zipfile').ZipFile('D:/BeamNG.drive/content/vehicles/vivace.zip'); aov = [n for n in z.namelist() if 'vivace_main_ao' in n or 'vivace_main_cc' in n]; B = 32
    ok = (a('c.data.png')[..., 0] > 250) & (abs(a('nm.normal.png')[..., :2] - 127.5).max(2) < 3); h, w = ok.shape
    for n in aov:
        try: im = Image.open(__import__('io').BytesIO(z.read(n))).convert('L').resize((w, h)); ok &= np.asarray(im) > 240; print('  lu', n)
        except Exception as e: print('  illisible', n, e)
    f = ok[:h//B*B, :w//B*B].reshape(h//B, B, w//B, B).mean((1, 3)); g = lambda y, x, r: f[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1].min(); c = [(y, x) for y in range(2, h//B - 2) for x in range(2, w//B - 2) if f[y, x] == 1]; r, p = max((next((q - 1 for q in range(1, 9) if g(y, x, q) < 1), 8), (y, x)) for y, x in c); print('zone neutre : %d px autour de' % ((2*r + 1)*B), p, len(c)); return np.array(((p[1] + .5)*B/w, 1 - (p[0] + .5)*B/h)), (r + .4)*B/w
def rebouche(Z, D, o, r):                                                                # fausse grille d'angle du pare-chocs avant : peinture unie, et la livree continue dessus
    from ext_pieces import fausse_grille
    k = 'tole_bumper_wide_F|peinture'; P = Z[k][0]; U, V = D[k + '|u'], D[k + '|v']; g = fausse_grille(U); de = U[..., 0].max(1) > .012; c = P.mean(1)
    for s in (1, -1):
        cle = lambda i, j: tuple(np.round(P[i, j], 4)); T = np.where(g & (c[:, 0]*s > 0))[0]; pts = {}; [pts.setdefault(cle(i, j), len(pts)) for i in T for j in range(3)]; n = len(pts); fixe = {}
        for i in np.where(de & ~g & (c[:, 0]*s > .6))[0]:
            for j in range(3):
                if cle(i, j) in pts: fixe.setdefault(pts[cle(i, j)], []).append(V[i, j])
        X = np.array(list(pts)); F = np.array(sorted(fixe)); B = np.array([np.mean(fixe[q], 0) for q in F]); M = np.linalg.lstsq(np.c_[X[F], np.ones(len(F))], B, rcond=None)[0]; base = np.c_[X, np.ones(n)] @ M     # plan qui suit la tole autour, puis l'ecart au bord est reparti dedans
        A = np.zeros((n, n))
        for i in T:
            q = [pts[cle(i, j)] for j in range(3)]
            for a, b in ((0, 1), (1, 2), (2, 0)): w = 1/np.linalg.norm(X[q[a]] - X[q[b]]); A[q[a], q[b]] = A[q[b], q[a]] = w
        L = np.diag(A.sum(1)) - A; e = np.zeros((n, 2)); L[F] = 0; L[F, F] = 1; e[F] = B - base[F]; v = base + np.linalg.solve(L, e); print('fausse grille rebouchee : %d triangles, %d points de bord, ecart au plan %.4f' % (len(T), len(F), abs(e).max()))
        for i in T: V[i] = [v[pts[cle(i, j)]] for j in range(3)]
        bord = {cle(i, j) for i in T for j in range(3)}; y = np.array([i for i in np.where(de & (c[:, 0]*s > .6))[0] if not g[i] and any(cle(i, j) in bord for j in range(3))]); y = np.r_[T, y]
        q = np.stack((P[y] @ (.72, .69*0 + .0, 0) * s + P[y] @ (0, .69, 0), P[y][..., 2]), -1); q -= (q.reshape(-1, 2).min(0) + q.reshape(-1, 2).max(0))/2; U[y] = o + q/abs(q).max()*r*.9
ORIG = {'tole_fender_cut_F*': ['vivace_fender_cut_F*'], 'tole_bumper_wide_F': ['vivace_bumper_wide_F'], 'tole_bumper_skirt_a_F': ['vivace_bumper_skirt_a_F'], 'tole_quarterpanels_cut': ['vivace_quarterpanels_cut'], 'tole_door_R*': ['vivace_door_R*'], 'capot': ['vivace_hood_a'], 'bas_caisse_*': ['vivace_sideskirt_wide_a_*'], 'parechocs_ar_vivace': ['vivace_bumper_wide_R']}
NOUS = {'aile_*': ['vivace_fenderflare_race_F*', 'vivace_fender_cut_F*'], 'parechocs_*': ['vivace_bumperflare_race_F*', 'vivace_bumper_wide_F'], **{n + '_*': ['vivace_fenderflare_race_R*', 'vivace_doorflare_race_R*'] for n in ('bas_porte', 'cadre', 'arriere')}, 'porte_*': ['vivace_doorflare_race_R*', 'vivace_door_R*'], 'flanc_*': ['vivace_bumper_wide_R'], 'bouclier0_C': ['vivace_bumper_wide_R'], 'bouclier1_C': ['vivace_bumper_wide_R']}
if __name__ == '__main__':
    q_ = source('vivace_bumper_wide_R'); w_ = q_[5]; CG = np.sign((q_[0][w_][..., 0]*(q_[3][w_][..., 1] - .5)).sum()); print('cote gauche en haut de la planche :', CG > 0); D = {}; o, r = zone_neutre(); vu = set()
    for k, (P, N, U) in Z.items():
        n, m = k.split('|')
        if m != 'peinture': continue
        for T, f in ((ORIG, 1), (NOUS, 0)):
            for a, s in T.items():
                for c in 'LR':
                    if a.replace('*', c) != n or k in vu: continue
                    vu.add(k); S = source(*[x.replace('*', c) for x in s])
                    if f: u, v, e = exact(P, S, N); print('%-28s %5d triangles, ecart moyen %.2f mm, pire %.1f mm, UV0 contre celle gardee %.4f' % (n, len(P), e.mean()*1000, e.max()*1000, np.median(abs(u - U)) if U is not None else -1)); u = U if U is not None and 'bas_caisse' not in n else u
                    else:
                        v = deplie(P, n) if n.startswith(('flanc', 'bouclier', 'aile', 'bas_porte', 'parechocs', 'porte', 'cadre', 'arriere')) else livree(P, N, S); x = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ax = abs(x).argmax(1); ij = np.array([(1, 2), (0, 2), (0, 1)])[ax]; q = np.take_along_axis(P, ij[:, None, :].repeat(3, 1), 2); q = q - q.mean((0, 1)); u = o + q/abs(q).max()*r*.95*np.array((1, 1)); print('%-28s %5d triangles a nous, livree u %.2f..%.2f v %.2f..%.2f' % (n, len(P), v[..., 0].min(), v[..., 0].max(), v[..., 1].min(), v[..., 1].max()))
                    D[k + '|u'], D[k + '|v'] = u.astype(np.float32), v.astype(np.float32)
    rebouche(Z, D, o, r)
    print('peintes sans UV :', [k for k in Z if 'peinture' in k and k not in vu]); np.savez(os.path.join(R, '3D', 'ext_uv.npz'), **D)
