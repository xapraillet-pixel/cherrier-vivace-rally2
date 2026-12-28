# Cherrier Vivace Rally2 - fabrique les pieces jbeam et les configurations a partir des fichiers officiels du jeu.
#   python Outils/gen_rally2.py [zip vivace du jeu]
#   python Outils/gen_rally2.py --3d D:/rallye2_montage/option3d     les memes fichiers, branches sur nos pieces 3D, dans CE dossier : Mod/ n'est pas touche
# Regle : on ne modifie jamais une piece du jeu, on en ajoute (suffixe _rally2) dans les memes emplacements.
#   python Outils/gen_rally2.py --rally1 D:/rallye2_montage/rally1    la meme chose avec le kit Rally1 2027 en plus (2 configurations). Les deux options ensemble : donner le meme dossier
import sys, os, json, math, zipfile, copy, ast, glob
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import jb
ARG = sys.argv[1:]
def option(nom):
    if nom not in ARG: return None
    k = ARG.index(nom); d = ARG[k + 1] if len(ARG) > k + 1 and ARG[k + 1][:2] != '--' else sys.exit(nom + ' : donner le dossier de sortie'); del ARG[k:k + 2]
    if os.path.normcase(os.path.abspath(d)).startswith(os.path.normcase(os.path.normpath(os.path.join(ICI, '..')))): sys.exit(nom + ' : choisir un dossier hors du projet')
    return d
OPT3D, KIT = option('--3d'), option('--rally1')
if OPT3D and KIT and os.path.abspath(OPT3D) != os.path.abspath(KIT): sys.exit('--3d et --rally1 ensemble : donner le meme dossier')
AILLEURS = OPT3D or KIT
ZIP = ARG[0] if ARG else r'D:/BeamNG.drive/content/vehicles/vivace.zip'
MOD = os.path.normpath(os.path.join(ICI, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace')); OUT = os.path.join(AILLEURS, 'vehicles', 'vivace') if AILLEURS else MOD
# ---- option 3D, eteinte par defaut. Une piece 3D de plus = une ligne dans PIECES_3D ; ses remplacements de maillages = une liste CH dans un fichier de BRANCHEMENTS_3D, tenue par la session qui modelise
PIECES_3D = {'vivace_body': 'vivace_body_rally2', 'vivace_radiator': 'vivace_radiator_rally2', 'vivace_strut_bar': 'vivace_enginebay_rally2', 'vivace_dash': 'vivace_dash_works_rally2', 'vivace_transfer_case': 'vivace_transfer_case_AWD_rally2',
             'vivace_steer': 'vivace_steer_rally2', 'vivace_shifter_race': 'vivace_shifter_race_rally2', 'vivace_handbrake_race': 'vivace_handbrake_race_rally2', **{'vivace_doorpanel_' + k: 'vivace_doorpanel_%s_rally2' % k for k in ('FR', 'FL', 'RR', 'RL')},
             'vivace_seat_FR': 'vivace_race_seat_FR_rally2', 'vivace_seat_FL': 'vivace_race_seat_FL_rally2', 'race_seat_FR': 'cherrier_rally2_race_seat', 'race_seat_FL': 'cherrier_rally2_race_seat', 'vivace_seats_R': 'vivace_rollcage_works_rally2',
             'cherrier_rally2_cabin_kit': 'cherrier_rally2_cabin_kit', 'cherrier_rally2_tools': 'cherrier_rally2_tools'}
REGLAGES_3D = {'$r2_screen': 3.}     # ecran en mode speciale au depart : la cartographie moteur suit ce mode
BRANCHEMENTS_3D = ['baie_branchement.py']
os.makedirs(OUT, exist_ok=True)
Z = zipfile.ZipFile(ZIP); P = {}
for f in Z.namelist():
    if f.endswith('.jbeam'):
        for k, v in jb.parse(Z.read(f).decode('utf8', 'replace')).items():
            if isinstance(v, dict): P[k] = v
AUTEUR = 'Raceware (from BeamNG parts)'
def nombre(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    if isinstance(o, dict): return {k: nombre(v) for k, v in o.items()}
    if isinstance(o, list): return [nombre(v) for v in o]
    return o
def piece(src, nom, valeur=None):
    d = copy.deepcopy(P[src]); inf = d.setdefault('information', {}); inf['authors'] = AUTEUR; inf['name'] = nom
    if valeur: inf['value'] = float(valeur)
    return d
A_NOUS = ('vivace_rally2_engine.jbeam', 'vivace_rally2_transmission.jbeam', 'vivace_rally2_body.jbeam')
CH_3D = []
if OPT3D:
    for f in BRANCHEMENTS_3D:
        CH_3D += next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(ICI, f), encoding='utf8').read()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'CH')
    dispo = {}
    for f in glob.glob(MOD + '/*.jbeam'):
        if os.path.basename(f) not in A_NOUS: dispo.update(jb.parse(open(f, encoding='utf8').read()))
    faux = [(e, p) for e, p in PIECES_3D.items() if p not in dispo] + [f for f, *_ in CH_3D if f not in A_NOUS]
    if faux: sys.exit('--3d : piece absente de Mod/ ou mauvais emplacement : %s' % faux)
def ecrire(fichier, pieces):
    L = ['{']
    for k, d in pieces.items():
        L.append('%s: {' % json.dumps(k))
        for c, v in nombre(d).items():
            if isinstance(v, list): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(r) for r in v] + ['    ],']
            else: L.append('    %s: %s,' % (json.dumps(c), json.dumps(v)))
        L.append('},')
    L.append('}'); t = '\n'.join(L) + '\n'
    for f, a, b, n in CH_3D:
        if f == fichier:
            if t.count(a) != n: sys.exit('--3d : %s, %r trouve %d fois au lieu de %d' % (f, a[:70], t.count(a), n))
            t = t.replace(a, b)
    open(os.path.join(OUT, fichier), 'w', encoding='utf8', newline='\n').write(t)

