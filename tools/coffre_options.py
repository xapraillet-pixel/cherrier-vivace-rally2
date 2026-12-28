# Coffre au choix : 0, 1 ou 2 roues de secours, rampe de phares rangee dessus ou non.
#   python Outils/coffre_options.py                       modele, matieres et pieces dans D:/rallye2_coffre/a_monter (Mod/ n'est pas touche)
#   python Outils/coffre_options.py brancher <dossier>    les pose dans une copie du mod (dossier vehicles/vivace) : retire l'ancienne roue seule, le cric et les sangles des anciennes pieces
# A refaire si la rampe (3D/ext_rampe.npz, ext_rampe_uv.npz) ou les sangles (D:/rallye2_hab/outil_leger.npz) changent.
# Budget ecrit le 27/12/2026 AVANT de modeliser. De base (1 roue, sans rampe) : aucun triangle de plus. Options : 2e roue = modele de la 1re ; sangles hautes 1 100 et cric 1 200 REMPLACENT les bas ; rampe 2 700 (deplacee, pas en plus) et sa sangle 120.
# Seconde roue a plat sur la premiere, 100 mm plus en arriere : le cric tourne d'un quart de tour vers l'avant autour de sa barre, ses colliers restent dessus.
# Face visible vers le haut (rot y = -90, comme les roues de galerie du jeu) : l'ancienne piece (+90) montrait le dos de la jante. Jante et pneu : ceux de la voiture, lus dans ses configurations (roues_montees).
# Rampe attachee aux montants arriere de l'arceau par deux sangles (demande du pilote d'essai), 340 triangles de plus que le budget de depart.
# Masses : une roue de secours pese autant que la meme roue montee dans le mod (19,26 kg terre, 20,32 kg asphalte), sangles 0,6 kg, cric 3,5 kg (hab_masses.json), rampe : la masse de la piece du capot.
# Suppose : pose de la rampe (posee sur sa base, phares vers le hayon) et sa sangle ; aucune photo trouvee.
import os, sys, json, re, shutil, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = os.path.join(I, '..'); OUT = 'D:/rallye2_coffre/a_monter'; PRE = 'cherrier_rally2_'
CY = 1.42; DY, DZ = .10, .226; BARRE = np.array((0, 1.140, .874)); RHO = .3275                # roue 1 (y), decalage de la roue 2, axe de la barre de harnais
ZR = {'gravel': .700, 'asphalt': .694}                                                    # roue asphalte 6 mm plus bas : meme sangle (hab_sangles.py)
MASSE = {'gravel': 19.264, 'asphalt': 20.320}; SANGLES, CRIC = .6, 3.5
POSE = {0: (1.42, .5850), 1: (1.560, .8155), 2: (1.420, 1.0440)}                          # rampe : centre y, hauteur de la base
def masse_rampe():                                                                        # la meme que montee sur le capot (3D/montage_rampe, session de la rampe)
    import jb; d = jb.parse(open(R + '/3D/montage_rampe/vivace_rally2_lamps.jbeam', encoding='utf8').read())['vivace_rallylights_works_rally2']; w = s = 0
    for r in d['nodes'][1:]:
        if isinstance(r, dict): w = r.get('nodeWeight', w)
        else: s += next((x['nodeWeight'] for x in r if isinstance(x, dict) and 'nodeWeight' in x), w)
    return s
RAMPE = masse_rampe(); PATCH = eval(re.search(r'PATCH = (\([^)]*\))', open(I + '/ext_rampe_jeu.py', encoding='utf8').read())[1])      # coin de la planche qui sert aux diodes
uni = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
# ------------------------------------------------------------------ modele : listes (matiere, P, N, UV0, UV1), triangles non partages
def outils(nom):
    z = np.load('D:/rallye2_hab/outil_leger.npz'); return [(str(z['part'][i]), *[z[c][z['k'] == i].astype(float) for c in 'pnu']) for i, n in enumerate(z['nom']) if str(n) == nom]
