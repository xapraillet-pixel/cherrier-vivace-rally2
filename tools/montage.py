# Voiture complete avec TOUTES nos pieces montees, sur une copie du mod (D:/rallye2_montage) : rien n'est modifie dans Mod/.   python Outils/montage.py [gravel|asphalt] [-v]
# Triangles par zone contre le budget, noms deja pris, maillages et matieres absents, groupes vides, masse, stabilite, noeuds et poutres.
import os, sys, re, ast, json, glob, shutil, zipfile
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import controle as C, jb
R = os.path.join(I, '..'); MOD = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); T = 'D:/rallye2_montage/mod'; CACHE = 'D:/rallye2_montage/triangles_jeu.json'; JEU = 'D:/BeamNG.drive/content/vehicles/'
GEN = ('vivace_rally2_engine.jbeam', 'vivace_rally2_transmission.jbeam', 'vivace_rally2_body.jbeam')   # ecrits par gen_rally2.py : tout autre fichier = piece 3D a monter
BUDGET = {'Exterieur': 42000, 'Arceau et caisse': 12000, 'Habitacle': 44000, 'Moteur et boite': 20000, 'Trains, dessous': 22000, 'Roues': 15000, 'Coffre': 6000, 'Equipage (hors budget)': 99999}
ZONES = [('Equipage (hors budget)', 'character|occupant'), ('Coffre', 'trunk|tool_?kit|spare_straps|jack|wrench|_boot_floor'), ('Roues', r'^wheel|^tire|spare|steelwheel|hubcap'), ('Arceau et caisse', 'rollcage|cage|int_stripped|frontbeam|raerbeam|stiffening'),
         ('Moteur et boite', 'engine|turbo|intake|radiator|radsup|transmission|gearbox|transfer|enginebay|engbay|radfan|strut_bar|intercooler|chargepipes|hoses|airbox|podfilter|oilpan|battery|antilag'),
         ('Habitacle', 'steering_wheel|steering_column|cabin_kit|belts|door_card|lever|windownet|dash|seat|shifter|handbrake|pedal|steer_|steeringwheel|racingwheel|doorpanel|gauge|display|cockpit|harness|ecu_box|loom|power_unit|control_panel|mirror_holder|grp_|extinguisher|horn|interior'),
         ('Trains, dessous', 'underbody|coilover|suspension|steering|sway|brake|hub|differential|driveshaft|halfshaft|exhaust|skid|mudflap|fueltank|subframe|arm|axle|diff|tierod|knuckle|muffler')]
ALIAS = ('vivace_radsup', 'vivace_radsupport'), ('vivace_skidplat', 'vivace_skidplate_M'), ('vivace_engbay', 'vivace_engbay'), ('vivace_subframe', 'vivace_subframe_R_race'), ('vivace_halfshaft_F', 'vivace_halfshaft_F'), ('vivace_halfshaft_R', 'vivace_halfshaft_R')
def nom(n):
    if n[:1] == '$':
        for k, v in ALIAS:
            if "'" + k in n: return v
    return n
def dae(t):
    G = {}; M = {}; X = {}
    for m in re.finditer(r'<geometry\b([^>]*)>(.*?)</geometry>', t, re.S):
        i = re.search(r'\bid="([^"]+)"', m[1])[1]; G[i] = sum(int(x) for x in re.findall(r'<triangles[^>]*?count="(\d+)"', m[2])) + sum(int(v) - 2 for p in re.findall(r'<polylist.*?<vcount>(.*?)</vcount>', m[2], re.S) for v in p.split()); X[i] = set(re.findall(r'<(?:triangles|polylist)[^>]*?material="([^"]+?)(?:-material)?"', m[2]))
    for m in re.finditer(r'<node\b([^>]*)>((?:(?!<node\b).)*?)</node>', t, re.S):
        g = re.findall(r'<instance_geometry url="#([^"]+)"', m[2]); a = re.search(r'\bname="([^"]+)"', m[1])
        if g and a: M[a[1]] = (sum(G.get(x, 0) for x in g), sorted(set().union(*[X.get(x, set()) for x in g])))
    return M
def compte_jeu(voulus):
    K = json.load(open(CACHE)) if os.path.exists(CACHE) else {}; man = {n for n in voulus if n not in K}
    if man:
        for z in ('vivace.zip', 'common.zip'):
            with zipfile.ZipFile(JEU + z) as f:
                for i in f.infolist():
                    if man and i.filename.lower().endswith('.dae'):
                        t = f.read(i).decode('utf8', 'replace')
                        if any('name="%s"' % n in t for n in man):
                            for n, (k, _) in dae(t).items(): K.setdefault(n, k)
                            man -= set(K)
        for n in man: K[n] = None
        json.dump(K, open(CACHE, 'w'))
    return K
def prepare():
    if os.path.isdir(T): shutil.rmtree(T)
    os.makedirs(os.path.dirname(T), exist_ok=True); shutil.copytree(MOD, T, ignore=shutil.ignore_patterns('*.png', '*.jpg', '*.dds'))
    s = open(os.path.join(I, 'baie_branchement.py'), encoding='utf8').read(); ch = next(ast.literal_eval(n.value) for n in ast.parse(s).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'CH')
    for f, a, b, n in ch:
        p = os.path.join(T, f); t = open(p, encoding='utf8').read()
        if t.count(a) == n: open(p, 'w', encoding='utf8', newline='\n').write(t.replace(a, b))
        elif t.count(b) != n and b: print('BRANCHEMENT MOTEUR IMPOSSIBLE :', f, a[:70], 'trouve', t.count(a), 'fois au lieu de', n)
    C.P.update(jb.load_parts([T])); N = {}
    for f in glob.glob(T + '/*.jbeam'):
        if os.path.basename(f) not in GEN:
            for k, d in jb.parse(open(f, encoding='utf8').read()).items(): N.setdefault(d.get('slotType'), []).append((k, os.path.basename(f)))
    return N
