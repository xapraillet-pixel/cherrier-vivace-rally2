# Arceau Rally2. Repere voiture : x+ = gauche, y- = avant, z = haut (m). D'apres skoda_arceau_porte, skoda_sieges, skoda_coffre_roue_secours.   python Outils/arceau_modele.py
# Diametres : annexe J article 253 de la FIA, arceau principal 45 x 2,5 mm mini, autres tubes 38 x 2,5 ou 40 x 2 mm mini.
import os, sys, json, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); from dash_outils import *
D3 = os.path.join(I_, '..', '3D'); TMP = 'D:/rallye2_tmp_arceau/'
MAT = {'peinture': ((.36, .37, .39), .35, .34, None), 'mousse': ((.012, .012, .013), 0, .82, 'grain'), 'carbone': ((.030, .031, .034), 0, .28, 'carbone'), 'noir': ((.014, .014, .015), 0, .42, None)}
RP, RS = .0225, .020                                                                      # rayons : arceau principal, autres tubes
M = lambda P: [(-x, y, z) for x, y, z in P]
# ---------------------------------------------------------------- axes (cote gauche, x > 0). Les montants avant gardent les passages de la planche de bord.
# Chaque bout de tube finit SUR l'axe du tube qu'il rejoint, sinon son bout coupe depasse (vu par le pilote d'essai le 27/12/2026). Controle : python Outils/arceau_bouts.py
AX = {
 'principal': [(.626, .4545, .284), (.629, .456, .45), (.636, .461, .80), (.638, .464, .95), (.605, .466, 1.10), (.565, .468, 1.20), (.530, .470, 1.288), (.500, .470, 1.338), (.445, .470, 1.364), (.30, .471, 1.3685), (0, .471, 1.3705)],
 'montant': [(.6285, -.750, .345), (.632, -.781, .50), (.638, -.813, .70), (.6420, -.8325, .845), (.6425, -.8390, .915), (.640, -.826, .975), (.635, -.777, 1.024), (.613, -.611, 1.097), (.582, -.389, 1.195), (.561, -.262, 1.249), (.547, -.190, 1.274), (.529, -.090, 1.296), (.514, 0, 1.305), (.492, .200, 1.323), (.472, .470, 1.3555)],
 'jambe': [(.631, -.700, .315), (.5594, -.2532, 1.2524)],
 'porte_h': [(.6405, -.822, .748), (.654, -.500, .696), (.660, -.340, .674), (.663, -.215, .663), (.662, -.130, .669), (.660, 0, .706), (.650, .200, .779), (.6389, .4624, .8711)],
 'porte_b': [(.631, -.770, .432), (.646, -.500, .496), (.657, -.310, .543), (.662, -.215, .560), (.661, -.130, .556), (.655, 0, .521), (.643, .200, .449), (.6273, .4551, .3553)],
 'arriere': [(.4937, .470, 1.3432), (.4655, .900, 1.056), (.468, 1.290, .779), (.468, 1.335, .738), (.468, 1.350, .690), (.468, 1.351, .592)],
 'v_arriere': [(.0081, .471, 1.3705), (.4641, 1.0481, .9525)],
 'lateral': [(.6334, .4589, .6661), (.4673, 1.2415, .8158)],
 'toit': [(.5234, -.0585, 1.300), (.0081, .471, 1.3705)],
 'jambe_harnais': [(.440, 1.140, .874), (.425, 1.152, .592)]}
TR = {'planche': [(-.642, -.8385, .927), (.642, -.8385, .927)], 'pare_brise': [(-.560, -.256, 1.252), (-.500, -.258, 1.289), (-.40, -.260, 1.299), (0, -.264, 1.309), (.40, -.260, 1.299), (.500, -.258, 1.289), (.560, -.256, 1.252)],
 'croix_a': [(-.622, .456, .372), (.523, .470, 1.300)], 'croix_b': [(.622, .456, .372), (-.523, .470, 1.300)]}
