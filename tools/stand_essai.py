# La voiture entiere posee sur ses chandelles, hors jeu : enfoncement, hauteur des roues, efforts, stabilite, puis poussees et choc.   python Outils/stand_essai.py
import sys, os, numpy as np; I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import arceau_choc as Q, controle as C, stand_jeu as S, copy
def monte(V, P):                                                                         # ajoute la piece a la voiture deja assemblee
    nd, bm = dict(V[0]), list(V[1]); q = P[S.PRE + 's']; e = {}
    for x in q['nodes'][1:]:
        if isinstance(x, dict): e.update(x)
        else: nd[x[0]] = {'pos': tuple(x[1:4]), 'w': e['nodeWeight'], 'part': S.PRE + 's', 'p': dict(e)}
    e = {}
    for x in q['beams'][1:]:
        if isinstance(x, dict): e.update(x)
        else: assert x[0] in nd and x[1] in nd, x; bm.append((x[0], x[1], {a: b for a, b in e.items() if b != ''}, S.PRE + 's'))
    return nd, bm, V[2], V[3]
def essai(V, T=2.5, pousse=None, gz=True):
    J = []; mx = {}
    def suivi(t, N, X, W, F, fs, B, z0):
        for i in ST: 
            f = abs(fs[i]); mx[i] = max(mx.get(i, 0), f)
        if pousse and pousse[0] < t < pousse[1]: W[:, :] += np.array(pousse[2])*.0005
        if int(round(t/.0005)) % 100 == 0: J.append((t, X.copy(), z0, fs[ST].copy()))
    ST = [i for i, b in enumerate([b for b in V[1] if b[0] in V[0] and b[1] in V[0] and np.linalg.norm(np.array(V[0][b[0]]['pos']) - np.array(V[0][b[1]]['pos'])) >= 1e-4]) if b[3] == S.PRE + 's']
    r = Q.choc(V, 'pose', T=T, suivi=suivi); return r, J, mx
if __name__ == '__main__':
    V = monte(Q.cars()['nous'], S.piece()); print(len(V[0]), 'noeuds', len(V[1]), 'poutres ; stabilite', C.stab(V[0], V[1])[:3])
    r, J, mx = essai(V); N = r['N']; ix = {n: i for i, n in enumerate(N)}; X = r['brut']; z = lambda n: 1000*(X[ix[n], 2] - r['sol'])
    print('energie restante', r['E'], 'plie', r['plie'], 'casse', r['casse']); print('hauteur des moyeux (mm, pneu de 326 de rayon) :', {n: round(z(n)) for n in ('fw1l', 'fw1r', 'rw1l', 'rw1r')}); d0 = {n: V[0][n]['pos'][2] for n in ('f1ll', 'f1rr', 'f4ll', 'f4rr')}; print('caisse (mm au-dessus du sol) :', {n: round(z(n)) for n in d0}, 'montee', {n: round(z(n) - 1000*d0[n]) for n in d0})
    print('effort maxi dans une attache %.1f kN, a la fin %.1f kN' % (max(mx.values())/1000, np.abs(J[-1][3]).max()/1000)); t = [j[0] for j in J]; h = [1000*(j[1][ix['f1ll'], 2] - j[2]) for j in J]; print('bas de caisse avant gauche dans le temps :', [round(v) for v in h[::6]]); np.savez('D:/rallye2_sangles/pose.npz', N=np.array(N), X=X - [0, 0, r['sol']], X0=r['X0'])
    for nom, p in (('poussee laterale 0,3 g', (1., 1.4, (2.9, 0, 0))), ('poussee en long 0,3 g', (1., 1.4, (0, -2.9, 0))), ('choc lateral 15 km/h', (1., 1.05, (83., 0, 0)))): r, J, mx = essai(V, T=2.5, pousse=p); X = r['brut']; print('%-24s casse %d, attache maxi %.1f kN, caisse a %s mm' % (nom, r['casse'], max(mx.values())/1000, [round(1000*(X[ix[n], 2] - r['sol'])) for n in d0]))
