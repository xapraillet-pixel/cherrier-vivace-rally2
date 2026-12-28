# Aileron de la Vivace Rally2 : une lame dans la ligne du toit, deux bras centraux par le dessus (principe de la Hyundai i20 N Rally2, References/hyundai), deux plaques de bout.
#   python Outils/ext_aileron.py        -> 3D/ext_aileron.npz (triangles, normales, UV, UV en metres) et compte contre 3D/ext_budget.json
# Lignes relevees sur la voiture : fleche du toit en travers (plat au centre, 16 mm a x = .50, 45 mm a x = .60), bord arriere du becquet (recule de 40 mm a x = .47), pente du toit au bord (-10 degres), sommet du toit 1,440 m.
import os, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(I, '..')
DEMI, INCL, EPP = .586, .16, .004                                                        # demi-envergure, inclinaison des plaques (comme les flancs), epaisseur
Y0, CORDE, Z0, MONTEE = 1.775, .245, 1.405, .060                                         # au centre : bord d'attaque, corde, hauteur, montee du bord de fuite
XB, EPB = .280, .005                                                                     # bras : position, epaisseur
NX, GUR = 20, .009
PX, D = 2048, 1250.                                                                      # planche commune de l'exterieur, pixels par metre
UV_LAME, UV_PLAQUE, UV_BRAS = (20, 20), (20, 780), (460, 780)                            # places dans la planche
arche = lambda x: -.034*(np.abs(x)/.6)**3                                                # courbe du toit
avance = lambda x, s: -(.045 + .015*s)*(np.abs(x)/.6)**2.4                               # courbe du bord du becquet
xp = lambda z: DEMI + INCL*(1.36 - z)                                                    # face interieure de la plaque
# Ecart au toit : couche d'air collee au toit au becquet = .37 L / Re^.2, soit 33 mm a 150 km/h pour L = 2 m (plaque plane ; 50 mm comptes sur la voiture). Bord d'attaque 78 mm plus haut que le bord du becquet et 113 mm derriere : 137 mm d'ecart, .56 corde.
def section():                                                                           # profil inverse : dessus creux, dessous bombe ; tourne du bord de fuite dessus -> attaque -> bord de fuite dessous
    s = np.array([1., .86, .70, .52, .34, .18, .07, .018]); f = lambda s: .30*(1.4845*np.sqrt(s) - .63*s - 1.758*s**2 + 1.4215*s**3 - .5075*s**4)*CORDE*.42 + .0011*s
    c = lambda s: MONTEE*s**1.55; h = np.stack((s, c(s) + f(s)*.55), 1); b = np.stack((s, c(s) - f(s)*1.45), 1); return np.concatenate((h, [[0, 0]], b[::-1]))
class M:
    def __init__(s): s.T = {}
    def tri(s, mat, P, N, U, V): [s.T.setdefault(mat, [[], [], [], []])[i].append(np.asarray(a, float).reshape(-1, 3, k)) for i, (a, k) in enumerate(((P, 3), (N, 3), (U, 2), (V, 2)))]
def grille(m, mat, P, N, U, V, inv=False):
    a, b = P.shape[:2]; i, j = [q.ravel() for q in np.mgrid[:a - 1, :b - 1]]; q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i, j + 1)]; q = q if not inv else [q[k] for k in (0, 2, 1, 3, 5, 4)]
    g = lambda A: np.stack([A[x, y] for x, y in q], 1); m.tri(mat, g(P), g(N), g(U), g(V))
