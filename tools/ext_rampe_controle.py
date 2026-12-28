# Rampe, capot n°2, conduits, phares d'angle, ecopes : montage sur une COPIE du mod, masses, stabilite, contacts physiques, traversees des modeles, regles FIA, triangles.   python Outils/ext_rampe_controle.py
import os, sys, json, shutil, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_jbeam_controle as Y, controle as C, jb, ext_rampe as W, ext_passage_marge as PM
from ext_pieces import rayon
R = I + '/../3D/'; Q = np.load(R + 'ext_rampe.npz'); E = W.E; g = lambda *p: np.concatenate([Q[k].astype(float) for k in Q.files if k.endswith('|p') and k.startswith(p)])
def physique():
    Y.copie(); T = Y.T; r = {}
    for t in ('panneaux', 'avec rampe'):
        if t != 'panneaux':
            shutil.copy(R + 'montage_rampe/vivace_rally2_lamps.jbeam', T); shutil.copy(R + 'montage_calandre_haut/vivace_rally2_grille_upper.jbeam', T)
            for n in ('rally2_gravel.pc', 'rally2_asphalt.pc'): d = json.load(open(T + '/' + n, encoding='utf8')); d['parts'].update(json.load(open(R + 'montage_rampe/configuration.json'))); json.dump(d, open(T + '/' + n, 'w', encoding='utf8'), indent=1)
            C.P.update(jb.load_parts([T]))
        f = T + '/rally2_asphalt.pc'; C.voiture(f); O, nd, bm = Y.monte(f); c = Y.contacts(O, nd); m = sum(x['w'] for x in nd.values()); av = sum(x['w']*(1.338 - x['pos'][1])/2.68 for x in nd.values())/m; r[t] = m
        print('   %s : %d noeuds, %d poutres, %.1f kg, %.1f %% sur l\'avant, %d contacts, liens absents %s, doublons %s' % (t, len(nd), len(bm), m, av*100, len(c), Y.absents(O, nd)[:4], Y.doublons(O) or 'aucun'))
        if t != 'panneaux':
            [print('     contact', q) for q in c if any(s in q[2] + q[3] for s in ('night', 'lights', 'ducts', 'corner'))]; print('   pieces montees :', [p for p in O if 'rally2' in p and any(s in p for s in ('night', 'light', 'duct', 'scoop'))]); print('   plus %.1f kg' % (m - r['panneaux']))
            k = {}; [k.__setitem__(n, k.get(n, 0) + jb.num(q.get('beamSpring'), 4.3e6)) for a, b, q, *_ in bm if 'SUPPORT' not in str(q.get('beamType', '')) for n in (a, b) if n in nd]; v = lambda f: sorted([(round(k[n]/x['w']/1e6, 2), n) for n, x in nd.items() if n in k and f(n)])[::-1][:3]; print('   raideur/masse (M/kg) : nos points', v(lambda n: n[:3] in ('flb', 'clt', 'clb', 'clr')), '| capot', v(lambda n: n[0] == 'h'), '| voiture', v(lambda n: True))
            G = {}; [G.setdefault(q, []).append(x['pos']) for k, x in nd.items() for q in (x['p'].get('group') if isinstance(x['p'].get('group'), list) else [x['p'].get('group')]) if q]
            for p in O:
                for q in C.P[p].get('flexbodies', [])[1:]:
                    if isinstance(q, list) and ('lamp' in q[0] or 'light_' in q[0] or 'scoop_' in q[0] or 'ducts' in q[0]) and 'cherrier' in q[0]: print('     %-44s %s : %d points' % (q[0], q[1], sum(len(G.get(z, [])) for z in q[1])))
def seme(T, pas=.004):
    o = []
    for t in T: n = max(1, int(np.ceil(max(np.linalg.norm(t - np.roll(t, 1, 0), axis=1))/pas))); b = np.array([(i/n, j/n, 1 - (i + j)/n) for i in range(n + 1) for j in range(n + 1 - i)]); o.append(b @ t)
    return np.concatenate(o)
def ecart(a, T, loin=.05):                                                                # plus petite distance entre deux modeles, points tous les 4 mm
    a = seme(a); T = T[(T.max(1) > a.min(0) - loin).all(1) & (T.min(1) < a.max(0) + loin).all(1)]
    if not len(T): return None
    b = seme(T, .006).astype(np.float32); b = b[((b > a.min(0) - loin) & (b < a.max(0) + loin)).all(1)]; a = np.unique((a/.003).round(), axis=0).astype(np.float32)*.003; b = np.unique((b/.003).round(), axis=0).astype(np.float32)*.003
    if not len(b): return None
    d = np.concatenate([((a[i:i+300, None] - b[None])**2).sum(-1).min(1) for i in range(0, len(a), 300)]); i = d.argmin(); return d[i]**.5*1000, a[i].round(3)
