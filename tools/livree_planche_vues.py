# Assemble des photos en une planche a relire.   python Outils/livree_planche_vues.py sortie.jpg largeur colonnes image...
import sys; from PIL import Image
s, L, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [Image.open(f).convert('RGB') for f in sys.argv[4:]]; w = L//c; I = [i.resize((w, i.height*w//i.width)) for i in I]; R = [I[k:k + c] for k in range(0, len(I), c)]; W = Image.new('RGB', (w*c, sum(max(i.height for i in r) for r in R))); y = 0
for r in R:
    for k, i in enumerate(r): W.paste(i, (k*w, y))
    y += max(i.height for i in r)
W.save(s, quality=90)
