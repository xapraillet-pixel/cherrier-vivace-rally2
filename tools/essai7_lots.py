# Retours du pilote d'essai du 29/12/2026, 20 h (7e essai). Pose apres essai6_lots, jamais sur Mod/.   python Outils/essai7_lots.py <vivace assemble>
import os, sys, re, json, glob, shutil
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
lire = lambda q: jb.parse(open(q, encoding='utf8').read())
def chaque(V, f):
    n = 0
    for q in sorted(glob.glob(V + '/vivace_rally2_*.jbeam')):
        D = lire(q); k = sum(f(nom, p) or 0 for nom, p in D.items() if isinstance(p, dict))
        if k: ecrire(q, D); n += k
    return n
def lame(V):                                                                               # splrig, raidisseur au-dessus du plateau, passait dessous au choc et tirait le milieu du dessin en pointe : il ne dessine plus rien
    def f(nom, p):
        N = p.get('nodes', []); i = next((i for i, r in enumerate(N) if isinstance(r, list) and r[0] == 'splrig'), None)
        if i is None: return 0
        N[i] = ['splrig', *N[i][1:4], {'group': ''}]; B = p['beams']; B[:] = [r for r in B if not (isinstance(r, list) and r[0] == 'splrig' and r[1].startswith('fb'))]
        B += [['splrig', z, {'beamSpring': 45000, 'beamDamp': 20, 'beamDeform': 6100, 'beamStrength': 9800, 'breakGroup': 'splitter_F', 'deformLimitExpansion': '', 'beamType': '|NORMAL'}] for z in ('fb3', 'fb3l', 'fb3r', 'fb4l', 'fb4r')]; return 1
    n = chaque(V, f); assert n == 2, n
def colonne(V):                                                                            # barre de torsion incassable : effort infini quand ses points s'alignent, voiture instable. Des liens simples a la place
    def f(nom, p):
        T = p.get('torsionbars', []); k = [r for r in T if isinstance(r, list) and r[0] == 'int_strw']
        if nom != 'vivace_dash_works_rally2': return 0
        p.pop('torsionbars', None); B = p['beams']; B[:] = [r for r in B if not (isinstance(r, list) and r[0] == 'int_strw' and r[1] in ('f5l', 'f6l', 'f6lll', 'f5ll'))]
        B += [['int_strw', z, {'beamSpring': 400000, 'beamDamp': 60, 'beamDeform': 7000, 'beamStrength': 60000, 'beamType': '|NORMAL', 'deformLimitExpansion': 1.2}] for z in ('f5l', 'f6l', 'f6lll', 'f5ll')]; return 1
    assert chaque(V, f) == 1
def bavettes(V):                                                                           # 0,2 kg par point et 1 500 N/m : elles s'envolaient. Un rappel souple vers la caisse ; il laisse la bavette plier au sol
    def f(nom, p):
        m = re.match(r'vivace_mudflap_([FR])([LR])_rally2$', nom)
        if not m: return 0
        a, c = ('f', 'r')[m[1] == 'R'], m[2].lower(); B = p['beams']; pt = 'f2' if a == 'f' else 'f4'; B[:] = [r for r in B if not (isinstance(r, list) and r[1] in (pt + 2*c, pt + c, 'f9' + 2*c))]
        for r in B:
            if isinstance(r, dict) and r.get('beamSpring') == 37500: r['beamSpring'], r['beamDamp'] = 100000, 12
        g = {'beamDamp': 12, 'beamDeform': 4000, 'beamStrength': 8000, 'beamType': '|NORMAL', 'beamPrecompression': 1, 'breakGroup': 'mudflap_' + m[1] + m[2], 'breakGroupType': 1, 'deformLimitExpansion': ''}
        for z in (a + 'mfp1' + c, a + 'mfp1' + 2*c): B.append([z, pt + 2*c, {'beamSpring': 3500, **g}])
        for z in (a + 'mfp2' + c, a + 'mfp2' + 2*c): B.append([z, pt + 2*c, {'beamSpring': 12000, **g}])
        return 1
    assert chaque(V, f) == 4
def parechocs(V):                                                                          # l'interieur cassait a 9 000 et 13 200 N (59 000 dans le jeu) : tole et calandre dechirees autour d'un poteau. 59 000 x 0,62, rapport des masses
    def f(nom, p):
        if not re.match(r'vivace_bumper_[FR]_works_rally2', nom): return 0
        k = 0; ar = 'bumper_R' in nom
        for r in p['beams']:
            for e in [r] if isinstance(r, dict) else [x for x in r if isinstance(x, dict)]:
                if e.get('beamStrength') in (9000, 13200, 9000., 13200.): e['beamStrength'] = 36000; k += 1
                if ar and str(e.get('breakGroup', '')).startswith('rearbumper'): pass
        return bool(k)
    print('   pare-chocs :', chaque(V, f))
def arriere(V):                                                                            # il se decrochait tout de suite : 2 600 / 6 000 et 1 500 / 4 200 N ; jeu 4 750 / 12 500 et 2 750 / 8 500
    T = {(2600, 6000): (3600, 8800), (1500, 4200): (2100, 6200)}
    def f(nom, p):
        st, k = {}, 0
        for r in p.get('beams', []):
            if isinstance(r, dict):
                st.update(r); v = T.get((r.get('beamDeform'), r.get('beamStrength')))
                if v and str(st.get('breakGroup', r.get('breakGroup', ''))).startswith('rearbumper'): r['beamDeform'], r['beamStrength'] = v; st.update(r); k += 1
            elif len(r) > 2 and isinstance(r[2], dict) and str(r[2].get('breakGroup', st.get('breakGroup', ''))).startswith('rearbumper'):
                v = T.get((r[2].get('beamDeform'), r[2].get('beamStrength')))
                if v: r[2]['beamDeform'], r[2]['beamStrength'] = v; k += 1
        return k
    print('   pare-chocs arriere :', chaque(V, f), 'reglages')
def calandre(V):
    M = I + '/../3D/montage_calandre_haut/'; T = I + '/../3D/textures_calandre_haut/'; q = 0
    for f in glob.glob(T + '*.png') + [M + 'vivace_rally2_grille_upper.jbeam']: shutil.copyfile(f, V + '/' + os.path.basename(f)); q += 1
    print('   calandre noire :', q, 'fichiers')
def miniatures(V):                                                                          # nos images dans le menu (celles de la voiture officielle avant) : Rendus/miniatures, faites par images_simples.py
    L = glob.glob(I + '/../Rendus/miniatures/rally2_*.jpg'); [shutil.copyfile(f, V + '/' + os.path.basename(f)) for f in L]; print('   miniatures :', len(L))
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    for f in (lame, colonne, bavettes, parechocs, arriere, calandre, miniatures): f(V); print('  pose :', f.__name__)
if __name__ == '__main__': poser(sys.argv[1])