def instances(parts):                                                                     # jb.assemble ne garde qu'une fois une piece montee deux fois (baquets) : ici chaque pose compte, avec son deplacement
    L = []
    def va(p, off, d):
        if p not in C.P or d > 25: return
        L.append((p, off))
        for n, defaut, o in jb.slots_of(C.P[p]):
            c = parts.get(n, defaut)
            if c: va(c, off + ((o['nodeMove'],) if isinstance(o.get('nodeMove'), dict) else ()), d + 1)
    va('vivace', (), 0); return L
def monter(pc, N):
    parts = dict(pc['parts']); mis = {}
    for _ in range(6):
        O = jb.assemble(C.P, parts, 'vivace'); n = 0
        for p in O:
            for r in (C.P[p].get('slots2') or C.P[p].get('slots') or [])[1:]:
                if not isinstance(r, list): continue
                for t in (r[1] if isinstance(r[1], list) else [r[0]]):
                    for k, f in N.get(t, [])[:1]:
                        if parts.get(r[0]) != k: mis[(k, r[0])] = (r[0], parts.get(r[0]), f); parts[r[0]] = k; n += 1
        if not n: break
    return parts, mis, O
def main():
    V = '-v' in sys.argv; sel = [a for a in sys.argv[1:] if a[0] != '-'] or ['gravel', 'asphalt']; N = prepare(); print('PIECES EN DOUBLE pour un meme emplacement :', {t: l for t, l in N.items() if len(l) > 1} or 'aucune'); nous = {}; mats = {}
    for f in glob.glob(T + '/**/*.dae', recursive=True): nous.update(dae(open(f, encoding='utf8').read()))
    for f in glob.glob(T + '/**/*.materials.json', recursive=True): mats.update(json.load(open(f, encoding='utf8')))
    off = set(jb.load_parts([os.path.join(R, 'Voiture du jeu')])); print('pieces au nom deja pris :', [k for k in jb.load_parts([MOD]) if k in off] or 'aucune')
    tex = {t for m in mats.values() for st in m.get('Stages', []) for t in st.values() if isinstance(t, str) and t.startswith('/vehicles/vivace/cherrier')}; print('textures absentes :', [t for t in tex if not os.path.exists(os.path.join(MOD, t.replace('/vehicles/vivace/', '')))] or 'aucune')
    for c in sel:
        pc = jb.parse(open('%s/rally2_%s.pc' % (T, c), encoding='utf8').read()); parts, mis, O = monter(pc, N); print('\n######', c, ': pieces 3D montees'); [print('   %-34s dans %-24s remplace %s' % (k, s, a)) for (k, _), (s, a, f) in mis.items()]; print('   sans emplacement :', [k for l in N.values() for k, _ in l if k not in {m for m, _ in mis}] or 'aucune')
        g = '%s/montage_%s.pc' % (T, c); json.dump({**pc, 'parts': parts}, open(g, 'w')); C.voiture(g); nd, bm, v = jb.build(C.P, O, pc.get('vars')); print('   noeuds %d / 720, poutres %d / 5000' % (len(nd), len(bm)))
        gr = {x for d in nd.values() for x in (d['p'].get('group') if isinstance(d['p'].get('group'), list) else [d['p'].get('group')])}; L = []
        for p, _ in instances(parts):
            for sec, k in (('flexbodies', 0), ('props', 1)):
                for q in C.P[p].get(sec, [])[1:]:
                    if isinstance(q, list) and len(q) > k and isinstance(q[k], str) and q[k] not in ('mesh', 'func'):
                        L.append((nom(q[k]), p))
                        if sec == 'flexbodies' and q[0].startswith('cherrier') and not any(x in gr for x in q[1]): print('   GROUPE VIDE :', q[0], q[1])
        K = compte_jeu({n for n, _ in L if n not in nous}); Z = {z: [0, 0] for z in BUDGET}; D = []; ab = set()
        for n, p in L:
            k = nous[n][0] if n in nous else K.get(n)
            if k is None: ab.add(n); continue
            z = next((z for z, r in ZONES if re.search(r, n) or n not in nous and re.search(r, p)), 'Exterieur'); Z[z][n in nous] += k; D.append((z, k, n, p, n in nous))
        print('   %-18s %8s %8s %8s %8s' % ('zone', 'du jeu', 'a nous', 'total', 'cible')); [print('   %-18s %8d %8d %8d %8d%s' % (z, a, b, a + b, BUDGET[z], '  DEPASSE' if a + b > BUDGET[z] else '')) for z, (a, b) in Z.items()]; t = sum(a + b for a, b in Z.values()); print('   TOTAL %d (cible 161 000, plafond 180 000)' % t)
        print('   noms non comptes :', sorted(ab)); print('   maillages a nous jamais montes :', sorted(set(nous) - {n for n, _ in L})); print('   matieres absentes :', sorted({m for n, _ in L if n in nous for m in nous[n][1] if m not in mats}) or 'aucune')
        if V:
            for z in BUDGET: print('  ', z); [print('      %6d %s %-36s %s' % (k, '*' if o else ' ', n, p)) for zz, k, n, p, o in sorted(D, key=lambda d: -d[1]) if zz == z]
if __name__ == '__main__': main()
