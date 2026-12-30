# Tranche des portes arriere : la porte recoupee autour de la roue (ext_pieces, EL.COUPE) etait restee creuse, on voyait au travers porte ouverte (le pilote d'essai, 29/12/2026 au soir). Ce n'etait pas un envers manquant.
# Paroi entre la tole interieure et l'elargisseur, 19 mm en retrait du bord exterieur comme la tole interieure : la porte tourne sans toucher. Budget : 150 triangles par porte. Pose apres essai7_lots, jamais sur Mod/.
#   python Outils/porte_tranche.py <vivace assemble>
import os, sys, re, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); NOM = 'cherrier_rally2_door_jamb_'; BLANC, NOIR = 'cherrier_rally2_lining_white', 'cherrier_rally2_lining_black'; RECUL = .019; BUDGET = 150
def traverse(T, y, z):                                                                    # x des toles rencontrees par une ligne en travers de la voiture
    A, B, E = T[:, 0, 1:], T[:, 1, 1:], T[:, 2, 1:]; d = (B[:, 0] - A[:, 0])*(E[:, 1] - A[:, 1]) - (B[:, 1] - A[:, 1])*(E[:, 0] - A[:, 0]); d = np.where(abs(d) < 1e-12, np.nan, d)
    s = ((y - A[:, 0])*(E[:, 1] - A[:, 1]) - (z - A[:, 1])*(E[:, 0] - A[:, 0]))/d; t = ((B[:, 0] - A[:, 0])*(z - A[:, 1]) - (B[:, 1] - A[:, 1])*(y - A[:, 0]))/d; m = (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
    return np.sort(abs(T[m, 0, 0] + s[m]*(T[m, 1, 0] - T[m, 0, 0]) + t[m]*(T[m, 2, 0] - T[m, 0, 0])))
def paroi(T, coupe):                                                                      # T : triangles de la porte ; rend {matiere: [P, N, U, U]}
    sg = np.sign(T[..., 0].mean()); C = coupe - [RECUL, 0]; C = np.r_[C[:9], [(1.262, C[8, 1])]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S = np.unique(np.r_[L, np.arange(0, L[-1], .025)].round(4)); S = S[np.r_[True, np.diff(S) > .006]]
    pt = lambda s: np.array([np.interp(s, L, C[:, k]) for k in (0, 1)]); tg = lambda s: (lambda v: v/np.linalg.norm(v))(pt(min(s + .012, L[-1])) - pt(max(s - .012, 0))); R = []
    for s in S:
        p, t = pt(s), tg(s); n = np.array((-t[1], t[0])); x = traverse(T, *(p + n*.0012))        # n : vers l'interieur de la porte
        if len(x) < 2: continue
        peau = x[(x > .862) & (x < .902)]; peau = peau.max() if len(peau) else x.max(); R.append((p, n, x.min(), max(peau - .0015, x.min()), max(x.max() - .0008, peau - .0015)))
    G = {BLANC: [], NOIR: []}
    for (p, n, *a), (q, m, *b) in zip(R[:-1], R[1:]):
        for k, mat in ((0, BLANC), (1, NOIR)):
            Q = [(a[k], p, n), (b[k], q, m), (b[k + 1], q, m), (a[k + 1], p, n)]
            for i in ((0, 1, 2), (0, 2, 3)):
                P = np.array([(sg*Q[j][0], *Q[j][1]) for j in i]); N = np.array([(0, *-Q[j][2]) for j in i])
                if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 4e-6: continue
                if np.cross(P[1] - P[0], P[2] - P[0]) @ N.sum(0) < 0: P, N = P[::-1], N[::-1]
                G[mat].append((P, N))
    return {m: [np.array([g[0] for g in l]), np.array([g[1] for g in l]), np.full((len(l), 3, 2), .5), np.full((len(l), 3, 2), .5)] for m, l in G.items() if l}, R
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import voir_jeu as G, ext_export as X, ext_elargisseur as EL, jb; from physique_lots import ecrire
    d = G.Dae(V + '/cherrier_rally2_panels.dae'); D = {}
    for c in ('RL', 'RR'):
        q = d.lit('cherrier_rally2_door_' + c); g, R = paroi(np.concatenate([v[0] for v in q.values()]), EL.COUPE); n = sum(len(v[0]) for v in g.values()); assert n <= BUDGET, n; D[NOM + c] = g
        print('tranche %s : %d triangles, paroi de %.0f a %.0f mm de large' % (c, n, 1000*min(r[4] - r[2] for r in R), 1000*max(r[4] - r[2] for r in R)))
    X.dae(D, V + '/cherrier_rally2_door_jambs.dae'); f = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        J = jb.parse(open(q, encoding='utf8').read()); t = False
        for p in J.values():
            F = p.get('flexbodies') if isinstance(p, dict) else None
            if not F: continue
            F[:] = [r for r in F if not (isinstance(r, list) and str(r[0]).startswith(NOM))]
            for i, r in reversed(list(enumerate(F))):
                m = re.match(r'cherrier_rally2_door_(R[LR])$', str(r[0])) if isinstance(r, list) else None
                if m: F.insert(i + 1, [NOM + m[1]] + r[1:]); f += 1; t = True
        if t: ecrire(q, J)
    print('montages :', f); assert f >= 2
if __name__ == '__main__': poser(sys.argv[1])
