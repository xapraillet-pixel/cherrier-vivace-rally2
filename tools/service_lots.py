# Emplacements, chandelles, ecrans, sons, demarrage, bandeau, trappe de toit : retours du pilote d'essai du 29/12/2026 apres-midi. Pose en dernier par envoi_complet.py, jamais sur Mod/.   python Outils/service_lots.py <vivace assemble>
# Le programme (chauffe sur chandelles, mode route a froid et speciale a chaud, chandelles retirables) est dans Mod/.../cherrier_rally2_dash.lua, essaye par essai_dash.py.
import os, sys, re, glob, json
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
lire = lambda q: jb.parse(open(q, encoding='utf8').read()); CAGE, ST = 'vivace_rollcage', 'cherrier_rally2_stands'; KLAXON = 'soundscape_horn_9'      # le jeu l'appelle « Modern Race Car »
def pieces(V):
    fait = set()
    for q in glob.glob(V + '/*.jbeam'):
        D = lire(q); change = False
        for k, p in D.items():
            if not isinstance(p, dict): continue
            S = p.get('slots2') or []
            if any(isinstance(r, list) and r[0] == 'vivace_seats_R' for r in S): p['slots2'] = [r for r in S if not (isinstance(r, list) and r[0] == 'vivace_seats_R')]; change = True; fait.add('banquette')      # une Rally2 n'en a pas : l'arceau a sa case
            if any(isinstance(r, list) and r[0] == ST for r in S): p['slots2'] = [r for r in p['slots2'] if not (isinstance(r, list) and r[0] == ST)]; change = True; fait.add('chandelles')
            if p.get('slotType') == 'vivace_body': p['slots2'] += [[CAGE, [CAGE], [], 'vivace_rollcage_works_rally2', 'Roll Cage'], [ST, [ST], [], '', 'Service Stands']]; change = True; fait.add('caisse')
            if 'soundscape' in p and k.startswith('vivace_dash'):
                p['soundscape'] = [r for r in p['soundscape'] if not (isinstance(r, list) and str(r[0]).startswith('ind'))]; change = True; fait.add('clignotants')       # pas de relais audible dans une voiture de course
                for r in p['slots2']:
                    if isinstance(r, list) and r[0] == 'soundscape_horn': r[3] = KLAXON
            G = p.get('glowMap', {}).get('cherrier_rally2_screen')
            if G: G['simpleFunction'] = {'ignitionLevel': .1}; G['on_intense'] = G['on']; change = True; fait.add('ecrans')       # les phares n'eteignent plus la moitie des ecrans ; le bouton DIM reste
            if k == 'vivace_dash_works_rally2':
                for r in p['variables']:
                    if isinstance(r, list) and r[0] == '$r2_screen': r[4:9] = [0, 0, 3, 'Display At Start (0 Auto, 1 Road, 2 Warm-Up, 3 Stage)', 'Auto: road mode when the engine is started cold, stage mode when it is warm']; r[9]['minDis'] = 0; fait.add('mode')
                    if isinstance(r, list) and r[0] == '$r2_warm': r[8] = 'On the stands, wheels turning. 1.8 is realistic, higher is quicker'
                p['actionsEnabled'].append(['cherrier_r2_stands']); change = True
            if k == 'vivace_roofscoop_works_rally2': p['flexbodies'].append(['vivace_roofscoop_int', ['vivace_body']]); change = True; fait.add('trappe')       # les bouches d'air au plafond, comme la voiture du jeu
            if k == ST:                                                                     # mieux tenues : points plus lourds, liens plus raides, pieds qui n'avancent plus
                for r in p['nodes']:
                    if isinstance(r, dict) and 'frictionCoef' in r: r['frictionCoef'] = 1.3
                    if isinstance(r, dict) and 'nodeWeight' in r: r['nodeWeight'] = 1.2
                for r in p['beams']:
                    if isinstance(r, dict) and r.get('beamSpring') == 700000: r.update(beamSpring=1100000, beamDamp=120)
                change = True; fait.add('tenue')
        if change: ecrire(q, D)
    assert fait >= {'banquette', 'chandelles', 'caisse', 'clignotants', 'ecrans', 'mode', 'trappe', 'tenue'}, fait
def configurations(V):
    for q in glob.glob(V + '/*.pc'):
        d = json.load(open(q, encoding='utf8')); P = d['parts']; c = P.pop('vivace_seats_R', None)
        if c is None: continue
        P[CAGE] = c; P['soundscape_horn'] = KLAXON; d.setdefault('vars', {})['$r2_screen'] = 0; ('asphalt' in os.path.basename(q)) and d['vars'].update({'$springheight_F_asphalt': -.015, '$springheight_R_asphalt': -.015}); P.setdefault(ST, ''); json.dump(d, open(q, 'w', encoding='utf8', newline='\n'), indent=1); print('  configuration', os.path.basename(q), '| arceau', c, '| chandelles', P[ST] or 'non')
    for q in glob.glob(V + '/info_*.json'):
        t = open(q, encoding='utf8').read(); u = re.sub(r'Parts > Roll Cage > Axle Stands', 'Parts > Body > Service Stands', t)
        if 'service' in q: d = json.loads(u); d['Description'] = 'On its four service stands, wheels off the ground. Warm-up mode works here. Alt+X removes the stands (also Parts > Body > Service Stands)'; u = json.dumps(d, indent=1)
        if u != t: open(q, 'w', encoding='utf8', newline='\n').write(u); print('  texte', os.path.basename(q))
def bandeau(V):                                                                            # de l'interieur, il bouchait le haut du pare-brise d'une bande sombre bruitee
    n = 0
    for q in glob.glob(V + '/*.materials.json'):
        J = json.load(open(q, encoding='utf8')); c = [m for k, m in J.items() if k.startswith('branded_sunstrip.skin_sunstrip.cherrier_rally2')]
        for m in c: m['doubleSided'] = False; n += 1
        if c: json.dump(J, open(q, 'w', encoding='utf8', newline='\n'), indent=1)
    assert n, 'bandeau'
def sans_rampe(V):                                                                         # la voiture arrive sans rampe de phares ni lampes d'angle (le pilote d'essai, 29/12/2026) ; elle reste au choix : case des phares de rallye, avec le capot « Night Stage ». Se repose sans risque
    import glob
    for f in glob.glob(V + '/rally2_*.pc'):
        s = open(f, encoding='utf8').read(); n = s.replace('"vivace_hood_works_rally2_night"', '"vivace_hood_works_rally2"').replace('"vivace_rallylights_works_rally2"', '""').replace('"cherrier_rally2_corner_lights_works"', '""')
        if n != s: open(f, 'w', encoding='utf8', newline='\n').write(n); print('sans rampe :', f.replace('\\', '/').split('/')[-1])
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    pieces(V); configurations(V); bandeau(V); print('service pose')
if __name__ == '__main__': poser(sys.argv[1])
