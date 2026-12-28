# Grillage de la bouche basse avec le logo Raceware peint au pochoir (comme POLO sur la Polo GTI R5 et VLCAK sur une i20 N Rally2, References/rally2_photos).
#   python Outils/ext_calandre.py   -> 3D/ext_calandre.npz, 3D/textures_calandre/, 3D/montage_calandre/ (fichiers du jeu, a monter)
# Budget ecrit avant le dessin : 320 triangles (275 pour la grille du jeu au meme endroit), une planche 2048 x 512, aucun noeud ni poutre en plus.
# Suppose : metal deploye en losanges de 10 x 5 mm, brin de 1,6 mm (taille lue sur la photo de la Polo, pas dans un document).
import os, sys, json, uuid, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(I, '..'); D3 = R + '/3D/'; TX = D3 + 'textures_calandre/'; MO = D3 + 'montage_calandre/'
MAT = 'cherrier_rally2_grille_mesh'; NOM = 'cherrier_rally2_grille_lower'; PIECE = 'vivace_grille_wide_works_rally2'
BUDGET = 320; W, H = 2048, 512; LARG, HAUT = .880, .160; Z0 = .336; CX, CZ, BRIN = 10., 5., 1.6; LOGO = .680
def profondeur(P):                                                                        # y le plus avance de la tole, 1 point par mm : x -500..500, z 200..450
    D = np.full((250, 1000), 9.)
    for t in P:
        q = np.stack(((t[:, 0] + .5)*1000, (t[:, 2] - .2)*1000), 1); a = np.floor(q.min(0)).astype(int).clip(0); b = np.ceil(q.max(0)).astype(int)
        if a[0] >= 1000 or a[1] >= 250 or b.min() < 0: continue
        X, Z = np.meshgrid(np.arange(a[0], min(b[0] + 1, 1000)) + .5, np.arange(a[1], min(b[1] + 1, 250)) + .5); e1, e2 = q[1] - q[0], q[2] - q[0]; d = e1[0]*e2[1] - e1[1]*e2[0]
        if abs(d) < 1e-9: continue
        u = ((X - q[0, 0])*e2[1] - (Z - q[0, 1])*e2[0])/d; v = ((Z - q[0, 1])*e1[0] - (X - q[0, 0])*e1[1])/d; m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        y = t[0, 1] + u*(t[1, 1] - t[0, 1]) + v*(t[2, 1] - t[0, 1]); s = D[a[1]:a[1] + X.shape[0], a[0]:a[0] + X.shape[1]]; m &= y < s; s[m] = y[m]
    return D
def simplifie(P, tol):                                                                    # Douglas-Peucker
    if len(P) < 3: return P
    a, b = P[0], P[-1]; d = b - a; q = P - a; e = abs(q[:, 0]*d[1] - q[:, 1]*d[0])/(np.linalg.norm(d) + 1e-12); i = e.argmax()
    return np.array([a, b]) if e[i] < tol else np.concatenate((simplifie(P[:i + 1], tol)[:-1], simplifie(P[i:], tol)))
def decale(C, d):                                                                         # contour ferme, sens direct ; d > 0 vers l'exterieur
    a = np.roll(C, 1, 0); b = np.roll(C, -1, 0); n = lambda v: np.stack((v[:, 1], -v[:, 0]), 1)/np.linalg.norm(v, axis=1)[:, None]; n1, n2 = n(C - a), n(b - C); m = n1 + n2; return C + m*(d*2/np.maximum((m*m).sum(1), .8))[:, None]
