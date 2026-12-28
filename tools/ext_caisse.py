# Carrosserie large Rally2 : surfaces officielles de la Vivace (droits BeamNG, a signaler), recalees et elargies par UN SEUL champ progressif commun a tous les panneaux.
#   python Outils/ext_caisse.py [largeur=1.955]   -> 3D/ext_caisse.npz (relu par ext_image.py sil=...)
import sys, os, json, pickle, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); DAE = 'D:/rallye2_ext/vivace_dae.pkl'
LARG = float(next((a[8:] for a in sys.argv if a.startswith('largeur=')), 1.955)); LX = LARG/2
MOY = {'F': (-1.342, .32), 'R': (1.338, .32)}
st = lambda a, b, x: (lambda t: t*t*t*(t*(6*t - 15) + 10))(np.clip((x - a)/(b - a), 0, 1))
def polaire(P, w): y, z = P[:, 1] - MOY[w][0], P[:, 2] - MOY[w][1]; return np.hypot(y, z), np.degrees(np.arctan2(z, y))
def soude(L):                                                                            # [(mat, p, n, u0, u1)] -> liste de (mat, p, n, u0, u1) copies
    return [(m, p.copy(), n.copy(), u.copy(), v.copy()) for m, p, n, u, v in L]
def applique(L, f, e=2e-4):                                                              # deforme les points et transporte les normales (jacobien numerique)
    out = []
    for m, p, n, u, v in L:
        q = f(p); J = np.stack([(f(p + d) - f(p - d))/(2*e) for d in np.eye(3)*e], -1); nn = np.einsum('nij,nj->ni', np.linalg.inv(J).transpose(0, 2, 1), n); out.append((m, q, nn/np.linalg.norm(nn, axis=1)[:, None], u, v))
    return out
def aretes(L):
    p = np.concatenate([q[1] for q in L]); k = np.round(p*2e4).astype(int); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel().reshape(-1, 3); E = np.sort(np.concatenate([inv[:, [0, 1]], inv[:, [1, 2]], inv[:, [2, 0]]]), 1); e, c = np.unique(E, axis=0, return_counts=True); return u/2e4, e[c == 1]
