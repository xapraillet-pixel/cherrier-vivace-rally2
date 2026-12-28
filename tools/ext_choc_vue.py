# Voiture apres choc : les modeles suivent les points comme dans le jeu (approche de arceau_choc.accroche). Prepare les donnees, puis Blender dessine.
#   python Outils/ext_choc_vue.py avant arriere ; python Outils/blender_file.py -b -P Outils/ext_choc_vue.py -- avant arriere
import os, sys, json, re, numpy as np
S = 'D:/rallye2_ext/chocs/'
try: import bpy
except ImportError: bpy = None
if not bpy:
    I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import pickle, arceau_choc as AC, ext_jbeam as X
    G = pickle.load(open('D:/rallye2_ext/vivace_dae.pkl', 'rb')); J = json.load(open(S + 'nous.json')); N = J['noeuds']; A = np.array([n['x'] for n in N], float); gr = {}; [gr.setdefault(g, []).append(i) for i, n in enumerate(N) for g in n['g']]; ch = [i for i, n in enumerate(N) if re.search('stiffening|vivace_body$', n['part'])]
    PASSE = re.compile(r'_dmg|_int$|grp_|underbody_cover|roof_rack|stpanel|tailgate_int|tailgate_spoiler'); GARDE = re.compile(r'body|roof|tailgate|light|bumper|door|glass|windsh|grille|cage|cherrier|side')
    for cas in sys.argv[1:]:
        L = np.array(json.load(open(S + 'nous_%s.out' % cas))['loc']).reshape(-1, 3); X0 = np.array(json.load(open(S + 'nous_%s.out' % cas))['X0']).reshape(-1, 3); a, b = X0[ch], A[ch]; U, _, V = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0))); O = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V; B = (L - a.mean(0)) @ O + b.mean(0); D = {}
        for nom, g, *_ in J['flex']:
            if PASSE.search(nom) or not GARDE.search(nom) or nom.startswith('$'): continue
            if nom in X.MESH: M = [(None, X.tris(nom))]
            elif nom == 'cherrier_rally2_rear_wing': z = np.load(I + '/../3D/ext_aileron.npz'); M = [('noir', np.concatenate([z[m + '|p'].reshape(-1, 3, 3) for m in ('carbon', 'peinture')]))]
            elif nom in G: M = [(q[0], np.asarray(q[1], float).reshape(-1, 3, 3)) for q in G[nom]]
            else: continue
            i = np.array(sorted({k for q in g for k in gr.get(q, [])}))
            if len(i) < 3: continue
            for m, T in M:
                Y = T.reshape(-1, 3); a0, b0 = A[i], B[i]; p, q, r = AC.accroche(Y, a0)
                def rep(P): u, v = P[q] - P[p], P[r] - P[p]; n = np.cross(u, v); return np.stack([u, v, n/np.sqrt(np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)], 2)
                Z = b0[p] + np.einsum('nij,nj->ni', rep(b0), np.linalg.solve(rep(a0) + np.eye(3)*1e-9, (Y - a0[p])[:, :, None])[:, :, 0]); s = nom + (m or ''); c = 'verre' if 'glass' in s or 'window_' in s else 'feu' if 'taillight' in s or 'chmsl' in s else 'noir' if re.search('light|grille|cage|roof_vent|mirror|latch|wheelhouse|jack|wing|noir', s) or (m and m != 'vivace') else 'peinture'
                D['%d|%s' % (len(D), c)] = Z.reshape(-1, 3, 3).astype(np.float32)
        ax = [(w[1], w[2]) for w in J['roues']]; D['roues'] = np.array([(B[p] + B[q])/2 for p, q in ax]); np.savez(S + 'vue_%s.npz' % cas, **D); print(cas, len(D), 'morceaux')
else:
    import mathutils
    for cas in sys.argv[sys.argv.index('--') + 1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = np.load(S + 'vue_%s.npz' % cas); MT = {}
        for n, c, r, al in (('peinture', (.27, .50, .03), .32, 1), ('noir', (.02, .02, .022), .5, 1), ('verre', (.02, .03, .03), .05, .35), ('feu', (.35, .01, .01), .2, 1)): w = bpy.data.materials.new(n); w.use_nodes = True; b = next(x for x in w.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Alpha'].default_value = al; MT[n] = w
        for k in Z.files:
            if k == 'roues': continue
            P = Z[k].reshape(-1, 3); V, i = np.unique(P.round(4), axis=0, return_inverse=True); F = i.reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; me = bpy.data.meshes.new(k); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(MT[k.split('|')[1]]); o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.6)
        W = np.load('D:/rallye2_ext/pneu/pneu.npz'); Q = np.load(os.path.dirname(os.path.abspath(__file__)) + '/../3D/ext_jante.npz')
        for c in Z['roues']:
            for z_, m in ((W, 'noir'), (Q, 'verre')): p = z_['p'].reshape(-1, 3)*(np.sign(c[0]), np.sign(c[0]), 1) + c; me = bpy.data.meshes.new('r'); me.from_pydata(p.tolist(), [], np.arange(len(p)).reshape(-1, 3).tolist()); me.materials.append(MT['noir' if m == 'noir' else 'peinture'] if m == 'noir' else MT['noir']); sc.collection.objects.link(bpy.data.objects.new('r', me))
        zs = Z['roues'][:, 2].min() - .326; me = bpy.data.meshes.new('sol'); me.from_pydata([(-30, -30, zs), (30, -30, zs), (30, 30, zs), (-30, 30, zs)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('sol', me)); wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); sc.world = wd
        l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .3; o = bpy.data.objects.new('s', l); o.rotation_euler = (.7, .3, .6); sc.collection.objects.link(o); s = -1 if cas == 'avant' else 1; e, a = mathutils.Vector((3.9, s*5.4, 1.7)), mathutils.Vector((.05, s*.55, .55)); cam = bpy.data.cameras.new('c'); cam.lens = 52; o = bpy.data.objects.new('c', cam); o.location = e; o.rotation_euler = (a - e).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); sc.camera = o
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 700; sc.view_settings.view_transform = 'AgX'; sc.render.filepath = 'D:/rallye2_ext/v_choc_%s.png' % cas; bpy.ops.render.render(write_still=True)
