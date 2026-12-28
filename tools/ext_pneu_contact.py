# Le pneu (repos, comprime, braque) contre les triangles de collision des panneaux : le notre, l'actuel et le jeu.   python Outils/ext_pneu_contact.py
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import controle as C, jb, ext_jbeam_controle as K, ext_passage_marge as M
if __name__ == '__main__':
    K.copie(); B = np.array([(i/12, j/12, 1 - (i + j)/12) for i in range(13) for j in range(13 - i)])
    for pneu, cache in (('gravel', ''), ('asphalt', '_asphalte')):
        D = np.load('D:/rallye2_ext/poses_pneu%s.npz' % cache); F = {'jeu': os.path.join(C.OFF, 'gravel_SQ.pc'), 'actuel': K.SRC + '/rally2_%s.pc' % pneu, 'nous': K.T + '/rally2_%s.pc' % pneu}
        for nom, f in F.items():
            O, nd, _ = K.monte(f); L = {}
            for p, r in K.tris(O, nd):
                if p == 'vivace_body' or 'mudflap' in p or 'suspension' in p or 'wheel' in p or 'tire' in p or 'brake' in p: continue
                X = np.array([nd[k]['pos'] for k in r], float)
                if X[:, 0].max() < .45: continue
                q = B @ X
                for b in ('avant', 'arriere'):
                    for n, c, u in zip(D[b + '_n'], D[b + '_C'], D[b + '_u']): z = M.dedans(q, c, u, D[b + '_prof']).min()*1000; k = (b, str(n)); L.setdefault(k, []).append((round(z), p, '-'.join(r)))
            L = {k: ' | '.join('%d %s %s' % x for x in sorted({(q[1], q[2]): q for q in sorted(v)[::-1]}.values())[:4] if x[0] < 25) for k, v in L.items()}
            print(pneu, nom); [print('   %-8s %-18s %s' % (*k, v)) for k, v in L.items() if v]
