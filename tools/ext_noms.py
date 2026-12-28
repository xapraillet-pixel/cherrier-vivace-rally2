# Noms de l'equipage sur les vitres de portes arriere, lies a la livree.   python Outils/ext_noms.py   apres ext_jbeam, ext_export et ext_livree
# Regle : WRC 2024, article 28.1 (meme article en 2025) : initiale et nom, puis drapeau, Helvetica blanc, 6 cm de haut, trait de 1 cm, pilote au-dessus des deux cotes de la voiture.
# Choix du pilote d'essai (28/12/2026), different du reglement : a droite, cote copilote, c'est le copilote qui est en haut. Planche en deux moities, haut = vitre gauche, bas = vitre droite.
# Montage comme le camion du jeu (hirochi_heavy_machinery_decals) : un film a part, invisible par defaut, que chaque livree remplit avec <matiere>.skin.<livree>. Budget : 120 triangles.
import os, sys, json, uuid, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_export as X
PILOTE, COPILOTE = ('T. Renard', 'be'), ('U. Figue', 'be')                                # drapeau : be (le pilote d'essai, 28/12/2026), fr, ch, it, lu
OUT = X.OUT + '/'; N = 'cherrier_rally2_crew'; A = '/vehicles/vivace/'; W, H, SS = 2048, 1024, 3; LIVREE = 'cherrier_rally2_works'
DRAP = {'fr': ('v', (0, 38, 122), (238, 238, 236), (206, 20, 38)), 'be': ('v', (18, 18, 18), (250, 208, 40), (206, 20, 38)), 'it': ('v', (0, 128, 62), (238, 238, 236), (198, 30, 42)), 'lu': ('h', (214, 30, 44), (238, 238, 236), (0, 150, 210)), 'ch': None}

# --- film : les memes triangles que la vitre, 1 mm plus loin, donc il ne la traverse jamais, meme pliee. Repere couche sur le bas de la vitre, lu dans le bon sens des deux cotes
o = np.array((.355, 1.001)); e = np.array((.564, .032)); e /= np.linalg.norm(e); up = np.array((-e[1], e[0])); M, cadre = {}, None
for c, s in (('L', 1), ('R', -1)):
    m, P, Nn, U, _ = X.attr('vitres0_%s|plexi' % c + '') if 'vitres0_%s|plexi' % c in X.W.Z else (None,)*5
    g = P.mean(1); k = (g[:, 1] > .35) & (g[:, 1] < .96) & (U[..., 1].min(1) > .49) & (U[..., 0].max(1) < .895) & (np.ptp(P[..., 1], axis=1) > .05); k &= (P[..., 1].max(1) < .965); P, Nn = P[k], Nn[k]
    q = P[..., 1:] - o; ab = np.stack((q @ e, q @ up), -1)
    if cadre is None: cadre = np.array([(ab[..., 0].min() + ab[..., 0].max())/2, (ab[..., 1].min() + ab[..., 1].max())/2]); h = max(np.ptp(ab[..., 1]), np.ptp(ab[..., 0])/2)*1.01; bord = ab
    uv = np.stack((.5 + s*(ab[..., 0] - cadre[0])/(2*h), .5 + (ab[..., 1] - cadre[1])/h), -1); assert uv.min() >= 0 and uv.max() <= 1; u2 = uv.copy(); u2[..., 1] = uv[..., 1]/2 + (.5 if c == 'L' else 0); M['%s_R%s' % (N, c)] = {N: [P + Nn*.001, Nn, u2, u2]}; print(c, len(P), 'triangles')
PX = W/(2*h*1000); print('%.2f pixels par mm, film de %.0f x %.0f mm' % (PX, 2000*h, 1000*h))
X.dae(M, OUT + N + '.dae')

