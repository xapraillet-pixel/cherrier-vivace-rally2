# Habitacle et coffre Rally2 : assemble les pieces et compte les triangles contre 3D/hab_budget.json.   python Outils/hab_modele.py
# Repere voiture : x+ = gauche, y- = avant, z = haut (m).
import os, sys, json, numpy as np
I_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I_); from hab_outils import *; import importlib
# matiere : (couleur lineaire, metal, rugosite, motif)
MAT = {'daim': ((.0155, .0155, .0165), 0, .92, 'daim'), 'tissu': ((.0150, .0150, .0160), 0, .88, 'tissu'), 'maille': ((.019, .019, .0205), 0, .85, 'maille'), 'cuir_mousse': ((.013, .013, .014), 0, .58, 'cuir'), 'sangle': ((.016, .016, .018), 0, .62, 'sangle'), 'sangle_verte': ((.012, .270, .125), 0, .6, 'sangle'), 'sangle_rouge': ((.40, .009, .009), 0, .6, 'sangle'),
       'jaune_cuir': ((.62, .36, .025), 0, .7, 'grain'), 'fil': ((.030, .030, .032), 0, .7, None), 'fil_blanc': ((.55, .55, .54), 0, .6, None), 'lavande': ((.25, .24, .50), 0, .5, None), 'mousse': ((.0165, .0165, .0175), 0, .80, 'mousse'), 'plaque': ((.017, .017, .019), 0, .55, 'grain'), 'collerette': ((.010, .010, .011), 0, .38, None), 'alu_noir': ((.018, .018, .020), .6, .38, None),
       'b_jaune': ((.80, .48, .015), 0, .33, None), 'b_bleu': ((.012, .10, .46), 0, .33, None), 'b_rouge': ((.58, .022, .016), 0, .33, None), 'b_blanc': ((.72, .72, .69), 0, .35, None), 'b_turquoise': ((.008, .24, .24), 0, .33, None), 'b_noir': ((.020, .020, .021), 0, .4, None), 'b_vert': ((.02, .30, .07), 0, .33, None),
       'alu': ((.46, .47, .49), .9, .42, 'fonte'), 'usine': ((.62, .63, .65), 1, .30, None), 'soudure': ((.50, .50, .50), 1, .34, None), 'inox': ((.60, .60, .61), 1, .25, None), 'dore': ((.78, .48, .07), .9, .30, None), 'anorouge': ((.50, .015, .012), .9, .28, None), 'anobleu': ((.02, .10, .55), .9, .28, None),
       'noir': ((.018, .018, .020), 0, .42, None), 'noir_mat': ((.016, .016, .017), .2, .62, 'grain'), 'noir_fond': ((.003, .003, .003), 0, .9, None), 'gris': ((.10, .10, .105), 0, .5, None), 'bouton_clair': ((.68, .50, .38), 0, .45, None), 'tresse': ((.35, .35, .36), .8, .45, 'tresse'), 'gomme': ((.014, .014, .015), 0, .72, 'grain'), 'plastique': ((.022, .022, .025), 0, .52, 'grain'), 'carbone': ((.026, .027, .029), 0, .27, 'carbone'), 'gris_caisse': ((.33, .34, .36), .35, .42, None),
       'blanc': ((.72, .72, .70), 0, .5, None), 'rouge': ((.55, .012, .010), 0, .30, None), 'jaune': ((.80, .50, .01), 0, .42, None), 'vert': ((.010, .075, .035), 0, .32, None), 'bocal': ((.62, .62, .58), 0, .38, None), 'bois': ((.66, .46, .33), 0, .5, None), 'orange': ((.75, .16, .01), 0, .4, None), 'laque': ((.011, .011, .012), 0, .26, None), 'epp': ((.045, .046, .048), 0, .78, 'mousse'), 'cordon': ((.012, .012, .013), 0, .75, None), 'papier': ((.70, .68, .62), 0, .7, None), 'kraft': ((.36, .22, .11), 0, .75, None), 'ciel': ((.24, .46, .70), 0, .3, None), 'herbe': ((.07, .16, .035), 0, .3, None), 'ardoise': ((.10, .12, .15), 0, .3, None), 'grip': ((.024, .023, .022), 0, .93, 'grain'), 'marqueur': ((.80, .80, .76), 0, .45, None)}