def cric_avant():
    q = outils('cric'); P, N, U = [np.concatenate([a[j] for a in q]) for j in (1, 2, 3)]; M = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T     # quart de tour : le haut part vers l'avant de la voiture (y negatif)
    M = np.array([[1, 0, 0], [0, 0, -1.], [0, 1., 0]]); return [(PRE + 'tools', (P - BARRE) @ M.T + BARRE, N @ M.T, U, U)]
OEIL = (np.array((-.262, 1.085)), np.array((.262, 1.085)), np.array((0, 1.872)))
def couper(P, N, U, a, x):                                                                 # coupe les triangles sur la ligne a = x (a : une valeur par point), points et UV interpoles
    V = np.concatenate([P, N, U, a[..., None]], -1); S = []
    for t in V:
        d = t[:, -1] - x; h = d > 1e-6; b = d < -1e-6
        if not (h.any() and b.any()): S.append(t); continue
        for g in (1, -1):
            q = []
            for i in range(3):
                j = (i + 1) % 3
                if g*d[i] >= -1e-6: q.append(t[i])
                if (h[i] and b[j]) or (b[i] and h[j]): q.append(t[i] + (t[j] - t[i])*d[i]/(d[i] - d[j]))
            S += [np.array((q[0], q[i], q[i+1])) for i in range(1, len(q) - 1)]
    V = np.array(S); n, m = P.shape[-1], N.shape[-1]; return V[..., :n], V[..., n:n+m], V[..., n+m:-1], V[..., -1]
def sangles_hautes():                                                                     # les memes sangles, tendues par-dessus deux roues ; anneaux du plancher inchanges, renforts cousus gardes a leur longueur
    G = [[], [], []]; L = []; i = -1
    for part, P, N, U in outils('sangles_roue'):
        c = P.reshape(-1, 3).mean(0); s = 0 if c[0] < -.03 else 1 if c[0] > .03 else 2
        if part.startswith(('brin', 'fourreau', 'renfort')): s = int(part[-1]); G[s].append((part, P, N, U))
        elif P[..., 2].max() < .63: L.append((P, N, U))                                    # anneaux visses
        else: L.append((P + [0, DY, DZ], N, U))                                            # anneau central, boucle, bout libre
    c0, c1 = np.array((0, CY)), np.array((0, CY + DY))
    for s, g in enumerate(G):
        o = OEIL[s]; d0, d1 = uni(o - c0), uni(o - c1); k0, k1 = np.array((-d0[1], d0[0])), np.array((-d1[1], d1[0])); r0, r1 = np.linalg.norm(o - c0), np.linalg.norm(o - c1)
        B = np.concatenate([p.reshape(-1, 3) for n, p, _, _ in g if n.startswith('brin')]); rb = (B[:, :2] - c0) @ d0
        zh = .7985 if s == 2 else .795; h = np.array((rb[B[:, 2] < zh].min(), zh - .0015*(s == 2))); b = np.array((rb.max() - .012, .622))         # droite tendue : epaule du pneu -> anneau
        b2 = b + (r1 - r0, 0); h2 = h + (0, DZ); u, v = uni(b - h), uni(b2 - h2); l, l2 = np.linalg.norm(b - h), np.linalg.norm(b2 - h2); w = lambda a: np.array((a[1], -a[0])); print('brin %d : partie tendue %.0f -> %.0f mm' % (s, l*1000, l2*1000))
        re = [p.reshape(-1, 3) for n, p, _, _ in g if n.startswith('renfort')][0]; fx = float((np.c_[(re[:, :2] - c0) @ d0, re[:, 2]] - h).dot(u).min()) - .004 if s == 2 else l*.5      # au-dela : longueurs gardees (couture et renfort) ; avant : la toile s'allonge, ses cotes sont dans ce sens
        ech = (l2 - l + fx)/fx; NOEUDS = [(h2[1] - x)/-v[1] for x in (.975, .875)] if s == 2 else []                                                   # sangle arriere : elle contourne la bande de roulement de la roue 2
        for n, P, N, U in g:
            if n.startswith(('brin', 'renfort')):
                A = (np.stack([(P[..., :2] - c0) @ d0, P[..., 2]], -1) - h) @ u
                for x in [k/ech for k in NOEUDS] + [fx]: P, N, U, A = couper(P, N, U, A, x)
            q = P.reshape(-1, 3); r = (q[:, :2] - c0) @ d0; t = (q[:, :2] - c0) @ k0; m = np.c_[r, q[:, 2]]; a = (m - h) @ u; e = (m - h) @ w(u); nr, nt = N.reshape(-1, 3)[:, :2] @ d0, N.reshape(-1, 3)[:, :2] @ k0; nn = np.c_[nr, N.reshape(-1, 3)[:, 2]]
            haut, bas = a <= 0, a >= l; a2 = np.where(a > fx, l2 - (l - a), a*ech)
            z = h2 + a2[:, None]*v + e[:, None]*w(v)
            if s == 2: z[:, 0] += np.interp(a2, [0, *NOEUDS, l2], [0, .0085, .0080, 0])
            z[haut] = m[haut] + (0, DZ); z[bas] = m[bas] + (r1 - r0, 0); mi = ~haut & ~bas; nz = nn.copy(); nz[mi] = (nn[mi] @ u)[:, None]*v + (nn[mi] @ w(u))[:, None]*w(v)
            p = np.c_[c1 + z[:, :1]*d1 + t[:, None]*k1, z[:, 1]]; nq = np.c_[nz[:, :1]*d1 + nt[:, None]*k1, nz[:, 1]]; L.append((p.reshape(-1, 3, 3), uni(nq).reshape(-1, 3, 3), U))
    P, N, U = [np.concatenate(x) for x in zip(*L)]; return [(PRE + 'tools', P, N, U, U)]
