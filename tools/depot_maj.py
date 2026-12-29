# Met le depot public a jour depuis une version assemblee : recopie nos fichiers, refait la recette, remet l'installateur et nos scripts, sans donnee personnelle.   python Outils/depot_maj.py <mod assemble> <depot>
import sys, os, re, shutil, subprocess
M, G = [p.replace('\\', '/').rstrip('/') + '/' for p in sys.argv[1:3]]; I = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'; V = 'vehicles/vivace/'
REFAITS = {'cherrier_rally2_panels.dae', 'cherrier_rally2_lamps.dae'}                 # tires du jeu (22 a 27 % des points) : refaits chez le joueur ; les miniatures sont a nous depuis le 29/12/2026
tous = {os.path.relpath(os.path.join(d, f), M).replace('\\', '/') for d, _, fs in os.walk(M) for f in fs}; nous = {r for r in tous if not (r.endswith('.jbeam') or os.path.basename(r) in REFAITS or os.path.basename(r).startswith('info_'))}
la = {os.path.relpath(os.path.join(d, f), G + 'mod').replace('\\', '/') for d, _, fs in os.walk(G + 'mod') for f in fs}; n = 0
for r in la - nous: os.remove(G + 'mod/' + r); print('retire', r)
for r in sorted(nous):
    q = G + 'mod/' + r; a = open(M + r, 'rb').read()
    if not os.path.exists(q) or open(q, 'rb').read() != a: os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'wb').write(a); n += 1; print('mis a jour', r)
subprocess.run([sys.executable, I + 'depot_recette.py', M, G], check=True, cwd=I + '..', stdout=subprocess.DEVNULL)
open(G + 'installer/install.ps1', 'w', encoding='ascii', newline='\r\n').write(open(I + 'depot_install.ps1', encoding='ascii').read())
U = os.environ['USERNAME']
def net(s):
    s = re.sub(r'(C:[/\\]+Users[/\\]+|/c/Users/)' + U, '~', s, flags=re.I); s = re.sub(r'[\w.]+@gmail\.com', '', s); P = 'Xav' + 'ier'; s = re.sub(r'\bde %s\b' % P, "du pilote d'essai", s); s = re.sub(P, "le pilote d'essai", s, flags=re.I); return re.sub(U, 'user', s, flags=re.I)
for d, ds, fs in os.walk(I):
    ds[:] = [x for x in ds if x not in ('__pycache__', 'visite_3d', 'essais', 'gardes', 'sources_racine', 'site_rally2')]
    for f in fs:
        if os.path.splitext(f)[1] in ('.py', '.sh', '.lua', '.json', '.html', '.js', '.ps1'): q = G + 'tools/' + os.path.relpath(os.path.join(d, f), I).replace('\\', '/'); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w', encoding='utf8', newline='\n').write(net(open(os.path.join(d, f), encoding='utf8', errors='replace').read()).replace('\r\n', '\n'))
print(n, 'fichiers mis a jour')
