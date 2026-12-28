# Jante terre 15x7 (dessin a nous) : 14 fenetres en U, 7 longues et 7 courtes en alternance, voile plein, moyeu creuse, double rebord. x + = exterieur, axe de roue = x, cotes REELLES (echelle 1 dans le jbeam ; la jante du jeu, elle, est etiree de 1,115).
#   python Outils/ext_jante.py   -> 3D/ext_jante.npz (p, n, u, m).   Budget : 2 168 triangles par roue, ecrous et valve compris
import os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); N, A = 14, np.pi/14; BUDGET = 2168; PX = 2048; D = 3.30; C0 = 700.                       # planche : face a plat, D pixels par mm, centre en (C0, C0)
FEN = {0: ([(99, 0), (101, 7.0), (108, 11.0), (136, 19.4), (167, 30.1)], [(97.2, 0), (99.4, 8.1), (107.2, 12.7), (136, 21.1), (171, 31.5)]), 1: ([(110, 0), (112, 7.2), (118.5, 12.8), (138, 20.1), (167, 30.1)], [(108.2, 0), (110.4, 8.3), (117.7, 14.5), (137.5, 21.7), (171, 31.5)])}      # bord de fenetre, et le meme 1,8 mm plus large (chanfrein)
T, M, Z = [], [], []
def tri(*q, m='jante', z='face', s=1): T.append(np.array(q, float)); M.append(m); Z.append(z)
def cyl(x, r, t): return np.array((x, r*np.sin(t), r*np.cos(t)))
def xf(r): return np.interp(r, [80, 104, 140, 171, 190], [105, 105, 102.6, 100.4, 99.7])
def pt(x, r, dw): return cyl(x, r, A - np.arcsin(np.clip(dw/r, -1, 1)))
def demi(s, k):
    F, FB = FEN[(k if s > 0 else k - 1) % 2]
    def R(p): t = s*np.arctan2(p[1], p[2]) + 2*A*k; r = np.hypot(p[1], p[2]); return np.array((p[0], r*np.sin(t), r*np.cos(t)))
    def g(*q, z='face', m='jante'): q = [R(p) for p in q]; q = q if s > 0 else q[::-1]; [tri(q[0], q[i], q[i+1], z=z, m=m) for i in range(1, len(q) - 1)]
    face = [pt(xf(r), r, w) for r, w in FB]; bis = [pt(xf(r) - 1.9, r, w) for r, w in F]; bas = [pt(75 if r < 160 else 69, r, w) for r, w in F]; axe = [cyl(xf(r), r, 0) for r in (114, 136, 171)]
    for i in range(4): g(face[i], face[i+1], bis[i+1], bis[i]); g(bis[i], bis[i+1], bas[i+1], bas[i], z='mur')
    g(axe[0], axe[1], face[3], face[2]); g(axe[1], axe[2], face[4], face[3])
    c0, c1 = cyl(xf(86), 86, A), cyl(xf(86), 86, 0); g(c0, c1, face[1], face[0]); g(c1, axe[0], face[2], face[1])
    d0, d1 = cyl(75, 76.5, A), cyl(75, 76.5, 0); g(d0, bas[0], bas[1], z='dos'); g(d0, bas[1], d1, z='dos'); g(d1, bas[1], bas[2], z='dos'); g(d1, bas[2], bas[4], z='dos'); g(d1, bas[4], cyl(69, 167, 0), z='dos')
    e = lambda r, w=6.4: np.arcsin(w/r); t = [0, None, None, A]                            # poche entre deux nervures, puis double rebord
    p0m, p0c = pt(84, 167, 0), pt(84, 167, 30.1); tm = lambda r: (A + e(r))/2; p1 = [cyl(92.5, 186, e(186) + .008), cyl(92.5, 186, tm(186)), cyl(92.5, 186, A)]; h = cyl(99.7, 190, e(190)); L = [cyl(99.7, 190, 0), h, cyl(99.7, 190, tm(190)), cyl(99.7, 190, A)]
    g(axe[2], L[0], h, face[4]); g(face[4], bis[4], p0c, z='mur'); g(face[4], p0c, p1[0], h, z='mur'); g(p0c, p0m, p1[2], p1[1], p1[0]); g(p0m, p0c, pt(69, 167, 30.1), pt(69, 167, 0), z='mur')
    for i in (0, 1): g(p1[i], p1[i+1], L[i+2], L[i+1])
    for (xa, ra), (xb, rb) in (((99.7, 190), (106.5, 204.5)), ((106.5, 204.5), (104.8, 210.5))):
        for ta, tb in ((0, e(190)), (e(190), tm(190)), (tm(190), A)): g(cyl(xa, ra, ta), cyl(xb, rb, ta), cyl(xb, rb, tb), cyl(xa, ra, tb))
