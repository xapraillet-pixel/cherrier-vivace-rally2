# Matieres et petites textures de la baie moteur (faites ici, aucune image du jeu).   nom : (couleur, metal, rugosite, texture, transparence)
import os, numpy as np
from PIL import Image
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3D', 'textures'); os.makedirs(T, exist_ok=True)
M = {'r2_fonte': ((.035, .036, .04), .5, .5), 'r2_alu': ((.50, .51, .53), 1, .42), 'r2_fonderie': ((.52, .53, .54), 1, .5), 'r2_inox': ((.66, .66, .67), 1, .22), 'r2_titane': ((.50, .42, .34), 1, .3), 'r2_fonte_chaude': ((.23, .19, .165), .9, .55),
     'r2_plastique': ((.022, .023, .025), 0, .5), 'r2_gris': ((.30, .31, .325), .2, .38), 'r2_composite': ((1, 1, 1), 0, .5, 'tissu'), 'r2_noir': ((.012, .012, .013), 0, .4), 'r2_gomme': ((.015, .015, .015), 0, .8), 'r2_gaine': ((.016, .016, .018), 0, .6), 'r2_rouge': ((.60, .02, .015), .5, .3), 'r2_vert': ((.02, .28, .06), 0, .4), 'r2_vert_clair': ((.33, .50, .26), 0, .4),
     'r2_bleu': ((.012, .035, .52), 0, .28), 'r2_bleu_clair': ((.05, .25, .62), .3, .2), 'r2_jaune': ((.85, .56, .01), 0, .4), 'r2_blanc': ((.80, .80, .78), 0, .5), 'r2_rose': ((.86, .42, .66), 0, .25), 'r2_rouge_silicone': ((.62, .025, .02), 0, .3), 'r2_liquide': ((.85, .25, .48), 0, .3), 'r2_liquide_frein': ((.62, .42, .16), 0, .3),
     'r2_bocal': ((.86, .86, .84), 0, .3, None, .42), 'r2_carbone': ((1, 1, 1), 0, .22, 'carbone'), 'r2_tresse': ((1, 1, 1), .3, .5, 'tresse'), 'r2_tissu': ((1, 1, 1), 0, .85, 'tissu'), 'r2_ailettes': ((1, 1, 1), .8, .45, 'ailettes'), 'r2_ecran': ((1, 1, 1), 1, .35, 'ecran')}
def textures():
    n = 256; y, x = np.mgrid[:n, :n]
    def sauve(k, a): Image.fromarray(np.clip(a*255, 0, 255).astype(np.uint8)).save(os.path.join(T, 'r2_%s.png' % k))
    q = 32; cx, cy = x//q, y//q; tr = ((cx + cy) % 4) < 2; fx, fy = (x % q)/q, (y % q)/q; g = np.where(tr, .045 + .07*np.sin(np.pi*fx) , .018 + .035*np.sin(np.pi*fy)) + .008*((np.where(tr, y, x) % 4) < 2); sauve('carbone', (np.stack([g, g*1.02, g*1.06], -1))**(1/2.2))         # serge 2x2
    q = 16; a, b = ((x + y) % (2*q))/q, ((x - y) % (2*q))/q; g = .03 + .16*np.where(a < 1, np.sin(np.pi*np.minimum(a, 1)), .55*np.sin(np.pi*np.minimum(b, 1))); sauve('tresse', np.stack([g]*3, -1)**(1/2.2))
    q = 16; g = .018 + .05*np.where(((x//q) + (y//q)) % 2 == 0, np.sin(np.pi*(x % q)/q), np.sin(np.pi*(y % q)/q)); sauve('tissu', np.stack([g]*3, -1)**(1/2.2))
    q = 32; tube = (y % 64) < 10; g = np.where(tube, .42, .06 + .30*np.abs(((x + 8*((y//64) % 2)) % 16)/8 - 1)); sauve('ailettes', np.stack([g, g*1.01, g*1.03], -1)**(1/2.2))
    q = 32; ox = (x + 16*((y//28) % 2)) % q - 16; oy = y % 28 - 14; g = np.where(ox**2 + oy**2 < 60, .02, .5); sauve('ecran', np.stack([g, g*.78, g*.46], -1)**(1/2.2))
if __name__ == '__main__': textures(); print(len(M), 'matieres')