RAYON = {'principal': RP}
def axe(P): return courbe(P, .008) if len(P) > 2 else np.linspace(P[0], P[1], max(3, int(np.linalg.norm(np.subtract(*P))/.008)))
def tubes():                                                                              # tous les tubes : nom, axe fin, rayon
    o = []
    for n, P in AX.items():
        if n == 'principal': o.append((n, axe(P + M(P[:-1])[::-1]), RP))
        else: o += [(n + '_G', axe(P), RAYON.get(n, RS)), (n + '_D', axe(M(P)), RAYON.get(n, RS))]
    return o + [(n, axe(P), RS if 'croix' not in n else RS) for n, P in TR.items()]
# ---------------------------------------------------------------- tubes : anneaux seulement aux coudes et aux jonctions, comme l'arceau du jeu. Chaque anneau suit un point de caisse different : un anneau au milieu
# d'un tube droit le fait zigzaguer au choc (mesure le 27/12/2026, Outils/arceau_choc.py). Une gaine ou une mousse garde les anneaux du tube qu'elle habille.
GAINES = [('porte_h', 1, -.735, -.266), ('montant', 1, .14, .36), ('toit', 1, .0, .385), ('principal', 0, .10, .43)]      # 1 a 3 : mousses au-dessus des tetes (demande du pilote d'essai), places relevees sur la photo Skoda (References/skoda_sieges.jpg)
#                         # tube, axe, debut, fin
TOLE = (-.27, -.075, .13)                                                                # bords et milieu de la tole de porte
def _axe(n, s): return tubes()[0][1] if n == 'principal' else axe(TR[n]) if n in TR else axe(AX[n] if s > 0 else M(AX[n]))
def _coupe(n, a, b, s=1, k=1): C = _axe(n, s); v = C[:, k]*(s if k == 0 else 1); return C[(v > a) & (v < b) & ((C[:, 2] > 1.2) | (k == 1))]
_PT = []
def reperes():                                                                            # tous les points ou quelque chose se raccorde
    if not _PT:
        for n, C, r in tubes(): _PT.extend([C[0], C[-1]])
        for n, k, a, b in GAINES:
            for s in (1, -1): C = _coupe(n, a, b, s, k); _PT.extend([C[0], C[-1]])
        for s in (1, -1):
            for n in ('porte_h', 'porte_b'): C = axe(AX[n]); _PT.extend([C[np.abs(C[:, 1] - y).argmin()]*A(s, 1, 1) for y in TOLE])
        c = [.5*(np.array(TR['croix_a'][0]) + TR['croix_a'][1]), .5*(np.array(TR['croix_b'][0]) + TR['croix_b'][1])]; _PT.append((c[0] + c[1])/2)
    return np.array(_PT)
def anneaux_utiles(C, tol, proche=.045):
    K = set(simplifie(C, tol)); J = set()
    for p in reperes():
        d = np.linalg.norm(C - p, axis=1); i = int(d.argmin())
        if d[i] < proche: J.add(i)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = sorted(K)
    for i in sorted(J):
        if min(abs(L[i] - L[a]) for a in k) > .030: k = sorted(k + [i])                     # deja un anneau a moins de 3 cm : il suffit
    c = ancrage(C)
    if c is not None:                                                                     # chaque anneau glisse vers l'endroit le plus proche ou ses points s'accrochent ensemble (arceau_ancrage.py)
        n = [0]
        for a in k[1:-1]:
            q = np.flatnonzero((np.abs(L - L[a]) < .055) & (L > L[n[-1]] + .012) & (L < L[-1] - .012))
            if len(q): e = np.linalg.norm(C[q] - C[a], axis=1); m = q[(np.minimum(c[q], 60) + e*60).argmin()]; n.append(int(m))
        k = sorted(set(n + [len(C) - 1]))
        for a, b in list(zip(k[:-1], k[1:])):                                             # le coude reste dans la tolerance : sinon un anneau de plus, en zone saine si possible
            while b - a > 1:
                d = C[b] - C[a]; Q_ = C[a:b+1] - C[a]; e = np.linalg.norm(Q_ - np.outer(np.clip(Q_ @ d/(d @ d), 0, 1), d), axis=1)
                if e.max() <= tol*1.8: break
                i = np.arange(a, b + 1); w = np.flatnonzero(e > .55*e.max()); m = i[w[(np.minimum(c[i[w]], 60) - 6*e[w]/e.max()).argmin()]]; k = sorted(set(k + [int(m)])); a = int(m) if m > a else b
    return k