BAS = np.array(((-2.0226, .7902), (-1.6840, .8929)))                                       # deux appuis de la base de la rampe (y, z) : c'est la ligne du capot
def rampe():                                                                              # base a plat, centree, phares vers l'arriere ; z = 0 sous la base
    z, uv = np.load(R + '/3D/ext_rampe.npz'), np.load(R + '/3D/ext_rampe_uv.npz'); t = uni(BAS[1] - BAS[0]); L = []; T = []; ym = (-2.131 - 1.684)/2
    def tour(P, N):
        y, h = P[..., 1] - BAS[0][0], P[..., 2] - BAS[0][1]; a, b = y*t[0] + h*t[1], h*t[0] - y*t[1]; o = (ym - BAS[0][0])*t[0]; Q = np.stack((-P[..., 0], -(a - o), b), -1); return Q, np.stack((-N[..., 0], -(N[..., 1]*t[0] + N[..., 2]*t[1]), N[..., 2]*t[0] - N[..., 1]*t[1]), -1)
    for k in [k[:-2] for k in z.files if k.startswith('pod') and k.endswith('|p')]:
        if k.startswith('podc'): continue                                                  # la gaine se debranche du capot : rentree dans la coque
        P, N, U = [z[k + '|' + c].astype(float) for c in 'pnu']; m = k.split('|')[1]; Q, Nq = tour(P, N); T.append(Q)
        if m in ('carbon', 'quinc', 'chrome'): assert len(uv[k]) == len(P), 'rampe et planche ne vont plus ensemble : ' + k; u0 = uv[k].astype(float)
        else: u0 = np.tile(PATCH, (len(P), 3, 1)) if m == 'led' else U
        L.append((PRE + {'carbon': 'lamps_carbon', 'quinc': 'lamps', 'chrome': 'lamp_optic_off', 'led': 'lamp_optic_off', 'verre': 'lamp_glass'}[m], Q, Nq, u0, U*(.040 if m == 'carbon' else 1)))       # matieres de la rampe montee, version eteinte : elle ne s'allume jamais dans le coffre
    return L, np.concatenate(T)