# ---------------------------------------------------------------- 1. moteur : bride 32 mm, 1,5 bar, 7 500 tr/min
PSI = 6894.757; TURBINE = [[0, -3.5], [30000, 3], [50000, 7], [70000, 13], [90000, 19], [110000, 25], [130000, 31], [150000, 35]]
RMAX, EXH, BP, FR = 8000., 6500., 2.0e-5, 20.            # regime maxi moteur, puissance echappement, contre-pression, frottement turbine
FROT, DYN = 9*1.3, .012*1.3                             # frottements du bas moteur course du jeu
COUPLE = {1000: 112, 1500: 165, 2000: 245, 2500: 335, 3000: 405, 3500: 428, 4000: 432, 4500: 430, 5000: 404, 5500: 372, 6000: 340, 6500: 311, 7000: 283, 7500: 252, 8000: 215}
BASSE = {1000: .3, 1500: .55, 2000: .75, 2500: .9, 3000: 1., 3500: 1., 4000: 1., 4500: 1., 5000: 1.}         # souffle d'echappement avant la bride
ETOUFFE = {5500: 1.42, 6000: 1.32, 6500: 1.22, 7000: 1.13, 7500: 1.05, 8000: .97}                             # pression (bar) que la bride laisse passer
def lin(t, x):
    t = sorted(t)
    for (a, b), (c, d) in zip(t, t[1:]):
        if x <= c: return b + (d - b)*(x - a)/(c - a)
    return t[-1][1]
BASE = [[r[0], r[1]] for r in P['vivace_engine_i4_1.6_petrol']['mainEngine']['torque'] if isinstance(r[0], float)]
def turbo_def(gain, limite, decal):
    """gain = debit de la bride par rapport au 32 mm ; limite = pression maxi en bar ; decal = pression en plus au dessus de la bride."""
    T = [[0, 0, .1], [650, .5, .15]]
    for n in sorted(COUPLE):
        fr = FROT + DYN*n*.10472; c = COUPLE[n]
        if n >= 5000: c = (c + fr)*gain - fr
        elif n >= 3000: c = (c + fr)*(1 + (gain - 1)*.9) - fr
        if n in ETOUFFE:
            p = min(ETOUFFE[n] + decal, limite); tr = lin([[b, a] for a, b in TURBINE], p*1e5/PSI); av = tr*.10472; ex = (BP*av*av + FR)/(.9*n/RMAX*EXH)
        else:
            ex = BASSE[n]; av = math.sqrt(max(.9*n/RMAX*ex*EXH - FR, 0)/BP); p = min(lin(TURBINE, av/.10472)*PSI/1e5, limite)
        T.append([n, round(((c + fr)/lin(BASE, n) - 1)/(8.7e-6*p*1e5), 4) if p > 0 else 0, round(min(ex, 1), 4)])
    return T