_AN = {}
def ancrage(C):
    if not _AN:
        f = os.path.join(D3, 'arceau_ancrage.npz'); _AN['x'] = None
        if os.path.exists(f):
            Z = np.load(f)
            for n, A_, r in tubes(): _AN[n] = (A_, Z[n[:-2] if n[-2:] in ('_G', '_D') else n])
    for n, v in _AN.items():
        if v is not None and len(v[0]) == len(C) and np.abs(v[0][[0, -1]] - C[[0, -1]]).max() < 1e-6: return v[1] if len(v[1]) == len(C) else None
def tube(p, P, r, n=12, pas=None, tol=.0018, dens=None, soud=(1, 1), mat='peinture', C=None, base=None):
    C = axe(P) if C is None else C; q = p._p(dens); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    if base is not None: K = sorted({0, len(C) - 1} | {int(d.argmin()) for d in (np.linalg.norm(C - x, axis=1) for x in base) if d.min() < .002})
    else: K = anneaux_utiles(C, tol)
    G, _ = anneaux(C, np.full(len(C), r), 40); q.dnappe(mat, G, bouts=True); g, _ = anneaux(C, np.full(len(C), r/np.cos(np.pi/n)**.5), n); q.bande(mat, g[K], True, 0); q.axe, q.ray = C, np.full(len(C), r); q.long = L[-1]; q.ann = C[K]
    return q
def gaine(i, s, tol):                                                                     # gaine ou mousse : va d'un anneau du tube a un autre, avec les memes anneaux, donc elle ne se decolle jamais
    n, k, a, b = GAINES[i]; C = _axe(n, s); K = np.array(anneaux_utiles(C, tol)); y = C[K, k]*(s if k == 0 else 1) + (C[K, 2] < 1.2)*9*(k == 0); i, j = sorted(K[1 + np.abs(y[1:-1] - v).argmin()] for v in (a, b)); return C[i:j+1], C[K]
def cordon(q, o, d, r, w=.0035):                                                          # cordon de soudure : petites vagues, seulement dans la version detaillee
    u, v, d = repere(d); a = np.linspace(0, 2*np.pi, 181)[:-1]; h = .0012 + .0005*np.abs(np.sin(a*r/.0032)); G = []
    for z, k in ((-w, 0), (-w*.6, .75), (0, 1), (w*.6, .75), (w, 0)): G.append(np.asarray(o, float) + d*z + (r - .0004 + h*k)[:, None]*(np.outer(np.cos(a), u) + np.outer(np.sin(a), v)))
    q.dnappe('peinture', G)
def bout(q, i, recul):                                                                    # cordon la ou le tube arrive sur l'autre
    C = q.axe if i == 0 else q.axe[::-1]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; j = int(np.abs(L - recul).argmin()); cordon(q, C[j], C[j+1] - C[j], q.ray[0])
def paire(nom, n, **k): return [(n, AX[n]), (n, M(AX[n]))]
def arceau_principal():
    p = Piece('arceau_principal', 1.); tube(p, None, RP, 12, tol=.0028, C=tubes()[0][1])
    for n in ('croix_a', 'croix_b'): q = tube(p, TR[n], RS, 12); bout(q, 0, .030); bout(q, 1, .030)
    return p
def montants():
    p = Piece('montants', 1.)
    for P in (AX['montant'], M(AX['montant'])): q = tube(p, P, RS, 12, tol=.0025); bout(q, 1, .042)
    for P in (AX['jambe'], M(AX['jambe'])): q = tube(p, P, RS, 12); bout(q, 1, .066)
    return p
def traverses():
    p = Piece('traverses', .9); q = tube(p, TR['planche'], RS, 10, dens=.5); q = tube(p, TR['pare_brise'], RS, 12, tol=.0020); bout(q, 0, .022); bout(q, 1, .022); return p
def toit():
    p = Piece('toit', 1.)
    for P in (AX['toit'], M(AX['toit'])): q = tube(p, P, RS, 12); bout(q, 0, .058); bout(q, 1, .047)
    return p
