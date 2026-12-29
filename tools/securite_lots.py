# Installation d'extincteur complete et coupe-circuit exterieur (le pilote d'essai, 29/12/2026 : « est-ce que tu as fait les extincteurs reglementairement ? le coupe-circuit, est-ce qu'il fonctionne ? »). Pose apres autocollants_lots, jamais sur Mod/.
#   python Outils/securite_lots.py <vivace assemble>
# Regle : FIA annexe J, art. 253.7 et 253.13 : bouteille fixe avec buses dans l'habitacle ET dans le compartiment moteur, declenchable par l'equipage attache et de l'exterieur pres du coupe-circuit ; elle arrete le moteur et isole la batterie. Coupe-circuit de l'interieur et de l'exterieur, au bas du pare-brise (texte 2024 lu le 29/12/2026).
# Budget : 1 000 triangles. Places et cotes des tuyaux supposees (tube de 8 mm). Le jeu : fire.extinguishVehicle, et particules du jeu ; bouteille vide apres un declenchement, pleine a la reinitialisation.
import os, sys, glob, json, contextlib, io, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire; import autocollants_lots as AU
PRE = 'cherrier_rally2_'; N = AU.N; uni = lambda v: np.asarray(v, float)/np.linalg.norm(v)
class Piece:
    def __init__(s): s.T, s.M, s.U = [], [], []
    def tri(s, P, Q, c): s.T.append(P); s.M.append(Q); s.U.append([AU.COUL(c)]*3)
    def anneaux(s, C, R, c, n=6, ferme=(True, True), boucle=False):                        # C : centres, repere (a, b) et rayon par anneau
        g = [[(p + r*(a*np.cos(t) + b*np.sin(t)), a*np.cos(t) + b*np.sin(t)) for t in 2*np.pi*np.arange(n)/n] for (p, a, b), r in zip(C, R)]; m = len(g)
        for i in range(m if boucle else m - 1):
            for j in range(n):
                q = [g[i][j], g[(i+1) % m][j], g[(i+1) % m][(j+1) % n], g[i][(j+1) % n]]
                for k in ((0, 1, 2), (0, 2, 3)): s.tri([q[x][0] for x in k], [q[x][1] for x in k], c)
        if not boucle:
            for i, o, f in ((0, 1, ferme[0]), (m - 1, m - 2, ferme[1])):
                if f: e = uni(C[i][0] - C[o][0]); [s.tri([g[i][0][0], g[i][j][0], g[i][j+1][0]], [e]*3, c) for j in range(1, n - 1)]
    def axe(s, p, d, prof, c, n=6):                                                         # forme de revolution : prof = (distance, rayon)
        d = uni(d); a = uni(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); b = np.cross(d, a); s.anneaux([(np.asarray(p, float) + d*z, a, b) for z, _ in prof], [r for _, r in prof], c, n)
    def tube(s, L, c, r=.004, n=5):
        L = np.asarray(L, float); d = np.array([uni(q) for q in np.diff(L, axis=0)]); C = []; a = uni(np.cross(d[0], (.3, .2, 1)))
        for i, p in enumerate(L): t = uni(d[max(i-1, 0)] + d[min(i, len(d)-1)]); a = uni(a - t*(a @ t)); C.append((p, a, np.cross(t, a)))
        s.anneaux(C, [r]*len(L), c, n, (False, False))
    def tirette(s, p, n, bas, c, R=.015):                                                   # rosace, bout de cable, anneau couche contre la tole
        n = uni(n); bas = uni(np.asarray(bas, float) - n*(n @ np.asarray(bas, float))); s.axe(np.asarray(p) - n*.002, n, ((0, .012), (.004, .012), (.005, .005), (.013, .0045)), 'gris'); u = uni(bas + n*.18); w = np.cross(n, u); w = uni(w); m = np.cross(u, w); o = np.asarray(p) + n*.011 + u*R
        s.anneaux([(o + R*(u*np.cos(t) + w*np.sin(t)), u*np.cos(t) + w*np.sin(t), m) for t in 2*np.pi*np.arange(10)/10], [.0026]*10, c, 4, boucle=True)
    def fin(s):
        T, M, U = np.array(s.T), np.array(s.M), np.array(s.U); k = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10; T, M, U = T[k], M[k], U[k]; i = np.einsum('ij,ij->i', np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), M.mean(1)) < 0; T[i], M[i] = T[i][:, ::-1], M[i][:, ::-1]; return {N: [T, M, U, U]}
