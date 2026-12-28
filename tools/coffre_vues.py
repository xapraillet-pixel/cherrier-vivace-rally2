# Plusieurs images du coffre en un seul passage de Blender.   python Outils/blender_file.py -b -P Outils/coffre_vues.py -- dossier echantillons terre:1:0:ouvert route:1:0:ouvert ...
import sys, os, traceback
I = os.path.dirname(os.path.abspath(__file__)); A0 = sys.argv[0]; a = sys.argv[sys.argv.index('--') + 1:]; T = open(I + '/coffre_vue.py', encoding='utf8').read()
for v in a[2:]:
    sol, n, r, vue = v.split(':'); sys.argv = [A0, '--', '%s/%s_%s%s_%s.jpg' % (a[0], sol, n, r, vue), sol, n, r, vue, a[1]]
    try: exec(compile(T, 'coffre_vue', 'exec'), {'__name__': 'vue', '__file__': I + '/coffre_vue.py'})
    except Exception: traceback.print_exc()