class Rbf:                                                                               # champ de deplacement lisse passant par des points connus
    def __init__(s, C, D, li=1e-6): s.C = C; K = s.k(C, C) + li*np.eye(len(C)); P = np.column_stack((np.ones(len(C)), C)); A = np.block([[K, P], [P.T, np.zeros((4, 4))]]); s.W = np.linalg.solve(A, np.vstack((D, np.zeros((4, D.shape[1])))))
    def k(s, a, b): return np.linalg.norm(a[:, None] - b[None], axis=2)
    def __call__(s, X): return np.concatenate([np.column_stack((s.k(x, s.C), np.ones(len(x)), x)) @ s.W for x in np.array_split(X, max(1, len(X)//4000))])
# ---------------- champ d'elargissement : angle 0 = vers l'arriere, 90 = en haut, 180 = vers l'avant
R0 = {'R': ([-40, 0, 12, 26, 45, 52, 60, 65, 75, 90, 105, 115, 128, 135, 145, 155, 180, 220], [.381, .381, .392, .410, .446, .450, .447, .433, .414, .403, .403, .414, .424, .422, .415, .406, .403, .403]), 'F': ([-40, 0, 10, 20, 27, 40, 48, 60, 65, 75, 90, 105, 115, 128, 135, 150, 165, 180, 220], [.40, .40, .415, .434, .425, .439, .447, .442, .429, .412, .402, .404, .415, .425, .424, .377, .374, .375, .375])}
RT = ([-40, 0, 20, 45, 90, 135, 160, 180, 220], [.392, .392, .405, .425, .430, .426, .409, .403, .403])         # rayon voulu : pneu .326 monte de 80 mm + 12 mm, et braque a l'avant ; un vrai cercle, sans marche entre panneaux
AMP = {'R': ([-40, 0, 25, 50, 200], [.50, .55, .85, 1, 1]), 'F': ([-40, 130, 155, 180, 220], [1, 1, .85, .55, .50])}
def champ(w, larg=LX):
    def f(p):
        r, a = polaire(p, w); s = np.sign(p[:, 0]); x = np.abs(p[:, 0]); rt = np.interp(a, *RT); r0 = np.interp(a, *R0[w]); up = np.clip(np.sin(np.radians(a)), 0, 1)
        gr = 1 - st(0, .17, r - r0); r2 = r + (rt - r0)*gr*st(.60, .74, x)
        d = r2 - rt; W = .34 - .13*up; A = (1 - st(.035, .035 + W, d))*np.interp(a, *AMP[w])*st(.52, .80, x)
        q = p.copy(); q[:, 0] = s*(x + (larg - .934)*A); c = np.radians(a); q[:, 1] = MOY[w][0] + r2*np.cos(c); q[:, 2] = MOY[w][1] + r2*np.sin(c); return q
    return f
def serie_vers_large(G):                                                                 # pare-chocs de serie recale sur le joint des panneaux larges
    J = np.array([(1.549, .628, .025), (1.595, .631, .0265), (1.633, .633, .026), (1.655, .635, .0255), (1.715, .642, .034), (1.761, .653, .024), (1.793, .671, .018), (1.814, .692, .015), (1.828, .718, .011), (1.856, .780, .0045), (1.878, .832, -.003)])
    xj = [.898, .896, .893, .893, .874, .857, .840, .826, .815, .788, .762]
    C = [(x, y, z) for x, (y, z, _) in zip(xj, J)]; D = [(d, 0, 0) for _, _, d in J]
    for x, y, z, d in ((.853, 1.70, .27, .026), (.885, 1.67, .45, .026), (.80, 1.86, .30, .024), (.82, 1.86, .50, .024), (.72, 1.97, .30, .016), (.72, 1.98, .50, .016), (.50, 2.06, .30, 0), (.50, 2.08, .55, 0), (.55, 2.02, .75, 0), (0, 2.1, .30, 0), (0, 2.12, .6, 0), (0, 2.05, .8, 0), (.65, 1.95, .83, -.002)): C.append((x, y, z)); D.append((d, 0, 0))
    F = Rbf(np.array(C), np.array(D))
    zR, RR = [.20, .30, .40, .50, .55, .63, .70], [.380, .380, .392, .410, .425, .450, .450]; yo = lambda z: 1.338 + np.sqrt(np.maximum(.372**2 - (z - .32)**2, .003)); jy = [1.549, 1.595, 1.633, 1.655, 1.715, 1.761, 1.793, 1.814]; jz = [.628, .631, .633, .635, .642, .653, .671, .692]; jx = xj[:8]
    def glisse(p):                                                                       # l'aile du pare-chocs recule le long du joint jusqu'au bord de roue du panneau large, sans toucher au reste
        o = p.copy(); y, z = p[:, 1], np.clip(p[:, 2], .2, .66); D0 = np.maximum(1.338 + np.sqrt(np.maximum(np.interp(z, zR, RR)**2 - (z - .32)**2, .003)) - yo(z), 0); w = st(.60, .74, np.abs(p[:, 0]))
        o[:, 1] += D0*(1 - st(.008, .26, y - yo(z)))*w; h = st(.35, .60, p[:, 2]); o[:, 2] += (np.interp(o[:, 1], jy, jz) - np.interp(y, jy, jz))*h; o[:, 0] += np.sign(p[:, 0])*(np.interp(o[:, 1], jy, jx) - np.interp(y, jy, jx))*w; return o
    def f(p):
        p = glisse(p); s = np.sign(p[:, 0]); q = p*[1, 1, 1]; q[:, 0] = np.abs(q[:, 0]); d = F(q); o = p.copy(); o[:, 0] = s*(q[:, 0] + d[:, 0]*st(0, .5, q[:, 0])); return o
    return f
def bas_porte(p):                                                                      # bouts du bas de caisse ramenes au bord de roue des panneaux
    o = p.copy()
    for w, (A, V) in (('R', ([150, 160, 180, 200, 220], [.406, .404, .403, .403, .403])), ('F', ([-40, 0, 10, 20, 30], [.40, .40, .415, .434, .434]))):
        r, a = polaire(o, w); a = np.where(a < -90, a + 360, a); r0 = np.interp(a, [150, 160, 180, 195, 220], [.372, .369, .372, .385, .40]) if w == 'R' else np.interp(a, [-40, -15, 0, 10, 25], [.40, .388, .373, .369, .372]); d = np.maximum(np.interp(a, A, V) - r0, 0)*(1 - st(.006, .22, r - r0))*(r < .75); c = np.radians(a); o[:, 1] += d*np.cos(c); o[:, 2] += d*np.sin(c)*.15
    return o
def panneaux(G, larg=LX):
    R, F = champ('R', larg), champ('F', larg); f = serie_vers_large(G); O = {}
    for n in ('vivace_quarterpanels_wide', 'vivace_door_wide_RL', 'vivace_door_wide_RR', 'vivace_sideskirt_wide_a_L', 'vivace_sideskirt_wide_a_R'): O[n] = applique(soude(G[n]), (lambda p: F(R(bas_porte(p)))) if 'skirt' in n else R)
    for n in ('vivace_fender_wide_FL', 'vivace_fender_wide_FR', 'vivace_bumper_wide_F'): O[n] = applique(soude(G[n]), F)
    O['vivace_bumper_a_R'] = applique(applique(soude(G['vivace_bumper_a_R']), f), R); return O
OTE = ["vivace_fender", "vivace_doorflare", "vivace_sideskirt", "vivace_bumper", "vivace_quarterpanels", "vivace_door_RL", "vivace_door_RR", "vivace_mudflap", "vivace_logo_hood", "vivace_spoiler", "vivace_antenna", "vivace_grille", "vivace_taillight_L", "vivace_taillight_R", "vivace_taillights_frame_L", "vivace_taillights_frame_R", "vivace_taillightsglass_L", "vivace_taillightsglass_R"]
def ecrit(O, chemin):
    D = {}; j = 0
    for n, L in O.items():
        for m, p, nn, u, v in L: D['%s%d|%s|p' % (n, j, m)] = p.reshape(-1, 3, 3).astype(np.float32); D['%s%d|%s|n' % (n, j, m)] = nn.reshape(-1, 3, 3).astype(np.float32); j += 1
    D['_ote'] = json.dumps(OTE); np.savez(chemin, **D)
# ---------------- pare-chocs arriere : bas central ouvert (air et boue), echappement, anneau, attaches. Budget 2 900 triangles
YB = ([0, .2, .35, .45, .55, .65, .75], [2.140, 2.130, 2.111, 2.091, 2.065, 2.032, 1.986])      # nez du bas de pare-chocs, releve sur la piece deformee
zcut = lambda x: .386 - .150*st(.52, .70, np.abs(x))
def coupe(L, g):                                                                         # garde g >= 0, coupe les triangles proprement
    out = []; BR = []
    for m, p, n, u, v in L:
        A = np.concatenate((p, n, u, v), 1).reshape(-1, 3, 3 + 3 + 2 + 2); d = g(p).reshape(-1, 3); k = (d >= 0).sum(1); R = [A[k == 3]]
        for t, e in zip(A[(k == 1) | (k == 2)], d[(k == 1) | (k == 2)]):
            i = int(np.argmax(e >= 0)) if (e >= 0).sum() == 1 else int(np.argmin(e >= 0)); t, e = np.roll(t, -i, 0), np.roll(e, -i); c = lambda a, b: t[a] + (t[b] - t[a])*e[a]/(e[a] - e[b]); P, Q = c(0, 1), c(0, 2)
            if e[0] >= 0: R.append(np.array([[t[0], P, Q]])); BR.append((P, Q))
            else: R.append(np.array([[P, t[1], t[2]], [P, t[2], Q]])); BR.append((Q, P))
        A = np.concatenate(R).reshape(-1, 10); nn = A[:, 3:6]/np.linalg.norm(A[:, 3:6], axis=1)[:, None]; out.append((m, A[:, :3], nn, A[:, 6:8], A[:, 8:]))
    return out, BR
class Nappe:                                                                             # petites surfaces avec normales lisses donnees
    def __init__(s): s.P, s.N = [], []
    def quad(s, a, b, c, d, na, nb, nc, nd): s.P += [a, b, c, a, c, d]; s.N += [na, nb, nc, na, nc, nd]
    def bande(s, A, B, nA, nB):                                                          # deux lignes de points
        for i in range(len(A) - 1): s.quad(A[i], A[i+1], B[i+1], B[i], nA[i], nA[i+1], nB[i+1], nB[i])
    def fini(s, m, vers=None):
        P, N = np.array(s.P, float), np.array(s.N, float); N /= np.linalg.norm(N, axis=1)[:, None]; g = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); f = (g*N.reshape(-1, 3, 3).sum(1)).sum(1) < 0; T, M = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3); T[f], M[f] = T[f][:, ::-1], M[f][:, ::-1]; ok = np.linalg.norm(g, axis=1) > 1e-10; T, M = T[ok].reshape(-1, 3), M[ok].reshape(-1, 3); return (m, T, M, T[:, [0, 2]]*1., np.zeros((len(T), 2)))
XE, RE = .4545, .086; OUV = [(-.505, -.045), (.045, .345)]                                # echappement : axe et rayon du passage (36 mm de vide autour du tube)
def zbas(x): x = np.asarray(x, float); z = .238 + .052*st(.53, .63, np.abs(x)); d = RE**2 - (x - XE)**2; return np.where(d > 0, np.maximum(z, .237 + np.sqrt(np.maximum(d, 0))), z)
def yins(x, z): return np.interp(np.abs(x), *YB_L) - .020 - .062*np.clip((.392 - z)/.155, 0, 1.1)**1.7
xl = np.linspace(0, .75, 31); YB_L = (xl, np.interp(xl, *YB)); YB_L = (xl, np.convolve(np.pad(YB_L[1], 3, mode='reflect', reflect_type='odd'), np.ones(7)/7, 'valid'))
def fente(x, a, b, z0=.292, z1=.362, r=.024):                                            # ouverture a coins ronds : bas et haut a l'abscisse x
    t = np.minimum(x - a, b - x); c = r - np.sqrt(np.maximum(r*r - np.maximum(r - t, 0)**2, 0)); return z0 + c, z1 - c
def bas_central():
    X = [-.622, -.59, -.55]; X += [XE + RE*c for c in np.cos(np.radians(np.linspace(180, 0, 9)))] + [.575, .60, .622, 0.]
    for a, b in OUV: X += [a, a + .003, a + .010, a + .024, b - .024, b - .010, b - .003, b] + list(np.linspace(a + .024, b - .024, 5)[1:-1])
    X = np.array(sorted(set(np.round(X, 4)))); X = X[np.r_[True, np.diff(X) > .0015]]; S = Nappe(); W = lambda x, z, d=0.: np.array((x, yins(x, z) + d, z))
    def N(x, z): e = 1e-3; return np.array((-(yins(x + e, z) - yins(x - e, z))/(2*e), 1., -(yins(x, z + e) - yins(x, z - e))/(2*e)))
    haut = lambda x: float(zcut(x)) + .006
    for x0, x1 in zip(X[:-1], X[1:]):
        xm = (x0 + x1)/2; o = next(((a, b) for a, b in OUV if a <= xm <= b), None); f = lambda x: (float(zbas(x)), haut(x))
        def remplit(z0, z1, n):
            for i in range(n): A = [(x, za(x) + (zb(x) - za(x))*k/n) for k in (i, i + 1) for x in (x0, x1) for za, zb in ((z0, z1),)]; a, b, c, d = A; S.quad(W(*a), W(*b), W(*d), W(*c), N(*a), N(*b), N(*d), N(*c))
        def niv(x, k): b, h = f(x); q = np.array((.316, .338)); lo = min(max(q[0], b + .004), h - .008); return (b, lo, max(min(q[1], h - .004), lo + .003), h)[k]
        if o: remplit(lambda x: f(x)[0], lambda x: float(fente(x, *o)[0]), 1); remplit(lambda x: float(fente(x, *o)[1]), lambda x: f(x)[1], 1)
        else: [remplit(lambda x, k=k: niv(x, k), lambda x, k=k: niv(x, k + 1), 1) for k in range(3)]
    def bord(L, dn, prof=.024, b=.003):                                                  # bord epais : arrondi de 3 mm puis retour vers l'interieur ; dn = direction du vide
        A = [W(x, z) for x, z in L]; n0 = [N(x, z)/np.linalg.norm(N(x, z)) for x, z in L]; T = np.gradient(np.array(L), axis=0); D = [np.array((t[1], 0, -t[0]))/max(np.hypot(*t), 1e-9)*dn for t in T]
        B = [p + d*b*.7 - np.array((0, b*.3, 0)) for p, d in zip(A, D)]; C = [p + d*b - np.array((0, b, 0)) for p, d in zip(A, D)]; E = [c - np.array((0, prof, 0)) for c in C]
        S.bande(A, C, n0, D); S.bande(C, E, D, D)
    bord([(x, float(zbas(x))) for x in X], 1)
    for a, b in OUV:
        x = X[(X >= a - 1e-6) & (X <= b + 1e-6)]; lo, hi = fente(x, a, b); q = [(u, v) for u, v in zip(x, lo)] + [(u, v) for u, v in zip(x[::-1], hi[::-1])]; bord(q + [q[0]], -1)
        for z in (.3155, .3385):                                                         # deux lames : elles arretent les pierres, l'air et la boue passent
            xs = x[(x >= a + .001) & (x <= b - .001)][::3]; xs = np.unique(np.r_[a, xs, b]); K = [np.array([W(u, z, -.006) + (0, 0, .0035) for u in xs]), np.array([W(u, z, -.006) - (0, 0, .0035) for u in xs]), np.array([W(u, z, -.026) - (0, 0, .0095) for u in xs]), np.array([W(u, z, -.026) - (0, 0, .0025) for u in xs])]
            for i, n in ((0, (0, 1., 0)), (1, (0, .3, -1.)), (3, (0, -.3, 1.))): S.bande(K[i], K[(i + 1) % 4], [n]*len(xs), [n]*len(xs))
    return S.fini('satin')
def anneau(x=-.575, z=.300):                                                            # anneau de remorquage rouge, tige vers la traverse arriere
    S = Nappe(); y = float(yins(x, z)); R, r = .027, .0062; a = np.linspace(-15, 195, 9); L = [np.array((x + R*np.cos(np.radians(t)), y + .012 + R*np.sin(np.radians(t)), z)) for t in a]; L = [L[0] - (0, .022, 0)] + L + [L[-1] - (0, .022, 0)]; T = np.gradient(np.array(L), axis=0); G = []; M = []
    for p, t in zip(L, T): t = t/np.linalg.norm(t); u = np.cross(t, (0, 0, 1.)); w = np.array((0, 0, 1.)); c = [u*np.cos(k) + w*np.sin(k) for k in np.linspace(0, 2*np.pi, 6)]; G.append([p + r*q for q in c]); M.append(c)
    [S.bande(G[i], G[i+1], M[i], M[i+1]) for i in range(len(G) - 1)]; return S.fini('rouge')
def touche(T, NN, x0, d, c):                                                             # point et normale de la peau touchee depuis x0 dans la direction d
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1*h).sum(1); a = np.where(abs(a) < 1e-12, 1e-12, a); s = x0 - T[:, 0]; u = (s*h).sum(1)/a; q = np.cross(s, e1); v = (q*d).sum(1)/a; t = (e2*q).sum(1)/a; k = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0); i = np.where(k)[0][t[k].argmin()]; n = NN[i, 0]*(1 - u[i] - v[i]) + NN[i, 1]*u[i] + NN[i, 2]*v[i]; return x0 + d*t[i], n/np.linalg.norm(n)
def attaches(L):                                                                         # fixations rapides affleurantes, comme sur la photo Skoda
    T, NN = L[0][1].reshape(-1, 3, 3), L[0][2].reshape(-1, 3, 3); S = Nappe()
    for s in (-1, 1):
        for o, d in (((1.3*s, 1.735, .585), (-s, 0, 0)), ((1.3*s, 1.790, .315), (-s, 0, 0)), ((.70*s, 2.6, .715), (0, -1, 0))):
            p, n = touche(T, NN, np.array(o, float), np.array(d, float), None); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(n, u); C = [u*np.cos(k) + w*np.sin(k) for k in np.linspace(0, 2*np.pi, 9)]
            A, B, D = [[p + c*r + n*h for c in C] for r, h in ((.0115, -.0006), (.0095, .0018), (.0035, .0022))]; S.bande(A, B, [c + n*.5 for c in C], [c*.3 + n for c in C]); S.bande(B, [p + n*.0018]*9, [c*.3 + n for c in C], [n]*9)
    return S.fini('satin')
