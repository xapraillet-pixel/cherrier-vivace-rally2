# Pare-chocs arriere accroche par un coin et tire a vitesse constante (2 m/s), caisse bloquee : force maxi, ce qui lache, ce qui reste. Compare a celui du jeu.   python Outils/ext_arrache.py
# Physique du jeu simplifiee : plis (beamDeform), ruptures (beamStrength), groupes de casse. Sans contact ni gravite.
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import controle as C, jb, ext_jbeam_controle as K
def val(c, k, d): v = c.get(k, d); return 1e30 if 'MAX' in str(v) else float(jb.num(v, d) if v not in ('', None) else d)
def essai(f, PIECES, tire, vers, duree=.45, V=2.):
    O, nd, bm = K.monte(f); role = {n: next((r for r, m in PIECES.items() if m in x['part']), None) for n, x in nd.items()}; lib = [n for n in nd if role[n]]; ix = {n: i for i, n in enumerate(lib)}; X = np.array([nd[n]['pos'] for n in lib], float); m = np.array([nd[n]['w'] for n in lib]); B = [b for b in bm if (b[0] in ix or b[1] in ix) and b[0] in nd and b[1] in nd]; n = len(lib)
    fx = sorted({q for b in B for q in b[:2]} - set(lib)); A = np.r_[X, np.array([nd[q]['pos'] for q in fx], float)]; ix.update({q: n + i for i, q in enumerate(fx)}); i, j = [np.array([ix[b[k]] for b in B]) for k in (0, 1)]; c = [b[2] for b in B]; ty = [str(q.get('beamType')) for q in c]; S = np.array(['SUPPORT' in t for t in ty]); bo = np.array(['BOUNDED' in t for t in ty])
    k_, d_, de, st = [np.array([val(q, a, b) for q in c]) for a, b in (('beamSpring', 4.3e6), ('beamDamp', 580), ('beamDeform', 220000), ('beamStrength', 1e30))]; G = [str(q.get('breakGroup') or '') for q in c]; L0 = np.linalg.norm(A[i] - A[j], axis=1); L = L0.copy(); ok = np.ones(len(B), bool); vit = np.zeros_like(A); P = A.copy(); dt = 1/4000; T = [ix[q] for q in tire]; vers = np.array(vers, float)/np.linalg.norm(vers); fm = 0; ordre = []
    k_ = np.where(bo, 0, k_)
    for t in range(int(duree/dt)):
        u = P[j] - P[i]; l = np.linalg.norm(u, axis=1); u /= l[:, None]; e = l - L; e = np.where(S & (e > 0), 0, e); f = np.where(ok, k_*e, 0); p = ok & (abs(f) > de); L[p] += (np.sign(f)*(abs(f) - de)/np.maximum(k_, 1))[p]; f = np.clip(f, -de, de); b = ok & ((abs(k_*(l - L0)*(~S | (l < L0))) > st) & (abs(l - L0) > .02*L0))      # rompt sur l'allongement total, comme un pli qui continue
        if b.any():
            for q in np.where(b)[0]:
                if G[q] and G[q] not in ordre: ordre.append(G[q])
                ok[q] = False
            ok &= ~np.array([g in ordre for g in G]); f = np.where(ok, f, 0)
        f = f + np.where(ok, d_*((vit[j] - vit[i])*u).sum(1), 0); F = np.zeros_like(A); np.add.at(F, i, f[:, None]*u); np.add.at(F, j, -f[:, None]*u); fm = max(fm, -sum(F[q] @ vers for q in T)); vit[:n] = (vit[:n] + F[:n]/m[:, None]*dt)*(1 - .5*dt); vit[T] = vers*V; vit[n:] = 0; P += vit*dt
    r = [role.get(q) for q in ix]; tenu = {}; [tenu.__setitem__((r[a], r[b]), tenu.get((r[a], r[b]), 0) + 1) for a, b, o, s in zip(i, j, ok, S) if o and not s and r[a] != r[b]]; dep = np.linalg.norm(P - A, axis=1)[:n]; print('   force maxi %.1f kN ; groupes laches dans l ordre : %s' % (fm/1000, ordre)); print('   liens encore entiers entre pieces :', {'%s-%s' % (a or 'caisse', b or 'caisse'): v for (a, b), v in tenu.items()}); print('   deplacement moyen :', {p: '%.0f mm' % (dep[[ix[q] for q in lib if role[q] == p]].mean()*1000) for p in PIECES if any(role[q] == p for q in lib)})
if __name__ == '__main__':
    K.copie(); pj = {'pare-chocs': 'vivace_bumper_R', 'elargisseur': 'fenderflare_R'}
    for t, f in (('jeu', os.path.join(C.OFF, 'gravel_SQ.pc')), ('nous', K.T + '/rally2_gravel.pc')):
        for nom, q, v in (('coin gauche vers l arriere', ('rb3ll', 'rb2ll', 'rb3lll'), (.35, 1, -.1)), ('milieu vers l arriere', ('rb2', 'rb2l', 'rb2r'), (0, 1, 0))): print(t, nom); essai(f, pj, q, v)
