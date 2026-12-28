# JBeam des panneaux exterieurs, calque sur les pieces officielles (architecture, raideurs, plis, ruptures), points poses sur NOS modeles.
#   python Outils/ext_jbeam.py   -> 3D/montage_ext/vivace_rally2_panels.jbeam (jamais dans Mod/ ; essai par ext_jbeam_controle.py)
import os, sys, json, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, dessous_jeu as DJ
R = os.path.join(I, '..'); OFF = jb.load_parts([os.path.join(R, 'Voiture du jeu')]); MOD = jb.load_parts([os.path.join(R, 'Mod')]); SORTIE = os.path.join(R, '3D', 'montage_ext'); PRE = 'cherrier_rally2_'
Z = {}; [Z.setdefault(k.split('|')[0], []).append(z[k].reshape(-1, 3, 3).astype(float)) for z in (np.load(os.path.join(R, '3D', f)) for f in ('ext_pieces.npz', 'ext_elargisseur.npz')) for k in z.files if k.endswith('|p') and len(z[k])]; Z = {k: np.concatenate(v) for k, v in Z.items()}
# maillage du jeu -> morceaux de nos fichiers (l'export .dae suivra cette table)
MESH = {}
def maille(nom, *src, filtre=None): MESH[PRE + nom] = (src, filtre); return PRE + nom
def tris(nom): src, f = MESH[nom]; T = np.concatenate([Z[s] for s in src]); return T[f(T.mean(1))] if f else T
BA = np.array([(i/8, j/8, 1 - (i + j)/8) for i in range(9) for j in range(9 - i)])
def proche(p, T):                                                                        # point du modele le plus pres (triangles decoupes en 36, puis affine)
    p = np.array(p, float); k = np.argsort(np.linalg.norm(T - p, axis=2).min(1))[:400]; q = np.einsum('ij,tjk->tik', BA, T[k]).reshape(-1, 3); return q[np.linalg.norm(q - p, axis=1).argmin()]
droite = lambda n: n[:len(n.rstrip('l'))] + 'r'*(len(n) - len(n.rstrip('l'))) if n.endswith('l') else n
def deux(L): return L + [[droite(x) if isinstance(x, str) else x for x in q] for q in L]
def piece(src, nom, val, k=1.):                                                          # copie d'une piece officielle ; masse ET raideur baissent ensemble
    d = copy.deepcopy(OFF[src]); [d.pop(c, None) for c in ('_file', '_off')]; d['information'] = {'authors': 'Raceware', 'name': nom, 'value': val}
    if k != 1:
        for sec, cles, n in (('nodes', ('nodeWeight',), 3), ('beams', ('beamSpring', 'beamDamp', 'beamLimitSpring', 'beamLimitDamp'), 1)):
            for r in d.get(sec, [])[1:]:
                for x in ([r] if isinstance(r, dict) else [y for y in r if isinstance(y, dict)]):
                    for c in cles:
                        if isinstance(x.get(c), float): x[c] = round(x[c]*k, n)
    return d
def corps(d, *L): d['flexbodies'] = [['mesh', '[group]:', 'nonFlexMaterials']] + [[m, [g] if isinstance(g, str) else g] for m, g in L]
def slots(d, *L): d['slots2'] = [['name', 'allowTypes', 'denyTypes', 'default', 'description']] + [[n, [n], [], x, t] for n, x, t in L]
ECART = []
def pose(d, C, noms, cotes='lr', maxi=.09, rentre=0.):                                              # {point gauche: cible} : pose sur la surface de nos modeles
    T = np.concatenate([tris(n) for n in noms])
    for n, c in C.items():
        for s in cotes if n.endswith('l') else 'l':
            m = n if s == 'l' else droite(n); q = np.array(c, float)*[1 if s == 'l' else -1, 1, 1]; p = proche(q, T); e = np.linalg.norm(p - q); ECART.append((e, d['information']['name'], m)); r = [x for x in d['nodes'][1:] if isinstance(x, list) and x[0] == m]; assert r, m
            if e > maxi: print('   !! %s a %.0f mm du modele' % (m, e*1000))
            r[0][1:4] = [round(float(p[0] - np.sign(p[0])*rentre), 3), *[round(float(v), 3) for v in p[1:]]]
