# Livree 1B recalee sur la nouvelle carrosserie : meme dessin (livree_skin.py, inchange), places prises sur nos modeles.   python Outils/ext_livree.py -> 3D/montage_ext/cherrier_rally2_works_*.png
import os, sys, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import livree_skin as K; OUT = I + '/../3D/montage_ext/cherrier_rally2_works'; T = 'D:/rallye2_ext/livree/'; os.makedirs(T, exist_ok=True)
NOM = {'cherrier_rally2_bumper_F': 'vivace_bumper_race_F', 'cherrier_rally2_bumper_R': 'vivace_bumper_race_R', 'cherrier_rally2_fender_FL': 'vivace_fender_cut_FL', 'cherrier_rally2_fender_FR': 'vivace_fender_cut_FR', 'cherrier_rally2_hood': 'vivace_hood_a'}
Z = np.load('D:/rallye2_livree/scene_ext.npz'); D = {}
for k in Z.files: q = k.split('|'); q[1] = NOM.get(q[1], q[1]); D['|'.join(q)] = Z[k]
np.savez(T + 'scene.npz', **D); K.T = T; R, N, B = (255, 0, 0), (0, 255, 0), (0, 0, 255); F = (255,)*3
_sp = K.V.spon; K.V.spon = lambda t, n, x, *a, **k: _sp(t, n, np.sign(x)*.742 if abs(abs(x) - .935) < 1e-6 else x, *a, **k)      # sponsors derriere la roue avant : l'aile est maintenant pliee la, ils passent au bord de la porte
_tm = K.Q.trame
def trame(t, dens, *a, **k):                                                              # motif seulement dans le fondu : rien sur le bas de la porte, ni de rang coupe par le filet du bas
    cote = t.im.width > t.im.height*1.5
    _tm(t, lambda x, z: 0 if z < .43 or cote and z < .84 and .30 < abs(x) < 1.25 else dens(x, z), *a, **k)
K.Q.trame = trame
_co = K.couleur
def couleur(nom, p, vues, rep):                                                           # elargisseur arriere uni : le motif s'y etirait, et le joint avec le pare-chocs se lit mieux
    if 'fender_flare_R' not in nom: return _co(nom, p, vues, rep)
    g = vues['G' if p[0, 0] > 0 else 'D']; o = g.im; c = _co(nom, p, vues, rep); h = p[:, 1] > 1.15; g.im = g.sans
    if h.any(): c[h] = _co(nom, p[h], vues, rep)
    g.im = o; return c
_c2 = couleur; import ext_elargisseur as EL
def couleur(nom, p, vues, rep):                                                           # tranche avant du pare-chocs arriere, derriere la roue : noir uni, le motif s'y dedoublait
    c = _c2(nom, p, vues, rep)
    if 'bumper_race_R' in nom: c[EL.tranche(p)[0] | EL.face_noire(p)] = K.V.NOIR
    return c
K.couleur = couleur
_bo = K.V.bouts
def bouts(base, coin, *a, **k):                                                           # angle du pare-chocs avant en vert (le pilote d'essai, 28/12) : le panneau noir s'arrete apres l'ecope de frein
    f, b = _bo(base, coin, *a, **k); [f.forme([(s*.752, .72), (s*.800, .285), (s*1.2, .285), (s*1.2, .72)], base) for s in (1, -1)]; return f, b