def portes():
    p = Piece('portes', 1.15)
    for s in (0, 1):
        for n in ('porte_h', 'porte_b'): q = tube(p, M(AX[n]) if s else AX[n], RS, 12, tol=.0034); bout(q, 0, .022); bout(q, 1, .024)
    for s in (1, -1): _tole(p, s); _gaine_carbone(p, s)
    return p
def _tole(p, s):                                                                          # tole soudee entre les deux tubes de porte, des deux cotes, bouts en arc
    H, B = [(lambda C: C[anneaux_utiles(C, .0034)])(axe(AX[n])) for n in ('porte_h', 'porte_b')]; t = np.linspace(*TOLE[::2], 47); h = np.stack([np.interp(t, H[:, 1], H[:, i]) for i in (0, 2)], 1); b = np.stack([np.interp(t, B[:, 1], B[:, i]) for i in (0, 2)], 1)
    _bord = {}
    for f in (1, -1):                                                                     # face porte, face baquet
        G = []
        for i, y in enumerate(t):
            e = []
            for k in np.linspace(0, 1, 13):
                arc = 4*k*(1 - k); c = (.5 - i/46)*2; yy = y + (np.sign(c)*max(0, abs(c) - .55)/.45)**1*arc*.036; a = np.array([np.interp(yy, H[:, 1], H[:, 0]), np.interp(yy, H[:, 1], H[:, 2]) - RS*.55]); d = np.array([np.interp(yy, B[:, 1], B[:, 0]), np.interp(yy, B[:, 1], B[:, 2]) + RS*.55]); w = a*(1 - k) + d*k; e.append((s*(w[0] + f*.0153), yy, w[1]))
            G.append(e)
        _bord[f] = G; q = p.nappe('peinture', np.array(G), [0, 23, 46], [0, 1, 3, 6, 9, 11, 12], False, dens=1.1, vers=(s*f, 0, 0))
        for j in (0, 12): _filet(q, np.array(G)[:, j], X*s*f)
    # chants avant et arriere
    for i, m in ((0, 'mousse'), (46, 'peinture')):                                        # l'avant recoit une mousse bombee, comme sur la Skoda ; l'arriere est ferme par la tole
        E = []
        for k in range(13):
            a, b = [np.array(_bord[f][i][k]) for f in (1, -1)]; v = A(0, -1 if i == 0 else 1, 0)*(.016 if i == 0 else 0)*np.sqrt(max(0, 1 - ((k - 6)/6.2)**2)); E.append([a*(1 - w) + b*w + v*np.sin(np.pi*w)**.5 for w in (0, .15, .35, .5, .65, .85, 1)])
        p.nappe(m, np.array(E), [0, 1, 3, 6, 9, 11, 12], [0, 2, 4, 6] if i == 0 else [0, 6], False, dens=.8, vers=(0, -1 if i == 0 else 1, 0))
