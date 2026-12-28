# blender -b -P Outils/hab_cuisson.py [-- px]   : retire les faces jamais visibles, range la planche, cuit relief / couleurs / ombres.  Suite : python Outils/hab_textures.py
import bpy, sys, os, numpy as np, math, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import hab_modele as B; from mathutils.bvhtree import BVHTree; from hab_liste import OTE, DASH
ar = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; PX = int(ar[0]) if ar else 2048; TMP = 'D:/rallye2_hab/'; t0 = time.time(); L = [p for p in B.tout() if p.nom not in B.OUTILLAGE]; PR = [q for p in L for q in p.L]
DET = {'daim': 'suede', 'jaune_cuir': 'suede', 'tissu': 'fabric', 'maille': 'fabric', 'mousse': 'foam', 'carbone': 'carbon'}      # matiere repetee ajoutee par le jeu
# 1. faces jamais visibles (portes, hayon et toit retires) : on les enleve
V = np.load(TMP + 'scene.npz'); W = np.load(TMP + 'roue.npz'); car = [S_[k].reshape(-1, 3, 3) for S_ in (V, W) for k in S_.files if k.endswith('|p') and not k.split('|')[1].startswith(OTE + ('vivace_door', 'vivace_driveshaft', 'vivace_roof', 'vivace_tailgate', 'vivace_hatch', 'vivace_mirror')) and 'glass' not in k.split('|')[2] and 'invisible' not in k.split('|')[2] and 'character' not in k]
car = np.concatenate(car); tous = np.concatenate([q.t[0] for q in PR] + [car]); arb = BVHTree.FromPolygons(tous.reshape(-1, 3).tolist(), np.arange(3*len(tous)).reshape(-1, 3).tolist())
g = (1 + 5**.5)/2; n = 90; i = np.arange(n); z = 1 - (2*i + 1)/n; DIR = np.stack((np.sqrt(1 - z*z)*np.cos(2*np.pi*i/g), np.sqrt(1 - z*z)*np.sin(2*np.pi*i/g), z), 1); DIR = DIR[DIR[:, 2] > -.6]
BA = np.array([(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.48, .48, .04), (.04, .48, .48), (.48, .04, .48)]); avant = apres = 0
for q in PR:
    T, N, C, U = q.t; nf = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nf /= np.linalg.norm(nf, axis=1)[:, None]; vu = np.full(len(T), q.nom in B.MOBILES)
    for k in range(len(T)) if not vu.all() else ():
        P = BA @ T[k] + nf[k]*.0006
        for d in DIR[DIR @ nf[k] > .08]:
            if any(arb.ray_cast(p, d, .9)[0] is None for p in P): vu[k] = True; break
    q.vu = vu
for q in PR:                                                                             # pieces repetees : memes faces gardees partout
    F_ = [k for k in PR if getattr(q, 'part', None) and getattr(k, 'part', 0) == q.part and len(k.vu) == len(q.vu)] or [q]; q.v2 = np.any([k.vu for k in F_], 0)
for q in PR: T, N, C, U = q.t; vu = q.v2; avant += len(T); apres += vu.sum(); q.t = (T[vu], N[vu], C[vu], U[vu])
print('faces', avant, '->', apres, 'visibles   %.0f s' % (time.time() - t0)); PR = [q for q in PR if len(q.t[0])]
# 2. planche : chaque morceau dans un rectangle, echelle commune ponderee par l'importance
PLEIN = {'baquet_G': .42, 'baquet_D': .42, 'mousse_G': .40, 'mousse_D': .40, 'porte_AVG': .5, 'porte_AVD': .5, 'porte_ARG': .5, 'porte_ARD': .5, 'trousse': .6, 'support_G': .6, 'support_D': .6, 'socle_pedalier': .7}      # grandes surfaces : leur grain vient des matieres repetees, la planche n'y porte que coutures et ombres
for q in PR: q.dens *= PLEIN.get(q.nom, 1) if q.dens < 2 else 1
def pareil(q, k):                                                                        # meme forme repetee : memes triangles, memes cartes a 15 mm pres
    if not getattr(q, 'part', None) or getattr(k, 'part', 0) != q.part or len(k.t[0]) != len(q.t[0]) or (k.t[2] != q.t[2]).any(): return False
    return all(abs((q.t[3][m] - q.t[3][m].reshape(-1, 2).min(0)) - (k.t[3][m] - k.t[3][m].reshape(-1, 2).min(0))).max() < .015 for m in (q.t[2] == c for c in np.unique(q.t[2])))
