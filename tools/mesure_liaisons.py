# Mesure hors jeu : hauteur, debattement, frequence, amortissement, carrossage et direction.   python Outils/mesure_liaisons.py
# Demi-train droit resolu par ses longueurs de biellettes : les noeuds de caisse sont fixes, le porte-moyeu bouge.
import sys, os, math, io, contextlib, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import controle as c, jb
AV = dict(mob=['fh1r', 'fh3r', 'fh4r', 'fh5r', 'fw1r', 'fw1rr'], bas='fh1r', haut='fs1r', coul='fh4r', axe=('fw1r', 'fw1rr'), y=-1.342, rack=('fh6r', 'fx5l'))
AR = dict(mob=['rh1r', 'rh2r', 'rh3r', 'rh4r', 'rw1r', 'rw1rr'], bas='rh1r', haut='rs1r', coul='rh4r', axe=('rw1r', 'rw1rr'), y=1.338, rack=None)
class Train:
    def __init__(s, nd, bm, t):
        s.t = t; s.nd = nd; s.X0 = {n: np.array(nd[n]['pos'], float) for n in nd}; s.i = {n: k for k, n in enumerate(t['mob'])}; s.L = []
        for a, b, q, p in bm:
            if (a in s.i or b in s.i) and a in s.X0 and b in s.X0 and str(q.get('beamType', 'NORMAL')).strip('|') == 'NORMAL' and jb.num(q.get('beamSpring'), 0) > 1.5e6: s.L.append((a, b, np.linalg.norm(s.X0[a] - s.X0[b])*jb.num(q.get('beamPrecompression'), 1)))
        s.L0 = np.linalg.norm(s.X0[t['bas']] - s.X0[t['haut']])
    def pose(s, strut, rack=0., x=None):
        t = s.t; x = np.concatenate([s.X0[n] for n in t['mob']]) if x is None else x.copy(); F = dict(s.X0)
        if t['rack']: F[t['rack'][0]] = F[t['rack'][0]] + np.array([rack, 0, 0])
        def res(x):
            P = lambda n: x[3*s.i[n]:3*s.i[n]+3] if n in s.i else F[n]
            r = [np.linalg.norm(P(a) - P(b)) - l for a, b, l in s.L]; u = P(t['haut']) - P(t['bas']); l = np.linalg.norm(u); u = u/l; w = P(t['coul']) - P(t['bas']); return np.array(r + list(w - w.dot(u)*u) + [l - strut])
        for _ in range(12):
            r = res(x); J = np.array([(res(x + d) - r)/1e-6 for d in np.eye(len(x))*1e-6]).T; dx = np.linalg.lstsq(J, -r, rcond=1e-9)[0]; x = x + dx
            if abs(dx).max() < 1e-8: break
        a, b = (x[3*s.i[n]:3*s.i[n]+3] for n in t['axe']); e = a - b; e = e/np.linalg.norm(e)
        if e[0] < 0: e = -e
        return dict(x=x, z=(a[2] + b[2])/2, y=(a[1] + b[1])/2, voie=(a[0] + b[0])/2, braq=math.degrees(math.atan2(e[1], e[0])), carr=math.degrees(math.asin(e[2])), res=abs(res(x)).max())
def poutre(O, v, a, b, cle):
    """options cumulees de toutes les poutres a-b des pieces montees qui portent la cle demandee"""
    R = []
    for p in O:
        ctx = {}
        for r in P[p].get('beams', [])[1:]:
            if isinstance(r, dict): ctx.update(r); continue
            if set(r[:2]) == {a, b}:
                o = dict(ctx); [o.update(x) for x in r[2:] if isinstance(x, dict)]; o = {k: jb.resolve(x, v) for k, x in o.items()}
                if cle in o: R.append(o)
    return R
