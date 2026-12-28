# Matieres en couches de l'outillage : metal photographie (ambientCG, CC0), usure des aretes, salete des creux, rayures, traces de main.   python Outils/outil_textures.py
import sys, os, pickle, numpy as np
from PIL import Image, ImageDraw, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import hab_modele as B; from hab_outils import bruit3
PL = os.environ.get('PLANCHE', 'outil'); TMP = 'D:/rallye2_hab/%s_' % PL; AMB = 'D:/rallye2_matieres/'; OUT = os.path.join(I, '..', '3D', 'textures_' + PL); os.makedirs(OUT, exist_ok=True); K = pickle.load(open(TMP + 'infos.pkl', 'rb')); PX, SS = K['px'], K['ss']; G = PX*SS; L = lambda n: np.load(TMP + n + '.npy')
ident = np.rint(L('id')*256).astype(int) - 1; lieu = ((L('lieu') - .5)*2*K['e'] + K['o']).astype(np.float32); nor = (L('dir')*2 - 1).astype(np.float32); ar_ = L('arete'); nm = L('relief')*2 - 1; grand = lambda a: np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((G, G), Image.BICUBIC)); cr = grand(L('creux')); jo = grand(L('joints'))
lin = lambda a: np.where(a <= .04045, a/12.92, ((a + .055)/1.055)**2.4); st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); mel = lambda a, b, t: a*(1 - t) + b*t
AM = {}
def amb(n, k, mm, d):                                                                    # image repetee tous les mm, ramenee a la finesse de la planche (d px/mm)
    t = max(16, min(2048, int(round(mm*d)))); c = (n, k, t)
    if c not in AM: a = Image.open(AMB + '%s/%s_2K-JPG_%s.jpg' % (n, n, k)); a = a.convert('RGB' if k in ('Color', 'NormalGL') else 'L').resize((t, t), Image.LANCZOS); AM[c] = np.asarray(a, np.float32)/255
    return AM[c]
def pose(im, a, b, mm): t = len(im); return im[np.floor(-b/mm*t).astype(int) % t, np.floor(a/mm*t).astype(int) % t]
def rayures(nb, lon, ep, g, angle=None, n=1024):                                         # rayures fines dessinees, raccord des bords
    c = ('ray', nb, lon, ep, g, angle)
    if c not in AM:
        r = np.random.default_rng(g); im = Image.new('L', (n*2, n*2)); d = ImageDraw.Draw(im)
        for _ in range(nb):
            x, y = r.uniform(0, n*2, 2); t = r.uniform(0, np.pi) if angle is None else r.normal(angle, .05); l = r.exponential(lon)*2; v = int(r.uniform(40, 255)); k = r.uniform(-.06, .06); P = [(x + np.cos(t + k*s)*l*s, y + np.sin(t + k*s)*l*s) for s in np.linspace(0, 1, 7)]
            for ox in (-2*n, 0, 2*n):
                for oy in (-2*n, 0, 2*n): d.line([(a + ox, b + oy) for a, b in P], v, int(r.choice(ep)))
        AM[c] = np.asarray(im.resize((n, n), Image.BOX), np.float32)/255
    return AM[c]
def eclats(nb, taille, g, n=1024):                                                         # petits eclats anguleux, tailles tres inegales
    c = ('ecl', nb, taille, g)
    if c not in AM:
        r = np.random.default_rng(g); im = Image.new('L', (n*2, n*2)); d = ImageDraw.Draw(im)
        for _ in range(nb):
            x, y = r.uniform(12, n*2 - 12, 2); k = min(taille*7, r.pareto(2.6)*taille + .8); t = np.sort(r.uniform(0, 2*np.pi, 7)); e = r.uniform(.35, 1, 7)*k; f = r.uniform(.4, 1); d.polygon([(x + np.cos(a)*b, y + np.sin(a)*b*f) for a, b in zip(t, e)], int(r.uniform(90, 255)))
        AM[c] = np.asarray(im.resize((n, n), Image.BOX), np.float32)/255
    return AM[c]
