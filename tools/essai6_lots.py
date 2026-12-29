# Retours du pilote d'essai du 29/12/2026 au soir (6e essai). Pose en dernier par envoi_complet.py, jamais sur Mod/.   python Outils/essai6_lots.py <vivace assemble>
import os, sys, re, json, glob, shutil
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
lire = lambda q: jb.parse(open(q, encoding='utf8').read())
SONS = ('cherrier_r2_whistle', 'cherrier_r2_volume', 'cherrier_r2_exhaust', 'cherrier_r2_tone')
def sons(V):                                                                               # touches de reglage du son : le son est choisi, elles n'ont plus rien a faire dans le mod
    q = V + '/vivace_rally2_engine.jbeam'; t = open(q, encoding='utf8').read()
    for s in SONS: t = re.sub(r'\n\s*\["%s"\],?' % s, '', t)
    open(q, 'w', encoding='utf8', newline='\n').write(t); jb.parse(t)
    q = V + '/cherrier_rally2.interaction.json'; J = json.load(open(q, encoding='utf8')); [J['actions'].pop(s, None) for s in SONS]; json.dump(J, open(q, 'w', encoding='utf8', newline='\n'), indent=2)
    q = V + '/inputmaps/keyboard.json'; J = json.load(open(q, encoding='utf8')); J['bindings'] = [b for b in J['bindings'] if b['action'] not in SONS]; json.dump(J, open(q, 'w', encoding='utf8', newline='\n'), indent=2)
def chandelles(V):                                                                         # un maillage par chandelle : le jeu renomme les copies, une seule disparaissait
    q = V + '/cherrier_rally2_stands.dae'; t = open(q, encoding='utf8').read()
    if 'cherrier_rally2_stand_fl' not in t:
        n = re.search(r'<node id="cherrier_rally2_stand".*?</node>', t, re.S).group(0); t = t.replace(n, ''.join(n.replace('id="cherrier_rally2_stand" name="cherrier_rally2_stand"', 'id="cherrier_rally2_stand_%s" name="cherrier_rally2_stand_%s"' % (z, z)) for z in ('fl', 'fr', 'rl', 'rr'))); open(q, 'w', encoding='utf8', newline='\n').write(t)
    q = V + '/vivace_rally2_stands.jbeam'; t = open(q, encoding='utf8').read(); t = re.sub(r'\["cherrier_rally2_stand", \["cherrier_rally2_stand_(\w\w)"\]', lambda m: '["cherrier_rally2_stand_%s", ["cherrier_rally2_stand_%s"]' % (m[1].lower(), m[1]), t); assert t.count('["cherrier_rally2_stand_') >= 4; open(q, 'w', encoding='utf8', newline='\n').write(t); jb.parse(t)
def ecrans(V):                                                                             # controleur des ecrans et touches : la version de Mod/ (boite automatique, depart arrete, chandelles)
    M = I + '/../Mod/cherrier_rally2/vehicles/vivace/'
    for f in ('lua/controller/cherrier_rally2_dash.lua', 'cherrier_rally2_dash.interaction.json', 'inputmaps/keyboard_cherrier_rally2_dash.json'): shutil.copyfile(M + f, V + '/' + f)
# attaches : (pli, casse) en N par lien. Pare-chocs et elargisseurs d'une Rally2 : vis quart de tour, ils partent en une piece ; plus haut que la charge mesuree a la reception d'un saut de 2,5 m (saut.py)
ATT = {r'frontbumper_(M|a_[LR])$': (2900, 6000), r'frontbumper_b_[LR]$': (1700, 4500), r'rearbumper_(M|a_[LR])$': (2600, 6000), r'rearbumper_b_[LR]$': (1500, 4200), r'fenderflare_d_F[LR]$': (3900, 7000), r'fenderflare_c_F[LR]$': (3600, 6500), r'fenderflare_[abe]_F[LR]$': (4000, 7500), r'fenderflare_[abc]_R[LR]$': (3900, 7000), r'sideskirt_[LR]_\w+$': (4500, 9000), r'fender_[abcd]_[LR]$': (5000, 16000), r'fender_e_[LR]$': (5000, 9000),
    r'[mr]?skidplate_[FR]?[LR]?$': (12000, 40000),                                          # protections du dessous : 12 500 / 45 000 N dans le jeu, chez nous 3 400 / 8 500, elles partaient au premier contact
    r'door_[FR][LR]_hinge_(upper|lower)$': (13000, 32000)}                                # charnieres : 62 500 N par lien dans le jeu, la porte ne partait jamais