def turbo(nom, gain, limite, decal=0):
    d = piece('vivace_turbo_i4_1.6_petrol_race', nom, 14500); t = d['turbocharger']
    t.update({'pressurePSI': TURBINE, 'engineDef': turbo_def(gain, limite, decal), 'maxExhaustPower': EXH, 'backPressureCoef': BP, 'frictionCoef': FR, 'inertia': .25, 'pressureRatePSI': 80, 'damageThresholdTemperature': 1100})
    for r in d['slots2'][1:]:
        if r[0] == 'vivace_antilag_i4_1.6_petrol': r[3] = 'vivace_antilag_i4_1.6_petrol_rally2'
    return d
def ecu(nom, bar):
    d = piece('vivace_engine_ecu_i4_1.6_race', nom, 9500); d['mainEngine'].update({'$+maxRPM': 500., 'revLimiterRPM': 7500., 'starterMaxRPM': 900.}); d['turbocharger']['wastegateStart'] = [round(bar*1e5/PSI, 2)]; return d
als = piece('vivace_antilag_i4_1.6_petrol', 'Rally2 Anti-Lag', 6500)
als.pop('antiLag', None); als['controller'] = [['fileName'], ['cherrier_rally2_ecu', {'name': 'cherrier_rally2_ecu'}], ['cherrier_rally2_brakes', {'name': 'cherrier_rally2_brakes'}]]; als['cherrier_rally2_brakes'] = {'step': .01, 'range': .08}; als['turbocharger'] = {'maxAntilagPower': 2200., 'bovOpenChangeThreshold': 2.}   # sons du turbo : ceux de la voiture de base
als['cherrier_rally2_ecu'] = {'fallTime': 2.4, 'endBoost': 4., 'lowEndBoost': 1.5, 'roadCut': 5.8, 'wetCut': 4.35, 'blipTime': .45, 'minLoad': .08, 'minRPM': 1600., 'holdTime': 4., 'lowPops': .29, 'offPops': .19, 'rhythm': 5, 'exhaust': '$r2_exhaust', 'whistle': '$r2_whistle', 'volume': '$r2_volume', 'pitch': '$r2_pitch', 'tone': '$r2_tone', 'level': '$r2_als'}
als['variables'] = [['name', 'type', 'unit', 'category', 'default', 'min', 'max', 'title', 'description']] + [['$r2_' + k, 'range', '/ %d' % m, 'Rally2 ECU', float(d), 1., float(m), t, u, {'minDis': 1., 'maxDis': float(m), 'stepDis': 1.}] for k, d, m, t, u in (('whistle', 1, 3, 'Turbo Sound (3 = Off)', 'Turbo sound under braking: 1 workshop, 2 release D, 3 off'), ('volume', 4, 5, 'Turbo Sound Volume', '1 quiet, 5 loud'), ('pitch', 3, 5, 'Turbo Sound Pitch', '1 low, 5 high'), ('exhaust', 1, 5, 'Exhaust Volume Under Braking', '1 standard, 5 loudest'), ('tone', 1, 4, 'Exhaust Tone', '1 standard, 2 raspy, 3 dry, 4 deep'), ('als', 1, 3, 'Anti-Lag (1 High, 2 Low, 3 Off)', 'Keeps the turbo spinning when you lift. Also on the ALS button'))]
als['actionsEnabled'] = [['id']] + [['cherrier_r2_' + k] for k in ('whistle', 'volume', 'exhaust', 'tone', 'als', 'wet', 'bias_front', 'bias_rear')]
RACINE = os.path.normpath(os.path.join(OUT, '..', '..'))
for SRC, DEST in ((os.path.join(ICI, 'sources'), OUT), (os.path.join(ICI, 'sources_racine'), RACINE)):   # calculateur et touches ; sons
    for d, _, fs in os.walk(SRC):
        for f in fs:
            q = os.path.join(DEST, os.path.relpath(os.path.join(d, f), SRC)); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(open(os.path.join(d, f), 'rb').read())
ecrire('vivace_rally2_engine.jbeam', {
    'vivace_turbo_i4_1.6_petrol_rally2': turbo('Rally2 Turbocharger (32 mm Restrictor)', 1., 1.5),
    'vivace_engine_ecu_i4_1.6_rally2': ecu('Rally2 ECU', 1.5), 'vivace_antilag_i4_1.6_petrol_rally2': als})