def modeles():
    S = np.load('D:/rallye2_livree/scene.npz'); gros = {}
    for k in S.files:
        if k.endswith('|p') and S[k].size: gros.setdefault(k.split('|')[1], []).append(S[k].reshape(-1, 3, 3).astype(float))
    gros = {k: np.concatenate(v) for k, v in gros.items() if not any(s in k for s in ('hood', 'bumper_F', 'tire', 'wheel', 'fender_F'))}; lat = lambda k: k.startswith(('bumper_F',))
    for nom, a in (('conduit', g('duct_L')), ('ecope avant', g('hubf_L')), ('ecope arriere', g('hubr_L')), ('phare angle', g('corner_L')), ('rampe', g('pod'))):
        r = sorted([(x[0], k, x[1].tolist()) for k, T in gros.items() for x in [ecart(a, T)] if x and x[0] < 12]); print('  %-14s a moins de 12 mm : %s' % (nom, [(round(d, 1), k, p) for d, k, p in r][:7] or 'rien'))
    for bout, nom, fixe in (('avant', 'conduit', True), ('avant', 'phare angle', True)):
        a = seme(g({'conduit': 'duct_L', 'phare angle': 'corner_L'}[nom]), .008)
        for f in ('poses_pneu', 'poses_pneu_asphalte'):
            D = np.load('D:/rallye2_ext/%s.npz' % f); z = [(PM.dedans(a, c, u, D[bout + '_prof']).min()*1000, str(n)) for n, c, u in zip(D[bout + '_n'], D[bout + '_C'], D[bout + '_u'])]; print('  %s / pneu %s : %.0f mm (%s)' % (nom, f[11:] or 'terre', *min(z)))
    for bout, nom in (('avant', 'hubf_L'), ('arriere', 'hubr_L')):                       # l'ecope tourne et monte avec le porte-moyeu : a l'arret suffit
        a = seme(g(nom), .006)
        for f in ('poses_pneu', 'poses_pneu_asphalte'): D = np.load('D:/rallye2_ext/%s.npz' % f); C0 = np.array([.8595, -1.342 if bout == 'avant' else 1.338, .32]); print('  ecope %s / pneu %s : %.0f mm' % (bout, f[11:] or 'terre', PM.dedans(a, C0, np.array([1., 0, 0]), D[bout + '_prof']).min()*1000))
    fixe = {k: T for k, T in gros.items() if any(q in k for q in ('body', 'guard', 'subframe', 'panneau', 'sill', 'swaybar', 'antiroll', 'engine', 'radiator', 'exhaust', 'underbody', 'fuel'))}; fixe['nos toles'] = np.concatenate([E[k].astype(float) for k in E.files if k.endswith('|p') and k.startswith(('tole', 'bas_caisse', 'lame', 'bouclier'))] + [g('duct')])
    for bout, nom in (('avant', 'hubf_L'), ('arriere', 'hubr_L')):                       # l'ecope suit le porte-moyeu : braque a fond, comprime, detendu
        D = np.load('D:/rallye2_ext/poses_pneu_asphalte.npz'); C0, u0 = D[bout + '_C'][0], D[bout + '_u'][0]; b = []
        for n, c, u in zip(D[bout + '_n'], D[bout + '_C'], D[bout + '_u']):
            v = np.cross(u0, u); w = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); A = np.eye(3) + w + w @ w/(1 + u0 @ u); a = (g(nom) - C0) @ A.T + c; b += [(round(float(x[0]), 1), str(n), k, x[1].tolist()) for k, T in fixe.items() for x in [ecart(a, T, .03)] if x]
        print('  ecope %s en mouvement, au plus pres :' % bout, sorted(b)[:4] or 'plus de 30 mm')
    a = seme(g('pod', 'corner'), .006); print('  point le plus avance %.3f, nez du pare-chocs %.3f ; demi-largeur %.3f' % (a[:, 1].min(), W.BUM[:, :, 1].min(), a[:, 0].max()))
def vue():                                                                                # ce que la rampe cache au pilote : premier point de sol visible devant, avec et sans
    o = np.array((.368, .058, 1.164)); sol = lambda T, x: o[1] + (0 - o[1])*0
    for lib, T in (('capot seul', W.CAP), ('capot et rampe', np.concatenate((W.CAP, g('pod'))))):
        r = []
        for cap in (0, -5, -10, -15, 5):
            c = np.radians(cap)
            for s in np.arange(2., 30., .05):
                d = np.array((np.sin(c)*np.cos(np.radians(s)), -np.cos(c)*np.cos(np.radians(s)), -np.sin(np.radians(s))))
                if rayon(T, o, d)[0] is not None: break
            r.append((cap, round(s, 1), round(o[2]/np.tan(np.radians(s)), 1)))
        print('  ', lib, ': angle vers le bas et distance du premier sol visible (m)', r)
if __name__ == '__main__':
    print('PHYSIQUE'); physique(); print('MODELES'); modeles(); print('VUE DU PILOTE'); vue()
    t = json.load(open(R + 'montage_rampe/triangles.json'))['triangles']; b = t['cherrier_rally2_bumper_F_ducted'] - json.load(open(R + 'montage_ext/triangles.json'))['triangles']['cherrier_rally2_bumper_F']; print('TRIANGLES en plus :', sum(t.values()) - t['cherrier_rally2_bumper_F_ducted'] + b, 'dont pare-chocs', b)
