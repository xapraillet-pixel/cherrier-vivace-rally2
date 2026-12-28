# Temperatures hors jeu, avec les formules du jeu (combustionEngineThermals.lua et wheels.lua).   python Outils/mesure_chaleur.py
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import controle as c, jb
P = c.P
def lis(pcf):
    pc = jb.parse(open(pcf, encoding='utf8').read()); O = jb.assemble(P, pc['parts'], 'vivace'); nd, bm, v = jb.build(P, O, pc.get('vars')); return O, nd, v
def eau(O, nd, v, vit, charge, air=20., rpm=5500, duree=1500.):
    e = c.fusion(O, 'mainEngine'); t = c.fusion(O, 'turbocharger'); w = rpm*.10472; B = [r[:2] for r in e['torque'] if isinstance(r[0], float)]
    av = math.sqrt(max(.9*rpm/e['maxRPM']*min(c.lin([[r[0], r[2]] for r in t['engineDef']], rpm), 1)*t['maxExhaustPower'] - t['frictionCoef'], 0)/t['backPressureCoef']); p = min(c.lin([r[:2] for r in t['pressurePSI']], av/.10472), t['wastegateStart'][-1])
    brut = c.lin(B, rpm)*(1 + 8.7e-6*p*6894.757*c.lin([r[:2] for r in t['engineDef']], rpm)); be = e.get('burnEfficiency', .35); eff = c.lin([r[:2] for r in be], 1.) if isinstance(be, list) else be
    bloc = sum(n['w'] for n in nd.values() if 'engine_block' in str(n['p'].get('engineGroup', ''))) or 90.; sp = 910 if 'alum' in str(e.get('engineBlockMaterial', 'iron')) else 450
    Cc, Co, Cw, Cb = e['coolantVolume']*4000*1.0, e.get('oilVolume', 5)*.86*1800, max(bloc/100, 4)*sp, bloc*sp; kb = e.get('engineBlockAirCoolingEfficiency', 50); kr = e['radiatorArea']*e['radiatorEffectiveness']; ko = e.get('oilRadiatorArea', 0)*e.get('oilRadiatorEffectiveness', 0); th = e.get('thermostatTemperature', 90); tho = e.get('oilThermostatTemperature', 110)
    burn = brut*w*charge*(1/eff - 1); pomp = e['dynamicFriction']*w*w; fr = e['friction']*w; T = th - 10.; W = T; H = T; K = T; dt = .02; mx = [T, W, H, K]
    for i in range(int(duree/dt)):
        fan = e['radiatorFanMaxAirSpeed'] if T >= e['radiatorFanTemperature'] else 0; s = max(vit/3.6*.8, fan); s = max(s/(15 + s), .1); a = min(max(T - th, 0), 1); ao = min(max(H - tho, 0), 1) if ko else 0
        wc, wo, wb = (W - T)*28000, (W - H)*100, (W - K)*5000; ca, cb = (T - air)*kr*a*s, (T - K)*24000; hb = (H - K)*300
        dW = (.5*burn + .5*pomp - wc - wo - wb)/Cw; W += dW*dt if Cw/33100 > dt else 0
        if Cw/33100 <= dt: W = (.5*burn + .5*pomp + T*28000 + H*100 + K*5000)/33100
        T += (wc - ca - cb)/Cc*dt; H += (fr + wo - (H - air)*ko*s*ao - (H - air)*60*s - hb)/Co*dt; K += (cb + wb - (K - air)*kb + hb)/Cb*dt
    return T, H, W, K, dict(rendement=eff, chaleur=round(.5*burn/1000), bloc=round(bloc), radiateur=kr, huile=ko)
PLAQ = {'semi-race': (.008462, -.0117, 1.5, 10.75, -.982), 'full-race': (.009231, -.0115, .8, 12.5, -.988)}
def frein(D, m, vent, plaq, masse, part, cycles, air=20.):
    """cycles : liste (vitesse avant, vitesse apres, deceleration g, temps jusqu'au prochain freinage) ; part : part du freinage sur cette roue"""
    A = math.pi*D*D/2*.7; Es, Ec = 1/(m*.15*450), 1/(m*.85*450); S = C = air; dt = .01; pic = 0; bas = 1.; q = PLAQ[plaq]; f = lambda T: min(max(1/(1 + math.exp(-(q[0]*T + q[2]))) + 1/(1 + math.exp(-(q[1]*T + q[3]))) + q[4], 0), 1)
    for v1, v2, g, pause in cycles:
        t1 = (v1 - v2)/3.6/(g*9.81)
        for k in range(int((t1 + pause)/dt)):
            t = k*dt; fre = t < t1; v = (v1/3.6 - g*9.81*t) if fre else v2/3.6 + (v1 - v2)/3.6*min((t - t1)/max(pause, .1), 1); E = masse*g*9.81*v*part if fre else 0
            sa = (40 + v*vent*5)*A*(S - air); ra = (S + 273.15)**4*5.67e-8*.75*A; sc = (S - C)*5500*A; co = (40 + v*vent*3.6)*A*(C - air); S = max(S + (E - sa - ra - sc)*dt*Es, air); C = max(C + (sc - co)*dt*Ec, air); pic = max(pic, S)
            if fre: bas = min(bas, f(S))
    return pic, C, bas
if __name__ == '__main__':
    for f in (c.OFF + '/gravel_SQ.pc', c.M + '/rally2_gravel.pc', c.M + '/rally2_asphalt.pc'):
        O, nd, v = lis(f); print('==', os.path.basename(f), eau(O, nd, v, 100, 1, duree=.02)[4])
        for vit, ch, air, nom in ((50, 1., 20, 'pleins gaz sans arret, 50 km/h'), (90, 1., 20, 'pleins gaz sans arret, 90 km/h'), (90, .65, 20, 'speciale, 90 km/h de moyenne'), (70, .65, 38, 'speciale lente, 38 degres'), (3, .10, 38, 'arrete au ralenti accelere')):
            r = eau(O, nd, v, vit, ch, air, 5500 if ch > .2 else 2500); print('   %-34s eau %3.0f (limite 120)  huile %3.0f (limite 150)  parois %3.0f (limite 160)' % (nom, r[0], r[1], r[2]))
    print('== freins avant asphalte, 1 270 + 150 kg, 65 % a l avant')
    for nom, cyc in (('speciale rapide : 140 a 60 toutes les 12 s, 10 min', [(140, 60, 1.1, 10.)]*50), ('descente : 110 a 45 toutes les 6 s, 5 min', [(110, 45, 1.05, 4.2)]*50), ('gros freinage : 190 a 50', [(190, 50, 1.2, 1.)])):
        for D, m in ((.300, 9.25), (.355, 10.25)): r = frein(D, m, 1.5, 'semi-race', 1420, .325, cyc); print('   %-52s %d mm : surface %4.0f, coeur %4.0f, mordant mini %.0f %%' % (nom, D*1000, r[0], r[1], 100*r[2]))
