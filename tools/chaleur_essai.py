# Essai du calcul de chaleur (cherrier_rally2_heat.lua) hors du jeu : depart froid, liaison, speciale de 5 min, arret.   python Outils/chaleur_essai.py   -> Rendus/echappement_temperatures.png
import os, re, sys
I = os.path.dirname(os.path.abspath(__file__)); t = open(I + '/essai_ecu.py', encoding='utf8').read(); i = t.index("L = ctypes.CDLL"); j = t.index("def lua(x)"); import ctypes; exec(t[i:j])
C = (I + '/../3D/montage_chaleur/lua/controller/cherrier_rally2_heat.lua').replace('\\', '/'); ANC = """
LOGN=0 LOGL='' log=function(a,b,c) LOGN=LOGN+1 LOGL=c end FAC={} NC=0 WET=false color=function(r,g,b) assert(r>=0 and r<=255 and g<=255 and r==math.floor(r)) return {r,g,b} end
obj={getEnvTemperature=function() return 293.15 end,inWater=function() return WET end,setMaterialEmissiveFactor=function(_,i,c) assert(i) FAC[i]=c NC=NC+1 end}
v={data={_materials={triggers={{orgMat='cherrier_rally2_header',msc=4},{orgMat='cherrier_rally2_turbine',msc=5},{orgMat='autre',msc=6}}}}} electrics={values={airspeed=0}}
eng={outputAV1=0,maxAV=785,instantEngineLoad=0,ignitionCoef=1,thermals={},requiredEnergyType='gasoline',engineNodeID=1} powertrain={getDevice=function() return eng end}
H=dofile('%s') H.init()
DT=.0165 T=0 S={} P=5 function va(dur,rpm,load,als,psi,v_) eng.outputAV1=rpm*.10472 eng.instantEngineLoad=load electrics.values.alsActive=als~=nil electrics.values.alsState=als or 'off' electrics.values.turboBoost=psi electrics.values.airspeed=v_ or 25
 local n=math.floor(dur/DT+.5) for k=1,n do H.updateGFX(DT) T=T+DT if T>=#S/2 then local a,b=H.getTemperatures() local f,g=FAC[4] or {0,0},FAC[5] or {0,0} S[#S+1]=string.format('%%.1f %%.1f %%.1f %%d %%d',T,a,b,f[1],g[1]) end end end
function liaison(d) for k=1,math.floor(d/20) do va(8,2800,.22,nil,1,17) va(4,3300,.45,nil,4,20) va(5,2200,0,nil,0,15) va(3,900,.08,nil,0,0) end end
function speciale(d,als) for k=1,math.floor(d/12) do va(4,5600,1,nil,19,30) va(1.8,4800,0,als,8,24) va(2.2,4600,.55,nil,12,20) va(2.5,5800,1,nil,19,28) va(1.5,4500,0,als,8,22) end end
""" % C
def essai(x): return run(ANC + x)
if __name__ == '__main__':
    F = essai("va(60,1000,.08,nil,0,0) liaison(600) speciale(300,'high') eng.ignitionCoef=0 va(240,0,0,nil,0,0) return table.concat(S,'\\n')"); A = [[float(x) for x in l.split()] for l in F.split('\n')]; q = lambda a, b, k: max(r[k] for r in A if a <= r[0] < b)
    print('ralenti 60 s : collecteur %.0f, turbine %.0f C' % (q(0, 60, 1), q(0, 60, 2))); print('liaison 10 min, maxi : %.0f / %.0f C, lumiere %d' % (q(60, 660, 1), q(60, 660, 2), max(q(60, 660, 3), q(60, 660, 4))))
    for s in (15, 30, 60, 120, 299): r = min(A, key=lambda r: abs(r[0] - 660 - s)); print('speciale %3d s : %.0f / %.0f C, lumiere %d / %d sur 255' % (s, *r[1:]))
    print('speciale, maxi : %.0f / %.0f C' % (q(660, 960, 1), q(660, 960, 2)))
    for k, n in ((1, 'collecteur'), (2, 'turbine')): print(n, 'apres coupure, repasse sous 550 C en %.0f s' % (next(r[0] for r in A if r[0] > 960 and r[k] < 550) - 960))
    for n in ("'low'", 'nil'): B = [l.split() for l in essai("va(60,1000,.08,nil,0,0) liaison(120) speciale(300,%s) return table.concat(S,'\\n')" % n).split('\n')]; print('speciale, anti-lag', n, ': maxi %.0f / %.0f C' % (max(float(r[1]) for r in B), max(float(r[2]) for r in B)))
    print('pleine charge continue 3 min : ' + essai("va(180,6500,1,nil,19,45) local a,b=H.getTemperatures() return string.format('%.0f / %.0f C',a,b)"))
    for dt in (.005, .05, .1, .4): print('images %3.0f/s : ' % (1/dt) + essai("DT=%g speciale(300,'high') local a,b=H.getTemperatures() return string.format('%%.0f / %%.0f C, %%d appels',a,b,NC)" % dt))
    print('journal : ' + essai("speciale(60,'high') return LOGN..' lignes, derniere : '..LOGL"))
    print('remise a zero : ' + essai("speciale(120,'high') H.reset() local a,b=H.getTemperatures() assert(FAC[4][1]==0 and electrics.values.cr2_heat_header==0) return a..' '..b"))
    print('moteur casse a chaud, 60 s : ' + essai("speciale(200,'high') eng.isDisabled=true va(60,0,0,nil,0,0) return string.format('%.0f / %.0f C',H.getTemperatures())"))
    print('dans l eau, 5 s : ' + essai("speciale(200,'high') WET=true va(5,0,0,nil,0,0) return string.format('%.0f / %.0f C',H.getTemperatures())"))
    for n, x in (('sans turbo', 'speciale(120,nil) electrics.values.turboBoost=nil for k=1,900 do H.updateGFX(.0165) end'), ('sans moteur', 'eng=nil H.init() for k=1,900 do H.updateGFX(.0165) end'), ('moteur electrique', "eng={requiredEnergyType='electricEnergy'} H.init() for k=1,900 do H.updateGFX(.0165) end"), ('sans matiere', 'v.data._materials=nil H.init() speciale(60,nil)'), ('valeurs absentes', "eng={thermals={}} electrics.values={} H.init() for k=1,900 do H.updateGFX(.0165) end")): print('%-18s ok, %s' % (n, essai(x + " return string.format('%.0f / %.0f C',H.getTemperatures())")))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
    f, a = p.subplots(figsize=(12, 5.2)); m = [r[0]/60 for r in A]; a.axhspan(550, 700, color='#5a0a00', alpha=.18, lw=0); a.axhspan(700, 850, color='#c01800', alpha=.18, lw=0); a.axhspan(850, 1000, color='#ff6a00', alpha=.18, lw=0)
    a.plot(m, [r[1] for r in A], color='#b3261e', lw=1.6, label='Collecteur'); a.plot(m, [r[2] for r in A], color='#1f4e79', lw=1.6, label='Carter de turbine')
    for x, n in ((0, 'Départ'), (1, 'Liaison'), (11, 'Spéciale'), (16, 'Moteur coupé')): a.axvline(x, color='#999', lw=.7); a.text(x + .1, 965, n, fontsize=10)
    for y, n in ((562, 'rouge très sombre'), (712, 'rouge cerise'), (862, 'orange sombre')): a.text(.1, y, n, fontsize=8, color='#555')
    a.set_xlim(0, 20); a.set_ylim(0, 1000); a.set_xlabel('minutes'); a.set_ylabel('°C'); a.legend(loc='center left', bbox_to_anchor=(0, .3), frameon=False); [a.spines[k].set_visible(False) for k in ('top', 'right')]; f.tight_layout(); f.savefig(I + '/../Rendus/echappement_temperatures.png', dpi=110)
