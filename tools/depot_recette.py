# Depot public : ecrit la recette qui refait, chez le joueur, les fichiers tires du jeu a partir de SA copie de BeamNG.   python Outils/depot_recette.py <mod assemble> <depot>
# Rien du jeu n'est ecrit dans la recette : seulement des renvois (fichier du jeu, position) et nos propres valeurs. install.ps1 la relit.
import sys, os, re, glob, json, zipfile, hashlib, collections, numpy as np
import itertools
class Voisin:                                                                             # point le plus proche a moins de tol, par cases
    def __init__(s, A, tol):
        s.A, s.e = A, 2*tol; s.d = collections.defaultdict(list); [s.d[tuple(k)].append(i) for i, k in enumerate(np.floor(A/s.e).astype(np.int64).tolist())]
    def query(s, X):
        D, J = np.full(len(X), 9.), np.zeros(len(X), int); bas = np.floor(X/s.e - .5).astype(np.int64).tolist()
        for j, b in enumerate(bas):
            l = [i for o in itertools.product((0, 1), repeat=len(b)) for i in s.d.get(tuple(p + q for p, q in zip(b, o)), ())[:200]]
            if l: e = np.linalg.norm(s.A[l] - X[j], axis=1); m = int(e.argmin()); D[j], J[j] = e[m], l[m]
        return D, J
M, G = [p.replace('\\', '/').rstrip('/') + '/' for p in sys.argv[1:3]]; V = 'vehicles/vivace/'; Z = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/vivace.zip'); ZC = zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/common.zip')
JET = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|[\[\]{}:]|[^\s,\[\]{}:"/]+|/', re.S); US = '\x1f'; N = 8
def jetons(t): return [x for x in JET.findall(t) if not x.startswith(('//', '/*'))]
def cle(x):
    if x[0] in '"[]{}:': return x
    try: return float(x)
    except ValueError: return x
src, out = [], []; num = {}
def source(z, n):
    if (z, n) not in num: d = (Z if z == 'vivace.zip' else ZC).read(n); num[z, n] = len(num); src.append('S\t%s\t%s\t%s' % (z, n, hashlib.sha1(d).hexdigest()))
    return num[z, n]
off = [('vivace.zip', n) for n in Z.namelist() if n.endswith('.jbeam') or re.search(r'vivace/info[^/]*\.json$', n)]
com = {os.path.basename(f) for f in glob.glob('Voiture du jeu/common_jbeam/**/*.jbeam', recursive=True)}; off += [('common.zip', n) for n in ZC.namelist() if os.path.basename(n) in com and n.endswith('.jbeam')]
T = [[cle(x) for x in jetons((Z if z == 'vivace.zip' else ZC).read(n).decode('utf8', 'replace'))] for z, n in off]; I = collections.defaultdict(list)
for i, t in enumerate(T):
    for k in range(len(t) - N + 1):
        l = I[hash(tuple(t[k:k + N]))]
        if len(l) < 24: l.append((i, k))
print(len(off), 'fichiers du jeu,', sum(map(len, T)), 'jetons', flush=True)
for f in sorted(glob.glob(M + V + '*.jbeam') + glob.glob(M + V + 'info_*.json')):
    t = jetons(open(f, encoding='utf8').read()); c = [cle(x) for x in t]; out.append('J\t' + V + os.path.basename(f)); k = pris = 0; lit = []
    while k < len(t):
        b = (0, 0, 0)
        for i, p in I.get(hash(tuple(c[k:k + N])), ()) if k + N <= len(t) else ():
            n = 0; s = T[i]
            while k + n < len(c) and p + n < len(s) and c[k + n] == s[p + n]: n += 1
            b = max(b, (n, i, p))
        if b[0] >= N:
            if lit: out.append('L\t' + US.join(lit)); lit = []
            out.append('C\t%d\t%d\t%d' % (source(*off[b[1]]), b[2], b[0])); k += b[0]; pris += b[0]
        else: lit.append(t[k]); k += 1
    if lit: out.append('L\t' + US.join(lit))
    print('%-38s %6d jetons, %3d %% pris dans le jeu' % (os.path.basename(f), len(t), 100*pris/len(t)))
# --- modeles : points, normales et UV renvoyes a ceux du jeu, avec l'ecart en entiers
FA = re.compile(r'(<float_array[^>]*>)([^<]*)(</float_array>\s*<technique_common>\s*<accessor[^>]*stride="(\d)")')
P = {2: [], 3: []}
for n in sorted(n for n in Z.namelist() if n.endswith('.dae') and '/ardente' not in n and 'tograc' not in n):
    deb = {k: sum(len(a) for a in P[k]) for k in P}; t = Z.read(n).decode('utf8', 'replace'); vu = 0
    for _, a, _, s in FA.findall(t):
        if s in '23' and a.strip(): P[int(s)].append(np.array(a.split(), float).reshape(-1, int(s))); vu = 1
    if vu: out.append('D\t%d' % source('vivace.zip', n))
A = {k: np.concatenate(v) for k, v in P.items()}; KD = {}
for k in A: tol_ = .0006 if k == 3 else .0004; KD[k] = [Voisin(A[k], tol_)] + ([Voisin(A[k]*[-1, 1, 1], tol_)] if k == 3 else [])
for f, quoi in (('cherrier_rally2_panels.dae', None), ('cherrier_rally2_lamps.dae', 'cherrier_rally2_bumper_F_ducted')):
    t = open(M + V + f, encoding='utf8').read(); arr = []; nb = [0, 0]
    def un(m):
        k = int(m.group(4)); X = np.array(m.group(2).split(), float).reshape(-1, k); tol = .0006 if k == 3 else .0004; L = []
        q = [d.query(X) for d in KD[k]]; w = np.argmin([x[0] for x in q], 0)
        for j, x in enumerate(X):
            d, i = q[w[j]][0][j], q[w[j]][1][j]
            if d <= tol: r = np.rint((x - A[k][i]*([-1, 1, 1] if w[j] else 1))*1e5).astype(int); L.append('%s%d,%s' % ('m' if w[j] else 'r', i, ','.join(map(str, r)))); nb[0] += 1
            else: L.append(','.join(('%.5f' % v).rstrip('0').rstrip('.') for v in x)); nb[1] += 1
        arr.append('A\t%d\t%s' % (k, ' '.join(L))); return m.group(1) + '@@%d@@' % (len(arr) - 1) + m.group(3)
    def geo(m): return FA.sub(un, m.group(0)) if quoi is None or quoi in m.group(0)[:200] else m.group(0)
    t = re.sub(r'<geometry .*?</geometry>', geo, t, flags=re.S); os.makedirs(G + 'installer', exist_ok=True); open(G + 'installer/' + f + '.template', 'w', encoding='utf8', newline='\n').write(t); out += ['M\t' + V + f + '\t' + f + '.template'] + arr; print(f, nb[0], 'valeurs renvoyees au jeu,', nb[1], 'a nous')
for a, b in (('asphalt_SQ.jpg', 'rally2_asphalt.jpg'), ('gravel_SQ.jpg', 'rally2_gravel.jpg')):
    if Z.read(V + a) == open(M + V + b, 'rb').read(): out.append('B\t%d\t%s' % (source('vivace.zip', V + a), V + b))      # vignette provisoire du jeu, copiee chez le joueur
open(G + 'installer/recipe.txt', 'w', encoding='utf8', newline='\n').write('\n'.join(src + out) + '\n'); print(len(src), 'fichiers du jeu utiles ; recette', round(os.path.getsize(G + 'installer/recipe.txt')/1e6, 2), 'Mo')
