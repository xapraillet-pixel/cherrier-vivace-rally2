# Marques du jeu en masques blancs -> D:/rallye2_livree/sponsors/*.png     python Outils/livree_sponsors.py
# Logos lus dans les livrees officielles du jeu (droits BeamNG) : a garder pour un mod BeamNG, a signaler a la publication.
import zipfile, io, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = 'D:/BeamNG.drive/content/vehicles/'; S = 'D:/rallye2_livree/sponsors/'; Z, C = zipfile.ZipFile(D + 'vivace.zip'), zipfile.ZipFile(D + 'common.zip'); K = 4.096
o = lambda z, n: Image.open(io.BytesIO(z.read('vehicles/' + n))); b = lambda *a: tuple(int(v*K) for v in a)
def net(m, up=4, rot=0, flou=.45):                                                        # agrandi, redresse, bords nets
    m = m.convert('L'); m = m.resize((m.width*up, m.height*up), Image.LANCZOS).filter(ImageFilter.GaussianBlur(up*flou)); m = m.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else m; a = np.clip((np.asarray(m, float) - 128)*3 + 128, 0, 255).astype(np.uint8); m = Image.fromarray(a); return m.crop(m.point(lambda v: 255*(v > 100)).getbbox())
def gris(i):                                                                              # lettres gris clair (232) cernees, sur blanc
    a = np.asarray(i.convert('L').resize((i.width*6, i.height*6), Image.LANCZOS), float); m = Image.fromarray(((a > 195) & (a < 246)).astype(np.uint8)*255); return net(m.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(11)), 1, 0, 3)
def droit(m):                                                                             # redresse : l'angle qui donne la hauteur la plus faible
    p = m.copy(); p.thumbnail((500, 500)); h = lambda a: np.ptp(np.nonzero((np.asarray(p.rotate(a, expand=True, resample=Image.BICUBIC)) > 128).any(1))[0]); A = np.arange(-8, 8.1, .25); H = np.array([h(a) for a in A]); a = A[H == H.min()].mean(); print('   angle %.2f' % a, end=' '); m = m.rotate(a, expand=True, resample=Image.BICUBIC); return m.crop(m.point(lambda v: 255*(v > 100)).getbbox())
if __name__ == '__main__':
    os.makedirs(S, exist_ok=True); sp = o(Z, 'vivace/ardente/ardente_skin_race2_sponsor_b.color.dds').convert('RGB'); cn = lambda n: o(C, 'common/shipping_container/shipping_container_uv2_%s_o.data.dds' % n)
    R = {'clockwise': net(sp.crop(b(401, 401, 522, 439)), 3, -4.5), 'gripall': net(sp.crop(b(608, 365, 664, 392))), 'alder': net(sp.crop(b(271, 194, 373, 312)), 2, 63), 'selecta': net(sp.crop(b(266, 305, 302, 338)), 6, 38), 'nomi': net(sp.crop(b(912, 310, 928, 338)).rotate(-90, expand=True), 6), 'dreid': net(cn('dreid').crop((350, 150, 1420, 480)), 1),
         'oilex': net(cn('oilex').crop((200, 60, 1420, 570)).convert('L').filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MedianFilter(9)), 1), 'eshock': net(sp.crop(b(728, 294, 746, 336)).rotate(-90, expand=True), 6)}
    a = np.asarray(R['alder']).copy(); a[int(len(a)*.62):] = 0; R['alder'] = net(Image.fromarray(a), 1)
    rb = o(Z, 'vivace/vivace_skin_rally_b.color.dds').convert('RGB'); R['nomi'] = gris(rb.crop(b(684, 212, 708, 286)).rotate(-90, expand=True))
    for n in ('clockwise', 'gripall', 'selecta', 'eshock'): R[n] = droit(R[n])
    W = Image.new('RGB', (1500, 760), (40, 44, 48))
    for k, (n, m) in enumerate(R.items()): m.save(S + n + '.png'); q = m.copy(); q.thumbnail((460, 210)); W.paste((255, 255, 255), (k % 3*500 + 20, k//3*250 + 20), q); print(n, m.size)
    W.save(S + '_tous.jpg')