def tour(P, z, n=2*N):
    for k in range(n):
        a, b = 2*np.pi*k/n, 2*np.pi*(k + 1)/n
        for (xa, ra), (xb, rb) in zip(P[:-1], P[1:]): q = [cyl(xa, ra, a), cyl(xb, rb, a), cyl(xb, rb, b), cyl(xa, ra, b)]; tri(q[0], q[1], q[2], z=z); tri(q[0], q[2], q[3], z=z)
def modele():
    for k in range(N): demi(1, k); demi(-1, k)
    P1 = [(45, 33.5), (53, 35)]; tour(P1, 'creux'); tour([(53, 35), (53, 71.5)], 'face'); tour([(53, 71.5), (103.4, 81.5)], 'creux'); tour([(103.4, 81.5), (105, 86)], 'face')
    tour([(-99, 205), (-62, 177), (47, 175), (69, 167.2)], 'fut'); tour([(104.8, 210.5), (-99, 205)], 'fut'); tour([(75, 78.5), (50, 75.5)], 'fut', N)      # tour du moyeu vu de derriere, dehors de la paroi du creux      # le frein cache le dos du moyeu, le pneu cache le dehors du fut
    for i in range(5):                                                                    # ecrous coniques : jupe, six pans, dessus
        c = cyl(0, 57.15, 2*np.pi*i/5); u, v = np.array((0, 1., 0)), np.array((0, 0, 1.)); H = lambda j, r, x: c + r*(u*np.sin(j*np.pi/3) + v*np.cos(j*np.pi/3)) + (x, 0, 0)
        for j in range(6):
            for (ra, xa), (rb, xb) in (((14.0, 52.2), (11.0, 56.5)), ((11.0, 56.5), (10.6, 71))): q = [H(j, rb, xb), H(j, ra, xa), H(j+1, ra, xa), H(j+1, rb, xb)]; tri(q[0], q[1], q[2], m='jante', z='ecrou'); tri(q[0], q[2], q[3], z='ecrou')
        for j in range(1, 5): tri(H(0, 10.6, 71), H(j, 10.6, 71), H(j+1, 10.6, 71), z='ecrou')
    a = A; b0, ax = cyl(86, 172, a), np.array((.80, -.6*np.sin(a), -.6*np.cos(a))); e1 = np.array((0, np.cos(a), -np.sin(a))); e2 = np.cross(ax, e1)      # valve
    q = [[b0 + ax*l + r*(e1*np.cos(j*np.pi/2) + e2*np.sin(j*np.pi/2)) for j in range(5)] for l, r in ((-3, 3.8), (17, 2.9))]
    for j in range(4): tri(q[0][j], q[0][j+1], q[1][j+1], z='valve'); tri(q[0][j], q[1][j+1], q[1][j], z='valve')
    tri(q[1][0], q[1][1], q[1][2], z='valve'); tri(q[1][0], q[1][2], q[1][3], z='valve'); return np.array(T), np.array(Z)
def sens(P, z):                                                                          # sens vers le vide, zone par zone
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; c = P.mean(1); r = np.hypot(c[:, 1], c[:, 2]); nr = (n[:, 1]*c[:, 1] + n[:, 2]*c[:, 2])/r; f = np.zeros(len(P), bool)
    f |= (z == 'face') & (n[:, 0] < 0); f |= (z == 'dos') & (n[:, 0] > 0); f |= (z == 'creux') & (nr > 0); hub = (z == 'fut') & (r < 90); f |= hub & (nr < 0); ext = (z == 'fut') & (P[..., 0].max(1) > 90); f |= ext & (nr < 0); f |= (z == 'fut') & ~hub & ~ext & (nr > 0)
    w = (np.floor(np.arctan2(c[:, 1], c[:, 2])/(2*A)) + .5)*2*A; ce = np.column_stack((c[:, 0], 142*np.sin(w), 142*np.cos(w))); f |= (z == 'mur') & ((n*(ce - c)).sum(1) < 0)
    b = np.round(np.arctan2(c[:, 1], c[:, 2])/(.4*np.pi))*.4*np.pi; o = np.column_stack((np.full(len(c), 60.), 57.15*np.sin(b), 57.15*np.cos(b))); f |= (z == 'ecrou') & ((n*(c - o)).sum(1) < 0); o = cyl(86, 172, A) + np.array((.80, -.6*np.sin(A), -.6*np.cos(A)))*9; f |= (z == 'valve') & ((n*(c - o)).sum(1) < 0)
    P = P.copy(); P[f] = P[f][:, ::-1]; return P