def _filet(q, P, n, w=.0045):                                                              # cordon le long d'un bord
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(L[-1]/.0011); P = np.stack([np.interp(np.linspace(0, L[-1], m), L, P[:, k]) for k in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; c = np.cross(T, n); h = .0014 + .0006*np.abs(np.sin(np.arange(m)*.0011/.0032*np.pi/2))
    G = np.array([P + c*w*k + np.outer(h*z, n) for k, z in ((-1, -.5), (-.6, .8), (0, 1.1), (.6, .8), (1, -.5))]); v = np.cross(G[1:, :-1] - G[:-1, :-1], G[:-1, 1:] - G[:-1, :-1]).sum((0, 1))
    if (v @ n) > 0: G = G[::-1]                                                           # une seule peau, tournee vers l'exterieur
    q.dnappe('peinture', G, ferme=False)
def _gaine_carbone(p, s):                                                                 # demi-coque carbone sur le tube haut, entre le montant et la tole
    C, K = gaine(0, s, .0034); q = tube(p, None, RS + .0016, 12, C=C, mat='carbone', base=K)
    for i in (0, -1): d = unit(C[1] - C[0]); q.dtour('carbone', C[i], d, [(-.0008, RS - .001), (-.0008, RS + .0016), (.0008, RS + .0016), (.0008, RS - .001)], 40, 0)
def arriere():
    p = Piece('arriere', .9)
    for s in (0, 1):
        f = (lambda P: M(P)) if s else (lambda P: P); q = tube(p, f(AX['arriere']), RS, 12, tol=.0032); bout(q, 0, .024)
        q = tube(p, f(AX['v_arriere']), RS, 12); bout(q, 0, .052); bout(q, 1, .054); q = tube(p, f(AX['lateral']), RS, 10); bout(q, 0, .038); bout(q, 1, .034)
        q = tube(p, f(AX['jambe_harnais']), RS*.95, 10); bout(q, 0, .022)
    return p
# ---------------------------------------------------------------- goussets
def _gousset(p, o, a, b, l=.085, e=.030, creux=.40):                                     # tole pliee dans l'angle de deux tubes : o = croisement, a et b = directions
    a, b = unit(a), unit(b); z = unit(np.cross(a, b)); y = np.cross(z, a); b2 = (b @ a, b @ y); t = np.linspace(0, 1, 5); P0, P1 = np.array((l, 0.)), np.array(b2)*l; m = (P0 + P1)/2*(1 - creux); arc = [(1 - k)**2*P0 + 2*k*(1 - k)*m + k*k*P1 for k in t]
    d = .012; P = [np.array((d, 0.))] + arc + [np.array(b2)*d]; q = p.prisme('peinture', np.asarray(o, float) - z*e/2, a, y, P, e, .0025, moins='', lisse=.9, dens=1.); return q
# longueurs l : choisies pour que chaque gousset s'accroche a un seul groupe de points de caisse (balayage du 27/12/2026) ; 2 cm de trop et il se dechire de 12 cm au choc
def goussets():
    p = Piece('goussets', 1.1)
    # croix principale : losange perce des deux cotes, comme sur la Skoda
    c = A(0, .463, .876); H = [(.125, 0), (.030, .036), (0, .098), (-.030, .036), (-.125, 0), (-.030, -.036), (0, -.098), (.030, -.036)]; dg = unit(A(1.145, 0, .928)); H = []
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)): v = np.array((sx*dg[0], sz*dg[2])); H.append((v, np.array((-v[1], v[0])) if sx*sz > 0 else np.array((v[1], -v[0]))))
    P = []
    for k, (v, w) in enumerate(H): P += [v*.110 - w*.017*(1 if k % 2 == 0 else -1), v*.110 + w*.017*(1 if k % 2 == 0 else -1)]; u = H[(k + 1) % 4][0]; P.append((v + u)/2*.052)
    P = np.array(P)
    for f in (1, -1):
        q = p.prisme('peinture', c + Y*f*.0165, X if f < 0 else -X, Z, P if f < 0 else P*[1, 1], .0045, .0012, moins='b', lisse=.2, dens=1.4); [q.dtour('noir', c + Y*f*.0212 + X*a, Y*f, [(-.001, .013), (.0004, .013), (.0004, 0)], 28, 0) for a in (-.038, .038)]
    for s in (1, -1):
        S = A(s, 1, 1); g = lambda o, a, b, **k: _gousset(p, A(*o)*S, A(*a)*S, A(*b)*S, **k)
        g((.497, .470, 1.345), (-1, 0, .08), (.45, 0, -.89), l=.095)                      # arceau principal, angle haut
        g((.472, .455, 1.350), (.115, -1, -.075), (-1, .0, .02), l=.070)                 # rail de toit sur l'arceau
        g((.559, -.262, 1.251), (.13, -.88, -.40), (.14, -.40, -.86), l=.105)            # montant et jambe
        g((.553, -.258, 1.264), (-1, 0, .30), (-.10, .92, .30), l=.080)                  # traverse de pare-brise
        g((.6375, .463, .868), (.02, -.93, -.37), (0, .02, -1), l=.075); g((.627, .456, .366), (.04, -.93, .37), (0, .02, 1), l=.065)       # croix de porte sur l'arceau
        g((.6405, -.826, .748), (.04, .99, -.15), (-.03, .16, -1), l=.065); g((.631, -.772, .430), (.05, .97, .23), (.02, -.16, .98), l=.085)  # croix de porte sur le montant
        g((.468, 1.338, .716), (0, -.82, .58), (0, 0, -1), l=.080)                     # tete d'amortisseur
    return p
