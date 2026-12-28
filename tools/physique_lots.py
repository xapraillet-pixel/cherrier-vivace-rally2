# Corrections physiques posees sur la version complete, apres les lots des sessions (envoi_complet.py l'appelle ; un nouvel export d'une session ne les efface donc pas).
#   python Outils/physique_lots.py <dossier vivace assemble>      a ne lancer que sur une copie, jamais sur Mod/
# Origine : essai du pilote d'essai du 28/12/2026. Mesures : Outils/siege_tenue.py (baquets), Outils/physique_essai.py (ceintures, echangeur).
import os, sys, json, re, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
def ecrire(f, D):                                                                         # une ligne par point ou poutre, comme les fichiers du jeu
    L = ['{']
    for k, d in D.items():
        L.append('%s: {' % json.dumps(k))
        for c, v in d.items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(net(r)) for r in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(net(v)))]
        L.append('},')
    open(f, 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n')
def net(o):
    if isinstance(o, float) and o.is_integer() and abs(o) < 1e15: return int(o)
    return {k: net(v) for k, v in o.items()} if isinstance(o, dict) else [net(v) for v in o] if isinstance(o, list) else o
def baquets(D):
    # Attaches et coque : pli 3 fois plus haut, 1,9 kg par point (12,4 kg le baquet avec ses supports), deux traverses de plus par cote. Le jeu plie a 5 000 N : 19 mm de travers a 20 g, 6 a 16 cm a 40 g.
    s = D['cherrier_rally2_race_seat']
    for r in s['nodes'][1:]:
        if isinstance(r, dict) and r.get('nodeWeight') == 1.5: r['nodeWeight'] = 1.9
    for r in s['beams'][1:]:
        if isinstance(r, dict) and r.get('beamDeform') in (10000, 7000, 9000): r['beamDeform'] *= 3
    for c, o, i, e in (('L', 'r', 'l', 'r'), ('R', 'l', 'r', 'l')):
        m = D['vivace_race_seat_F%s_rally2' % c]; a = c.lower(); n = lambda z: 'seatGeneric3%s_F%s' % (z, c); B = m['beams']; k = next(j for j, r in enumerate(B) if isinstance(r, dict) and r.get('beamDeform') == 5000); B[k]['beamDeform'] = 15000
        j = next(q for q in range(k, len(B)) if isinstance(B[q], dict) and 'SUPPORT' in str(B[q].get('beamType')))
        B[j:j] = [{'beamSpring': 600000, 'beamDamp': 150}, [n(i), 'f3' + o], [n(e), 'f8' + a + a], [n(i), 'f3' + a + a], [n(e), 'f3' + a]]
        for r in m['flexbodies'][1:]:
            if r[0].startswith('cherrier_rally2_belts'): r[1] = ['seat_race_F' + c]          # la ceinture suit le baquet seul : accrochee aussi au plancher et a l'arceau, elle s'etirait en nappes noires
def echangeur(D):
    # 1. Le jeu compte un degat a 0,1 % de deformation, ici 3 % (1 a 2 cm). Les pattes plient a 2 000 et 3 000 N, comme celles du jeu (demande du 28/12/2026).
    # 2. Une durite moteur-echangeur cassait a 10 000 N et emportait les 22 fixations d'un coup, entre 25 et 35 km/h contre un mur (Outils/physique_essai.py) : jeu de 5 a 20 %, comme un manchon en silicone,
    #    et des groupes de casse separes. Seules les durites arrachees coupent la pression ; les fixations de l'echangeur lachent par cote.
    t = D['vivace_turbo_i4_1.6_petrol_rally2']; t['turbocharger']['deformGroupDamageScaleCoef'] = 4; g = None; N = [t['beams'][0]]; zone = None
    for r in t['beams'][1:]:
        if isinstance(r, dict):
            g = r.get('deformGroup', g); borne = r.get('beamLongBound') == .05
            if g == 'mainEngine_turbo' and 'deformationTriggerRatio' in r: r['deformationTriggerRatio'] = .02
            if g == 'mainEngine_intercooler' and 'deformationTriggerRatio' in r: r['deformationTriggerRatio'] = .03
            if r.get('beamDeform') == 15000 and r.get('beamStrength') == 25000: r['beamStrength'] = 40000
            if r.get('beamDeform') == 45000 and r.get('beamStrength') == 10000: r['beamStrength'] = 30000
            if borne: r['beamLongBound'] = r['beamShortBound'] = .20
            if r.get('breakGroup') == 'mainEngine_intercoolerPiping' and zone is None: zone = 'fix'; N.append({'deformGroup': '', 'deformationTriggerRatio': ''}); continue        # premiere fois : fixations ; deuxieme : durites
            if r.get('breakGroup') == '': zone = zone and 'durites'
        elif zone == 'fix':
            c = 'cr2_intercooler_' + {'r': 'R', 'l': 'L'}.get(r[0][-1], 'C')
            if not any(isinstance(q, dict) and q.get('breakGroup') == c for q in N): N.append({'breakGroup': c})
        N.append(r)
    t['beams'] = N
def bang(D):
    # Detonations de l'echappement : elles jouaient a .64 et .78, sous le sifflement. Reglage 1 a 5 dans Tuning ; 2 = comme avant, 4 au depart = deux fois plus fort. Le jeu calcule la formule avant de fusionner les pieces (variables.lua puis slotSystem.lua).
    a = D['vivace_antilag_i4_1.6_petrol_rally2']; assert 'mainEngine' not in a; a['mainEngine'] = {'$*instantAfterFireVolumeCoef': '$=$r2_bang*0.5', '$*sustainedAfterFireVolumeCoef': '$=$r2_bang*0.5'}
    a['variables'].append(['$r2_bang', 'range', '/ 5', 'Rally2 ECU', 4, 1, 5, 'Exhaust Bang Volume', '1 quiet, 5 loudest', {'minDis': 1, 'maxDis': 5, 'stepDis': 1}])
def protections(D):
    # Plaques sous la voiture : la tole ne pliait qu'a 12 000 a 24 000 N alors que ses boulons cassent a 8 500 a 10 500 N : elle tombait entiere, sans plier. Tole 2,5 fois plus tendre, boulons inchanges.
    n = 0
    for k, d in D.items():
        if not k.startswith('vivace_underguard_'): continue
        c = {}
        for r in d['beams'][1:]:
            if isinstance(r, dict):
                c.update(r)
                if 'beamDeform' in r and c.get('beamStrength') == 'FLT_MAX' and isinstance(r['beamDeform'], (int, float)): r['beamDeform'] *= .4; n += 1
    assert n >= 5, n
def attaches(d, table):                                                                   # table : {(pli, casse) actuels: (pli, casse) voulus} ; None = ne regarde que la valeur presente
    n = 0
    for r in d['beams'][1:]:
        if isinstance(r, dict):
            for (p, c), (q, e) in table.items():
                if r.get('beamDeform') == p and r.get('beamStrength') == c: r['beamDeform'], r['beamStrength'] = q, e; n += 1; break
    assert n, table
def officiel_panneaux(D):
    # Demande du pilote d'essai du 28/12/2026 : memes deformations que la voiture de rallye du jeu dans le meme choc (Outils/choc_compare.py). Le pare-chocs arriere avait des attaches deux fois plus faibles (J7) et partait sur un choc avant (K16).
    for k in ('vivace_bumper_R_works_rally2',): attaches(D[k], {(2400, 6200): (2600, 9400), (1600, 4200): (1500, 6400), (1400, 4800): (1200, 9400)})
    lame(D['vivace_bumper_F_works_rally2']); avant(D['vivace_bumper_F_works_rally2']); capot(D['vivace_hood_works_rally2'])
def officiel_rampe(D): rampe(D); lame(D['vivace_bumper_F_works_rally2_ducts']); avant(D['vivace_bumper_F_works_rally2_ducts']); capot(D['vivace_hood_works_rally2_night'])
def avant(d): attaches(d, {(2750, 8500): (1700, 6400), (2150, 12500): (1300, 9400), (4750, 12500): (2900, 9400)})      # plie plus tot, casse a 3 fois le pli ou plus
def lame(d): attaches(d, {(1500, 3800): (6100, 9800)})                                    # attaches de la lame du jeu
def capot(d):
    # Pli et casse du capot en carbone du jeu ; verrous a 8 000 N comme les siens (ils pliaient a 2 500). La raideur reste a 701 000 N/m : a 301 000, le capot se plissait davantage, a cause de la rampe qui touche en premier.
    n = 0
    for r in d['beams'][1:]:
        if isinstance(r, dict):
            if r.get('beamDeform') == 2500: r['beamDeform'] = 8000; n += 1
            if r.get('beamDeform') == 20000 and r.get('beamStrength') == 40000: r['beamDeform'], r['beamStrength'] = 15000, 55000; n += 1
            if r.get('beamDeform') == 10000 and r.get('beamStrength') == 35000: r['beamStrength'] = 45000
    assert n >= 2, n
def officiel_aileron(D): attaches(D['vivace_spoiler_works_rally2'], {(1800, 4500): (700, 1600), (1200, 3500): (700, 1600)})        # 3e essai : « du mal a s'arracher » ; part sur un choc arriere a 50 km/h (calcule)
def rampe(D):                                                                              # 3e essai (L8) : ne lachait dans aucun choc calcule ; ici elle part a 50 km/h de face et tient a 25
    n = 0
    for d in D.values():
        for r in d.get('beams', [])[1:]:
            if isinstance(r, dict) and r.get('beamDeform') == 5000 and r.get('beamStrength') == 10000: r['beamDeform'], r['beamStrength'] = 700, 1500; n += 1
    assert n, 'rampe'
def jantes(D):
    # 3e essai (L9) : meme pli que le jeu, elles ne se voilaient pas. Pli abaisse, raideur et casse inchangees : la jante plie sur 2 a 5 points au lieu de casser. Rien ne plie a 35 kN reparti (reception).
    n = 0
    for d in D.values():
        for r in d.get('pressureWheels', [])[1:]:
            if isinstance(r, dict) and r.get('hubBeamDeform') in (56500, 43600): r['hubBeamDeform'] = {56500: 24000, 43600: 21000}[r['hubBeamDeform']]; n += 1
    assert n >= 4, n
GOUSSETS = [((.571, -.307, 1.199), (.5625, -.270, 1.246), 0.), ((.440, .436, 1.349), (.472, .462, 1.352), .75)]         # centre du gousset (cote gauche), sa soudure, reduction (0 = retire)
def goussets(V):
    # Tole d'angle entre montant et jambe : 10,5 cm, rigide, sa pointe restait en l'air quand le tube pliait (4 a 6 cm au poteau et au tonneau ; vu en jeu). Raccourcie assez pour suivre, elle serait cachee entre les deux tubes : retiree.
    f = V + '/cherrier_rally2_cage.dae'; t = open(f, encoding='utf8').read(); g = re.search(r'<node\b[^>]*name="cherrier_rally2_cage"[^>]*>(.*?)</node>', t, re.S)[1]; g = re.search(r'instance_geometry url="#([^"]+)"', g)[1]; a = t.index('<geometry id="%s"' % g); b = t.index('</geometry>', a); G = t[a:b]
    sid = re.search(r'<input semantic="POSITION" source="#([^"]+)"', G)[1]; m = re.search(r'(<source id="%s".*?<float_array[^>]*>)([^<]*)' % re.escape(sid), G, re.S); P = np.array(m[2].split(), float).reshape(-1, 3); _, w = np.unique(P.round(5), axis=0, return_inverse=True); w = w.ravel(); p = list(range(w.max() + 1)); TR = []
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for x in re.finditer(r'<triangles\b.*?</triangles>', G, re.S):
        n = max(map(int, re.findall(r'offset="(\d+)"', x[0]))) + 1; o = int(re.search(r'<input[^>]*semantic="VERTEX"[^>]*>', x[0])[0].split('offset="')[1].split('"')[0]); q = np.array(re.search(r'<p>([^<]*)', x[0])[1].split(), int).reshape(-1, 3, n); TR.append((x[0], q, o))
        for i, j, k in w[q[:, :, o]]: p[r(j)] = r(i); p[r(k)] = r(i)
    R = np.array([r(i) for i in w]); morts = set(); vus = []
    for o_, (x, y, z), k in GOUSSETS:
        for s in (1, -1):
            c = np.array((s*x, y, z)); best = min((np.linalg.norm(P[R == u].mean(0) - np.array(o_)*(s, 1, 1)), u) for u in np.unique(R) if .03 < np.ptp(P[R == u], 0).max() < .13); u = best[1]; i = R == u; vus.append((best[0], k)); assert best[0] < .02, best
            if k: P[i] = c + (P[i] - c)*k
            else: morts.add(u)
    H = G.replace(m[0], m[1] + ' '.join('%.6g' % v for v in P.ravel())); av = sum(len(q) for _, q, _ in TR); ap = 0
    for x, q, o in TR:
        q = q[[R[i] not in morts for i in q[:, 0, o]]]; ap += len(q); y = re.sub(r'<p>[^<]*', '<p>' + ' '.join(map(str, q.ravel())), x); y = re.sub(r'(<triangles\b[^>]*count=")\d+', r'\g<1>%d' % len(q), y); H = H.replace(x, y)
    open(f, 'w', encoding='utf8', newline='\n').write(t[:a] + H + t[b:]); print('physique : goussets, centre a', ['%.0f mm' % (1000*d) for d, _ in vus], ';', av, '->', ap, 'triangles')
PASSES = {'vivace_rally2_wheels.jbeam': jantes, 'vivace_rally2_panels.jbeam': officiel_panneaux, 'vivace_rally2_lamps.jbeam': officiel_rampe, 'vivace_rally2_exterior.jbeam': officiel_aileron, 'vivace_rally2_underbody.jbeam': protections, 'vivace_rally2_cockpit.jbeam': baquets, 'vivace_rally2_engine.jbeam': lambda D: (echangeur(D), bang(D))}
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    for f, p in PASSES.items():
        q = V + '/' + f; D = jb.parse(open(q, encoding='utf8').read()); assert '_physique' not in D; p(D); ecrire(q, D); print('physique :', f)
    goussets(V)
if __name__ == '__main__': poser(sys.argv[1])
