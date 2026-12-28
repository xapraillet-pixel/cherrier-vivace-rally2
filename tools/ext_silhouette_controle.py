# Controle de la silhouette : phares recouverts, passage des roues (braquage, debattement), garde au sol, porte-a-faux.   python Outils/ext_silhouette_controle.py A|B
import sys, os, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); sys.argv += ['A']; import ext_silhouette as E
S = np.load(E.R + '/3D/ext_silhouette_%s.npz' % sys.argv[1]); P = lambda f: np.concatenate([S[k].reshape(-1, 3, 3) for k in S.files if k.endswith('|p') and f(k)])
pc = P(lambda k: k.startswith('pare_chocs_avant|peinture')); f = E.haut(pc, 0, 2, 1); h = E.G(lambda n: n.startswith(('vivace_headlight_L', 'vivace_headlight_frame_L', 'vivace_headlightglass_L'))).reshape(-1, 3); m = [(x, y, z, f(x, z, -1)) for x, y, z in np.unique(h.round(3), axis=0)]
m = np.array([q for q in m if q[3] == q[3]]); c = m[:, 3] - m[:, 1]; bord = c[(c < .0) & (c > -.03)]; print('phare : %d points devant ou derriere le pare-chocs, %d recouverts de moins de 30 mm, pire %.1f mm' % (len(m), len(bord), -1000*bord.min() if len(bord) else 0)); [print('   ', q.round(3), round(1000*(q[1] - q[3]))) for q in m[(c < -.001) & (c > -.03)][::max(1, len(bord)//10)]]
# pneu : rayon .326, largeur .212 (bord exterieur .946) ; pivot suppose au centre du pneu, 60 mm vers l'interieur
A = P(lambda k: k.split('|')[0] in ('elargisseurs', 'pare_chocs_avant', 'pare_chocs_arriere', 'bas_de_caisse')); A = A[A[..., 0].mean(1) > .3]
ech = lambda T: np.concatenate([(T[:, 0] + (T[:, 1] - T[:, 0])*u + (T[:, 2] - T[:, 0])*v) for u in np.linspace(0, 1, 9) for v in np.linspace(0, 1 - u, max(1, int(round((1 - u)*8)) + 1))]); Q = ech(A)
PIV = .78 + float(next((a[4:] for a in sys.argv if a.startswith('dec=')), .02)) - .02                    # dec= : meme decalage de roue que ext_image (.02 = rentrees de 20 mm, .04 = d'origine)
def dist(yc, br, dz, piv=None):
    piv = piv or PIV
    a = np.radians(br); p = Q - [piv, yc, E.ZH + dz]; c, s = np.cos(a), np.sin(a); x = p[:, 0]*c + p[:, 1]*s; y = -p[:, 0]*s + p[:, 1]*c; r = np.hypot(y, p[:, 2]); e = np.stack((r - .326, np.maximum(x - .166, -.046 - x)), 1); d = np.where((e > 0).all(1), np.hypot(*e.T), e.max(1)); k = d.argmin(); return d[k]*1000, Q[k].round(2)
for nom, yc, B in (('avant', E.YA, (-32, -16, 0, 16, 32)), ('arriere', E.YR, (0,))):
    for dz in (-.10, 0, .05, .08):
        for br in B: d, q = dist(yc, br, dz); print('%s roue %+4d deg, %+4d mm : jeu %6.1f mm en %s%s' % (nom, br, dz*1000, d, q, '  <-- TOUCHE' if d < 0 else ''))
b = P(lambda k: k.startswith('pare_chocs')).reshape(-1, 3); 
for nom, s, yc in (('avant', -1, E.YA), ('arriere', 1, E.YR)): q = b[(b[:, 1] - yc)*s > .30]; an = np.degrees(np.arctan2(q[:, 2], abs(q[:, 1] - yc) - .15)); print('%s : bas %.0f mm, angle d\'attaque environ %.0f deg' % (nom, q[:, 2].min()*1000, an.min()))
