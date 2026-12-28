# Porte arriere fermee poussee vers l'interieur (1 000 N), caisse bloquee : enfoncement compare a la porte du jeu.   python Outils/ext_porte.py
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import controle as C, jb, ext_jbeam_controle as K
def essai(f, part, pts, F=1000.):
    O, nd, bm = K.monte(f); lib = [n for n, x in nd.items() if part in str(x['p'].get('group')) or x['part'] == part]; lib = [n for n in lib if n != 'd28ll']; ix = {n: i for i, n in enumerate(lib)}; B = []   # d28ll : serrure, tenue par la caisse
    for a, b, c, p in bm:
        if (a in ix or b in ix) and a in nd and b in nd and 'BOUNDED' not in str(c.get('beamType')): B.append((a, b, jb.num(c.get('beamSpring'), 0) or 0, 'SUPPORT' in str(c.get('beamType')), jb.num(c.get('beamPrecompression'), 1.) or 1.))
    for q in pts:
        act = np.ones(len(B), bool)
        for _ in range(40):
            M = np.eye(3*len(lib))*50.
            for k, (a, b, s, su, pr) in enumerate(B):
                if not act[k]: continue
                u = np.subtract(nd[b]['pos'], nd[a]['pos']); u /= np.linalg.norm(u); Q = s*np.outer(u, u)
                for x, y, sg in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
                    if x in ix and y in ix: M[3*ix[x]:3*ix[x]+3, 3*ix[y]:3*ix[y]+3] += sg*Q
            f_ = np.zeros(3*len(lib)); f_[3*ix[q]] = -F; d = np.linalg.solve(M, f_); D = lambda n: d[3*ix[n]:3*ix[n]+3] if n in ix else np.zeros(3); new = act.copy()
            for k, (a, b, s, su, pr) in enumerate(B):
                if su: u = np.subtract(nd[b]['pos'], nd[a]['pos']); L = np.linalg.norm(u); e = (D(b) - D(a)) @ u/L; new[k] = e < 1e-6 and pr > .99 or e < -(1 - pr)*L
            if (new == act).all(): break
            act = new
        print('   %-5s enfoncement %.1f mm' % (q, -1000*d[3*ix[q]]), end=' ')
    print()
if __name__ == '__main__':
    K.copie()
    for t, f, p in (('jeu', os.path.join(C.OFF, 'gravel_SQ.pc'), 'vivace_door_RL'), ('actuel', K.SRC + '/rally2_gravel.pc', 'vivace_door_RL'), ('nous', K.T + '/rally2_gravel.pc', 'vivace_door_RL')): print(t); essai(f, p, ('d16l', 'd18l', 'd19l', 'd21l', 'd22l'))
