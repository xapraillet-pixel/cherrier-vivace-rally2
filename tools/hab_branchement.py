# Essai du montage de l'habitacle sur une copie du mod (D:/rallye2_hab/essai_mod).   python Outils/hab_branchement.py
import os, sys, re, json, shutil, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..'); SRC = os.environ.get('SORTIE') or os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); T = 'D:/rallye2_hab/essai_mod'; shutil.rmtree(T, ignore_errors=True); shutil.copytree(SRC, T, ignore=shutil.ignore_patterns('*.png', '*.dds'))
# ce qu'il faut changer dans les configurations
PC = {'skin_interior': 'cherrier_rally2_skin_interior', 'vivace_dash': 'vivace_dash_works_rally2', 'vivace_pedalbox_race': 'vivace_race_pedalbox_rally2', 'vivace_seats_R': 'vivace_rollcage_works_rally2', 'vivace_steer': 'vivace_steer_rally2', 'vivace_shifter_race': 'vivace_shifter_race_rally2', 'vivace_handbrake_race': 'vivace_handbrake_race_rally2', 'vivace_seat_FL': 'vivace_race_seat_FL_rally2', 'vivace_seat_FR': 'vivace_race_seat_FR_rally2', 'race_seat_FL': 'cherrier_rally2_race_seat', 'race_seat_FR': 'cherrier_rally2_race_seat',
      'vivace_doorpanel_FL': 'vivace_doorpanel_FL_rally2', 'vivace_doorpanel_FR': 'vivace_doorpanel_FR_rally2', 'vivace_doorpanel_RL': 'vivace_doorpanel_RL_rally2', 'vivace_doorpanel_RR': 'vivace_doorpanel_RR_rally2', 'cherrier_rally2_cabin_kit': 'cherrier_rally2_cabin_kit', 'cherrier_rally2_tools': 'cherrier_rally2_tools'}
f = T + '/vivace_rally2_cage.jbeam'; s = open(f, encoding='utf8').read()
if 'cherrier_rally2_cabin_kit' not in s: print('A FAIRE : les deux emplacements manquent dans vivace_rally2_cage.jbeam (ajoutes ici sur la copie)'); s = s.replace('        ["vivace_windownet_L", ["vivace_windownet_L"]', '        ["cherrier_rally2_cabin_kit", ["cherrier_rally2_cabin_kit"], [], "cherrier_rally2_cabin_kit", "Cabin Equipment"],\n        ["cherrier_rally2_tools", ["cherrier_rally2_tools"], [], "cherrier_rally2_tools", "Boot Tools"],\n        ["vivace_windownet_L", ["vivace_windownet_L"]', 1); open(f, 'w', encoding='utf8').write(s)
for n in ('rally2_gravel.pc', 'rally2_asphalt.pc'): d = json.load(open(T + '/' + n, encoding='utf8')); d['parts'].update(PC); [d['parts'].pop(k, None) for k in ('vivace_shiftknob_sq', 'vivace_shiftknob_sq_b_padding', 'vivace_handbrake_padding', 'vivace_pedalbox_clutch', 'vivace_pedalbox_pads', 'vivace_pedalbox_pad_clutch')]; json.dump(d, open(T + '/' + n, 'w', encoding='utf8'), indent=1)
import controle as C, jb, hab_dae, hab_scene as HS; from hab_export import MESH, REP, PRE; MA = hab_dae.lire(SRC + '/cherrier_rally2_cockpit.dae'); C.P.update(jb.load_parts([T])); jeu = set()
for a, _, fs in os.walk(os.path.join(R, 'Voiture du jeu')):
    for g in fs:
        if g.lower().endswith('.dae'): jeu |= set(re.findall(r'<node id="[^"]*" name="([^"]+)"', open(os.path.join(a, g), encoding='utf8').read()))
PM, PJ = jb.load_parts([T]), jb.load_parts([os.path.join(R, 'Voiture du jeu')])
print('noms deja pris par le jeu :', set(MA) & jeu, set(PM) & set(PJ))
mt = json.load(open(SRC + '/cherrier_rally2_cockpit.materials.json', encoding='utf8')); print('matieres du modele absentes :', set(re.findall(r'<material id="[^"]*" name="([^"]+)"', open(SRC + '/cherrier_rally2_cockpit.dae', encoding='utf8').read())) - set(mt), ' textures absentes :', [v for m in mt.values() for v in m['Stages'][0].values() if isinstance(v, str) and not os.path.exists(os.path.join(SRC, v.split('/')[-1]))])
ACT = set(); [ACT.update(json.load(open(os.path.join(T, g), encoding='utf8'))['actions']) for g in os.listdir(T) if g.endswith('interaction.json')]
import glob; COM = set()
for g in glob.glob('D:/BeamNG.drive/lua/ge/extensions/core/input/actions/*.json'): COM |= set(re.findall(r'"(\w+)"\s*:\s*\{', open(g, encoding='utf8').read()))
for n in ('rally2_gravel.pc', 'rally2_asphalt.pc'):
    O = C.voiture(T + '/' + n); pc = json.load(open(T + '/' + n, encoding='utf8')); nd, bm, v = jb.build(C.P, O, pc.get('vars')); GR = {}; vu = set(); print('   noeuds %d, poutres %d' % (len(nd), len(bm)))
    for k, d in nd.items():
        g = d['p'].get('group')
        for x in (g if isinstance(g, list) else [g]): GR.setdefault(x, []).append(d['pos'])
    en = set()
    for p in O:
        for q in C.P[p].get('actionsEnabled', []): en |= {x for x in (q if isinstance(q, list) else [q]) if isinstance(x, str)}
    for p in O:
        for q in C.P[p].get('flexbodies', [])[1:]:
            if isinstance(q, list) and q[0] in MA:
                vu.add(q[0]); X = np.array([y for g in q[1] for y in GR.get(g if g[0] != '$' else 'seat_race_FL', [])]); vide = [g for g in q[1] if g[0] != '$' and not GR.get(g)]; print('   %-32s %3d noeuds %s' % (q[0], len(X), 'GROUPE VIDE %s' % vide if vide else ''))
        for q in C.P[p].get('props', [])[1:]:
            if isinstance(q, list) and q[1] in MA:                                       # la piece mobile retombe-t-elle a sa place ?
                vu.add(q[1]); M, F, o = HS.repere(nd, *q[2:5], q[5]); b = q[-1].get('baseTranslation'); X = MA[q[1]] @ M.T + o + F @ np.array([b['x'], b['y'], b['z']]); c, W = REP[q[1][len(PRE):]]; print('   %-32s ecart de pose %.1f mm' % (q[1], 1000*np.abs(X - (MA[q[1]] @ W + c)).max()))
        if p.endswith('_rally2') or p.startswith('cherrier'):
            for q in C.P[p].get('triggers2', [])[1:]:
                m = [x for x in q[1:4] if x not in nd]; (m and print('   zone', q[0], 'noeuds absents', m))
            for q in C.P[p].get('triggerEventLinks2', [])[1:]:
                a = q[2]; ok = a[7:] in COM if a.startswith('common:') else (a in ACT and a in en) or a.startswith('door_'); (ok or print('   action sans effet :', p, q[0], a))
    print('   maillages non montes :', set(MA) - vu); print('   encore du jeu :', [(p, q[0]) for p in O for q in C.P[p].get('flexbodies', [])[1:] if isinstance(q, list) and re.search('^grp_|racing_seat|stpanel', str(q[0]))])
