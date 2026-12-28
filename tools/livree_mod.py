# Ecrit le skin colorable et le bandeau de pare-brise dans Mod/.   python Outils/livree_mod.py   (apres livree_skin.py)
import os, json, shutil, zipfile
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); S = 'D:/rallye2_livree/skin/'; V = R + '/Mod/cherrier_rally2/vehicles/vivace/'; A = '/vehicles/vivace/'; N = 'cherrier_rally2_works'
z = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/vivace.zip'); M = json.loads(z.read('vehicles/vivace/skin.materials.json')); P = [x for x in M['vivace.skin.rally_c']['Stages']]
for s, d in (('masque', '_p.color.png'), ('valeur', '_b.color.png'), ('bandeau_masque', '_sunstrip_p.color.png')): shutil.copyfile(S + s + '.png', V + N + d)
st = lambda q: {k: v for k, v in q.items() if v is not None}
s0, s1 = st(P[0]), st(P[1]); s1.update(baseColorMap=A + N + '_b.color.png', colorPaletteMap=A + N + '_p.color.png', colorPaletteMapUseUV=1, diffuseMapUseUV=1)
base = lambda n, e, k, **x: {'name': n, 'mapTo': n, 'class': 'Material', 'Stages': e + [{}]*(4 - len(e)), 'activeLayers': k, 'dynamicCubemap': True, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'version': 1.5, **x}
a, b = 'vivace.skin.' + N, 'branded_sunstrip.skin_sunstrip.' + N
mats = {a: base(a, [s0, s1], 2), b: base(b, [{'clearCoatFactor': 1, 'clearCoatRoughnessFactor': .2, 'roughnessFactor': .4, 'colorPaletteMap': A + N + '_sunstrip_p.color.png', 'instanceDiffuse': True}], 1, doubleSided=True)}
json.dump(mats, open(V + 'cherrier_rally2_livery.materials.json', 'w', encoding='utf8', newline='\n'), indent=1)
open(V + 'vivace_rally2_livery.jbeam', 'w', encoding='utf8', newline='\n').write('''{
"cherrier_rally2_skin_works": {
    "information":{
        "authors":"Cherrier Rally2",
        "name":"Works Rally2 (Colorable)",
        "value":1200,
    },
    "slotType" : "skin_vivace",
    "skinType" : "paint_design",
    "globalSkin" : "%s",
},
"cherrier_rally2_sunstrip_works": {
    "information":{
        "authors":"Cherrier Rally2",
        "name":"Clockwise Works (Colorable)",
        "value":15,
    },
    "slotType" : "skin_sunstrip",
    "globalSkin" : "%s",
},
}
''' % (N, N))
# peintures d'usine et quatre autres jeux de couleurs, choisis dans le menu des peintures du jeu (paint 1 = caisse, 2 = zones sombres, 3 = logo et filets)
C = {'green': ('Works Green', 134, 204, 10), 'black': ('Works Black', 15, 16, 18), 'white': ('Works White', 238, 240, 239), 'blue': ('Works Blue', 18, 84, 190), 'red': ('Works Red', 196, 22, 24), 'orange': ('Works Orange', 240, 96, 14), 'navy': ('Works Navy', 14, 24, 52)}
J = {'green': ('Works Green', 'green', 'black', 'white'), 'white': ('Works White', 'white', 'black', 'green'), 'blue': ('Works Blue', 'blue', 'navy', 'white'), 'red': ('Works Red', 'red', 'black', 'white'), 'orange': ('Works Orange', 'orange', 'black', 'white')}
k = lambda x: 'cherrier_rally2_' + x
lib = {'version': 1, 'paints': {k(i): {'name': c[0], 'baseColor': [round(v/255, 4) for v in c[1:]] + [1.2], 'clearcoat': 1, 'clearcoatRoughness': .04, 'metallic': 0, 'roughness': .35} for i, c in C.items()},
       'multiPaintSetups': {k('works_' + i): {'name': 'Rally2 ' + q[0], 'class': 'factory', **{'paint%d' % (n + 1): k(x) for n, x in enumerate(q[1:])}} for i, q in J.items()},
       'paintCollections': {k('works'): {'name': 'Rally2 Works', 'class': 'factory', 'paints': [k(i) for i in C], 'multiPaintSetups': [k('works_' + i) for i in J]}}}
lib['paints'][k('green')].update(baseColor=[.38, .58, .07, 1.2], clearcoatRoughness=.05, metallic=.8, roughness=.65)      # meme vert que la Vivace S du jeu, « Vert Arsenic » (le pilote d'essai, 28/12/2026)
json.dump(lib, open(V + 'cherrier_rally2.paintLibrary.json', 'w', encoding='utf8', newline='\n'), indent=1)
