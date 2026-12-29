# Petites reprises de l'habitacle et du coffre, retours du pilote d'essai du 29/12/2026. Sur une version assemblee, jamais sur Mod/.   python Outils/cabine_lots.py <vivace assemble>
# Durite du frein a main et tringle de boite qui traversaient la tole ; trousse qui lachait trop tot ; lunette en verre ; configuration sur chandelles.
import os, sys, re, glob, json, shutil, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, voir_jeu as G; from physique_lots import ecrire
TROUSSE = (2500, 5000)                                                                    # pli, casse (N) : 4 kg tenus a plus de 60 g, donc plus de lacher sur un saut, seulement dans un vrai choc
def sol(P, x, y, z0):
    a, b, c = P[:, 0, :2], P[:, 1, :2], P[:, 2, :2]; d = (b[:, 0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(c[:, 0] - a[:, 0]); d = np.where(abs(d) < 1e-12, 1e-12, d); u = ((x - a[:, 0])*(c[:, 1] - a[:, 1]) - (y - a[:, 1])*(c[:, 0] - a[:, 0]))/d; v = ((b[:, 0] - a[:, 0])*(y - a[:, 1]) - (b[:, 1] - a[:, 1])*(x - a[:, 0]))/d; z = P[:, 0, 2] + u*(P[:, 1, 2] - P[:, 0, 2]) + v*(P[:, 2, 2] - P[:, 0, 2]); k = (u >= 0) & (v >= 0) & (u + v <= 1) & (z < z0); return float(z[k].max())
def cables(V):
    f = next(p for p in glob.glob(V + '/*.dae') if 'id="cherrier_rally2_lever_stand-mesh"' in open(p, encoding='utf8').read()); S = np.concatenate([q[0] for d in G.daes(V) if 'vivace_int_stripped' in d.n for q in d.lit('vivace_int_stripped').values()]); t = open(f, encoding='utf8').read(); a = t.index('<geometry id="cherrier_rally2_lever_stand-mesh"'); m = re.compile(r'(<float_array id="cherrier_rally2_lever_stand-pos[^>]*>)([^<]*)').search(t, a); X = np.array(m[2].split(), float).reshape(-1, 3); X0 = X.copy()
    c = (X[:, 0] < -.155) & (X[:, 1] < -.62); k = np.clip((-.70 - X[c, 1])/.09, 0, 1); bout = sol(S, -.196, -.790, .50); X[c, 0] -= .028*k; X[c, 2] += (bout - .345)*k  # durite : sort dans la tole de cloison, sans passer dessous avant
    A, B = np.array((.060, -.352, .555)), np.array((.150, -.800, .415)); d = (B - A)/np.linalg.norm(B - A); s = np.arange(.05, .47, .002); p = [A + d*x for x in s]; i = next(i for i, x in enumerate(p) if sol(S, x[0], x[1], .60) > x[2] - .004); L = np.linalg.norm(B - A); w = (X - A) @ d; r = np.linalg.norm(X - A - w[:, None]*d, axis=1); e = (w > .30) & (r < .03) & (X[:, 0] > .05); X[e] -= d*(L - s[i] - .006)   # tringle : s'arrete dans son soufflet, sur le tunnel
    print('durite : %d points, bout a %s ; tringle : %d points, soufflet a %s' % (c.sum(), np.round((-.196, -.790, bout), 3), e.sum(), p[i].round(3))); t = t[:m.start(2)] + ' '.join('%.5f' % v for v in X.ravel()) + t[m.end(2):]; open(f, 'w', encoding='utf8', newline='\n').write(t)
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    cables(V); n = 0
    for q in glob.glob(V + '/vivace_rally2_*.jbeam'):
        s = open(q, encoding='utf8').read()
        if 'cherrier_rally2_tool_bag' not in s and 'vivace_tailgateglass_lightweight_rally2"' not in s: continue
        D = jb.parse(s); fait = False
        for nom, p in D.items():
            B = p.get('beams') or []
            for i, r in enumerate(B):
                if isinstance(r, dict) and r.get('breakGroup') == 'cherrier_rally2_tool_bag' and isinstance(B[i - 1], dict) and 'beamStrength' in B[i - 1]: B[i - 1].update(beamDeform=TROUSSE[0], beamStrength=TROUSSE[1]); n += 1; fait = True
                if nom == 'vivace_tailgateglass_lightweight_rally2' and isinstance(r, dict) and r.get('beamSpring') == 600750: r.update(beamSpring=1201000, beamDamp=90); fait = True    # verre : la raideur du verre du jeu
            if nom == 'vivace_tailgateglass_lightweight_rally2': p['information']['name'] = 'Rally2 Glass Tailgate Window'; fait = True
        if fait: ecrire(q, D)
    print('trousse', n, 'pieces, lunette en verre')
def chandelles(V):                                                                        # a appeler quand les configurations sont finies
    pc = json.load(open(V + '/rally2_gravel.pc', encoding='utf8')); pc['parts']['cherrier_rally2_stands'] = 'cherrier_rally2_stands'; json.dump(pc, open(V + '/rally2_service.pc', 'w', encoding='utf8', newline='\n'), indent=1); i = json.load(open(V + '/info_rally2_gravel.json', encoding='utf8')); i.update({'Configuration': 'Rally2 Service (On Stands)', 'Description': 'Works Rally2 car in the service park, standing on four axle stands. Remove them in Parts > Roll Cage > Axle Stands.', 'Population': 0}); json.dump(i, open(V + '/info_rally2_service.json', 'w', encoding='utf8', newline='\n'), indent=1); print('configuration sur chandelles')
if __name__ == '__main__': poser(sys.argv[1]); chandelles(sys.argv[1])