dm_ = [1.]; col = np.full((G, G, 3), .02, np.float32); rug = np.full((G, G), .5, np.float32); met = np.zeros((G, G), np.float32); H = np.zeros((G, G), np.float32); bord = np.ones((G, G), bool); X = np.array([1., 0, 0])
def matiere(m, a, b, P, N, ar, cre, d, q0):                                              # a = le long des stries, b = en travers (mm)
    n1, n2, n3 = bruit3(P, .030, 0), bruit3(P, .0085, 1), bruit3(P, .0030, 2); fb = .55*n1 + .3*n2 + .15*n3; un = np.ones_like(a); base = np.array(B.MAT[m][0]); h = 0*un
    if m in ('usine', 'alu', 'soudure', 'dore', 'inox'):
        poli = m == 'inox'; s = 'Metal012' if poli else 'Metal009'; mm = 210. if poli else 95.; c = lin(pose(amb(s, 'Color', mm, d), a, b, mm)); c = c/c.mean((0,)) if c.ndim == 2 else c; r = pose(amb(s, 'Roughness', mm, d), a, b, mm); r = r - r.mean()
        ton = np.array((.66, .66, .665) if m == 'usine' else (.56, .565, .57) if m == 'alu' else (.62, .60, .57) if m == 'inox' else (.55, .54, .52) if m == 'soudure' else (.72, .45, .10)); co = ton*np.clip(c, .4, 1.7)**(1.5 if poli else 2.1)*(1 + .10*fb)[:, None]
        if poli: ru = .15 + 1.1*r + .05*n1; f = pose(rayures(520, 170, (1, 1, 2), 5, 0.), a, b, 120.); ru = ru + .30*f; co = co*(1 - .22*f)[:, None]; h = h - .012*f
        else:
            o = np.interp(b % 97.3, np.linspace(0, 97.3, 700), np.convolve(np.random.default_rng(4).normal(size=700 + 2), (.25, .5, .25), 'valid')) if m != 'soudure' else 0*un      # passes d'outil
            ru = .27 + 1.0*r + .035*o + .06*n1; co = co*(1 + .035*o)[:, None]; h = h + .0035*o + .010*r
        if m == 'soudure': t_ = st(-.4, .6, n1)[:, None]; co = co*mel(np.array((1.05, .92, .70)), np.array((.62, .70, .95)), t_); ru = ru + .06
        e = st(.02, .20, ar)*(1 - .8*cre); co = mel(co, np.array((.80, .80, .80))*(ton/ton.max()), (.65*e)[:, None]); ru = mel(ru, .17*un, .6*e)                          # aretes polies par l'usage
        f = pose(rayures(260, 60, (1, 1, 2, 3), 8), a, b, 110.)*st(-.25, .45, n1 + .3*n2); co = co*(1 - .26*f)[:, None]; ru = ru + .24*f; h = h - .016*f
        k = np.maximum(pose(eclats(260, 2.2, 31), a, b, 100.)*st(.05, .6, n2 + .2*n1), pose(eclats(2600, 2.6, 32), a, b, 80.)*st(.05, .22, ar)); co = co*(1 - .30*k)[:, None]; h = h - .045*k; ru = ru + .15*k                                         # petits chocs, surtout sur les aretes
        return co, ru, un*1., h
    if m == 'alu_noir':
        co = np.array((.021, .0215, .023))*(1 + .22*fb)[:, None]; ru = .43 + .10*n1 + .06*n2; r = pose(amb('Metal009', 'Roughness', 70., d), a, b, 70.); ru = ru + .5*(r - r.mean()); f = pose(rayures(260, 60, (1, 1, 2), 8), a, b, 90.)*st(0, .5, n1 + .2)
        k = np.maximum(pose(eclats(300, 2.4, 33), a, b, 100.)*st(.1, .6, n2), pose(eclats(5200, 3.4, 34), a, b, 70.)*st(.03, .16, ar)); e = np.clip(st(.20, .42, ar + .10*n3 + .05*n2)*(1 - cre) + .7*f*st(.3, .6, n2 + .2) + k, 0, 1); co = mel(co, np.array((.50, .50, .505)), e[:, None]); return co, mel(ru, .30*un, e), .25 + .75*e, -.012*e
    if m in ('gomme', 'mousse', 'noir', 'noir_fond'):
        mm = 60.; c = lin(pose(amb('Rubber004', 'Color', mm, d), a, b, mm)).mean(1); c = c/max(c.mean(), 1e-6); g = {'gomme': (.0095, .50), 'mousse': (.0075, .90), 'noir': (.0090, .42), 'noir_fond': (.004, .9)}[m]; co = np.array((1., 1., 1.04))*g[0]*(np.clip(c, .3, 2.2)*(1 + .30*fb))[:, None]; ru = g[1] + .10*n1 + .05*n3; h = .030*(c - 1)*(m != 'noir')
        if m == 'mousse': p = st(.10, .55, bruit3(P, .0011, 4))*.5 + .5*st(.1, .6, bruit3(P, .0020, 5)); h = h - .085*p; co = co*(1 - .35*p)[:, None]; l = st(-.1, .6, n1); ru = ru - .20*l; co = co*(1 + .25*l)[:, None]      # pores, zones lustrees par les gants
        e = st(.05, .25, ar)*st(-.3, .5, n2); co = mel(co, co*1.9 + .003, (.45*e)[:, None]); return co, ru, 0*un, h
    if m in ('maille', 'tissu'):                                                         # neoprene double de jersey : cotes fines, bouloches, usure grise sur les plis
        p = 1.15; k = np.abs(((a/p) % 1)*2 - 1); l = np.abs(((b/.95 + .5*(np.floor(a/p) % 2)) % 1)*2 - 1); w = (1 - k**2.2)*(.55 + .45*l); co = np.array((.0165, .0165, .0175))*(.42 + 1.05*w)[:, None]*(1 + .28*fb)[:, None]; ru = .86 + .06*n1; h = .11*w
        e = st(.03, .16, ar)*(1 - cre) + .55*st(.15, .75, n1 + .3*n2); co = mel(co, np.array((.052, .051, .050))*(.5 + .7*w)[:, None], (.55*np.clip(e, 0, 1))[:, None]); t = np.maximum(pose(eclats(900, 1.6, 35), a, b, 95.), pose(rayures(240, 9, (1, 1, 2), 36), a, b, 95.))*st(-.3, .6, n1 + .3*n2); co = mel(co, np.array((.15, .145, .135)), (.38*t)[:, None]); return co, ru, 0*un, h
    if m in ('fil', 'fil_blanc'): return np.array((.030, .030, .031))*(1 + .5*n3)[:, None], .7*un, 0*un, h
    fi = lambda p: float(np.clip((dm_[0]*p - 2.2)/2., 0, 1)); r0_, me0 = B.MAT[m][2], B.MAT[m][1]                                                                       # un motif plus fin que 2 points de planche s'efface au lieu de moirer
    if m in ('peint_noir', 'peint_rouge', 'peint_vert', 'peint_bleu', 'laque', 'rouge', 'encre_rouge', 'alu_rouge', 'anorouge', 'anobleu'):                                         # laque : peau d'orange, micro-rayures, eclats jusqu'au metal sur les aretes
        ano = m in ('alu_rouge', 'anorouge', 'anobleu'); po = bruit3(P, .0016, 6); co = base*(1 + .07*fb)[:, None]; ru = r0_ + .05*n1 + .03*n2; h = .006*po; f = pose(rayures(300, 40, (1, 1, 2), 18), a, b, 100.)*st(-.3, .5, n1 + .3*n2); co = mel(co, base*.55 + .10, (.30*f)[:, None]); ru = ru + .22*f
        k = np.maximum(pose(eclats(240, 2.0, 41), a, b, 100.)*st(.25, .7, n2 + .2*n1)*.8, pose(eclats(3600, 3.0, 42), a, b, 75.)*st(.04, .18, ar)); e = np.clip(k + st(.26, .46, ar + .08*n3)*(1 - cre), 0, 1); return mel(co, np.array((.56, .56, .57)) if ano else np.array((.30, .29, .28)), e[:, None]), mel(ru, .34*un, e), mel(me0*un, .9, e), h - .05*k
    if m in ('plast_gris', 'plast_noir', 'plast_rouge', 'noir_mat', 'grip', 'b_bleu', 'b_rouge', 'b_vert', 'jaune', 'orange', 'blanc'):                              # plastique injecte : grain, lustre sur les bords, raclures blanchies
        gr_ = bruit3(P, .0011, 7); co = base*(1 + .10*fb)[:, None]; ru = r0_ + .07*n1 + .05*n2; h = (.016 if m in ('grip', 'noir_mat', 'plast_gris') else .008)*gr_; l = st(.03, .20, ar)*(1 - .7*cre); ru = ru - .16*l; f = np.maximum(pose(rayures(240, 26, (1, 1, 2), 19), a, b, 90.)*st(-.1, .6, n1 + .3*n2), pose(eclats(2400, 2.2, 43), a, b, 80.)*st(.06, .22, ar)); co = mel(co, base*.6 + .085, (.42*f + .16*l)[:, None]); return co, ru + .12*f, me0*un, h - .020*f
    if m in ('sangle_lime', 'sangle_rouge') or (m == 'sangle' and q0 > 5):               # sangle polyester : cotes en long, chevrons, lisieres, peluche grise sur les bords, gomme la ou elle frotte, passee par endroits
        k1, k2 = fi(2.6), fi(1.7); c_ = a/2.6; co_ = 1 - np.abs((c_ % 1)*2 - 1)**2.4; ch = np.abs(((b/1.7 + .5*np.where(np.floor(c_) % 2 > 0, 1, -1)*((c_ % 1)*2 - 1)) % 1)*2 - 1); w = mel(.6*un, co_, k1)*(.62 + .38*mel(.5*un, ch, k2)); li = st(q0 - 2.6, q0 - 1.6, np.abs(a)); w = mel(w, .75 + .25*ch*k2, li)
        long_ = bruit3(np.stack((a*0 + 3, b/1000, a*0), 1), .055, 51); fil_ = bruit3(np.stack((a/1000*2.2, b/1000*.12, a*0), 1), .0022, 52); pas_ = np.clip(.5 + .5*long_ + .35*n1, 0, 1); gris_ = base.mean()
        co = base*(.36 + .84*w)[:, None]*(1 + .10*fil_ + .10*fb)[:, None]; co = mel(co, co*.78 + gris_*.20, (.35*pas_)[:, None])
        pe = st(q0 - 3.2, q0 - .2, np.abs(a) + 1.3*n3)*(.45 + .4*np.clip(n2 + .4, 0, 1)); co = mel(co, base*.55 + .075, (.62*pe)[:, None]); us = st(.05, .22, ar)*(1 - cre)*st(-.3, .5, n2); co = mel(co, base*.6 + .085, (.45*us)[:, None])
        r_ = np.hypot(P[:, 0], P[:, 1] - 1.42); go = np.exp(-((r_ - .285)/.050)**2)*st(-.45, .55, n1 + .5*n2 + .3*n3); co = mel(co, np.array((.020, .019, .018)), (.50*go*(m != 'sangle'))[:, None]); ta = st(.10, .75, bruit3(P, .024, 53) + .45*n2 + .25*n3); co = mel(co, np.array((.060, .048, .034))*(.5 + .7*w)[:, None], (.50*ta)[:, None]); so = st(-.2, .8, n1 + .5*n2)*(1 - w); co = mel(co, np.array((.045, .036, .026)), (.55*so)[:, None])      # terre prise dans la trame
        f = pose(rayures(200, 14, (1, 1, 2), 54), a, b, 80.)*st(-.1, .6, n1); co = mel(co, base*.8 + .10, (.25*f)[:, None]); return co, .70 + .10*(1 - w) + .06*n1, 0*un, .15*w - .03*ta
    if m in ('nylon', 'velcro', 'sangle', 'sangle_verte', 'manchon', 'elastique', 'carbone'):                                                                          # tissages
        p = {'nylon': 1.3, 'velcro': 1.6, 'elastique': 2.2, 'carbone': 4.}.get(m, 2.4); k_ = fi(p); u, v = a/p, b/p
        if m == 'nylon': q = np.where((np.floor(u) + np.floor(v)) % 2 > 0, np.sin(np.pi*(u % 1)), np.sin(np.pi*(v % 1)))
        elif m == 'velcro': q = st(-.5, .8, bruit3(P, .0013, 8))
        elif m == 'elastique': q = np.abs(np.sin(np.pi*u))
        elif m == 'carbone': q = np.where((np.floor(u) + np.floor(v)) % 4 < 2, .30 + .4*(u % 1), .9 - .4*(v % 1))
        else: q = 1 - np.abs(((u + np.abs((v % 4) - 2)*1.0) % 1)*2 - 1)
        q = mel(.55*un, q, k_); us = st(.04, .20, ar)*(1 - cre) + .4*st(.2, .8, n1 + .3*n2); co = base*(.62 + .70*q)[:, None]*(1 + .16*fb)[:, None]; co = mel(co, base*.8 + .035, (.35*np.clip(us, 0, 1))[:, None]); return co, r0_ + .05*n1 + (0 if m == 'carbone' else .06), 0*un, (.02 if m == 'carbone' else .09)*q*k_
    if m in ('film_noir', 'film_acier', 'film_papier', 'pansement'): pl = bruit3(P*[1, .45, 1], .013, 9) + .5*bruit3(P, .005, 10); return base*(1 + .10*pl + .05*n1)[:, None], np.clip(r0_ + .05*n1 + .04*pl, .08, 1), me0*un, .22*pl      # plastique souple : plis qui accrochent la lumiere
    if m == 'eva': p = st(.1, .7, bruit3(P, .0014, 4)); return base*(1 + .20*fb - .25*p)[:, None], .86 + .05*n1, 0*un, -.05*p
    if m == 'bichro': t_ = n1 + .5*n2; e = st(.05, .25, ar); co = base*np.stack((1 + .10*t_, 1 - .06*t_, 1 - .35*t_), 1); return mel(co, np.array((.62, .60, .56)), (.6*e)[:, None]), .30 + .06*n2 - .08*e, un, .008*n3
    if m in ('etiq', 'etiq_jaune', 'etiq_noir', 'kraft_clair', 'ciel_ad', 'violet_ad', 'lime'):                                                                       # etiquettes et rubans : bords salis, coins frottes
        f = pose(rayures(220, 24, (1, 1, 2), 23), a, b, 80.)*st(-.2, .5, n1); s_ = st(.10, .55, cre + .25*n2)*.5 + .20*st(.0, .9, n1); co = base*(1 + .05*fb)[:, None]; co = mel(co, base*np.array((.52, .46, .38)), s_[:, None]); co = mel(co, base*.45 + .03, (.40*f)[:, None]); return co, r0_ + .08*n1 + .20*f, 0*un, .010*n2 - .012*f
    return base*(1 + .10*fb)[:, None], r0_ + .06*n1, me0*un, h
