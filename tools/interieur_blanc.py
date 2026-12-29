# Seul l'exterieur est colore (le pilote d'essai, 29/12/2026) : tout ce que la voiture fermee cache est blanc (montants, seuils, feuillures, baie moteur, envers des portes, coque). DEHORS, RIEN de blanc en plus de la livree, cadres de vitres compris.
# Le jeu met les cadres de vitres et les faces cachees au meme point de la livree (UV1 = 0, 0) : on ne peut pas les separer dans la livree. Le blanc est donc une 4e couche de la matiere, decoupee sur UV0 ; le coin (0, 0) de la livree est la peinture 1.
#   python Outils/interieur_blanc.py calcul <vivace assemble>     -> 3D/interieur_masque.png (a refaire si une piece peinte ou ses UV0 changent ; mesures gardees dans GARDE)
#   python Outils/interieur_blanc.py pose <vivace assemble>       -> applique a la livree de cette version ; jamais sur Mod/
import os, sys, re, json, numpy as np
from PIL import Image, ImageFilter
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); R = I + '/../'; MAS = R + '3D/interieur_masque.png'; T = 2048; COIN = 40; Image.MAX_IMAGE_PIXELS = None
def grossit(m, n):
    for _ in range(n): q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; m = q
    return m
AMOVIBLE = r'light_pod|hood_lamp|hood_latch|corner_light|brake_scoop|mirror|rear_wing|wheel|tire|mudflap|roof_vent|splitter|brake_duct|tailgate_latches|latch_pins'      # peut manquer selon la configuration : la tole dessous reste peinte
def vue(V, pc):
    import voir_jeu as G
    L = [l for l in G.scene(V, V + '/rally2_%s.pc' % pc) if not l[0].endswith('_dmg') and '_dmg' not in l[1] and not re.search(AMOVIBLE, l[0])]; J = G.matieres(V); dbl = {k for k, v in J.items() if v.get('doubleSided') or 'glass' in k}; P = np.concatenate([l[2] for l in L]); g = np.repeat(np.arange(len(L)), [len(l[2]) for l in L]); D2 = np.array([l[1] in dbl or 'glass' in l[1] for l in L])[g]; pe = np.array([l[1] == 'vivace' for l in L])[g]; parc = np.array(['bumper' in l[0] for l in L])[g]; U = np.concatenate([l[4] for l in L]); ng = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    GARDE = 'D:/rallye2_arriere/visible_%s.npz' % pc; cle_ = float(np.abs(P).sum())
    if os.path.exists(GARDE) and np.load(GARDE)['cle'] == cle_: K_ = np.load(GARDE); best, vus, att, fois, gros = (K_[x] for x in ('best', 'vus', 'att', 'fois', 'gros'))
    else:
        best = np.zeros(len(P)); vus = np.zeros(len(P)); att = np.zeros(len(P)); fois = np.zeros(len(P)); gros = np.zeros(len(P)); W, H = 2600, 1500
        for el, n in ((4, 16), (24, 16), (50, 10), (80, 3)):
            for k in range(n):
                az = 2*np.pi*(k + .5*(el == 24))/n; e = np.radians(el); o = np.array([0, .1, .55]) + 7*np.array([np.cos(e)*np.sin(az), np.cos(e)*np.cos(az), np.sin(e)]); c = np.array([0, .1, .60]); a = (c - o)/np.linalg.norm(c - o); dr = np.cross(a, (0, 0, 1)); dr /= np.linalg.norm(dr); K = np.stack((dr, np.cross(dr, a), a)); f = 1.42*W
                s = (ng*(o - P[:, 0])).sum(1); q = np.flatnonzero((s > 0) | D2); x = (P[q] - o) @ K.T; E = np.stack((W/2 + x[..., 0]/x[..., 2]*f, H/2 - x[..., 1]/x[..., 2]*f, x[..., 2]), -1); zb, it = G.trame(E, W, H); ys, xs = np.where(it >= 0); t = it[ys, xs]; nb = np.bincount(t, minlength=len(q)); A = abs((E[:, 1, 0] - E[:, 0, 0])*(E[:, 2, 1] - E[:, 0, 1]) - (E[:, 2, 0] - E[:, 0, 0])*(E[:, 1, 1] - E[:, 0, 1]))/2
                m = A > 5; gros[q] = np.maximum(gros[q], A); best[q[m]] = np.maximum(best[q[m]], np.minimum(nb[m]/A[m], 1)); fois[q[m]] += nb[m] > .5*A[m]; vus[q] += nb; att[q] += A
            print('hauteur', el, flush=True)
        np.savez(GARDE, best=best, vus=vus, att=att, fois=fois, gros=gros, cle=cle_)
    aire = np.linalg.norm(ng, axis=1)/2; ext = pe & (((fois >= 4) & (vus > .3*att)) | ((best == 0) & (vus > .4*att) & (vus > 0))); nu = ng/np.maximum(2*aire, 1e-12)[:, None]; flanc = np.array([bool(re.search('rally2_(fender_F|sill|quarterpanels)', l[0])) for l in L])[g] & (abs(nu[:, 0]) > .5) & (nu[:, 0]*P[:, :, 0].mean(1) > 0); cand = pe & (((best > .10) & (vus > .05*att)) | flanc)          # flanc : tole a moitie cachee sous un elargisseur, son bord depasse
    kk = np.unique((np.concatenate((np.repeat(g, 3)[:, None], (P.reshape(-1, 3)*2e4).round().astype(np.int64)), 1)), axis=0, return_inverse=True)[1].ravel().reshape(-1, 3); ar = np.sort(np.concatenate((kk[:, [0, 1]], kk[:, [1, 2]], kk[:, [2, 0]])), 1); tr = np.tile(np.arange(len(P)), 3); cl = ar[:, 0].astype(np.int64)*(kk.max() + 1) + ar[:, 1]; od = np.argsort(cl, kind='stable'); m0 = cl[od][1:] == cl[od][:-1]; B1, B2 = tr[od][:-1][m0], tr[od][1:][m0]; pl = (nu[B1]*nu[B2]).sum(1) > .95; A1, A2 = B1[pl], B2[pl]
    for _ in range(60):
        n0 = ext.sum(); ext[A2[ext[A1] & cand[A2]]] = True; ext[A1[ext[A2] & cand[A1]]] = True
        if ext.sum() == n0: break
    for _ in range(4): v = np.bincount(np.concatenate((B1[ext[B2]], B2[ext[B1]])), minlength=len(P)); ext |= pe & (gros < 80) & (v >= 2)          # triangles trop fins pour etre comptes : dehors si deux voisins le sont
    ext |= pe & parc                                                                       # pare-chocs : verts partout, leur envers blanc ressortait en pointes des qu'ils pliaient (essai du 29/12/2026)
    cache = pe & ~ext; print(pc, ': peinture : %.2f m2 dehors, %.2f m2 cachee' % (aire[ext].sum(), aire[cache].sum()))
    def planche(m): u = U[m] - np.floor(U[m].mean(1))[:, None]; E = np.concatenate((np.stack((u[..., 0]*T, (1 - u[..., 1])*T), -1), np.ones((len(u), 3, 1))), 2); z = G.trame(E, T, T)[1] >= 0; q = np.concatenate((E[..., :2].reshape(-1, 2), E[..., :2].mean(1))).astype(int) % T; z[q[:, 1], q[:, 0]] = True; return z          # les points aussi : certaines pieces ont un UV0 ecrase, sans surface
    return planche(ext), planche(cache)