# ---------------------------------------------------------------- 2. boite sequentielle 5 rapports
b = piece('vivace_transmission_6M_SQ', 'Rally2 5-Speed Sequential Transmission', 16500)
RAP = {'$gear_R': 3.0, '$gear_1': 2.95, '$gear_2': 2.11, '$gear_3': 1.60, '$gear_4': 1.26, '$gear_5': 1.01}
b['variables'] = [b['variables'][0]] + [r[:4] + [RAP[r[0]]] + r[5:] for r in b['variables'][1:] if r[0] in RAP]
b['gearbox']['gearRatios'] = ['$=-$gear_R', 0., '$gear_1', '$gear_2', '$gear_3', '$gear_4', '$gear_5']
for r in b['slots2'][1:]:
    if r[0] == 'vivace_transfer_case': r[3] = 'vivace_transfer_case_AWD_rally'
    if r[0] == 'vivace_differential_F': r[3] = 'vivace_differential_F_race'
b['controller'] = [['fileName'], ['cherrier_rally2_gearbox', {'name': 'cherrier_rally2_gearbox'}]]; b['cherrier_rally2_gearbox'] = {'soundNode:': ['tra1l'], 'cabinNode:': ['f7'], 'shiftVolume': 3., 'engageVolume': 3., 'cabinVolume': 1.5}   # clac metallique (Outils/clac_boite.py)
ecrire('vivace_rally2_transmission.jbeam', {'vivace_transmission_5SQ_rally2': b})

# ---------------------------------------------------------------- 3. pieces allegees : masse et raideur baissent ensemble (frequence inchangee)
def leger(src, nom, k):
    d = piece(src, nom)
    for r in d.get('nodes', [])[1:]:
        for x in ([r] if isinstance(r, dict) else [y for y in r if isinstance(y, dict)]):
            if isinstance(x.get('nodeWeight'), float): x['nodeWeight'] = round(x['nodeWeight']*k, 3)
    for r in d.get('beams', [])[1:]:
        for x in ([r] if isinstance(r, dict) else [y for y in r if isinstance(y, dict)]):
            for c in ('beamSpring', 'beamDamp', 'beamLimitSpring', 'beamLimitDamp'):
                if isinstance(x.get(c), float): x[c] = round(x[c]*k, 1)
    return d
LEGER = [('vivace_windownet_L', 'Rally2 Window Net', .15), ('vivace_skidplate_rally_F', 'Rally2 Front Skidplate (Aluminium)', .75), ('vivace_skidplate_rally_M', 'Rally2 Center Skidplate (Composite)', .7),
         ('vivace_skidplate_rally_R', 'Rally2 Rear Skidplate (Composite)', .7), ('vivace_antenna', 'Rally2 Antenna', .15), ('vivace_tailgateglass_lightweight', 'Rally2 Polycarbonate Tailgate Window', .75),
         ('vivace_spoiler_rally', 'Rally2 Rear Wing', .7), ('vivace_sideskirt_L_race', 'Rally2 Left Sill Cover', .6), ('vivace_sideskirt_R_race', 'Rally2 Right Sill Cover', .6), ('vivace_bumper_F_rally', 'Rally2 Front Bumper', .62),
         ('vivace_bumper_R_race', 'Rally2 Rear Bumper', .62), ('vivace_rally_swaybar_F', 'Rally2 Front Sway Bar', .65), ('vivace_rally_swaybar_R', 'Rally2 Rear Sway Bar', .65)]
LEGER += [('vivace_mudflap_' + c, 'Rally2 %s Mudflap' % c, .25) for c in ('FR', 'FL', 'RR', 'RL')]
LEGER += [('vivace_fenderflare_R%s_race%s' % (c, s), 'Rally2 Rear %s Fender Flare%s' % (c, ' (Door)' if s else ''), .6) for c in 'RL' for s in ('', '_door')]
LEGER += [('vivace_engine_i4_1.6_petrol', 'Rally2 1.6L I4 Engine', .9), ('vivace_dash_race', 'Rally2 Interior', .7), ('vivace_dash_race_custom', 'Rally2 Digital Interior', .7), ('vivace_fender_FL_race', 'Rally2 Front Left Fender', .75), ('vivace_fender_FR_race', 'Rally2 Front Right Fender', .75)]
# les barres antiroulis portent la raideur de reglage : on ne touche qu'a leur masse
ALL = {}
for s, n, k in LEGER:
    d = leger(s, n, k)
    if 'swaybar' in s: d['beams'] = copy.deepcopy(P[s]['beams'])
    ALL[s + '_rally2'] = d

