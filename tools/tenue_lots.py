# Tenue des pieces aux sauts, retours du pilote d'essai du 29/12/2026 apres-midi (vitres, aileron, ecrans, sangles, roue de secours, jantes). Pose en dernier par envoi_complet.py, jamais sur Mod/.
#   python Outils/tenue_lots.py <vivace assemble>        controle : python Outils/saut.py <vivace> avant7 avant9 cote7
import os, sys, re, glob
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, vitres_lots as VT; from physique_lots import ecrire
lire = lambda q: jb.parse(open(q, encoding='utf8').read())
VT.RAIDE = 30000; VT.SORTIE = {'F': 3600., 'R': 3200.}                                     # lien plus souple et plus solide : le cadre qui se tord a la reception ne l'arrache plus ; il faut pousser fort de l'interieur
VT.VI['R']['pts'] = ((.42, 1.055), (.86, 1.050), (.68, 1.31))                              # la grande vitre seule, le petit triangle est a part
def coupe_vitre(V):                                                                        # vitre arriere : deux morceaux separes de 2 cm par le montant, chacun son maillage
    import voir_jeu as G, ext_export as X, numpy as np; f = V + '/cherrier_rally2_panels.dae'; d = G.Dae(f); t = open(f, encoding='utf8').read(); M = {}
    for s in ('RL', 'RR'):
        n = 'cherrier_rally2_window_' + s
        for mat, q in d.lit(n).items():
            P = q[0]; w = np.unique(P.reshape(-1, 3).round(4), axis=0, return_inverse=True)[1].reshape(-1, 3); p = np.arange(w.max() + 1)
            def r(i):
                while p[i] != i: i = p[i]
                return i
            for a, b, c in w: p[r(a)] = r(b); p[r(b)] = r(c)
            k = np.array([r(a) for a in w[:, 0]]); petit = np.array([P[k == j][..., 1].min() > .93 for j in k]); assert 8 < petit.sum() < 40, petit.sum()
            for nom, m in (('cherrier_rally2_window_%s_main' % s, ~petit), ('cherrier_rally2_window_%s_rear' % s, petit)): M[nom] = {mat: [x[m] for x in q]}
            print('  vitre %s : %d triangles, petite partie %d' % (s, len(P), petit.sum()))
    X.dae(M, V + '/cherrier_rally2_windows_rear.dae')
def vitres(V):
    import choc_compare as K, contextlib, io
    with contextlib.redirect_stdout(io.StringIO()): nd = {n: x['pos'] for n, x in K.charge(V, V + '/rally2_gravel.pc')[0][0].items()}
    q = V + '/vivace_rally2_panels.jbeam'; D = lire(q); coupe_vitre(V)
    for z in ('FL', 'FR', 'RL', 'RR'):
        p = D['vivace_doorglass_%s_works_rally2' % z]
        for c in ('nodes', 'beams'): p[c] = [r for r in p[c] if not (isinstance(r, list) and any(isinstance(x, str) and x.startswith('cr2w') for x in r[:2]))]
        # etats laisses par la pose precedente
        p['beams'] = [r for i, r in enumerate(p['beams']) if not (isinstance(r, dict) and i + 1 < len(p['beams']) and isinstance(p['beams'][i+1], dict) and set(r) <= set(p['beams'][i+1]))]
    VT.vitres(V, D, nd)
    for z in ('RL', 'RR'):
        F = D['vivace_doorglass_%s_works_rally2' % z]['flexbodies']; i = next(i for i, r in enumerate(F) if isinstance(r, list) and r[0] == 'cherrier_rally2_window_' + z); F[i:i+1] = [['cherrier_rally2_window_%s_main' % z, F[i][1]], ['cherrier_rally2_window_%s_rear' % z, ['vivace_door_' + z]]]
    ecrire(q, D)