def modele():
    E = np.load(D3 + 'ext_pieces.npz'); T = np.concatenate([E[k].reshape(-1, 3, 3) for k in E.files if k.endswith('|p') and k.startswith(('tole_bumper_wide_F', 'tole_bumper_skirt_a_F', 'lame0'))]); B = profondeur(T[T[:, :, 1].min(1) < -1.7]); vide = B > 5
    an = np.linspace(-np.pi/2, np.pi/2, 721); C = []                                        # moitie droite, en rayons depuis le centre (x etire : bouche tres large)
    for t in an:
        r = np.linspace(0, 1.4, 5601); x, z = r*np.cos(t)*.43, Z0 + r*np.sin(t)*.075; i = ((z - .2)*1000).astype(int).clip(0, 249); g, dr = vide[i, ((.5 + x)*1000).astype(int).clip(0, 999)], vide[i, ((.5 - x)*1000).astype(int).clip(0, 999)]; k = np.argmin(g & dr); C.append((x[k], z[k]))
    C = np.array(C); C[0, 0] = C[-1, 0] = 0; ouv = C.copy(); S = simplifie(C, .0011); S = np.concatenate([np.stack((np.linspace(a[0], b[0], n + 1)[:-1], np.linspace(a[1], b[1], n + 1)[:-1]), 1) for a, b in zip(S[:-1], S[1:]) for n in [max(1, round(abs(b[0] - a[0])/.105))]] + [S[-1:]])
    C = np.concatenate((S, (S*[-1, 1])[-2:0:-1])); ext = decale(C, .004); inte = decale(C, -.005)
    # pose : la tole au bord de l'ouverture donne le galbe ; le panneau passe 3 mm derriere elle au plus juste
    m = np.zeros_like(vide); [np.logical_or(m, np.roll(np.roll(vide, i, 0), j, 1), out=m) for i in range(-5, 6) for j in range(-5, 6) if i*i + j*j <= 26]; m &= ~vide; m[:50] = False; m[218:] = False; zi, xi = np.where(m); x, z, y = (xi + .5)/1000 - .5, .2 + (zi + .5)/1000, B[zi, xi]
    k = abs(x) < .45; x, z, y = x[k], z[k], y[k]; A = lambda x, z: np.stack((np.ones_like(x), x**2, x**4, x**6*4, (z - Z0)), -1); co = np.linalg.lstsq(A(x, z), y, rcond=None)[0]; co[0] += (y - A(x, z) @ co).max() + .003; f = lambda P, d=0.: np.stack((P[..., 0], A(P[..., 0], P[..., 1]) @ co + d, P[..., 1]), -1)
    print('ouverture %.0f x %.0f mm' % (2000*ouv[:, 0].max(), 1000*np.ptp(ouv[:, 1])), '; jeu derriere la tole %.1f a %.1f mm' % (((A(x, z) @ co) - y).min()*1000, ((A(x, z) @ co) - y).max()*1000), '; contour', len(C), 'points')
    P, N, G = [], [], []; n = len(C); j = (np.arange(n) + 1) % n
    def tri(p, g):                                                                        # faces tournees vers l'avant (y negatif)
        q = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); s = q[:, 1] > 0; p[s] = p[s][:, ::-1]; P.append(p); G.append(np.full(len(p), g))
    a, b = f(ext), f(inte); tri(np.concatenate((np.stack((a, a[j], b), 1), np.stack((a[j], b[j], b), 1))), 0); c = f(inte, .004)
    q = np.concatenate((np.stack((b, b[j], c), 1), np.stack((b[j], c[j], c), 1))); v = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s = (v*(q.mean(1) - [0, 0, Z0])*[1, 0, 9]).sum(1) > 0; q[s] = q[s][:, ::-1]; P.append(q); G.append(np.full(len(q), 1))                # pli, tourne vers le centre
    # grillage : bandes verticales entre le bas et le haut, coupees aux points du contour
    X = np.unique(np.round(np.r_[inte[:, 0], -inte[:, 0]], 6)); X = X[np.r_[True, np.diff(X) > .0006]]; dr = inte[inte[:, 0] >= -1e-9]; dr = dr[np.argsort(np.arctan2((dr[:, 1] - Z0)/.075, dr[:, 0]/.43))]; i = dr[:, 0].argmax(); ba, ha = dr[:i + 1], dr[i:][::-1]
    bas = np.interp(abs(X), ba[:, 0], ba[:, 1]); hau = np.interp(abs(X), ha[:, 0], ha[:, 1]); L, Q = f(np.stack((X, bas), 1), .004), f(np.stack((X, hau), 1), .004); t = np.concatenate((np.stack((L[:-1], L[1:], Q[:-1]), 1), np.stack((L[1:], Q[1:], Q[:-1]), 1))); t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]; tri(t, 2)
    P, G = np.concatenate(P), np.concatenate(G); nf = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nf /= np.linalg.norm(nf, axis=1)[:, None]
    e = 1e-4; pu = lambda P_: (A(P_[..., 0] + e, P_[..., 2]) @ co - A(P_[..., 0] - e, P_[..., 2]) @ co)/2/e; N = np.stack((pu(P), np.full(P.shape[:2], -1.), np.full(P.shape[:2], co[4])), -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); N[G == 1] = nf[G == 1][:, None]
    # planche : largeur developpee le long du galbe, donc le logo n'est pas tasse sur les cotes
    g = np.linspace(0, .46, 2000); arc = np.r_[0, np.cumsum(np.hypot(np.diff(g), np.diff(A(g, g*0 + Z0) @ co)))]; s = np.sign(P[..., 0])*np.interp(abs(P[..., 0]), g, arc); U = np.stack((.5 + s/LARG, .5 + (P[..., 2] - Z0)/HAUT), -1); pl = G == 1; U[pl] = np.stack((U[pl][..., 0], np.full(U[pl].shape[:2], .004)), -1) ; assert U.min() >= 0 and U.max() <= 1, (U.min((0, 1)), U.max((0, 1)))
    print(len(P), 'triangles (budget %d)' % BUDGET, [int((G == i).sum()) for i in range(3)]); assert len(P) <= BUDGET; ci = decale(C, -.005); si = np.sign(ci[:, 0])*np.interp(abs(ci[:, 0]), g, arc); np.savez(D3 + 'ext_calandre.npz', p=P, n=N, u=U, g=G); return P, N, U, np.stack((si, ci[:, 1]), 1)