# freins avant asphalte : disque de 355 mm, etrier 4 pistons du jeu. Meme couple que le 300 mm, pour que la repartition affichee reste juste : le gain est sur la chaleur
fr = piece('vivace_brake_F_rally', 'Rally2 Asphalt Front Disc Brakes (355 mm)', 1600)
for x in fr['flexbodies'][1:]:
    if x[0].startswith('brake_disc'): x[3]['scale'] = {'x': 1.08, 'y': 1.08, 'z': 1.08}
    if x[0].startswith('brake_caliper'): x[3]['scale'] = {'x': 1.2, 'y': 1.1, 'z': 1.1}
for x in fr['pressureWheels'][1:]:
    if 'brakeDiameter' in x: x['brakeDiameter'] = .355
    if 'brakeMass' in x: x['brakeMass'] = 10.25
ALL['vivace_brake_F_rally2_asphalt'] = fr
# ressorts et amortisseurs recalcules pour la voiture allegee (Outils/mesure_liaisons.py) : au choix dans le menu, PAS montes par defaut
RESSORTS = {('F', 'gravel'): (36000, .87), ('R', 'gravel'): (30000, .90), ('F', 'asphalt'): (61000, .87), ('R', 'asphalt'): (47000, .90)}
for (a, s), (k, d) in RESSORTS.items():
    co = piece('vivace_rally_coilover_%s_%s' % (a, s), 'Rally2 %s %s Coilovers (Lighter Car Rates)' % (s.capitalize(), {'F': 'Front', 'R': 'Rear'}[a]), 5200)
    for x in co['variables'][1:]:
        if x[0].startswith('$spring_'): x[4] = float(k)
        if x[0].startswith('$damp_'): x[4] = float(round(x[4]*d/100)*100)
    ALL['vivace_coilover_%s_rally2_%s' % (a, s)] = co

# ---------------------------------------------------------------- 4. caisse Rally2 : renforts officiels + masse reelle d'une caisse soudee avec arceau
def config(nom): return jb.parse(Z.read('vehicles/vivace/%s.pc' % nom).decode('utf8'))
REMPL = {'vivace_intake_i4_1.6_petrol': 'vivace_turbo_i4_1.6_petrol_rally2', 'vivace_engine_ecu_i4_1.6': 'vivace_engine_ecu_i4_1.6_rally2', 'vivace_antilag_i4_1.6_petrol': 'vivace_antilag_i4_1.6_petrol_rally2', 'vivace_transmission': 'vivace_transmission_5SQ_rally2',
         'vivace_stiffening': 'vivace_stiffening_rally2', 'vivace_lip': '', 'vivace_hood': 'vivace_hood_alt', 'vivace_roof': 'vivace_roof', 'vivace_tailgate': 'vivace_tailgate_rally2', 'vivace_trunk_load': 'vivace_spare_rally2_%s'}
ALL['vivace_tailgate_rally2'] = piece('vivace_tailgate_CF', 'Rally2 Lightened Tailgate (Steel)', 900)
GARDE = {'fs1r', 'fs1l', 'ref1r'}; FIXE = {'f18', 'f18l', 'f18r', 'f18ll', 'f18rr', 'f15', 'f15l', 'f15r', 'f15ll', 'f15rr'}     # FIXE : support de radiateur et facade, deja legers
def cfg(base, spare):
    c = config(base); q = c['parts']
    if spare == 'asphalt': REMPL_ = {**REMPL, 'vivace_brake_F': 'vivace_brake_F_rally2_asphalt', **{'vivace_mudflap_' + k: '' for k in ('FR', 'FL', 'RR', 'RL')}}   # pas de bavettes sur la route (le pilote d'essai, 26/12/2026) : emplacements vides, comme par defaut dans le jeu
    else: REMPL_ = REMPL
    for e, p in list(q.items()):
        if p and p + '_rally2' in ALL and e not in REMPL: q[e] = p + '_rally2'
    for e, p in REMPL_.items(): q[e] = p % spare if '%s' in p else p
    q['soundscape_horn'] = 'soundscape_horn_7'     # klaxon europeen grave a deux tons ; celui de la Cherrier fait bip bip (le pilote d'essai, 28/12/2026)
    v = c['vars']; [v.pop(k, None) for k in ('$gear_6',)]; v.update(RAP); v['$fuel'] = 35.
    return c