def sangle_rampe(T):                                                                      # boucle de sangle verte dans le couloir central, elle ressort sous la base et prend l'anneau du dessous
    C = T[abs(T[..., 0]).min(1) < .019]; S = np.linspace(-.24, .24, 97); top = []
    for y in S:
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; z = []
        for x in (-.0165, 0.0003, .0165):
            p = np.array((x, y)); e, f = (b - a)[:, :2], (c - a)[:, :2]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; q = p - a[:, :2]; ok = abs(d) > 1e-10; d = np.where(ok, d, 1); s = (q[:, 0]*f[:, 1] - q[:, 1]*f[:, 0])/d; t = (e[:, 0]*q[:, 1] - e[:, 1]*q[:, 0])/d; m = ok & (s >= 0) & (t >= 0) & (s + t <= 1); z += list((a[:, 2] + s*(b - a)[:, 2] + t*(c - a)[:, 2])[m])
        if z: top.append((y, max(z)))
    top = np.array(top); H = [(top[0, 0] - .003, .001)] + [(y, z + .0022) for y, z in top] + [(top[-1, 0] + .003, .001)]; E = []                       # enveloppe tendue par-dessus
    for p in H:
        while len(E) > 1 and (E[-1][0] - E[-2][0])*(p[1] - E[-2][1]) - (E[-1][1] - E[-2][1])*(p[0] - E[-2][0]) >= 0: E.pop()
        E.append(p)
    def allege(L):                                                                        # moins de points : ecart de 1 mm au plus
        a, b = np.array(L[0]), np.array(L[-1]); u = (b - a)/np.linalg.norm(b - a); e = [abs((p[0] - a[0])*u[1] - (p[1] - a[1])*u[0]) for p in L]; i = int(np.argmax(e)); return allege(L[:i+1])[:-1] + allege(L[i:]) if e[i] > .001 else [L[0], L[-1]]
    E = np.array(allege(E)); E = np.vstack([E[:1]] + [np.array([a + (b - a)*k/n for k in range(1, n + 1)]) for a, b in zip(E[:-1], E[1:]) for n in [max(1, int(np.ceil(np.linalg.norm(b - a)/.29)))]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]
    t = uni(np.gradient(E, axis=0)); n = np.stack((-t[:, 1], t[:, 0]), 1); n = n*np.sign((n*(E - (E[:, 0].mean(), 0))).sum(1))[:, None]; lar, ep = .0165, .0024
    b = next(x for x in outils('sangles_roue') if x[0] == 'brin1'); ub = b[3].reshape(-1, 2); pb = b[1].reshape(-1, 3); v0, v1 = np.percentile(ub[:, 1], 3), np.percentile(ub[:, 1], 97); ech = .74                                # bande de toile deja peinte dans la planche ; environ .74 de planche par metre
    per = .30*ech; tri = lambda x: .20 + abs((x*ech + per) % (2*per) - per); O = []
    for i in range(len(E) - 1):
        q = lambda j, x, e: ((x, *(E[j] + n[j]*e)), (0, *n[j]), (tri(s[j]), v0 + (v1 - v0)*(x + lar)/(2*lar)))
        for e, sg in ((ep, 1), (0, -1)):
            A = [q(i, -lar, e), q(i, lar, e), q(i + 1, lar, e), q(i + 1, -lar, e)]; O += [[A[0], A[1], A[2]], [A[0], A[2], A[3]]] if sg > 0 else []
        for x, sg in ((-lar, -1), (lar, 1)): A = [q(i, x, 0), q(i, x, ep), q(i + 1, x, ep), q(i + 1, x, 0)]; A = [(p, (sg, 0, 0), (u[0], v0 + .3*(v1 - v0))) for p, _, u in A]; O += [[A[0], A[1], A[2]], [A[0], A[2], A[3]]]
    P = np.array([[a[0] for a in t_] for t_ in O]); N = np.array([[a[1] for a in t_] for t_ in O], float); U = np.array([[a[2] for a in t_] for t_ in O]); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); g = (f*N.sum(1)).sum(1) < 0; P[g], N[g], U[g] = P[g][:, ::-1], N[g][:, ::-1], U[g][:, ::-1]; print('sangle de rampe : %d triangles, %.2f m, plus haut point %.3f' % (len(P), s[-1], E[:, 1].max()))
    return (PRE + 'tools', P, uni(N), U, U)