R = []
for a, q in enumerate(PR):
    T, N, C, U = q.t; q.chef = next(i for i, k in enumerate(PR) if k is q or k.chef == i and pareil(q, k)) if a else 0
    if q.chef != a: continue
    for c in np.unique(C): k = C == c; u0 = U[k].reshape(-1, 2).min(0); t = U[k].reshape(-1, 2).max(0) - u0; R.append([a, c, k, u0, t, q.dens])
def range_(ech):
    sky = [(0, 0, PX)]; pos = []; o = sorted(range(len(R)), key=lambda i: -max(R[i][4]*min(R[i][5]*ech, (PX - 12)/max(R[i][4]))))
    for i in o:
        d = min(R[i][5]*ech, (PX - 12)/max(R[i][4])); w, h = [int(math.ceil(x*d)) + 6 for x in R[i][4]]; best = None
        for rot, (a, b) in enumerate(((w, h), (h, w))):
            for j in range(len(sky)):
                x = sky[j][0]
                if x + a > PX: break
                y = 0; k = j; r = a
                while r > 0 and k < len(sky): y = max(y, sky[k][1]); r -= sky[k][2] - (0); k += 1
                if y + b <= PX and (best is None or (y + b, x) < best[0]): best = ((y + b, x), x, y, a, b, rot)
        if best is None: return None
        _, x, y, a, b, rot = best; pos.append((i, x, y, rot, d)); N_ = []
        for sx, sy, sl in sky:
            if sx + sl <= x or sx >= x + a: N_.append((sx, sy, sl)); continue
            if sx < x: N_.append((sx, sy, x - sx))
            if sx + sl > x + a: N_.append((x + a, sy, sx + sl - x - a))
        N_.append((x, y + b, a)); N_.sort(); sky = []
        for s in N_:
            if sky and sky[-1][1] == s[1] and sky[-1][0] + sky[-1][2] == s[0]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return pos
a, b, POS = 200., 4000., None
for _ in range(11):
    m = (a + b)/2; p = range_(m)
    if p: a, POS = m, p
    else: b = m
UV = [np.zeros((len(q.t[0]), 3, 2)) for q in PR]; CART = []
for i, x, y, rot, d in POS:
    k, c, m, u0, t, _ = R[i]; u = (PR[k].t[3][m] - u0)*d
    if rot: u = np.stack((t[1]*d - u[..., 1], u[..., 0]), -1)                             # vraie rotation, jamais un miroir
    UV[k][m] = (u + [x + 3, y + 3])/PX; w, h = (t*d)[::-1] if rot else t*d; CART.append((k, x, y, int(math.ceil(w)) + 6, int(math.ceil(h)) + 6, rot, d, list(B.MAT).index(PR[k].mats[c]), t[0], t[1]))
print('planche : %.2f px/mm pour un poids de 1, %d morceaux' % (a/1000, len(R)))
for a, q in enumerate(PR):
    if q.chef != a:                                                                       # copie des places de la premiere
        T, N, C, U = q.t; Q = PR[q.chef].t
        for c in np.unique(C): m, k = C == c, Q[2] == c; d = (U[m] - U[m].reshape(-1, 2).min(0)) - (Q[3][k] - Q[3][k].reshape(-1, 2).min(0)); assert abs(d).max() < .015 and len(T) == len(Q[0]), (q.nom, q.part, c, abs(d).max()); UV[a][m] = UV[q.chef][k]