K.V.bouts = bouts
rep = K.reperes(); m = K.planche(K.jeu(R, N, B, R, R, K.G2), R, OUT + '_p.color.png', rep); b = K.planche(K.jeu(F, F, F, K.gris((112, 178, 4)), K.gris((52, 122, 12)), F), F, OUT + '_b.color.png', rep)
def etale():                                                                              # vides de la planche remplis par la couleur du morceau le plus proche (reduit puis rouvert) : de loin, plus rien ne deborde
    h, w = K.H*K.SS, K.W*K.SS; pl = np.zeros((h, w), bool)
    for _, XY, _ in K.points(): pl[XY[:, 1], XY[:, 0]] = True
    pl = pl.reshape(K.H, K.SS, K.W, K.SS).all((1, 3)); pl[-24:, :25] = True; q = []      # le coin (0, 0) reste en peinture 1
    for s in ('_p.color.png', '_b.color.png'):
        A = np.asarray(Image.open(OUT + s).convert('RGB'), np.float32); C, G = [A*pl[..., None]], [pl.astype(np.float32)]
        while min(G[-1].shape) > 1:
            f = lambda X: X.reshape(X.shape[0]//2, 2, X.shape[1]//2, 2, *X.shape[2:]).sum((1, 3)); c, g = f(C[-1]), f(G[-1]); n = np.maximum(g, 1); C.append(c/(n if c.ndim == 2 else n[..., None])); G.append(np.minimum(g, 1))
        R_ = C[-1]/np.maximum(G[-1], 1e-6)[..., None]
        for c, g in zip(C[-2::-1], G[-2::-1]): R_ = R_.repeat(2, 0).repeat(2, 1); R_ = np.where(g[..., None] > 0, c/np.maximum(g, 1e-6)[..., None], R_)
        I_ = Image.fromarray(np.clip(np.rint(np.where(pl[..., None], A, R_)), 0, 255).astype(np.uint8)); I_.save(OUT + s); q.append(I_)
    print('planche couverte a %.0f %%, vides remplis' % (pl.mean()*100)); return q
from PIL import Image, ImageDraw, ImageFilter
m, b = etale(); K.compose(m, b).save(T + 'planche_usine.png'); print('livree recalee')

# baguettes de vitres : chrome dans la planche du jeu. Troisieme couche de notre livree, noir satine, posee par un masque dessine d'apres leurs UV0 (meme montage que les skins du jeu a 3 couches)
VERNIS = .3                                                                               # film satine : vue de biais, la porte vernie a 1 refletait le sol et paraissait transparente (L10, essai du 28/12/2026)
import json; from PIL import Image, ImageDraw, ImageFilter
m = np.asarray(Image.open('D:/rallye2_livree/tex/vivace_main_m.data.png').convert('L')); I_ = Image.new('L', (1024, 512)); d = ImageDraw.Draw(I_); n = 0
for k in Z.files:
    q = k.split('|')
    if q[2] == 'vivace' and q[4] == 'u' and ('door' in q[1] or q[1] == 'vivace_body'):
        for u in Z[k].reshape(-1, 3, 2) % 1:
            c = u.mean(0)
            if .24 < c[0] < .31 and .165 < c[1] < .235 and m[int((1 - c[1])*len(m)), int(c[0]*m.shape[1])] > 128: d.polygon([(a*1024, (1 - b)*512) for a, b in u], fill=255, outline=255); n += 1
I_.filter(ImageFilter.MaxFilter(5)).save(OUT + '_trim_o.data.png'); L = json.load(open(I + '/../Mod/cherrier_rally2/vehicles/vivace/cherrier_rally2_livery.materials.json', encoding='utf8')); s = L['vivace.skin.cherrier_rally2_works']
s['Stages'][2] = {'ambientOcclusionMap': '/vehicles/vivace/vivace_main_ao.data.png', 'baseColorFactor': [.012, .012, .013, 1], 'metallicFactor': 0, 'roughnessFactor': .38, 'normalMap': '/vehicles/vivace/vivace_main_nm.normal.png', 'opacityMap': '/vehicles/vivace/cherrier_rally2_works_trim_o.data.png'}; s['activeLayers'] = 3
s['Stages'][1]['clearCoatFactor'] = VERNIS      # le jeu multiplie le vernis de la peinture par ce nombre
json.dump(L, open(I + '/../3D/montage_ext/cherrier_rally2_livery.materials.json', 'w', encoding='utf8', newline='\n'), indent=1); print('baguettes noires : %d triangles masques' % n)
