# Pieces en composite (lame, pare-chocs, elargisseurs, bas de caisse, fond plat, entree de toit, aileron) : elles cassent ou lachent leurs vis au lieu de s'etirer en pointes.
# Cause trouvee le 29/12/2026 : masse et raideur baissees, casse interne laissee a celle du jeu ; un lien s'allongeait alors de 0,6 a 0,9 m avant de casser, et le fond plat pliait 2,5 fois plus tot que celui du jeu.
#   python Outils/composite_lots.py <vivace assemble>          jamais sur Mod/
import os, sys, glob, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb; from physique_lots import ecrire
num = jb.num; COURSE = .08; MARGE = 1.4; LIMITE = 1.05                                    # allongement elastique vise (m), casse interne / casse des attaches, allongement definitif maximal
GROUPES = ('cherrier_rally2_splitter', 'vivace_bumper_F', 'vivace_bumper_R', 'vivace_bumperflare_F', 'vivace_fenderflare_', 'vivace_sideskirt_', 'vivace_skidplate_', 'vivace_roofscoop', 'cherrier_rally2_rear_wing')
PLI_FOND = 10000                                                                          # jeu 12 000 N pour 1 kg par point, ici 0,7 kg ; au-dessus de la casse des vis (8 500 N)
def poser(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    import choc_compare as K, contextlib, io; L = K.A.liste
    with contextlib.redirect_stdout(io.StringIO()): (nd, bm, T, O), P = K.charge(V, V + '/rally2_gravel.pc')
    M = {}
    for n, x in nd.items():
        for g in L(x['p'].get('group')):
            if g.startswith(GROUPES): M.setdefault(g, set()).add(n)
    C = {}
    for g, no in M.items():
        a = [num(b[2].get('beamStrength'), 1e30) for b in bm if (b[0] in no) != (b[1] in no) and 'SUPPORT' not in str(b[2].get('beamType'))]; a = [x for x in a if x < 1e20]; C[g] = float(np.median(a)) if a else 9800.
    fait = {}
    for q in sorted(glob.glob(V + '/vivace_rally2_*.jbeam')):
        D = jb.parse(open(q, encoding='utf8').read()); touche = False
        for nom, p in D.items():
            B = p.get('beams') if nom in O else None
            if not B: continue
            voulu, emis, o = {}, {}, [B[0]]; cles = ('beamDeform', 'beamStrength', 'deformLimitExpansion')
            for r in B[1:]:
                if isinstance(r, dict): voulu.update(r); emis.update(r); o.append(r); continue
                g = next((g for g, no in M.items() if r[0] in no and r[1] in no), None); e = {k: voulu.get(k, '') for k in cles}; local = r[2] if len(r) > 2 and isinstance(r[2], dict) else {}
                if g and 'SUPPORT' not in str({**voulu, **local}.get('beamType')) and not set(local) & set(cles):
                    k, s, d = num(voulu.get('beamSpring'), 4.3e6), num(voulu.get('beamStrength'), 1e30), num(voulu.get('beamDeform'), 1e5); e['deformLimitExpansion'] = LIMITE
                    if 'skidplate' in g: e['beamDeform'] = max(d, PLI_FOND)
                    else: c = int(round(min(s, max(MARGE*C[g], COURSE*k)), -2)); e['beamStrength'] = c; e['beamDeform'] = int(round(min(d, .6*c), -1))
                    fait[g] = fait.get(g, 0) + 1; touche = True
                x = {k: v for k, v in e.items() if v != emis.get(k, '')}
                if x: o.append(x); emis.update(x)
                o.append(r)
            x = {k: voulu.get(k, '') for k in cles if voulu.get(k, '') != emis.get(k, '')}; p['beams'] = o + ([x] if x else [])
        if touche: ecrire(q, D)
    print('composite :', fait)
if __name__ == '__main__': poser(sys.argv[1])
