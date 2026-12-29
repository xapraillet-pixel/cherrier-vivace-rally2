# Controle hors jeu : pieces montees, masse, puissance, stabilite, comparees a la voiture officielle.  python Outils/controle.py  VIVACE=<vivace assemble> devant : la version assemblee
import sys, os, json, math, collections, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import jb
V = os.path.join(ICI, '..', 'Voiture du jeu'); M = os.environ.get('VIVACE') or os.path.join(ICI, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace'); OFF = os.path.join(V, 'vehicles', 'vivace'); P = jb.load_parts([os.path.join(V, 'vehicles'), os.path.join(V, 'common_jbeam'), M]); DT = 5e-4
def fusion(O, cle):
    o = {}
    for p in O:
        for k, v in (P[p].get(cle) or {}).items():
            if k[:1] == '$' and isinstance(v, str): continue          # formule de Tuning ('$=$r2_bang*0.5') : calculee par le jeu, sans effet sur la puissance
            if k[:2] == '$*': o[k[2:]] = o.get(k[2:], 1)*v
            elif k[:2] == '$+': o[k[2:]] = o.get(k[2:], 0) + v
            else: o[k] = v
    return o
def lin(t, x):
    t = sorted(t)
    for (a, b), (c, d) in zip(t, t[1:]):
        if x <= c: return b + (d - b)*(x - a)/(c - a)
    return t[-1][1]
def moteur(O, impr=True):
    e, t = fusion(O, 'mainEngine'), fusion(O, 'turbocharger'); B = [r[:2] for r in e['torque'] if isinstance(r[0], float)]; wg = t['wastegateStart'][-1]; R = []
    for n in range(1500, int(e['revLimiterRPM']) + 1, 250):
        av = math.sqrt(max(.9*n/e['maxRPM']*min(lin([[r[0], r[2]] for r in t['engineDef']], n), 1)*t['maxExhaustPower'] - t['frictionCoef'], 0)/t['backPressureCoef']); p = min(lin([r[:2] for r in t['pressurePSI']], av/.10472), wg)
        T = lin(B, n)*(1 + 8.7e-6*p*6894.757*lin([r[:2] for r in t['engineDef']], n)) - e['friction'] - e['dynamicFriction']*n*.10472; R.append((n, p*.0689476, T, T*n*.10472/735.499))
    if impr: print('   tr/min bar Nm ch :', '  '.join('%d %.2f %.0f %.0f' % r for r in R if r[0] % 500 == 0)); a = max(R, key=lambda r: r[3]); b = max(R, key=lambda r: r[2]); print('   MAX %.0f ch a %d, %.0f Nm a %d' % (a[3], a[0], b[2], b[0]))
    return e, t, B
def stab(nd, bm):
    nm = list(nd); ix = {n: i for i, n in enumerate(nm)}; N = len(nm); X = np.array([nd[n]['pos'] for n in nm]); K = np.zeros((3*N, 3*N)); C = K.copy(); m = np.repeat([nd[n]['w'] for n in nm], 3); manq = set()
    for a, b, c, p in bm:
        if a not in ix or b not in ix:
            if not c.get('optional'): manq.add((a, b, p))
            continue
        k = jb.num(c.get('beamSpring'), 4.3e6); d = max(jb.num(c.get('beamDamp'), 580), jb.num(c.get('beamDampRebound'), 0))
        if 'BOUNDED' in str(c.get('beamType', '')): k = max(k, jb.num(c.get('beamLimitSpring'), 0)); d = max(d, jb.num(c.get('beamLimitDamp'), 0))
        if 'SUPPORT' in str(c.get('beamType', '')): continue
        i, j = ix[a], ix[b]; u = X[i] - X[j]; L = np.linalg.norm(u)
        if L < 1e-6: continue
        u = np.outer(u, u)/L**2
        for A, q in ((K, max(k, 0)), (C, max(d, 0))):
            A[3*i:3*i+3, 3*i:3*i+3] += q*u; A[3*j:3*j+3, 3*j:3*j+3] += q*u; A[3*i:3*i+3, 3*j:3*j+3] -= q*u; A[3*j:3*j+3, 3*i:3*i+3] -= q*u
    s = 1/np.sqrt(m); w, V = np.linalg.eigh(s[:, None]*(DT*DT*K + 2*DT*C)*s); f = math.sqrt(np.linalg.eigvalsh(s[:, None]*K*s)[-1])/2/math.pi; e = (V[:, -1].reshape(-1, 3)**2).sum(1); return w[-1], f, [nm[i] for i in np.argsort(-e)[:4]], manq
def poses(parts):                                        # chaque pose compte, avec les variables de son emplacement ($seatID) : jb.assemble ne garde qu'une fois une piece montee deux fois
    L = []
    def va(p, vs, d):
        if p not in P or d > 25: return
        L.append((p, vs))
        for n, defaut, o in jb.slots_of(P[p]):
            c = parts.get(n, defaut)
            if c: va(c, {**vs, **(o.get('variables') or {})}, d + 1)
    va('vivace', {}, 0); return L
def pesee(parts, nd):                                    # masse des noeuds a sec, sans equipage : [(masse, position)], et masse des occupants
    par = collections.defaultdict(list); vus = set(); S = []; occ = 0.
    for n, x in nd.items(): par[x['part']].append((n, x))
    for p, vs in poses(parts):
        for n, x in par.get(p, []):
            k = n
            for a in sorted(vs, key=len, reverse=True): k = k.replace(a, str(vs[a]))
            if k in vus: continue                        # meme nom : le jeu n'en garde qu'un
            vus.add(k)
            if P[p].get('slotType') == 'seat_occupant': occ += x['w']
            else: S.append((x['w'], x['pos']))
    return S, occ
def voiture(pcf):
    pc = jb.parse(open(pcf, encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); jb.inconnus.clear(); nd, bm, v = jb.build(P, O, pc.get('vars')); print('\n==', os.path.basename(pcf), len(O), 'pieces')
    print('   pieces demandees mais non montees :', [(k, x) for k, x in pc['parts'].items() if x and x not in O]); print('   pieces inconnues :', [x for x in pc['parts'].values() if x and x not in P], ' positions non lues :', len(jb.inconnus))
    r = 0
    for a in 'FR':
        q = {}
        for p in O:
            for x in P[p].get('pressureWheels', []):
                if isinstance(x, dict) and (p.startswith('wheel_') or p.startswith('tire_')) and (p.endswith('_' + a) or p.startswith('tire_' + a)): q.update({k: jb.resolve(y, v) for k, y in x.items()})
        r += 2*2*q['numRays']*(q['hubNodeWeight'] + q['nodeWeight'])
    S, occ = pesee(pc['parts'], nd); W = sum(w for w, _ in S); fuel = float(v['fuel'])*.745; cg = sum(q[1]*w for w, q in S)/W; z = sum(q[2]*w for w, q in S)/W
    print('   masse : noeuds %.0f + roues %.0f + divers 24 = %.0f kg a sec, %.0f kg avec %.0f L ; avant %.1f %% ; hauteur CG %.3f ; occupants du jeu en plus %.1f kg' % (W, r, W + r + 24, W + r + 24 + fuel, v['fuel'], 100*(1.338 - cg)/2.68, z, occ))
    e = moteur(O); w, f, n, mq = stab(nd, bm); print('   stabilite globale %.2f (limite 4), mode maxi %.0f Hz sur %s ; poutres orphelines %d %s' % (w, f, n, len(mq), sorted(mq)[:3])); g = [jb.resolve(x, v) for x in fusion(O, 'gearbox')['gearRatios']][2:]; fd = float(v['finaldrive_F']); print('   vitesses a 7 300 tr/min :', ['%.0f' % (7300/60/x/fd*2*math.pi*.318*3.6) for x in g])
    return O
if __name__ == '__main__':
    for f in (OFF + '/gravel_SQ.pc', M + '/rally2_gravel.pc', OFF + '/asphalt_SQ.pc', M + '/rally2_asphalt.pc'): voiture(f)
