# Sangles de la roue de secours, d'apres References/skoda_coffre_roue_secours.jpg (Fabia RS Rally2) : trois brins vert vif de 35 mm dans un anneau d'acier, renforts rouges cousus, fourreau noir sur le pneu,
# boucle a came sur le brin arriere. Trajet = fil tendu sur le vrai profil du pneu terre (3D/roues_secours_profil.npz). Pneu asphalte : meme sangle si la roue est posee 6 mm plus bas.
import os, numpy as np; from hab_outils import *
W = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3D', 'roues_secours_profil.npz')); CR = A(0, 1.42, 0); Z0 = .8110; RA, RF = .0245, .0035; EP = .0024; Q = RF + EP/2; LG = .035
def tendu(a, b, e):                                                                      # plan (rayon, hauteur) : enveloppe haute entre deux points, posee a e au-dessus du pneu
    T = W['tire_01j_15x7_26_L']; P = [tuple(a)] + [(r + (.7*e if r > .30 else 0), z + .70 + e) for r, z in T if a[0] < r < b[0]] + [tuple(b)]; H = []
    for p in sorted(P):
        while len(H) > 1 and (H[-1][0] - H[-2][0])*(p[1] - H[-2][1]) - (H[-1][1] - H[-2][1])*(p[0] - H[-2][0]) >= 0: H.pop()
        H.append(p)
    return np.array(H)
def pas_egal(P, d=.002): P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, l[-1], max(3, int(l[-1]/d))); return np.stack([np.interp(t, l, P[:, i]) for i in range(P.shape[1])], 1)
def doux(P, s):                                                                          # raideur de la sangle : arrondit les plis, bouts fixes
    n = max(1, int(3*s/.002)); k = np.exp(-.5*(np.arange(-n, n + 1)*.002/s)**2); k /= k.sum(); E = np.concatenate((2*P[:1] - P[n:0:-1], P, 2*P[-1:] - P[-2:-n-2:-1])); return np.stack([np.convolve(E[:, i], k, 'valid') for i in range(P.shape[1])], 1)
def boucle(w, t, n, q, l=.052):                                                          # du bout cousu dessous jusqu'au dessus du fil : fait le tour de l'acier
    w, t, n = (np.asarray(v, float) for v in (w, t, n)); return np.array([w + t*l + n*(q - 1.08*EP), w + t*.028 + n*(q - 1.10*EP), w + t*.014 - n*.2*q] + [w + q*(-np.sin(a)*t - np.cos(a)*n) for a in np.linspace(.15, np.pi, 9)])
