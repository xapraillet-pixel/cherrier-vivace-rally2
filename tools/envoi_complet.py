# Version complete a essayer : Mod/ + lots livres par les sessions, dans D:/rallye2_envoi_<date>. Ne touche ni a Mod/ ni au jeu.   python Outils/envoi_complet.py
import os, sys, json, shutil, glob, time, runpy
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = I + '/../'; import montage as M, controle as C, jb, coffre_options as K
BASE = os.environ.get('BASE') or 'D:/rallye2_envoi_' + time.strftime('%m%d_%H%M'); S = BASE + '/cherrier_rally2'; V = S + '/vehicles/vivace'; assert not os.path.exists(BASE), 'deja la'
LOTS = [d for d in ('D:/rallye2_arceau/a_monter', 'D:/rallye2_sieges/a_monter', R + '3D/montage_ext', R + '3D/montage_reservoir', R + '3D/montage_calandre', R + '3D/montage_calandre_haut', R + '3D/montage_rampe', R + '3D/montage_freins', R + '3D/montage_jantes', R + '3D/montage_pneus_neige', R + '3D/montage_chaleur') if os.path.isdir(d) and os.path.basename(d) not in os.environ.get('SANS', '').split(',')]
shutil.copytree(R + 'Mod/cherrier_rally2', S); FIXE = {}
for d in LOTS:
    n = 0
    for a, _, fs in os.walk(d):
        r = os.path.relpath(a, d).replace('\\', '/')
        if 'template' in r: continue
        for f in fs:
            if f in ('configuration.json', 'triangles.json') or f.endswith(('.md', '.txt')): continue
            t = (S + '/' + r if r.startswith('vehicles') else V + ('' if r == '.' else '/' + r)); os.makedirs(t, exist_ok=True); shutil.copyfile(a + '/' + f, t + '/' + f); n += 1
    c = d + '/configuration.json'; q = json.load(open(c, encoding='utf8')) if os.path.exists(c) else {}; FIXE.update(q if not any(isinstance(v, dict) for v in q.values()) else {}); SOL = {**globals().get('SOL', {}), **({d: q} if any(isinstance(v, dict) for v in q.values()) else {})}; print('lot', d, n, 'fichiers', len(q), 'emplacements')
# chandelles en option (emplacement vide par defaut)
import re
for f in glob.glob('D:/rallye2_sangles/a_monter/*stands*'): shutil.copyfile(f, V + '/' + os.path.basename(f))
for f in glob.glob(V + '/*.jbeam'):
    t = open(f, encoding='utf8').read(); u = re.sub(r'(?m)^([ \t]*)\["cherrier_rally2_tools", \["cherrier_rally2_tools"\].*\n', lambda m: m[0] + m[1] + '["cherrier_rally2_stands", ["cherrier_rally2_stands"], [], "", "Axle Stands"],\n', t)
    if u != t and '["cherrier_rally2_stands"' not in t: open(f, 'w', encoding='utf8', newline='\n').write(u); print('emplacement des chandelles dans', os.path.basename(f))
M.MOD = V; M.T = BASE + '/essai'; M.prepare(); [shutil.copy(M.T + '/' + f, V + '/' + f) for f in M.GEN]                # branche la baie moteur
import physique_lots; physique_lots.poser(V)                                               # baquets, ceintures, echangeur, bang, goussets : essai du pilote d'essai du 28/12/2026

for c in ('gravel', 'asphalt'):                                                        # choix des lots poses d'abord : la roue de secours copie la jante montee
    p = '%s/rally2_%s.pc' % (V, c); pc = json.load(open(p, encoding='utf8')); pc['parts'].update(FIXE); [pc['parts'].update(q.get(c, {})) for q in SOL.values()]; json.dump(pc, open(p, 'w', encoding='utf8', newline='\n'), indent=1)