RAID = {r'[mr]?skidplate_[FR]?[LR]?$': {287000: 595000, 186000: 385000, 173000: 385000}}
def attaches(V):
    fait = {}
    for q in sorted(glob.glob(V + '/vivace_rally2_*.jbeam')):
        D = lire(q); touche = False
        for nom, p in D.items():
            st = {}
            for r in p.get('beams', [])[1:] if isinstance(p, dict) else []:
                if isinstance(r, dict): st.update(r); continue
                l = {**st, **(r[2] if len(r) > 2 and isinstance(r[2], dict) else {})}; g = l.get('breakGroup') or ''
                if not isinstance(g, str) or any(x in str(l.get('beamType')) for x in ('SUPPORT', 'BOUNDED')): continue
                for m, (d, s) in ATT.items():
                    if not re.match(m, g): continue
                    x = {'beamDeform': d, 'beamStrength': s}
                    for m2, k in RAID.items():
                        if re.match(m2, g): x['beamSpring'] = next((b for a, b in k.items() if abs(jb.num(l.get('beamSpring'), 0) - a) < 8000), l.get('beamSpring'))
                    if len(r) == 2: r.append({})
                    r[2].update(x); fait[m] = fait.get(m, 0) + 1; touche = True
        if touche: ecrire(q, D)
    print('  attaches :', fait); assert len(fait) >= 12, fait
def lame(V):                                                                               # le point du milieu n'etait fixe a rien : il rentrait en pointe. Trois attaches comme la lame du jeu, et une lame deux fois plus raide que ses vis
    n = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        D = lire(q); touche = False
        for p in D.values():
            B = p.get('beams', []) if isinstance(p, dict) else []
            if not any(isinstance(r, list) and r[:2] == ['spl1', 'spl1l'] for r in B): continue
            B[:] = [r for r in B if not (isinstance(r, list) and len(r) > 2 and isinstance(r[2], dict) and r[2].get('breakGroup') in ('splitter_F', 'splitter_supportBeams'))]
            for r in B:
                if isinstance(r, list) and r[0].startswith('spl') and r[1].startswith('spl'): rig = 'splrig' in r[:2] or tuple(r[:2]) in (('spl1', 'spl1ll'), ('spl1', 'spl1rr'), ('spl1ll', 'spl2l'), ('spl1rr', 'spl2r')); r[2:] = [{'beamSpring': 45000 if rig else 120000, 'beamDamp': 40, 'beamDeform': 4500 if rig else 12000, 'beamStrength': 26000}]
            a = {'beamSpring': 81000, 'beamDamp': 20, 'beamDeform': 6100, 'beamStrength': 9800, 'breakGroup': 'splitter_F', 'deformLimitExpansion': ''}; s = {**a, 'beamType': '|SUPPORT', 'beamLongBound': 12, 'beamDamp': 10, 'beamDeform': 9000, 'beamStrength': 125000, 'breakGroup': 'splitter_supportBeams'}
            B += [['spl1', x, dict(a)] for x in ('fb3', 'fb3l', 'fb3r', 'fb4l', 'fb4r')] + [[x, y, dict(s)] for x, y in (('spl1', 'fb2'), ('spl1l', 'fb2l'), ('spl1r', 'fb2r'), ('spl1ll', 'fb2ll'), ('spl1rr', 'fb2rr'))]; n += 1; touche = True
        if touche: ecrire(q, D)
    assert n, 'lame'; print('  lame :', n, 'pare-chocs')