def pos(x, k, S): return np.stack((x, Y0 + S[k, 0]*CORDE + avance(x, S[k, 0]), Z0 + arche(x) + S[k, 1]), -1)
def lame(m, uv0):
    S = section(); X = DEMI*np.sin(np.linspace(-1, 1, NX + 1)*np.pi/2*.80)/np.sin(np.pi/2*.80); L = np.r_[0, np.cumsum(np.hypot(*(np.diff(S, axis=0)*[CORDE, 1]).T))]
    x, k = np.meshgrid(X, np.arange(len(S)), indexing='ij'); P = pos(x, k, S)
    for e in (0, -1): P[e, :, 0] = np.sign(X[e])*(xp(P[e, :, 2]) + .001)                 # le bout epouse la plaque inclinee
    dx = np.gradient(P, axis=0); dk = np.gradient(P, axis=1); N = np.cross(dk, dx); N /= np.linalg.norm(N, axis=2)[..., None]; N *= np.sign(N[NX//2, 2, 2])
    V = np.stack((x + DEMI, L[k]), -1); U = (np.array(uv0) + V*D)/PX; grille(m, 'carbon', P, N, U, V, inv=_sens(P, N)); c = L[-1]
    b = P[:, 0]; t = b + [0, 0, GUR]; b2 = P[:, -1]; e = np.zeros_like(b); e[:, 1] = 1; h = np.zeros_like(b); h[:, 2] = 1; r = [0, .0022, 0]      # becquet au bord de fuite
    for A, B, n, v in ((b2 + r, t + r, e, c), (t + r, t, h, c + .013), (t, b, -e, c + .017)):
        Pg = np.stack((A, B), 1); Ng = np.stack((n, n), 1); Vg = np.stack((np.stack((X + DEMI, np.full(len(X), v)), -1), np.stack((X + DEMI, np.full(len(X), v + np.linalg.norm(B[0] - A[0]))), -1)), 1); grille(m, 'carbon', Pg, Ng, (np.array(uv0) + Vg*D)/PX, Vg, inv=_sens(Pg, Ng))
def _sens(P, N): i = len(P)//2; n = np.cross(P[i + 1, 0] - P[i, 0], P[i + 1, 1] - P[i, 0]); return bool(n @ N[i, 0] < 0)
def oreille(Q):
    import itertools; A = lambda a, b, c: (b[0] - a[0])*(c[1] - a[1]) - (b[1] - a[1])*(c[0] - a[0]); i = list(range(len(Q))); T = []; assert sum(Q[k - 1][0]*Q[k][1] - Q[k][0]*Q[k - 1][1] for k in i) > 0
    while len(i) > 3:
        best = None
        for k in range(len(i)):
            a, b, c = i[k - 1], i[k], i[(k + 1) % len(i)]
            if A(Q[a], Q[b], Q[c]) <= 1e-12 or any(A(Q[a], Q[b], Q[p]) >= -1e-12 and A(Q[b], Q[c], Q[p]) >= -1e-12 and A(Q[c], Q[a], Q[p]) >= -1e-12 for p in i if p not in (a, b, c)): continue
            d = np.hypot(*(np.array(Q[a]) - Q[c]))
            if best is None or d < best[0]: best = (d, k, (a, b, c))
        T.append(best[2]); i.pop(best[1])
    return T + [tuple(i)]
def coins(Q, r, n=3):                                                                    # arrondit les coins d'un contour ; r par coin
    o = []
    for k, q in enumerate(np.asarray(Q, float)):
        a, b = np.array(Q[k - 1]) - q, np.array(Q[(k + 1) % len(Q)]) - q
        if r[k] <= 0: o.append(q); continue
        p0, p2 = q + a/np.linalg.norm(a)*r[k], q + b/np.linalg.norm(b)*r[k]; o += [(1 - t)**2*p0 + 2*t*(1 - t)*q + t*t*p2 for t in np.linspace(0, 1, n)]
    return np.array(o)
def courbe(Q, n):                                                                        # courbe lisse par des points (Catmull-Rom)
    Q = np.asarray(Q, float); E = np.concatenate((2*Q[:1] - Q[1:2], Q, 2*Q[-1:] - Q[-2:-1])); o = []
    for i in range(1, len(E) - 2):
        for t in np.arange(n)/n: a, b, c, d = E[i - 1:i + 3]; o.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(o + [Q[-1]])
def tole(m, Q, x3, ep, s, uv0, org, dv, mat):                                            # tole decoupee : contour Q (y, z), x3(z) face interieure, s = cote ; mat = (exterieur, interieur)
    if sum(Q[k - 1][0]*Q[k][1] - Q[k][0]*Q[k - 1][1] for k in range(len(Q))) < 0: Q = Q[::-1]
    T = np.array(oreille([tuple(q) for q in Q])); p3 = lambda e: np.stack((s*(x3(Q[:, 1]) + e), Q[:, 0], Q[:, 1]), 1); uv = lambda V: (np.array(uv0) + V*D)/PX
    for e, cote, nom in ((ep, 1, mat[0]), (0., -1, mat[1])):
        P = p3(e)[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); k = n[:, 0]*s*cote < 0; Tq = T.copy(); Tq[k] = Tq[k][:, ::-1]; P = p3(e)[Tq]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]
        V = np.stack((Q[:, 0] - org[0], org[1] - Q[:, 1] + (0 if cote > 0 else dv)), 1)[Tq]; m.tri(nom, P, np.repeat(n[:, None], 3, 1), uv(V), V)
    A, B = p3(0), p3(ep); l = np.roll(np.arange(len(Q)), -1); d = Q[l] - Q; nk = np.stack((np.zeros(len(Q)), d[:, 1], -d[:, 0]), 1)/np.hypot(*d.T)[:, None]; mo = nk + np.roll(nk, 1, 0); mo /= np.linalg.norm(mo, axis=1)[:, None]; doux = (nk*np.roll(nk, 1, 0)).sum(1) > .75
    for k in range(len(Q)):                                                              # tranche, lissee dans les courbes
        j = l[k]; na, nb = mo[k] if doux[k] else nk[k], mo[j] if doux[j] else nk[k]; P = np.array([A[k], B[k], B[j], A[k], B[j], A[j]]).reshape(2, 3, 3); N = np.array([na, na, nb, na, nb, nb]).reshape(2, 3, 3)
        if np.cross(P[0, 1] - P[0, 0], P[0, 2] - P[0, 0]) @ nk[k] < 0: P, N = P[:, ::-1], N[:, ::-1]
        V = np.stack((P[..., 1] - org[0], 2*dv + .004 + np.abs(P[..., 0]) - x3(P[..., 2])), -1); m.tri('carbon', P, N, uv(V), V)
def dessus(x, s):                                                                        # dessus de la lame, au point s de la corde
    S = section()[:9][::-1]; return np.stack((Y0 + s*CORDE + avance(x, s), Z0 + arche(x) + np.interp(s, S[:, 0], S[:, 1])), -1)
TOIT = np.array([(1.544, 1.3495), (1.548, 1.3488), (1.60, 1.3392), (1.645, 1.3300)])      # becquet a x = .28
def contour_bras():
    haut = courbe([(1.544, 1.3535), (1.580, 1.3530), (1.625, 1.3625), (1.685, 1.3960), (1.755, 1.4340), (1.840, 1.4570), (1.968, 1.4720)], 3); pose = dessus(XB, np.array([.84, .70, .52, .34, .20])) - [0, .001]
    crochet = courbe([pose[-1], (1.797, 1.4300), (1.772, 1.4265), (1.746, 1.4080), (1.716, 1.3700), (1.688, 1.3370), (1.666, 1.3130)], 2)[1:]; return np.concatenate((haut, [[pose[0, 0] + .012, 1.4670]], pose, crochet, [[1.650, 1.3170]], TOIT[::-1] - [0, .003]))
def contour_plaque():
    y, z = dessus(DEMI, np.array([0., 1.])); a, f = np.array([Y0 + avance(DEMI, 0), Z0 + arche(DEMI)]), dessus(DEMI, 1.)
    return coins([a + [-.022, .012], a + [-.036, -.022], a + [.045, -.066], a + [.182, -.046], f + [.016, -.010], f + [.006, GUR + .004]], (.010, .014, .030, .026, .011, .008))
def semelle(m, s, uv0, y0, du, f):                                                       # patte plate du bras, boulonnee ; f(x, y) = surface portante
    x = np.array([XB - .020, XB + EPB + .020]); P = np.array([[(s*a, y, f(a, y) + .0028) for y in y0] for a in x]); t = np.gradient(P[0], axis=0); n = np.cross((s*1., 0, 0), t)*s; n /= np.linalg.norm(n, axis=1)[:, None]; N = np.stack((n, n))
    V = np.stack((np.tile(y0 - y0[0] + du, (2, 1)), np.repeat((x - x[0] + .40)[:, None], len(y0), 1)), -1); grille(m, 'carbon', P, N, (np.array(uv0) + V*D)/PX, V, inv=_sens2(P))
    C = np.concatenate((P[0], P[1][::-1])); B = C - np.concatenate((n, n[::-1]))*.0045       # chant de la patte, sauf cote bord du becquet
    for k in range(len(C)):
        j = (k + 1) % len(C)
        if k == len(y0) - 1: continue
        d = np.cross(C[j] - C[k], (0, 0, 1.))*s; d /= np.linalg.norm(d); d *= np.sign(d @ (C[k] + C[j] - 2*C.mean(0))); Q = np.array([C[k], B[k], B[j], C[k], B[j], C[j]]).reshape(2, 3, 3)
        if np.cross(Q[0, 1] - Q[0, 0], Q[0, 2] - Q[0, 0]) @ d < 0: Q = Q[:, ::-1]
        W = np.stack((Q[..., 1] - y0[0] + du, np.full((2, 3), .386) + (Q[..., 2] - Q[..., 2].min())*.3), -1); m.tri('carbon', Q, np.broadcast_to(d, (2, 3, 3)), (np.array(uv0) + W*D)/PX, W)
def _toit(x, y): return np.interp(y, *TOIT.T) - .05*(x - XB)
def _lame(x, y): s = np.linspace(.1, .95, 40); q = dessus(x, s); return np.interp(y, q[:, 0], q[:, 1])
def _sens2(P): return bool(np.cross(P[1, 0] - P[0, 0], P[1, 1] - P[0, 0])[2] < 0)
def modele():
    m = M(); lame(m, UV_LAME)
    for s in (1, -1): tole(m, contour_plaque(), xp, EPP, s, UV_PLAQUE, (1.683, 1.467), .16, ('peinture', 'carbon')); tole(m, contour_bras(), lambda z: XB + 0*z, EPB, s, UV_BRAS, (1.475, 1.482), .18, ('carbon', 'carbon')); semelle(m, s, UV_BRAS, TOIT[1:, 0], .02, _toit); semelle(m, s, UV_BRAS, np.array([1.838, 1.888, 1.938]), .16, _lame)
    return {k: [np.concatenate(a) for a in v] for k, v in m.T.items()}
if __name__ == '__main__':
    G = modele(); n = sum(len(v[0]) for v in G.values()); b = json.load(open(R + '/3D/ext_budget.json', encoding='utf8'))['aileron'][1]
    for k, v in G.items(): print(k, len(v[0]), 'uv', v[2].reshape(-1, 2).min(0).round(3), v[2].reshape(-1, 2).max(0).round(3)); assert all(np.isfinite(a).all() for a in v); f = np.cross(v[0][:, 1] - v[0][:, 0], v[0][:, 2] - v[0][:, 0]); print('   faces a l envers :', int(((f*v[1].mean(1)).sum(1) < -1e-12).sum()), ' vides :', int((np.linalg.norm(f, axis=1) < 1e-10).sum()))
    P = np.concatenate([v[0].reshape(-1, 3) for v in G.values()]); print('AILERON', n, 'triangles / budget', b, 'OK' if n <= b else 'DEPASSE', '; boite', P.min(0).round(3), P.max(0).round(3)); np.savez_compressed(R + '/3D/ext_aileron.npz', **{k + '|' + c: a for k, v in G.items() for c, a in zip('pnuv', v)})