def dessus(P, x, y, zmax=.62):                                                             # tole d'habitacle la plus haute sous ce point
    a = P[:, :, :2]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; ok = abs(d) > 1e-10; d = np.where(ok, d, 1); q = np.array((x, y)) - a[:, 0]; u = (q[:, 0]*f[:, 1] - q[:, 1]*f[:, 0])/d; v = (e[:, 0]*q[:, 1] - e[:, 1]*q[:, 0])/d; k = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); z = P[k, 0, 2] + u[k]*(P[k, 1, 2] - P[k, 0, 2]) + v[k]*(P[k, 2, 2] - P[k, 0, 2]); return z[z < zmax].max()
XT, TAB, MOT = -.148, -.886, -1.216                                                        # flanc du tunnel ; tablier cote habitacle, cote moteur
def modeles(V):
    import voir_jeu as G, ext_export as X; D = G.daes(V); lit = lambda n: np.concatenate([q[0] for q in next(d for d in D if n in d.n).lit(n).values()]); sol = lit('vivace_int_stripped'); h = lambda x, y: np.array((x, y, max(dessus(sol, x + e, y + g) for e in (-.006, 0, .006) for g in (-.01, 0, .01)) + .0055))
    hab = Piece(); v = np.array((-.524, .292, .368)); hab.axe(v - (0, 0, .004), (0, 0, 1), ((0, .009), (.016, .009), (.026, .005)), 'gris'); L = [v + (0, 0, .018), v + (0, -.022, .024), v + (0, -.072, .004), h(-.524, .217) + (0, 0, .014), h(-.500, .217)] + [h(-.175, .217)]
    xs = lambda y: np.interp(y, (-.39, -.29, .10, .185), (XT, -.110, -.110, XT))           # contourne la patte du baquet (y < 0,1) puis le faisceau (y < -0,35)
    L2 = [h(xs(y), y) for y in np.arange(.195, -.80, -.02)]; keep = [L2[0]]; i0 = 0
    while i0 < len(L2) - 1:                                                                # le plus long segment droit qui reste a moins de 3 mm au-dessus de la tole et ne la touche pas
        j = max(k for k in range(i0 + 1, len(L2)) if k == i0 + 1 or all(-.0008 < (L2[i0] + (L2[k] - L2[i0])*(m - i0)/(k - i0) - L2[m])[2] < .006 and abs((L2[i0] + (L2[k] - L2[i0])*(m - i0)/(k - i0) - L2[m])[0]) < .006 for m in range(i0 + 1, k))); keep.append(L2[j]); i0 = j
    L = L + keep; bout = L[-1]; T1 = np.array((XT, TAB + .012, bout[2] + .05)); L += [bout + (0, -.045, .012), T1, np.array((XT, TAB + .012, .600)), np.array((XT, TAB + .004, .612)), np.array((XT, TAB - .010, .612))]; hab.tube(L, 'gris'); hab.axe((XT, TAB - .004, .612), (0, 1, 0), ((0, .011), (.010, .011), (.012, .006)), 'noir')
    b = np.array((XT, TAB + .020, .585))                                                    # barrette et deux buses : une vers chaque paire de jambes
    for s in (-1, 1): q = b + (s*.050, .006, 0); hab.tube([b, q], 'gris', .0035); hab.axe(q - (s*.004, .0, 0), (s*.55, .80, -.25), ((0, .006), (.010, .006), (.024, .011), (.019, .004)), 'rouge')
    p = h(.072, -.190) - (0, 0, .0055); hab.axe(p - (0, 0, .002), (0, 0, 1), ((0, .015), (.005, .015)), 'noir', 8); hab.tirette(p + (0, 0, .003), (0, 0, 1), (0, -1, 0), 'rouge', .017)                  # sur le tunnel, devant le boitier de boutons : la seule bande libre que le pilote voit et que les deux atteignent
    c = AU.CASES['E']; g = np.linspace(-1, 1, 5); q = {(i, j): (np.array((.022 + x*.020, -.210 + y*.020, max(dessus(sol, .022 + x*.020 + u, -.210 + y*.020 + v) for u in (-.004, 0, .004) for v in (-.004, 0, .004)) + .0015)), ((c[0] + (.5 - x/2)*c[2])*AU.K/AU.W, 1 - (c[1] + (.5 + y/2)*c[3])*AU.K/AU.H)) for i, x in enumerate(g) for j, y in enumerate(g)}        # petit E a cote, pose sur la tole bombee, lisible assis
    for i in range(4):
        for j in range(4):
            for k in (((i, j), (i+1, j), (i+1, j+1)), ((i, j), (i+1, j+1), (i, j+1))): hab.T.append([q[z][0] for z in k]); hab.M.append([(0., 0., 1.)]*3); hab.U.append([q[z][1] for z in k])
    mo = Piece(); z = .618; k = MOT - .022; mo.axe((XT, MOT - .002, z - .006), (0, -1, 0), ((0, .010), (.008, .010), (.010, .006)), 'noir'); mo.tube([(-.285, k, z), (.195, k, z)], 'gris')      # au ras du tablier, sous l'isolant et derriere le turbo : seule bande libre
    for x in (-.285, .195): mo.axe((x, k, z), (0, -.35, .85), ((-.005, .006), (.008, .006), (.022, .011), (.017, .004)), 'rouge')
    ext = Piece(); pan = lit('vivace_wipers_F'); PT = {}                                     # gouttiere sous les essuie-glaces, 4 cm sous le bord du capot : une branche ne peut pas les accrocher (le pilote d'essai, 29/12/2026) ; art. 253.13 : au bas du pare-brise, 253.7 : les deux ensemble
    for n, x, y in (('fire', .395, -1.1615), ('battery', .300, -1.1855)):
        a = pan[:, :, :2]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; ok = abs(d) > 1e-10; d = np.where(ok, d, 1); q = np.array((x, y)) - a[:, 0]; u = (q[:, 0]*f[:, 1] - q[:, 1]*f[:, 0])/d; w = (e[:, 0]*q[:, 1] - e[:, 1]*q[:, 0])/d; k_ = np.flatnonzero(ok & (u >= 0) & (w >= 0) & (u + w <= 1)); z_ = pan[k_, 0, 2] + u[k_]*(pan[k_, 1, 2] - pan[k_, 0, 2]) + w[k_]*(pan[k_, 2, 2] - pan[k_, 0, 2]); i = k_[np.argmax(z_)]; nn = uni(np.cross(pan[i, 1] - pan[i, 0], pan[i, 2] - pan[i, 0])); nn = nn if nn[2] > 0 else -nn
        PT[n] = np.array((x, y, z_.max())); ext.tirette(PT[n], nn, (-1, .22, 0), 'rouge', .0125); print('  tirette', n, PT[n].round(3), 'pente', nn.round(2))
    PT['inside'] = p; M = {PRE + 'fire_system_cabin': hab.fin(), PRE + 'fire_system_engine': mo.fin(), PRE + 'safety_pulls': ext.fin()}
    with contextlib.redirect_stdout(io.StringIO()): X.dae(M, V + '/cherrier_rally2_safety.dae')
    for n, q in M.items(): print('  %-36s %4d triangles' % (n, len(q[N][0])))
    return PT, M