def noeuds(d): return {r[0]: np.array(r[1:4]) for r in d.get('nodes', [])[1:] if isinstance(r, list)}
FIN = [{'breakGroup': ''}, {'optional': False}, {'beamPrecompression': 1., 'beamType': '|NORMAL', 'beamLongBound': 1., 'beamShortBound': 1.}, {'deformLimitExpansion': 1.2}]
def tri_dehors(d, L, dehors):                                                            # sens du jeu : normale (b-a)x(c-a) vers l'exterieur, verifie sur les pieces officielles
    N = noeuds(d); o = []
    for q in L:
        a, b, c = (N[x] for x in q[:3]); n = np.cross(b - a, c - a); s = np.array(dehors(a + b + c)); o.append(q if n @ s*SENS > 0 else [q[1], q[0], q[2], *q[3:]])
    return o
def sens():                                                                              # convention lue sur l'elargisseur officiel (face vers +x)
    d = OFF['vivace_fenderflare_RL_race']; N = noeuds(d); t = [q for q in d['triangles'][1:] if isinstance(q, list)]; s = [np.cross(N[q[1]] - N[q[0]], N[q[2]] - N[q[0]])[0] for q in t]; print('sens officiel des triangles (x) :', np.sign(s)); return np.sign(np.sum(s))
SENS = sens(); D = {}; PORTE = float(os.environ.get('PORTE', 114))    # appui du dessous arriere : cale pour garder les 305 N a l'arriere (150 km/h) de la voiture actuelle, le notre est plus court
# ---------------------------------------------------------------- pare-chocs avant : architecture du pare-chocs rallye du jeu, levre et bas a nous
m = maille('bumper_F', 'tole_bumper_wide_F', 'tole_bumper_skirt_a_F'); fl = [maille('bumper_flare_F' + c, 'parechocs_' + c) for c in 'LR']
d = piece('vivace_bumper_F_rally', 'Rally2 Works Front Bumper', 4200, .62); corps(d, (m, 'vivace_bumper_F'), (fl[0], 'vivace_bumperflare_FL'), (fl[1], 'vivace_bumperflare_FR'))
slots(d, ('vivace_grille_wide', 'vivace_grille_wide_works_rally2_grey', 'Front Grille'), ('vivace_licenseplate_F_wide', '', 'Front License Plate'))
peau = maille('_bumper_F_skin', 'tole_bumper_wide_F', 'tole_bumper_skirt_a_F')
pose(d, {'fb1': (0, -2.117, .765), 'fb1l': (.43, -2.059, .746), 'fb1ll': (.85, -1.755, .68), 'fb2': (0, -2.22, .547), 'fb2l': (.504, -2.09, .547), 'fb3': (0, -2.22, .21), 'fb3l': (.515, -2.16, .21), 'fb3ll': (.77, -1.98, .21), 'fb3lll': (.89, -1.80, .22), 'fff9l': (.70, -1.99, .44)}, [peau])
pose(d, {'fb2ll': (.798, -1.881, .545), 'fb2lll': (.905, -1.715, .60)}, [peau], rentre=.045)      # points sous le pied de l'elargisseur : 3 cm en retrait, sinon contact permanent
pose(d, {'fff10l': (.90, -1.86, .42), 'fff11l': (.90, -1.645, .705), 'fff12l': (.974, -1.755, .25), 'fff13l': (.975, -1.65, .64)}, fl); D['vivace_bumper_F_works_rally2'] = d
# lame avant : piece a part (J6, essai du 28/12/2026), dix points a elle. Deux groupes de casse, gauche et droite : un cote lache, l'autre tient, elle pend et traine. Attaches trois fois plus faibles que celles du pare-chocs
LG = PRE + 'splitter'; d['flexbodies'].append([maille('splitter', 'lame0_C'), [LG]]); LN = {'spl1': (0, -2.225, .163), 'spl1l': (.50, -2.185, .160), 'spl1ll': (.85, -1.93, .160), 'spl2l': (.34, -2.045, .160), 'spl2ll': (.72, -1.85, .158)}
i = next(i for i, r in enumerate(d['nodes']) if isinstance(r, dict) and r.get('group') == ''); d['nodes'][i:i] = [{'group': LG}, {'nodeWeight': .25}, {'frictionCoef': .5}, ['spl1', *LN['spl1']], *[[n if s > 0 else droite(n), s*p[0], *p[1:]] for n, p in LN.items() if n != 'spl1' for s in (1, -1)], {'collision': False}, {'selfCollision': False}, ['splrig', 0, -1.98, .300], {'collision': True}, {'selfCollision': True}, {'frictionCoef': .8}]
lf = lambda L: [q for i_, q in enumerate(deux(L)) if q not in deux(L)[:i_]]
d['beams'] += [{'optional': False}, {'breakGroup': ''}, {'beamPrecompression': 1., 'beamType': '|NORMAL', 'beamLongBound': 1., 'beamShortBound': 1.}, {'beamSpring': 61000, 'beamDamp': 20}, {'beamDeform': 6000, 'beamStrength': 40000}, {'deformLimitExpansion': 1.2}, *lf([['spl1', 'spl1l'], ['spl1l', 'spl1ll'], ['spl1ll', 'spl2ll'], ['spl2ll', 'spl2l'], ['spl1l', 'spl2l'], ['spl1l', 'spl2ll'], ['spl1', 'spl2l']]), ['spl2l', 'spl2r'],
    {'deformLimitExpansion': ''}, {'beamSpring': 16000, 'beamDamp': 40}, {'beamDeform': 700, 'beamStrength': 40000}, *lf([['spl1ll', 'spl2l'], ['spl1', 'spl1ll'], ['splrig', 'spl1'], ['splrig', 'spl1l'], ['splrig', 'spl1ll'], ['splrig', 'spl2l'], ['splrig', 'spl2ll']]),
    {'beamSpring': 81000, 'beamDamp': 20}, {'beamDeform': 1500, 'beamStrength': 3800}, *[x for c in 'LR' for x in ({'breakGroup': 'splitter_F' + c}, *[[droite(y) if c == 'R' else y for y in q] for q in (['spl1l', 'fb3l'], ['spl1l', 'fb3ll'], ['spl1l', 'fb2l'], ['spl1ll', 'fb3ll'], ['spl1ll', 'fb3lll'], ['spl1ll', 'fb2ll'], ['spl2l', 'fb3l'], ['spl2l', 'fb4l'], ['spl2ll', 'fb3ll'], ['spl2ll', 'fb4l'])])], *FIN]