def admission(V):                                                                          # airb1 et airb2 perdaient leurs liens un par un et tournaient autour du dernier (le pilote d'essai : « l'admission fait des tours »)
    n = 0; q = V + '/vivace_rally2_engine.jbeam'; D = lire(q)
    for p in D.values():
        st = {}
        for r in p.get('beams', [])[1:]:
            if isinstance(r, dict): st.update(r); continue
            if r[0] not in ('airb1', 'airb2'): continue
            if r[1].startswith('e'): r[2:] = [{'beamStrength': 'FLT_MAX'}]; n += 1             # tient au moteur, comme le turbo
            else: r[2:] = [{'beamStrength': 9000, 'breakGroup': 'cr2_airbox_body'}]; n += 1     # vers la caisse : lache d'un coup
    assert n == 17, n; ecrire(q, D)
def secours(V):                                                                            # une jante ne s'ecrase pas en accordeon : 15 t au lieu de 2 avant de plier, elle ne se dessine plus en morceaux
    n = 0
    for q in glob.glob(V + '/*.jbeam'):
        if 'spw1' not in open(q, encoding='utf8').read(): continue
        D = lire(q)
        for p in D.values():
            for r in p.get('beams', []) if isinstance(p, dict) else []:
                if isinstance(r, list) and r[0].startswith('spw') and r[1].startswith('spw'): r[2:] = [{'beamSpring': 900000, 'beamDamp': 160, 'beamDeform': 150000, 'beamStrength': 'FLT_MAX'}]; n += 1
        ecrire(q, D)
    assert n >= 6, n
def portes(V):                                                                             # portes avant : copie de celles du jeu sous un nom a nous, pour des charnieres et une serrure qui lachent ; memes tole et maillage
    O = jb.load_parts([I + '/../Voiture du jeu/vehicles/vivace']); D = {}
    for z in ('FL', 'FR'):
        p = json.loads(json.dumps(O['vivace_door_' + z])); p.pop('_file', None); p['information'] = {'authors': 'Raceware (from BeamNG parts)', 'name': 'Rally2 Front %s Door' % {'L': 'Left', 'R': 'Right'}[z[1]], 'value': 650}; D['vivace_door_%s_works_rally2' % z] = p
    ecrire(V + '/vivace_rally2_doors.jbeam', D); n = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        if '_latch"' not in open(q, encoding='utf8').read(): continue
        D = lire(q)
        for k, p in D.items():
            if not k.startswith('vivace_door_'): continue
            for c in p.values():
                for r in c.get('couplerNodes', [])[1:] if isinstance(c, dict) else []:
                    if '_latch' in str(r): r[2] = 20000; n += 1                          # jeu 35 000 N
        ecrire(q, D)
    for q in glob.glob(V + '/rally2_*.pc'):
        J = json.load(open(q, encoding='utf8')); J['parts'].update({'vivace_door_' + z: 'vivace_door_%s_works_rally2' % z for z in ('FL', 'FR')}); json.dump(J, open(q, 'w', encoding='utf8', newline='\n'), indent=1)
    assert n == 4, n