print('copies sans place supplementaire :', sum(q.chef != a for a, q in enumerate(PR)))
def postes():
    S_ = {}
    for c in CART: k = (PR[c[0]].nom, NM_[c[7]], round(PR[c[0]].dens, 2)); S_[k] = S_.get(k, 0) + c[3]*c[4]
    print('planche, plus gros postes :'); [print('   %-18s %-12s poids %.2f  %4.1f%%' % (*k, 100*v/PX/PX)) for k, v in sorted(S_.items(), key=lambda t: -t[1])[:34]]
NM_ = list(B.MAT); postes()
if 'range' in ar: raise SystemExit
import pickle; pickle.dump([(q.t[0], UV[a]*PX, q.SG) for a, q in enumerate(PR) if q.chef == a and hasattr(q, 'SG')], open(TMP + 'signes.pkl', 'wb'))
# 3. cuisson, chaque forme dans sa case pour que les voisines ne se melangent pas
nc = int(math.ceil(len(PR)**.5)); CASE = [np.array([(k % nc)*2. + 5, (k//nc)*2. + 5, 0]) - q.t[0].reshape(-1, 3).mean(0) for k, q in enumerate(PR)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; NM = list(B.MAT)
def maille(nom, P, N, uv=None):
    me = bpy.data.meshes.new(nom); me.from_pydata(P.reshape(-1, 3), [], np.arange(P.size//3).reshape(-1, 3)); l = me.uv_layers.new(name='u'); l.data.foreach_set('uv', uv.astype(np.float32).ravel()); me.shade_smooth(); me.normals_split_custom_set(N.reshape(-1, 3)); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
Uv = np.concatenate(UV); CH = [k for k, q in enumerate(PR) if q.chef == k]; Uc = np.concatenate([UV[k] for k in CH]); bas = maille('bas', np.concatenate([PR[k].t[0] + CASE[k] for k in CH]), np.concatenate([PR[k].t[1] for k in CH]), Uc)
P, F, I = [], [], []; o = 0
for q, c in zip(PR, CASE):
    for m, v, f in q.H: P.append(v + c); F.append(f + o); o += len(v); I.append(np.full(len(f), NM.index(m)))
P, F, I = np.concatenate(P), np.concatenate(F), np.concatenate(I); me = bpy.data.meshes.new('haut'); me.from_pydata(P, [], F); me.shade_smooth(); me.set_sharp_from_angle(angle=.75)
TAB = np.array([(*B.MAT[m][0], 1) for m in NM]); at = me.attributes.new('coul', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', TAB[I].astype(np.float32).ravel()); T2 = np.array([(B.MAT[m][2], B.MAT[m][1], k/64, 1) for k, m in enumerate(NM)]); at = me.attributes.new('rmi', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', T2[I].astype(np.float32).ravel())
haut = bpy.data.objects.new('haut', me); sc.collection.objects.link(haut); print('detaille : %d triangles' % len(F))
mh = bpy.data.materials.new('h'); mh.use_nodes = True; nt = mh.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'coul'; out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs['Color'], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0]); me.materials.append(mh)
mb = bpy.data.materials.new('b'); mb.use_nodes = True; tn = mb.node_tree.nodes.new('ShaderNodeTexImage'); mb.node_tree.nodes.active = tn; bas.data.materials.append(mb)
w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .02
from mathutils.bvhtree import BVHTree                                                    # cage : chaque piece part juste au-dessus de son detail le plus haut (voir outil_cuisson.py)
EXT = []
for k in CH:
    Tk = PR[k].t[0]; bv_ = BVHTree.FromPolygons(Tk.reshape(-1, 3).tolist(), np.arange(Tk.size//3).reshape(-1, 3).tolist()); nt_ = np.cross(Tk[:, 1] - Tk[:, 0], Tk[:, 2] - Tk[:, 0]); nt_ /= np.maximum(np.linalg.norm(nt_, axis=1), 1e-12)[:, None]; nt_ *= np.sign((nt_*PR[k].t[1].mean(1)).sum(1))[:, None]; ex = .0040
    for _, v, _f in PR[k].H:
        for x in v[::max(1, len(v)//6000)]: lo_, _n, i_, _d = bv_.find_nearest(x.tolist()); ex = max(ex, float((x - np.array(lo_)) @ nt_[i_]) + .0015)
    EXT.append(min(ex, .025))
print('cage : %s' % ', '.join('%s %.1f mm' % (PR[k].nom, 1000*e) for k, e in zip(CH, EXT) if e > .0075)); cage = maille('cage', np.concatenate([PR[k].t[0] + CASE[k] + PR[k].t[1]*e for k, e in zip(CH, EXT)]), np.concatenate([PR[k].t[1] for k in CH]), Uc); cage.hide_render = True
def cuit(nom, type_, ech, sel=True, **k):
    im = bpy.data.images.new(nom, PX, PX, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn.image = im; sc.cycles.samples = ech; bpy.ops.object.select_all(action='DESELECT'); haut.select_set(sel); cible = k.pop('cible', bas); cible.select_set(True); bpy.context.view_layer.objects.active = cible
    bpy.ops.object.bake(type=type_, use_selected_to_active=sel, use_cage=sel, cage_object='cage' if sel else '', cage_extrusion=0, max_ray_distance=.0, margin=k.pop('margin', 6), margin_type='EXTEND', **k); a = np.empty(PX*PX*4, np.float32); im.pixels.foreach_get(a); np.save(TMP + 'cuit_%s.npy' % nom, a.reshape(PX, PX, 4)[:, :, :3]); bpy.data.images.remove(im); print('cuit', nom, '%.0f s' % (time.time() - t0), flush=True)
cuit('couleur', 'EMIT', 8); at_ = at; at_.attribute_name = 'rmi'; cuit('rmi', 'EMIT', 1); cuit('relief', 'NORMAL', 12, normal_space='TANGENT'); cuit('ombre_detail', 'AO', 24)
haut.hide_render = bas.hide_render = True; mont = maille('mont', np.concatenate([PR[k].t[0] + PR[k].t[1]*.0015 for k in CH]), np.concatenate([PR[k].t[1] for k in CH]), Uc); mont.visible_shadow = False; mont.visible_diffuse = False; maille('obstacles', np.concatenate([q.t[0] for q in PR]), np.concatenate([q.t[1] for q in PR]), np.zeros((sum(len(q.t[0]) for q in PR), 3, 2))); mont.data.materials.append(mb); cm = bpy.data.meshes.new('c'); cm.from_pydata(car.reshape(-1, 3), [], np.arange(3*len(car)).reshape(-1, 3)); sc.collection.objects.link(bpy.data.objects.new('c', cm)); w.light_settings.distance = .16
cuit('ombre_montee', 'AO', 32, sel=False, cible=mont)
# 4. version du jeu, par piece et par matiere ; v = seconde carte, en metres, dans le meme sens que la planche
D = {}; j = tot = 0; ECH = {}
for i, x, y, rot, d in POS: ECH[(R[i][0], R[i][1])] = d
for p in L:
    G = {}
    for k, q in enumerate(PR):
        if q.nom != p.nom: continue
        T, N, C, U = q.t
        for c in np.unique(C): m = C == c; G.setdefault('cockpit' + ('_' + DET[q.mats[c]] if q.mats[c] in DET else ''), []).append((T[m], N[m], UV[k][m], UV[k][m]*PX/ECH[(q.chef, c)]))
    for z, l in G.items():
        for x, a in zip('pnuv', zip(*l)): D['%d|%s|%s|%s' % (j, p.nom, z, x)] = np.concatenate(a).reshape(-1, 3 if x in 'pn' else 2).astype(np.float32)
    j += 1; n = sum(len(t[0]) for l in G.values() for t in l); tot += n; print('%-20s %5d triangles  %s' % (p.nom, n, ' '.join(G)))
np.savez_compressed(os.path.join(ICI, '..', '3D', 'hab_final.npz'), **D); np.save(TMP + 'cartes.npy', np.array(CART)); print('total %d triangles, %.0f s' % (tot, time.time() - t0))