def aileron(V):                                                                            # jeu : 6 000 / 8 000 N par patte ; ici plus fragile que lui, mais il tient les receptions
    n = 0
    for q in glob.glob(V + '/*.jbeam'):
        D = lire(q); p = D.get('vivace_spoiler_works_rally2')
        if not p: continue
        for r in p['beams']:
            if isinstance(r, dict) and r.get('beamStrength') in (1600, 4500): r['beamDeform'], r['beamStrength'] = 3000, 4500; n += 1
        ecrire(q, D)
    assert n == 4, n
def ecrans(V):                                                                             # ils s'eteignaient des que la planche pliait de 5 % : il faut maintenant l'ecraser
    n = 0
    for q in glob.glob(V + '/*.jbeam'):
        t = open(q, encoding='utf8').read()
        if 'display_break' not in t: continue
        D = lire(q)
        for p in D.values():
            for r in p.get('beams', []) if isinstance(p, dict) else []:
                if isinstance(r, dict) and r.get('deformGroup') == 'display_break' and r.get('deformationTriggerRatio') == .05: r['deformationTriggerRatio'] = .20; n += 1
        ecrire(q, D)
    assert n, 'ecrans'
ROUE = {'spw1': (.26, 1.27, .012), 'spw2': (0., 1.72, .012), 'spw3': (-.26, 1.27, .012), 'spw4': (0., 1.42, .16), 'spw5': (.26, 1.37, .012), 'spw6': (0., 1.82, .012), 'spw7': (-.26, 1.37, .012), 'spw8': (0., 1.52, .13)}
def coffre(V):                                                                             # sangle de rallye : 1 tonne ; roue posee sur le plancher et retenue par le hayon, au lieu de passer au travers
    n = 0
    for q in glob.glob(V + '/*.jbeam'):
        t = open(q, encoding='utf8').read()
        if 'cr2_strap' not in t and 'cherrier_rally2_tool_jack' not in t: continue
        D = lire(q)
        for p in D.values():
            if not isinstance(p, dict): continue
            for r in p.get('flexbodies', []):
                if isinstance(r, list) and r[0].startswith('cherrier_rally2_tool_jack'): r[1] = ['cherrier_rally2_harness_bar', 'vivace_rollcage']
            for r in p.get('beams', []):
                if isinstance(r, dict) and r.get('beamStrength') == 5000 and r.get('beamDeform') == 20000: r['beamDeform'], r['beamStrength'] = 30000, 14000; n += 1
            N = p.get('nodes', []); z0 = {'1': None, '5': None}; o = []
            for r in N:
                if isinstance(r, list) and r[0] in ROUE:
                    b = '1' if r[0] in ('spw1', 'spw2', 'spw3', 'spw4') else '5'
                    if z0[b] is None: z0[b] = r[3]; o.append({'selfCollision': True})
                    x, y, h = ROUE[r[0]]; r = [r[0], x, y, round(z0[b] + h, 4)] + r[4:]
                o.append(r)
            if any(z0.values()): p['nodes'] = o + [{'selfCollision': False}]
        ecrire(q, D)
    assert n, 'sangles'
def jantes(V):                                                                             # la jante eclatait en pointes (photo du pilote d'essai) : les rayons tiennent, seul le bord plie, le dessin ne se dechire plus
    q = V + '/vivace_rally2_wheels.jbeam'; D = lire(q); n = 0
    for p in D.values():
        for r in p.get('pressureWheels', [])[1:] if isinstance(p, dict) else []:
            if isinstance(r, dict) and 'hubBeamDeform' in r: d = r['hubBeamDeform']; r.update(hubBeamDeform=max(d, 24000), hubSideBeamDeform=48000, hubBeamStrength=220000, disableHubMeshBreaking=True); n += 1
            elif isinstance(r, dict) and 'disableHubMeshBreaking' in r: r['disableHubMeshBreaking'] = True
    assert n >= 4, n; ecrire(q, D)
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    vitres(V); aileron(V); ecrans(V); coffre(V); jantes(V); print('tenue posee')
if __name__ == '__main__': poser(sys.argv[1])