d['triangles'] += [{'groundModel': 'plastic'}, {'dragCoef': 0}, {'group': LG}, *tri_dehors(d, lf([['spl1', 'spl1l', 'spl2l'], ['spl1l', 'spl2ll', 'spl2l'], ['spl1l', 'spl1ll', 'spl2ll']]) + [['spl1', 'spl2l', 'spl2r']], lambda s: (0, 0, -1)), {'group': ''}]
# ---------------------------------------------------------------- ailes avant
for c, s in (('L', 'l'), ('R', 'r')):
    a, b = maille('fender_F' + c, 'tole_fender_cut_F' + c), maille('fender_flare_F' + c, 'aile_' + c); n = 'vivace_fender_F%s_race' % c; d = piece(n, 'Rally2 Works Front %s Fender' % ('Left' if c == 'L' else 'Right'), 900, .75); corps(d, (a, 'vivace_fender_F' + c), (b, 'vivace_fenderflare_F' + c))
    C = {'fff1l': (.91, -1.60, .765), 'fff2l': (.90, -1.30, .855), 'fff3l': (.905, -.862, .845), 'fff4l': (.975, -1.60, .70), 'fff5l': (.975, -1.30, .765), 'fff6l': (.972, -.90, .584), 'fff7l': (.972, -.90, .30)}
    pose(d, C, [b], 'l' if c == 'L' else 'r') if c == 'L' else pose(d, {droite(k): (-v[0], *v[1:]) for k, v in C.items()}, [b]); [d['triangles'].__setitem__(i_, [{'fff5' + s: 'fff3' + s}.get(x, x) for x in q_]) for i_, q_ in enumerate(d['triangles']) if isinstance(q_, list) and set(q_[:3]) == {'fff5' + s, 'fff6' + s, 'fff7' + s}]; T = json.dumps(d['beams']); d['beams'] = json.loads(T.replace('fender_c_R', 'fender_c_L')) if c == 'L' else d['beams']; D['vivace_fender_F%s_works_rally2' % c] = d   # le jeu met fender_c_R dans l'aile gauche : la casse d'un cote lachait l'autre
# ---------------------------------------------------------------- bas de caisse et portees de chandelle
for c in 'LR':
    a, b = maille('sill_' + c, 'bas_caisse_' + c), maille('jack_points_' + c, 'levage0_' + c); d = piece('vivace_sideskirt_%s_race' % c, 'Rally2 Works %s Sill Cover' % ('Left' if c == 'L' else 'Right'), 520, .6); corps(d, (a, 'vivace_sideskirt_' + c), (b, 'vivace_body'))
    C = {'sk1l': (.84, -.90, .195), 'sk1ll': (.905, -.834, .27), 'sk1lll': (.895, -.90, .47), 'sk2l': (.84, -.30, .195), 'sk2ll': (.905, -.30, .28), 'sk3l': (.84, .30, .195), 'sk3ll': (.905, .30, .285), 'sk4l': (.84, .89, .195), 'sk4ll': (.89, .62, .29), 'sk4lll': (.89, .905, .32)}
    pose(d, C if c == 'L' else {droite(k): (-v[0], *v[1:]) for k, v in C.items()}, [a], 'l'); D['vivace_sideskirt_%s_works_rally2' % c] = d