# ---------------------------------------------------------------- pieds : platine soudee, contre-platine et boulons dans le relief
def pieds():
    p = Piece('pieds', .9)
    for s in (1, -1):
        for (x, y, z), n, t in (((.626, .4545, .2755), (0, 0, 1), (.110, .125)), ((.468, 1.351, .5880), (0, 0, 1), (.105, .120)), ((.425, 1.152, .5880), (0, 0, 1), (.080, .075))):
            u, v = X, Y; q = p.boite('peinture', A(s*x, y, z + .002), (*t, .005), .0012, u, v, 0, 'b', .010, 1); [q.ecrou(A(s*x + a*(t[0]/2 - .014), y + b*(t[1]/2 - .014), z + .0045), Z, .0052, 'noir') for a in (1, -1) for b in (1, -1)]; cordon(q, A(s*x, y, z + .0055), Z, .0232 if y < 1 else .0205)
        n = unit(A(0, .66, .75)); u = X; v = np.cross(n, u); o = A(s*.629, -.728, .3375); q = p.boite('peinture', o - n*.004, (.095, .140, .006), .0012, u, v, 0, 'b', .010, 1); [q.ecrou(o - n*.001 + u*a*.034 + v*b*.056, n, .0052, 'noir') for a in (1, -1) for b in (1, -1)]
    return p
# ---------------------------------------------------------------- mousses de tete : gaines noires serrees par des colliers
RM = .034                                                                                # 14 mm de mousse sur un tube de 40 (epaisseur supposee, lue sur la photo)
def mousses():
    p = Piece('mousses', .8)
    def g(i, s, r, tol):
        C, K = gaine(i, s, tol); q = tube(p, None, r, 16, C=C, mat='mousse', base=K); L = q.long; [q.bague('noir', f, .008, 1.0, .0012) for f in (.06, .35, .65, .94)]
        d0, d1 = unit(C[0] - C[1]), unit(C[-1] - C[-2])
        for o, d in ((C[0], d0), (C[-1], d1)): p.L[-1].dtour('mousse', o, d, [(0, r), (.0004, r), (.0004, RS)], 40, 0)
        q.garde = True; g_, _ = anneaux(C, np.full(len(C), r/np.cos(np.pi/16)**.5), 16)                             # bouts fermes, et aucune face retiree a la cuisson
        for e, c, d in ((g_[0], C[0], d0), (g_[-1], C[-1], d1)):
            G = [c + (e - c)*RS*.95/r, e]; n = np.cross(G[1][0] - G[0][0], G[0][1] - G[0][0]); b = p._p(None); b.garde = True; b.bande('mousse', G if n @ d < 0 else G[::-1], True, 1)
    for s in (1, -1):
        for i, tol in ((1, .0025), (2, .0018), (3, .0028)): g(i, s, RM, tol)
    return p
PIECES = (arceau_principal, montants, traverses, toit, portes, arriere, goussets, pieds, mousses)
def tout(): return [f().finir() for f in PIECES]
if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True); B = json.load(open(os.path.join(D3, 'arceau_budget.json'), encoding='utf8')); tot = 0; L = tout()
    for p in L: n = sum(len(q.t[0]) for q in p.L); tot += n; b = B[p.nom]; print('%-18s %5d / %5d  %s   detaille %d' % (p.nom, n, b, 'ok' if n <= b else 'DEPASSE', sum(len(F) for q in p.L for _, _, F in q.H)))
    lg = {n: np.linalg.norm(np.diff(C, axis=0), axis=1).sum() for n, C, r in tubes()}; kg = sum(l*7.85*np.pi*(45*2.5 - 6.25 if n == 'principal' else 40*2 - 4)/1000 for n, l in lg.items())
    print('total', tot, '/', sum(v for k, v in B.items() if k != '_'), '  tube %.1f m (Skoda 35,8)  acier %.0f kg' % (sum(lg.values()), kg))
    np.savez_compressed(TMP + 'leger.npz', **{'%s|p' % p.nom: np.concatenate([q.t[0] for q in p.L]).reshape(-1, 3) for p in L})
