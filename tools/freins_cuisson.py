# Ombres de creux des freins, cuites sur la planche.   python Outils/blender_file.py -b -P Outils/freins_cuisson.py -- 355   -> D:/rallye2_freins/ao_355.png
import bpy, sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); F_ = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; B = np.load(I + '/../3D/frein_%s.npz' % F_); C = B['chef']
def obj(m, nom):
    P = B['p'][m].reshape(-1, 3); me = bpy.data.meshes.new(nom); me.from_pydata(P.tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist()); me.uv_layers.new(name='u').data.foreach_set('uv', B['u'][m].astype(np.float32).ravel()); me.normals_split_custom_set(B['n'][m].reshape(-1, 3).tolist()); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); return o
o = obj(C, 'cuit'); obj(~C, 'reste'); im = bpy.data.images.new('ao', 1024, 1024, float_buffer=True); w = bpy.data.materials.new('m'); w.use_nodes = True; t = w.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; w.node_tree.nodes.active = t; o.data.materials.append(w)
sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = .05; sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.render.bake.margin = 6; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.bake(type='AO')
im.filepath_raw = 'D:/rallye2_freins/ao_%s.png' % F_; im.file_format = 'PNG'; im.save()
