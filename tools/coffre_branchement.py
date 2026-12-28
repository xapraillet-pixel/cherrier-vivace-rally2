# Coffre au choix, monte sur une copie du mod (D:/rallye2_coffre/montage) : masse, repartition, stabilite, noeuds et poutres pour chaque choix.   python Outils/coffre_branchement.py
import os, sys, json, shutil
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import montage as M, controle as C, jb, coffre_options as K
M.T = 'D:/rallye2_coffre/montage'; M.prepare(); [shutil.copyfile(I + '/../3D/montage_rampe/' + f, M.T + '/' + f) for f in os.listdir(I + '/../3D/montage_rampe') if f != 'configuration.json' and f != 'triangles.json']; K.brancher(M.T); C.P.update(jb.load_parts([M.T])); N = {}
for f in os.listdir(M.T):
    if f.endswith('.jbeam') and f not in M.GEN:
        for k, d in jb.parse(open(M.T + '/' + f, encoding='utf8').read()).items():
            if d.get('slotType') != 'vivace_trunk_load' and f != 'vivace_rally2_lamps.jbeam' and 'boot_light_pod' not in d.get('slotType', ''): N.setdefault(d.get('slotType'), []).append((k, f))
print('choix, masse a sec, avant %, hauteur du centre de gravite, stabilite, noeuds, poutres')
for c in ('gravel', 'asphalt'):
    pc = json.load(open(os.path.join(M.MOD, 'rally2_%s.pc' % c), encoding='utf8')); parts, _, _ = M.monter(pc, N); assert parts['vivace_trunk_load'] == 'vivace_spare_rally2_' + c
    for n, p in ((0, K.PRE + 'boot_no_spare'), (1, 'vivace_spare_rally2_' + c), (2, K.PRE + 'boot_2_spares_' + c)):
        for r in (0, 1):
            q = {**parts, 'vivace_trunk_load': p, K.PRE + 'boot_light_pod': K.PRE + 'light_pod_in_boot_%d' % n if r else ''}; O = jb.assemble(C.P, q, 'vivace'); nd, bm, v = jb.build(C.P, O, pc['vars']); assert p in O and (not r or q[K.PRE + 'boot_light_pod'] in O)
            S, _ = C.pesee(q, nd); W = sum(w for w, _ in S); ro = 2*(19.264 if c == 'gravel' else 20.32); g = W + 2*ro + 24; cg = sum(x[1]*w for w, x in S)/W; s, f, nn, mq = C.stab(nd, bm); w1 = [x for x in nd if x.startswith(('spw', 'cr2lp', 'cr2tj'))]
            doubles = [x for x in w1 if sum(any(isinstance(l, list) and l[0] == x for l in C.P[a].get('nodes', [])[1:]) for a in O) != 1]
            print('%-8s %d roue(s) %-6s %5.0f kg  %.1f %%  %.3f m  %.2f %s  %d  %d  orphelines %d doubles %s' % (c, n, 'rampe' if r else '', g, 100*(1.338 - cg)/2.68, sum(x[2]*w for w, x in S)/W, s, nn[:2], len(nd), len(bm), len(mq), doubles))