# roue de secours a plat dans le coffre
def secours(nom, jante, pneu, ej, ep):
    N = [['id', 'posX', 'posY', 'posZ'], {'frictionCoef': .7}, {'nodeMaterial': '|NM_RUBBER'}, {'collision': True}, {'selfCollision': False}, {'group': 'vivace_spare_rally2'}, {'nodeWeight': 5.}]
    zz = .70; yy = 1.42; pts = {'spw1': (.30, yy, zz), 'spw2': (0., yy + .30, zz), 'spw3': (-.30, yy, zz), 'spw4': (0., yy - .30, zz)}
    N += [[k] + list(map(float, v)) for k, v in pts.items()] + [{'group': ''}]
    B = [['id1:', 'id2:'], {'beamType': '|NORMAL', 'beamLongBound': 1., 'beamShortBound': 1.}, {'beamSpring': 300000., 'beamDamp': 60.}, {'beamDeform': 20000., 'beamStrength': 'FLT_MAX'}]
    k = list(pts); B += [[a, c] for i, a in enumerate(k) for c in k[i+1:]]
    B += [{'beamSpring': 250000., 'beamDamp': 120.}, {'beamDeform': 9000., 'beamStrength': 60000.}]
    for a in k: B += [[a, c] for c in ('r1rr', 'r1ll', 'r3rr', 'r3ll', 'r1')]
    rot = {'x': 0., 'y': 90., 'z': 0.}; F = [['mesh', '[group]:', 'nonFlexMaterials']]
    for m, e in ((jante, ej), (pneu, ep)): F.append([m, ['vivace_spare_rally2'], [], {'pos': {'x': 0., 'y': yy, 'z': zz}, 'rot': rot, 'scale': e}])
    return {'information': {'authors': AUTEUR, 'name': nom, 'value': 900.}, 'slotType': 'vivace_trunk_load', 'flexbodies': F, 'nodes': N, 'beams': B}
ALL['vivace_spare_rally2_gravel'] = secours('Rally2 Spare Wheel 7x15 (Gravel)', 'wheel_27a_15x7', 'tire_01j_15x7_26_L', {'x': 1.115, 'y': 1., 'z': 1.}, {'x': 1.055, 'y': .995, 'z': .995})
ALL['vivace_spare_rally2_asphalt'] = secours('Rally2 Spare Wheel 8x18 (Asphalt)', 'wheel_11a_18x8', 'tire_rally_tarmac_235_40_18', {'x': 1., 'y': 1., 'z': 1.}, {'x': 1., 'y': 1., 'z': 1.})

# repartition de la masse de caisse : on retire seulement la ou la frequence locale le permet
CIBLE_CAISSE = float(os.environ.get('CAISSE', 345)); F_MAX = float(os.environ.get('FMAX', 600))
caisse = [r for r in P['vivace_body']['nodes'][1:]]
AMORTIS = set(); ctx = {}
for r in P['vivace_body']['beams'][1:]:
    if isinstance(r, dict): ctx.update(r); continue
    o = dict(ctx); [o.update(x) for x in r[2:] if isinstance(x, dict)]
    if isinstance(o.get('beamDamp'), float) and o['beamDamp'] >= 5000: AMORTIS |= set(r[:2])
FIXE |= AMORTIS; stiff = piece('vivace_stiffening', 'Rally2 Bodyshell (Seam Welded)', 21000)
Q = {**P, **ALL, 'vivace_stiffening_rally2': stiff}; COM = os.path.join(ICI, '..', 'Outils', 'common_jbeam')
c = cfg('gravel_SQ', 'gravel')
pcm = dict(c['parts']); O = jb.assemble(Q, pcm, 'vivace'); nd, bm, v = jb.build(Q, O, c['vars']); rows, nr = jb.metrics(nd, bm); F0 = {r['n']: r['f'] for r in nr}; dr = {r['n']: r['dr'] for r in nr}
ids = [r[0] for r in caisse if isinstance(r, list)]; W0 = {n: nd[n]['w'] for n in ids}
def poids(k): return {n: (W0[n] if n in GARDE or n in FIXE else min(W0[n], max(W0[n]*k, W0[n]*(F0[n]/F_MAX)**2, 1.0))) for n in ids}
lo, hi = .3, 1.
for _ in range(50):
    m = (lo + hi)/2; lo, hi = (m, hi) if sum(poids(m).values()) < CIBLE_CAISSE else (lo, m)