# --- dessin, en mm depuis le milieu du bas de la vitre (x) et le bas de la vitre (y)
px = lambda x, y: ((W/2 + x*PX)*SS, (H/2 - (y - cadre[1]*1000)*PX)*SS)
def dessin(haut, bas):
    al = Image.new('L', (W*SS, H*SS), 0); co = Image.new('RGB', al.size, (226, 226, 223)); da, dc = ImageDraw.Draw(al), ImageDraw.Draw(co)
    E = 1.15; ref = ImageFont.truetype('arial.ttf', 1000); cap = -ref.getbbox('H', anchor='ls')[1]/1000; F = ImageFont.truetype('arial.ttf', round((60 - 2*E)/cap*PX*SS)); e_ = round(E*PX*SS)   # Arial = dessin d'Helvetica ; trait epaissi a 1 cm
    larg = lambda t: da.textlength(t, font=F)/PX/SS + 2*E
    FL, FH, EC = 84, 56, 16; bloc = max(larg(t) for t, _ in (PILOTE, COPILOTE)) + EC + FL; x1 = bloc/2; print('bloc de %.0f mm de large, noms' % bloc, [round(larg(t)) for t, _ in (PILOTE, COPILOTE)])
    for (t, d), y in ((haut, 130), (bas, 44)):
        a, b = px(x1 - FL - EC - E, y + E); da.text((a, b), t, font=F, fill=255, anchor='rs', stroke_width=e_, stroke_fill=255)
        (a0, b1), (a1, b0) = px(x1 - FL, y + 2), px(x1, y + 2 + FH); da.rounded_rectangle((a0, b0, a1, b1), 2*PX*SS, fill=255); q = DRAP[d]
        if q is None: dc.rectangle((a0, b0, a1, b1), fill=(206, 20, 38)); cx, cy, r, z = (a0 + a1)/2, (b0 + b1)/2, FH*.31*PX*SS, FH*.10*PX*SS; dc.rectangle((cx - r, cy - z, cx + r, cy + z), fill=(238,)*3); dc.rectangle((cx - z, cy - r, cx + z, cy + r), fill=(238,)*3)
        else:
            for i, k in enumerate(q[1:]): dc.rectangle((a0 + (a1 - a0)*i/3 - (8 if i == 0 else 0), b0 - 8, a0 + (a1 - a0)*(i + 1)/3 + (8 if i == 2 else 0), b1 + 8) if q[0] == 'v' else (a0 - 8, b0 + (b1 - b0)*i/3, a1 + 8, b0 + (b1 - b0)*(i + 1)/3), fill=k)
        dc.rounded_rectangle((a0 - 2, b0 - 2, a1 + 2, b1 + 2), 2*PX*SS, outline=(232, 232, 229), width=round(1.8*PX*SS))      # lisere blanc : la bande noire se perdrait sur la vitre sombre
    al = al.resize((W, H), Image.BOX); c = np.asarray(co.resize((W, H), Image.BOX), np.float32)
    r = np.random.default_rng(5); f = lambda n: np.asarray(Image.fromarray(r.normal(size=(H//n + 3, W//n + 3)).astype(np.float32)).resize((W, H), Image.BICUBIC)); yy = np.linspace(0, 1, H)[:, None]
    sale = np.clip(.05 + .035*f(150) + .02*f(14) + .10*np.clip((yy - .55)/.45, 0, 1), 0, .3)[..., None]; c = c*(1 - sale) + np.array((128, 116, 98))*sale        # voile de poussiere, plus fort en bas, comme sur la vitre
    return Image.fromarray(np.uint8(np.clip(c + .5, 0, 255))), al
(ga, al), (dr, al2) = dessin(PILOTE, COPILOTE), dessin(COPILOTE, PILOTE); planche = lambda m, a, b: (lambda p: (p.paste(a, (0, 0)), p.paste(b, (0, H)), p)[2])(Image.new(m, (W, 2*H)))
planche('RGB', ga, dr).save(OUT + LIVREE + '_crew_b.color.png'); planche('L', al, al2).save(OUT + LIVREE + '_crew_o.data.png')

# --- matieres : film vide par defaut, noms avec notre livree seulement
def mat(n, s, **x): return {'name': n, 'mapTo': n, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + n)), 'Stages': [s, {}, {}, {}], 'castShadows': False, 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'version': 1.5, **x}
plein = lambda b, o_: {'baseColorMap': b, 'opacityMap': o_, 'metallicFactor': 0, 'roughnessFactor': .38}; coupe = {'alphaTest': True, 'alphaRef': 110, 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'doubleSided': True}
J = {N: mat(N, {'opacityFactor': 0}, translucent=True, translucentBlendOp='PreMulAlpha'), N + '.skin.' + LIVREE: mat(N + '.skin.' + LIVREE, plein(A + LIVREE + '_crew_b.color.png', A + LIVREE + '_crew_o.data.png'), **coupe)}
json.dump(J, open(OUT + N + '.materials.json', 'w', newline='\n'), indent=2)

# --- film ajoute aux deux vitres arriere (a refaire si ext_jbeam.py est relance)
f_ = OUT + 'vivace_rally2_panels.jbeam'; t = open(f_, encoding='utf8').read()
for c in 'LR':
    a = '        ["cherrier_rally2_window_R%s", ["vivace_door_R%s"]],\n' % (c, c); b = a.replace('window_R', 'crew_R'); assert t.count(a) == 1, 'vitre introuvable dans le jbeam'
    if b not in t: t = t.replace(a, a + b)
open(f_, 'w', encoding='utf8', newline='\n').write(t)

# --- dossier pour les moddeurs : planche vierge, gabarit, exemple
D = OUT + N + '_template/'; os.makedirs(D, exist_ok=True); Image.new('RGB', (W, 2*H), (255,)*3).save(D + 'blank_crew_b.color.png'); Image.new('L', (W, 2*H), 0).save(D + 'blank_crew_o.data.png')
g = Image.new('RGB', (W, H), (52, 56, 60)); d = ImageDraw.Draw(g); pt = lambda p: ((.5 + (p[0] - cadre[0])/(2*h))*W, (.5 - (p[1] - cadre[1])/h)*H); mv = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(mv)
for T in bord: dv.polygon([pt(p) for p in T], fill=255)
b = np.asarray(mv) > 0; b2 = b & b[:, ::-1]; sur = np.asarray(Image.fromarray(np.uint8(b2*255)).filter(ImageFilter.BoxBlur(round(20*PX)))) > 253; im = np.asarray(g).copy(); im[b] = (84, 90, 96); im[b2] = (110, 118, 126); im[sur] = (58, 112, 84); g = Image.fromarray(im); d = ImageDraw.Draw(g); fp = ImageFont.truetype('arial.ttf', 34)
g.paste((232,)*3, (0, 0), al.point(lambda v: v//2))
for t_, y in (('DRIVER BASELINE (130 mm)', 130), ('CO-DRIVER BASELINE (44 mm)', 44)): yp = px(0, y)[1]/SS; d.line((0, yp, W, yp), fill=(255, 190, 60), width=2); d.text((12, yp + 4), t_, font=ImageFont.truetype('arial.ttf', 22), fill=(255, 190, 60))
d.text((W/2, 40), 'GUIDE ONLY - green = clear glass on both sides, grey = black border and glass edge - %.2f px = 1 mm' % PX, font=fp, fill=(255, 255, 255), anchor='mt'); g.save(D + 'guide.png')
open(D + 'README.txt', 'w', newline='\n').write('''REAR DOOR WINDOW DECALS - template for livery makers

The rear door windows carry a clear film. It is empty by default, and each livery can fill it.
Change the livery and the names change with it. A livery without this material leaves the glass clear.

Files
  blank_crew_b.color.png   empty colour sheet, 2048 x 2048: top half = left window, bottom half = right window
  blank_crew_o.data.png    empty opacity sheet: black = clear glass, white = sticker
  guide.png                window outline, safe area and text lines for one half (do not ship it)

How to
  1. Copy the two blank sheets, rename them for your livery, and draw on them.
     Text is written the normal way round. Each side has its own half of the sheet.
  2. Put them in vehicles/vivace/ in your own mod.
  3. In your mod, add this to a file ending in .materials.json. Replace MYSKIN with the "globalSkin" name of your livery:

%s

Real rally rule (FIA WRC, art. 28.1): initial and surname, then the flag, white Helvetica,
60 mm high with a 10 mm stroke, driver on top on both sides of the car.
Our works livery puts the co-driver on top on the co-driver's side.
''' % json.dumps({N + '.skin.MYSKIN': {k: v for k, v in mat(N + '.skin.MYSKIN', plein(A + 'MYSKIN_crew_b.color.png', A + 'MYSKIN_crew_o.data.png'), **coupe).items() if k != 'persistentId'}}, indent=2))

# --- scene pour les images, copie a part
Z = np.load('D:/rallye2_livree/scene_ext.npz'); S = {k: Z[k] for k in Z.files}; os.makedirs('D:/rallye2_noms', exist_ok=True)
for i, (n, q) in enumerate(M.items()): S.update({'%d|%s|%s|%s|%s' % (980 + i, n, N, n, c): a.reshape(-1, a.shape[-1]).astype(np.float32) for c, a in zip('pnuv', q[N])})
np.savez('D:/rallye2_noms/scene.npz', **S); print('ecrit :', sum(len(q[N][0]) for q in M.values()), 'triangles')
