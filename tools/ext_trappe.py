# Trappe a essence, custode droite. Appele par ext_export.py, dans le meme maillage que la custode : elle plie avec la tole.
# Budget : 300 triangles au plus. Aucune photo de nos references (Skoda, Toyota, Hyundai, Citroen) ne montre la trappe : cote droit, cotes 150 x 120 mm et les deux verrous quart de tour sont supposes.
# Le volet est la peau elle-meme, decoupee puis relevee de 2 mm : il suit la tole et la livree sans la traverser.
import numpy as np
CENTRE, LARG, HAUT, PENTE, INCL, RAYON = (1.385, 1.050), .150, .120, -.05, -.22, .020        # y, z ; pente = ligne d'epaule, inclinaison = montant arriere
uni = lambda a: a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def bord(e):
    """contour arrondi elargi de e (m), sens direct dans (y, z)"""
    r = RAYON + e; a, b = LARG/2 - RAYON, HAUT/2 - RAYON; t = np.linspace(0, np.pi/2, 4)
    q = np.concatenate([np.stack((sx*a + r*np.cos(t + k*np.pi/2), sy*b + r*np.sin(t + k*np.pi/2)), 1) for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))])
    return np.stack((CENTRE[0] + q[:, 0] + INCL*q[:, 1]*-1, CENTRE[1] + q[:, 1] + PENTE*q[:, 0]), 1)
def coupe(poly, C):
    """poly : sommets (y, z, reste...) ; C : contour convexe direct"""
    for a, b in zip(C, np.roll(C, -1, 0)):
        d = b - a; s = [d[0]*(p[1] - a[1]) - d[1]*(p[0] - a[0]) for p in poly]; out = []
        for i, p in enumerate(poly):
            j = (i + 1) % len(poly)
            if s[i] >= -1e-10: out.append(p)
            if (s[i] > 1e-10 and s[j] < -1e-10) or (s[i] < -1e-10 and s[j] > 1e-10): out.append(p + (poly[j] - p)*s[i]/(s[i] - s[j]))
        poly = out
        if len(poly) < 3: return []
    return poly
def trappe(g, noir, trim):
    P, N, U, V = [np.asarray(a, float) for a in g['vivace']]; k = (P[..., 0].max(1) < -.55) & (N[..., 0].mean(1) < -.25); S = np.concatenate((P[..., 1:], P[..., :1], N, U, V), 2)[k]; lo, hi = bord(.01).min(0), bord(.01).max(0)
    S = S[(S[..., :2].max(1) > lo).all(1) & (S[..., :2].min(1) < hi).all(1)]
    def zone(C, h):                                                                       # morceaux de peau dans C, releves de h(y, z)
        T = []
        for t in S:
            t = t if np.linalg.det(np.array([t[1, :2] - t[0, :2], t[2, :2] - t[0, :2]])) > 0 else t[::-1]; q = coupe(list(t), C); q = [p for i, p in enumerate(q) if np.linalg.norm(p[:2] - q[i-1][:2]) > 1e-6]
            for i in range(1, len(q) - 1):
                w = np.array([q[0], q[i], q[i+1]])
                if abs(np.linalg.det(np.array([w[1, :2] - w[0, :2], w[2, :2] - w[0, :2]]))) > 1e-8: T.append(w)
        T = np.array(T); n = uni(T[..., 3:6]); p = np.concatenate((T[..., 2:3], T[..., :2]), 2) + n*np.array([[h(q[:2]) for q in t] for t in T])[..., None]
        return [p, n, T[..., 6:8], T[..., 8:10]]
    def bande(A, B, ha, hb, ouvre):
        L = []
        for i in range(len(A)):
            j = (i + 1) % len(A); d = uni(B[j] - B[i]); o = np.array((d[1], -d[0])); la, lb = A[i] @ o, B[i] @ o
            q = zone(np.array([A[i], B[i], B[j], A[j]]), lambda p: ha + (hb - ha)*np.clip((p @ o - la)/(lb - la), 0, 1)); q[1] = uni(q[1] + ouvre*np.array((0, *o))); L.append(q)
        return [np.concatenate(a) for a in zip(*L)]
    A, B, C = bord(0), bord(.0015), bord(.0050); volet, chant, joint = zone(A, lambda p: .0020), bande(A, B, .0020, .0009, .8), bande(B, C, .0009, .0005, 0)
    vis = [[], []]
    for sz in (1, -1):                                                                    # verrous quart de tour, bord arriere du volet
        c = np.array((CENTRE[0] + .055 - INCL*sz*.034, CENTRE[1] + sz*.034 + PENTE*.055)); i = np.linalg.norm(volet[0].mean(1)[:, 1:] - c, axis=1).argmin(); n = uni(volet[1][i].mean(0)); w = [t for t in volet[0]]
        for t in w:                                                                       # hauteur du volet sous le verrou
            m = np.linalg.solve(np.array([t[1, 1:] - t[0, 1:], t[2, 1:] - t[0, 1:]]).T, c - t[0, 1:])
            if m.min() >= -1e-6 and m.sum() <= 1 + 1e-6: o = np.array((t[0, 0] + m @ (t[1:, 0] - t[0, 0]), *c)); n = uni(np.cross(t[1] - t[0], t[2] - t[0])); n = n if n[0] < 0 else -n; break
        e1 = uni(np.cross(n, (0, 0, 1.))); e2 = np.cross(n, e1); an = np.arange(10)*2*np.pi/10; r = lambda ra, h: o + ra*(np.cos(an)[:, None]*e1 + np.sin(an)[:, None]*e2) + h*n; b, t = r(.0085, -.0006), r(.0068, .0013)
        for i in range(10): j = (i + 1) % 10; vis[0] += [[b[i], b[j], t[j]], [b[i], t[j], t[i]]]; rn = uni(np.array([b[i] - o, b[j] - o, t[j] - o, t[i] - o])) + .8*n; rn = uni(rn); vis[1] += [[rn[0], rn[1], rn[2]], [rn[0], rn[2], rn[3]]]
        for i in range(1, 9): vis[0].append([t[0], t[i], t[i+1]]); vis[1].append([n]*3)
    vis = [np.array(a) for a in vis]; n = len(joint[0]) + len(vis[0]); T = [np.concatenate((joint[0], vis[0])), np.concatenate((joint[1], vis[1]))]; T += [noir(n), T[0][..., 1:].copy()]
    for q in (volet, chant, T):                                                           # sens des triangles vers l'exterieur, comme les normales
        f = np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0]); r = (f*q[1].sum(1)).sum(1) < 0
        for a in q: a[r] = a[r][:, ::-1]
    g['vivace'] = [np.concatenate(a) for a in zip(g['vivace'], volet, chant)]; g[trim] = [np.concatenate(a) for a in zip(g[trim], T)] if trim in g else T
    m = len(volet[0]) + len(chant[0]) + n; print('trappe a essence : %d triangles (volet %d, chant %d, joint %d, verrous %d)' % (m, len(volet[0]), len(chant[0]), len(joint[0]), len(vis[0]))); assert m <= 300
