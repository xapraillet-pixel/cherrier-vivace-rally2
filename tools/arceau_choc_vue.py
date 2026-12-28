# Images rapides (sans lancer de rayons) des arceaux deformes par arceau_choc.py.   python Outils/blender_file.py -b -P Outils/arceau_choc_vue.py -- <sortie.png> <vue cote|avant|haut> <npz> [<npz> ...]
import bpy, sys, numpy as np, mathutils
a = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
for i, f in enumerate(a[2:]):
    D = np.load(f); o = 2.6*i
    for P, F, c, n in ((D['Z'], D['F'], (.75, .77, .80, 1), 'a'), (D['P'], D['F'], (.95, .35, .10, 1), 'o')) if 'P' in D.files and D.get('fantome', 0) else ((D['Z'], D['F'], (.75, .77, .80, 1), 'a'),):
        m = bpy.data.meshes.new(n); m.from_pydata((P + ([0, o, 0] if a[1] == 'cote' else [-1.75*i, 0, 0])).tolist(), [], F.tolist()); m.shade_smooth(); m.set_sharp_from_angle(angle=.9); ob = bpy.data.objects.new(n, m); ob.color = c; sc.collection.objects.link(ob)
n = len(a) - 2; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
if a[1] == 'cote': c, d, cam.ortho_scale, r = (0, .3 + 1.3*(n - 1), .82), (5, -1.2, 1.6), 2.6*n, (640*n, 380)
else: c, d, cam.ortho_scale, r = (-.875*(n - 1), .2, .82), (1.2, -5, 1.8), 1.75*n + .3, (560*n, 470)
c = mathutils.Vector(c); co.location = c + mathutils.Vector(d); co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'OBJECT'; s.show_cavity = True; s.show_shadows = False; s.show_object_outline = True; sc.world = sc.world or bpy.data.worlds.new('w'); s.background_type = 'VIEWPORT'; s.background_color = (.93, .94, .95); sc.render.film_transparent = False
sc.render.resolution_x, sc.render.resolution_y = r; sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