def ruban(p, m, C, K, larg, ep, tol, dens, pince=None, plis_=0., fond=True, force=()):   # C = milieu, K = sens de la largeur ; larg par point ; pince = decalage des bords le long de la sangle (anneau rond)
    n = len(C); larg = np.broadcast_to(larg, n)/2.; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.cross(T, K); N /= np.linalg.norm(N, axis=1)[:, None]; N *= np.sign(N[n//2, 2]) or 1
    v = np.r_[-1, -.985, -.94, np.linspace(-.86, .86, 13), .94, .985, 1]; bo = np.where(np.abs(v) > .9, 1.10, 1.); bo[[0, -1]] = .45; pi = np.zeros(n) if pince is None else pince; se = np.interp(larg*2, (.6*LG, LG), (1, 0))*plis_
    haut_ = [C + K*(u*larg)[:, None] + N*((b*ep/2 + se*np.cos(3.2*np.pi*u))[:, None]) + T*(pi*u*u)[:, None] for u, b in zip(v, bo)]; bas = [C + K*(u*larg)[:, None] + N*((-b*ep/2 + se*np.cos(3.2*np.pi*u))[:, None]) + T*(pi*u*u)[:, None] for u, b in zip(v[::-1], bo)]
    li = sorted(set(simplifie(C, tol)) | {int(f) % n for f in force}); k = len(v); G = np.stack(haut_ + bas, 1) if fond else np.stack([bas[-1]] + haut_ + [bas[0]], 1)
    q = p.nappe(m, G, li, [0, k-1, k, 2*k-1] if fond else [0, 1, k, k+1], ferme=fond, dens=dens, vers=None if fond else A(0, 0, 1))
    if hasattr(q, 'exact'): del q.exact
    j = 4 if fond else 3; q.S = [np.repeat(np.arange(j)[None], len(li) - 1, 0).ravel().repeat(2)]; q.ruban = (C, K, larg.max()); q.rC, q.rN, q.rK, q.rl, q.rep = C, N, K, larg, ep; return q
def couture(q, i0, i1, dz=0, croix=True):                                                # cadre cousu avec croix ; i = indices le long
    i0, i1 = sorted((i0, i1)); f = lambda s, u: (lambda i: q.rC[i] + q.rK[i]*u*q.rl[i]*.80 + q.rN[i]*(q.rep/2 + .0003 + dz))(int(round(i0 + (i1 - i0)*s)))
    for a, b in [((0, -1), (0, 1)), ((1, -1), (1, 1)), ((0, -1), (1, -1)), ((0, 1), (1, 1))] + ([((0, -1), (1, 1)), ((1, -1), (0, 1))] if croix else []):
        L = np.linalg.norm(f(*a) - f(*b)); nb = max(3, int(L/.0034))
        for s in (np.arange(nb) + .5)/nb: c = f(a[0] + (b[0] - a[0])*s, a[1] + (b[1] - a[1])*s); i = int(round(i0 + (i1 - i0)*(a[0] + (b[0] - a[0])*s))); d = unit(f(*b) - f(*a)); q.dboite('fil', c, (.0025, .0008, .0007), d, unit(np.cross(q.rN[i], d)), .0002)
def oeil(p, B, u, k, R=.0165, r=.0036):                                                  # anneau de levage visse au plancher : B = au sol, u = vers la sangle, k = sens de la largeur
    c = B + Z*.006 + u*(R + .002); t = np.linspace(0, 2*np.pi, 8); q = p.tube('usine', [c + R*(np.cos(a)*k + np.sin(a)*u) for a in t], r, 4, lisse=False, tol=.0002, dens=.8); q.H = []; q.dtube('usine', [c + R*(np.cos(a)*k + np.sin(a)*u) for a in np.linspace(0, 2*np.pi, 41)], r, 14, lisse=False)
    q = p.tour('usine', B, Z, [(0, .0155), (.0055, .0125), (.0055, 0)], 6, 36, .0008, dens=.8); return c + u*R
def sangles_roue():
    p = Piece('sangles_roue', 1.); H3 = lambda P2, d: CR + np.outer(P2[:, 0], d) + np.outer(P2[:, 1], Z); lar = lambda P, w, pmin=.66: LG*(pmin + (1 - pmin)*np.clip(np.linalg.norm(P - w, axis=1)/.042, 0, 1)**1.0)
    t = np.linspace(0, 2*np.pi, 15); q = p.tube('usine', [CR + Z*Z0 + RA*(np.cos(a)*X + np.sin(a)*Y) for a in t], RF, 5, lisse=False, tol=.0002, dens=1.6); q.H = []; q.dtube('usine', [CR + Z*Z0 + RA*(np.cos(a)*X + np.sin(a)*Y) for a in np.linspace(0, 2*np.pi, 61)], RF, 20, lisse=False)
    for i, B in enumerate((A(-.262, 1.085, .5815), A(.262, 1.085, .5815), A(0, 1.872, .5835))):
        h = B - CR; h[2] = 0; ra = np.linalg.norm(h); d = h/ra; k = np.cross(Z, d); u = unit(np.array([-.105, .200])); u3 = d*u[0] + Z*u[1]; w2_ = oeil(p, B, u3, k); w2 = np.array([(w2_ - CR) @ d, w2_[2]]); n2 = np.array([u[1], -u[0]]); n2 = n2 if n2[0] > 0 else -n2; ar = i == 2
        w1 = np.array([.2075, Z0 + .0006]) if ar else np.array([RA, Z0]); H = tendu(w1 + [0, Q], w2 + n2*(.0036 + EP/2), EP/2 + .0019); b1 = boucle(w1, (1, 0), (0, 1), Q, .042 if ar else .052); b2 = boucle(w2, u, n2, .0036 + EP/2)[::-1]
        M = doux(pas_egal(np.vstack((H[0], H))[1:]), .005); P = pas_egal(np.vstack((b1[:-1], M, b2[1:])), .002); P[8:-8] = .5*P[8:-8] + .25*(P[7:-9] + P[9:-7]); C = H3(P, d); K = np.tile(k, (len(C), 1)); s1, s2 = np.linalg.norm(P - w1, axis=1), np.linalg.norm(P - w2, axis=1); a1, a2 = int(np.argmin(P[:, 0])), int(np.argmin(np.where(np.arange(len(P)) > len(P)//2, s2, 9)))
        L = LG*(1 - (0 if ar else .30)*np.exp(-(s1/.024)**2) - .28*np.exp(-(s2/.024)**2)); pi = np.zeros(len(P)) if ar else -.0042*np.exp(-(s1/.020)**2)*np.sign(np.gradient(P[:, 0]))
        q = ruban(p, 'sangle_lime', C, K, L, EP, .0011, 2.3, pi, .0005, force=[int(np.flatnonzero((np.arange(len(P)) < a2) & (s2 > .046))[-1])] + ([] if ar else [int(np.flatnonzero((np.arange(len(P)) > a1) & (s1 > .046))[0])])); q.part = 'brin%d' % i; o = int(np.flatnonzero((np.arange(len(P)) > a1) & (P[:, 0] > w1[0] + .020))[0]); couture(q, o, o + (10 if ar else 14))
        f = int(np.flatnonzero((np.arange(len(P)) < a2) & (s2 > .020))[-1]); couture(q, f - 14, f); g0, g1 = [int(np.flatnonzero((np.arange(len(P)) > a1) & (P[:, 0] > r_))[0]) for r_ in (.222, .3215)]; n_ = q.rN
        z = ruban(p, 'sangle', C[g0:g1] - n_[g0:g1]*(EP/2 + .0009), K[g0:g1], .0455, .0014, .0010, 1.5, fond=False); z.part = 'fourreau%d' % i                                   # fourreau noir entre la sangle et le pneu
        if ar: r0, r1 = int(np.flatnonzero((np.arange(len(P)) < a2) & (s2 > .150))[-1]), int(np.flatnonzero((np.arange(len(P)) < a2) & (s2 > .064))[-1])
        else: r0, r1 = [int(np.flatnonzero((np.arange(len(P)) > a1) & (P[:, 0] > r_))[0]) for r_ in (.088, .172)]
        s = np.linspace(0, 1, r1 - r0); re = ruban(p, 'sangle_rouge', C[r0:r1], K[r0:r1], np.maximum(L[r0:r1] + .0022, .0290), .0050 + 0*.0004, .0012, 2.2); re.part = 'renfort%d' % i; couture(re, 2, 9, croix=False); couture(re, len(s) - 10, len(s) - 3, croix=False)
    # brin court : anneau -> boucle a came, puis bout libre couche sur le brin arriere
    y = lambda r, z_: CR + Y*r + Z*z_; b1 = boucle((RA, Z0), (1, 0), (0, 1), Q); P = pas_egal(np.vstack((b1, [(.10, Z0 + Q), (.150, Z0 + .0036), (.170, Z0 + .0040), (.186, Z0 + .0095), (.205, Z0 + .0112), (.235, Z0 + .0100), (.268, Z0 + .0092), (.292, Z0 + .0060), (.303, Z0 + .0045)])), .002); P = np.vstack((P[:40], doux(P[40:], .004))); C = H3(P, Y); K = np.tile(np.cross(Z, Y), (len(C), 1)); s1 = np.linalg.norm(P - (RA, Z0), axis=1); fl = np.clip((P[:, 0] - .20)/.10, 0, 1); C = C + X*(.007*fl**2)[:, None] + Z*(.0016*np.sin(9*fl))[:, None]
    q = ruban(p, 'sangle_lime', C, K, LG*(1 - .30*np.exp(-(s1/.024)**2)), EP, .0010, 2.3, -.0042*np.exp(-(s1/.020)**2)*np.sign(np.gradient(P[:, 0])), .0005); q.part = 'court'; a1 = int(np.argmin(P[:, 0])); o = int(np.flatnonzero((np.arange(len(P)) > a1) & (P[:, 0] > RA + .020))[0]); couture(q, o, o + 14)
    # boucle a came zinguee : fond, deux joues, axe, levier strie, barre arriere
    o = y(.180, Z0 - .0010); q = p.boite('usine', o, (.0440, .0480, .0020), .0007, X, Y, dens=1.6)
    joue = arrondi([(-.0240, -.001), (.0310, -.001), (.0310, .0055), (.0070, .0190), (-.0090, .0190), (-.0240, .0060)], .0045, 3)
    for s in (-1, 1): q = p.prisme('usine', o + A(s*.0212 - .0010, 0, 0), Y, Z, arrondi([(-.0240, -.001), (.0310, -.001), (.0310, .0055), (.0070, .0190), (-.0090, .0190), (-.0240, .0060)], .003, 1), .0020, .0004, moins='', lisse=.5, dens=1.6); q.H = []; q.dprisme('usine', o + A(s*.0212 - .0010, 0, 0), Y, Z, joue, .0020, .0005); q.part = 'joue'; q.dtour('usine', o + A(s*.0222, -.0005, .0128), X*s, [(0, .0042), (.0012, .0042), (.0018, .0030), (.0018, 0)], 28, .0004)
    q = p.tube('usine', [y(.2075, Z0 + .0006) - X*.0215, y(.2075, Z0 + .0006) + X*.0215], .0032, 6, dens=.8, lisse=False)
    lv = [(-.0110, .0110), (-.0060, .0190), (.0040, .0200), (.0270, .0165), (.0330, .0195), (.0345, .0180), (.0280, .0138), (.0050, .0150), (.0000, .0085)]; q = p.prisme('usine', o + A(-.0190, 0, 0), Y, Z, lv, .0380, .0008, moins='', lisse=.8, dens=2.); t_ = unit(A(0, .0230, -.0035)); n_ = np.cross(X, t_)
    for j in range(5): q.dboite('usine', o + A(0, .0205, .0176) + t_*(j*.0022 - .003) + n_*.0002, (.0300, .0010, .0010), X, t_, .0003)      # stries pour le pouce
    q.dboite('noir_fond', o + A(0, .0095, .0193), (.0220, .0085, .0004), X, t_, .0001); return p
PIECES = (sangles_roue,)
