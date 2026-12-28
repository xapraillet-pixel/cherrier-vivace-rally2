# Pneu neige a clous 205/65 R15 : 384 clous qui depassent de 7 mm, bande de 156 mm, creux de 11 mm, diametre 648 mm hors clous (cotes et sources : References/pneus_neige/sources.md).   python Outils/neige_modele.py
# Repere de la roue : x vers l'exterieur, mm. Angle a : 0 en haut, croissant vers l'avant de la voiture cote gauche (y = -r sin a). Cote droit = bande en miroir (a -> -a), flancs identiques : le texte reste a l'endroit.
import os, sys, json, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); R = I + '/../'
PX = 2048; RB, RC = 324., 312.5; T = 2*np.pi; CIRC = T*RB; S = CIRC/2048                       # S : mm de tour par pixel d'un quart, 4 px par mm environ
BANDE = ((540, 1180), (1200, 1840)); FLANC = (8, 520); MUR = (1862, 1958); CLOU = (1984, 2040); PXM = 4.; U0 = (40, 2012); RCL = 3.9      # U0 : le clou vu de dessus dans la planche (rayon 27 px), pour que ses anneaux restent ronds
PROFIL = np.array([(96, 207), (107.2, 226), (108.6, 254), (100, 290), (82, RC)], float); LP = np.r_[0, np.cumsum(np.hypot(*np.diff(PROFIL, axis=0).T))]
couronne = lambda x: RB - 2.5*(np.abs(x)/78)**2
# blocs : contour (x, s) en mm, s le long du tour, sens a croissant ; clous (x, s)
P1, P2 = CIRC/64, CIRC/32
def barre(k): c = k*P1 + P1/2; g = lambda x: c + (45 - x)*.24; return [(12, g(12) - 10), (78, g(78) - 10), (78, g(78) + 10), (12, g(12) + 10)], [(x, g(x) + e) for x, e in ((21.5, 2.4), (43, -2.4), (64.5, 2.4))]
def milieu(k): c = k*P2 + P2/2; return [(x, c + s) for x, s in ((-15, -28), (3, -28), (3, 5), (-15, 28), (-33, 28), (-33, -5))], [(x, c + s) for x, s in ((-5, -18.5), (-15, 0), (-25, 18.5))]
def dedans(k): c = k*P2; return [(x, c + s) for x, s in ((-78, -27.5), (-55, -27.5), (-40.5, -11), (-40.5, 27.5), (-78, 27.5))], [(x, c + s) for x, s in ((-65, -18), (-50.5, 2), (-67, 17))]
BLOCS = [('barre',) + barre(k) for k in range(64)] + [('milieu',) + milieu(k) for k in range(32)] + [('dedans',) + dedans(k) for k in range(32)]
def ptr(x, r, a): return np.array((x, -r*np.sin(a), r*np.cos(a)))
def uvb(x, s, q=None):                                                                        # bande a plat : quart q, deux rangees dans la planche ; hors du quart, u deborde et le jeu repete
    q = int(np.floor(s/(CIRC/4))) if q is None else q; y0, y1 = BANDE[q % 2]; return ((s - q*CIRC/4)/(CIRC/4), 1 - ((y0 + y1)/2 - x*PXM)/PX)
