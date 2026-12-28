# Essai du branchement sur une copie du mod (D:/rallye2_tmp/essai_mod) : les pieces de l'autre session ne sont pas touchees.   python Outils/baie_branchement.py
import os, sys, re, shutil, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..'); T = 'D:/rallye2_tmp/essai_mod'; shutil.rmtree(T, ignore_errors=True); shutil.copytree(os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'), T)
# (fichier, ancien, nouveau, nombre) : ce que la session du calculateur devra faire dans gen_rally2.py
CH = [('vivace_rally2_body.jbeam', '["vivace_engine_i4", ["vivace_engine"]]', '["cherrier_rally2_engine", ["vivace_engine"]]', 1), ('vivace_rally2_body.jbeam', '        ["vivace_intake_i4", ["vivace_engine"]],\n', '', 1),
      ('vivace_rally2_engine.jbeam', '["vivace_turbo_i4", ', '["cherrier_rally2_turbo", ', 1), ('vivace_rally2_engine.jbeam', '["vivace_intercooler", ["vivace_intercooler"]]', '["cherrier_rally2_intercooler", ["vivace_intercooler"]]', 1),
      ('vivace_rally2_engine.jbeam', '["vivace_intercooler_tubing", ', '["cherrier_rally2_chargepipes", ', 1), ('vivace_rally2_engine.jbeam', '["vivace_podfilter", ', '["cherrier_rally2_airbox", ', 1), ('vivace_rally2_engine.jbeam', '"deformMaterialBase": "vivace_mechanical"', '"deformMaterialBase": "cherrier_rally2_engine_bay"', 2),
      ('vivace_rally2_transmission.jbeam', '["vivace_transmission", ["vivace_engine", "vivace_transmission"]]', '["cherrier_rally2_gearbox", ["vivace_engine", "vivace_transmission"]]', 1)]
PC = {'vivace_body': 'vivace_body_rally2', 'vivace_radiator': 'vivace_radiator_rally2', 'vivace_strut_bar': 'vivace_enginebay_rally2', 'vivace_transfer_case': 'vivace_transfer_case_AWD_rally2'}
for f, a, b, n in CH:
    s = open(T + '/' + f, encoding='utf8').read(); assert s.count(a) == n, (f, a, s.count(a)); open(T + '/' + f, 'w', encoding='utf8', newline='\n').write(s.replace(a, b))
for f in ('rally2_gravel.pc', 'rally2_asphalt.pc'):
    s = open(T + '/' + f, encoding='utf8').read()
    for k, v in PC.items():
        s, n = re.subn(r'("%s"\s*:\s*)"[^"]*"' % k, r'\1"%s"' % v, s)
        if n != 1: print('  ', f, k, ': emplacement absent, a ajouter', n); s = s.replace('"parts": {', '"parts": {\n  "%s": "%s",' % (k, v), 1)
    open(T + '/' + f, 'w', encoding='utf8', newline='\n').write(s)
import controle as C, jb; C.P.update(jb.load_parts([T])); MA = set()
for d in (os.path.join(R, 'Voiture du jeu'), T):
    for a, _, fs in os.walk(d):
        for f in fs:
            if f.endswith('.dae'): MA |= {(m, d == T) for m in re.findall(r'<node id="[^"]*" name="([^"]+)" type="NODE"', open(os.path.join(a, f), encoding='utf8').read())}
jeu, nous = {m for m, o in MA if not o}, {m for m, o in MA if o}; print('maillages a nous :', len(nous), ' noms deja pris :', nous & jeu)
print('pieces deja prises :', [k for k in jb.load_parts([os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace')]) if k in jb.load_parts([os.path.join(R, 'Voiture du jeu')])])
for f in ('rally2_gravel.pc', 'rally2_asphalt.pc'):
    O = C.voiture(T + '/' + f); pc = jb.parse(open(T + '/' + f, encoding='utf8').read()); nd, bm, v = jb.build(C.P, O, pc.get('vars')); GR = {}
    for n, d in nd.items():
        g = d['p'].get('group')
        for x in (g if isinstance(g, list) else [g]): GR.setdefault(x, []).append(d['pos'])
    vu = set()
    for p in O:
        for q in C.P[p].get('flexbodies', [])[1:]:
            if isinstance(q, list) and str(q[0]).startswith('cherrier'):
                vu.add(q[0]); X = np.array([y for g in q[1] for y in GR.get(g, [])]); vide = [g for g in q[1] if not GR.get(g)]
                pl = np.linalg.svd(X - X.mean(0), compute_uv=False)[-1] if len(X) > 3 else 0; print('   %-30s %2d noeuds, epaisseur du groupe %.2f m %s' % (q[0], len(X), pl, ('GROUPE VIDE %s' % vide) if vide else ''))
        for q in C.P[p].get('props', [])[1:]:
            if isinstance(q, list) and str(q[1]).startswith('cherrier'): vu.add(q[1])
    print('   maillages a nous non montes :', nous - vu, ' montes mais absents :', vu - nous); print('   noeuds %d, poutres %d' % (len(nd), len(bm)))
    print('   encore presents du jeu :', [(p, q[0]) for p in O for q in C.P[p].get('flexbodies', [])[1:] if isinstance(q, list) and any(k in str(q[0]) for k in ('engbay', 'engine_i4', 'intake_i4', 'turbo_i4', 'intercooler', 'podfilter', 'radsupport', 'vivace_radiator', 'vivace_transmission', 'vivace_transfercase', 'strut_bar')) and 'cherrier' not in str(q[0])])