def bruit(h, w, pas, rg): return np.asarray(Image.fromarray(rg.random((h//pas + 3, w//pas + 3)).astype(np.float32)).resize((w, h), Image.BICUBIC))
def lisse(a):
    for e in (0, 1): a = (np.roll(a, 1, e) + 2*a + np.roll(a, -1, e))/4
    return a
def planche(C):                                                                           # calculee 3 fois plus fine puis reduite ; le fond des trous garde la couleur, sinon le logo palit de loin
    K = 3; w, h = W*K, H*K; rg = np.random.default_rng(7); x = ((np.arange(w) + .5)/w - .5)*LARG*1000; z = (.5 - (np.arange(h) + .5)/h)*HAUT*1000; X, Z = np.meshgrid(x.astype(np.float32), z.astype(np.float32))
    def trou(ox, oz): a = abs((X + ox + CX/2) % CX - CX/2)/(CX/2 - BRIN*.98); b = abs((Z + oz + CZ/2) % CZ - CZ/2)/(CZ/2 - BRIN*.49); return (a**1.25 + b**1.25)**(1/1.25)
    d = np.minimum(trou(0, 0), trou(CX/2, CZ/2)); brin = np.clip((d - 1)/.05 + .5, 0, 1); bombe = np.clip((d - 1)/.45, 0, 1)**.5
    from PIL import ImageDraw; im = Image.new('L', (w, h), 255); ImageDraw.Draw(im).polygon([((.5 + a/LARG)*w, (.5 - (b - Z0)/HAUT)*h) for a, b in C], fill=0); cadre = np.asarray(im, np.float32)/255; plein = np.maximum(brin, cadre)
    lg = Image.open(D3 + 'logo_raceware.png').getchannel('A'); lw = round(LOGO/LARG*w); lh = round(LOGO*lg.height/lg.width/HAUT*h); po = Image.new('L', (w, h), 0); po.paste(lg.resize((lw, lh), Image.LANCZOS), ((w - lw)//2, (h - lh)//2)); print('logo %.0f x %.0f mm' % (LOGO*1000, LOGO*1000*lg.height/lg.width))
    net = np.asarray(po.filter(ImageFilter.GaussianBlur(2.2)), np.float32)/255; flou = np.asarray(po.filter(ImageFilter.GaussianBlur(22)), np.float32)/255; g1, g2, g3 = bruit(h, w, 5, rg), bruit(h, w, 40, rg), bruit(h, w, 260, rg)
    pe = np.clip((net - .5)*3.2 + .5 + (g1 - .5)*.5, 0, 1); pe = np.maximum(pe*(.80 + .20*bombe), flou*.16*(g1 > .45))                                     # bord net du pochoir, leger voile de bombe autour
    ecl = np.zeros((h, w), np.float32); cy, cx, r = rg.uniform(0, h, 900), rg.uniform(0, w, 900), rg.gamma(2., 1.6, 900) + 2.
    for a, b, c in zip(cy, cx, r):                                                        # impacts de gravillons, plus nombreux en bas
        if rg.random() > .35 + .65*a/h: continue
        i0, i1, j0, j1 = int(max(a - c*2, 0)), int(a + c*2 + 1), int(max(b - c*2, 0)), int(b + c*2 + 1); s = ecl[i0:i1, j0:j1]; yy, xx = np.mgrid[i0:i0 + s.shape[0], j0:j0 + s.shape[1]]; np.maximum(s, np.clip(1.4 - np.hypot((yy - a)/1.1, xx - b)/c, 0, 1), out=s)
    pe = pe*(1 - .92*ecl*(g1 > .3)); bas = np.clip(.62 - (Z + 70)/140, 0, 1); pous = np.clip((.10 + .55*bas)*(.35 + 1.1*g2)*(.5 + g3), 0, .55)*(1.15 - .55*bombe)
    noir = np.array((.0105, .0105, .0115)); blanc = np.array((.80, .80, .775)); metal = np.array((.16, .16, .165)); terre = np.array((.155, .125, .092)); co = noir*(1 + .5*(g1[..., None] - .5)) ; co = co*(1 - pe[..., None]) + blanc*(.90 + .14*g2[..., None])*pe[..., None]; me = ecl*(ecl > .85)*(g1 > .55); co = co*(1 - me[..., None]) + metal*me[..., None]; co = co*(1 - .55*pous[..., None]) + terre*.55*pous[..., None]
    ombre = np.where(cadre > .5, 1, .62 + .38*bombe)*np.where(brin > .02, 1, .8); co *= ombre[..., None]; ru = np.clip(.46 + .10*(g1 - .5) + .06*pe + .60*pous - .10*me, .2, .95)
    # relief : brins bombes et tordus (metal deploye), epaisseur de peinture, cadre plat
    ht = bombe*.45 + pe*.05 - ecl*.05; ht = np.where(cadre > .5, .5 + .02*g1 - ecl*.05, ht); ht = lisse(lisse(ht)); mx, mz = LARG*1000/w, HAUT*1000/h; gx = np.gradient(ht, axis=1)/mx; gz = -np.gradient(ht, axis=0)/mz; to = np.where(cadre > .5, 0, .22*brin)
    no = np.stack((-gx*.9, -gz*.9 + to, np.ones_like(ht)), -1); no /= np.linalg.norm(no, axis=-1, keepdims=True)
    red = lambda a: a.reshape(H, K, W, K, -1).mean((1, 3)); sr = lambda c: np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055); sv = lambda a, s: Image.fromarray(np.uint8(np.clip(a, 0, 1)*255 + .5).squeeze()).save(TX + MAT + s, optimize=True); n_ = red(no); n_ /= np.linalg.norm(n_, axis=-1, keepdims=True); op = red(plein)
    os.makedirs(TX, exist_ok=True); sv(sr(red(co)), '_b.color.png'); sv(op, '_a.data.png'); sv(red(ru), '_r.data.png'); sv(n_*.5 + .5, '_nm.normal.png'); dedans = red(cadre)[..., 0] < .01; print('metal plein : %.0f %% du grillage' % (100*op[dedans].mean()))
def jeu(P, N, U):
    import shutil; os.makedirs(MO, exist_ok=True); X = np.round(np.concatenate((P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2)), 1), 5) + 0.; V, i = np.unique(X, axis=0, return_inverse=True); i = i.ravel(); f = NOM; fm = lambda a: ' '.join(('%.5f' % v).rstrip('0').rstrip('.') for v in a.ravel())
    src = lambda s, a, nm: '<source id="%s-%s"><float_array id="%s-%s-a" count="%d">%s</float_array><technique_common><accessor source="#%s-%s-a" count="%d" stride="%d">%s</accessor></technique_common></source>\n' % (f, s, f, s, a.size, fm(a), f, s, len(a), len(nm), ''.join('<param name="%s" type="float"/>' % q for q in nm))
    g = '<geometry id="%s-mesh" name="%s"><mesh>\n%s%s%s<vertices id="%s-vtx"><input semantic="POSITION" source="#%s-pos"/></vertices>\n<triangles material="%s-material" count="%d"><input semantic="VERTEX" source="#%s-vtx" offset="0"/><input semantic="NORMAL" source="#%s-nor" offset="0"/><input semantic="TEXCOORD" source="#%s-uv" offset="0" set="0"/><p>%s</p></triangles>\n</mesh></geometry>\n' % (f, f, src('pos', V[:, :3], 'XYZ'), src('nor', V[:, 3:6], 'XYZ'), src('uv', V[:, 6:], 'ST'), f, f, MAT, len(P), f, f, f, ' '.join(map(str, i)))
    n = '<node id="%s" name="%s" type="NODE"><matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix><instance_geometry url="#%s-mesh" name="%s"><bind_material><technique_common><instance_material symbol="%s-material" target="#%s-material"/></technique_common></bind_material></instance_geometry></node>\n' % (f, f, f, f, MAT, MAT)
    open(MO + 'cherrier_rally2_grille.dae', 'w', newline='\n').write('<?xml version="1.0" encoding="utf-8"?>\n<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">\n<asset><contributor><author>Raceware</author></contributor><created>2026-12-27T00:00:00</created><modified>2026-12-27T00:00:00</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>\n<library_effects><effect id="%s-effect"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.2 0.2 0.2 1</color></diffuse></lambert></technique></profile_COMMON></effect></library_effects>\n<library_materials><material id="%s-material" name="%s"><instance_effect url="#%s-effect"/></material></library_materials>\n<library_geometries>\n%s</library_geometries>\n<library_visual_scenes><visual_scene id="Scene" name="Scene">\n%s</visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>\n' % (MAT, MAT, MAT, MAT, g, n))
    t = lambda s: '/vehicles/vivace/%s%s.png' % (MAT, s); st = {'baseColorMap': t('_b.color'), 'opacityMap': t('_a.data'), 'normalMap': t('_nm.normal'), 'roughnessMap': t('_r.data'), 'metallicFactor': 0, 'roughnessFactor': 1}
    json.dump({MAT: {'name': MAT, 'mapTo': MAT, 'class': 'Material', 'persistentId': str(uuid.uuid5(uuid.NAMESPACE_URL, 'raceware/' + MAT)), 'Stages': [st, {}, {}, {}], 'alphaRef': 60, 'alphaTest': True, 'doubleSided': True, 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'version': 1.5}}, open(MO + MAT + '.materials.json', 'w', newline='\n'), indent=2)
    # la grille haute reste celle du jeu, appelee par son nom ; la notre s'ajoute dans la meme piece, donc rien a changer dans le pare-chocs
    open(MO + 'vivace_rally2_grille.jbeam', 'w', newline='\n').write('{\n"%s": {\n    "information": {"authors": "Raceware", "name": "Rally2 Works Front Grille", "value": 340},\n    "slotType": "vivace_grille_wide",\n    "flexbodies": [\n        ["mesh", "[group]:", "nonFlexMaterials"],\n        ["vivace_grille_wide_a", ["vivace_bumper_F"]],\n        ["%s", ["vivace_bumper_F"]],\n    ],\n},\n}\n' % (PIECE, NOM))
    json.dump({'vivace_grille_wide': PIECE}, open(MO + 'configuration.json', 'w', newline='\n'), indent=1); [shutil.copyfile(TX + q, MO + q) for q in os.listdir(TX)]; print(len(V), 'points ;', sum(os.path.getsize(MO + q) for q in os.listdir(MO))//1024, 'Ko dans', os.path.normpath(MO))
if __name__ == '__main__': P, N, U, C = modele(); planche(C); jeu(P, N, U)