ACCROCHE = {0: (1.351, .620), 1: (1.190, .8536), 2: (1.190, .8536)}; TIGE = np.array((.376, .066, .0065))      # montant arriere de l'arceau (y, z) ou passe chaque sangle ; tige laterale de la rampe
def attaches(n):                                                                         # deux sangles : tiges de la rampe -> montants arriere de l'arceau
    import arceau_modele as AM
    C = next(c for k, c, _ in AM.tubes() if k == 'arriere_G'); i = int(np.linalg.norm(C[:, 1:] - ACCROCHE[n], axis=1).argmin()); a = C[i]; ta = uni(C[min(i+3, len(C)-1)] - C[max(i-3, 0)]); b = TIGE + (0, *POSE[n]); d = uni(b - a); L = np.linalg.norm(b - a); O = []; lar, ep = .0125, .0018
    e = next(x for x in outils('sangles_roue') if x[0] == 'brin1')[3].reshape(-1, 2); v0, v1 = np.percentile(e[:, 1], 3), np.percentile(e[:, 1], 97); per = .30; tri = lambda x: .20 + .74*abs((x + per) % (2*per) - per)
    def ruban(Q, W, H, S, dessous):                                                      # points, sens de la largeur, sens de l'epaisseur, longueurs
        for j in range(len(Q) - 1):
            c = [[(Q[k] + W[k]*lar*x + H[k]*ep/2*y) for x in (-1, 1) for y in (-1, 1)] for k in (j, j+1)]; v = lambda x: v0 + (v1 - v0)*(x + 1)/2
            for (p, q), nn, vv in [((1, 3), H, (v(-1), v(1)))] + ([((2, 0), -H, (v(1), v(-1)))] if dessous else []) + [((0, 1), -W, (v(-1), v(-.8))), ((3, 2), W, (v(1), v(.8)))]:
                A_ = [(c[0][p], nn[j], (tri(S[j]), vv[0])), (c[0][q], nn[j], (tri(S[j]), vv[1])), (c[1][q], nn[j+1], (tri(S[j+1]), vv[1])), (c[1][p], nn[j+1], (tri(S[j+1]), vv[0]))]; O.extend([[A_[0], A_[1], A_[2]], [A_[0], A_[2], A_[3]]])
    def anneau(o, t, ray, k):                                                             # boucle autour d'un tube
        g = np.linspace(0, 2*np.pi, k + 1); x = uni(np.cross(t, d)); y = np.cross(t, x); H = np.cos(g)[:, None]*x + np.sin(g)[:, None]*y; ruban(o + H*(ray + ep/2), np.tile(t, (k+1, 1)), H, g*ray, False)
    X_ = np.array((1., 0, 0)); r0, r1 = .0212, .0050; anneau(a, ta, r0, 12); anneau(b, X_, r1, 8); w0, w1 = uni(ta - d*(ta @ d)), uni(X_ - d*(X_ @ d)); w1 = w1*(np.sign(w0 @ w1) or 1); s_ = np.linspace(r0, L - r1, 7); k = ((s_ - s_[0])/(s_[-1] - s_[0]))[:, None]; W = uni(w0*(1 - k) + w1*k)
    ruban(a + s_[:, None]*d, W, uni(np.cross(W, d)), s_, True)
    P, N, U = [np.array([[z[i] for z in t] for t in O], float) for i in range(3)]; M_ = np.array((-1., 1, 1)); P, N, U = np.concatenate([P, P*M_]), np.concatenate([N, N*M_]), np.concatenate([U, U]); f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); g = (f*N.sum(1)).sum(1) < 0; P[g], N[g], U[g] = P[g][:, ::-1], N[g][:, ::-1], U[g][:, ::-1]
    print('attache a l\'arceau, %d roue(s) : %.0f mm de sangle par cote, %d triangles' % (n, L*1000, len(P))); return [(PRE + 'tools', P, uni(N), U, U)]
