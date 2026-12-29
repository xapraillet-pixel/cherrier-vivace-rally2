# Dos de tole visibles : la peinture du jeu n'a qu'une face, une piece pliee ou arrachee parait transparente (le pilote d'essai, 29/12/2026). Chaque piece est regardee seule de 60 cotes : quels triangles se voient de dos ?
#   python Outils/dos_visibles.py calcul|pose <vivace assemble>      calcul : 6 min, a refaire si une porte, une aile ou un pare-chocs change
import os, sys, re, numpy as np
def vues(n=60): i = np.arange(n) + .5; z = 1 - 2*i/n; a = np.pi*(1 + 5**.5)*i; r = np.sqrt(1 - z*z); return np.c_[r*np.cos(a), r*np.sin(a), z]
def visibles(P, n=60, pas=.006, mini=3):                                                  # nombre de pixels vus de dos, par triangle
    c = np.zeros(len(P), int); nm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    for d in vues(n):
        a = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); X = np.stack((P @ a, P @ b), -1)/pas; Z = P @ d; X -= X.min((0, 1)); W, H = (np.ceil(X.max((0, 1))).astype(int) + 2); zb = np.full((H, W), 1e9); ib = np.full((H, W), -1)
        x0 = np.floor(X.min(1)).astype(int); x1 = np.ceil(X.max(1)).astype(int) + 1
        for i in range(len(P)):
            (u0, v0), (u1, v1) = x0[i], x1[i]; U, V = np.meshgrid(np.arange(u0, u1) + .5, np.arange(v0, v1) + .5); A, B, C = X[i]; q = (B[0] - A[0])*(C[1] - A[1]) - (B[1] - A[1])*(C[0] - A[0])
            if abs(q) < 1e-6: continue
            s = ((U - A[0])*(C[1] - A[1]) - (V - A[1])*(C[0] - A[0]))/q; t = ((B[0] - A[0])*(V - A[1]) - (B[1] - A[1])*(U - A[0]))/q; m = (s >= 0) & (t >= 0) & (s + t <= 1); z = Z[i, 0] + s*(Z[i, 1] - Z[i, 0]) + t*(Z[i, 2] - Z[i, 0]); zz = zb[v0:v1, u0:u1]; k = m[:zz.shape[0], :zz.shape[1]] & (z[:zz.shape[0], :zz.shape[1]] < zz); zz[k] = z[:zz.shape[0], :zz.shape[1]][k]; ib[v0:v1, u0:u1][k] = i
        q = ib[ib >= 0]; q = q[(nm[q] @ d) > 0]; c += np.bincount(q, minlength=len(P))      # d va de l'oeil vers la piece : normale dans le meme sens = vu de dos
    return c
MAT = {'door_R': 'cherrier_rally2_lining_white', 'tailgate_a': 'cherrier_rally2_lining_white'}; NOIR = 'cherrier_rally2_lining_black'; NOM = 'cherrier_rally2_lining_'; RETRAIT = .0015      # le dos est pose 1,5 mm derriere la peinture
PIECES = ('cherrier_rally2_door_RL', 'cherrier_rally2_door_RR', 'vivace_tailgate_a', 'cherrier_rally2_fender_flare_', 'cherrier_rally2_fender_F', 'cherrier_rally2_bumper_', 'cherrier_rally2_sill_')
def calcul(V, sortie, part=.965):                                                         # garde les triangles qui font 96,5 % de la surface vue de dos : les lisieres invisibles ne valent pas leurs triangles
    import voir_jeu as G, contextlib, io, json; M = {}; T = 0
    with contextlib.redirect_stdout(io.StringIO()): L = G.scene(V, V + '/rally2_gravel.pc')
    for n in dict.fromkeys(l[0] for l in L if l[1] == 'vivace' and l[0].startswith(PIECES)):
        q = [l for l in L if l[0] == n or 'door_card' in l[0] and l[0][-2:] == n[-2:] and 'door' in n]; P = np.concatenate([l[2] for l in q]); m = np.concatenate([np.full(len(l[2]), l[0] == n and l[1] == 'vivace') for l in q]); N = np.concatenate([l[3] for l in q]); c = visibles(P)*m; o = np.argsort(-c); s = np.cumsum(c[o]); k = o[:np.searchsorted(s, part*s[-1]) + 1]; k = k[c[k] >= 3]
        A = N[k]/np.maximum(np.linalg.norm(N[k], axis=2, keepdims=True), 1e-9); M[n] = (P[k] - RETRAIT*A)[:, ::-1], -A[:, ::-1]; T += len(k); print('%-36s %4d triangles de dos sur %d vus' % (n, len(k), (c >= 3).sum()), flush=True)
    np.savez(sortie, **{'%s|%s' % (n, x): v for n, (a, b) in M.items() for x, v in (('P', a), ('N', b))}); print('total', T)
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import json, glob, jb, ext_export as X; from physique_lots import ecrire; I = os.path.dirname(os.path.abspath(__file__)); Z = np.load(I + '/../3D/dos.npz'); D = {}
    for n in dict.fromkeys(k.split('|')[0] for k in Z.files):
        P, N = Z[n + '|P'], Z[n + '|N']; u = np.full((len(P), 3, 2), .5); D[NOM + re.sub('cherrier_rally2_|vivace_', '', n)] = {next((v for k, v in MAT.items() if k in n), NOIR): [P, N, u, u]}
    X.dae(D, V + '/cherrier_rally2_linings.dae')
    st = lambda c, r: {'activeLayers': 1, 'version': 1.5, 'class': 'Material', 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'translucentBlendOp': 'None', 'dynamicCubemap': True, 'Stages': [{'baseColorFactor': c, 'metallicFactor': 0, 'roughnessFactor': r}, {}, {}, {}]}
    J = {k: {'name': k, 'mapTo': k, **st(*v)} for k, v in (('cherrier_rally2_lining_white', ([.80, .80, .79, 1], .45)), (NOIR, ([.018, .018, .02, 1], .55)))}; json.dump(J, open(V + '/cherrier_rally2_linings.materials.json', 'w', encoding='utf8', newline='\n'), indent=1)
    f = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        R = jb.parse(open(q, encoding='utf8').read()); t = False
        for p in R.values():
            F = p.get('flexbodies') if isinstance(p, dict) else None
            if not F: continue
            G_ = [r for r in F if not (isinstance(r, list) and str(r[0]).startswith(NOM))]; o = []
            for r in G_:
                o.append(r); n = NOM + re.sub('cherrier_rally2_|vivace_', '', str(r[0])) if isinstance(r, list) else ''
                if n in D: o.append([n] + r[1:]); f += 1
            if o != F: p['flexbodies'] = o; t = True
        if t: ecrire(q, R)
    print('dos poses : %d maillages, %d montages, %d triangles' % (len(D), f, sum(len(next(iter(m.values()))[0]) for m in D.values())))
if __name__ == '__main__':
    I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I)
    if sys.argv[1] == 'calcul': calcul(sys.argv[2], I + '/../3D/dos.npz')
    else: poser(sys.argv[2])
