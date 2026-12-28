# Cartographies moteur et repartition de freinage, avec le vrai turbocharger.lua du jeu, sans lancer BeamNG.   python Outils/essai_modes.py
import os, re
ICI = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(ICI, 'essai_ecu.py'), encoding='utf8').read(); __file__ = os.path.join(ICI, 'essai_ecu.py'); exec(s[:s.index("run(BASE)\n")])
NEUF = VEH + '/lua/controller/cherrier_rally2_ecu.lua'
PASSE = '''math.randomseed(7) local o={} local function n() local b,w=electrics.values.turboBoost*.0689,son() o[#o+1]=string.format('%.5f/%.4f/%.4f/%d',b,w,ANTI,PLAY) end
for r=1,3 do for k=1,200 do pas(4500+k*9,1,0) n() end for k=1,150 do pas(6300-k*17,0,1) n() end for k=1,40 do pas(4000,.6,0) n() end end return table.concat(o,' ')'''
def essai(ecu, mode): run(BASE.replace(NEUF, ecu)); run('electrics.values.cr2_mode=%s' % mode); return run(PASSE).split()
A = essai(NEUF, 'nil'); print('SPECIALE :', 'meme chose avec et sans le tableau de bord', A == essai(NEUF, 3), '; liaison differente', A != essai(NEUF, 1), '(%d mesures)' % len(A))
print(run(BASE + '''
local o={} local function etat(n) local lo,hi=9,0 for k=1,200 do pas(4500,1,0) if k>100 then local b=electrics.values.turboBoost*.0689 lo=math.min(lo,b) hi=math.max(hi,b) end end
 local P,D=PAF,PLAY pas(4500,1,0) local mx,up,last,al=0,0,99,0 for k=1,150 do pas(5500-k*15,0,1) local b=electrics.values.turboBoost*.0689 up=math.max(up,k>1 and b-last or 0) last=b al=math.max(al,ANTI) mx=math.max(mx,(son())) end
 o[#o+1]=string.format('%-34s carte %s, plein gaz %.2f a %.2f bar | freinage : anti-lag %.2f, fin %.2f bar, remontee %.3f, cris %d, volume %.2f, paf du jeu %d',n,tostring(electrics.values.cr2_map),lo,hi,al,last,up,PLAY-D,mx,PAF-P) end
etat('sans tableau de bord') electrics.values.cr2_mode=3 etat('ecran speciale') ECU.toggleWet() o[#o+1]='  '..MSG[#MSG] etat('speciale + pluie') electrics.values.cr2_mode=1 etat('ecran route') o[#o+1]='  '..MSG[#MSG]
ECU.nextLevel() o[#o+1]='  '..MSG[#MSG] ECU.nextLevel() ECU.nextLevel() electrics.values.cr2_mode=2 etat('ecran chauffe') electrics.values.cr2_mode=3 ECU.toggleWet() etat('retour speciale, sec') ECU.reset() etat('apres reset') return table.concat(o,'\\n')'''))
for f, r in ((1755, 1170), (2535, 1365)):
    print(run('''local W={} for i,n in ipairs({'FR','FL','RR','RL'}) do local c=i<3 and %d or %d W[i-1]={name=n,brakeTorque=c,initialBrakeTorque=c,parkingTorque=i>2 and 3000 or 0} end wheels={wheelRotators=W} local B=dofile('%s/lua/controller/cherrier_rally2_brakes.lua') B.init({}) local o={}
local function n(t) o[#o+1]=string.format('  %%-14s avant %%4.0f, arriere %%4.0f, total %%5.0f Nm, frein a main %%d, %%.0f %%%% avant  %%s',t,W[0].brakeTorque,W[3].brakeTorque,2*(W[0].brakeTorque+W[3].brakeTorque),W[3].parkingTorque,electrics.values.cr2_bias*100,MSG[#MSG] or '') end
n('depart') B.moreFront() n('+1') for i=1,30 do B.moreFront() end n('butee avant') for i=1,40 do B.moreRear() end n('butee arriere') for i=0,3 do W[i].brakeTorque=W[i].initialBrakeTorque end B.reset() n('apres reset') for i=1,8 do B.moreFront() end n('retour') return table.concat(o,'\\n')''' % (f, r, VEH)))