# matieres de l'outillage (planche a part, couches dans outil_textures.py)
MAT.update({'peint_noir': ((.0130, .0130, .0140), 0, .34, None), 'sangle_lime': ((.150, .400, .012), 0, .62, 'sangle')})
MAT.update({'alu_strie': ((.50, .51, .53), .92, .36, 'brosse'), 'alu_vif': ((.66, .67, .69), 1, .24, None)})
MAT.update({'nylon': ((.0135, .0135, .0145), 0, .80, 'tissu'), 'plast_gris': ((.050, .052, .056), 0, .50, 'grain'), 'plast_noir': ((.014, .014, .015), 0, .46, 'grain'), 'grip': ((.012, .012, .013), 0, .72, 'grain'), 'bichro': ((.66, .47, .16), 1, .32, None), 'film_noir': ((.020, .020, .022), 0, .16, None), 'film_acier': ((.30, .30, .31), .35, .18, None), 'alu_rouge': ((.50, .010, .012), .35, .24, None), 'peint_rouge': ((.42, .009, .008), 0, .22, None), 'peint_vert': ((.008, .070, .032), 0, .24, None),
            'etiq': ((.70, .70, .67), 0, .42, None), 'etiq_jaune': ((.78, .52, .02), 0, .42, None), 'etiq_noir': ((.016, .016, .017), 0, .36, None), 'lime': ((.42, .66, .02), 0, .55, None), 'pansement': ((.72, .73, .72), 0, .30, None), 'eva': ((.020, .020, .022), 0, .84, 'mousse'), 'manchon': ((.105, .014, .012), 0, .72, 'sangle'), 'peint_bleu': ((.010, .055, .34), 0, .26, None), 'film_papier': ((.62, .62, .59), 0, .20, None), 'velcro': ((.012, .012, .013), 0, .90, 'tissu'), 'plast_rouge': ((.40, .014, .012), 0, .42, 'grain'), 'ciel_ad': ((.02, .30, .55), 0, .42, None), 'violet_ad': ((.20, .10, .38), 0, .42, None), 'kraft_clair': ((.55, .42, .25), 0, .75, None), 'elastique': ((.50, .50, .47), 0, .8, None), 'encre_rouge': ((.55, .012, .010), 0, .42, None)})
DETAILS = {'fabric': (54, .0260, 1.), 'suede': (70, .0190, 1.), 'foam': (60, .0260, 1.), 'carbon': (32, .0240, .8)}                     # matiere repetee : cote en mm, force de la couleur, force du relief (memes valeurs en jeu et en apercu)
MODULES = ('hab_volant', 'hab_leviers', 'hab_sieges', 'hab_cabine', 'hab_portes', 'hab_pedales', 'hab_coffre', 'hab_cric', 'hab_sangles'); COFFRE = ('cric', 'visseuse', 'cle', 'trousse', 'bidons', 'rechanges', 'sangles_roue', 'triangle'); OUTILLAGE = COFFRE + ('extincteur_main', 'extincteur_auto')      # OUTILLAGE : planche de textures a part
MOBILES = ('volant', 'levier_vitesses', 'frein_main', 'pedale_gaz', 'pedale_frein', 'pedale_embrayage', 'porte_AVG', 'porte_AVD')                                      # pieces qui bougent : on garde toutes leurs faces exterieures
def tout(seul=None):
    L = []
    for m in MODULES:
        if not os.path.exists(os.path.join(I_, m + '.py')): continue
        M = importlib.import_module(m)
        for f in getattr(M, 'PIECES', None) or ((M.volant, M.colonne) if m == 'hab_volant' else ()):
            r = f(); L += r if isinstance(r, list) else [r]
    return [p.finir() for p in L if seul is None or p.nom in seul]
if __name__ == '__main__':
    B = json.load(open(os.path.join(I_, '..', '3D', 'hab_budget.json'), encoding='utf8')); L = tout(); S = {}
    for p in L: S[p.nom] = S.get(p.nom, 0) + sum(len(q.t[0]) for q in p.L)
    for n, k in S.items(): print('%-18s %5d / %5d %s' % (n, k, B.get(n, 0), '  DEPASSE' if k > B.get(n, 0) else ''))
    for q in {q.mats[i] for p in L for q in p.L for i in range(len(q.mats))} | {h[0] for p in L for q in p.L for h in q.H}: assert q in MAT, q
    print('habitacle', sum(k for n, k in S.items() if n not in COFFRE), ' coffre', sum(k for n, k in S.items() if n in COFFRE))
