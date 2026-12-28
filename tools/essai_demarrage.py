# Demarreur et clac de boite : vrai code du demarreur du jeu (lu dans combustionEngine.lua) + nos calculateurs, sans lancer BeamNG.   python Outils/essai_demarrage.py
import re, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import essai_ecu as E
s = open(E.JEU + '/vehicle/powertrain/combustionEngine.lua', encoding='utf8').read()
def morceau(a, b): i = s.index(a); return s[i:s.index(b, i)]
act = morceau('local function activateStarter(device)', 'local function cutIgnition'); de = morceau('local function deactivateStarter(device)', 'local function setIgnition'); maj = morceau('  device.starterThrottleKillTimer = max(device.starterThrottleKillTimer - dt, 0)', '  electrics.values.electricalLoadCoef')
e = E.e; assert e['starterThrottleKillTime'] == .65
E.run(E.BASE); E.run('''local max=math.max %s %s
RALENTI=%f FREIN=%f eng.engineMiscSounds={} obj.stopSFX=nop obj.cutSFX=nop obj.playSFX=nop eng.starterMaxAV=%f*.10472 eng.starterThrottleKillTime=.65 eng.starterEngagedCoef=0 eng.starterThrottleKillCoef=1 eng.starterThrottleKillTimer=0 eng.ignitionCoef=1
local function maj(device,dt) %s end
-- une image : le demarreur du jeu, puis le moteur (couple du demarreur, frottement ; il ne brule que si le jeu le lache), puis notre calculateur
function image(rpm) local dt=.0165 maj(eng,dt) local av=(rpm or eng.outputRPM)*.10472
 if not rpm then for k=1,20 do local brule=eng.starterThrottleKillCoef>0 and av/.10472>RALENTI*.3 and av/.10472<RALENTI local t=eng.starterEngagedCoef*%f*math.max(1-av/eng.starterMaxAV,-.5)-%f-.0156*av if brule then t=t+80 else t=t-(av/.10472<RALENTI and FREIN or 0) end av=math.max(av+math.max(t,-av*200)*dt/20/.117,0) end end
 eng.outputAV1=av eng.outputRPM=av/.10472 electrics.values.throttle=0 electrics.values.brake=0 OWN=true ECU.updateGFX(dt) OWN=false end
function arret(sec) eng.starterEngagedCoef=0 for k=1,sec/.0165 do image(0) end end
function lance(tenue) activateStarter(eng) local t=0 while t<12 do image() t=t+.0165 if tenue and t>tenue then deactivateStarter(eng) tenue=nil end if eng.outputRPM>1200 then return t end end return -1 end
''' % (act.replace('local function', 'function'), de.replace('local function', 'function'), e['idleRPM'], e['engineBrakeTorque'], e['starterMaxRPM'], maj, e['friction']*15 if 'starterTorque' not in e else e['starterTorque'], e['friction']))
print(E.run('''local o={} electrics.values.airspeed=0 electrics.values.wheelspeed=0
local function serie(nom,temp,off,vit) eng.thermals.engineBlockTemperature=temp local l,mi,ma={},99,0 for i=1,12 do electrics.values.airspeed=0 for k=1,60 do image(1400) end electrics.values.airspeed=vit or 0 arret(off) local t=lance() l[#l+1]=string.format('%.1f',t) mi=math.min(mi,t) ma=math.max(ma,t) end o[#o+1]=string.format('%-40s %.2f a %.2f s : %s',nom,mi,ma,table.concat(l,' ')) end
serie('moteur a 80 degres, coupe depuis 60 s',80,60) serie('bloc a 20 degres',20,60) serie('bloc a -10 degres',-10,60) serie('calage en speciale, relance apres 1 s',90,1) serie('calage, relance apres 20 s',90,20) serie('calage en roulant',90,60,8)
electrics.values.airspeed=0 eng.thermals.engineBlockTemperature=20 arret(60) local a=lance(.4) for k=1,120 do image() end o[#o+1]='touche relachee trop tot : '..(a<0 and 'ne demarre pas' or 'DEMARRE')..', regime '..math.floor(eng.outputRPM) arret(1) o[#o+1]=string.format('nouvel essai aussitot : part en %.2f s',lance())
for k=1,120 do image() end o[#o+1]=string.format('moteur tournant : demarreur %d, moteur libre %d',eng.starterEngagedCoef,eng.starterThrottleKillCoef) arret(60) ECU.reset() image(0) o[#o+1]=string.format('apres remise a zero : part en %.2f s',lance()) return table.concat(o,'\\n')'''))
# clac de boite : volumes joues selon la situation
E.run('''JOUE={} obj.playSFXOnceCT=function(_,f,n,vol,p) JOUE[#JOUE+1]=string.format('%%s %%.2f',f:match('gearbox_(.*)%%.wav'),vol) end BO={gearIndex=0} powertrain.getDevice=function(n) return BO end
GB=dofile('%s/lua/controller/cherrier_rally2_gearbox.lua') GB.init({soundNode_nodes={3},cabinNode_nodes={7},shiftVolume=3,engageVolume=3,cabinVolume=1.5})
function passe(g,rpm,gaz,vit) JOUE={} electrics.values.rpm=rpm electrics.values.throttle=gaz electrics.values.wheelspeed=vit BO.gearIndex=g GB.updateGFX(.016) GB.updateGFX(.016) return table.concat(JOUE,', ') end''' % E.VEH)
print(E.run('''local o={} for _,x in ipairs{{'premiere a l arret',1,1500,0,0},{'2e doucement, 40 km/h',2,3000,.3,11},{'3e a fond, 80 km/h',3,7000,1,22},{'4e a fond, 120 km/h',4,7000,1,33},{'5e a fond, 160 km/h',5,7000,1,45},{'retrogradage 110 km/h',4,5500,0,30},{'point mort en roulant',0,3000,0,20}} do o[#o+1]=string.format('CLAC %-24s %s',x[1],passe(x[2],x[3],x[4],x[5])) end JOUE={} BO.gearIndex=3 GB.reset() GB.updateGFX(.016) o[#o+1]='remise a zero : '..#JOUE..' son' return table.concat(o,'\\n')'''))
