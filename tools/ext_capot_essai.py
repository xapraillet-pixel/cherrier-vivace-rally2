# Essai du capot hors du jeu : fermeture, une attache ouverte, les deux, refermeture. Points du capot libres, caisse fixe ; raideurs, butees, verins et forces lus dans les jbeam ; force d'ouverture et de fermeture comme advancedCouplerControl.   python Outils/ext_capot_essai.py
# Limites : pas de contact capot / caisse hors butees, pas de casse, caisse rigide. Sert a regler les efforts et a comparer au capot du jeu, seul l'essai en jeu valide.
import os, sys, copy, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb, ext_attaches as AT
R = I + '/../'; num = jb.num; P = jb.load_parts([R + 'Voiture du jeu/vehicles', R + '3D/montage_ext', R + '3D/montage_rampe'])
def lignes(L, cle=2):
    e = {}
    for r in L[1:]:
        if isinstance(r, dict): e.update(r)
        else: yield r[:cle] if cle == 2 else r[:4], {**e, **next((x for x in r[cle:] if isinstance(x, dict)), {})}
class Capot:
    def __init__(s, *parts):
        X, m = {}, {}; fixe = {r[0]: r[1:4] for n in ('vivace_body', 'vivace_bumper_F') for r, _ in lignes(P[n]['nodes'], 4)}; [fixe.update({r[0]: r[1:4]}) for f in ('vivace_fender_FL', 'vivace_fender_FR') if f in P for r, _ in lignes(P[f]['nodes'], 4)]
        for d in parts:
            for r, o in lignes(d['nodes'], 4): X[r[0]] = r[1:4]; m[r[0]] = num(o.get('nodeWeight'), 25)
        s.N = list(X); s.n = len(s.N); T = {**fixe, **X}; s.T = s.N + [k for k in fixe if k not in X]; ix = {k: i for i, k in enumerate(s.T)}; s.ix = ix; s.X = np.array([T[k] for k in s.T], float); s.m = np.array([m[k] for k in s.N]); s.W = np.zeros_like(s.X); B = []
        for d in parts:
            for (a, b), o in lignes(d['beams']):
                if a not in ix or b not in ix: continue
                L = np.linalg.norm(s.X[ix[a]] - s.X[ix[b]]); t = str(o.get('beamType', '')); r = L*num(o.get('beamPrecompression'), 1.); lo, hi, kl, dl = -1e9, 1e9, 0, 0
                if 'BOUNDED' in t: q, l = o.get('shortBoundRange'), o.get('longBoundRange'); lo = r - (q if isinstance(q, float) else r*num(o.get('beamShortBound'), 1.)); hi = r + (l if isinstance(l, float) else r*num(o.get('beamLongBound'), 1.)); kl = num(o.get('beamLimitSpring'), 1.); dl = num(o.get('beamLimitDamp'), 1.)
                B.append((ix[a], ix[b], num(o.get('beamSpring'), 4.3e6), num(o.get('beamDamp'), 580), r, lo, hi, kl, dl, 'SUPPORT' in t, num(o.get('beamDeform'), 1e30)))
        s.B = np.array(B, float); s.a, s.b = s.B[:, 0].astype(int), s.B[:, 1].astype(int); s.pinces = {}; s.forces = {}; s.t = 0; s.att = lambda q: s.X[ix[q]].copy()
    def pas(s, T, dt=.0002, vent=0.):
        K, D, r, lo, hi, kl, dl, su, df = s.B[:, 2:].T; su = su > 0; mi = np.r_[s.m, np.full(len(s.T) - s.n, 1e9)]; vmax = 0; fm = 0; h4 = [s.ix[q] for q in ('h4', 'h4l', 'h4r')]; tr = []
        for _ in range(int(T/dt)):
            d = s.X[s.b] - s.X[s.a]; L = np.maximum(np.linalg.norm(d, axis=1), 1e-9); u = d/L[:, None]; v = ((s.W[s.b] - s.W[s.a])*u).sum(1); on = ~(su & (L > r)); ov = np.where(L > hi, L - hi, np.where(L < lo, L - lo, 0)); f = np.where(on, K*(L - r) + D*v, 0) + kl*ov + np.where(ov != 0, dl*v, 0); fm = np.maximum(fm, abs(f)/df)
            F = np.zeros_like(s.X); np.add.at(F, s.a, f[:, None]*u); np.add.at(F, s.b, -f[:, None]*u); F[:, 2] -= 9.81*mi; F[h4, 2] += vent/3
            for i, j, mag, fin in s.forces.values():
                if s.t < fin: e = s.X[j] - s.X[i]; e /= max(np.linalg.norm(e), 1e-6); F[i] -= mag*e; F[j] += mag*e
            W = s.W + F/mi[:, None]*dt; W[s.n:] = 0
            for i, j in s.pinces.values(): W[[i, j]] = 0 if max(i, j) >= s.n else (mi[i]*W[i] + mi[j]*W[j])/(mi[i] + mi[j])
            s.W = W; s.X = s.X + W*dt; s.t += dt; vmax = max(vmax, np.linalg.norm(W[h4], axis=1).max()); tr.append(s.X[h4[0], 2])
        s.pli = fm.max(); return vmax
