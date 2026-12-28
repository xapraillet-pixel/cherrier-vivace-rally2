# Fait tourner le controleur des ecrans (chauffe, launch control) avec les equations de chauffe du jeu, sans lancer BeamNG.   python Outils/essai_dash.py
# Freins : lignes 252-269 de wheels.lua. Moteur : lignes 690-796 de combustionEngineThermals.lua, valeurs du moteur de la voiture ; charge a vide supposee egale aux frottements.
import sys, os, ctypes
ICI = os.path.dirname(os.path.abspath(__file__)); VEH = os.path.join(ICI, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace').replace('\\', '/')
L = ctypes.CDLL(os.environ.get('LUA51', r'C:\Program Files\obs-studio\bin\64bit\lua51.dll')); L.luaL_newstate.restype = ctypes.c_void_p; L.lua_tolstring.restype = ctypes.c_char_p
for f, a in (('luaL_openlibs', [ctypes.c_void_p]), ('luaL_loadstring', [ctypes.c_void_p, ctypes.c_char_p]), ('lua_pcall', [ctypes.c_void_p] + [ctypes.c_int]*3), ('lua_tolstring', [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]), ('lua_settop', [ctypes.c_void_p, ctypes.c_int])): getattr(L, f).argtypes = a
S = L.luaL_newstate(); L.luaL_openlibs(S)
def run(code):
    r = L.luaL_loadstring(S, code.encode('utf8')) or L.lua_pcall(S, 0, 1, 0); s = (L.lua_tolstring(S, -1, None) or b'').decode('utf8', 'replace'); L.lua_settop(S, 0)
    if r: raise SystemExit('ERREUR LUA : ' + s)
    return s
run('''DEG={} damageTracker={getDamage=function(_,n) return DEG[n] or false end} beamstate={lowpressure=false,deformGroupDamage={mainEngine_turbo={eventCount=0},mainEngine_intercooler={eventCount=0},mainEngine_intercoolerPiping={eventCount=0}}} GE={} obj={queueGameEngineLua=function(_,c) GE[#GE+1]=c end}
log=function() end; nop=function() end; MSG={} guihooks={message=function(t) MSG[#MSG+1]=t end}; electrics={values={parkingbrake=0,wheelspeed=0,gearIndex=0,engineRunning=1,throttle=0,watertemp=20,oiltemp=20}}
LIM=nil eng={outputRPM=900,idleAVOverwrite=0,maxIdleThrottleOverwrite=0,setTempRevLimiter=function(_,a) LIM=a/.10471971768 end,resetTempRevLimiter=function() LIM=nil end}
powertrain={getDevice=function() return eng end}
local function roue(n,d,m) local A=math.pi*d*d/2*.7 return {name=n,enableBrakeThermals=true,brakeSurfaceTemperature=20,brakeCoreTemperature=20,A=A,ks=22/.01,kr=.000000115*.9,es=1/(m*.15*450),ec=1/(m*.85*450)} end
wheels={wheelRotatorCount=4,wheelRotators={[0]=roue('FR',.355,10.25),roue('FL',.355,10.25),roue('RR',.355,10.25),roue('RL',.355,10.25)}}
D=dofile('%s/lua/controller/cherrier_rally2_dash.lua'); D.init({})
W,O,B,C=20,20,20,20 -- paroi, huile, bloc, eau
function pas(dt) D.updateGFX(dt) local v=electrics.values local rpm=math.max(900,eng.idleAVOverwrite/.10471971768) if LIM and v.throttle>.8 then rpm=LIM elseif v.throttle>.8 then rpm=6500 end eng.outputRPM=rpm
 for i=0,3 do local w=wheels.wheelRotators[i] local s,c=w.brakeSurfaceTemperature,w.brakeCoreTemperature
  local ec=(s-c)*w.ks*w.A w.brakeSurfaceTemperature=math.max(s-((s-20)*w.A*40+(s+273.15)^4*w.kr*w.A+ec)*dt*w.es,20) w.brakeCoreTemperature=math.max(c+(ec-(c-20)*40*w.A)*dt*w.ec,20) end
 local om=rpm*.10472 local fr=(12+.02*om)*om local par=fr -- [W] frottement, chaleur vers la paroi
 local r=math.min(math.max(C-90,0),1) local wc,cb,ob,wb,wo=(W-C)*28000,(C-B)*24000,(O-B)*300,(W-B)*5000,(W-O)*100
 local n=20 local h=dt/n for k=1,n do wc,cb,ob,wb,wo=(W-C)*28000,(C-B)*24000,(O-B)*300,(W-B)*5000,(W-O)*100 W=W+(par-wc-wb-wo)*h/(10*450) C=C+(wc-cb-(C-20)*1200*r)*h/(6*3900) O=O+(fr+wo-(O-20)*60*.3-ob)*h/(4.5*1900) B=B+(cb+wb+ob-(B-20)*10)*h/(60*450) end
 v.watertemp=C v.oiltemp=O end''' % VEH)
print(run('''local o={} local v=electrics.values D.setMode(2) pas(.05) o[#o+1]='sans frein a main : etat '..v.cr2_warm v.parkingbrake=1 v.gearIndex=1 pas(.05) pas(.05) o[#o+1]='vitesse engagee : etat '..v.cr2_warm..', ralenti '..eng.idleAVOverwrite v.gearIndex=0
local t=0 while t<1200 do pas(.02) t=t+.02 if v.cr2_warm==5 then break end if math.abs(t%60)<.02 or 60-t%60<.0001 then o[#o+1]=string.format('%4.0f s  %4.0f tr/min  eau %3.0f  huile %3.0f  freins %3.0f / %3.0f  %3.0f %%',t,eng.outputRPM,v.watertemp,v.oiltemp,v.cr2_brakeF,v.cr2_brakeR,v.cr2_progress*100) end end
o[#o+1]=string.format('VOITURE FROIDE prete en %.0f s (etat %d), ralenti %.0f',t,v.cr2_warm,eng.idleAVOverwrite) pas(.02) pas(.02) o[#o+1]='apres : ralenti eleve '..eng.idleAVOverwrite
D.setMode(1) W,O,B,C=80,80,80,80 for i=0,3 do wheels.wheelRotators[i].brakeSurfaceTemperature=70 wheels.wheelRotators[i].brakeCoreTemperature=70 end D.setMode(2) t=0 while t<1200 do pas(.02) t=t+.02 if v.cr2_warm==5 then break end end o[#o+1]=string.format('voiture prechauffee par le jeu, prete en %.0f s',t) return table.concat(o,'\\n')'''))
print(run('''local o={} local v=electrics.values local function e(n) o[#o+1]=string.format('%-34s launch %d, limiteur %s, %d tr/min',n,v.cr2_launch,tostring(LIM and math.floor(LIM+.5)),eng.outputRPM) end
D.setMode(1) D.toggleLaunch() pas(.02) e('LC hors mode speciale') o[#o+1]=MSG[#MSG] D.setMode(3) v.parkingbrake=0 D.toggleLaunch() pas(.02) e('LC sans frein a main') v.parkingbrake=1 D.toggleLaunch() pas(.02) e('LC arme') v.throttle=1 for k=1,20 do pas(.02) end e('plein gaz') v.throttle=0 pas(.02) pas(.02) e('gaz relache') v.throttle=1 for k=1,20 do pas(.02) end v.parkingbrake=0 pas(.02) pas(.02) e('frein a main lache') for k=1,100 do pas(.02) end e('2 s apres')
v.parkingbrake=1 v.throttle=0 D.toggleLaunch() pas(.02) D.setMode(1) pas(.02) e('arme puis retour liaison') D.setMode(3) D.toggleLaunch() pas(.02) D.reset() pas(.02) e('voiture remise en etat') return table.concat(o,'\\n')'''))
print(run('''local o={} local v=electrics.values local function e(n) pas(.02) o[#o+1]=string.format('%-26s mode %d page %d nuit %d trajet %.0f m pression maxi %.1f',n,v.cr2_mode,v.cr2_page,v.cr2_dim,v.cr2_trip,v.cr2_peak) end
v.throttle=0 v.trip=2500 v.turboBoost=21 D.setMode(1) e('depart') v.turboBoost=2 D.previousMode() e('DISP -') D.nextMode() e('DISP +') D.nextPage() e('PAGE') D.nextPage() e('PAGE encore') D.toggleDim() e('soleil') D.toggleDim() D.resetTrip() e('TRIP') v.trip=2900 e('400 m plus loin') D.resetPeak() e('PEAK') return table.concat(o,'\\n')'''))

# demarrage : regles de electrics.lua (348-370, 1054-1090), vehicleController.lua (308, 694-709) et combustionEngine.lua (434-447, 995-1050) ; 1,3 s de demarreur avant que le moteur parte
print(run('''local o={} local v=electrics.values local st,kill,tim,run=0,1,0,true v.ignitionLevel=2
electrics.setIgnitionLevel=function(n) v.ignitionLevel=n if n<2 then st,run,tim=0,false,0 elseif n==2 then if st==1 then st=0 if tim>0 then kill=0 end end elseif not run and st==0 then st,kill,tim=1,0,1.3 end end
local function p(t) for k=1,t*50 do pas(.02) tim=math.max(tim-.02,0) if st==1 and tim<=0 then kill,st,run=1,0,true v.ignitionLevel=2 end v.engineRunning=run and 1 or 0 end end
local function e(n) o[#o+1]=string.format('%-46s contact %d, moteur %s   %s',n,v.ignitionLevel,run and 'EN MARCHE' or 'arrete',MSG[#MSG]) end
D.masterOff() p(1) e('MASTER') electrics.setIgnitionLevel(3) p(.15) electrics.setIgnitionLevel(2) p(3) e('ancien bouton START, clic court') D.masterOff() p(1) D.startEngine() p(2) e('nouveau START, un clic') D.masterOff() p(1) D.toggleIgnition() p(1) e('IGN') D.startEngine() p(2) e('puis START') D.startEngine() p(.5) e('START moteur en marche') D.toggleIgnition() p(1) e('IGN coupe') D.startEngine() p(.3) D.startEngine() p(2) e('START deux fois de suite') D.moveNotes(true) o[#o+1]=GE[1] return table.concat(o,'\\n')'''))
print(run('''local o={} local v=electrics.values v.watertemp=90 v.oiltemp=95 D.reset() local function e(n) for k=1,60 do pas(.02) end o[#o+1]=string.format('ALERTE %-26s code %d, nombre %d, nouvelle %d   %s',n,v.cr2_alert,v.cr2_alertCount,v.cr2_alertNew,MSG[#MSG]) end
W,O,B,C=90,95,90,90 e('rien') DEG.inductionSystemDamaged=true beamstate.deformGroupDamage.mainEngine_intercooler.eventCount=2 e('admission') beamstate.deformGroupDamage.mainEngine_turbo.eventCount=1 e('turbo aussi') beamstate.lowpressure=true e('crevaison') DEG.starvedOfOil=true e('plus d huile') for k=1,300 do pas(.02) end e('6 s apres') DEG={} beamstate.lowpressure=false beamstate.deformGroupDamage.mainEngine_turbo.eventCount=0 beamstate.deformGroupDamage.mainEngine_intercooler.eventCount=0 D.reset() e('voiture reparee') return table.concat(o,'\\n')'''))

# touche V : vraies fonctions du demarreur du jeu (combustionEngine.lua), regles de vehicleController.lua ; appuis courts de 0,1 s
J = open(os.environ.get('BEAMNG', 'D:/BeamNG.drive') + '/lua/vehicle/powertrain/combustionEngine.lua', encoding='utf8').read(); M_ = lambda a, b: J[J.index(a):J.index(b, J.index(a))].replace('local function', 'function')
run('linearScale=function(x,a,b,c,d) return c+(d-c)*math.min(math.max((x-a)/(b-a),0),1) end obj.cutSFX=nop obj.playSFX=nop obj.stopSFX=nop ' + M_('local function activateStarter(', 'local function cutIgnition(') + M_('local function deactivateStarter(', 'local function setIgnition('))
print(run('''local o={} local v=electrics.values D.reset() v.parkingbrake=0 v.throttle=0
eng.engineMiscSounds={} eng.thermals={engineBlockTemperature=20} eng.starterMaxAV=58.6 eng.starterEngagedCoef=0 eng.starterThrottleKillCoef=1 eng.starterThrottleKillTimer=0 eng.ignitionCoef=0 eng.outputAV1=0 eng.isDisabled=false
electrics.setIgnitionLevel=function(n) v.ignitionLevel=n eng.ignitionCoef=n>=2 and 1 or 0 if n<2 then eng.starterThrottleKillTimer=0 eng.starterEngagedCoef=0 end if n==3 and eng.outputAV1<eng.starterMaxAV*.8 then activateStarter(eng) else deactivateStarter(eng) end end
local function p(t) for k=1,t*50+.5 do D.updateGFX(.02) local e=eng e.starterThrottleKillTimer=math.max(e.starterThrottleKillTimer-.02,0)
 if e.starterEngagedCoef>0 then if e.starterThrottleKillTimer<=0 then e.starterThrottleKillCoef=1 end if e.outputAV1>e.starterMaxAV*1.1 then e.starterEngagedCoef=0 e.starterThrottleKillCoef=1 end end
 local a=e.outputAV1 if e.ignitionCoef>0 and e.starterThrottleKillCoef>0 and a>30 then a=a+(94-a)*.1 elseif e.starterEngagedCoef>0 then a=a+(45-a)*.1 else a=math.max(a-2,0) end e.outputAV1=a
 v.engineRunning=(a>62 and e.ignitionCoef>0) and 1 or 0 if v.engineRunning==1 and v.ignitionLevel>2 then electrics.setIgnitionLevel(2) end end end
local function V(t) electrics.toggleIgnitionLevelOnDown() p(t or .1) electrics.toggleIgnitionLevelOnUp() end
local function e(n) o[#o+1]=string.format('V : %-44s contact %d, moteur %s',n,v.ignitionLevel,v.engineRunning==1 and 'EN MARCHE' or 'arrete') end
local function off(n) electrics.setIgnitionLevel(n) p(3) end
for _,c in ipairs({{'froid',2.6},{'cale',.55}}) do eng.starterThrottleKillTime=c[2] for n=0,2 do off(0) if n>0 then v.ignitionLevel=n eng.ignitionCoef=n==2 and 1 or 0 end eng.outputAV1=0 V() p(.1) local s=v.ignitionLevel p(5) e(c[1]..', contact '..n..' au depart (passe par '..s..')') end end
V() p(3) e('appui moteur en marche = arret') V(5) p(1) e('touche tenue 5 s') V() p(.1) V() p(5) e('coupe puis relance aussitot') off(0) V() p(1) D.masterOff() p(4) e('MASTER pendant le demarreur')
off(0) eng.starterThrottleKillTime=99 V() p(12) e('moteur qui ne prend pas') o[#o+1]=MSG[#MSG] eng.starterThrottleKillTime=.55 V() p(3) e('nouvel essai') off(0) V() p(.1) D.reset() p(4) e('remise en etat pendant le contact')
off(0) D.toggleIgnition() p(1) e('procedure : bouton IGN') D.startEngine() p(4) e('procedure : puis START') off(0) eng.isDisabled=true V() p(4) e('moteur casse') o[#o+1]=MSG[#MSG] return table.concat(o,'\\n')'''))