# ---------------------------------------------------------------- custodes : tole recoupee, fond noir du passage de roue
q_, e_ = maille('quarterpanels', 'tole_quarterpanels_cut'), maille('wheelhouse_rear', 'ecran_L', 'ecran_R'); d = piece('vivace_quarterpanels_race', 'Rally2 Works Quarter Panels', 2250); corps(d, (q_, 'vivace_body'), (e_, 'vivace_body')); [r.__setitem__(3, 'vivace_fenderflare_R%s_works_rally2' % r[0][-6]) for r in d['slots2'][1:] if 'fenderflare' in r[0]]; D['vivace_quarterpanels_works_rally2'] = d
# ---------------------------------------------------------------- elargisseurs arriere : tout est fixe sur la caisse (la porte est recoupee devant). 13 points, comme les deux pieces du jeu reunies
NF = {'ffr1l': (.950, 1.795, .797), 'ffr2l': (.905, 1.46, .845), 'ffr3l': (.905, 1.22, .838), 'ffr4l': (.970, 1.605, .715), 'ffr5l': (.975, 1.42, .742), 'ffr6l': (.90, .895, .48), 'ffr8l': (.975, 1.15, .712), 'ffr9l': (.975, 1.02, .635), 'ffr10l': (.905, .45, .27), 'ffr11l': (.974, .932, .42), 'ffr12l': (.97, .925, .245)}; INT = {'ffr7l': (.764, 1.62, .60), 'ffr13l': (.764, .88, .56)}
def b(*L): return [['ffr%sl' % x if isinstance(x, int) else x for x in q] for q in L]
def flare(c):
    cote = c == 'L'; a = maille('fender_flare_R' + c, 'bas_porte_' + c, 'cadre_' + c, 'arriere_' + c); g = 'vivace_fenderflare_R' + c; k = .6; f = (lambda L: L) if cote else (lambda L: [[droite(x) for x in q] for q in L]); G = lambda n: {'breakGroup': 'fenderflare_%s_R%s' % (n, c)}
    d = {'information': {'authors': 'Raceware', 'name': 'Rally2 Works Rear %s Fender Flare' % ('Left' if cote else 'Right'), 'value': 780}, 'slotType': 'vivace_fenderflare_R%s_race' % c}; slots(d, ('vivace_mudflap_R' + c, '', 'Rear %s Mud Flap' % ('Left' if cote else 'Right'))); corps(d, (a, g))
    N = lambda C: [[n if cote else droite(n), p[0]*(1 if cote else -1), *p[1:]] for n, p in C.items()]
    d['nodes'] = [['id', 'posX', 'posY', 'posZ'], {'nodeMaterial': '|NM_PLASTIC'}, {'frictionCoef': .5}, {'collision': True}, {'selfCollision': True}, {'group': g}, {'nodeWeight': round(.7*k, 3)}, *N({a_: p for a_, p in NF.items() if a_ not in ('ffr6l', 'ffr10l')}), {'selfCollision': False}, *N({a_: NF[a_] for a_ in ('ffr6l', 'ffr10l')}), {'collision': False}, *N(INT), {'group': ''}]
    pose(d, dict(NF) if cote else {droite(n): (-p[0], *p[1:]) for n, p in NF.items()}, [a], 'l')
    d['beams'] = [['id1:', 'id2:'], {'beamType': '|NORMAL', 'beamLongBound': 1., 'beamShortBound': 1.}, {'beamSpring': 501000*k, 'beamDamp': 12}, {'beamDeform': 11100, 'beamStrength': 182500}, {'deformLimitExpansion': 1.2},   # forme
        *f(b((1, 2), (2, 3), (4, 5), (5, 8), (8, 9), (9, 11), (11, 12), (12, 10), (3, 6), (6, 11), (1, 4), (2, 5), (3, 8), (6, 9), (6, 12), (6, 10))), {'beamDeform': 7100, 'beamStrength': 62500}, {'deformLimitExpansion': ''},   # croisements
        *f(b((1, 5), (2, 4), (2, 8), (3, 5), (3, 9), (11, 10))), {'beamDeform': 2100, 'beamStrength': 62500},   # raidisseurs
        *f(b((5, 9), (8, 11), (1, 3), (9, 12), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 8), (13, 3), (13, 6), (13, 8), (13, 9), (13, 11), (13, 12), (13, 10), (7, 13))), {'beamSpring': 401000*k, 'beamDamp': 12}, {'beamDeform': 6100, 'beamStrength': 9800}, G('a'),   # attaches
        *f(b((3, 'q7l'), (3, 'q4l'), (3, 'q1l'), (3, 'r3ll'), (2, 'q7l'), (2, 'q1l'), (2, 'r3ll'), (8, 'q7l'), (8, 'q4l'))), G('b'), *f(b((1, 'q6l'), (1, 'q5l'), (1, 'q2l'), (1, 'r4ll'), (2, 'q5l'), (2, 'q2l'), (4, 'q6l'), (4, 'q5l'), (5, 'q5l'), (5, 'q7l'))), G('c'),
        *f(b((6, 'f9ll'), (6, 'q4l'), (6, 'f8ll'), (9, 'q4l'), (9, 'f9ll'), (11, 'f9ll'), (11, 'f4ll'), (12, 'f4ll'), (12, 'f9ll'), (10, 'f3ll'), (10, 'f8ll'), (10, 'f4ll'))), {'optional': True}, {'beamDeform': 1600, 'beamStrength': 4200}, {'breakGroup': 'rearbumper_b_' + c}, *f(b((4, 'rb7l'), (4, 'rb1lll'), (1, 'rb4l'), (1, 'rb7l'))), {'optional': False},
        {'beamType': '|SUPPORT', 'beamLongBound': 1.}, {'beamSpring': 301000*k, 'beamDamp': 18}, {'beamDeform': 9000, 'beamStrength': 125000}, {'breakGroup': 'fenderflare_R%s_supportBeams' % c}, *f(b((1, 'r4ll'), (4, 'r4ll'), (2, 'r3ll'), (5, 'r3ll'), (3, 'f9l'), (8, 'f9l'), (9, 'f9l'), (6, 'f9l'), (11, 'f4l'), (12, 'f4l'), (10, 'f3l'))), *FIN]
    d['triangles'] = [['id1:', 'id2:', 'id3:'], {'groundModel': 'plastic'}, {'group': g}, {'dragCoef': 42.5}, *tri_dehors(d, f(b((1, 2, 4), (2, 5, 4), (2, 3, 5), (3, 8, 5), (3, 9, 8), (6, 11, 9), (6, 12, 11))), lambda s: (np.sign(s[0]), 0, .25)), {'group': ''}]; return d