def modele(gauche=True):
    P, N, U = [], [], []; m = 1 if gauche else -1
    def tri(p, n, u):
        p, n = np.array(p, float), np.array(n, float)
        if not gauche: p[:, 1] *= -1; n[:, 1] *= -1
        if np.cross(p[1] - p[0], p[2] - p[0]) @ n.sum(0) < 0: p, n, u = p[::-1], n[::-1], u[::-1]
        P.append(p); N.append(n/np.linalg.norm(n, axis=1)[:, None]); U.append(u)
    def quad(p, n, u): tri(p[:3], n[:3], u[:3]); tri([p[0], p[2], p[3]], [n[0], n[2], n[3]], [u[0], u[2], u[3]])
    A = np.arange(41)/40*T; e = np.diff(PROFIL, axis=0); ne = np.stack((e[:, 1], -e[:, 0]), 1); ne /= np.linalg.norm(ne, axis=1)[:, None]; nv = np.vstack((ne[:1], ne[:-1] + ne[1:], ne[-1:] + (0, .6)))
    for i in range(40):
        a, b = A[i], A[i + 1]
        for sg in (1, -1):                                                                    # flancs ; texte lu de dehors : u croit dans le sens horaire, et dans l'autre sens vu de l'interieur
            for j in range(4):
                c = [(j, a), (j, b), (j + 1, b), (j + 1, a)]; ph = lambda t: -sg*m*t/T*2
                quad([ptr(sg*PROFIL[k][0], PROFIL[k][1], t) for k, t in c], [ptr(sg*nv[k][0], nv[k][1], t) for k, t in c], [(ph(t), 1 - (FLANC[1] - LP[k]/LP[-1]*(FLANC[1] - FLANC[0]))/PX) for k, t in c])
        q = i//10; c = [(-82, a), (-82, b), (82, b), (82, a)]; quad([ptr(x, RC, t) for x, t in c], [ptr(0, 1, t) for _, t in c], [uvb(np.clip(x, -80, 80), t*RB, q) for x, t in c])
    for nom, C, K in BLOCS:
        q = int(np.floor(np.mean([s for _, s in C])/(CIRC/4))); H = [ptr(x, couronne(x), s/RB) for x, s in C]; g = np.mean(C, 0); n = len(C)
        for k in range(1, n - 1): t = (0, k, k + 1); tri([H[z] for z in t], [ptr(C[z][0]*.05, 25, C[z][1]/RB) for z in t], [uvb(*C[z], q) for z in t])
        F = []
        for x, s in C: d = np.array((x, s)) - g; f = d/np.linalg.norm(d)*1.6; x2 = x + f[0]; x2 = np.sign(x)*84.5 if abs(x) == 78 else x2; F.append((x2, RC - 2.2 if abs(x) != 78 else RC - 4, (s + f[1])/RB))
        l = np.r_[0, np.cumsum([np.hypot(*np.subtract(C[(z + 1) % n], C[z])) for z in range(n)])] + (round(C[0][1]*7.3 + len(nom)*31) % 97)*4
        for z in range(n):
            w = (z + 1) % n; p = [H[z], H[w], ptr(*F[w]), ptr(*F[z])]; nn = np.cross(p[1] - p[0], p[3] - p[0]); mil = ptr(g[0], RB - 6, g[1]/RB); nn = nn if nn @ (p[0] + p[1] - 2*mil) > 0 else -nn; h = lambda y: 1 - y/PX
            quad(p, [nn]*4, [(l[z]*PXM/PX, h(MUR[0])), (l[z + 1]*PXM/PX, h(MUR[0])), (l[z + 1]*PXM/PX, h(MUR[1])), (l[z]*PXM/PX, h(MUR[1]))])
        for i, (x, s) in enumerate(K):                                                        # clou : trois faces, normales rondes ; anneaux et pointe dans la texture
            r0 = couronne(x) - .3; a = s/RB; cx = ptr(1, 0, 0); ct = np.array((0, -np.cos(a), -np.sin(a))); up = ptr(0, 1, a); b = [RCL*(np.cos(o)*cx + np.sin(o)*ct) for o in np.arange(3)*T/3 + i*1.1 + x*.05]; w3 = [(U0[0] + 27*np.cos(o), U0[1] - 27*np.sin(o)) for o in np.arange(3)*T/3 + i*1.1 + x*.05]; o0 = ptr(x, r0, a); so = o0 + up*7.3
            for z in range(3): f, g2 = b[z], b[(z + 1) % 3]; v = lambda y: 1 - y/PX; tri([o0 + f, o0 + g2, so], [f + up*.6, g2 + up*.6, f + g2 + up*1.2], [(q[0]/PX, v(q[1])) for q in (w3[z], w3[(z + 1) % 3], U0)])
    return np.array(P)/1000, np.array(N), np.array(U)
if __name__ == '__main__':
    B = json.load(open(R + '3D/neige_budget.json'))['pneu']; nk = sum(len(K) for *_, K in BLOCS); s = np.sort([q[1] % CIRC for *_, K in BLOCS for q in K]); w = np.r_[s, s + CIRC]
    print('clous', nk, '| plus grand nombre sur 10 cm', max(np.searchsorted(w, a + 100) - i for i, a in enumerate(s)), ', sur 30 cm', max(np.searchsorted(w, a + 300) - i for i, a in enumerate(s)), '(limite 60)')
    for g, n in ((True, 'L'), (False, 'R')):
        P, N, U = modele(g); np.savez(R + '3D/neige_%s.npz' % n, p=P, n=N, u=U); q = P.reshape(-1, 3); r = np.hypot(q[:, 1], q[:, 2]); ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
        print(n, len(P), 'triangles sur', B, '| x %.1f a %.1f, rayon %.1f a %.1f' % (q[:, 0].min()*1e3, q[:, 0].max()*1e3, r.min()*1e3, r.max()*1e3), '| plats', (ar < 1e-10).sum()); assert len(P) <= B