def zone(p, i, refs, pos, q, t=.05):                                                       # troisieme axe du jeu = Y x X (triggerLabelPlacement.lua : « nz = cross(ny, nx) ») ; une boite part d'un coin
    a, b, e = (pos[r] for r in refs); x = uni(b - a); y = e - a; y = uni(y - (y @ x)*x); w = np.cross(y, x); z = {'x': 0, 'y': 0, 'z': 0}; k = [round(float((q - a) @ v - t/2), 4) for v in (x, y, w)]
    if 'triggers2' not in p: p['triggers2'] = [['id', 'idRef:', 'idX:', 'idY:', 'type', 'size', 'baseRotation', 'rotation', 'translation', 'baseTranslation']]; p['triggerEventLinks2'] = [['triggerId:triggers2', 'triggerInput', 'inputAction']]
    p['triggers2'].append([i, *refs, 'box', dict(zip('xyz', (t,)*3)), z, z, z, dict(zip('xyz', k)), {'color': [1, .1, .1, 1]}]); p['triggerEventLinks2'].append([i, 'action0', {'cr2_pull_battery': 'cherrier_r2_master'}.get(i, 'cherrier_r2_fire_system')])
ATTACHES = {'latchR': (-.440, -1.862, .838), 'latchL': (.440, -1.862, .838), 'tlatchR': (-.456, 2.0, .766), 'tlatchL': (.456, 2.0, .766)}      # centres voulus : ext_attaches.py et hayon_lots.py ecrivaient le troisieme axe a l'envers, 42 et 14 mm d'ecart
def recale(p, pos):
    n = 0
    for r in p.get('triggers2', []):
        if isinstance(r, list) and r[0] in ATTACHES: a, b, e = (pos[k] for k in r[1:4]); x = uni(b - a); y = e - a; y = uni(y - (y @ x)*x); w = np.cross(y, x); r[9] = dict(zip('xyz', [round(float((np.array(ATTACHES[r[0]]) - a) @ v - r[5][c]/2), 4) for v, c in zip((x, y, w), 'xyz')])); n += 1
    return n
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import choc_compare as K; PT, M = modeles(V)
    with contextlib.redirect_stdout(io.StringIO()): C = K.charge(V, V + '/rally2_gravel.pc')[0]
    pos = {n: np.array(q['pos'], float) for n, q in C[0].items()}; fait = set()
    for f in glob.glob(V + '/*.jbeam'):
        t = open(f, encoding='utf8').read()
        if not any(x in t for x in (PRE + 'fender_FL"', '"vivace_wipers_F"', PRE + 'cabin_kit"', '"cr2_master"', '"latchR"', '"tlatchR"')): continue
        D = jb.parse(t); ch = False
        for n, p in D.items():
            if not isinstance(p, dict): continue
            ch = bool(recale(p, pos)) or ch
            for k, noms in (('flexbodies', (PRE + 'safety_pulls', PRE + 'fire_system_cabin', PRE + 'fire_system_engine')), ('triggers2', ('cr2_pull_battery', 'cr2_pull_fire', 'cr2_pull_fire_inside')), ('triggerEventLinks2', ('cr2_pull_battery', 'cr2_pull_fire', 'cr2_pull_fire_inside')), ('actionsEnabled', ('cherrier_r2_fire_system',))):
                if k in p: p[k] = [r for r in p[k] if not (isinstance(r, list) and r and r[0] in noms)]                                     # se repose sur une version deja faite
            X = [r[0] for r in p.get('flexbodies', []) if isinstance(r, list) and r]
            if 'vivace_wipers_F' in X and p.get('slotType') == 'vivace_body':
                i = next(k for k, r in enumerate(p['flexbodies']) if isinstance(r, list) and r[0] == 'vivace_wipers_F'); p['flexbodies'].insert(i + 1, [PRE + 'safety_pulls', p['flexbodies'][i][1]])
                for z_, c_ in (('cr2_pull_battery', 'battery'), ('cr2_pull_fire', 'fire')): zone(p, z_, ('f6l', 'f6r', 'f5l'), pos, PT[c_] + (-.012, .002, .012))
                p.setdefault('actionsEnabled', [['id']]); [p['actionsEnabled'].append([a_]) for a_ in ('cherrier_r2_fire_system', 'cherrier_r2_master') if not any(isinstance(r, list) and r and r[0] == a_ for r in p['actionsEnabled'])]; ch = True; fait.add('caisse')
            if PRE + 'cabin_kit' in X: i = next(k for k, r in enumerate(p['flexbodies']) if isinstance(r, list) and r[0] == PRE + 'cabin_kit'); p['flexbodies'][i+1:i+1] = [[PRE + 'fire_system_cabin', p['flexbodies'][i][1]], [PRE + 'fire_system_engine', ['vivace_body']]]; ch = True; fait.add('cabine')
            if any(isinstance(r, list) and r[0] == 'cr2_master' for r in p.get('triggers2', [])): zone(p, 'cr2_pull_fire_inside', ('f2r', 'f2l', 'f3r'), pos, PT['inside'] + (0, -.015, .012)); p['actionsEnabled'].append(['cherrier_r2_fire_system']); ch = True; fait.add('tableau')
        if ch: ecrire(f, D)
    assert fait == {'caisse', 'cabine', 'tableau'}, fait; print('securite posee')
if __name__ == '__main__': poser(sys.argv[1])
