# Decos clientes (Raceware...) ajoutees a une version assemblee : images, matieres, pieces, bandeaux et jeux de peinture. Jamais sur Mod/.   python Outils/decos_lots.py <vivace assemble>
# A poser apres interieur_blanc.pose : chaque deco reprend les couches et les masques de la livree d'usine (blanc interieur, baguettes), sans les copier. Images faites par decos_dessin.py.
import os, sys, json, numpy as np
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); D = I + '/../3D/montage_decos/'; A = '/vehicles/vivace/'; USINE = 'cherrier_rally2_works'
PEINT = {'raceware_yellow': ('Raceware Acid Yellow', '#ecf901'), 'raceware_black': ('Raceware Black', '#0a0a0a'), 'partner_white': ('Partner White', '#f7f6f1'),
         'oilex_blue': ('Oilex Blue', '#0d5cff'), 'oilex_navy': ('Oilex Navy', '#06143f'), 'blastr_yellow': ('Blastr Yellow', '#ffd21a'), 'blastr_night': ('Blastr Night', '#1a0b22'),
         'unlimited_black': ('Unlimited Black', '#0b0b0c'), 'unlimited_white': ('Unlimited Off-White', '#e4e4e2'), 'unlimited_red': ('Unlimited Red', '#e02a1e')}
DECOS = {'raceware': {'nom': 'Raceware Racing', 'bandeau': 'Raceware', 'jeu': 'Rally2 Raceware', 'peint': ('raceware_yellow', 'raceware_black', 'partner_white')},
         'oilex': {'nom': 'Oilex Racing', 'bandeau': 'Oilex', 'jeu': 'Rally2 Oilex', 'peint': ('oilex_blue', 'oilex_navy', 'partner_white')},
         'blastr': {'nom': 'Blastr Energy', 'bandeau': 'Blastr', 'jeu': 'Rally2 Blastr', 'peint': ('blastr_yellow', 'blastr_night', 'partner_white')},
         'unlimited': {'nom': 'Unlimited Camo', 'bandeau': 'Unlimited', 'jeu': 'Rally2 Unlimited', 'peint': ('unlimited_black', 'unlimited_white', 'unlimited_red')}}
k = lambda x: 'cherrier_rally2_' + x
def ecrire(p, d): json.dump(d, open(p, 'w', encoding='utf8', newline='\n'), indent=1)
def cuit(b, p, peint, sortie):                                                             # couleurs figees dans l'image : avec des peintures a choisir, la voiture arrivait aux couleurs d'avant (le pilote d'essai, 29/12/2026)
    li = np.array([(v/255/12.92 if v/255 <= .04045 else ((v/255 + .055)/1.055)**2.4) for v in range(256)], 'f4'); C = np.array([[li[int(PEINT[x][1][i:i+2], 16)] for i in (1, 3, 5)] for x in peint], 'f4')
    c = (np.asarray(Image.open(p).convert('RGB'), 'f4')/255) @ C; c = c if b is None else c*li[np.asarray(Image.open(b).convert('RGB'))]
    Image.fromarray(np.uint8(np.clip(np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055)*255 + .5, 0, 255))).save(sortie, optimize=True)
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    L = json.load(open(V + '/cherrier_rally2_livery.materials.json', encoding='utf8')); m0 = L['vivace.skin.' + USINE]; b0 = L['branded_sunstrip.skin_sunstrip.' + USINE]; e0 = json.load(open(V + '/cherrier_rally2_crew.materials.json', encoding='utf8'))['cherrier_rally2_crew.skin.' + USINE]
    assert m0['activeLayers'] == 4 and 'works_inner_o' in m0['Stages'][3]['opacityMap'], 'poser interieur_blanc avant'
    M, J = {}, []; c = lambda x: json.loads(json.dumps(x)); lib = json.load(open(V + '/cherrier_rally2.paintLibrary.json', encoding='utf8')); col = lib['paintCollections'][USINE]
    for n, q in DECOS.items():
        s = k(n)
        cuit(D + s + '_b.color.png', D + s + '_p.color.png', q['peint'], V + '/' + s + '_b.color.png'); cuit(None, D + s + '_sunstrip_p.color.png', q['peint'], V + '/' + s + '_sunstrip_b.color.png')
        for x in ('_p.color.png', '_sunstrip_p.color.png'): os.path.exists(V + '/' + s + x) and os.remove(V + '/' + s + x)
        for a, base in (('vivace.skin.', m0), ('branded_sunstrip.skin_sunstrip.', b0), ('cherrier_rally2_crew.skin.', e0)): x = c(base); x.update(name=a + s, mapTo=a + s); x.pop('persistentId', None); M[a + s] = x      # noms de l'equipage : une matiere par deco, sinon ils disparaissent
        e = M['vivace.skin.' + s]['Stages'][1]; [e.pop(x, None) for x in ('colorPaletteMap', 'colorPaletteMapUseUV', 'instanceDiffuse')]; e.update(baseColorMap=A + s + '_b.color.png', metallicFactor=0, roughnessFactor=.35, clearCoatRoughnessFactor=.04)
        e = M['branded_sunstrip.skin_sunstrip.' + s]['Stages'][0]; [e.pop(x, None) for x in ('colorPaletteMap', 'instanceDiffuse')]; e.update(baseColorMap=A + s + '_sunstrip_b.color.png', metallicFactor=0)
        J += [(k('skin_' + n), q['nom'], 1200, 'skin_vivace', '\n    "skinType" : "paint_design",', s), (k('sunstrip_' + n), q['bandeau'], 15, 'skin_sunstrip', '', s)]
        for p in q['peint']: lib['paints'].pop(k(p), None); col['paints'] = [x for x in col['paints'] if x != k(p)]      # plus de peintures a choisir
        lib['multiPaintSetups'].pop(s, None); col['multiPaintSetups'] = [x for x in col['multiPaintSetups'] if x != s]
    ecrire(V + '/cherrier_rally2_decos.materials.json', M); ecrire(V + '/cherrier_rally2.paintLibrary.json', lib)
    open(V + '/vivace_rally2_decos.jbeam', 'w', encoding='utf8', newline='\n').write('{\n' + ''.join('"%s": {\n    "information":{\n        "authors":"Cherrier Rally2",\n        "name":"%s",\n        "value":%d,\n    },\n    "slotType" : "%s",%s\n    "globalSkin" : "%s",\n},\n' % x for x in J) + '}\n'); print('decos posees :', ', '.join(DECOS))
if __name__ == '__main__': poser(sys.argv[1])
