# Roues, pneus et freins des deux versions pour les images de presentation.   python Outils/presentation_roues.py <dossier vivace assemble>  -> D:/rallye2_pres/roues.npz et textures des pneus
import sys, os, io, re, json, zipfile, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import livree_scene as S
V = sys.argv[1]; T = 'D:/rallye2_pres/'; os.makedirs(T, exist_ok=True); D = {}
def met(cle, L):
    for i, (m, p, n, u, *_) in enumerate(L): [D.__setitem__('%s|%s|%d|%s' % (cle, m, i, x), np.asarray(a, np.float32)) for x, a in zip('pnu', (p, n, u))]; print(cle, m, len(p)//3, p.min(0).round(3), p.max(0).round(3))
W = S.charge(open(V + '/cherrier_rally2_wheels.dae', 'rb').read()); B = S.charge(open(V + '/cherrier_rally2_brakes.dae', 'rb').read())
for c in ('gravel', 'tarmac'): met('jante_' + c, W['cherrier_rally2_wheel_' + c])
for d in (300, 355):
    for q in ('hub', 'disc', 'caliper'):
        for s in 'LR': met('frein_%d_%s_%s' % (d, q, s), B['cherrier_rally2_brake_%s_%d_%s' % (q, d, s)])
C = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/common.zip'); N = C.namelist(); G = {}
for f in N:
    if f.lower().endswith('.dae') and 'tire' in f.lower():
        b = C.read(f)
        for n in ('tire_rally_tarmac_235_40_18', 'tire_01j_15x7_26_L'):
            if ('name="%s"' % n).encode() in b and n not in G: G[n] = S.charge(b)[n]
met('pneu_gravel', G['tire_01j_15x7_26_L']); met('pneu_tarmac', G['tire_rally_tarmac_235_40_18']); np.savez(T + 'roues.npz', **D)
mats = {k.split('|')[1] for k in D if k.startswith('pneu')}
for f in N:
    if f.endswith('.materials.json'):
        try: J = json.loads(C.read(f).decode('utf8', 'replace'))
        except Exception: continue
        for k, m in J.items():
            if k in mats or m.get('mapTo') in mats:
                print('matiere', k, m.get('mapTo'), {a: b for s in m['Stages'] for a, b in s.items() if 'Map' in a})
                for s in m['Stages'][:1]:
                    for a, b in s.items():
                        if a not in ('baseColorMap', 'normalMap', 'roughnessMap', 'ambientOcclusionMap', 'metallicMap', 'opacityMap'): continue
                        base = os.path.splitext(b.lstrip('/'))[0].lower(); g = next((x for x in N if os.path.splitext(x)[0].lower() == base), None)
                        if not g: print('   absente', b); continue
                        im = Image.open(io.BytesIO(C.read(g))); im = im.convert('RGBA' if a == 'opacityMap' else 'RGB' if a != 'normalMap' else 'RGB'); o = T + '%s_%s.png' % (m.get('mapTo') or k, a); im.save(o); print('   ', o, im.size)
