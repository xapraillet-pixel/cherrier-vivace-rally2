# Attaches rapides des deux capots : volet qui se souleve, une zone cliquable par attache, plus d'ouverture par l'habitacle. Architecture du capot de course de l'ETK K du jeu (deux attaches, l'effort d'ouverture attend que l'autre soit ouverte).
# Appele par ext_jbeam.py (capot n°1) et ext_rampe_jeu.py (modeles, matiere, capot n°2).   python Outils/ext_attaches.py : planche seule   |   essai du capot : ext_capot_essai.py
# Budget : 250 triangles par attache (92 avant, volet peint). Forme d'apres la photo du pilote d'essai (References/attaches_capot) ; cotes 128 x 64 mm, position de l'axe et ouverture a 80 degres supposees. Creux sous le volet : dans le relief, le capot n'est pas perce.
import os, sys, copy, json, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..'); PRE = 'cherrier_rally2_'; MAT = PRE + 'hood_latch'; LEVE = 80
def capsule(X, Y, x0, r0, x1, r1): d = x1 - x0; s = (r0 - r1)/d; c = np.sqrt(1 - s*s); u = X - x0; v = abs(Y); k = np.clip((u + v*s/c)/d, 0, 1); return np.hypot(u - k*d, v) - (r0 + (r1 - r0)*k)
def contour():
    """bord du volet (mm -> m) : goutte de la fente, bout large arrondi contre le bouton ; symetrique, commence au bout etroit"""
    b = np.arcsin(10/56); c0, c1 = np.array((-34., 0)), np.array((22., 0)); d = np.array((-np.sin(b), np.cos(b))); lo, hi = c0 + 10.6*d, c1 + 20.6*d; ks = np.linspace(0, 1, 2000)[:, None]; q = lo + (hi - lo)*ks; k = np.flatnonzero((q[:, 0] > 0) & (np.hypot(q[:, 0] + 7, q[:, 1]) > 26.2))[0]; fin = q[k]; a = np.arctan2(fin[1], fin[0] + 7)
    haut = np.array([c0 + 10.6*np.array((np.cos(t), np.sin(t))) for t in np.linspace(np.pi, np.pi/2 + b, 4)] + [(lo + fin)/2] + [(-7 + 26.2*np.cos(t), 26.2*np.sin(t)) for t in np.linspace(a, 0, 5)]); return np.concatenate((haut, (haut[1:-1]*[1, -1])[::-1]))/1000
PIV = np.array((-.033, -.007)); UVX = lambda x, dessous: (x*1000 + 47)/136 + .5*dessous                                       # axe du volet (le long de la platine, sous la tole) ; moitie basse de la planche : dessus du volet a gauche, dessous a droite
def coupe_T(pl):
    """coupe en deux tout triangle dont un cote passe (vu a plat, dans les UV) par un point d'un autre triangle"""
    p, N, u = [list(a) for a in pl]; pts = {tuple(np.round(q, 7)): (q, v) for t, w in zip(p, u) for q, v in zip(t, w)}.values(); k = n = 0
    while k < len(p):
        for i in range(3):
            j, l = (i + 1) % 3, (i + 2) % 3; a, d = u[k][i], u[k][j] - u[k][i]; L = d @ d
            if L < 1e-12: continue
            c = [(q, v, s) for q, v in pts for s in [(v - a) @ d/L] if .02 < s < .98 and np.linalg.norm(v - a - s*d) < 2e-3 and np.linalg.norm(q - p[k][i] - s*(p[k][j] - p[k][i])) < .003]
            if not c: continue
            q, v, s = c[0]; m = N[k][i]*(1 - s) + N[k][j]*s; new = [(p, q), (N, m/np.linalg.norm(m)), (u, v)]
            for A, z in new: t = A[k]; A[k] = np.array([t[i], z, t[l]]); A.append(np.array([z, t[j], t[l]]))
            n += 1; break
        else: k += 1
    print('platine : %d triangles coupes contre les fentes' % n); return [np.array(a) for a in (p, N, u)]

