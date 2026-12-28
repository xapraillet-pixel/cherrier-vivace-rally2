# Echangeur et toute la voiture dans des petits chocs de face : combien les pattes de l'echangeur restent deformees, et combien d'evenements le jeu compterait.   python Outils/physique_essai.py <vivace avant> <vivace apres>
import sys, os, inspect, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, arceau_choc as A
src = inspect.getsource(A.choc).replace("'mur': 80}[cas.split(':')[0]]", "'mur': VM}[cas.split(':')[0]]").replace("c = al & (np.abs(L0/r0 - 1) > .002)", "global PL; PL = np.abs(L0/r0 - 1); c = al & (PL > .002)"); exec(src, A.__dict__); R = I + '/../'
def charge(V):
    P = jb.load_parts([R + 'Voiture du jeu/vehicles', R + 'Voiture du jeu/common_jbeam', V]); pc = jb.parse(open(V + '/rally2_gravel.pc', encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, _ = jb.build(P, O, pc.get('vars')); T = [q[:3] for p in O for q in (P[p].get('triangles') or [])[1:] if isinstance(q, list) and len(q) > 2 and all(isinstance(z, str) and z in nd for z in q[:3])]; return P, (nd, bm, T, O)
for V in sys.argv[1:]:
    P, car = charge(V); nd, bm = car[:2]; print(V.split('/')[1])
    for v in (25, 30, 35, 45, 60, 80):
        A.VM = v; D = A.choc(car, 'mur', T=.20)
        i = -1; N = D['N']; ok = [b for b in bm if b[0] in N and b[1] in N and np.linalg.norm(np.subtract(nd[b[0]]['pos'], nd[b[1]]['pos'])) >= 1e-4]; assert len(ok) == len(A.PL); r = {}
        for b, pl, al in zip(ok, A.PL, D['al']):
            g = b[2].get('deformGroup'); g = g if isinstance(g, str) else ''
            if g in ('mainEngine_turbo', 'mainEngine_intercooler', 'mainEngine_intercoolerPiping'): t = max(float(b[2].get('deformationTriggerRatio') or 1), .0001); e = r.setdefault(g[11:], [0, 0, 0, 0.]); e[0] += 1; e[1] += pl > t; e[2] += not al; e[3] = max(e[3], 100*pl)
        print('   mur %2d km/h : ' % v, ' ; '.join('%s : %d poutres au-dessus du seuil sur %d, %d cassees, pli maxi %.1f %%' % (k, e[1], e[0], e[2], e[3]) for k, e in r.items()))
