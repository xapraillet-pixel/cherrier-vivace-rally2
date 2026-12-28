# Page d'explication des ecrans : reprend le vrai screen.html du mod. A relancer si screen.html change.   python Outils/dash_page.py -> "Tableau de bord.html"
import os, re, base64
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); V = os.path.join(R, 'Mod', 'cherrier_rally2', 'vehicles', 'vivace', 'cherrier_rally2_dash')
url = lambda p, m: 'data:%s;base64,%s' % (m, base64.b64encode(open(p, 'rb').read()).decode())
js = re.search(r'<script>(.*?)</script>', open(os.path.join(V, 'screen.html'), encoding='utf8').read(), re.S)[1]
assert js.count('"raceware.png"') == 1; js = js.replace('"raceware.png"', 'LOGO_URL')
t = open(os.path.join(R, 'Outils', 'ecrans', 'page.html'), encoding='utf8').read()
for k, v in (('@LOGO@', url(os.path.join(V, 'raceware.png'), 'image/png')), ('@PHOTO@', url(os.path.join(R, 'Rendus', 'dash_oeil_pilote.jpg'), 'image/jpeg')), ('@ECRAN@', js)): assert t.count(k) == 1, k; t = t.replace(k, v)
open(os.path.join(R, 'Tableau de bord.html'), 'w', encoding='utf8', newline='\n').write(t); print('ecrit :', len(t)//1024, 'Ko')
