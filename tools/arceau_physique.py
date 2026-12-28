# Voiture entiere avec l'arceau neuf : masse, nombre de points et de poutres, stabilite, rigidite (torsion, ecrasement du toit, poussee sur la porte).   python Outils/arceau_physique.py
import os, sys, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import controle as c, jb
def monte(pc): O = jb.assemble(c.P, pc['parts'], 'vivace'); jb.inconnus.clear(); nd, bm, v = jb.build(c.P, O, pc.get('vars')); return nd, bm
def raideur(nd, bm, charge, tenu):                                                         # statique lineaire : force -> deplacement moyen dans le sens de la force
    nm = list(nd); ix = {n: i for i, n in enumerate(nm)}; N = len(nm); K = np.zeros((3*N, 3*N))
    for a, b, q, p in bm:
        if a not in ix or b not in ix or 'SUPPORT' in str(q.get('beamType', '')): continue
        i, j = ix[a], ix[b]; u = np.subtract(nd[a]['pos'], nd[b]['pos']); L = np.linalg.norm(u)
        if L < 1e-6: continue
        k = max(jb.num(q.get('beamSpring'), 4.3e6), 0); u = k*np.outer(u, u)/L**2; s, t = slice(3*i, 3*i+3), slice(3*j, 3*j+3); K[s, s] += u; K[t, t] += u; K[s, t] -= u; K[t, s] -= u
    K += np.eye(3*N)*50.; f = np.zeros(3*N)
    for n, v in charge.items(): f[3*ix[n]:3*ix[n]+3] += v
    for n in tenu: k = 3*ix[n]; K[range(k, k+3), range(k, k+3)] += 1e9
    d = np.linalg.solve(K, f).reshape(-1, 3); return np.mean([d[ix[n]] @ np.asarray(v, float)/np.linalg.norm(v) for n, v in charge.items()])*1000
if __name__ == '__main__':
    pc = jb.parse(open(os.path.join(c.M, 'rally2_gravel.pc'), encoding='utf8').read())
    for t, p in (('arceau du jeu', 'vivace_rollcage'), ('arceau neuf', 'vivace_rollcage_works_rally2')):
        pc['parts']['vivace_seats_R'] = p; nd, bm = monte(pc); W = sum(x['w'] for x in nd.values()); g = [sum(x['pos'][k]*x['w'] for x in nd.values())/W for k in (1, 2)]; w, f, n, mq = c.stab(nd, bm); r = lambda ch, te: raideur(nd, bm, ch, te)
        print('%-14s %d points %d poutres, %.1f kg, CG y %.3f z %.3f, stabilite %.2f sur %s, orphelines %s' % (t, len(nd), len(bm), W, *g, w, n, sorted(mq)[:4]), flush=True)
        print('    pour 10 kN : torsion %.2f mm, toit a l\'avant gauche %.2f mm, porte gauche vers l\'interieur %.2f mm' % (r({'f14ll': (0, 0, 5000), 'f14rr': (0, 0, -5000)}, ['r3ll', 'r3rr', 'r1ll', 'r1rr']), r({'rf1l': (0, 0, -10000)}, ['f3ll', 'f3rr', 'f1ll', 'f1rr', 'f4ll', 'f4rr']), r({'f7ll': (-5000, 0, 0), 'f8ll': (-5000, 0, 0)}, ['f3rr', 'f2rr', 'f4rr', 'f1rr'])), flush=True)
