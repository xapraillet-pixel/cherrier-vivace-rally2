# blender -b -P Outils/coque_ombre.py : ombres de contact de la tole interieure (arceau et baquets en place) -> D:/rallye2_hab/coque_ao.png
import bpy, sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import coque_textures as CT, hab_modele as B, arceau_modele as AM
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P, U = CT.moitie(); PX = 2048
def obj(n, P, U=None):
    me = bpy.data.meshes.new(n); P = np.asarray(P).reshape(-1, 3); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    if U is not None: me.uv_layers.new(name='u').data.foreach_set('uv', U.astype(np.float32).ravel())
    o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
o = obj('coque', P, U); obj('miroir', P[:, ::-1]*[-1, 1, 1]); Z = np.load('D:/rallye2_hab/scene.npz'); obj('caisse', np.concatenate([Z[k].reshape(-1, 3, 3) for k in Z.files if k.endswith('|p') and k.split('|')[1] in ('vivace_body', 'vivace_roof', 'vivace_door_FL', 'vivace_door_FR', 'vivace_door_RL', 'vivace_door_RR')]))
obj('arceau', np.concatenate([q.t[0] for p in AM.tout() for q in p.L])); obj('habitacle', np.concatenate([q.t[0] for p in B.tout() if p.nom.startswith(('baquet', 'support', 'socle')) for q in p.L]))
im = bpy.data.images.new('ao', PX, PX, float_buffer=False); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; o.data.materials.append(m)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 5; w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .35
bpy.context.view_layer.objects.active = o; o.select_set(True); sc.render.bake.margin = 6; bpy.ops.object.bake(type='AO'); im.filepath_raw = 'D:/rallye2_hab/coque_ao.png'; im.file_format = 'PNG'; im.save(); a = np.array(im.pixels[:]).reshape(PX, PX, 4)[:, :, 0]; print('OMBRES', a.min(), a.mean(), a.max())