for k, x, y, w, h_, d in K['cart']:
    s = np.s_[y*SS:(y + h_)*SS, x*SS:(x + w)*SS]; idc = ident[s]; P, N = lieu[s].reshape(-1, 3), nor[s].reshape(-1, 3); N = N/np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]; bord[s] = False; bord[y*SS:y*SS + 3, x*SS:(x + w)*SS] = bord[y*SS:(y + h_)*SS, x*SS:x*SS + 3] = True; f = K['formes'][k]; dm = d/1000*SS; dm_[0] = d/1000; nom_ = K['noms'][k]; cric = nom_ == 'cric'
    if f[0] == 'tour': _, o, dd, u, v, r0 = f; q = P - o; z = q @ dd; e = q - z[:, None]*dd; r = np.linalg.norm(e, axis=1); a, b = np.arctan2(e @ v, e @ u)*r0*1000, (z + r0 - r)*1000; a, b = (b, a) if K['mats'][idc.ravel()[len(idc.ravel())//2]] == 'inox' and r0 < .02 else (a, b)
    elif f[0] == 'ruban':                                                                 # sangle : a = en travers depuis le milieu, b = le long, quelle que soit la direction du brin
        _, C, K_, hw = f; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; i = np.concatenate([((p[:, None] - C[None])**2).sum(2).argmin(1) for p in np.array_split(P, max(1, len(P)//20000))]); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e = P - C[i]; a, b = (e*K_[i]).sum(1)*1000, (l[i] + (e*T[i]).sum(1))*1000; r0 = hw*1000
    elif f[0] == 'tube':
        _, C, r0 = f; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; nq = max(2, int(l[-1]/.0008)); li = np.linspace(0, l[-1], nq); C2 = np.stack([np.interp(li, l, C[:, i]) for i in range(3)], 1); T2 = np.stack([np.interp(li, l, T[:, i]) for i in range(3)], 1); i = np.concatenate([((p[:, None] - C2[None])**2).sum(2).argmin(1) for p in np.array_split(P, max(1, len(P)*nq//4000000))]); e = P - C2[i]; u = np.cross(T2[i], (0, 0, 1.) if abs(T2[0, 2]) < .7 else (0, 1., 0)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(T2[i], u); a, b = (li[i] + (e*T2[i]).sum(1))*1000, np.arctan2((e*v).sum(1), (e*u).sum(1))*r0*1000
    else:
        A_ = np.stack(f[2:5]) if f[0] == 'bloc' else np.eye(3); Q = (P - (f[1] if f[0] == 'bloc' else K['o'])) @ A_.T*1000; n = np.abs(N @ A_.T); i = n.argmax(1); lg = int(np.abs(A_ @ X).argmax()); a, b = np.zeros(len(P)), np.zeros(len(P))
        for j in range(3): u = [t for t in range(3) if t != j]; u = u[::-1] if u[1] == lg else u; m_ = i == j; a[m_], b[m_] = Q[m_, u[1]] if lg == j else Q[m_, u[0]], Q[m_, u[0]] if lg == j else Q[m_, u[1]]
    ar, ao = ar_[s].ravel(), np.clip(cr[s].ravel(), 0, 1); jj = np.clip(jo[s].ravel(), 0, 1); cre = np.clip(1 - st(.45, .92, ao)*st(.25, .80, jj), 0, 1); ar = ar*st(.55, .85, ao); C_ = np.zeros((len(P), 3)); R_, M_, H_ = (np.zeros(len(P)) for _ in range(3)); I_ = idc.ravel()
    for i in np.unique(I_):
        if i < 0: continue
        g = I_ == i; C_[g], R_[g], M_[g], H_[g] = matiere(K['mats'][i], a[g], b[g], P[g], N[g], ar[g], cre[g], dm, r0 if f[0] in ('tour', 'tube', 'ruban') else 0)
    # par-dessus tout : mains, coulures, poussiere de speciale
    t = P @ X; bas_, haut_ = lieu[..., 0][ident >= 0].min() if False else K['o'][0] - .26, 0; n1, n2, n3 = bruit3(P, .042, 11), bruit3(P, .012, 12), bruit3(P, .0035, 13); im = K['mats'][int(np.bincount(np.maximum(I_, 0)).argmax())]
    dg = pose(amb('Fingerprints002', 'Opacity', 85., dm), a, b, 85.)*st(-.2, .5, n1)*(st(.06, .22, t) if cric else 1); R_ += .22*dg*M_; C_ *= (1 - .10*dg*M_)[:, None]
    co = pose(amb('SurfaceImperfections003', 'Opacity', 130., dm), a if f[0] == 'tour' else b, t*1000, 130.)*st(-.1, .6, n1 + .2*n2); C_ *= (1 - .22*co)[:, None]; R_ += .16*co
    sa = pose(amb('SurfaceImperfections017', 'Opacity', 110., dm), a, b, 110.); pied = st(-.10, -.24, t) if cric else .55*st(.050, .0, P[:, 2] - K['bas'][nom_]) + .30*st(.55, .95, N[:, 2]); pou = np.clip(st(.30, .95, cre + .35*n2 + .22*n3)*(.45 + .45*pied) + pied*st(.05, .75, .5*sa + .5*n2 + .35*n1)*(.50 if cric else .34) + .10*sa*st(0, .7, n1), 0, .80)
    te = np.array((.115, .092, .066))*(1 + .35*n3)[:, None]; C_ = mel(C_, te, pou[:, None]); R_ = mel(R_, .88, np.clip(pou*1.25, 0, 1)); M_ = mel(M_, 0, np.clip(pou*1.15, 0, 1)); H_ += .010*pou*n3
    gr = (1. if cric else 0.)*st(.45, .95, cre + .20*n1)*np.exp(-((t - .181)/.035)**2)*.6; C_ *= (1 - .70*gr)[:, None]; R_ = mel(R_, .30, .6*gr)                                                # gras autour du joint de tete
    z = idc.shape; col[s], rug[s], met[s], H[s] = C_.reshape(*z, 3), R_.reshape(z), M_.reshape(z), (H_*dm).reshape(z)
# plaques gravees et ecritures : creusees, encre un peu partie
def plat(Q, d, u): t = np.cross(d, u); e = Q @ d; p, q = Q @ u, Q @ t; return (np.hypot(p, q)*np.arctan2(q, p))[..., None]*t + e[..., None]*d
SG = np.load(os.path.join(I, '..', '3D', 'hab_signes.npz')); usu = np.clip(1.10 - .55*st(.35, .75, bruit3(lieu.reshape(-1, 3), .0042, 21).reshape(G, G) + .5*bruit3(lieu.reshape(-1, 3), .0012, 22).reshape(G, G)), .55, 1)
for T, Pu, S in K['signes'] + K['cyl']:
    for m, nom, o, *AX, haut in S:
        cyl = len(AX) == 3; (d_, u_, x) = AX if cyl else (None, None, AX[0]); y = np.cross(u_, x) if cyl else AX[1]      # cylindre : (axe, face, sens de lecture), ecriture enroulee
        M = SG['gris_' + nom].astype(np.float32)/255; h, w = M.shape; z = np.cross(x, y)
        for t, p in zip(T, Pu*SS):
            n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n); E = np.column_stack((p[1] - p[0], p[2] - p[0]))
            if cyl:
                w_ = t.mean(0) - o; w_ = w_ - (w_ @ d_)*d_
                if n @ w_ < .5*np.linalg.norm(w_): continue
            elif n @ z < .5 or abs((t - o) @ z).min() > .006: continue
            a, b = np.maximum(np.floor(p.min(0)).astype(int), 0), np.minimum(np.ceil(p.max(0)).astype(int), G); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]]; F = np.linalg.inv(E); A = np.zeros(xx.shape, np.float32)
            for i in (.17, .5, .83):
                for j in (.17, .5, .83): g = np.stack((xx + i - p[0, 0], yy + j - p[0, 1]), -1) @ F.T; Q = t[0] - o + g[..., :1]*(t[1] - t[0]) + g[..., 1:]*(t[2] - t[0]); Q = plat(Q, d_, u_) if cyl else Q; u, v = np.floor((Q @ x)*h/haut + w/2).astype(int), np.floor(h/2 - (Q @ y)*h/haut).astype(int); A += np.where((u >= 0) & (u < w) & (v >= 0) & (v < h), M[np.clip(v, 0, h - 1), np.clip(u, 0, w - 1)], 0)/9
            g = np.stack((xx + .5 - p[0, 0], yy + .5 - p[0, 1]), -1) @ F.T; A = A*((g[..., 0] > -1e-6) & (g[..., 1] > -1e-6) & (g.sum(-1) < 1 + 1e-6)); s = np.s_[a[1]:b[1], a[0]:b[0]]; k = A*usu[s]; c = np.array(B.MAT[m][0]); col[s] = col[s]*(1 - k[..., None]) + c*k[..., None]; rug[s] = mel(rug[s], .55, k); met[s] = met[s]*(1 - k); H[s] -= A*.9
gy, gx = np.gradient(H); s = np.zeros((G, G), bool)
for ax in (0, 1):
    for r in (-1, 1): s |= np.roll(ident, r, ax) != ident
s |= bord | (ident < 0); gx[s] = gy[s] = 0; z = np.maximum(nm[..., 2], .08); n = np.stack((nm[..., 0]/z - np.clip(gx, -.9, .9), nm[..., 1]/z - np.clip(gy, -.9, .9), np.ones((G, G), np.float32)), -1)
red = lambda a: a.reshape(PX, SS, PX, SS, *a.shape[2:]).mean((1, 3)); n = red(n/np.linalg.norm(n, axis=2)[..., None]); lo = np.linalg.norm(n, axis=2); n /= lo[..., None]; ao = np.clip(red(cr), 0, 1)*np.clip(.25 + .85*red(jo), 0, 1); c = np.clip(red(col), 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4) - .055); r = np.sqrt(np.clip(red(np.clip(rug, .07, 1)), 0, 1)**2 + np.clip(1 - lo, 0, .3)*.35)
def sauve(nom, a): Image.fromarray(np.clip(np.rint(a[::-1]*255), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'cherrier_rally2_%s_%s.png' % ('stands' if PL == 'stand' else 'tools', nom)))
sauve('b.color', c); sauve('nm.normal', n*.5 + .5); sauve('r.data', np.clip(r, 0, 1)); sauve('m.data', np.clip(red(met), 0, 1)); sauve('ao.data', ao); print('OUTIL textures', PX, 'px ecrites')