for c in 'LR': D['vivace_fenderflare_R%s_works_rally2' % c] = flare(c)
# ---------------------------------------------------------------- pare-chocs arriere : une seule piece avec les flancs derriere les roues
m = maille('bumper_R', 'parechocs_ar_vivace', 'bouclier0_C', 'bouclier1_C', 'bas_arriere0_C', 'bas_arriere1_C', 'flanc_L', 'flanc_R', 'joint_L', 'joint_R'); d = piece('vivace_bumper_R_race', 'Rally2 Works Rear Bumper', 3400, .62); corps(d, (m, 'vivace_bumper_R'))
i = next(i for i, r in enumerate(d['nodes']) if isinstance(r, list) and r[0] == 'rb6r'); d['nodes'][i:i] = [['rb7r', -.97, 1.73, .73], ['rb7l', .97, 1.73, .73], ['rb8r', -.97, 1.737, .45], ['rb8l', .97, 1.737, .45], ['rb9r', -.95, 1.83, .60], ['rb9l', .95, 1.83, .60]]
pose(d, {'rb1': (0, 2.086, .68), 'rb1l': (.459, 2.052, .68), 'rb1ll': (.763, 1.918, .68), 'rb1lll': (.970, 1.712, .55), 'rb2': (0, 2.127, .502), 'rb2l': (.459, 2.079, .502), 'rb2ll': (.787, 1.946, .502), 'rb3': (0, 2.07, .26), 'rb3l': (.446, 2.04, .26), 'rb3ll': (.74, 1.92, .26), 'rb3lll': (.886, 1.735, .25), 'rb4l': (.725, 1.931, .8), 'rb7l': (.970, 1.685, .665), 'rb8l': (.968, 1.735, .415), 'rb9l': (.948, 1.838, .60)}, [m]); pose(d, {'rb6': (0, 1.93, .205), 'rb6l': (.33, 1.93, .205)}, [m])
# attaches : environ la moitie de celles du jeu (J7, essai du 28/12/2026 : « en vrai ca s'arrache en 5 secondes »), rupture au moins 2,5 fois au-dessus du pli
FAIBLE = {(4750, 12500): (2400, 6200), (2750, 8500): (1600, 4200), (2150, 12500): (1400, 4800)}
for r_ in d['beams'][1:]:
    if isinstance(r_, dict) and (r_.get('beamDeform'), r_.get('beamStrength')) in FAIBLE: r_['beamDeform'], r_['beamStrength'] = FAIBLE[r_['beamDeform'], r_['beamStrength']]
