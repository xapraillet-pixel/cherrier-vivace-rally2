# Un equipage par deco, sur les vitres de portes arriere. A poser apres decos_lots, jamais sur Mod/.   python Outils/equipages_lots.py <vivace assemble>
# Choix du pilote d'essai (29/12/2026) : Raceware = X. Praillet et D. Desprez ; une autre = M. Drion et M. Degreve, belges. Les deux dernieres sont inventees (pas de vrais pilotes connus sans leur accord : reconnaissables meme avec l'initiale seule), et pas belges.
# La livree d'usine garde T. Renard et U. Figue (ext_noms.py). Meme dessin, meme regle : pilote en haut a gauche, copilote en haut a droite.
import os, sys, json
from PIL import Image
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); A = '/vehicles/vivace/'
EQUIPAGES = {'raceware': (('X. Praillet', 'be'), ('D. Desprez', 'be')), 'oilex': (('M. Drion', 'be'), ('M. Degreve', 'be')), 'blastr': (('B. Courvel', 'fr'), ('J. Maurain', 'fr')), 'unlimited': (('R. Valdossi', 'it'), ('E. Brenari', 'it'))}
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    s = open(I + '/ext_noms.py', encoding='utf8').read(); s = s[:s.index('(ga, al), (dr, al2) = ')].replace("X.dae(M, OUT + N + '.dae')", ''); g = {'__file__': I + '/ext_noms.py', '__name__': 'noms'}; exec(compile(s, 'ext_noms.py', 'exec'), g)      # reprend le dessin de ext_noms.py, sans rien ecrire
    f = V + '/cherrier_rally2_decos.materials.json'; J = json.load(open(f, encoding='utf8')); W, H = g['W'], g['H']
    for n, (p, c) in EQUIPAGES.items():
        k = 'cherrier_rally2_' + n; G, D = g['dessin'](p, c), g['dessin'](c, p)
        for i, m, e in ((0, 'RGB', '_crew_b.color.png'), (1, 'L', '_crew_o.data.png')): q = Image.new(m, (W, 2*H)); q.paste(G[i], (0, 0)); q.paste(D[i], (0, H)); q.save(V + '/' + k + e)
        J['cherrier_rally2_crew.skin.' + k]['Stages'][0].update(baseColorMap=A + k + '_crew_b.color.png', opacityMap=A + k + '_crew_o.data.png')
    json.dump(J, open(f, 'w', encoding='utf8', newline='\n'), indent=1); print('equipages poses :', ', '.join('%s %s/%s' % (n, p[0], c[0]) for n, (p, c) in EQUIPAGES.items()))
if __name__ == '__main__': poser(sys.argv[1])