def calcul(V):
    Q = [vue(V, c) for c in ('gravel', 'asphalt')]; e = grossit(Q[0][0] | Q[1][0], 2); c = grossit(Q[0][1] | Q[1][1], 5) & ~e; p = Image.open(R + 'Voiture du jeu/vehicles/vivace/vivace_main_c.data.DDS').convert('L').resize((T, T), Image.BILINEAR); Image.fromarray((np.minimum(np.asarray(p)*3., 255)*c).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(MAS)      # seulement la ou le jeu met de la peinture : joints et plastiques gardent leur couleur
    print('masque : %.1f %% blanc, %.1f %% dehors' % (100*c.mean(), 100*e.mean()))
def pose(V):
    assert 'Mod' not in os.path.normpath(V).split(os.sep), 'jamais sur Mod/'
    for n, v in (('b', None), ('p', (255, 0, 0))):                                         # coin (0, 0) : peinture 1 franche, pas le melange delave d'avant
        f = V + '/cherrier_rally2_works_%s.color.png' % n; a = np.asarray(Image.open(f)).copy(); v = v or a[a.shape[0]//2, int(.58*a.shape[1]), :3]
        for y in (slice(0, COIN), slice(-COIN, None)):
            for x in (slice(0, COIN), slice(-COIN, None)): a[y, x, :3] = v
        Image.fromarray(a).save(f, optimize=True)
    Image.open(MAS).save(V + '/cherrier_rally2_works_inner_o.data.png', optimize=True); f = V + '/cherrier_rally2_livery.materials.json'; J = json.load(open(f, encoding='utf8')); M = J['vivace.skin.cherrier_rally2_works']; assert M['activeLayers'] == 3 and not M['Stages'][3]
    M['Stages'][3] = dict(M['Stages'][2], baseColorFactor=[.76, .76, .76, 1], roughnessFactor=.45, opacityMap='/vehicles/vivace/cherrier_rally2_works_inner_o.data.png'); M['activeLayers'] = 4; json.dump(J, open(f, 'w', encoding='utf8', newline='\n'), indent=1)
    f = V + '/cherrier_rally2_cockpit.materials.json'; J = json.load(open(f, encoding='utf8')); s = J['vivace_int_stripped.skin_interior.cherrier_rally2']['Stages'][0]; s.pop('colorPaletteMap', None); json.dump(J, open(f, 'w', encoding='utf8', newline='\n'), indent=1); p = V + '/cherrier_rally2_shell_p.color.png'
    if os.path.exists(p): os.remove(p)                                                     # carte devenue inutile : autant de memoire en moins
    print('interieur blanc pose')
if __name__ == '__main__': globals()[sys.argv[1]](sys.argv[2])
