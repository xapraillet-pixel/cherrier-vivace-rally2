# Montage de l'exterieur verifie sur une copie : maillages, matieres, textures, noms, UV de livree, triangles de la voiture.   python Outils/ext_branchement.py
import os, re, sys, json, glob, zipfile, xml.etree.ElementTree as ET, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = I + '/../'; S = R + '3D/montage_ext/'; import ext_jbeam_controle as K, controle as C; bad = 0
def dit(ok, *t): global bad; bad += not ok; print('  ok ' if ok else '  !! ', *t)
NS = '{http://www.collada.org/2005/11/COLLADASchema}'; X = ET.parse(S + 'cherrier_rally2_panels.dae').getroot(); mail, mats, uv1 = {}, set(), []
for g in X.iter(NS + 'geometry'):
    a = {s.get('id'): np.array(s.find(NS + 'float_array').text.split(), float) for s in g.iter(NS + 'source')}; n = 0; f = g.get('name')
    for t in g.iter(NS + 'triangles'):
        m = t.get('material')[:-9]; mats.add(m); i = np.array(t.find(NS + 'p').text.split(), int); n += len(i)//3; P, U = a[f + '-pos'].reshape(-1, 3)[i].reshape(-1, 3, 3), a[f + '-uv2'].reshape(-1, 2)[i].reshape(-1, 3, 2)
        if m == 'vivace': d = U[:, 1:] - U[:, :1]; z = abs(d[:, 0, 0]*d[:, 1, 1] - d[:, 0, 1]*d[:, 1, 0]) < 1e-12; ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)/2; uv1.append((f, float(ar[z].sum()*1e4), int(((U < 0) | (U > 1)).any((1, 2)).sum())))
    mail[f] = n
K.copie(); dem = {}
for pc in ('rally2_gravel', 'rally2_asphalt'):
    O, nd, bm = K.monte(K.T + '/%s.pc' % pc); fl = [r[0] for q in O for r in C.P[q['part'] if isinstance(q, dict) else q[0] if isinstance(q, (tuple, list)) else q].get('flexbodies', [])[1:] if isinstance(r, list)]; mi = [r[0] for q in O for r in C.P[q['part'] if isinstance(q, dict) else q[0] if isinstance(q, (tuple, list)) else q].get('mirrors', [])[1:] if isinstance(r, list)]; dem[pc] = fl + mi
    n = {x for x in fl if x in mail}; dit(set(mail) <= set(dem[pc]), pc, len(n), 'de nos', len(mail), 'maillages montes ; absents :', sorted(set(mail) - set(dem[pc]))); dbl = [x for x in n if fl.count(x) > 1]; dit(not dbl, 'maillage monte deux fois :', dbl)
connus = set(mail); jeu = set(); matj = set(); 
for z in ('vivace', 'common'):
    q = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/%s.zip' % z)
    for n in q.namelist():
        if n.endswith('.dae'): t = q.read(n).decode('utf8', 'ignore'); jeu |= set(re.findall(r'<node [^>]*name="([^"]+)"', t))
        if n.endswith('materials.json'): t = q.read(n).decode('utf8', 'ignore'); matj |= set(re.findall(r'"(?:mapTo|name)"\s*:\s*"([^"]+)"', t))
mod = set(); [mod.update(re.findall(r'<node [^>]*name="([^"]+)"', open(f, encoding='utf8').read())) for f in glob.glob(R + 'Mod/**/*.dae', recursive=True) + glob.glob(R + '3D/montage_calandre*/*.dae') + glob.glob(S + 'cherrier_rally2_crew.dae') + glob.glob(R + '3D/montage_ext/cherrier_rally2_crew.dae')]
dit(not connus & (jeu | mod), 'noms de maillage deja pris :', sorted(connus & (jeu | mod))); man = sorted({x for x in dem['rally2_gravel'] if x not in connus | jeu | mod and not x.startswith('$')}); dit(not man, 'maillages demandes et introuvables :', man)
J = json.load(open(S + 'cherrier_rally2_panels.materials.json')); dit(mats <= set(J) | matj, 'matieres sans definition :', sorted(mats - set(J) - matj)); dit(not set(J) & matj, 'matieres deja prises :', sorted(set(J) & matj))
mm = set(); [mm.update(json.load(open(f, encoding='utf8'))) for f in glob.glob(R + 'Mod/**/*.materials.json', recursive=True)]; dit(not set(J) & mm, 'matieres deja dans le mod :', sorted(set(J) & mm))
T = {v for q in J.values() for s in q['Stages'] for v in s.values() if isinstance(v, str)}; ici = {os.path.basename(f) for f in glob.glob(S + '*.png')} | {os.path.basename(f) for f in glob.glob(R + 'Mod/**/*.png', recursive=True)}; dit(all(os.path.basename(x) in ici for x in T), 'textures introuvables :', [x for x in T if os.path.basename(x) not in ici])
for f in sorted(glob.glob(S + '*.png')): w = Image.open(f).size; dit(all(v & (v - 1) == 0 for v in w), os.path.basename(f), w)
dit(all(b == 0 for _, _, b in uv1), 'triangles de livree hors planche :', [(f, b) for f, _, b in uv1 if b]); print('   surface peinte sans place dans la livree (cm2) :', [(f, round(a, 2)) for f, a, _ in uv1 if a > .5])
t = open(S + 'vivace_rally2_panels.jbeam', encoding='utf8').read() + open(S + 'cherrier_rally2_panels.dae').read(4000); dit(not re.search(r'xav|C:/|C:\\\\|Users', t, re.I), 'chemin ou prenom dans les fichiers'); print('triangles de nos maillages :', sum(mail.values()), '\nDEFAUTS :', bad)
