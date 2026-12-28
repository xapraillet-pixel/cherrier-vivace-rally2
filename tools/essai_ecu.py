# Fait tourner le vrai turbocharger.lua du jeu avec notre calculateur (Lua 5.1), sans lancer BeamNG.   python Outils/essai_ecu.py
import sys, os, ctypes, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import controle as c, jb
JEU = 'D:/BeamNG.drive/lua'; VEH = os.path.join(ICI, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace').replace('\\', '/')
L = ctypes.CDLL(os.environ.get('LUA51', r'C:\Program Files\obs-studio\bin\64bit\lua51.dll')); L.luaL_newstate.restype = ctypes.c_void_p; L.lua_tolstring.restype = ctypes.c_char_p
for f, a in (('luaL_openlibs', [ctypes.c_void_p]), ('luaL_loadstring', [ctypes.c_void_p, ctypes.c_char_p]), ('lua_pcall', [ctypes.c_void_p] + [ctypes.c_int]*3), ('lua_tolstring', [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]), ('lua_settop', [ctypes.c_void_p, ctypes.c_int])): getattr(L, f).argtypes = a
S = L.luaL_newstate(); L.luaL_openlibs(S)
def run(code):
    r = L.luaL_loadstring(S, code.encode('utf8')) or L.lua_pcall(S, 0, 1, 0); s = (L.lua_tolstring(S, -1, None) or b'').decode('utf8', 'replace'); L.lua_settop(S, 0)
    if r: raise SystemExit('ERREUR LUA : ' + s)
    return s
def lua(x):
    if isinstance(x, dict): return '{' + ','.join('[%s]=%s' % (json.dumps(str(k)), lua(v)) for k, v in x.items() if not str(k).startswith('$')) + '}'
    if isinstance(x, list): return '{' + ','.join(map(lua, x)) + '}'
    return ('true' if x else 'false') if isinstance(x, bool) else repr(x)
pc = jb.parse(open(VEH + '/rally2_gravel.pc', encoding='utf8').read()); O = jb.assemble(c.P, pc['parts'], 'vivace'); e, t, B = c.moteur(O, False); cfg = {k: v for k, v in c.fusion(O, 'cherrier_rally2_ecu').items() if not isinstance(v, str)}
BASE = '''
package.path='%(J)s/common/?.lua;%(J)s/vehicle/?.lua;'..package.path
nop=function() end; table.new=function() return {} end; table.clear=function(t) for k in pairs(t) do t[k]=nil end end
function clamp(x,a,b) return math.min(math.max(x,a),b) end
function linearScale(v,a,b,c,d) if v<=math.min(a,b) then return a<b and c or d end return c+(d-c)*clamp((v-a)/(b-a),0,1) end
function deepcopy(o) if type(o)~='table' then return o end local r={} for k,v in pairs(o) do r[k]=deepcopy(v) end return r end
function createCurve(p) table.sort(p,function(a,b) return a[1]<b[1] end) local r={} for i=1,#p-1 do for x=math.floor(p[i][1]),math.floor(p[i+1][1]) do r[x]=p[i][2]+(p[i+1][2]-p[i][2])*(x-p[i][1])/(p[i+1][1]-p[i][1]) end end return r end
function newTemporalSmoothing(inn,out) local s={v=0}; out=out or inn; local function g(_,x,dt) local d=x-s.v; local r=(d*s.v>=0 and inn or out)*dt; s.v=s.v+clamp(d,-r,r); return s.v end; s.get=g; s.getUncapped=g; s.reset=function() s.v=0 end; return s end
JSON=nil; jsonReadFile=function() return JSON end LOG={}; log=function(a,b,m) LOG[#LOG+1]=a..' '..tostring(m); if a=='E' then error(m) end end; streams={willSend=function() return false end}; gui={send=nop}; damageTracker={setDamage=nop}; MSG={}; guihooks={message=function(m) MSG[#MSG+1]=m end}
PAF=0; PV=0; SRC={}; NS=0; PLAY=0; CREATE=0; obj={createSFXSource=function(_,f) assert(type(f)=='string'); NS=NS+1; CREATE=CREATE+1; SRC[NS]={f=f,v=0,p=0,own=OWN}; return NS end,setVolumePitch=function(_,i,v,p) assert(SRC[i] and v==v and p==p and v>=0,'son') SRC[i].v=v SRC[i].p=p end,playSFX=function(_,i) assert(SRC[i]) if not SRC[i].own then PAF=(PAF or 0)+1 PV=SRC[i].v end SRC[i].on=true PLAY=PLAY+1 SRC[i].n=(SRC[i].n or 0)+1 end,cutSFX=function(_,i) assert(SRC[i]) end,stopSFX=function(_,i) assert(SRC[i]) SRC[i].on=false end}
obj.createSFXSource2=obj.createSFXSource; obj.setVolumePitchCT=function(_,i,v,p) obj:setVolumePitch(i,v,p) end
v={data={turbocharger=%(T)s}}; electrics={values={throttle=0,brake=0,wheelspeed=30,airspeed=30,gearIndex=4}}
eng={outputAV1=650,outputRPM=6200,maxRPM=%(R)s,exhaustFlowCoef=1,requestedThrottle=1,instantEngineLoad=1,forcedInductionCoef=1,revLimiterWasActiveTimer=9,ignitionCutTime=0,requiredEnergyType='gasoline',engineNodeID=1,soundMinLoadMix=0,soundMinLoadMixExhaust=0,engineSoundIDExhaust=2,engineSoundID=1,
 thermals={exhaustTemperature=700,coolantTemperature=90,oilTemperature=100},soundConfiguration={exhaust={params={eq_b_gain=4,eq_d_gain=0,eq_e_gain=-3}},engine={params={eq_b_gain=4,eq_d_gain=4,eq_e_gain=0}}},setSoundLocation=nop,torqueCurve={},setAntilagCoef=function(d,x) assert(x>=0 and x<=1) ANTI=x; d.turbocharger.setAntilagCoef(x) end,setEngineSoundParameterList=function(d,id,p) TONE=p end}
powertrain={getDevice=function() return eng end}; TB=dofile('%(J)s/vehicle/powertrain/turbocharger.lua'); eng.turbocharger=TB; TB.init(eng,%(T)s); TB.initSounds(); ECU=dofile('%(V)s/lua/controller/cherrier_rally2_ecu.lua'); JSON=%(F)s OWN=true ECU.init(%(C)s); ECU.initSounds() OWN=false
ACC=0 function fixe(dt) ACC=ACC+dt while ACC>=.01 do eng.forcedInductionCoef=1 TB.updateFixedStep(.01) ACC=ACC-.01 end end -- comme le jeu : turbo calcule a 100 Hz
function pas(rpm,thr,brk) eng.outputRPM=rpm eng.outputAV1=rpm*.10472 eng.requestedThrottle=thr eng.instantEngineLoad=thr electrics.values.throttle=thr electrics.values.brake=brk
 fixe(.0165) OWN=true ECU.updateGFX(.0165) OWN=false TB.updateGFX(.0165) TB.updateSounds() end
function son() local w,b=0,'' for i,s in ipairs(SRC) do if s.own and s.on and s.v>w then w=s.v b=s.f:match('[^>]+$') end end return w,b end
''' % dict(F=lua(json.load(open(VEH + '/cherrier_rally2_atelier.json', encoding='utf8'))), J=JEU, V=VEH, R=e['maxRPM'], T=lua(t), C=lua(cfg))
run(BASE)
print(run('''local o={} local function dit(n) local w,b=son() o[#o+1]=string.format('%-22s %.2f bar, turbine %6.0f, anti-lag %.2f, souffle du jeu %.2f, notre son %.2f %s, echap. +%.2f',n,electrics.values.turboBoost*.0689,TB.turboAV*9.549,ANTI,SRC[1].v,w,b,eng.soundMinLoadMixExhaust) end
for k=1,300 do pas(4500+k*6,1,0) end dit('plein gaz') local P0=PLAY
for k=1,182 do pas(6300-k*15.4,0,1) if k==3 or k==12 or k==30 or k==60 or k==120 or k==180 then dit(string.format('freinage %.2f s',k*.0165)) end end o[#o+1]=string.format('paf du jeu : %d fois, volume %.2f',PAF,PV)
local t=0 while electrics.values.turboBoost*.0689<1.3 and t<4 do pas(4500,1,0) t=t+.0165 if t>.19 and t<.21 then dit('remise des gaz 0.2 s') end end o[#o+1]=string.format('retour a 1,3 bar en %.2f s',t)
return table.concat(o,'\\n')'''))
print(run('''local o={} for i=1,3 do ECU.nextWhistle() for k=1,120 do pas(6000,1,0) end local m,n,b=0,PLAY,'' local lo=9 for k=1,150 do pas(6000-k*15,0,1) local w,f=son() if w>m then m=w b=f end if k>40 then lo=math.min(lo,w) end end for k=1,30 do pas(4500,1,0) end local fin=son() o[#o+1]=string.format('%-34s maxi %.2f mini %.2f, lance %d fois, apres remise des gaz %.3f %s',MSG[#MSG],m,lo,PLAY-n,fin,b) end
electrics.values.wheelspeed=0 electrics.values.airspeed=0 ECU.nextVolume() local m=0 for k=1,30 do pas(900,0,0) m=math.max(m,(son())) end o[#o+1]=string.format('a l arret, extrait %.2f, anti-lag %.2f',m,ANTI) for k=1,220 do pas(900,0,0) end o[#o+1]=string.format('fin de l extrait %.3f',(son())) electrics.values.wheelspeed=30 electrics.values.airspeed=30
(ECU.nextExhaust or ECU.nextPitch)() ECU.nextTone() pas(3000,.5,0) o[#o+1]=string.format('ton %s : aigus %+d dB',MSG[#MSG],TONE.eq_d_gain) for i=1,3 do ECU.nextLevel() for k=1,120 do pas(6000,1,0) end for k=1,90 do pas(5500-k*15,0,1) end o[#o+1]=string.format('%s : %.2f bar apres 1,5 s, anti-lag %.2f',MSG[#MSG],electrics.values.turboBoost*.0689,ANTI) end
for k=1,120 do pas(6000,1,0) end for k=1,900 do pas(3500,0,0) end o[#o+1]=string.format('descente de 15 s sans gaz : anti-lag %.2f',ANTI) ECU.reset() ECU.resetSounds() for k=1,40 do pas(1500,0,0) end o[#o+1]='sources creees '..CREATE o[#o+1]=LOG[#LOG] return table.concat(o,'\\n')'''))
# freinage 3 s avec 4 retrogradages (la boite du jeu ne donne pas de coup de gaz : seul le regime remonte) : ni la pression ni le son ne doivent remonter
print(run('''local o,P,mb,rb,ms,rs,mp,rp={},PAF,9,0,9,0,9,0 for k=1,300 do pas(6300,1,0) end P=PAF
local rpm=6300 for k=1,190 do local c,thr=k%42,0 if k>20 and c<9 then rpm=rpm+190 else rpm=rpm-48 end pas(rpm,thr,1) local b,w,p=electrics.values.turboBoost*.0689,son(),0 for i,s in ipairs(SRC) do if s.own and s.on and s.v==w then p=s.p end end
 if k>20 then mb=math.min(mb,b) rb=math.max(rb,b-mb) ms=math.min(ms,w) rs=math.max(rs,w-ms) mp=math.min(mp,p) rp=math.max(rp,p-mp) end
 if k%19==0 then o[#o+1]=string.format('%.2f s  %4.0f tr/min gaz %.1f  %.2f bar  son %.2f hauteur %.2f',k*.0165,rpm,thr,b,w,p) end end
o[#o+1]=string.format('RETROGRADAGES : remontee maxi pression %.3f bar, volume %.3f, hauteur %.3f, paf du jeu %d',rb,rs,rp,PAF-P) return table.concat(o,'\\n')'''))
# tremblement : meme freinage a 100, 60, 30, 20 et 12 images par seconde ; l'aiguille ne doit monter que pendant un coup de gaz
for dt in (.01, .0165, .033, .05, .085):
    print(run("""local DT=%s local function p2(rpm,thr,brk) eng.outputRPM=rpm eng.outputAV1=rpm*.10472 eng.requestedThrottle=thr eng.instantEngineLoad=thr electrics.values.throttle=thr electrics.values.brake=brk
 fixe(DT) OWN=true ECU.updateGFX(DT) OWN=false TB.updateGFX(DT) TB.updateSounds() end
for k=1,math.floor(5/DT) do p2(6300,1,0) end local rpm,t,last,up,mx,cl,ag,P=6300,0,99,0,0,nil,0,PAF while t<2.6 do t=t+DT local c,thr=t%%.6,0 if t>.35 and c<.1 then rpm=rpm+190*DT/.0165 else rpm=rpm-40*DT/.0165 end p2(rpm,thr,1)
 local b=electrics.values.turboBoost*.0689 if t>.35 then if thr==0 and b>last+.002 then up=up+1 end mx=math.max(mx,b-last) if cl and thr==0 and cl>.1 and ANTI>.1 then ag=math.max(ag,math.abs(ANTI-cl)) end cl=ANTI end last=b end
return string.format('TREMBLEMENT %%3.0f images/s : hausses sans gaz %%d, plus grande hausse %%.3f bar, saut anti-lag maxi %%.2f, fin %%.2f bar, paf %%d',1/DT,up,mx,ag,last,PAF-P)""" % dt))
# un seul depart par freinage, jamais de reprise : retrogradages, freinage de 9 s, coups de gaz rapides
run(BASE)
print(run('''local o={} local function n() return SRC[1+0] and (function() local c=0 for _,s in ipairs(SRC) do if s.own then c=c+(s.n or 0) end end return c end)() end
for k=1,300 do pas(6200,1,0) end local a=n() local mx=0 for k=1,540 do pas(6200-(k%%40)*40,0,1) local w=son() if k*.0165>5.1 and w>mx then mx=w end end o[1]='FREINAGE DE 9 s : departs '..(n()-a)..', volume apres la fin '..string.format('%.2f',mx)
for k=1,120 do pas(6200,1,0) end a=n() for r=1,4 do for k=1,40 do pas(5500,0,1) end for k=1,30 do pas(6000,1,0) end end local w=son() o[2]='4 FREINAGES COURTS : departs '..(n()-a)..', volume gaz remis '..string.format('%.2f',w) return table.concat(o,'\\n')'''.replace('%%','%')))

# un cri = une ouverture : a chaque image, la pression ne doit baisser que pendant une ouverture (plus 1 image), et chaque ouverture doit la faire baisser
for dt in (.01, .0165, .033):
    print(run("""local DT=%s local function p2(rpm,thr,brk) eng.outputRPM=rpm eng.outputAV1=rpm*.10472 eng.requestedThrottle=thr eng.instantEngineLoad=thr electrics.values.throttle=thr electrics.values.brake=brk
 fixe(DT) OWN=true ECU.updateGFX(DT) OWN=false TB.updateGFX(DT) TB.updateSounds() end
ECU.reset() for k=1,math.floor(5/DT) do p2(6300,1,0) end local a=PLAY local t,last,dans,hors,n,av,since,marche,ouv=0,nil,0,0,0,0,9,99,{} while t<3.6 do t=t+DT p2(6300-900*t,0,1) local b,g=electrics.values.turboBoost*.0689,electrics.values.cr2_gate
 if g==1 and av==0 then n=n+1 ouv[n]=0 end since=g==1 and 0 or since+DT av=g if last then local d=last-b if since<=DT*1.5 then dans=dans+d if n>0 then ouv[n]=ouv[n]+d end else hors=hors+math.abs(d) end end last=b end
for i=1,n-1 do marche=math.min(marche,ouv[i]) end local p={} for i=1,math.min(n,8) do p[i]=string.format('%%.3f',ouv[i]) end
return string.format('SOUPAPE %%3.0f images/s : %%d ouvertures, %%d son lance, pression perdue pendant %%.2f bar, en dehors %%.3f bar, plus petite marche %%.3f, premieres %%s',1/DT,n,PLAY-a,dans,hors,marche,table.concat(p,' '))""" % dt))
# freinage jusqu'a l'arret : plus aucun son une fois la voiture arretee, et rien si on donne un coup de gaz a l'arret
run(BASE)
print(run('''local o={} for k=1,300 do pas(6200,1,0) end local v,t,muet=22,0,nil while t<5 do t=t+.0165 v=math.max(v-10*.0165,0) electrics.values.airspeed=v electrics.values.wheelspeed=v pas(math.max(1500,v*280),0,1) local w=son() if w>0 then muet=t end end
o[1]=string.format('ARRET : voiture arretee a 2.20 s, dernier son a %.2f s',muet) local a=PLAY for r=1,3 do for k=1,60 do pas(5000,1,0) end for k=1,60 do pas(3000,0,0) end end o[2]='COUPS DE GAZ A L ARRET : '..(PLAY-a)..' son' return table.concat(o,'\\n')'''))
# par niveau d'anti-lag et de cartographie : detonations (part des coefficients du moteur), son de la soupape, retrogradages compris
run(BASE); run('eng.instantAfterFireCoef=4.2 eng.sustainedAfterFireCoef=4.2 ECU.init(%s)' % lua(cfg))
print(run('''local o={} local function frein(n) electrics.values.airspeed=30 for k=1,300 do pas(6300,1,0) end local a=PLAY local m,rb,mb,rpm=0,0,9,6300 for k=1,190 do local c=k%42 if k>20 and c<9 then rpm=rpm+190 else rpm=rpm-48 end pas(rpm,0,1) local w,b=son(),electrics.values.turboBoost*.0689 m=math.max(m,w) if k>40 then mb=math.min(mb,b) rb=math.max(rb,b-mb) end end
o[#o+1]=string.format('NIVEAU %-22s detonations %.2f, son de soupape %d fois, volume %.2f, remontee de pression %.3f bar, fin %.2f bar',n,eng.sustainedAfterFireCoef,PLAY-a,m,rb,electrics.values.turboBoost*.0689) end
frein('HIGH, carte STAGE') ECU.nextLevel() frein('LOW') ECU.nextLevel() frein('OFF') ECU.nextLevel() frein('retour HIGH') electrics.values.cr2_mode=1 frein('HIGH, carte ROAD') electrics.values.cr2_mode=3 ECU.toggleWet() frein('HIGH, carte WET') ECU.toggleWet() frein('retour STAGE')
for k=1,300 do pas(6300,1,0) end for k=1,20 do pas(6000,0,1) end ECU.nextLevel() ECU.nextLevel() for k=1,3 do pas(5900,0,1) end o[#o+1]=string.format('NIVEAU anti-lag coupe pendant un freinage : volume %.2f',(son())) return table.concat(o,'\\n')'''))