sp = {'beamSpring': round(101000*.62), 'beamDamp': 31}; at = {'beamSpring': round(301000*.62), 'beamDamp': 12.4}
d['beams'] += [dict(sp), {'beamDeform': 20000, 'beamStrength': 59000}, *deux([['rb7l', 'rb1lll'], ['rb7l', 'rb4l'], ['rb7l', 'rb1ll'], ['rb8l', 'rb1lll'], ['rb8l', 'rb3lll'], ['rb8l', 'rb2ll'], ['rb9l', 'rb1lll'], ['rb9l', 'rb7l'], ['rb9l', 'rb8l'], ['rb9l', 'rb1ll'], ['rb9l', 'rb2ll'], ['rb9l', 'rb4l']]), {'deformLimitExpansion': ''}, {'beamDeform': 9750, 'beamStrength': 59000}, *deux([['rb8l', 'rb3ll'], ['rb8l', 'rb1ll'], ['rb7l', 'rb2ll']]), {'beamSpring': 7440, 'beamDamp': 93}, {'beamDeform': 1500, 'beamStrength': 'FLT_MAX'}, *deux([['rb5l', 'rb7l'], ['rb5l', 'rb8l'], ['rb7l', 'rb8l'], ['rb5l', 'rb9l']]),
    dict(at), {'beamDeform': 1600, 'beamStrength': 4200}, *[x for c in 'LR' for x in ({'breakGroup': 'rearbumper_b_' + c}, *[[droite(y) if c == 'R' else y for y in q] for q in (['rb7l', 'q6l'], ['rb7l', 'q5l'], ['rb8l', 'q6l'])])], *FIN]
dehors = lambda s: (s[0], (s[1]/3 - 1.3)*3, 0)
T = [r for r in d['triangles'] if not (isinstance(r, list) and set(r[:3]) in ({'rb2ll', 'rb1lll', 'rb3lll'}, {'rb2rr', 'rb1rrr', 'rb3rrr'}, {'rb1lll', 'rb2ll', 'rb1ll'}, {'rb1rrr', 'rb2rr', 'rb1rr'}))]; i = next(i for i, r in enumerate(T) if isinstance(r, dict) and r.get('dragCoef') == 5); T[i:i] = tri_dehors(d, deux([['rb1lll', 'rb8l', 'rb9l'], ['rb8l', 'rb2ll', 'rb9l'], ['rb8l', 'rb3lll', 'rb2ll'], ['rb7l', 'rb1lll', 'rb9l'], ['rb9l', 'rb2ll', 'rb1ll'], ['rb7l', 'rb9l', 'rb4l'], ['rb9l', 'rb1ll', 'rb4l']]), dehors); [x.__setitem__('liftCoef', PORTE) for r in T if isinstance(r, list) for x in r if isinstance(x, dict) and 'liftCoef' in x]; d['triangles'] = T; D['vivace_bumper_R_works_rally2'] = d
# ---------------------------------------------------------------- portes arriere recoupees, avec leur morceau d'elargisseur
for c in 'LR':
    a = maille('door_R' + c, 'tole_door_R' + c, 'porte_' + c); s_ = maille('_door_skin_R' + c, 'tole_door_R' + c); g = 'vivace_door_R' + c; d = piece(g, 'Rally2 Works Rear %s Door' % ('Left' if c == 'L' else 'Right'), 1100); corps(d, (a, g)); d['slots2'] = [r for r in d['slots2'] if 'fenderflare' not in r[0]]
    C = {'d16l': (.885, .805, .334), 'd19l': (.895, .972, .72)}; n = 'l' if c == 'L' else 'r'; have = noeuds(d); pose(d, C if c == 'L' else {droite(k): (-v[0], *v[1:]) for k, v in C.items()}, [s_], 'l'); s = (lambda x: x) if c == 'L' else droite
    # butee de porte : le bord recoupe s'appuie sur le montant fixe (poutres en compression seule, comme les appuis du jeu)
    d['beams'] += [{'beamType': '|SUPPORT', 'beamPrecompression': 1., 'beamLongBound': 12.}, {'beamSpring': 901000, 'beamDamp': 50}, {'beamDeform': 5000, 'beamStrength': 100000}, {'breakGroup': 'door_R%s_supportBeams' % c}, *[[s(x), s(y)] for x, y in (('d19l', 'f9l'), ('d16l', 'f9l'), ('d22l', 'r3ll'), ('d22l', 'f9l'))], *FIN]; D['vivace_door_R%s_works_rally2' % c] = d