def leve(c, z0): return {q: round(float(c.att(q)[2] - z0[q])*1000) for q in ('h4r', 'h4', 'h4l')}
def essai(nom, *p, vent=0):
    c = Capot(*p); z0 = {q: c.att(q)[2] for q in ('h4r', 'h4', 'h4l')}; ix = c.ix; print('== %s : %d points, %.1f kg' % (nom, c.n, c.m.sum())); deux = 'hoodLatchCouplerL' in p[0]
    cp = {k: v for k, v in p[0].items() if k.startswith('hood') and k.endswith(('Coupler', 'CouplerL', 'CouplerR'))}; val = lambda k, q: num(cp[k][q], 0) + sum(num(x.get(k, {}).get('$+' + q), 0) for x in p[1:])
    for k, q in cp.items(): r = q['couplerNodes'][1]; c.pinces[k] = (ix[r[0]], ix[r[1]])
    c.pas(.5); print('   ferme : capot leve de (mm)', leve(c, z0), '| effort maxi / pli %.2f' % c.pli)
    def lache(k):
        r = cp[k]['couplerNodes'][1]; o = r[-1] if isinstance(r[-1], dict) else {}; c.pinces.pop(k, 0); autre = [q for q in c.pinces]
        if not (cp[k].get('openForceConditions') and autre): c.forces['o'] = (ix[o.get('forceCid1', r[0])], ix[o.get('forceCid2', r[1])], val(k, 'openForceMagnitude'), c.t + val(k, 'openForceDuration'))
    def ferme(k):
        r = cp[k]['couplerNodes'][1]; o = r[-1] if isinstance(r[-1], dict) else {}; i, j = ix[r[0]], ix[r[1]]; dur = val(k, 'closeForceDuration'); c.forces['f'] = (ix[o.get('forceCid1', r[0])], ix[o.get('forceCid2', r[1])], -val(k, 'closeForceMagnitude'), c.t + dur); t0 = c.t; vm = 0
        while c.t < t0 + dur + .3:
            vm = max(vm, c.pas(.01)); e = np.linalg.norm(c.X[i] - c.X[j])
            if e < num(r[3], .01): c.X[j if j < c.n else i] = c.X[i if j < c.n else j]; c.pinces[k] = (i, j); c.forces.pop('f'); print('   refermeture %s : prise en %.2f s, bout du capot %.1f m/s au plus' % (k[-1:], c.t - t0, vm)); return
        print('   refermeture %s : PAS PRISE, reste %.0f mm' % (k[-1:], e*1000))
    if deux:
        lache('hoodLatchCouplerL'); c.pas(.6); print('   attache gauche ouverte seule :', leve(c, z0)); v = c.pas(.6, vent=300); print('   et 300 N d\'air sous le nez :', leve(c, z0), '| effort maxi / pli %.2f' % c.pli); c.pas(.4); lache('hoodLatchCouplerR')
    else: lache('hoodLatchCoupler'); c.pas(.4); print('   loquet ouvert :', leve(c, z0)); lache('hoodCatchCoupler')
    v = 0
    for i in range(5): v = max(v, c.pas(.5)); print('   ouvert, %.1f s :' % ((i + 1)*.5), leve(c, z0)['h4'], 'mm', end='')
    print(' | %.1f m/s au plus, effort maxi / pli %.2f' % (v, c.pli))
    if deux: ferme('hoodLatchCouplerL'); ferme('hoodLatchCouplerR')
    else: ferme('hoodCatchCoupler')
    c.pas(.3); print('   a la fin :', leve(c, z0))
if __name__ == '__main__':
    essai('capot du jeu', P['vivace_hood']); a = copy.deepcopy(P['vivace_hood_works_rally2']); essai('notre capot, tel qu\'installe', a) if 'hoodLatchCouplerL' not in a else 0; h = np.array((.4455, -1.8222, .8498)); d = AT.capot(copy.deepcopy(a), h); essai('notre capot, deux attaches', d); r = copy.deepcopy(P['vivace_rallylights_works_rally2']); r.update({k: {'$+' + x: 15. for x in ('openForceMagnitude', 'closeForceMagnitude')} for k in ('hoodLatchCouplerL', 'hoodLatchCouplerR')}); essai('avec la rampe', d, r)
