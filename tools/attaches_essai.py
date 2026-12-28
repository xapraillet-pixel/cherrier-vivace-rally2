# Rampe, aileron, pare-chocs : partent-ils au choc, tiennent-ils en roulant ? Hors jeu.   python Outils/attaches_essai.py <vivace avant> <vivace apres>
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import choc_compare as K, jb
Z = {'rampe': 'rallylights', 'aileron': 'spoiler', 'pare-chocs av': 'frontbumper', 'pare-chocs ar': 'rearbumper'}; bg = lambda b: str(b[2].get('breakGroup')); n = jb.num
def secousse(car, piece, g, d, T=.12, dt=2e-5, vent=0):                                   # points de la piece libres, le reste de la voiture fixe ; coup de g pendant 30 ms, puis on laisse retomber
    nd, bm = car[:2]; B = [b for b in bm if (piece in str(nd[b[0]]['part'])) + (piece in str(nd[b[1]]['part'])) and 'SUPPORT' not in str(b[2].get('beamType'))]; N = sorted({x for b in B for x in b[:2]}); ix = {a: i for i, a in enumerate(N)}; X = np.array([nd[a]['pos'] for a in N], float); X0 = X.copy(); m = np.array([nd[a]['w'] for a in N]); li = np.array([piece in str(nd[a]['part']) for a in N])
    A, C = (np.array([ix[b[i]] for b in B]) for i in (0, 1)); k, c, p, s = (np.array([n(b[2].get(q), e) for b in B]) for q, e in (('beamSpring', 4e6), ('beamDamp', 50), ('beamDeform', 1e30), ('beamStrength', 1e30))); L0 = np.linalg.norm(X[A] - X[C], axis=1); r0 = L0.copy(); V = 0*X; al = np.ones(len(B), bool); pic = 0
    for t in range(int(T/dt)):
        e = X[C] - X[A]; L = np.linalg.norm(e, axis=1); u = e/L[:, None]; f = k*(L - L0); y = abs(f) > p; al &= abs(f) < s; pic = max(pic, (abs(f)/s)[al].max()); L0 = np.where(y, L - np.sign(f)*p/k, L0); f = (np.where(y, np.sign(f)*p, f) + c*((V[C] - V[A])*u).sum(1))*al; G = np.zeros_like(X); np.add.at(G, A, f[:, None]*u); np.add.at(G, C, -f[:, None]*u); a = G/m[:, None] + np.array(d)*9.81*g*np.sin(np.pi*min(1, t*dt/.03)); a[:, 2] -= vent/m[li].sum(); V = (V + a*dt)*li[:, None]; X += V*dt
    return int((~al).sum()), 1000*np.linalg.norm(X - X0, axis=1).max(), 100*(abs(L0/r0 - 1) > .002).mean()
if __name__ == '__main__':
    C = {}
    for q, v in zip(('avant', 'apres'), sys.argv[1:3]): d = K.deux(v); C['jeu'] = d['jeu']; C[q] = d['nous']
    for c in ('petit25', 'face40', 'face50', 'angle50', 'arriere30', 'arriere50', 'arangle50', 'tonneau'):
        for q, v in C.items():
            D = K.A.choc(v, c, T=.25) if c == 'tonneau' else K.lancer(v, c); r = {z: [a for b, a in zip(v[1], D['al']) if bg(b).startswith(g)] for z, g in Z.items()}; print(c.ljust(10), q.ljust(6), ' '.join('%s %d/%d' % (z, sum(not a for a in x), len(x)) for z, x in r.items()), '| froissement', ' '.join('%s %.0f' % (z, K.mesure(v, D, z)['froisse']) for z in ('pare-chocs av', 'pare-chocs ar', 'capot')), flush=True)
    for z, p, w in (('rampe', 'rallylights', 0), ('aileron', 'spoiler_works', 800)):
        for g in (5, 10, 20): print(z, '%2d g' % g, {o: 'cassees %d, reste %.1f mm, plies %.0f %%' % secousse(C['apres'], p, g, d, vent=w) for o, d in (('haut', (0, 0, 1)), ('bas', (0, 0, -1)), ('cote', (1, 0, 0)), ('avant', (0, -1, 0)), ('arriere', (0, 1, 0)))}, flush=True)