# ---------------------------------------------------------------- vitres de portes en polycarbonate : pas d'eclats de verre
AVANT = lambda P: P[:, 1] < .26
for c in 'LR':
    for p, f in (('F', AVANT), ('R', lambda P: ~AVANT(P))): n = p + c; d = piece('vivace_doorglass_%s_lightweight' % n, 'Rally2 Works Polycarbonate %s %s Door Window' % ({'F': 'Front', 'R': 'Rear'}[p], {'L': 'Left', 'R': 'Right'}[c]), 420, .7); corps(d, (maille('window_' + n, 'vitres0_' + c, filtre=f), 'vivace_door_' + n), *([(PRE + 'crew_' + n, 'vivace_door_' + n)] if p == 'R' else [])); D['vivace_doorglass_%s_works_rally2' % n] = d
# ---------------------------------------------------------------- retroviseurs : portes par la PORTE avant (ils s'ouvrent avec elle), cache sur l'ancien emplacement
AVR = lambda P: P[:, 1] < -.575
for c, s in (('L', 1), ('R', -1)):
    k = {'L': 'retros0_L', 'R': 'retros1_R'}[c]; mi = np.load(os.path.join(R, '3D', 'ext_pieces.npz'))[k + '|miroir|p'].reshape(-1, 3); o = (mi.min(0) + mi.max(0))/2; o0 = np.array((s*.850, -.609, .982)); n = 'l' if s > 0 else 'r'; g = 'cherrier_rally2_mirror_' + c
    P = {'wmi1': (s*.886, -.601, .928), 'wmi2': (s*.825, -.606, 1.030), 'wmi3': (s*.823, -.609, .928), 'wmi4': (s*.829, -.740, .946)}; PO = [x + n for x in ('d7', 'd8', 'd5')]
    d = {'information': {'authors': 'Raceware', 'name': 'Rally2 Works %s Mirror' % ('Left' if s > 0 else 'Right'), 'value': 480}, 'slotType': 'vivace_mirror_' + c}; me = maille('mirror_' + c, k, filtre=lambda P: ~AVR(P)); corps(d, (me, g)); q = OFF['vivace_mirror_%s_race' % c]['mirrors']; r = copy.deepcopy(q[1]); t = {'%smi%d%s' % (a_, i_, n): 'wmi%d%s' % (i_, n) for a_ in 'lr' for i_ in (1, 2, 3, 4)}; d['mirrors'] = [q[0], [me] + [t[x] for x in r[1:4]] + r[4:]]
    d['nodes'] = [['id', 'posX', 'posY', 'posZ'], {'selfCollision': False}, {'collision': True}, {'frictionCoef': 1}, {'nodeMaterial': '|NM_PLASTIC'}, {'group': g}, {'nodeWeight': .2}, *[[a_ + n, *[round(float(v), 3) for v in np.array(p) + o - o0]] for a_, p in P.items()], {'group': ''}]
    off = OFF['vivace_mirror_%s_race' % c]
    # les noms droits et gauches du jeu ne designent pas le meme coin : positions relues dans la piece officielle
    on = noeuds(off); inv = {v: k_ for k_, v in t.items() if k_ in on}; [x.__setitem__(slice(1, 4), [round(float(v), 3) for v in on[inv[x[0]]] + o - o0]) for x in d['nodes'][1:] if isinstance(x, list)]
    W = ['wmi%d%s' % (i_, n) for i_ in (1, 2, 3, 4)]; d['beams'] = [['id1:', 'id2:'], {'beamType': '|NORMAL', 'beamLongBound': 1., 'beamShortBound': 1.}, {'beamSpring': 501000, 'beamDamp': 20}, {'beamDeform': 9100, 'beamStrength': 62500}, {'deformLimitExpansion': 1.2}, *[[W[a_], W[b_]] for a_ in range(4) for b_ in range(a_)], {'deformLimitExpansion': ''}, {'beamDeform': 3100, 'beamStrength': 5800}, {'beamSpring': 301000, 'beamDamp': 20}, {'breakGroup': 'mirror_%s_works' % c}, *[[w, x] for w in W for x in PO], *FIN]
    T = [r for r in off['triangles']]; d['triangles'] = json.loads(json.dumps(T)); [r.__setitem__(j, t[r[j]]) for r in d['triangles'][1:] if isinstance(r, list) for j in range(3)]; [r.update(group=g) for r in d['triangles'][1:] if isinstance(r, dict) and r.get('group')]; D['vivace_mirror_%s_works_rally2' % c] = d
    d = piece('vivace_quarterglass_F%s_blank' % c, 'Rally2 Works %s Mirror Blanking Plate' % ('Left' if s > 0 else 'Right'), 90); d.pop('slots2'); corps(d, (maille('mirror_blank_' + c, k, filtre=AVR), 'vivace_body')); D['vivace_quarterglass_F%s_works_rally2' % c] = d
