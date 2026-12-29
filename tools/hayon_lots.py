# Attaches du hayon qui marchent comme celles du capot (le pilote d'essai, 29/12/2026 : « les attaches a l'arriere ne marchent pas ») : meme modele, un clic par attache, le hayon s'ouvre quand les deux sont ouvertes. Pose apres attaches_lots, jamais sur Mod/.
#   python Outils/hayon_lots.py <vivace assemble>        Mecanisme : celui du capot (ext_attaches.py). Le verrou central du jeu (r4 / t7) disparait.
import os, sys, glob, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
PRE = 'cherrier_rally2_'; C = np.array((.4555, 0, .766)); LEVE = 80; uni = lambda v: np.asarray(v, float)/np.linalg.norm(v); T_ = None
def surface(x, z):                                                                         # y exterieur du hayon
    import voir_jeu as G, choc_compare as K
    global T_
    if T_ is None: T_ = np.concatenate([q[0] for q in G.Dae(K.OFF + '/vivace.dae').lit('vivace_tailgate_a').values()])
    a = T_[:, :, [0, 2]]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; ok = abs(d) > 1e-10; d = np.where(ok, d, 1); p = np.array((x, z)) - a[:, 0]; u = (p[:, 0]*f[:, 1] - p[:, 1]*f[:, 0])/d; v = (e[:, 0]*p[:, 1] - e[:, 1]*p[:, 0])/d; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1); return (T_[m, 0, 1] + u[m]*(T_[m, 1, 1] - T_[m, 0, 1]) + v[m]*(T_[m, 2, 1] - T_[m, 0, 1])).max()
def modeles(V):
    import voir_jeu as G, ext_export as X, contextlib, io; d = G.Dae(V + '/cherrier_rally2_lamps.dae'); mat = PRE + 'hood_latch'; pl = d.lit(PRE + 'hood_latch_plates')[mat]; M = {}; S = {}
    D = jb.parse(open(V + '/vivace_rally2_panels.jbeam', encoding='utf8').read())['vivace_hood_works_rally2']; H = {r[1][-1]: np.array([r[-1]['baseTranslationGlobal'][k] for k in 'xyz']) for r in D['props'][1:]}; out = [[], [], [], []]; pas = (surface(C[0] + .05, C[2]) - surface(C[0] - .05, C[2]))/.10; y0 = surface(C[0], C[2])
    for c, s in (('L', 1), ('R', -1)):
        g = np.sign(pl[0][..., 0].mean(1)) == s; P, N = pl[0][g], pl[1][g]; n = uni((s*.093, -.296, .951)); a = uni(np.array((0, -1., 0)) + n*n[1]); Bh = np.array((a, n, np.cross(a, n))).T
        nt = uni((-s*pas, 1, 0)); at = uni(np.array((-s, 0, 0)) + nt*(s*nt[0])); Bt = np.array((at, nt, np.cross(at, nt))).T; R = Bt @ Bh.T; o = np.array((s*C[0], y0, C[2]))
        q = P.reshape(-1, 3) - H[c]; L = q @ Bh; bord = L[:, 1] < np.median(L[:, 1]) - .006; ce = np.array(((L[:, 0].min() + L[:, 0].max())/2, L[~bord, 1].min(), (L[:, 2].min() + L[:, 2].max())/2))
        w = o + ((L - ce)[~bord]*[1, 0, 1]) @ Bt.T; haut = max((surface(abs(k[0]), k[2]) - k[1])/nt[1] for k in w) + .0006; h = o + Bt @ (np.array((0, haut, 0)) - ce)                 # la platine passe juste au-dessus de la bosse la plus haute, son bord descend dans la tole
        out[0].append((q @ R.T + h).reshape(-1, 3, 3)); out[1].append(N @ R.T); out[2].append(pl[2][g]); out[3].append(pl[3][g]); lv = d.lit(PRE + 'hood_latch_lever_' + c)[mat]; M[PRE + 'tailgate_latch_lever_' + c] = {mat: [lv[0] @ R.T, lv[1] @ R.T, lv[2], lv[3]]}; S[c] = h; print('  attache %s : axe %s, platine %.1f mm au-dessus de la tole au milieu, %.0f x %.0f mm' % (c, h.round(4), haut*1000, *(np.ptp(L[:, [0, 2]], 0)*1000)))
    M[PRE + 'tailgate_latch_plates'] = {mat: [np.concatenate(x) for x in out]}
    with contextlib.redirect_stdout(io.StringIO()): X.dae(M, V + '/cherrier_rally2_tailgate_latch.dae')
    return S
