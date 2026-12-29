# Numeros sur les vitres et autocollants de securite (le pilote d'essai, 29/12/2026). Une case « Numbers & Safety Decals » dans la carrosserie. Pose sur une version assemblee, jamais sur Mod/.
#   python Outils/autocollants_lots.py <vivace assemble>
# Eclair et E sur le capot, contre leurs tirettes (le pilote d'essai, 29/12/2026) : tirettes et zones dans securite_lots.py, a bouger ensemble.
# Pas de plaques de rallye : retirees a sa demande (gardees dans Outils/essais/autocollants_avec_plaques_1229.py). Un numero par livree : 9 pour l'usine, 99 pour la Raceware, choix du pilote d'essai ; les autres sont libres.
# Regles : FIA annexe J, art. 253 (coupe-circuit : eclair rouge dans un triangle bleu borde de blanc, 12 cm au moins ; extincteur : E rouge dans un rond blanc borde de rouge, 10 cm au moins ; remorquage signale).
# Numeros : reglement sportif WRC 2025, art. 27.3 et 27.4, lu le 29/12/2026 : orange fluo PMS 804, 20 cm de haut et trait de 25 mm sur les vitres arriere, a cote des noms ; 14 cm sur la lunette. Pose a cheval sur la petite vitre et la carrosserie, comme la Toyota no 23 (References/rally2_photos/toyota_02.jpg), demande du pilote d'essai. Pas de numero de pare-brise : absent du reglement.
import os, sys, json, glob, contextlib, io, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
PRE = 'cherrier_rally2_'; N = PRE + 'decals'; NB = PRE + 'numbers'; NUMEROS = {'works': '9', 'raceware': '99', 'oilex': '34', 'blastr': '77', 'unlimited': '7'}
W, H = 1024, 512; K = 2.6; SS = 2; NL, NH = .250, .210; HR = .147; YN = 1.092; uni = lambda v: np.asarray(v, float)/np.linalg.norm(v); OR = (255, 128, 30)
CASES = {'E': (0, 0, 105, 105), 'eclair': (108, 0, 130, 116), 'remorque': (241, 0, 105, 60), 'rouge': (241, 66, 30, 30), 'gris': (274, 66, 30, 30), 'noir': (307, 66, 30, 30)}        # en mm sur la planche
COUL = lambda c: ((CASES[c][0] + 15)*K/W, 1 - (CASES[c][1] + 15)*K/H)                    # couleur unie, pour les tirettes et l'installation d'extincteur (securite_lots.py)
def police(n, h): f = ImageFont.truetype(n, 1000); return ImageFont.truetype(n, max(8, round(h*K*SS*1000/-f.getbbox('H', anchor='ls')[1])))
def salit(co, al, w, h, g):
    al = al.resize((w, h), Image.BOX); c = np.asarray(co.resize((w, h), Image.BOX), np.float32); r = np.random.default_rng(g); f = lambda n: np.asarray(Image.fromarray(r.normal(size=(h//n + 3, w//n + 3)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    sale = np.clip(.035 + .025*f(120) + .012*f(10), 0, .16)[..., None]; c = c*(1 - sale) + np.array((122, 112, 98))*sale; return Image.fromarray(np.uint8(np.clip(c + .5, 0, 255))), al
def dessin():
    co, al = Image.new('RGB', (W*SS, H*SS), (235, 235, 232)), Image.new('L', (W*SS, H*SS), 0); d, a = ImageDraw.Draw(co), ImageDraw.Draw(al)
    P = lambda c: (lambda x, y: ((CASES[c][0] + x)*K*SS, (CASES[c][1] + y)*K*SS)); L = lambda c, *q: [P(c)(*v) for v in q]
    def txt(c, x, y, t, h, f, col, an): d.text(P(c)(x, y), t, font=police(f, h), fill=col, anchor=an)
    for c, k in (('rouge', (190, 16, 24)), ('gris', (150, 152, 154)), ('noir', (24, 24, 26))): d.rectangle([*P(c)(0, 0), *P(c)(30, 30)], fill=k); a.rectangle([*P(c)(0, 0), *P(c)(30, 30)], fill=255)
    a.ellipse([*P('E')(1, 1), *P('E')(104, 104)], fill=255); d.ellipse([*P('E')(0, 0), *P('E')(105, 105)], fill=(200, 16, 26)); d.ellipse([*P('E')(9, 9), *P('E')(96, 96)], fill=(242, 242, 240)); txt('E', 53, 80, 'E', 55, 'arialbd.ttf', (200, 16, 26), 'ms')
    T = lambda m: L('eclair', (65, 2 + 2*m), (128 - 1.75*m, 113 - m), (2 + 1.75*m, 113 - m)); a.polygon(T(0), fill=255); d.polygon(T(-2), fill=(242, 242, 240)); d.polygon(T(6), fill=(18, 70, 160)); d.polygon(L('eclair', (71, 33), (45, 77), (62, 77), (52, 102), (86, 64), (68, 64), (80, 33)), fill=(222, 24, 30))
    a.polygon(L('remorque', (2, 14), (68, 14), (68, 1), (104, 30), (68, 59), (68, 46), (2, 46)), fill=255); d.rectangle([*P('remorque')(0, 0), *P('remorque')(105, 60)], fill=(204, 18, 28)); txt('remorque', 42, 39, 'TOW', 18, 'arialbd.ttf', (242, 242, 240), 'ms')
    return salit(co, al, W, H, 7)
def numero(n):                                                                             # Arial Narrow gras resserre et aminci : trait de 25 mm pour 200 mm de haut
    k = 6; h = round(NH*1000)*k; w = round(NL*1000)*k; F = ImageFont.truetype('ARIALNB.TTF', 1700); L = []; e = 3.2*k
    for c in n:
        b = F.getbbox(c, anchor='ls'); g = Image.new('L', (b[2] - b[0] + 40, b[3] - b[1] + 40), 0); ImageDraw.Draw(g).text((20 - b[0], 20 - b[1]), c, font=F, fill=255, anchor='ls'); g = g.resize((round(g.width*.90*200*k/(b[3] - b[1])), round(g.height*200*k/(b[3] - b[1]))), Image.LANCZOS)
        g = g.filter(ImageFilter.MinFilter(2*int(e) + 1)); g = g.crop(g.point(lambda v: 255*(v > 127)).getbbox()); L.append(g.resize((round(g.width*200*k/g.height), 200*k), Image.LANCZOS))
    al = Image.new('L', (w, h), 0); x = (w - sum(g.width for g in L) - 9*k*(len(L) - 1))//2
    for g in L: al.paste(g, (x, (h - g.height)//2)); x += g.width + 9*k
    return salit(Image.new('RGB', al.size, OR), al, 512, 512, 3)      # cotes en puissances de deux, sinon le jeu refuse l'image (« Import failed », 29/12/2026)
def film(T, NN, c, o, u, v, n, w, h, prof=.05, jeu=.0012, cos=.35):
    """triangles du panneau decoupes au rectangle de l'autocollant, 1,2 mm plus loin"""
    from elargisseur_porte import coupe; o, u, v, n = np.asarray(o, float), uni(u), uni(v), uni(n); q = T - o; k = (abs(q @ u).min(1) < 9) & ((NN @ n).mean(1) > cos) & (abs(q @ n).min(1) < prof)
    S = np.concatenate((T, NN), 2)[k]
    for d, m in ((u, w/2), (-u, w/2), (v, h/2), (-v, h/2)):
        if len(S): S = coupe(S, (S[..., :3] - o) @ d - m)[0]
    if not len(S): raise SystemExit('rien sous ' + c)
    g = np.linalg.norm(np.cross(S[:, 1, :3] - S[:, 0, :3], S[:, 2, :3] - S[:, 0, :3]), axis=1) > 1e-8; S = S[g]; P, M = S[..., :3], S[..., 3:]; M = M/np.linalg.norm(M, axis=2, keepdims=True); q = P - o
    if c == 'numero': U = np.stack((.5 + q @ u/w, .5 + q @ v/h), -1); return [P + M*jeu, M, U, U]
    x, y, a, b = CASES[c]; U = np.stack(((x + a*(.5 + q @ u/w))*K/W, 1 - (y + b*(.5 - q @ v/h))*K/H), -1); return [P + M*jeu, M, U, U]
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import voir_jeu as G, ext_export as X; D = G.daes(V); g = {}; S = {}
    def hote(n, m): q = next(d for d in D if n in d.n).lit(n)[m]; return q[0], q[1]
    def sur(n, m, o, ax):                                                                  # point et normale du panneau la ou le rayon arrive
        P, M = hote(n, m); i, j = [k for k in range(3) if k != ax]; a = P[:, :, [i, j]]; e, f = a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]; d = e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]; ok = abs(d) > 1e-10; d = np.where(ok, d, 1); p = np.array((o[i], o[j])) - a[:, 0]; u = (p[:, 0]*f[:, 1] - p[:, 1]*f[:, 0])/d; v = (e[:, 0]*p[:, 1] - e[:, 1]*p[:, 0])/d; k = np.flatnonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1)); sg = np.sign(o[ax]); t = P[k, 0] + u[k, None]*(P[k, 1] - P[k, 0]) + v[k, None]*(P[k, 2] - P[k, 0]); b = np.argmax(t[:, ax]*sg); return t[b], uni(M[k[b]].mean(0))
    def colle(nom, n, m, c, o, ax, w, h, droite, dec=0):
        p, nn = sur(n, m, o, ax); r = uni(np.asarray(droite, float) - nn*(nn @ np.asarray(droite, float))); hv = np.cross(nn, r); hv = -hv if hv[2] < -.1 else hv; P, M = hote(n, m); S.setdefault(nom, []).append(film(P, M, c, p + r*dec, r, hv, nn, w, h)); g[nom] = n; return p, nn
    for c, s in (('L', 1), ('R', -1)):                                                     # grand numero derriere les noms, projete d'un seul bloc sur la petite vitre, le cadre de porte et la caisse
        H_ = ['cherrier_rally2_window_R%s_rear' % c, 'cherrier_rally2_door_R' + c, 'cherrier_rally2_quarterpanels', 'vivace_sideglass_R' + c]; o, n0 = sur(H_[0], 'cherrier_rally2_window', (s*3, 1.035, 1.180), 0); o = o + (0, YN - 1.035, 0); n0 = uni((n0[0], 0, n0[2])); r = np.array((0., s, 0.)); hv = np.cross(n0, r); hv = -hv if hv[2] < 0 else hv
        T = {h_: [np.concatenate(z) for z in zip(*[q[:2] for q in next(d for d in D if h_ in d.n).lit(h_).values()])] for h_ in H_}; A = np.concatenate([v[0][(v[1] @ n0).mean(1) > .2] for v in T.values()]); ax, ay, an = (A - o) @ r, (A - o) @ hv, (A - o) @ n0
        def cache(P):                                                                      # hauteur du panneau le plus dehors au-dessus de chaque point
            x, y, z = (P - o) @ r, (P - o) @ hv, (P - o) @ n0; z1 = np.full(len(x), -9.); d = (ax[:, 1] - ax[:, 0])*(ay[:, 2] - ay[:, 0]) - (ax[:, 2] - ax[:, 0])*(ay[:, 1] - ay[:, 0]); k = np.flatnonzero(abs(d) > 1e-10)
            for i in range(len(x)): u = ((x[i] - ax[k, 0])*(ay[k, 2] - ay[k, 0]) - (ax[k, 2] - ax[k, 0])*(y[i] - ay[k, 0]))/d[k]; v = ((ax[k, 1] - ax[k, 0])*(y[i] - ay[k, 0]) - (x[i] - ax[k, 0])*(ay[k, 1] - ay[k, 0]))/d[k]; m = (u >= 0) & (v >= 0) & (u + v <= 1); z1[i] = (an[k, 0] + u*(an[k, 1] - an[k, 0]) + v*(an[k, 2] - an[k, 0]))[m].max() if m.any() else -9
            return z1 - z > .004
        for i, h_ in enumerate(H_):
            try: q = film(*T[h_], 'numero', o, r, hv, n0, NL, NH, prof=.12, cos=.2)
            except SystemExit: continue
            vu_ = ~cache(q[0].mean(1)); q = [z[vu_] for z in q]
            if len(q[0]): nom = N + '_side_%s%d' % (c, i); S[nom] = [q]; g[nom] = h_
    colle(N + '_rear_screen', 'vivace_tailgateglass', 'vivace_glass', 'numero', (-.38, 1.69, 3), 2, NL*HR/NH, HR, (-1, 0, 0))
    F = 'cherrier_rally2_hood'; colle(N + '_safety_F', F, 'vivace', 'eclair', (.262, -1.276, 3), 2, .130, .116, (1, 0, 0)); colle(N + '_safety_F', F, 'vivace', 'E', (.490, -1.204, 3), 2, .105, .105, (1, 0, 0)); colle(N + '_safety_R', 'cherrier_rally2_bumper_R', 'vivace', 'remorque', (-.575, 3, .405), 1, .105, .060, (0, 0, -1))                    # la fleche montre l'anneau, juste dessous
    MA = lambda n: N if 'safety' in n else NB; M = {n: {MA(n): [np.concatenate(z) for z in zip(*q)]} for n, q in S.items()}
    with contextlib.redirect_stdout(io.StringIO()): X.dae(M, V + '/' + N + '.dae')
    A = '/vehicles/vivace/'; J = {}
    def matiere(n, f, im): im[0].save(V + '/%s_b.color.png' % f); im[1].save(V + '/%s_o.data.png' % f); J[n] = {'name': n, 'mapTo': n, 'class': 'Material', 'Stages': [{'baseColorMap': A + f + '_b.color.png', 'opacityMap': A + f + '_o.data.png', 'metallicFactor': 0, 'roughnessFactor': .4}, {}, {}, {}], 'castShadows': False, 'alphaTest': True, 'alphaRef': 110, 'dynamicCubemap': True, 'translucentBlendOp': 'None', 'materialTag0': 'beamng', 'materialTag1': 'vehicle', 'version': 1.5}
    matiere(N, N, dessin()); matiere(NB, NB + '_works', numero(NUMEROS['works']))         # sans livree a nous : le 9
    for l, n in NUMEROS.items(): matiere(NB + '.skin.' + PRE + l, NB + '_' + l, numero(n))
    json.dump(J, open(V + '/%s.materials.json' % N, 'w', newline='\n'), indent=1)
    import choc_compare as KC; R = {**jb.load_parts([KC.OFF]), **jb.load_parts([V])}; gr = {}                                                         # chaque film suit les memes points que son panneau
    for n, ho in g.items(): gr[n] = next(r[1] for p in R.values() for r in (p.get('flexbodies') or [])[1:] if isinstance(r, list) and r[0] in (ho, ho.replace('_main', '')))
    for q in glob.glob(V + '/*.jbeam'):
        D_ = jb.parse(open(q, encoding='utf8').read())
        if 'vivace_body_rally2' in D_:
            p = D_['vivace_body_rally2']; k = 'slots2' if 'slots2' in p else 'slots'; e = p[k][0]; l = {'type': N, 'name': N, 'default': N, 'description': 'Numbers & Safety Decals', 'allowTypes': [N], 'denyTypes': []}; p[k] = [r for r in p[k] if not (isinstance(r, list) and N in r)]; p[k].append([l[x] for x in e]); ecrire(q, D_); break
    else: raise SystemExit('carrosserie introuvable')
    ecrire(V + '/vivace_rally2_decals.jbeam', {N: {'information': {'authors': 'Cherrier Rally2', 'name': 'Numbers & Safety Decals', 'value': 60}, 'slotType': N, 'flexbodies': [['mesh', '[group]:', 'nonFlexMaterials']] + [[n, gr[n]] for n in S]}})
    for n, q in M.items(): print('  %-42s %4d triangles  %s' % (n, len(next(iter(q.values()))[0]), gr[n]))
    print('autocollants poses :', sum(len(next(iter(q.values()))[0]) for q in M.values()), 'triangles')
if __name__ == '__main__': poser(sys.argv[1])