# ---------------------------------------------------------------- prise d'air de toit, capot, hayon
m = maille('roof_vent', 'toit0_C'); d = piece('vivace_roofscoop', 'Rally2 Works Roof Vent', 380, .7); corps(d, (m, 'vivace_roofscoop')); pose(d, {'rfs1l': (.135, .10, 1.440), 'rfs2l': (.135, -.27, 1.425), 'rfs3l': (.150, -.340, 1.378)}, [m]); D['vivace_roofscoop_works_rally2'] = d
d = piece('vivace_hood_alt', 'Rally2 Works Vented Hood', 1500); d['slots2'] = copy.deepcopy(OFF['vivace_hood_alt']['slots2']); corps(d, (maille('hood', 'capot', 'sorties0_L', 'sorties0_R'), 'vivace_hood'), (maille('hood_latches', 'attaches0_L', 'attaches0_R'), 'vivace_hood')); import ext_attaches; D['vivace_hood_works_rally2'] = ext_attaches.capot(d, ext_attaches.maillages()[1])          # attaches cliquables (J5) : session Rampe, modeles et touches livres dans 3D/montage_rampe
d = copy.deepcopy(MOD['vivace_tailgate_rally2']); d.pop('_file', 0); d['information'] = {**d['information'], 'name': 'Rally2 Works Tailgate'}; d['flexbodies'].append([maille('tailgate_latches', 'attaches1_L', 'attaches1_R'), ['vivace_tailgate']]); D['vivace_tailgate_works_rally2'] = d
# ce qu'il faut changer dans les configurations (a transmettre, rien n'est touche ici)
PC = {'vivace_bumper_F': 'vivace_bumper_F_works_rally2', 'vivace_grille_wide': 'vivace_grille_wide_works_rally2_grey', 'vivace_bumper_R': 'vivace_bumper_R_works_rally2', 'vivace_quarterpanels': 'vivace_quarterpanels_works_rally2', 'vivace_roofscoop': 'vivace_roofscoop_works_rally2', 'vivace_hood': 'vivace_hood_works_rally2', 'vivace_tailgate': 'vivace_tailgate_works_rally2', 'vivace_spoiler': 'vivace_spoiler_works_rally2'}
for c in 'LR': PC.update({'vivace_fender_F' + c: 'vivace_fender_F%s_works_rally2' % c, 'vivace_sideskirt_' + c: 'vivace_sideskirt_%s_works_rally2' % c, 'vivace_fenderflare_R%s_race' % c: 'vivace_fenderflare_R%s_works_rally2' % c, 'vivace_fenderflare_R%s_race_door' % c: '', 'vivace_door_R' + c: 'vivace_door_R%s_works_rally2' % c, 'vivace_mirror_%s_race' % c: '', 'vivace_mirror_' + c: 'vivace_mirror_%s_works_rally2' % c, 'vivace_quarterglass_F' + c: 'vivace_quarterglass_F%s_works_rally2' % c, 'vivace_doorglass_F' + c: 'vivace_doorglass_F%s_works_rally2' % c, 'vivace_doorglass_R' + c: 'vivace_doorglass_R%s_works_rally2' % c})
MESH = {k: v for k, v in MESH.items() if not k.startswith(PRE + '_') and k != PRE + 'hood_latches'}      # attaches du capot : modeles cliquables dans 3D/montage_rampe
if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); L = ['{']
    for n, d in D.items():
        L.append('"%s": {' % n)
        for c, v in DJ.net(d).items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
        L.append('},')
    open(SORTIE + '/vivace_rally2_panels.jbeam', 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n'); json.dump(PC, open(SORTIE + '/configuration.json', 'w'), indent=1)
    ECART.sort(reverse=True); print(len(D), 'pieces,', len(MESH), 'maillages ; points les plus loin de leur cible :', [(n, '%.0f mm' % (e*1000)) for e, _, n in ECART[:10]]); print({k: len(tris(k)) for k in MESH}, sum(len(tris(k)) for k in MESH))
