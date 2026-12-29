# Pieces visibles d'un seul cote (le pilote d'essai, 29/12/2026) : mesure les bords libres de chaque piece et met « doubleSided » sur nos matieres de tole mince. Aucun triangle de plus.
#   python Outils/deux_faces.py mesure|pose <vivace assemble>      jamais sur Mod/
import os, sys, json, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I)
JAMAIS = ('screen', 'glass', 'lamp_led', 'skin', 'sunstrip', 'invis', 'cage', 'tire', 'wheel', 'brakes', 'turbine', 'header')          # vitres, ecrans, et pieces fermees (tubes, jantes, freins) : un seul cote suffit
def ouverte(P):                                                                           # part de la surface portee par des morceaux non fermes
    _, w = np.unique(P.reshape(-1, 3).round(4), axis=0, return_inverse=True); w = w.ravel().reshape(-1, 3); p = np.arange(w.max() + 1)
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b, c in w: p[r(a)] = r(b); p[r(b)] = r(c)
    k = np.array([r(i) for i in w[:, 0]]); E = np.sort(np.concatenate([w[:, [0, 1]], w[:, [1, 2]], w[:, [2, 0]]]), 1); _, i, n = np.unique(E, axis=0, return_inverse=True, return_counts=True); lib = n[i.ravel()] == 1; ke = np.tile(k, 3); A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)/2; L = np.linalg.norm(P.reshape(-1, 3)[0] - P.reshape(-1, 3)[0]); s = 0
    for m in np.unique(k):
        if lib[ke == m].mean() > .03: s += A[k == m].sum()
    return s, A.sum()
def lit(V):
    import voir_jeu as G; M = {}
    for f in sorted(glob.glob(V + '/*.dae')):
        d = G.Dae(f)
        for n in d.n:
            for m, q in d.lit(n).items(): a, b = ouverte(q[0]); M.setdefault(m, []).append((n, a, b))
    return M
def mesure(V):
    for m, l in sorted(lit(V).items()): print('%-34s ouvert %.2f m2 sur %.2f   %s' % (m, sum(x[1] for x in l), sum(x[2] for x in l), ', '.join('%s %.2f' % (n.replace('cherrier_rally2_', ''), a) for n, a, b in sorted(l, key=lambda x: -x[1])[:7] if a > .01)))
def pose(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    M = {m for m, l in lit(V).items() if m.startswith('cherrier_rally2') and sum(x[1] for x in l) > .004 and not any(k in m for k in JAMAIS)}; fait = []
    for f in glob.glob(V + '/*.materials.json'):
        J = json.load(open(f, encoding='utf8')); n = [k for k in J if (J[k].get('mapTo') in M or k in M) and not J[k].get('doubleSided')]
        for k in n: J[k]['doubleSided'] = True
        if n: json.dump(J, open(f, 'w', encoding='utf8', newline='\n'), indent=1); fait += n
    print('deux faces :', ', '.join(sorted(fait))); print('sans definition a nous :', sorted(M - set(fait)))
if __name__ == '__main__': globals()[sys.argv[1]](sys.argv[2])
