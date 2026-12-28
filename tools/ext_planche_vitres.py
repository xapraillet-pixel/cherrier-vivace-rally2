# Planche des vitres en polycarbonate (1 024 px, 1 pixel = 1 mm) : bord noir, fixations quart de tour, rayures, voile de poussiere ; transparence dans l'alpha.   python Outils/ext_planche_vitres.py -> 3D/textures_vitres/
import os, sys, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import ext_pieces as E; OUT = I + '/../3D/textures_vitres/'; os.makedirs(OUT, exist_ok=True); S = 2; N = 1024
D = np.load(I + '/../3D/ext_pieces.npz'); U = np.concatenate([D[k] for k in D.files if k.startswith('vitres0_L') and k.endswith('|u')]); px = lambda lot, p: ((np.asarray(p) - E.VIT[lot]['o'])*E.PXM/1024 + (0, E.VIT[lot]['v0']))*N*S
bl = lambda f: Image.new('L', (N*S, N*S), f); verre = bl(0); d = ImageDraw.Draw(verre)
for t in U: d.polygon([tuple(q*N*S) for q in t], fill=255)
v = np.asarray(verre.resize((N, N), Image.LANCZOS), np.float32)/255; av = v.copy(); av[:, 860:] = 0
def dist(m, n):                                                                           # distance au bord en pixels, par erosions
    o = np.zeros_like(m); a = m > .5
    for i in range(n): o += a; b = a.copy(); b[1:] &= a[:-1]; b[:-1] &= a[1:]; b[:, 1:] &= a[:, :-1]; b[:, :-1] &= a[:, 1:]; a = b if i % 3 == 2 else (b if i % 3 == 0 else b)
    return o