def pare_chocs_ar(L):
    g = lambda p: np.where((p[:, 1] > 1.75) & (np.abs(p[:, 0]) < .70), p[:, 2] - zcut(p[:, 0]), 1.); L, B = coupe(L, g)
    T = L[0][1].reshape(-1, 3, 3); nn = L[0][2].reshape(-1, 3, 3).mean(1); ce = T.mean(1); cache = ((nn[:, 1] < -.35) & (np.abs(ce[:, 0]) < .76) & (ce[:, 1] > 1.86) & (ce[:, 2] > .39)); print('restent', len(T) - cache.sum(), 'faces interieures jamais vues retirees', cache.sum()); k = np.repeat(~cache, 3); L[0] = (L[0][0], *(q[k] for q in L[0][1:]))
    return L + [bas_central(), anneau(), attaches(L)]
NOM = {'vivace_taillight': 'feu', 'vivace_brakelight_L': 'feu', 'vivace_brakelight_R': 'feu', 'vivace_signal_L': 'feu', 'vivace_signal_R': 'feu', 'vivace_glass': 'feu', 'vivace': 'peinture', 'vivace_lights': 'noir', 'vivace_grille': 'grille'}
if __name__ == '__main__':
    G = pickle.load(open(DAE, 'rb')); O = panneaux(G); O['vivace_bumper_a_R'] = pare_chocs_ar(O['vivace_bumper_a_R']); FEUX = [n + c for n in ('vivace_taillight_wide_', 'vivace_taillights_frame_wide_', 'vivace_taillightsglass_wide_') for c in 'LR']; O.update({n: soude(G[n]) for n in FEUX if 'glass' not in n}); print('pare-chocs arriere', sum(len(q[1])//3 for q in O['vivace_bumper_a_R']), 'triangles', [(q[0], len(q[1])//3) for q in O['vivace_bumper_a_R']]); O = {n: [(NOM.get(q[0], q[0]), *q[1:]) for q in L] for n, L in O.items()}
    P = np.concatenate([q[1] for L in O.values() for q in L]); print('largeur %.0f mm' % (2000*np.abs(P[:, 0]).max())); ecrit(O, os.path.join(I, '..', '3D', 'ext_caisse.npz'))
