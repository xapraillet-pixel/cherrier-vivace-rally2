# Textures du mod : taille, memoire estimee une fois compressees par le jeu, cartes unies.   python Outils/poids_textures.py [dossier]
# Memoire = 1 octet/point (BC7/BC5/BC3) ou .5 (BC4/BC1) + 1/3 de niveaux reduits : estimation, le format exact choisi par le jeu n'est pas lu ici.
import os, sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
I = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(I, '..', 'Mod', 'cherrier_rally2'); T = {}
for r, _, fs in os.walk(D):
    for f in sorted(fs):
        if not f.endswith(('.png', '.dds', '.jpg')): continue
        im = Image.open(os.path.join(r, f)); w, h = im.size; mode = im.mode; k = .5 if '.data' in f else 1
        a = np.asarray(im.convert('RGBA' if 'A' in mode else 'RGB').resize((min(w, 512),)*2, 0), float).reshape(-1, 4 if 'A' in mode else 3); lo, hi = np.percentile(a, 1, 0), np.percentile(a, 99, 0)
        m = w*h*k*4/3/2**20; T.setdefault(f.split('_')[2] if f.startswith('cherrier_rally2_') else 'autre', []).append(m)
        print('%-52s %5dx%-5d %-5s %5.1f Mo  1%%-99%% %s  moy %s %s' % (f, w, h, mode, m, [int(x) for x in lo], [int(x) for x in hi]) if 0 else '%-52s %5dx%-5d %-5s %5.1f Mo  %s..%s moy %s %s' % (f, w, h, mode, m, lo.astype(int).tolist(), hi.astype(int).tolist(), a.mean(0).round(0).astype(int).tolist(), 'UNIE' if (hi - lo).max() < 6 else ''))
for k, v in T.items(): print('%-20s %2d textures %6.1f Mo' % (k, len(v), sum(v)))
print('total %.0f Mo' % sum(map(sum, T.values())))