P = c.P
def mesure(pcf, change=None, parle=True):
    pc = jb.parse(open(pcf, encoding='utf8').read()); pc['parts'].update(change or {}); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc.get('vars')); out = {}
    with contextlib.redirect_stdout(io.StringIO()): pass
    m = {n: nd[n]['w'] for n in nd}; roue = {}
    for a in 'FR':
        q = {}
        for p in O:
            for x in P[p].get('pressureWheels', []):
                if isinstance(x, dict) and (p.startswith('wheel_') or p.startswith('tire_')) and (p.endswith('_' + a) or p.startswith('tire_' + a)): q.update({k: jb.resolve(y, v) for k, y in x.items()})
        roue[a] = 2*q['numRays']*(q['hubNodeWeight'] + q['nodeWeight'])
    M = sum(m.values()) + float(v['fuel'])*.745 + 24; Y = (sum(nd[n]['pos'][1]*m[n] for n in nd) + .9*float(v['fuel'])*.745 - 1.2*24)/M; fav = (1.338 - Y)/2.68
    for nom, t, a, s in (('avant', AV, 'F', 'f'), ('arriere', AR, 'R', 'r')):
        T = Train(nd, bm, t); nsm = sum(m[n] for n in t['mob']) + sum(m[n]/2 for n in ('arb%s3r' % s,) if n in m); W = (M*(fav if a == 'F' else 1 - fav)/2 - nsm)*9.81
        R = [o for o in poutre(O, v, s + 'h4r', s + 's4r', 'precompressionRange')][0]; k, pre = R['beamSpring'], R['precompressionRange']; av = poutre(O, v, s + 'h1r', s + 's1r', 'shortBoundRange'); dur = min(o['shortBoundRange'] for o in av if jb.num(o.get('beamLimitSpring'), 0) > 1e6); mou = [o for o in av if 1e4 < jb.num(o.get('beamLimitSpring'), 0) < 1e6][0]; lon = min(o['longBoundRange'] for o in av if jb.num(o.get('beamLimitSpring'), 0) > 1e6)
        bump = [o for o in poutre(O, v, s + 'h1r', s + 's1r', 'name') if str(o.get('name', '')).startswith('shock')][0]; reb = [o for o in av if jb.num(o.get('beamDampRebound'), 0) > 0 and jb.num(o.get('beamLimitSpring'), 0) == 0][-1]
        def force(d):                                    # d : enfoncement de la jambe depuis le dessin ; ressort principal + aide en serie + butee progressive
            f = k*(pre + d); aide = 15000*(.07 if 'asphalt' in str(pc['parts']['vivace_rally_coilover_' + a]) or a == 'F' else .10)
            if f < aide: f = max((pre + d + aide/15000)/(1/k + 1/15000), 0)
            e = max(d - mou['shortBoundRange'], 0); return max(f, 0) + mou['beamLimitSpring']*e
        z = lambda d: T.pose(T.L0 - d); h = 1e-3; mr = lambda d: 2*h/((z(d + h)['z'] - z(d - h)['z']) or 1e-9)     # jambe / roue
        lo, hi = -.15, dur
        for _ in range(22):
            mid = (lo + hi)/2; lo, hi = (mid, hi) if force(mid)*mr(mid) < W else (lo, mid)
        d0 = (lo + hi)/2; r0 = mr(d0); z0 = z(d0); e = 1e-3; kw = (force(d0 + e) - force(d0 - e))/2/e*r0**2; ms = W/9.81; fr = math.sqrt(kw/ms)/2/math.pi; cc = 2*math.sqrt(kw*ms); zb = z(dur); zm = z(mou['shortBoundRange']); zd = z(-min(lon, .17))
        out[nom] = dict(suspendu=ms, ressort=k, hauteur=(z(0.)['z'] - z0['z'])*1000, choc=(zb['z'] - z0['z'])*1000, mou=(zm['z'] - z0['z'])*1000, detente=(z0['z'] - zd['z'])*1000, freq=fr, comp=bump['beamDamp']*r0**2/cc, compv=bump['beamDampFast']*r0**2/cc, det=reb['beamDampRebound']*r0**2/cc, detv=reb['beamDampReboundFast']*r0**2/cc, carr=z0['carr'], gain=(z(d0 + .05)['carr'] - z0['carr']), mr=r0, res=z0['res'], etat=dict(T=T, d0=d0, dur=dur, lon=min(lon, .17), rack=0.))
        if parle: o = out[nom]; print('   %-7s ressort %6.0f, %3.0f kg suspendus par roue, caisse a %+.0f mm du dessin | choc %3.0f mm avant butee dure (butee molle a %3.0f), detente %3.0f, total %3.0f | %.2f Hz | amortissement lent %.2f / %.2f, rapide %.2f / %.2f | carrossage %+.1f deg, %+.1f sur 50 mm | jambe/roue %.2f' % (nom, k, ms, o['hauteur'], o['choc'], o['mou'], o['detente'], o['choc'] + o['detente'], fr, o['comp'], o['det'], o['compv'], o['detv'], o['carr'], o['gain'], r0))
        if t['rack']:
            hy = [r for p in O for r in P[p].get('hydros', [])[1:] if isinstance(r, list) and t['rack'][0] in r[:2]][0]; f = [x for x in hy if isinstance(x, dict)][0]; cr = abs(f['factor'])*np.linalg.norm(T.X0[t['rack'][0]] - T.X0[t['rack'][1]]); vol = f['steeringWheelLock']; g = [T.pose(T.L0 - d0, r)['braq'] - z0['braq'] for r in (-cr, -cr*.05, cr*.05, cr)]; out['direction'] = dict(cremaillere=cr*1000, volant=2*vol, braq=(abs(g[0]), abs(g[3])), demul=.05*vol*2/abs(g[2] - g[1]), moyen=2*vol/abs(g[3] - g[0])); out[nom]['etat']['rack'] = cr
            i, e_ = max(out['direction']['braq']), min(out['direction']['braq']); ray = 2.68/math.sin(math.radians(e_))
            if parle: print('   direction : cremaillere +/-%.0f mm, volant %.0f deg de butee a butee, roues %.0f / %.0f deg, demultiplication %.1f au centre, %.1f en moyenne, rayon de braquage exterieur environ %.1f m' % (cr*1000, 2*vol, i, e_, out['direction']['demul'], out['direction']['moyen'], ray))
    return out
if __name__ == '__main__':
    for f in (c.OFF + '/gravel_SQ.pc', c.M + '/rally2_gravel.pc', c.OFF + '/asphalt_SQ.pc', c.M + '/rally2_asphalt.pc'): print('==', os.path.basename(f)); mesure(f)
