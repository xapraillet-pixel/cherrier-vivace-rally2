# Planche a part de l'outillage, piece par piece : cuit ce qu'il faut pour des matieres usees (position, normale, aretes, creux, relief).
#   blender -b -P Outils/outil_cuisson.py -- px piece...      Suite : python Outils/outil_textures.py, puis outil_rendu.py
import bpy, sys, os, numpy as np, math, time, pickle
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B
ar = sys.argv[sys.argv.index('--') + 1:]; PX, NOMS = int(ar[0]), ar[1:] or (['chandelle'] if os.environ.get('PLANCHE') == 'stand' else list(B.OUTILLAGE)); PL = os.environ.get('PLANCHE', 'outil'); TMP = 'D:/rallye2_hab/%s_' % PL; B.MODULES = ('hab_stand',) if PL == 'stand' else B.MODULES; t0 = time.time(); SS = 2; M_ = 4; L = B.tout(NOMS); PR = [q for p in L for q in p.L]; NM = list(B.MAT); G2 = PX*SS
def pareil(q, k):
    if not getattr(q, 'part', None) or getattr(k, 'part', 0) != q.part or len(k.t[0]) != len(q.t[0]) or (k.t[2] != q.t[2]).any(): return False
    return all(abs((q.t[3][m] - q.t[3][m].reshape(-1, 2).min(0)) - (k.t[3][m] - k.t[3][m].reshape(-1, 2).min(0))).max() < .015 for m in (q.t[2] == c for c in np.unique(q.t[2])))
R = []
for a, q in enumerate(PR):
    T, N, C, U = q.t; q.chef = next((i for i, k in enumerate(PR[:a]) if k.chef == i and pareil(q, k)), a)
    if q.chef == a:
        for c in np.unique(C): k = C == c; u0 = U[k].reshape(-1, 2).min(0); R.append([a, c, k, u0, U[k].reshape(-1, 2).max(0) - u0, min(q.dens, 4.)])
def range_(ech):                                                                         # rangement en lignes d'horizon, morceaux tournes d'un quart si besoin
    sky = [(0, 0, PX)]; pos = []; D_ = [min(r[5]*ech, (PX - 2*M_ - 2)/max(r[4])) for r in R]
    for i in sorted(range(len(R)), key=lambda i: -max(R[i][4])*D_[i]):
        d = D_[i]; w, h = [int(math.ceil(x*d)) + 2*M_ for x in R[i][4]]; best = None
        for rot, (a, b) in enumerate(((w, h), (h, w))):
            for j in range(len(sky)):
                x = sky[j][0]
                if x + a > PX: break
                y, k, r = 0, j, a
                while r > 0 and k < len(sky): y = max(y, sky[k][1]); r -= sky[k][2]; k += 1
                if y + b <= PX and (best is None or (y + b, x) < best[0]): best = ((y + b, x), x, y, a, b, rot)
        if best is None: return None
        _, x, y, a, b, rot = best; pos.append((i, x, y, rot, d)); N_ = [(x, y + b, a)]
        for sx, sy, sl in sky:
            if sx + sl <= x or sx >= x + a: N_.append((sx, sy, sl)); continue
            if sx < x: N_.append((sx, sy, x - sx))
            if sx + sl > x + a: N_.append((x + a, sy, sx + sl - x - a))
        sky = []
        for s in sorted(N_):
            if sky and sky[-1][1] == s[1]: sky[-1] = (sky[-1][0], s[1], sky[-1][2] + s[2])
            else: sky.append(s)
    return pos
a, b, POS = 100., 9000., None
for _ in range(14):
    m = (a + b)/2; p = range_(m)
    if p: a, POS = m, p
    else: b = m
UV = [np.zeros((len(q.t[0]), 3, 2)) for q in PR]; CART = []
for i, x, y, rot, d in POS:
    k, c, m, u0, t, _ = R[i]; u = (PR[k].t[3][m] - u0)*d
    if rot: u = np.stack((t[1]*d - u[..., 1], u[..., 0]), -1)
    UV[k][m] = (u + [x + M_, y + M_])/PX; w, h = (t*d)[::-1] if rot else t*d; CART.append((k, x, y, int(math.ceil(w)) + 2*M_, int(math.ceil(h)) + 2*M_, d))
for a, q in enumerate(PR):
    if q.chef != a:
        T, N, C, U = q.t; Q = PR[q.chef].t
        for c in np.unique(C): UV[a][C == c] = UV[q.chef][Q[2] == c]
