# Version a garder sur le PC, avec la carrosserie du jeu : tout dans un seul fichier. A ne jamais publier.   python Outils/vue3d_locale.py
import os, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = 'D:/rallye2_vue3d/page/'; s = open(P + 'index.html', encoding='utf8').read(); lis = lambda f: open(f, encoding='utf8').read().replace('</', '<\\/')
t = ','.join('"%s":"data:image/%s;base64,%s"' % (f, 'png' if f.endswith('png') else 'jpeg', base64.b64encode(open(d + f, 'rb').read()).decode()) for d in (P, 'D:/rallye2_vue3d/textures_locales/') for f in sorted(os.listdir(d)) if f.endswith(('.jpg', '.png')))
a = '<script src="ecran.js"></script>'; b = '<script src="https://cdnjs'; assert s.count(a) == 1 and s.count(b) == 1
s = s.replace(a, '<script>' + lis(P + 'ecran.js') + '</script>').replace(b, '<script>window.VUE={pieces:' + lis(P + 'pieces.json') + ',caisse:' + lis('D:/rallye2_vue3d/caisse.json') + ',tex:{' + t + '}}</script>\n' + b)
f = R + '/Voir la voiture en 3D.html'; open(f, 'w', encoding='utf8', newline='\n').write(s); print(os.path.getsize(f)//1024, 'Ko')
