# Arriere de la voiture : barre de harnais physique, cric, sangles cassables. Pose par envoi_complet.py apres coffre_options.brancher, ou a la main sur une version assemblee.   python Outils/arriere_lots.py <dossier vivace assemble>      jamais sur Mod/
# Origine : essai du pilote d'essai du 29/12/2026 (arceau qui se tord a l'arriere, sangles qui ne cassent pas). Mesures : Outils/arriere_essai.py.
# Cause : les anneaux du milieu de la jambe arriere et la barre de harnais s'accrochaient au haut d'amortisseur (rs1) et au passage de roue ; la roue enfoncee les tirait dehors. Le reglage des anneaux (arceau_ancrage.py) ne contenait aucun choc arriere.
import os, sys, re, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
BARRE = 'cherrier_rally2_harness_bar'; HB = {'cr2hr': (-.460, 1.165, .868), 'cr2hl': (.460, 1.165, .868)}
def lire(q): return jb.parse(open(q, encoding='utf8').read())
def arceau(D):
    # Deux points la ou se rejoignent jambe arriere, barre de harnais, tube lateral et diagonale. 4 kg chacun, pris sur les 34 du point central : le poids de l'arceau ne change pas.
    d = D['vivace_rollcage_works_rally2']; N, B = d['nodes'], d['beams']; assert not any(isinstance(r, list) and r[0] == 'cr2hl' for r in N), 'deja pose'
    k = next(i for i, r in enumerate(N) if isinstance(r, dict) and r.get('nodeWeight') == 34); N[k]['nodeWeight'] = 26
    j = next(i for i, r in enumerate(N) if isinstance(r, list) and r[0] == 'rc1') + 1; N[j:j] = [{'nodeWeight': 4}, {'group': ['vivace_rollcage', BARRE]}, {'collision': False}, {'selfCollision': False}] + [[n, *p] for n, p in HB.items()] + [{'collision': True}, {'selfCollision': True}]
    j = next(i for i, r in enumerate(B) if isinstance(r, dict) and r.get('optional') is True) + 1; L = []
    for s in 'lr':
        n = 'cr2h' + s; L += [[n, 'rf2' + s], [n, 'r3' + 2*s], [n, 'f9' + s], [n, 'p4' + s], [n, 'rf2'], [n, 'rc1']]        # les vrais tubes : jambe en haut, jambe en bas, pied, lateral, diagonale, croix
    B[j:j] = L + [['cr2hl', 'cr2hr']]
def anneau_glisse(V):
    # Un anneau restait au milieu d'une jambe droite (y = 0,90) et la pincait de 20 mm a 80 km/h : il glisse le long du tube vers le haut, pres du point du toit. Aucun triangle change.
    import arceau_modele as AM
    f = V + '/cherrier_rally2_cage.dae'; t = open(f, encoding='utf8').read(); g = re.search(r'<node\b[^>]*name="cherrier_rally2_cage"[^>]*>(.*?)</node>', t, re.S)[1]; g = re.search(r'instance_geometry url="#([^"]+)"', g)[1]; a = t.index('<geometry id="%s"' % g); b = t.index('</geometry>', a); G = t[a:b]
    sid = re.search(r'<input semantic="POSITION" source="#([^"]+)"', G)[1]; m = re.search(r'(<source id="%s".*?<float_array[^>]*>)([^<]*)' % re.escape(sid), G, re.S); P = np.array(m[2].split(), float).reshape(-1, 3); n = 0
    for s in (1, -1):
        C = AM.axe(AM.AX['arriere'])*(s, 1, 1); i, j = (int(np.abs(C[:, 1] - y).argmin()) for y in (.90, .60)); u = C[i+1] - C[i-1]; u /= np.linalg.norm(u); d = P - C[i]; k = (np.abs(d @ u) < .012) & (np.linalg.norm(d, axis=1) < .030); P[k] += C[j] - C[i]; n += k.sum()
    assert n >= 24, n; open(f, 'w', encoding='utf8', newline='\n').write(t[:a] + G.replace(m[0], m[1] + ' '.join('%.6g' % v for v in P.ravel())) + t[b:]); print('arriere : anneau du milieu des jambes deplace,', n, 'points')