W1 = poids(hi); ctx = {}; N = [stiff['nodes'][0]]
for r in caisse:                                         # on recopie les noeuds officiels, options comprises, avec leur nouvelle masse
    if isinstance(r, dict): N.append(copy.deepcopy(r)); continue
    r = copy.deepcopy(r); src = nd[r[0]]; r[1:4] = [float(x) for x in src['pos']]
    if r[0] in GARDE: continue
    opt = {}; [opt.update(x) for x in r[4:]]; opt['nodeWeight'] = round(W1[r[0]], 2); g = src['p'].get('group')
    if g: opt['group'] = g
    N.append(r[:4] + [opt])
stiff['nodes'] = N; ALL['vivace_stiffening_rally2'] = stiff
print('caisse %.0f -> %.0f kg (facteur %.2f)' % (sum(W0.values()), sum(W1.values()), hi))
ecrire('vivace_rally2_body.jbeam', ALL)

# ---------------------------------------------------------------- 5. configurations
for f, base, s, titre, desc, kg in (('rally2_gravel', 'gravel_SQ', 'gravel', 'Rally2 Gravel', 'Works Rally2 car, gravel trim: 32 mm restrictor, 5-speed sequential, 1240 kg dry.', 1266), ('rally2_asphalt', 'asphalt_SQ', 'asphalt', 'Rally2 Asphalt', 'Works Rally2 car, asphalt trim: 32 mm restrictor, 5-speed sequential, 1244 kg dry.', 1270)):
    c = cfg(base, s)
    if OPT3D:
        c['parts'].update(PIECES_3D); c['vars'].update(REGLAGES_3D); T = {**P, **dispo, **jb.load_parts([OUT])}; mis = {}      # chaque emplacement doit exister dans la voiture montee et accepter la piece
        for q in jb.assemble(T, c['parts'], 'vivace'):
            for x in (T[q].get('slots2') or T[q].get('slots') or [])[1:]:
                if isinstance(x, list): mis[x[0]] = x[1] if isinstance(x[1], list) else [x[0]]
        faux = [(e, p) for e, p in PIECES_3D.items() if T[p].get('slotType') not in mis.get(e, [])]
        if faux: sys.exit('--3d : emplacement absent ou qui refuse la piece : %s' % faux)
    json.dump(nombre(c), open(os.path.join(OUT, f + '.pc'), 'w', encoding='utf8', newline='\n'), indent=1)
    i = jb.parse(Z.read('vehicles/vivace/info_%s.json' % base).decode('utf8')); k = {'Configuration': titre, 'Description': desc, 'Config Type': 'Rally', 'Drivetrain': 'AWD', 'Fuel Type': 'Gasoline', 'Induction Type': 'Turbo', 'Propulsion': 'ICE', 'Transmission': 'Sequential', 'Value': 285000, 'Population': 2, 'InsuranceClass': 'prestige'}
    k.update({'Weight': kg, 'Power': 295, 'Torque': 432, 'PowerPeakRPM': '5000 - 6500', 'TorquePeakRPM': '3500 - 4500', 'Weight/Power': round(kg/295, 2)})
    for c_ in ('BoundingBox', 'vehicleSelectorSubCluster', 'vehicleSelectorSubGroup'):
        if c_ in i: k[c_] = i[c_]
    if 'defaultMultiPaintSetup' in i: k['defaultMultiPaintSetup'] = i['defaultMultiPaintSetup']
    json.dump(k, open(os.path.join(OUT, 'info_%s.json' % f), 'w', encoding='utf8', newline='\n'), indent=1)
    open(os.path.join(OUT, f + '.jpg'), 'wb').write(Z.read('vehicles/vivace/%s.jpg' % base))

