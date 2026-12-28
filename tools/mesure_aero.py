# Appui et trainee des triangles, pour comparer nos voitures entre elles.   python Outils/mesure_aero.py [km/h]
# FORMULE SUPPOSEE (celle du jeu n'est pas publique) : plaque mince, portance q.A.C.sin(2a) jusqu'au decrochage, trainee q.A.C.sin2(a). Bonne pour comparer, pas pour annoncer un chiffre.
import sys, os, math, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import controle as C, jb
def mesure(pcf, kmh=150):
    pc = jb.parse(open(pcf, encoding='utf8').read()); O = jb.assemble(C.P, pc['parts'], 'vivace'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); q = .5*1.2*(kmh/3.6)**2; T = {}
    for p in O:
        c = {}
        for r in C.P[p].get('triangles', [])[1:]:
            if isinstance(r, dict): c.update({k: jb.resolve(x, v) for k, x in r.items()}); continue
            if not isinstance(r, list) or not all(n in nd for n in r[:3]): continue
            o = dict(c); [o.update(x) for x in r[3:] if isinstance(x, dict)]; X = [np.array(nd[n]['pos']) for n in r[:3]]; n = np.cross(X[1] - X[0], X[2] - X[0])/2; A = np.linalg.norm(n)
            if A < 1e-7: continue
            n /= A; dc = jb.num(o.get('dragCoef'), 100); lc = jb.num(o.get('liftCoef'), dc); a = math.asin(min(abs(n[1]), 1)); st = jb.num(o.get('stallAngle'), .58); k = 1 if a < st else max(0, 1 - (a - st)/.3)
            u = np.array([n[0], 0, n[2]]); u /= np.linalg.norm(u) + 1e-9; z = u[2]*q*A*lc/100*math.sin(2*a)*k*(-1 if n[1] < 0 else 1); y = sum(X)[1]/3; t = T.setdefault(p, np.zeros(3)); t += [z, z*(1.338 - y)/2.68, q*A*dc/100*math.sin(a)**2]
    return T, q
if __name__ == '__main__':
    k = float(sys.argv[1]) if len(sys.argv) > 1 else 150
    for f in (C.OFF + '/gravel_SQ.pc', C.M + '/rally2_gravel.pc', C.OFF + '/asphalt_SQ.pc', C.M + '/rally2_asphalt.pc'):
        T, q = mesure(f, k); s = sum(T.values()); print('%-20s %g km/h : appui %5.0f N (avant %5.0f, arriere %5.0f)  Cz.S %.2f | trainee %5.0f N  Cx.S %.2f' % (os.path.basename(f), k, -s[0], -s[1], s[1] - s[0], -s[0]/q, s[2], s[2]/q))
        if 'rally2_gravel' in f:
            for p, t in sorted(T.items(), key=lambda x: -abs(x[1][0]) - x[1][2])[:9]: print('      %-38s appui %5.0f N, trainee %4.0f N' % (p, -t[0], t[2]))