print('OUTIL planche %d px : %.2f px/mm (poids 1), %d morceaux, %d triangles' % (PX, sorted(r[5] for r in R)[0]*0 + a*0 + POS[0][4]/R[POS[0][0]][5]/1000, len(R), sum(len(q.t[0]) for q in PR)))
# ce que chaque forme sait d'elle-meme : axe de tournage, ligne de tube, plan d'usinage
def forme(q):
    if hasattr(q, 'ruban'): return ('ruban', np.asarray(q.ruban[0]), np.asarray(q.ruban[1]), float(q.ruban[2]))
    if hasattr(q, 'axe') and hasattr(q, 'ray'): return ('tube', np.asarray(q.axe), float(np.max(q.ray)))
    if hasattr(q, 'x') and hasattr(q, 'z'): return ('bloc', q.o, q.x, q.y, q.z)
    if hasattr(q, 'w') and hasattr(q, 'd'): P = q.t[0].reshape(-1, 3) - q.o; return ('tour', q.o, q.d, q.u, q.w, float(np.linalg.norm(P - np.outer(P @ q.d, q.d), axis=1).max()))
    return ('libre',)
nc = int(math.ceil(len(PR)**.5)); CASE = [np.array([(k % nc)*2. + 5, (k//nc)*2. + 5, 0]) - q.t[0].reshape(-1, 3).mean(0) for k, q in enumerate(PR)]; tous = np.concatenate([q.t[0].reshape(-1, 3) for q in PR]); O_ = tous.mean(0); E_ = 1.6*np.abs(tous - O_).max()
pickle.dump({'px': PX, 'ss': SS, 'cart': CART, 'formes': [forme(q) for q in PR], 'noms': [q.nom for q in PR], 'cyl': [(q.t[0], UV[a]*PX, q.SC) for a, q in enumerate(PR) if q.chef == a and hasattr(q, 'SC')], 'bas': {n: float(min(q.t[0][..., 2].min() for q in PR if q.nom == n)) for n in {q.nom for q in PR}}, 'signes': [(q.t[0], UV[a]*PX, q.SG) for a, q in enumerate(PR) if q.chef == a and hasattr(q, 'SG')], 'o': O_, 'e': E_, 'mats': NM}, open(TMP + 'infos.pkl', 'wb'))
np.savez_compressed(TMP + 'leger.npz', p=np.concatenate([q.t[0] for q in PR]), n=np.concatenate([q.t[1] for q in PR]), u=np.concatenate(UV), k=np.concatenate([np.full(len(q.t[0]), i) for i, q in enumerate(PR)]), part=np.array([str(getattr(q, 'part', '')) for q in PR]), nom=np.array([q.nom for q in PR]))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5
def maille(nom, P, N, uv=None):
    me = bpy.data.meshes.new(nom); me.from_pydata(P.reshape(-1, 3), [], np.arange(P.size//3).reshape(-1, 3))
    if uv is not None: me.uv_layers.new(name='u').data.foreach_set('uv', uv.astype(np.float32).ravel())
    me.shade_smooth(); me.normals_split_custom_set(N.reshape(-1, 3)); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
CH = [k for k, q in enumerate(PR) if q.chef == k]; Uc = np.concatenate([UV[k] for k in CH]); bas = maille('bas', np.concatenate([PR[k].t[0] + CASE[k] for k in CH]), np.concatenate([PR[k].t[1] for k in CH]), Uc)
P, F, J, V0, o = [], [], [], [], 0
for q, c in zip(PR, CASE):
    if q.chef != PR.index(q): continue
    for m, v, f in q.H: P.append(v + c); V0.append(v); F.append(f + o); o += len(v); J.append(np.full(len(f), NM.index(m)))
P, F, J, V0 = np.concatenate(P), np.concatenate(F), np.concatenate(J), np.concatenate(V0); me = bpy.data.meshes.new('haut'); me.from_pydata(P, [], F); me.shade_smooth(); me.set_sharp_from_angle(angle=.75); haut = bpy.data.objects.new('haut', me); sc.collection.objects.link(haut)
at = me.attributes.new('id', 'FLOAT', 'FACE'); at.data.foreach_set('value', ((J + 1)/256).astype(np.float32)); at = me.attributes.new('lieu', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', ((V0 - O_)/E_*.5 + .5).astype(np.float32).ravel())
from mathutils.bvhtree import BVHTree                                                    # cage : chaque piece part juste au-dessus de sa bosse la plus haute, sinon le rayon part dessous et lit l'interieur
EXT = []
for k in CH:
    Tk = PR[k].t[0]; bv_ = BVHTree.FromPolygons(Tk.reshape(-1, 3).tolist(), np.arange(Tk.size//3).reshape(-1, 3).tolist()); nt_ = np.cross(Tk[:, 1] - Tk[:, 0], Tk[:, 2] - Tk[:, 0]); nt_ /= np.maximum(np.linalg.norm(nt_, axis=1), 1e-12)[:, None]; m_ = PR[k].t[1].mean(1); nt_ *= np.sign((nt_*m_).sum(1))[:, None]; ex = .0025
    for _, v, _f in PR[k].H:
        for x in v[::max(1, len(v)//6000)]: lo_, _n, i_, _d = bv_.find_nearest(x.tolist()); ex = max(ex, float((x - np.array(lo_)) @ nt_[i_]) + .0015)
    EXT.append(min(ex, .030))
print('OUTIL cage : %s' % ', '.join('%s %.1f mm' % (PR[k].nom, 1000*e) for k, e in zip(CH, EXT) if e > .006)); cage = maille('cage', np.concatenate([PR[k].t[0] + CASE[k] + PR[k].t[1]*e for k, e in zip(CH, EXT)]), np.concatenate([PR[k].t[1] for k in CH])); cage.hide_render = True
mh = bpy.data.materials.new('h'); mh.use_nodes = True; nt = mh.node_tree; nt.nodes.clear(); nn = nt.nodes.new; em = nn('ShaderNodeEmission'); ou = nn('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], ou.inputs[0]); me.materials.append(mh)
aI, aP, ge, bv, do, su, vm = nn('ShaderNodeAttribute'), nn('ShaderNodeAttribute'), nn('ShaderNodeNewGeometry'), nn('ShaderNodeBevel'), nn('ShaderNodeVectorMath'), nn('ShaderNodeMath'), nn('ShaderNodeVectorMath'); aI.attribute_name, aP.attribute_name = 'id', 'lieu'; bv.samples = 10; bv.inputs['Radius'].default_value = .0011
do.operation = 'DOT_PRODUCT'; nt.links.new(ge.outputs['Normal'], do.inputs[0]); nt.links.new(bv.outputs[0], do.inputs[1]); su.operation = 'SUBTRACT'; su.inputs[0].default_value = 1; nt.links.new(do.outputs['Value'], su.inputs[1]); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5, .5, .5); nt.links.new(ge.outputs['Normal'], vm.inputs[0])
mb = bpy.data.materials.new('b'); mb.use_nodes = True; tn = mb.node_tree.nodes.new('ShaderNodeTexImage'); mb.node_tree.nodes.active = tn; bas.data.materials.append(mb); w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .012
def cuit(nom, type_, ech, px=G2, src=None, sel=True, cible=bas, **k):
    if src is not None: nt.links.new(src, em.inputs[0])
    im = bpy.data.images.new(nom, px, px, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn.image = im; sc.cycles.samples = ech; bpy.ops.object.select_all(action='DESELECT'); haut.select_set(sel); cible.select_set(True); bpy.context.view_layer.objects.active = cible
    bpy.ops.object.bake(type=type_, use_selected_to_active=sel, use_cage=sel, cage_object='cage' if sel else '', cage_extrusion=0, max_ray_distance=0, margin=6, margin_type='EXTEND', **k); a = np.empty(px*px*4, np.float32); im.pixels.foreach_get(a); np.save(TMP + nom + '.npy', a.reshape(px, px, 4)[:, :, :3] if type_ == 'NORMAL' or nom in ('lieu', 'dir') else a.reshape(px, px, 4)[:, :, 0]); bpy.data.images.remove(im); print('OUTIL cuit', nom, '%.0f s' % (time.time() - t0), flush=True)
cuit('id', 'EMIT', 1, src=aI.outputs['Fac']); cuit('lieu', 'EMIT', 1, src=aP.outputs['Vector']); cuit('dir', 'EMIT', 1, src=vm.outputs[0]); cuit('arete', 'EMIT', 3, src=su.outputs[0]); cuit('relief', 'NORMAL', 3, normal_space='TANGENT'); cuit('creux', 'AO', 28, px=PX)
haut.hide_render = bas.hide_render = True; mont = maille('mont', np.concatenate([PR[k].t[0] + PR[k].t[1]*.0004 for k in CH]), np.concatenate([PR[k].t[1] for k in CH]), Uc); mont.visible_shadow = mont.visible_diffuse = False; mont.data.materials.append(mb); maille('obst', np.concatenate([q.t[0] for q in PR]), np.concatenate([q.t[1] for q in PR])); w.light_settings.distance = .035
for z, y0, y1 in ((.4325, .50, 1.06), (.2715, .20, .49), (.2715, -.75, -.31)): sol = np.array([(-.62, y0, z), (.62, y0, z), (.62, y1, z), (-.62, y0, z), (.62, y1, z), (-.62, y1, z)]); maille('sol', sol, np.tile((0, 0, 1.), (6, 1)))      # la tole dessous fait l'ombre de contact
cuit('joints', 'AO', 32, px=PX, sel=False, cible=mont); print('OUTIL fini %.0f s' % (time.time() - t0))