def maillages():
    r, T = rampe(); return {PRE + 'tool_jack_forward': cric_avant(), PRE + 'spare_straps_high': sangles_hautes(), PRE + 'light_pod_stowed': r + [sangle_rampe(T)], **{PRE + 'light_pod_ties_%d' % n: attaches(n) for n in (0, 1, 2)}}
# ------------------------------------------------------------------ physique : architecture de la roue de secours et du sac d'outils deja dans le mod
B0 = {'beamPrecompression': 1, 'beamType': '|NORMAL', 'beamLongBound': 1, 'beamShortBound': 1}; CAISSE = ('r1rr', 'r1ll', 'r3rr', 'r3ll', 'r1')
ROUES = {'gravel': [('wheel_27a_15x7', (1.115, 1, 1)), ('tire_01j_15x7_26_L', (1.055, .995, .995))], 'asphalt': [('wheel_11a_18x8', (1., 1, 1)), ('tire_rally_tarmac_235_40_18', (1., 1., 1.))]}      # remplace par ce qui est vraiment monte (roues_montees)
def roues_montees(D):                                                                     # la roue de secours = la roue arriere gauche des configurations de ce dossier : meme jante, meme pneu, meme echelle
    import jb; P = jb.load_parts([os.path.join(R, 'Voiture du jeu'), D]); S = {}
    for sol in ('gravel', 'asphalt'):
        q = json.load(open(D + '/rally2_%s.pc' % sol, encoding='utf8'))['parts']; S[sol] = []
        for pre in ('wheel_R_', 'tire_R_'):
            k = next(v for c, v in q.items() if c.startswith(pre) and v); m = next(f for f in P[k]['flexbodies'][1:] if any('RL' in g for g in f[1])); e = m[3]['scale'] if len(m) > 3 else {}; S[sol].append((m[0], tuple(e.get(c, 1) for c in 'xyz')))
    return S
def paires(k): return [[a, b] for i, a in enumerate(k) for b in k[i+1:]]
def coffre(n, sol):                                                                       # n roues
    N = [['id', 'posX', 'posY', 'posZ']]; B = [['id1:', 'id2:'], dict(B0)]; F = [['mesh', '[group]:', 'nonFlexMaterials']]
    jy = 1.21 if n < 2 else 1.07; N += [{'group': ''}, {'collision': False}, {'selfCollision': False}, {'nodeWeight': CRIC}, ['cr2tj', .03, jy, .95]]; B += [{'beamSpring': 251000, 'beamDamp': 100}, {'beamDeform': 5000, 'beamStrength': 'FLT_MAX'}] + [['cr2tj', c] for c in ('r3rr', 'r3ll', 'rs1r', 'rs1l', 'rc1')]
    F.append([PRE + ('tool_jack' if n < 2 else 'tool_jack_forward'), ['vivace_rollcage', 'vivace_body']])
    if n:
        w = round((MASSE[sol] + SANGLES/n)/4, 4); N += [{'frictionCoef': .7}, {'nodeMaterial': '|NM_RUBBER'}, {'collision': True}, {'nodeWeight': w}]; W = []
        for i in range(n):
            y, z, g = CY + DY*i, round(ZR[sol] + DZ*i, 3), 'vivace_spare_rally2' + '_2'*i; k = ['spw%d' % (4*i + j) for j in (1, 2, 3, 4)]; W.append(k); N += [{'group': g}] + [[a, round(x, 3), round(y + d, 3), z] for a, (x, d) in zip(k, ((.30, 0), (0, .30), (-.30, 0), (0, -.30)))]
            F += [[m, [g], [], {'pos': {'x': 0, 'y': round(y, 3), 'z': z}, 'rot': {'x': 0, 'y': -90, 'z': 0}, 'scale': dict(zip('xyz', e))}] for m, e in ROUES[sol]]
        N.append({'group': ''}); B += [{'beamSpring': 300000, 'beamDamp': 60}, {'beamDeform': 20000, 'beamStrength': 'FLT_MAX'}] + [b for k in W for b in paires(k)] + [{'beamSpring': 250000, 'beamDamp': 120}, {'beamDeform': 9000, 'beamStrength': 60000}] + [[a, c] for a in W[0] for c in CAISSE]
        if n == 2: B += [{'beamSpring': 200000, 'beamDamp': 100}, {'beamDeform': 9000, 'beamStrength': 60000}] + [[a, b] for a in W[1] for b in W[0]] + [[a, c] for a in W[1] for c in ('r3rr', 'r3ll')]
        F.append([PRE + ('spare_straps' if n == 1 else 'spare_straps_high'), ['vivace_spare_rally2' + '_2'*(n - 1), 'vivace_body']])
    nom = 'Rally2 Boot: No Spare Wheel' if not n else 'Rally2 Boot: %d Spare Wheel%s (%s)' % (n, 's'*(n > 1), {'gravel': 'Gravel 7x15', 'asphalt': 'Asphalt 8x18'}[sol])
    return {'information': {'authors': 'Raceware', 'name': nom, 'value': 700 + 900*n}, 'slotType': 'vivace_trunk_load', 'slots2': [['name', 'allowTypes', 'denyTypes', 'default', 'description'], [PRE + 'boot_light_pod', [PRE + 'boot_light_pod_%d' % n], [], '', 'Light Pod Stowed in Boot']], 'flexbodies': F, 'nodes': N, 'beams': B}
