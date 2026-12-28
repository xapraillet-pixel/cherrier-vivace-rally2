# Pedalier pose au plancher, a la place de celui du jeu : dessin d'apres la photo des pedales de la Hyundai i20 WRC (Top Gear, 04/10/2019, References/hyundai/sources.txt).
# Pivots, courses et noeuds : ceux du pedalier du jeu (vivace_race_pedalbox).
from hab_outils import *
PIV = {'gaz': A(.282, -.650, .319), 'frein': A(.370, -.650, .319), 'embrayage': A(.460, -.650, .319)}
def socle():
    p = Piece('socle_pedalier', .9); q = p.boite('alu', A(.371, -.706, .3035), (.250, .176, .006), .001, X, Y, bl=.001, coin=.010, nc=2, dens=.8)
    for x in (.258, .325, .415, .484): [q.vis(A(x, y, .3065), Z, .0045) for y in (-.630, -.780)]
    for x, l in ((.282, .013), (.370, .016), (.460, .013)):
        for s in (-1, 1): h = p.prisme('alu_noir', A(x + s*l - .002, -.650, .3065), Y, Z, arrondi([(-.034, 0), (.020, 0), (.009, .022), (-.009, .022)], .005, 2), .004, .0006, moins='b', lisse=.9, dens=.9); h.part = 'joue'
        p.tour('inox', A(x - l - .006, -.650, .319), X, [(0, 0), (0, .0058), (.004, .0058), (.004, .0040), (2*l + .008, .0040), (2*l + .008, .0058), (2*l + .012, .0058), (2*l + .012, 0)], 6, 24, .0004, dens=.8)
    q = p.prisme('alu_noir', A(.318, -.700, .3065), X, Z, arrondi([(0, 0), (.168, 0), (.168, .086), (.150, .098), (.018, .098), (0, .086)], .006, 2), .008, .001, bl=.001, moins='', lisse=.9, dens=.8)
    for j, x in enumerate((.345, .395, .460)):                                           # deux maitres-cylindres de frein, un d'embrayage
        c = p.tour('alu', A(x, -.708, .374), -Y, [(0, .0165), (.006, .0165), (.006, .0125), (.066, .0125), (.070, .0100), (.080, .0070), (.080, 0)], 10, 40, .0008, dens=1.); c.part = 'mc'; [c.dtour('alu', A(x, -.720 - k, .374), -Y, [(0, .0125), (.0008, .0136), (.0022, .0136), (.003, .0125)], 40, 0) for k in (.040, .046, .052)]
        r = p.tour('bocal', A(x, -.735, .384), Z, [(0, .0070), (.004, .0095), (.026, .0095), (.026, 0)], 8, 32, .0008, dens=1.); r.part = 'rs'; r.dtour('noir', A(x, -.735, .409), Z, [(0, .0100), (.007, .0100), (.007, 0)], 24, .001)
        t = p.tube('inox', [A(x, -.708, .374), A(x, -.664, .374)], .0035, 6, lisse=False, dens=.6); t.part = 'tige'; t.dtour('dore', A(x, -.690, .374), Y, [(0, .0060), (.007, .0060)], 6, 0)
        p.tube('tresse', [A(x, -.786, .374), A(x, -.796, .374), A(x + .004, -.800, .395), A(x + .008, -.800, .420)], .0034, 6, tol=.0012, dens=.8)
    p.tour('usine', A(.337, -.664, .374), X, [(0, 0), (0, .0062), (.008, .0062), (.008, .0045), (.058, .0045), (.058, .0062), (.066, .0062), (.066, 0)], 8, 32, .0005, dens=1.)      # palonnier de repartition entre les deux cylindres
    b = p.boite('noir', A(.282, -.700, .326), (.030, .034, .034), .002, X, Y, bl=.002, dens=1.); b.vis(A(.297, -.700, .326), X, .004); p.tube('noir', [A(.282, -.717, .330), A(.281, -.745, .330), A(.272, -.775, .345), A(.270, -.795, .390)], .0040, 6, tol=.0015, dens=.6)      # capteur d'accelerateur et son cable
    return p
def _bras(p, o, l, ep, ht, dos):                                                         # bras en alu taille : large au pivot, fin sous le patin
    q = p.prisme('usine', o - X*ep/2, Y, Z, arrondi([(-.012, -.010), (.010, -.010), (.013, .012), (.009, l*.62), (.007, ht), (-.004, ht), (-.007, l*.62), (-dos, .062), (-dos, .046), (-.013, .016)], .004, 2), ep, .001, bl=.0008, moins='', lisse=.7, dens=1.1)
    for z in np.arange(.080, l*.80, .022): [q.dtour('noir_fond', o + A(s*(ep/2 + .0001), .001, z), X*s, [(0, .0048 if z < .11 else .0038), (.0002, 0)], 24, 0) for s in (-1, 1)]
    return q
def pedale(nom, o, patin):
    p = Piece(nom, 1.2); xr = -X; y = unit(A(0, -.20, 1)); n = np.cross(xr, y)
    if patin == 'gaz':
        _bras(p, o, .185, .010, .205, .030); c = o + A(0, .013, .178); q = p.prisme('usine', c - n*.004, xr, y, rrect(.046, .112, .007, 2), .004, .0008, bl=.0008, moins='', lisse=.9, dens=2.)
        for a in (-.0105, .0105):
            for b in (-.036, -.012, .012, .036): q.dtour('noir_fond', c + xr*a + y*b, n, [(0, .0068), (.00025, .0066), (.0003, 0)], 32, 0)
    else:
        f = patin == 'frein'; L, H, z = (.082, .100, .180) if f else (.044, .092, .180); _bras(p, o, .185, .014 if f else .011, .195, .014); c = o + A(0, .014, z)
        q = p.prisme('usine', c - n*.005, xr, y, rrect(L, H, .008, 2), .005, .0008, bl=.0008, moins='', lisse=.9, dens=1.); [q.vis(c - n*.0052 + xr*a + y*b, -n, .0035) for a in (-.012, .012) for b in (-.02, .02)]
        e = p.prisme('grip', c + n*.0002, xr, y, rrect(L - .004, H - .004, .007, 2), .0010, .0002, moins='b', lisse=.9, dens=5. if f else 2.5)
        if f:                                                                            # au marqueur blanc, comme sur la pedale dont le pilote d'essai se souvient
            g = .09; a, b = xr*np.cos(g) + y*np.sin(g), -xr*np.sin(g) + y*np.cos(g); signe(e, 'marqueur', 'never', c + n*.0014 + b*.017, a, b, .0168); signe(e, 'marqueur', 'touch', c + n*.0014 - b*.013 + a*.002, a, b, .0195)
    return p
PIECES = (socle, lambda: pedale('pedale_gaz', PIV['gaz'], 'gaz'), lambda: pedale('pedale_frein', PIV['frein'], 'frein'), lambda: pedale('pedale_embrayage', PIV['embrayage'], 'clutch'))
