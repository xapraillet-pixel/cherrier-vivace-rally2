# Compare la voiture refaite par l'installateur a la version assemblee.   python Outils/depot_verif.py <refaite> <assemblee>
import sys, os, re, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jb
A, B = [{os.path.relpath(os.path.join(d, f), r).replace('\\', '/'): os.path.join(d, f) for d, _, fs in os.walk(r) for f in fs} for r in sys.argv[1:3]]; print('fichiers', len(A), len(B), 'en trop', sorted(set(A) - set(B)), 'manquants', len(set(B) - set(A)), sorted(set(B) - set(A))[:12]); pire = 0; faux = []
def flo(o): return {k: flo(v) for k, v in o.items()} if isinstance(o, dict) else [flo(v) for v in o] if isinstance(o, list) else float(o) if isinstance(o, (int, float)) and not isinstance(o, bool) else o
for n in sorted(set(A) & set(B)):
    a, b = open(A[n], 'rb').read(), open(B[n], 'rb').read()
    if a == b: continue
    if n.endswith(('.jbeam', '.json')): ok = flo(jb.parse(a.decode('utf8'))) == flo(jb.parse(b.decode('utf8')))
    elif n.endswith('.dae'):
        t = re.compile(r'(<float_array[^>]*>)([^<]*)<'); a, b = a.decode('utf8'), b.decode('utf8'); ok = t.sub(r'\1<', a) == t.sub(r'\1<', b); x, y = t.findall(a), t.findall(b)
        for (_, p), (_, q) in zip(x, y): p, q = np.array(p.split(), float), np.array(q.split(), float); ok &= len(p) == len(q); pire = max(pire, np.abs(p - q).max() if len(p) == len(q) and len(p) else 0)
    else: ok = False
    if not ok: faux.append(n)
print('differents :', faux, '; plus grand ecart sur les modeles %.6f m' % pire); sys.exit(int(bool(faux) or set(A) != set(B) or bool(pire > 1.1e-5)))