def maillages():
    """platine (les deux cotes ensemble, repere voiture) et volets (un par cote, repere a leur axe). Volet a fleur : son epaisseur, ses bras et son axe sont sous la tole quand il est ferme."""
    from ext_pieces import rayon, uni, Pieces
    E = np.load(R + '/3D/ext_pieces.npz'); H = np.concatenate([E[k].astype(float) for k in E.files if k.startswith('capot') and k.endswith('|p')]); pl = [E['attaches0_L|verrou|' + c].astype(float) for c in 'pnu']
    P, u = pl[0].reshape(-1, 3), (pl[2].reshape(-1, 2) - .5)*[.136, .068]; X = np.linalg.lstsq(np.c_[u, np.ones(len(u))], P, rcond=None)[0]; e, f, o = uni(X[0]), X[1], X[2]; f = uni(f - e*(f @ e)); n = uni(np.cross(e, f)); n = n if n[2] > 0 else -n                 # repere de la platine retrouve par ses UV
    bord = capsule(u[:, 0]*1000, u[:, 1]*1000, -32, 32, 32, 32 - 1e-9) > -.25; P = P.copy(); pl[0] = P.reshape(-1, 3, 3); b = np.array([(i/8, j/8, 1 - (i + j)/8) for i in range(9) for j in range(9 - i)]); ok = ~bord.reshape(-1, 3).any(1); x = np.einsum('ij,tjk->tik', b, pl[0][ok]).reshape(-1, 3); g = max((q - p) @ n for p in x for q in [rayon(H, p + n*.05, -n)[0]]); mo = max(g + .0004, 0); P[~bord] += n*mo; P[bord] -= n*.014; pl[0] = P.reshape(-1, 3, 3); print('platine relevee de %.1f mm : le pli du capot la traversait' % (mo*1000)); print('platine : %d coins de bord enfonces de 14 mm (elle baillait dans le creux du capot)' % bord.sum())
    pl = coupe_T(pl)                                                                        # un point du dessus tombait au milieu du bord droit du biseau : fente de 1,5 mm, on voyait le capot
    c = contour(); m = len(c); haut = lambda q: rayon(pl[0], o + e*q[0] + f*q[1] + n*.05, -n)[0]; w = np.array([1, .5]); S = c + (np.stack((np.clip(c[:, 0], -.034, .008), 0*c[:, 0]), 1) - c)*.05; zt = lambda q: np.array([(haut(p) - o) @ n for p in q]); d = [(i, (m - i) % m) for i in range(m//2 + 1)]
    pt = lambda q, z: o + e*q[:, :1] + f*q[:, 1:] + n*np.asarray(z).reshape(-1, 1); uv = lambda q, b: np.stack((UVX(q[:, 0], b), (.5 + q[:, 1]/.068)*.5), -1); plat = lambda v, k: np.tile(np.array(k), (len(v), 3, 1))
    def nappe(z, q, b, sens): T = [(z[list(r)], uv(q, b)[list(r)]) for (a, a_), (b1, b_) in zip(d[:-1], d[1:]) for r in ((a, b1, b_), (a, b_, a_)) if len(set(r)) == 3]; return np.array([t[0] for t in T]), np.array([t[1] for t in T]), sens
    up = .0009
    for _ in range(12):                                                                   # juste au-dessus de la platine partout : les deux ne sont pas facettees pareil
        T = nappe(pt(S, zt(S) + up), S, 0, n)[0]; b = np.array([(i/6, j/6, 1 - (i + j)/6) for i in range(7) for j in range(7 - i)]); x = np.einsum('ij,tjk->tik', b, T).reshape(-1, 3); g = min((p - q) @ n for p in x for q in [rayon(pl[0], p + n*.05, -n)[0]])
        if g > .0004: break
        up += .0005 - g if g < .0004 else 0
    print('volet : dessus a %.1f mm de la platine au plus pres, bord a %.1f mm' % (g*1000, up*1000)); Q = Pieces(); z = zt(c); G = np.array([pt(c, z - .0035), pt(c, z + up - .0005), pt(S, zt(S) + up)]); Q.grille(G, 'v', 'volet', True, ('hors', tuple(pt(np.array([[-.01, 0.]]), -.001)[0])), np.array([uv(c, 0), uv(c, 0), uv(S, 0)]))
    for a in (nappe(G[2], S, 0, n), nappe(G[0], c, 1, -n)): Q.pose(a[0], 'v', 'volet', ('dir', a[2]), a[1])
    prof = np.array([(-.040, -.001), (-.012, -.001), (-.018, -.0085), (-.025, -.0075), (PIV[0] + .004, PIV[1] - .0045), (PIV[0] - .005, PIV[1] - .003)]); pr = lambda y: o + e*prof[:, :1] + f*y + n*prof[:, 1:]                           # bras echancre
    for y in (-.0075, .0075):
        A, B = pr(y - .0014), pr(y + .0014); k = np.array([UVX(-.044, 0), .02]); cc = tuple((A.mean(0) + B.mean(0))/2); T = [r for i in range(len(prof)) for r in ((A[i], A[i-1], B[i-1]), (A[i], B[i-1], B[i]))]; Q.pose(np.array(T), 'v', 'volet', ('hors', cc), plat(T, k))
        for F, sg in ((A, -1), (B, 1)): T = [(F[0], F[1], F[2]), (F[0], F[2], F[3]), (F[0], F[3], F[4]), (F[0], F[4], F[5])]; Q.pose(np.array(T), 'v', 'volet', ('dir', f*sg), plat(T, k))
    t = np.linspace(0, 2*np.pi, 7)[:-1]; a = np.array([[o + e*(PIV[0] + .0018*np.cos(q)) + n*(PIV[1] + .0018*np.sin(q)) + f*y for q in t] for y in (-.0105, .0105)]); Q.grille(a, 'v', 'axe', True, ('hors', tuple(a.mean((0, 1)))), np.full((2, 6, 2), (UVX(.017, 0), .46)))
    p, N, v, _, _ = Q.fin(35); h = o + e*PIV[0] + n*PIV[1]; ht = lambda q: q*[1, .5] + [0, .5]; mi = lambda q: (q*[-1, 1, 1])[:, ::-1]; print('volet : %d triangles, platine %d' % (len(p), len(pl[0])))
    o_ = {'hood_latch_plates': {MAT: [np.concatenate((pl[0], mi(pl[0]))), np.concatenate((pl[1], mi(pl[1]))), *[np.concatenate((ht(pl[2]), ht(pl[2])[:, ::-1]))]*2]}}; p = p - h
    [o_.__setitem__('hood_latch_lever_' + s, {MAT: [p, N, v, v] if s == 'L' else [mi(p), mi(N), v[:, ::-1], v[:, ::-1]]}) for s in 'LR']; return o_, h
def planche(out):
    """512 x 512, d'apres References/attaches_capot : platine et creux (axe, ressort, support, trou de la goupille) en haut ; dessus puis dessous du volet en bas"""
    st = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1)); w, h = 1024, 512; y, x = np.mgrid[:h, :w]; Y = (y/h - .5)*68; rg = np.random.default_rng(8); bru = lambda r: (lambda q: q/abs(q).max())(np.asarray(Image.fromarray(np.uint8(np.clip(rg.normal(size=(h, w))*30 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(r)), np.float32) - 128)
    gr, gros = bru(1.1), bru(28); O = []
    for bas in (False, True):
        X = (x/w - .5)*136 if not bas else (x % (w//2))/w*136 - 47; dess = bas & (x >= w//2); vo = capsule(X, Y, -34, 11.5, 22, 21.5); bou = np.hypot(X + 7, Y) - 27.; V = np.maximum(vo, np.where(X > 0, bou, -99)); Z0 = np.zeros((h, w)); fente = st(1.25, .75, abs(vo)); f2 = st(.95, .5, abs(bou))*(vo < -.5)*(X > 0); fe = np.maximum(fente, f2)*(not bas)
        H = -2.2*fe + gr*.10; c = np.full((h, w, 3), .020) + gr[..., None]*.006; ru = .52 + gr*.10; ao = 1 - .75*fe; vis, cr, noir = Z0.copy(), Z0.copy(), Z0.copy()
        if not bas:
            for a, b in ((-56, 0), (56, 0), (-28, 25), (28, 26.5), (-28, -25), (28, -26.5)): o = np.hypot(X - a, Y - b); H -= 1.5*st(4.1, 2.2, o); vis = np.maximum(vis, st(3.6, 3.2, o)); k = st(1.7, 1.4, np.maximum(abs(X - a)*.866 + abs(Y - b)*.5, abs(Y - b))); H -= 1.0*k; cr = np.maximum(cr, k)
            d = st(-.6, -2.2, V); mur = np.clip(-V/9, 0, 1); H -= 5*d; ao *= 1 - d*(.86 - .42*mur); c = c*(1 - .5*d[..., None]); bt = lambda x0, x1, yy, r=.4: st(r, -r, np.maximum(np.maximum(x0 - X, X - x1), abs(Y) - yy))
            trou = st(.5, -.4, np.maximum(np.hypot(X - 9.5, Y*.92) - 9.2, 6.6 - X)); noir = trou; H -= 4*trou; bloc = bt(1.6, 6.4, 10.5)*(1 - trou); H += 3.2*bloc; ao = np.maximum(ao, .75*bloc); jou = bt(-31, 1.6, 12.2, .3)*(1 - bt(-31.5, 1.7, 10.2, .3))*(vo < -1.5); H += 2.4*jou                       # support et joues en plastique
            axe = st(1.9, 1.5, abs(X + 26))*st(10., 9.6, abs(Y)); H += 2.6*axe; ph = X*2*np.pi/2.6 + Y*.28; res = st(4.4, 4.0, abs(Y))*bt(-21, 1.4, 9); fil = res*st(-.25, .35, np.cos(ph)); H += fil*(1.2 + 1.6*np.sqrt(np.clip(1 - (Y/4.4)**2, 0, 1))); tige = st(1.8, 1.5, abs(Y))*bt(-24, 1.5, 9)*(1 - fil); H += tige*1.2; tet = st(2.3, 1.9, np.hypot(X - 4, abs(Y) - 6.6)); H += 1.2*tet; vis = np.maximum.reduce((vis, axe, fil, tige*.8, tet)); ao = np.maximum(ao, .85*np.maximum(axe, np.maximum(fil, tet)))
        else:
            r = st(-3.2, -2.6, V); fond = st(-3.4, -4.2, V); ner = (st(1.2, .8, abs(abs(Y) - 7.5)))*(X < 12)*fond; riv = np.maximum(st(1.7, 1.3, np.hypot(X - 9, abs(Y) - 3.2)), 0); H += dess*(-2.0*fond + 1.6*ner - .8*riv*fond); ao = np.where(dess, 1 - .45*fond*np.clip(1 + V/11, .25, 1) - .5*riv*fond, ao); c = c*np.where(dess, 1 - .25*fond, 1)[..., None]; pas = (X > 12)*(abs(Y) > 26); vis = np.maximum(vis, pas*1.)       # dessous nervure ; petit carre d'acier pour l'axe
        acier = np.array((.34, .33, .31))*(1 + .25*gros[..., None]); c = c*(1 - vis[..., None]) + acier*vis[..., None]*(1 - .8*cr[..., None]); ru = ru*(1 - vis) + (.36 + .12*gros)*vis; me = vis*.95*(1 - cr*.8)
        us = np.clip(st(1.2, .2, abs(V + 1.0))*(1 if bas else 0) + st(1.4, .2, abs(np.hypot(np.maximum(abs(X) - 32, 0), Y) - 31))*(not bas), 0, 1)*np.clip(.35 + gros, 0, 1)*.6; c = c + us[..., None]*.035; ru -= us*.12; po = np.clip(.06 + .16*gros + .30*fe, 0, .5); c = c*(1 - po[..., None]*.4) + np.array((.20, .16, .11))*po[..., None]*.20; c = c*(1 - .92*noir[..., None]); ru = np.clip(ru + po*.35, .2, 1)
        gy, gx = np.gradient(H*w/136); q = np.stack((-gx, -gy, np.ones_like(gx)), -1); q /= np.linalg.norm(q, axis=2)[..., None]; s = np.clip(c, 0, 1); O.append((np.where(s <= .0031308, s*12.92, 1.055*np.maximum(s, 1e-9)**(1/2.4) - .055), q*.5 + .5, ru, me, ao))
    for i, q in enumerate(('b.color', 'nm.normal', 'r.data', 'm.data', 'ao.data')): a = np.concatenate((O[1][i], O[0][i]))[::-1]; Image.fromarray(np.clip(np.rint(a*255), 0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(out + '/%s_%s.png' % (MAT, q))      # v = 0 en bas : volet
    t = lambda q: '/vehicles/vivace/%s_%s.png' % (MAT, q); return {'metallicFactor': 1, 'roughnessFactor': 1, 'pixelSpecular': True, 'baseColorMap': t('b.color'), 'normalMap': t('nm.normal'), 'roughnessMap': t('r.data'), 'metallicMap': t('m.data'), 'ambientOcclusionMap': t('ao.data')}
ACTIONS = {'fileversion': 2, 'actions': {'cherrier_r2_hood_latch_' + s: {'order': 24.0 + i, 'onDown': "controller.getControllerSafe('hoodLatchCoupler%s').toggleGroup()" % s, 'title': '%s hood latch' % t, 'desc': 'Opens or closes the %s hood latch. The hood opens once both are released' % t.lower()} for i, (s, t) in enumerate((('L', 'Left'), ('R', 'Right')))}}
def capot(d, h):
    """transforme un capot : deux attaches au lieu du loquet et du crochet du jeu. Meme nombre de points (h7, h8 -> h7l, h7r)."""
    if 'hoodLatchCouplerL' in d:                                                          # deja transforme : on remet seulement la place et l'ouverture du volet a jour
        for r in d['props'][1:]: r[6] = {'x': -LEVE, 'y': 0, 'z': 0}; r[-1]['baseTranslationGlobal'] = dict(zip('xyz', [round(float(v), 4) for v in h*[1 if r[1][-1] == 'L' else -1, 1, 1]]))
        return d
    for k in ('hoodLatchCoupler', 'hoodCatchCoupler', 'triggers2', 'actionsEnabled', 'triggerEventLinks2', 'triggers', 'triggerEventLinks'): d.pop(k, None)
    d['controller'] = [['fileName']] + [['advancedCouplerControl', {'name': 'hoodLatchCoupler' + s}] for s in 'RL']; ev = 'event:>Vehicle>Latches>Hood>'
    for s, a in (('R', 'L'), ('L', 'R')):
        c = s.lower(); d['hoodLatchCoupler' + s] = {'groupType': 'manualClose', 'couplerNodes': [['cid1', 'cid2', 'autoCouplingStrength', 'autoCouplingRadius', 'autoCouplingLockRadius', 'autoCouplingSpeed', 'couplingStartRadius', 'breakGroup'], ['f15' + c, 'h7' + c, 30000, .01, .005, .2, .1, 'hood_latch', {'forceCid1': 'f13' + 2*c, 'forceCid2': 'h4' + c}]],
            'attachSoundVolume': 1, 'detachSoundVolume': 1, 'soundNode:': ['f15' + c], 'attachSoundEvent': ev + 'modern_02_close', 'detachSoundEvent': ev + '90s_01_open_lever', 'breakSoundEvent': '', 'openForceMagnitude': FORCE[0], 'openForceDuration': FORCE[1], 'closeForceMagnitude': FORCE[2], 'closeForceDuration': FORCE[3], 'openForceConditions': [['advancedCouplerControlName', 'requiredStates'], ['hoodLatchCoupler' + a, ['detached', 'broken']]]}
    pos = {r[0]: np.array(r[1:4], float) for r in d['nodes'][1:] if isinstance(r, list)}; z = {'x': 0, 'y': 0, 'z': 0}; T, Pp = [], []; T_ = .11, .15, .08
    for s, c, sg in (('R', 'r', -1), ('L', 'l', 1)):
        a, b, e = (pos[q + c] for q in ('h3', 'h3' + c, 'h4')); x = (b - a)/np.linalg.norm(b - a); y = e - a; y = y - (y @ x)*x; y /= np.linalg.norm(y); w = np.cross(y, x); q = np.array((sg*.440, -1.862, .838)) - a; k = [round(float(q @ v - t/2), 3) for v, t in zip((x, y, w), T_)]             # la zone part d'un coin, comme celles du jeu
        T.append(['latch' + s, 'h3' + c, 'h3' + 2*c, 'h4' + c, 'box', dict(zip('xyz', T_)), z, z, z, dict(zip('xyz', k)), {'color': [1, .5, 0, 1]}])
        Pp.append(['hoodLatchCoupler%s_notAttached' % s, PRE + 'hood_latch_lever_' + s, 'h3' + c, 'h3' + 2*c, 'h4' + c, z, {'x': -LEVE, 'y': 0, 'z': 0}, z, 0, 1, 0, 1, {'baseTranslationGlobal': dict(zip('xyz', [round(float(v), 4) for v in h*[sg, 1, 1]])), 'baseRotationGlobal': z}])
    d['triggers2'] = [['id', 'idRef:', 'idX:', 'idY:', 'type', 'size', 'baseRotation', 'rotation', 'translation', 'baseTranslation']] + T; d['actionsEnabled'] = [['id']] + [['cherrier_r2_hood_latch_' + s] for s in 'RL']; d['triggerEventLinks2'] = [['triggerId:triggers2', 'triggerInput', 'inputAction']] + [['latch' + s, 'action0', 'cherrier_r2_hood_latch_' + s] for s in 'RL']
    d['props'] = [['func', 'mesh', 'idRef:', 'idX:', 'idY:', 'baseRotation', 'rotation', 'translation', 'min', 'max', 'offset', 'multiplier']] + Pp
    d['flexbodies'] = [r for r in d['flexbodies'] if not (isinstance(r, list) and r[0] in (PRE + 'hood_latches', PRE + 'hood_latch_plates'))] + [[PRE + 'hood_latch_plates', ['vivace_hood']]]
    N = [];
    for r in d['nodes']: N += [r] if not (isinstance(r, list) and r[0] in ('h7', 'h8')) else [['h7r', -.475, -1.96, .74], ['h7l', .475, -1.96, .74]] if r[0] == 'h7' else []
    d['nodes'] = N; B = []; fait = set()
    for r in d['beams']:
        if not (isinstance(r, list) and 'h8' in r[:2] or isinstance(r, list) and 'h7' in r[:2]): B.append(r); continue
        if 'h8' in r[:2]: continue
        o = r[1] if r[0] == 'h7' else r[0]
        if o.startswith('f13'): B.append(['h7' + o[-1], o, *r[2:]])                                                        # poussoirs : un par cote
        elif 'a' not in fait: fait.add('a'); B += [['h7' + c, q] for c in 'rl' for q in ('h4' + c, 'h4' + 2*c, 'h4', 'h3' + c, 'h3' + 2*c, 'h6')]
    d['beams'] = B; return d
FORCE = (50, .5, 100, 1.5)
if __name__ == '__main__':
    M, h = maillages(); print('charniere', h.round(4), {k: len(v[MAT][0]) for k, v in M.items()}); os.makedirs(R + '/3D/textures_rampe', exist_ok=True); planche(R + '/3D/textures_rampe')