q = np.zeros((N, N), np.float32); q[:480] = v[:480]; q[:480, 895:] = 0; q[480:] = v[480:]; q[:, :] = q; db = dist(q, 40); st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); noir = (q > .5)*(1 - st(16, 17.5, db)); trou = bl(0); d = ImageDraw.Draw(trou)
d.polygon([tuple(p) for p in px('av', E.TRAPPE)], fill=255);
f = lambda im: np.asarray(im.resize((N, N), Image.LANCZOS), np.float32)/255; trou = f(trou)
r = np.random.default_rng(3); ray = Image.new('L', (N, N), 0); d = ImageDraw.Draw(ray)
for _ in range(330): x, y = r.uniform(0, N), r.uniform(0, N); a = r.normal(.05, .35); l = r.exponential(38); d.line([(x, y), (x + l*np.cos(a), y + l*np.sin(a))], fill=int(r.uniform(25, 120)))
ray = np.asarray(ray, np.float32)/255; g = lambda c, s: np.asarray(Image.fromarray(np.random.default_rng(s).normal(size=(N//c + 3,)*2).astype(np.float32)).resize((N, N), Image.BICUBIC)); f1, f2 = g(90, 1), g(9, 2); yy, xx = np.mgrid[:N, :N]
arr = yy > 480; pou = np.clip(.012 + .006*f1 + .10*st(48, 14, db) + .003*f2, 0, .5)*(q > .5); teinte = np.where(arr, .50, .12); al = teinte + (1 - teinte)*(ray*.16 + pou*.45); al = np.maximum(al, noir); al = np.where(xx > 895, np.where(yy < 200, .17 + ray*.3, 1.), al); al *= 1 - trou*(xx < 895)
ge = np.asarray(Image.fromarray(np.uint8(trou*255)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)/255; tr_ = np.clip(ge*4*(1 - ge), 0, 1)*(1 - trou)*(xx < 895); ux, uy = xx/N, yy/N; bo_ = np.minimum(np.minimum(ux - .905, .995 - ux), np.minimum(uy - .02, .17 - uy))*N; tr_ = np.maximum(tr_, (xx > 895)*(yy < 200)*st(3.2, 1.6, bo_)); clair = (xx > 895)*(yy > 285)*(yy < 335); al = np.where(clair, .36, np.maximum(al, 0.42*tr_))   # tranches polies de la trappe, rails transparents
H = noir*.5 - trou*3.; vis = np.zeros((N, N), np.float32)
def pose_vis(cx, cy, R=5.2): 
    global H; o = np.hypot(xx - cx, yy - cy); vis[:] = np.maximum(vis, st(R + .6, R - .6, o)); H = np.maximum(H, st(R + .5, R - 1.5, o)*2.); H = H - 1.6*st(2.6, 2.0, o)
for lot, L in (('av', [(-.565, .925), (-.36, .950), (-.12, .976), (.10, .994), (.200, 1.075), (.245, 1.215), (.262, 1.322), (.08, 1.311), (-.12, 1.278), (-.32, 1.213), (-.50, 1.120)]), ('ar', [(.372, 1.012), (.64, 1.024), (.905, 1.044), (.945, 1.300), (.68, 1.328), (.412, 1.328), (.388, 1.17), (.924, 1.165)])):
    for p in L: pose_vis(*(px(lot, p)/S))
col = np.ones((N, N, 3), np.float32)*np.array((.055, .060, .062)); col = np.where(arr[..., None], np.array((.020, .022, .024)), col); w = np.clip(ray*.16/np.maximum(al, .05) + pou*.5/np.maximum(al, .05), 0, 1)[..., None]; col = col*(1 - w) + np.array((.50, .46, .40))*w; n_ = np.maximum(noir, (xx > 895)*(yy > 200))[..., None]; col = col*(1 - n_) + (np.array((.016, .016, .017))*(1 + .15*f1[..., None]) + np.array((.10, .08, .06))*pou[..., None]*.35)*n_; col = col*(1 - vis[..., None]) + .30*vis[..., None]; col = np.where(clair[..., None], .15, col*(1 - tr_[..., None]) + .22*tr_[..., None]); col = np.where(((xx > 895)*(yy > 355)*(yy < 405))[..., None], .13, col)
rug = np.where(n_[..., 0] > .5, .48, .11 + .10*pou/.3 + ray*.35 + .012*f2); rug = np.where(vis > .5, .34, rug); gy, gx = np.gradient(H); n = np.stack((-gx, -gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; s = np.clip(col, 0, 1); s = np.where(s <= .0031308, s*12.92, 1.055*np.maximum(s, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', np.dstack((s, np.clip(al, 0, 1)))), ('nm.normal', n*.5 + .5), ('r.data', np.clip(rug, .05, 1))): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(OUT + 'cherrier_rally2_window_%s.png' % nom)
M = 256; y, x = np.mgrid[:M, :M]/M; t = np.minimum(abs(((x + y)*4) % 1 - .5), abs(((x - y)*4) % 1 - .5))/4/np.sqrt(2)*24; fil = st(.80, .60, t)        # maille en losange de 4,2 mm, fil de 1,4 mm (10 mm au plus)
Image.fromarray(np.dstack([np.full((M, M), 22, np.uint8)]*3 + [np.uint8(fil*255)])).save(OUT + 'cherrier_rally2_mesh_b.color.png'); 
# --- verrou affleurant (512 x 256) : plastique noir grene, fente du volet, bouton en demi-lune, six vis fraisees
w, h = 1024, 512; y, x = np.mgrid[:h, :w]; X, Y = (x/w - .5)*136, (y/h - .5)*68; sd = lambda px, py, a, b, ra, rb: None
def capsule(X, Y, x0, r0, x1, r1): d = x1 - x0; s = (r0 - r1)/d; c = np.sqrt(1 - s*s); u = (X - x0); v = abs(Y); k = np.clip((u + v*s/c)/d, 0, 1); return np.hypot(u - k*d, v) - (r0 + (r1 - r0)*k)
vo = capsule(X, Y, -34, 11.5, 22, 21.5); fente = st(1.25, .75, abs(vo)); dem = np.hypot(X - 9, Y) - 25.; dans = vo < -.5; f2_ = st(.95, .5, abs(np.hypot(X + 7, Y) - 27.))*dans*(X > 0); fente = np.maximum(fente, f2_); H = -2.2*fente + .25*st(0, -3, vo); vis_ = np.zeros_like(X); cr = np.zeros_like(X)
for a, b in ((-56, 0), (56, 0), (-28, 25), (28, 26.5), (-28, -25), (28, -26.5)): o = np.hypot(X - a, Y - b); H -= 1.5*st(4.1, 2.2, o); vis_ = np.maximum(vis_, st(3.9, 3.5, o)); cr = np.maximum(cr, st(1.6, 1.3, np.maximum(abs(X - a), abs((X - a)*.5 + (Y - b)*.866)))); H -= 1.0*st(1.6, 1.3, np.maximum(abs(X - a)*.866 + abs(Y - b)*.5, abs(Y - b)))
gr = np.random.default_rng(8).normal(size=(h, w)); gr = np.asarray(Image.fromarray(np.uint8(np.clip(gr*30 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(1.1)), np.float32)/255 - .5; H += gr*.22*(1 - vis_)
c = np.full((h, w, 3), .030) + gr[..., None]*.02; c = c*(1 - fente[..., None]*.92); c = c*(1 - vis_[..., None]) + .075*vis_[..., None]; ru = np.clip(.50 + gr*.3 - .12*vis_, .1, 1); po = np.clip(.05 + .25*st(3, .5, abs(vo)), 0, 1)*(1 - fente); c = c*(1 - po[..., None]*.35) + np.array((.20, .16, .11))*po[..., None]*.20
gy, gx = np.gradient(H*w/136); n = np.stack((-gx, -gy, np.ones_like(gx)), -1); n /= np.linalg.norm(n, axis=2)[..., None]; s = np.clip(c, 0, 1); s = np.where(s <= .0031308, s*12.92, 1.055*np.maximum(s, 1e-9)**(1/2.4) - .055)
for nom, a in (('b.color', s), ('nm.normal', n*.5 + .5), ('r.data', ru)): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).resize((512, 256), Image.LANCZOS).save(OUT + 'cherrier_rally2_latch_%s.png' % nom)
print('planche vitres, grillage et verrou ecrites')
