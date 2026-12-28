# Essai des panneaux exterieurs sur une COPIE du mod : montage, masses, stabilite, points trop pres d'un panneau, poutres courtes, sens des triangles, bouts de modele loin de tout point.
#   python Outils/ext_jbeam_controle.py
import os, sys, json, shutil, re, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..'); SRC = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); T = 'D:/rallye2_ext/essai_mod'; import controle as C, jb, ext_jbeam as X
def copie():
    shutil.rmtree(T, ignore_errors=True); os.makedirs(T); [shutil.copy(os.path.join(SRC, f), T) for f in os.listdir(SRC) if f.endswith(('.jbeam', '.pc'))]; shutil.copy(X.SORTIE + '/vivace_rally2_panels.jbeam', T); [shutil.copy(os.path.join(X.R, '3D', d, f), T) for d in ('montage_calandre', 'montage_calandre_haut') for f in os.listdir(os.path.join(X.R, '3D', d)) if f.endswith('.jbeam')]
    for n in ('rally2_gravel.pc', 'rally2_asphalt.pc'): d = json.load(open(T + '/' + n, encoding='utf8')); d['parts'].update(json.load(open(X.SORTIE + '/configuration.json'))); json.dump(d, open(T + '/' + n, 'w', encoding='utf8'), indent=1)
    C.P.update(jb.load_parts([T]))
def monte(f): pc = jb.parse(open(f, encoding='utf8').read()); O = jb.assemble(C.P, pc['parts'], 'vivace'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); return O, nd, bm
def tris(O, nd):
    o = []
    for p in O:
        for q in (C.P[p].get('triangles') or [])[1:]:
            if isinstance(q, list) and len(q) > 2 and all(isinstance(z, str) and z in nd for z in q[:3]) and not (len(q) > 3 and isinstance(q[3], dict) and q[3].get('triangleType') == 'NONCOLLIDABLE'): o.append((p, q[:3]))
    return o
def dist(p, a, b, c):                                                                     # distance d'un point a des triangles, seulement si le pied tombe dedans
    n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); n = n/np.maximum(l, 1e-12)[:, None]; d = ((p - a)*n).sum(1); q = p - d[:, None]*n; f = lambda u, v: (np.cross(v - u, q - u)*n).sum(1); ok = (f(a, b) >= 0) & (f(b, c) >= 0) & (f(c, a) >= 0) & (l > 1e-8); return np.where(ok, np.abs(d), 9)
EXT = re.compile('bumper|fender|sideskirt|door_|mirror|roofscoop|hood|quarterp|tailgate_|glass')
def contacts(O, nd, seuil=.024):
    L = tris(O, nd); A, B, D = (np.array([nd[q[i]]['pos'] for _, q in L]) for i in range(3)); o = []
    for n, x in nd.items():
        if x['p'].get('selfCollision') is not True or x['p'].get('collision') is False: continue
        d = dist(np.array(x['pos']), A, B, D)
        for i in np.where(d < seuil)[0]:
            if L[i][0] != x['part'] and n not in L[i][1] and (EXT.search(L[i][0]) or EXT.search(x['part'])): o.append((round(d[i]*1000), n, x['part'], L[i][0], L[i][1]))
    return sorted(o)
def masses(O, nd):
    m = {}
    for p in O:
        if EXT.search(p) and 'plate' not in p: m[p] = round(sum(x['w'] for x in nd.values() if x['part'] == p), 1)
    return m
def doublons(O):                                                                          # meme nom de point donne a deux endroits par deux pieces (l'aileron avait pris les axes de roues arriere)
    q = {}; [q.setdefault(r[0], []).append((p, r[1:4])) for p in O for r in C.P[p].get('nodes', [])[1:] if isinstance(r, list)]
    axes = {str(r[i]) for p in O for r in C.P[p].get('pressureWheels', [])[1:] if isinstance(r, list) for i in (3, 4) if len(r) > 4}; v = lambda x: tuple(map(str, x)); return {n: [p for p, _ in L] for n, L in q.items() if len({v(x) for _, x in L}) > 1 and any('rally2' in p for p, _ in L) and (n in axes or not all(p.startswith(('vivace_body', 'vivace_stiff', 'vivace_quarterp')) for p, _ in L))}
def absents(O, nd):
    o = []
    for p in O:
        opt = False
        for r in C.P[p].get('beams', [])[1:]:
            if isinstance(r, dict): opt = r.get('optional', opt)
            elif not (opt or (isinstance(r[-1], dict) and r[-1].get('optional'))) and any(isinstance(z, str) and z not in nd for z in r[:2]): o.append((p, *r[:2]))
    return o
if __name__ == '__main__':
    copie()
    for t, f in (('JEU gravel_SQ', os.path.join(C.OFF, 'gravel_SQ.pc')), ('MOD actuel', SRC + '/rally2_gravel.pc'), ('NOUS terre', T + '/rally2_gravel.pc'), ('NOUS asphalte', T + '/rally2_asphalt.pc')):
        O = C.voiture(f); O, nd, bm = monte(f); c = contacts(O, nd); L = np.array([np.linalg.norm(np.subtract(nd[a]['pos'], nd[b]['pos'])) for a, b, *_ in bm if a in nd and b in nd]); m = masses(O, nd)
        print('   %s : %d noeuds, %d poutres, panneaux %.1f kg, %d points a moins de 24 mm d\'un panneau, poutres < 25 mm : %d, liens absents %s' % (t, len(nd), len(bm), sum(m.values()), len(c), (L < .025).sum(), absents(O, nd)[:6])); print('    noms de points en double :', doublons(O) or 'aucun')
        if 'terre' in t or 'actuel' in t: print('   ', m); [print('     ', q) for q in c if 'works' in q[2] + q[3]]
        if 'terre' in t:
            G = {}; [G.setdefault(g, []).append((k, x['pos'])) for k, x in nd.items() for g in (x['p'].get('group') if isinstance(x['p'].get('group'), list) else [x['p'].get('group')]) if g]
            for p in O:
                for q in C.P[p].get('flexbodies', [])[1:]:
                    if isinstance(q, list) and q[0] in X.MESH: V = X.tris(q[0]).reshape(-1, 3); K = np.array([y for g in q[1] for _, y in G.get(g, [])]); e = np.linalg.norm(V[:, None] - K[None], axis=2).min(1) if len(K) else [9]; i = int(np.argmax(e)); print('     %-34s %3d points, sommet le plus loin %.0f mm a %s' % (q[0], len(K), 1000*np.max(e), V[i].round(2)))