def rangee(n):
    y, z = POSE[n]; g = PRE + 'light_pod_stowed'; k = ['cr2lp%d' % i for i in (1, 2, 3, 4)]
    N = [['id', 'posX', 'posY', 'posZ'], {'frictionCoef': .6}, {'nodeMaterial': '|NM_PLASTIC'}, {'collision': True}, {'selfCollision': False}, {'nodeWeight': round(RAMPE/4, 4)}, {'group': g}] + [[a, x, round(y + d, 3), round(z + h, 3)] for a, (x, d, h) in zip(k, ((-.29, .16, .05), (.29, .16, .05), (0, -.17, .03), (0, .08, .12)))] + [{'group': ''}]
    att = list(CAISSE)                                                                    # tenue par l'arceau et la caisse, comme en vrai, pas par la roue
    B = [['id1:', 'id2:'], dict(B0), {'beamSpring': 120000, 'beamDamp': 35}, {'beamDeform': 4000, 'beamStrength': 'FLT_MAX'}] + paires(k) + [{'beamSpring': 60000, 'beamDamp': 30}, {'beamDeform': 650, 'beamStrength': 1500}, {'breakGroup': g}] + [[a, b] for a in k for b in att] + [{'breakGroup': ''}]
    T = [['id1:', 'id2:', 'id3:'], {'dragCoef': 0}] + [[k[i] for i in t] for t in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0))]
    return {'information': {'authors': 'Raceware', 'name': 'Rally2 Light Pod in Boot', 'value': 0}, 'slotType': PRE + 'boot_light_pod_%d' % n, 'flexbodies': [['mesh', '[group]:', 'nonFlexMaterials'], [g, [g], [], {'pos': {'x': 0, 'y': y, 'z': z}, 'rot': {'x': 0, 'y': 0, 'z': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}], [PRE + 'light_pod_ties_%d' % n, [g, 'vivace_body']]], 'nodes': N, 'beams': B, 'triangles': T}
def pieces():                                                                             # une roue d'abord : montage.py prend la premiere piece de l'emplacement. Memes noms qu'avant : les .pc deja enregistres gardent leur roue
    P = {}
    for n in (1, 2):
        for s in ('gravel', 'asphalt'): P['vivace_spare_rally2_' + s if n == 1 else PRE + 'boot_2_spares_' + s] = coffre(n, s)
    P[PRE + 'boot_no_spare'] = coffre(0, 'gravel'); P.update({PRE + 'light_pod_in_boot_%d' % n: rangee(n) for n in (0, 1, 2)}); return P
def ecrire(P, f):
    L = ['{']
    for n, d in P.items():
        L.append('"%s": {' % n)
        for c, v in d.items(): L += ['    %s: [' % json.dumps(c)] + ['        %s,' % json.dumps(q) for q in v] + ['    ],'] if isinstance(v, list) else ['    %s: %s,' % (json.dumps(c), json.dumps(v))]
        L.append('},')
    open(f, 'w', encoding='utf8', newline='\n').write('\n'.join(L + ['}']) + '\n')
def fabrique():
    os.makedirs(OUT, exist_ok=True); import ext_dae_coffre as DAE; M = maillages(); np.savez('D:/rallye2_coffre/coffre.npz', **{'%s|%d|%s|%s' % (n, i, m, c): a.astype(np.float32) for n, l in M.items() for i, (m, *q) in enumerate(l) for c, a in zip('pnuv', q)})
    DAE.dae(M, OUT + '/%sboot.dae' % PRE); ecrire(pieces(), OUT + '/vivace_rally2_boot.jbeam')
    for n, l in M.items(): P = np.concatenate([q[1].reshape(-1, 3) for q in l]); print('%-36s %5d triangles  %s %s' % (n, len(P)//3, P.min(0).round(3), P.max(0).round(3)))
    for n, d in pieces().items(): print('%-34s %2d noeuds %3d poutres %6.2f kg' % (n, sum(isinstance(r, list) for r in d['nodes']) - 1, sum(isinstance(r, list) for r in d['beams']) - 1, poids(d)))
def poids(d):
    w = s = 0
    for r in d['nodes'][1:]:
        if isinstance(r, dict): w = r.get('nodeWeight', w)
        else: s += w
    return s
def oter(t, nom):                                                                         # retire une piece d'un fichier jbeam, texte du reste intact
    i = t.index('"%s"' % nom); j = t.index('{', i); n = 0
    for k in range(j, len(t)):
        n += (t[k] == '{') - (t[k] == '}')
        if not n: break
    e = re.match(r'\s*,?[ \t]*\n?', t[k+1:]).end(); return t[:i] + t[k+1+e:]
def brancher(D):
    assert os.path.normcase(os.path.abspath(D)) != os.path.normcase(os.path.abspath(R + '/Mod/cherrier_rally2/vehicles/vivace')) or '--mod' in sys.argv, 'Mod/ : seulement avec --mod, apres accord'
    f = D + '/vivace_rally2_body.jbeam'; t = open(f, encoding='utf8').read()
    for n in ('vivace_spare_rally2_gravel', 'vivace_spare_rally2_asphalt'):
        if '"%s"' % n in t: t = oter(t, n)
    open(f, 'w', encoding='utf8', newline='\n').write(t); f = D + '/vivace_rally2_cockpit.jbeam'; t = open(f, encoding='utf8').read()
    t = re.sub(r'[ \t]*\["%s(?:tool_jack|spare_straps)",.*\n' % PRE, '', t); t = re.sub(r'[ \t]*\{"nodeWeight": 3\.5\},\n[ \t]*\["cr2tj", [\d., ]+\],\n', '', t); t = re.sub(r'[ \t]*\["cr2tj", "\w+"\],\n', '', t); assert 'cr2tj' not in t; open(f, 'w', encoding='utf8', newline='\n').write(t)
    for q in os.listdir(OUT): shutil.copyfile(OUT + '/' + q, D + '/' + q)
    ROUES.update(roues_montees(D)); ecrire(pieces(), D + '/vivace_rally2_boot.jbeam'); print('roues de secours :', ROUES)
    assert os.path.exists(D + '/%slamps.materials.json' % PRE), 'copier d\'abord 3D/montage_rampe : la rampe rangee utilise ses matieres'; print('branche dans', D)
def roues(D): ROUES.update(roues_montees(D)); ecrire(pieces(), D + '/vivace_rally2_boot.jbeam'); print('roues de secours :', ROUES)          # a relancer apres tout changement de jante ou de pneu
if __name__ == '__main__': {'brancher': brancher, 'roues': roues}[sys.argv[1]](sys.argv[2]) if len(sys.argv) > 2 else fabrique()