def normales(P, z, ang=38):
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); u = n/np.linalg.norm(n, axis=1)[:, None]; k = np.round(P.reshape(-1, 3)*20).astype(int); i = np.unique(k, axis=0, return_inverse=True)[1].ravel(); G = {}; mu = z == 'mur'; c2 = np.cos(np.radians(62)); O = np.zeros((len(i), 3)); c = np.cos(np.radians(ang))
    for j, v in enumerate(i): G.setdefault(v, []).append(j//3)
    for j, v in enumerate(i): g = np.array(G[v]); O[j] = n[g[u[g] @ u[j//3] > np.where(mu[g] & mu[j//3], c2, c)]].sum(0)
    return (O/np.linalg.norm(O, axis=1)[:, None]).reshape(-1, 3, 3)
def uv(P, z):                                                                            # pixels (x, y vers le bas) dans la planche ; face vue de l'exterieur, haut de la roue en haut
    U = np.zeros((len(P), 3, 2)); c = P.mean(1); ac = np.arctan2(c[:, 1], c[:, 2]) % (2*np.pi); a = np.arctan2(P[..., 1], P[..., 2]); a = ac[:, None] + (a - ac[:, None] + np.pi) % (2*np.pi) - np.pi; r = np.hypot(P[..., 1], P[..., 2]); x = P[..., 0]
    k = z == 'face'; U[k] = np.stack((C0 + P[..., 1]*D, C0 - P[..., 2]*D), -1)[k]
    k = z == 'dos'; U[k] = np.stack((1730 + P[..., 1]*1.7, 310 - P[..., 2]*1.7), -1)[k]
    k = z == 'fut'; U[k] = np.stack((20 + a/(2*np.pi)*1900, 1450 + (105 - x)*1.35), -1)[k]
    k = z == 'creux'; U[k] = np.stack((20 + a/(2*np.pi)*1330, np.where(r < 50, 1760 + (54 - x)*2.6, 1840 + (104 - x)*2.6)), -1)[k]
    w = (np.floor(ac/(2*A)) + .5)*2*A; o = np.stack((142*np.sin(w), 142*np.cos(w)), -1); q = np.stack((P[..., 1], P[..., 2]), -1) - o[:, None]; er, et = np.stack((np.sin(w), np.cos(w)), -1), np.stack((np.cos(w), -np.sin(w)), -1); an = np.abs(np.arctan2((q*et[:, None]).sum(-1), (q*er[:, None]).sum(-1)))
    k = z == 'mur'; U[k] = np.stack((1450 + an/np.pi*560, 700 + (106 - x)*4.2), -1)[k]
    b = np.round(ac/(.4*np.pi))*.4*np.pi; o = np.stack((57.15*np.sin(b), 57.15*np.cos(b)), -1); q = np.stack((P[..., 1], P[..., 2]), -1) - o[:, None]; k = z == 'ecrou'; f = 1 + np.clip((71 - x), 0, 20)*.085; U[k] = np.stack((1560 + q[..., 0]*4.2*f, 1060 - q[..., 1]*4.2*f), -1)[k]
    k = z == 'valve'; q = P - cyl(86, 172, A); U[k] = np.stack((1850 + q[..., 1]*4, 1060 - q[..., 0]*4), -1)[k]; return U
if __name__ == '__main__':
    P, z = modele(); s = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > .05; print('nuls', int((~s).sum())); P, z = P[s], z[s]; P = sens(P, z); Q = normales(P, z); U = uv(P, z); print(len(P), 'triangles, budget', BUDGET, {k: int((z == k).sum()) for k in np.unique(z)})
    np.savez(os.path.join(I, '..', '3D', 'ext_jante.npz'), p=P/1000, n=Q, m=np.full(len(P), 'jante'), z=z, u=np.stack((U[..., 0]/PX, 1 - U[..., 1]/PX), -1))