K.brancher(V); shutil.rmtree(M.T); N = {t: [x for x in l if 'light_pod_in_boot' not in x[0] and 'stands' not in x[0]] for t, l in M.prepare().items()}; N = {t: l for t, l in N.items() if l and t not in FIXE}
for c in ('gravel', 'asphalt'):
    p = '%s/rally2_%s.pc' % (V, c); pc = json.load(open(p, encoding='utf8')); f = {**FIXE}; [f.update(q.get(c, {})) for q in SOL.values()]
    NN = {t: ([x for x in l if not x[0].endswith({'gravel': '_asphalt', 'asphalt': '_gravel'}[c])] or l) for t, l in N.items() if t not in f}; old = dict(pc['parts']); pc['parts'] = {**old, **f}; parts, mis, O = M.monter(pc, NN); parts.update(f)
    parts.update({'vivace_windownet_L': '', 'vivace_antenna': '', 'skin_interior': 'cherrier_rally2_skin_interior', 'paint_design': os.environ.get('LIVREE') or 'cherrier_rally2_skin_works'}); pc['parts'] = parts; pc.setdefault('vars', {})['$r2_screen'] = 3; O = jb.assemble(C.P, parts, 'vivace')
    json.dump(pc, open(p, 'w', encoding='utf8', newline='\n'), indent=1); print('\n==', c, len(O), 'pieces ; demandees mais non montees :', {k: v for k, v in f.items() if v and v not in O} or 'aucune'); nd, bm, v = jb.build(C.P, O, pc.get('vars')); print('  noeuds', len(nd), '/ 720  poutres', len(bm), '/ 5000'); C.voiture(p)
    q = {}; [q.setdefault(r[0], {}).setdefault(str(r[1:4]), x) for x in O for r in C.P[x].get('nodes', [])[1:] if isinstance(r, list)]; print('  noms de points en double :', [(n, list(d.values())) for n, d in q.items() if len(d) > 1 and n not in ('fs1r', 'fs1l', 'q5r', 'q5l', 'q7r', 'q7l')] or 'aucun')
    ct = {r[0] for x in O for r in C.P[x].get('controller', [])[1:] if isinstance(r, list) and isinstance(r[0], str)}; lua = {os.path.relpath(x, S).replace('\\', '/') for x in glob.glob(S + '/**/*.lua', recursive=True)}; print('  controleurs introuvables :', [x for x in sorted(ct) if not os.path.exists('D:/BeamNG.drive/lua/vehicle/controller/' + x + '.lua') and not any(l.endswith('controller/' + x + '.lua') for l in lua)] or 'aucun')
shutil.rmtree(M.T, ignore_errors=True); print('\nDOSSIER', BASE)
# couleurs de depart : notre collection et le vert d'usine, sinon le jeu garde les gris de sa voiture de rallye (essai du 28/12/2026)
for f_ in glob.glob(V + '/info_rally2_*.json'):
    q_ = json.load(open(f_, encoding='utf8')); q_['paintCollections'] = ['cherrier_rally2_works']; q_['defaultMultiPaintSetup'] = {'name': 'Rally2 Works Green', 'paint1': 'cherrier_rally2_green', 'paint2': 'cherrier_rally2_black', 'paint3': 'cherrier_rally2_white'}
    json.dump(q_, open(f_, 'w', encoding='utf8', newline='\n'), indent=1)
# configuration neige : refaite sur la configuration terre de cette version, sinon elle garde d'anciennes pieces
if os.path.exists(V + '/vivace_rally2_tires_snow.jbeam'):
    import subprocess
    subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + '/neige_config.py', V], check=True)
# reprises apres le quatrieme essai du pilote d'essai (29/12/2026) : sur la version entierement branchee, configurations comprises
import arriere_lots, composite_lots, vitres_lots, cabine_lots, dessous_lots, attaches_lots, interieur_blanc, deux_faces
for m_ in (arriere_lots, composite_lots, vitres_lots, cabine_lots, dessous_lots, attaches_lots): print('\n--', m_.__name__); m_.poser(V)
interieur_blanc.pose(V); import elargisseur_porte; elargisseur_porte.poser(V); deux_faces.pose(V); cabine_lots.chandelles(V)
import tenue_lots, service_lots, hayon_lots, autocollants_lots, securite_lots                             # essai du 29/12/2026 apres-midi ; service_lots modifie la configuration sur chandelles, donc apres elle
for m_ in (tenue_lots, service_lots, hayon_lots, autocollants_lots, securite_lots): print('\n--', m_.__name__); m_.poser(V)
import decos_lots, equipages_lots; decos_lots.poser(V); equipages_lots.poser(V); service_lots.sans_rampe(V); import essai6_lots; essai6_lots.poser(V); import essai7_lots; essai7_lots.poser(V); import porte_tranche; porte_tranche.poser(V); import remorquage_lots; remorquage_lots.poser(V)                # apres interieur_blanc : decos clientes et leurs equipages
print('\nDOSSIER', BASE)