# ---------------------------------------------------------------- 6. kit Rally1 2027 (article 261A), eteint par defaut
# REGLEMENT : bride 33 mm, 1,65 bar relatif, 1 220 kg minimum, jeu de rapports a part, couple final de la Rally2, ailes et pare-chocs en composite sans carbone, aileron carbone permis.
# CALCUL : puissance (debit d'air proportionnel a la surface de la bride), pression au dessus de 5 000 tr/min, rapports allonges d'autant que la puissance monte.
# SUPPOSE : poids des ailes et de l'aileron en composite, etagement (repris de la Rally2). Rampes de differentiel : aucun chiffre public, celles de la Rally2 sont gardees.
if KIT:
    DEBIT = (33/32)**2; ALLONGE = DEBIT
    RAP1 = {k: v if k == '$gear_R' else round(v/ALLONGE, 2) for k, v in RAP.items()}
    b1 = copy.deepcopy(b); b1['information']['name'] = 'Rally1 Kit 5-Speed Sequential Transmission'
    for x in b1['variables'][1:]: x[4] = RAP1[x[0]]
    K1 = {'vivace_turbo_i4_1.6_petrol_rally1': turbo('Rally1 Kit Turbocharger (33 mm Restrictor)', DEBIT, 1.65, .15), 'vivace_engine_ecu_i4_1.6_rally1': ecu('Rally1 Kit ECU', 1.65), 'vivace_transmission_5SQ_rally1': b1,
          'vivace_fender_FL_race_rally1': leger('vivace_fender_FL_race', 'Rally1 Kit Front Left Fender (Composite)', .41), 'vivace_fender_FR_race_rally1': leger('vivace_fender_FR_race', 'Rally1 Kit Front Right Fender (Composite)', .41), 'vivace_spoiler_rally_rally1': leger('vivace_spoiler_rally', 'Rally1 Kit Rear Wing (Carbon)', .56)}
    MONTE1 = {'vivace_intake_i4_1.6_petrol': 'vivace_turbo_i4_1.6_petrol_rally1', 'vivace_engine_ecu_i4_1.6': 'vivace_engine_ecu_i4_1.6_rally1', 'vivace_transmission': 'vivace_transmission_5SQ_rally1', 'vivace_fender_FL': 'vivace_fender_FL_race_rally1', 'vivace_fender_FR': 'vivace_fender_FR_race_rally1', 'vivace_spoiler': 'vivace_spoiler_rally_rally1'}
    faux = [(e, p) for e, p in MONTE1.items() if K1[p]['slotType'] != e]
    if faux: sys.exit('--rally1 : mauvais emplacement : %s' % faux)
    ecrire('vivace_rally1_kit.jbeam', K1)
    if CH_3D:                                            # memes modeles 3D que la Rally2 pour le turbo et la boite
        f = os.path.join(OUT, 'vivace_rally1_kit.jbeam'); t = open(f, encoding='utf8').read()
        for g, x, y, n in CH_3D:
            if g != 'vivace_rally2_body.jbeam': t = t.replace(x, y)
        open(f, 'w', encoding='utf8', newline='\n').write(t)
    for f, g, titre, desc, kg in (('rally1_gravel', 'rally2_gravel', 'Rally1 Kit 2027 Gravel', 'Rally2 car with the 2027 Rally1 kit, gravel trim: 33 mm restrictor, 1.65 bar, 1230 kg dry.', 1256), ('rally1_asphalt', 'rally2_asphalt', 'Rally1 Kit 2027 Asphalt', 'Rally2 car with the 2027 Rally1 kit, asphalt trim: 33 mm restrictor, 1.65 bar, 1233 kg dry.', 1259)):
        c = json.load(open(os.path.join(OUT, g + '.pc'), encoding='utf8')); c['parts'].update(MONTE1); c['vars'].update(RAP1); json.dump(c, open(os.path.join(OUT, f + '.pc'), 'w', encoding='utf8', newline='\n'), indent=1)
        k = json.load(open(os.path.join(OUT, 'info_%s.json' % g), encoding='utf8')); k.update({'Configuration': titre, 'Description': desc, 'Weight': kg, 'Power': 314, 'Torque': 458, 'Weight/Power': round(kg/314, 2)}); json.dump(k, open(os.path.join(OUT, 'info_%s.json' % f), 'w', encoding='utf8', newline='\n'), indent=1)
        open(os.path.join(OUT, f + '.jpg'), 'wb').write(open(os.path.join(OUT, g + '.jpg'), 'rb').read())
print('ecrit dans', os.path.normpath(OUT))