# ---------------------------------------------------------------- sangles : trois brins, chacun casse seul, comme les sangles de chargement du jeu (flatbed_load_coil_chains.jbeam : la matiere devient "invis"). Aucun point physique de plus.
SG = 'cherrier_rally2_strap'; TENUE = dict(pli=20000, casse=5000)                      # par poutre (arriere_essai.py). Pli au-dessus de la casse, comme les sangles du jeu : du tissu casse net, et le jeu cache la sangle des qu'une de ses poutres plie
def lit_dae(f, nom):                                                                      # triangles deplies : positions, normales, uv, matiere
    t = open(f, encoding='utf8').read(); g = re.search(r'<node\b[^>]*\bname="%s"[^>]*>(.*?)</node>' % nom, t, re.S)[1]; assert '<matrix' not in g or np.allclose(np.array(re.search(r'<matrix[^>]*>([^<]*)', g)[1].split(), float).reshape(4, 4), np.eye(4)), nom
    g = re.search(r'instance_geometry url="#([^"]+)"', g)[1]; b = t[t.index('<geometry id="%s"' % g):]; b = b[:b.index('</geometry>')]
    def src(i):
        x = re.search(r'<source id="%s".*?<float_array[^>]*>([^<]*).*?stride="(\d+)"' % re.escape(i), b, re.S); return np.array(x[1].split(), float).reshape(-1, int(x[2]))
    pos = src(re.search(r'<input semantic="POSITION" source="#([^"]+)"', b)[1]); o = {}
    for x in re.finditer(r'<triangles\b.*?</triangles>', b, re.S):
        I_ = [(re.search(r'semantic="(\w+)"', i)[1], re.search(r'source="#([^"]+)"', i)[1], int(re.search(r'offset="(\d+)"', i)[1])) for i in re.findall(r'<input[^>]*>', x[0])]; q = np.array(re.search(r'<p>([^<]*)', x[0])[1].split(), int).reshape(-1, 3, max(i[2] for i in I_) + 1); uv = [i for i in I_ if i[0] == 'TEXCOORD']
        o[re.search(r'material="([^"]+)"', x[0])[1].replace('-material', '')] = [pos[q[:, :, next(i[2] for i in I_ if i[0] == 'VERTEX')]]] + [src(i[1])[q[:, :, i[2]]] for i in I_ if i[0] == 'NORMAL'] + [src(i[1])[q[:, :, i[2]]] for i in (uv + uv)[:2]]
    return o
def morceaux(P):                                                                          # numero de morceau de chaque triangle
    _, w = np.unique(P.reshape(-1, 3).round(4), axis=0, return_inverse=True); w = w.ravel().reshape(-1, 3); p = np.arange(w.max() + 1)
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for a, b, c in w: p[r(a)] = r(b); p[r(b)] = r(c)
    return np.array([r(i) for i in w[:, 0]])
def modele_sangles(V):
    import ext_export as X
    M = {}
    for f, nom, suf in (('cockpit', 'cherrier_rally2_spare_straps', ''), ('boot', 'cherrier_rally2_spare_straps_high', '_high')):
        (mat, q), = lit_dae(V + '/cherrier_rally2_%s.dae' % f, nom).items(); K = morceaux(q[0]); w = np.zeros(len(K), int)
        for k in np.unique(K):
            c = q[0][K == k].reshape(-1, 3); m = c.mean(0) - (0, 1.42, 0); r = np.hypot(*(c[:, :2] - (0, 1.42)).T); w[K == k] = 0 if r.min() > .40 and c[:, 2].max() < .63 else 3 if np.ptp(c[:, 0]) < .062 and abs(m[0]) < .03 else 1 if m[0] > 0 else 2        # 0 anneaux du plancher, 1 avant gauche, 2 avant droit, 3 arriere et anneau central
        n = [int((w == k).sum()) for k in range(4)]; assert min(n) > 20, n; print('arriere : sangles%s, triangles anneaux/gauche/droit/arriere' % suf, n)
        for k, a in enumerate(('_eyes', '_L', '_R', '_B')): M[SG + a + suf] = {mat: [x[w == k] for x in q]}
    X.dae(M, V + '/%ss.dae' % SG); return mat
