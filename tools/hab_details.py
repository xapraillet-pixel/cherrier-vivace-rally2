# Matieres repetees du poste de conduite (tissu, suedine, mousse, carbone) : une petite image raccordable + son relief.   python Outils/hab_details.py
# Sources : photos generees pour le tissu et la suedine (D:/rallye2_hab/gemini), calcul pour la mousse et le carbone.
import os, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(I, '..', '3D', 'textures_hab'); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(3)
def flou(a, s):                                                                          # flou raccordable
    f = np.fft.fft2(a); y, x = np.meshgrid(np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1]), indexing='ij'); return np.real(np.fft.ifft2(f*np.exp(-2*(np.pi*s)**2*(x*x + y*y))))
def raccord(a, n, b):                                                                    # decoupe n x n dont les bords se suivent, puis fondu sur b points
    def coupe(a, n):
        best = min((np.abs(a[:, x:x+b] - a[:, x+w:x+w+b]).mean(), x, w) for w in range(n - 24, n + 25) for x in (40, 200, 420, 560)); _, x, w = best; k = np.linspace(0, 1, b)[None]; r = a[:, x:x+w].copy(); r[:, :b] = a[:, x:x+b]*k + a[:, x+w:x+w+b]*(1 - k); return r, best[0]
    a, e1 = coupe(a, n); a, e2 = coupe(a.T, n); print('  raccord : ecart %.3f / %.3f' % (e1, e2)); return a.T
def ecrit(nom, C, H, mm, R=None):                                                        # C = clarte autour de 1 ; H = hauteur en mm ; mm = cote de l'image
    p = mm/C.shape[1]; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1))/(2*p); gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0))/(2*p); n = np.stack((-gx, gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]
    f = lambda s: os.path.join(OUT, 'cherrier_rally2_detail_%s_%s.png' % (nom, s)); Image.fromarray(np.clip(np.rint((.5 + .5*(C - 1))*255), 0, 255).astype(np.uint8)).convert('RGB').save(f('b.data')); Image.fromarray(np.clip(np.rint((n*.5 + .5)*255), 0, 255).astype(np.uint8)).save(f('nm.normal')); print(nom, C.shape, 'pente moyenne %.2f' % np.hypot(gx, gy).mean())
lit = lambda n: np.asarray(Image.open('D:/rallye2_hab/gemini/%s.jpeg' % n).convert('L'), float)/255
def egalise(a, s): b = np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), float)/255; d = a - b; return d/d.std()
def taille(a, n): return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((n, n), Image.LANCZOS), float)
t = taille(raccord(egalise(lit('tissu')[850:, 850:], 30), 500, 14), 512); t = (t - t.mean())/t.std(); ecrit('fabric', 1 + .30*np.clip(t, -2, 2), .16*flou(t, 1.1), 54)
d = taille(raccord(egalise(lit('daim'), 22), 1000, 90), 512); d = np.clip((d - d.mean())/d.std(), -2.5, 2.5); ecrit('suede', 1 + .13*d, .085*flou(d, .9), 70)
# mousse moulee : billes de 2 a 4 mm soudees entre elles
n, mm = 512, 60.; k = 21; g = (np.stack(np.meshgrid(np.arange(k), np.arange(k), indexing='ij'), -1).reshape(-1, 2) + .5 + rng.uniform(-.42, .42, (k*k, 2)))*n/k; y, x = np.mgrid[0:n, 0:n]; D1 = np.full((n, n), 9e9); D2 = D1.copy(); ID = np.zeros((n, n), int)
for i, (a, b) in enumerate(g): e = np.hypot((y - a + n/2) % n - n/2, (x - b + n/2) % n - n/2); m = e < D1; D2 = np.where(m, D1, np.minimum(D2, e)); ID[m] = i; D1 = np.minimum(D1, e)
s = np.clip((D2 - D1)*mm/n/2.0, 0, 1); h = flou(np.sqrt(s*(2 - s)), 2.4); v = rng.uniform(-.06, .06, k*k)[ID]; b = flou(rng.standard_normal((n, n)), .8); b /= b.std(); ecrit('foam', .80 + .24*h + .6*v + .02*b, .55*h + flou(.5*v, 2.) + .007*b, mm)
# carbone : serge 2x2, meches de 2 mm
n, w = 512, 32; mm = n/w*2.; y, x = np.mgrid[0:n, 0:n]; iu, iv = x//w, y//w; ch = ((iu + iv) % 4) < 2; u, q = (x % w)/w, (y % w)/w; ru = lambda a: 1 - np.abs(2*a - 1)**2.5; f = rng.standard_normal((n, n)); fu, fv = flou(np.repeat(f[:, :1], n, 1), 0), flou(np.repeat(f[:1], n, 0), 0)
lo = np.where(ch, ((iu + iv) % 4 + u)/2, ((iu + iv) % 4 - 2 + q)/2); C = np.where(ch, .74 + .30*ru(u*0 + q) + .05*fu, 1.02 + .34*ru(u) + .05*fv); C = 1 + (C - C.mean())*1.0; ecrit('carbon', C, .055*np.where(ch, ru(q), ru(u)) + .03*np.sin(np.pi*np.clip(lo, 0, 1)), mm)
im = Image.new('RGB', (2048, 1024)); [im.paste(Image.open(os.path.join(OUT, 'cherrier_rally2_detail_%s_%s.png' % (m, s))).resize((512, 512)), (512*i, 512*j)) for i, m in enumerate(('fabric', 'suede', 'foam', 'carbon')) for j, s in enumerate(('b.data', 'nm.normal'))]; im.save('D:/rallye2_hab/vue_tex.jpg')
if __name__ == '__main__': pass