def hayon(p, H):
    p['nodes'] = [r for r in p['nodes'] if not (isinstance(r, list) and r[0] == 't7')]; p['beams'] = [r for r in p['beams'] if not (isinstance(r, list) and 't7' in r[:2])]
    p['nodes'] += [{'collision': False}, {'selfCollision': False}, {'group': ''}, {'nodeWeight': .4}, ['t8r', -.559, 1.923, .713], ['t8l', .559, 1.923, .713], {'collision': True}, {'selfCollision': True}]                       # au meme endroit que r4rr et r4ll de la caisse
    p['beams'] += [{'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}, {'breakGroup': '', 'deformGroup': ''}, {'beamSpring': 400000, 'beamDamp': 60}, {'beamDeform': 6000, 'beamStrength': 'FLT_MAX'}] + [['t8' + c, q + e] for c in 'rl' for q, e in (('t5', 2*c), ('t5', c), ('t4', 2*c), ('t3', 2*c))]
    p.pop('tailgateCoupler', 0); p['controller'] = [['fileName']] + [['advancedCouplerControl', {'name': 'tailgateLatchCoupler' + s}] for s in 'RL']; ev = 'event:>Vehicle>Latches>Hood>'; pos = {r[0]: np.array(r[1:4], float) for r in p['nodes'][1:] if isinstance(r, list)}; z = {'x': 0, 'y': 0, 'z': 0}; T, Pp = [], []; t = (.15, .11, .08)
    for s, o_, c, sg in (('R', 'L', 'r', -1), ('L', 'R', 'l', 1)):
        p['tailgateLatchCoupler' + s] = {'groupType': 'manualClose', 'couplerNodes': [['cid1', 'cid2', 'autoCouplingStrength', 'autoCouplingRadius', 'autoCouplingLockRadius', 'autoCouplingSpeed', 'couplingStartRadius', 'breakGroup'], ['r4' + 2*c, 't8' + c, 30000, .015, .005, .2, .1, 'tailgate_latch']],
            'attachSoundVolume': 1, 'detachSoundVolume': 1, 'soundNode:': ['r4' + 2*c], 'attachSoundEvent': ev + 'modern_02_close', 'detachSoundEvent': ev + '90s_01_open_lever', 'breakSoundEvent': '', 'openForceMagnitude': 60, 'openForceDuration': .4, 'closeForceMagnitude': 350, 'closeForceDuration': 3, 'openForceConditions': [['advancedCouplerControlName', 'requiredStates'], ['tailgateLatchCoupler' + o_, ['detached', 'broken']]]}
        a, b, e = pos['t5' + c], pos['t5' + 2*c], pos['t4' + c]; x = uni(b - a); y = e - a; y = uni(y - (y @ x)*x); w = np.cross(y, x); q = np.array((sg*C[0], 2.0, C[2])) - a; k = [round(float(q @ v - u/2), 3) for v, u in zip((x, y, w), t)]
        T.append(['tlatch' + s, 't5' + c, 't5' + 2*c, 't4' + c, 'box', dict(zip('xyz', t)), z, z, z, dict(zip('xyz', k)), {'color': [1, .5, 0, 1]}])
        Pp.append(['tailgateLatchCoupler%s_notAttached' % s, PRE + 'tailgate_latch_lever_' + s, 't5' + c, 't5' + 2*c, 't4' + c, z, {'x': 0, 'y': 0, 'z': -sg*LEVE}, z, 0, 1, 0, 1, {'baseTranslationGlobal': dict(zip('xyz', [round(float(v), 4) for v in H[s]])), 'baseRotationGlobal': z}])
    p['triggers2'] = [['id', 'idRef:', 'idX:', 'idY:', 'type', 'size', 'baseRotation', 'rotation', 'translation', 'baseTranslation']] + T; p['actionsEnabled'] = [['id']] + [['cherrier_r2_tailgate_latch_' + s] for s in 'RL']; p['triggerEventLinks2'] = [['triggerId:triggers2', 'triggerInput', 'inputAction']] + [['tlatch' + s, 'action0', 'cherrier_r2_tailgate_latch_' + s] for s in 'RL']
    p['props'] = [['func', 'mesh', 'idRef:', 'idX:', 'idY:', 'baseRotation', 'rotation', 'translation', 'min', 'max', 'offset', 'multiplier']] + (p.get('props') or [None])[1:] + Pp
    for r in p['flexbodies']:
        if isinstance(r, list) and r[0] == PRE + 'tailgate_latches': r[0] = PRE + 'tailgate_latch_plates'
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    H = modeles(V); n = 0
    for q in glob.glob(V + '/*.jbeam'):
        t = open(q, encoding='utf8').read()
        if 'tailgate_latches"' not in t: continue
        D = jb.parse(t)
        for p in D.values():
            if isinstance(p, dict) and any(isinstance(r, list) and r[0] == PRE + 'tailgate_latches' for r in p.get('flexbodies', [])): assert 'tailgateCoupler' in p; hayon(p, H); n += 1
        ecrire(q, D)
    A = {'fileversion': 2, 'actions': {'cherrier_r2_tailgate_latch_' + s: {'order': 26. + i, 'onDown': "controller.getControllerSafe('tailgateLatchCoupler%s').toggleGroup()" % s, 'title': '%s tailgate latch' % t, 'desc': 'Opens or closes the %s tailgate latch. The tailgate opens once both are released' % t.lower()} for i, (s, t) in enumerate((('L', 'Left'), ('R', 'Right')))}}
    json.dump(A, open(V + '/cherrier_rally2_tailgate.interaction.json', 'w', encoding='utf8', newline='\n'), indent=2); assert n, 'hayon'; print('attaches de hayon posees dans', n, 'pieces')
if __name__ == '__main__': poser(sys.argv[1])