def coffre(D, mat):
    n = 0
    for nom, p in D.items():
        fb = p.get('flexbodies', []); i = next((i for i, r in enumerate(fb) if isinstance(r, list) and r[0].startswith('cherrier_rally2_spare_straps')), None)
        for r in fb:
            if isinstance(r, list) and r[0].startswith('cherrier_rally2_tool_jack'): r[1] = [BARRE]                 # le cric est boulonne sur la barre : il la suit d'un bloc
        N, B = p.get('nodes', []), p.get('beams', []); j = next((j for j, r in enumerate(N) if isinstance(r, list) and r[0] == 'cr2tj'), None)
        if j is not None:
            N[j:j+1] = [{'group': BARRE}, N[j], {'group': ''}]; k = next(k for k, r in enumerate(B) if isinstance(r, list) and r[0] == 'cr2tj'); B[:] = [r for r in B if not (isinstance(r, list) and r[0] == 'cr2tj')]; B[k:k] = [['cr2tj', q] for q in ('cr2hl', 'cr2hr', 'rc1', 'r3ll', 'r3rr', 'f9l', 'f9r')]
        if i is None: continue
        if not any(isinstance(r, list) and r[0] == 'spw1' for r in N): fb.pop(i); print('arriere : sangles en double retirees de', nom); continue      # copie arrivee avec le reservoir, 8 cm trop haut
        suf = '_high' if fb[i][0].endswith('_high') else ''; g = fb[i][1]; L = [[SG + '_eyes' + suf, ['vivace_body']]]
        for a in 'LRB': L += [{'deformGroup': 'cr2_strap_' + a, 'deformMaterialBase': mat, 'deformMaterialDamaged': 'invis'}, [SG + '_%s%s' % (a, suf), g]]
        fb[i:i+1] = L + [{'deformGroup': '', 'deformMaterialBase': '', 'deformMaterialDamaged': ''}]
        sol = [k for k, r in enumerate(B) if isinstance(r, dict) and r.get('beamStrength') == 60000]; assert sol
        for k in sol: B[k].update(beamDeform=TENUE['pli'], beamStrength=TENUE['casse'])
        o = []; cote = {'spw1': 'L', 'spw2': 'B', 'spw3': 'R', 'spw5': 'L', 'spw6': 'B', 'spw7': 'R'}; vu = None
        for k, r in enumerate(B):
            if k > sol[0] and isinstance(r, list):
                a = cote.get(r[0]) or ('L' if r[1].endswith('l') else 'R')
                if a != vu: o.append({'breakGroup': 'cr2_strap_' + a, 'deformGroup': 'cr2_strap_' + a}); vu = a
            o.append(r)
        p['beams'] = o + [{'breakGroup': '', 'deformGroup': ''}]; n += 1
    return n
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    q = V + '/vivace_rally2_cage.jbeam'; D = lire(q); arceau(D); ecrire(q, D); anneau_glisse(V); mat = modele_sangles(V)
    for q in glob.glob(V + '/*.jbeam'):
        t = open(q, encoding='utf8').read()
        if any(x in t for x in ('spare_straps', 'cr2tj', 'cherrier_rally2_tool_jack')): D = lire(q); n = coffre(D, mat); ecrire(q, D); print('arriere :', os.path.basename(q), n, 'coffres')
if __name__ == '__main__': poser(sys.argv[1])
