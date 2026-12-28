# Leviers hauts cote a cote et leur socle, d'apres References/skoda_volant.jpg et skoda_tableau_de_bord.jpg
from hab_outils import *
PIV_V, TETE_V = A(.036, -.335, .505), A(.036, -.280, .960); PIV_F, TETE_F = A(-.031, -.330, .505), A(-.031, -.250, .955)
def _manche(p, a, b, n0, larg, prof):                                                    # caisson noir : large en bas, plus fin sous la poignee
    d = unit(b - a); x = X; y = np.cross(d, x); G = []
    for s in np.linspace(0, 1, 25): k = 1 - .22*s; P = rrect(larg*k, prof*k, .004, 3); G.append(a + (b - a)*s + np.outer(P[:, 0], x) + np.outer(P[:, 1], y))
    q = p.nappe('alu_noir', G, [0, 24], [0, 2, 3, 5, 6, 8, 9, 11], bouts=(1, 0), dens=1.0); return q, d, x, y
def levier_vitesses():
    p = Piece('levier_vitesses', 1.1); L = np.linalg.norm(TETE_V - PIV_V); d = unit(TETE_V - PIV_V); a, b = PIV_V - d*.020, PIV_V + d*(L - .150)
    q, d, x, y = _manche(p, a, b, 0, .027, .032)
    for s in (.045, .062): q.vis(PIV_V + d*(L - .150 - s) - y*.0128*np.sign(y[1]), A(0, 1, 0), .0026)
    p.tour('gomme', b - d*.004, d, [(0, .0125), (.006, .0155), (.070, .0172), (.120, .0208), (.140, .0205), (.150, .0165), (.154, .0085), (.155, 0)], 14, 48, .003, dens=1.8).dtour('noir', b - d*.004, d, [(.0, .0130), (.0, .0168), (.007, .0168), (.007, .0130)], 40, .0008)
    p.tour('inox', PIV_V - X*.019, X, [(0, 0), (0, .0075), (.038, .0075), (.038, 0)], 8, 24, .001, dens=.8)
    return p
def frein_main():
    p = Piece('frein_main', 1.1); L = np.linalg.norm(TETE_F - PIV_F); d = unit(TETE_F - PIV_F); a, b = PIV_F - d*.020, PIV_F + d*(L - .140)
    q, d, x, y = _manche(p, a, b, 0, .025, .034)
    for s in (.04, .10, .16, .22): q.dtour('noir', PIV_F + d*(L - .150 - s) + X*.0100, X, [(0, .0055), (.0022, .0055), (.0022, .0040), (.0008, 0)], 20, .0003)
    q = p.tour('gomme', b - d*.004, d, [(0, .0125), (.004, .0160), (.128, .0160), (.134, .0130), (.136, 0)], 14, 48, .0015, dens=1.8)
    for z in np.arange(.010, .124, .0045): q.dtour('gomme', b + d*(z - .004), d, [(0, .0158), (.0006, .0164), (.0020, .0164), (.0026, .0158)], 40, .0002, 2)
    p.tour('bouton_clair', b + d*.131, d, [(0, .0092), (.008, .0088), (.0100, .006), (.0104, 0)], 10, 32, .001, dens=1.6)
    p.tour('inox', PIV_F - X*.018, X, [(0, 0), (0, .0075), (.036, .0075), (.036, 0)], 8, 24, .001, dens=.8)
    return p
def socle_leviers():
    p = Piece('socle_leviers', .9); z0 = .4625; q = p.boite('usine', (.002, -.332, z0 + .003), (.118, .150, .006), .001, coin=.008, bl=.0015); [q.vis((x, y, z0 + .006), Z, .0035) for x in (-.048, .052) for y in (-.395, -.268)]
    F = [(-.052, 0), (.052, 0), (.044, .016), (.016, .058), (-.016, .058), (-.044, .016)]
    for c in (PIV_V[0], PIV_F[0]):
        for s in (-1, 1): q = p.prisme('usine', (c + s*.0225 - .002, c*0 - .332, z0 + .006), Y, Z, F, .004, .0008, moins='', lisse=.2, dens=.8); q.dtour('noir', (c + s*.0225 - .0021, -.360, z0 + .018), X, [(0, 0), (0, .006), (.0042, .006), (.0042, 0)], 20, .0002); q.dtour('noir', (c + s*.0225 - .0021, -.304, z0 + .018), X, [(0, 0), (0, .006), (.0042, .006), (.0042, 0)], 20, .0002)
    # maitre-cylindre du frein a main hydraulique : devant le levier, avec raccord et durite tressee
    a, b = A(-.031, -.352, .592), A(-.031, -.404, .486); d = unit(b - a)
    p.tour('inox', a, d, [(0, 0), (0, .0040), (.034, .0040)], 6, 20, .0003, dens=.8); q = p.tour('alu', a + d*.030, d, [(0, 0), (0, .0125), (.012, .0125), (.012, .0105), (.074, .0105), (.074, .0125), (.088, .0125), (.088, 0)], 12, 40, .001, dens=1.0)
    for z in (.040, .052, .064): q.dtour('noir', a + d*(.030 + z), d, [(0, .0106), (0, .0110), (.0015, .0110), (.0015, .0106)], 32, .0002)
    e = unit(A(-1, -.4, .2)); o = a + d*.096; p.tour('anobleu', o, e, [(0, .0070), (.016, .0070), (.020, .0055)], 6, 12, .0006, dens=1.2)
    p.tube('tresse', [o + e*.018, o + e*.035, A(-.102, -.402, .504), A(-.150, -.424, .486), A(-.168, -.520, .340), A(-.166, -.660, .284), A(-.168, -.790, .345)], .0036, 6, tol=.003, dens=.6)
    # tringle de boite : du levier vers l'avant, le long du tunnel cote pilote, rotules aux deux bouts
    a, b = A(.060, -.352, .555), A(.150, -.800, .415); d = unit(b - a); p.tube('alu_noir', [a + d*.030, b], .0075, 8, lisse=False, dens=.7)
    q = p.tour('inox', a - d*.004, d, [(0, .0060), (.014, .0060), (.014, .0085), (.036, .0085), (.036, 0)], 8, 28, .0008, dens=.8); p.tour('inox', a + A(-.010, 0, 0), X, [(0, 0), (0, .0095), (.012, .0095), (.012, .004)], 10, 32, .001, dens=.8); p.tour('gomme', b - d*.030, d, [(0, .009), (.012, .014), (.034, .021)], 10, 32, .002, dens=.6)
    return p
PIECES = (levier_vitesses, frein_main, socle_leviers)