BARRES = [('f6lll', 'f3ll'), ('f5ll', 'p3l'), ('f5ll', 'p2l'), ('f3ll', 'p7l'), ('rc1', 'p3l'), ('rc1', 'p5l'), ('rc1', 'p7l'), ('rc1', 'f6lll'), ('rc1', 'p2l')]
def arceau(V):                                                                             # barres de portieres, montants et traverses dessines mais absents de la physique ; pli 70 kN = flambage d'un tube 40 x 2 en acier 25CD4S de 1 m (jeu 30 kN)
    d = lambda n: n if n == 'rc1' else re.sub('l+$', lambda m: 'r'*len(m[0]), n); T = BARRES + [(d(a), d(b)) for a, b in BARRES] + [('p7l', 'p3r'), ('p7r', 'p3l'), ('p3l', 'p3r'), ('f6lll', 'f6rrr'), ('p2l', 'p2r')]; n = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        if '"rc1"' not in open(q, encoding='utf8').read(): continue
        D = lire(q); touche = False
        for p in D.values():
            B = p.get('beams', []) if isinstance(p, dict) else []
            if not any(isinstance(r, list) and r[:2] == ['rc1', 'rf2l'] for r in B): continue
            faits = {tuple(sorted(x)) for x in T}; B[:] = [r for r in B if not (isinstance(r, list) and tuple(sorted(r[:2])) in faits)]
            for r in B:
                if isinstance(r, dict) and r.get('beamDeform') == 30000: r['beamDeform'] = 70000
            i = next(i for i, r in enumerate(B) if isinstance(r, list) and r[:2] == ['rc1', 'rf2l']); B[i:i] = [list(x) for x in T]; n += 1; touche = True
        if touche: ecrire(q, D)
    assert n, 'arceau'; print('  arceau :', len(T), 'barres,', n, 'piece(s)')
def colonne(V):                                                                            # la colonne se decrochait et tirait la planche de bord en pointe : elle plie sans lacher, et la planche ne la suit plus
    q = V + '/vivace_rally2_dash.jbeam'; D = lire(q); n = 0
    for p in D.values():
        for r in p.get('torsionbars', []):
            if isinstance(r, dict) and 'strength' in r: r['deform'], r['strength'] = 30000, 'FLT_MAX'; n += 1
        for r in p.get('nodes', []):
            if isinstance(r, list) and r[0] == 'int_strw': r[4:] = [{'group': 'cherrier_rally2_column'}]; n += 1
    assert n == 2, n; ecrire(q, D); q = V + '/vivace_rally2_cockpit.jbeam'; D = lire(q); n = 0
    for p in D.values():
        for r in p.get('flexbodies', []) if isinstance(p, dict) else []:
            if isinstance(r, list) and r[0] == 'cherrier_rally2_steering_column': r[1] = ['vivace_dash', 'cherrier_rally2_column']; n += 1
    assert n, 'colonne'; ecrire(q, D)
def tuyaux(V):                                                                             # echangeur arrache : ses tuyaux disparaissent avec lui au lieu de s'etirer dans la baie
    q = V + '/vivace_rally2_engine.jbeam'; D = lire(q); n = 0
    for p in D.values():
        st = {}
        for r in p.get('beams', [])[1:] if isinstance(p, dict) else []:
            if isinstance(r, dict): st.update(r)
            elif str(st.get('breakGroup')).startswith('cr2_intercooler_'): r[2:] = [{'deformGroup': 'mainEngine_intercoolerPiping', 'deformationTriggerRatio': 5}]; n += 1
    assert n == 18, n; ecrire(q, D)
def fiches(V):                                                                             # poids du menu : ceux de controle.py sur la voiture assemblee
    for c, (sec, plein) in {'gravel': (1281, 1307), 'asphalt': (1286, 1312), 'snow': (None, 1312), 'stands': (None, 1307)}.items():
        for q in glob.glob(V + '/info_rally2_*%s*.json' % ('service' if c == 'stands' else c)) or glob.glob(V + '/info_rally2_*%s*.json' % c):
            J = json.load(open(q, encoding='utf8')); J['Weight'] = plein
            if sec: J['Description'] = re.sub(r'\d{4} kg dry', '%d kg dry' % sec, J['Description'])
            if 'Alt+X' in J['Description']: J['Description'] = 'On its four service stands, wheels off the ground. Warm-up mode works here. Alt+X takes the stands away, Alt+X again puts the car back on them'
            json.dump(J, open(q, 'w', encoding='utf8', newline='\n'), indent=1); print('  ', os.path.basename(q), J['Weight'], J['Description'][:70])
def poser(V):
    import dos_visibles
    for f in (sons, chandelles, ecrans, portes, attaches, lame, admission, secours, arceau, colonne, tuyaux, fiches): f(V); print('  pose :', f.__name__)
    dos_visibles.poser(V)
if __name__ == '__main__': poser(sys.argv[1])
