-- Cherrier Rally2 ECU: anti-lag strategy, turbo whistle while braking, exhaust tone.
-- When the driver lifts, the wastegate opens and closes in a steady rhythm. Each opening is one chirp AND one drop of the boost.
-- The whole braking phase is one recording; the instant of each opening is known, and the boost is held on that same clock:
-- gauge and whistle cannot drift apart, whatever the frame rate. Every recording has its own slightly uneven rhythm.
-- The chirps stop when the boost is too low, when the throttle opens and when the car is almost stopped.
-- Downshift blips do not interrupt it: boost and whistle never climb back during a braking phase.
-- The pops of the exhaust follow the anti-lag level: all of them on HIGH, fewer on LOW, a few small ones when it is off.
-- LISTENING BUILD: whistle, volume, pitch and exhaust tone can be changed while driving. To be frozen before release.

local M = {}
M.type = "auxiliary"

local min, max, random, exp = math.min, math.max, math.random, math.exp
local rpmToAV = 0.10471971768

local FI = "event:>Vehicle>Forced_Induction>"
-- the pressure release. shot: one recording played once per braking phase, from its start; the pressure drop is in the
-- recording and shot is its length in seconds. gate: a few recordings per anti-lag level, each with its openings of the
-- wastegate {instant, share of the boost left}. grain: short sound of the game chained with overlapping voices
-- The first sound comes from the sound workshop (Outils/atelier), which writes the file below
local OWN = "art/sound/cherrier_rally2/"
local WORKSHOP = "vehicles/vivace/cherrier_rally2_atelier.json"
local WHISTLES = {
  {name = "Workshop (empty)", layers = {}},
  {name = "Release D", layers = {{event = FI .. "Turbo_03>turbo_bov_race", grain = true, volume = 1, pitch = 1}}},
  {name = "Off", layers = {}}
}
local VOICES = 4 -- overlapping voices of a grain layer
-- gains in dB added to the exhaust sound of the game
local TONES = {
  {name = "Game", eq = {}},
  {name = "Raspy", eq = {eq_d_gain = 10, eq_b_gain = 5}},
  {name = "Dry", eq = {eq_d_gain = 8, eq_b_gain = 3, eq_e_gain = -8}},
  {name = "Deep", eq = {eq_e_gain = 8, eq_b_gain = -9}}
}
local PREVIEW = 3.3 -- [s] sample played when the car is stopped, at least
local LEVELS = {{name = "HIGH", state = "high"}, {name = "LOW", state = "low"}, {name = "OFF", state = "off"}}
-- engine maps. They follow the display mode of the dash (cr2_mode: 1 road, 2 warm-up, 3 stage); without this dash the car
-- stays on STAGE. als: highest anti-lag level allowed. STAGE changes nothing: full boost, the level chosen by the driver
local MAPS = {{name = "ROAD", als = 3, cut = "roadCut"}, {name = "STAGE", als = 1}, {name = "WET", als = 2, cut = "wetCut"}}
local VOLUMES = {0.2, 0.4, 0.6, 0.8, 1}
local PITCHES = {0.7, 0.85, 1, 1.25, 1.5}
local RHYTHMS = {0.48, 0.38, 0.30, 0.23, 0.17} -- [s] between two grains
local EXHAUSTS = {0, 0.15, 0.30, 0.45, 0.60} -- 1: as in the game. Exhaust load mix held under braking

local engine, turbo, cfg
local level, whistle, volume, pitch, tone = 1, 1, 4, 3, 1
local rhythm, exhaust = 5, 1
local chosen, map, wet = 1, 0, false -- anti-lag level asked by the driver, engine map, wet switch
local armed, armTimer, coef, exhaustLoad = false, 0, 0, 0
local phase, phaseTimer, throttleTimer, startBoost, startGain, steadyAV = false, 0, 0, 0, 0, 0
local gain, slope, playing, wasOn, shotTime = 0, 0, false, false, 0
local grainTimer, voice = 0, 0
local previewTimer = 0
local heard = {0, 0} -- chirps started and volume, for the log
local ringing, master = nil, 0 -- recording being played
local surge = {on = false, value = 0, start = 0, clock = 0, beat = 0, open = 0, take = 0, next = 0}
-- openings used by the sounds that have none of their own: {duration of an opening, openings} for each anti-lag level
local GATES = {}
local sources = {}
local baseTone, toneDirty, toneTimer, baseMinLoad = {}, false, 0, 0
local pops -- after-fire of the engine as built, for ALS HIGH
local trace
local workshopFile, previewLength

local starter = {off = math.huge, spread = math.random(), cranked = false}

local function say(text)
  guihooks.message(text, 4, "cherrier_rally2_ecu")
  log("I", "cherrier_rally2_ecu", text)
end

-- sources are created on first use, then started and stopped like the pump and puncture sounds of the game
local function getSources(w)
  if not sources[w] then
    sources[w] = {}
    for i, layer in ipairs(w.layers) do
      local voices = {}
      for k = 1, layer.grain and VOICES or 1 do
        voices[k] = obj:createSFXSource2(layer.event, "AudioDefaultLoop3D", "BrakeWhistle" .. i .. k, engine.engineNodeID, 0)
      end
      if #voices == 0 then log("W", "cherrier_rally2_ecu", "sound not created: " .. layer.event) end
      sources[w][i] = voices
    end
  end
  return sources[w]
end

local function silence()
  for _, list in pairs(sources) do
    for _, voices in ipairs(list) do
      for _, id in ipairs(voices) do obj:stopSFX(id) end
    end
  end
  gain, playing, wasOn, grainTimer = 0, false, false, 0
  ringing, master = nil, 0
end

-- takes the last sound sent by the workshop, also while the game is running. Returns true if it is a new one
local function loadWorkshop()
  local data = jsonReadFile(WORKSHOP)
  if not data or not data.file or data.file == workshopFile then return false end
  silence()
  workshopFile = data.file
  sources[1] = nil
  WHISTLES[1] = {name = data.name or "Workshop", layers = {{event = OWN .. data.file, shot = data.length or 3, volume = 1, pitch = 1}}}
  if data.gate and data.gate.levels[1].takes then
    local layers = {}
    for _, one in ipairs(data.gate.levels) do
      one.first = #layers
      for _, take in ipairs(one.takes) do
        take.open = one.open
        layers[#layers + 1] = {event = OWN .. take.file}
      end
    end
    WHISTLES[1] = {name = data.name or "Workshop", layers = layers, gate = data.gate}
  elseif data.gate or data.bank then -- made for an older version of this ECU
    WHISTLES[1] = {name = "Workshop (send it again)", layers = {}}
  end
  return true
end

-- boost [psi] <-> turbine speed [rpm], from the pressure curve of the turbocharger
local function interpolate(x, from, to)
  local c = cfg.curve
  for i = 2, #c do
    if x <= c[i][from] or i == #c then
      local a, b = c[i - 1], c[i]
      return a[to] + (b[to] - a[to]) * min(max((x - a[from]) / (b[from] - a[from]), 0), 1)
    end
  end
  return 0
end

-- same law as in the sound workshop: the rhythm and the size of the drops only depend on the boost left (1 to 0)
local function makeGate(loss, duration, stop)
  local beats, t, q = {}, 0.004, 1
  while t < duration and q > stop do
    q = q * (1 - loss)
    beats[#beats + 1] = {t, q}
    t = t + 1 / (3 + 8.5 * q)
  end
  return {open = 0.038, beats = beats}
end

-- A braking phase starts when the driver lifts and ends when the throttle is really open again.
-- A downshift blip is short, or given with the brake on: it does not end the phase.
local function updatePhase(dt, throttle, brake, rpm)
  -- the wastegate makes the turbine speed ripple at full throttle: start from its average, or from its speed if it is lower: the gauge never climbs back
  if not phase and throttle > cfg.maxThrottle then steadyAV = steadyAV + ((turbo.turboAV or 0) - steadyAV) * min(dt * 12, 1) end
  local onBrake = brake >= cfg.minBrake
  if not phase then
    if throttle <= cfg.maxThrottle and rpm >= cfg.minRPM and armed and (electrics.values.airspeed or 0) >= cfg.minSpeed then
      phase, phaseTimer, throttleTimer = true, 0, 0
      startBoost = interpolate(min(steadyAV, turbo.turboAV or 0) / rpmToAV, 1, 2)
      startGain = min(max(((electrics.values.turboBoost or 0) - 1) / 14, 0), 1)
    end
    return
  end
  phaseTimer = phaseTimer + dt
  throttleTimer = throttle > 0.3 and throttleTimer + dt or 0
  if throttleTimer > (onBrake and cfg.blipTime or 0.12) or rpm < cfg.stopRPM or (electrics.values.airspeed or 0) < cfg.minSpeed then phase = false end
end

-- share of the boost left at this instant, openings done, gate open or not. It falls while the gate is open and stays still while it is shut
local function boostLeft(gate, clock, beat)
  local beats = gate.beats
  while beats[beat + 1] and clock >= beats[beat + 1][1] do beat = beat + 1 end
  if beat == 0 then return 1, 0, 0 end
  local before = beat > 1 and beats[beat - 1][2] or 1
  local x = min((clock - beats[beat][1]) / gate.open, 1)
  return before + (beats[beat][2] - before) * x, beat, x < 1 and 1 or 0
end

local function updateSurge(dt, throttle)
  local s, previewing = surge, previewTimer > 0.15
  local on = phase or previewing
  s.begins = on and not s.on
  s.on = on
  electrics.values.cr2_gate = 0
  if not on then return end
  if s.begins then
    local own = WHISTLES[whistle].gate
    s.level = level
    s.gate = GATES[level]
    if own then -- never the same recording twice in a row
      local one = own.levels[level]
      s.take = (s.take + random(max(#one.takes - 1, 1)) - 1) % #one.takes + 1
      s.gate, s.voice = one.takes[s.take], one.first + s.take
    end
    s.start = previewing and cfg.fullBoost or startBoost
    s.clock, s.beat = 0, 0
  else
    s.clock = s.clock + dt * PITCHES[pitch] -- a recording played faster has its openings sooner
  end
  local floor = min(s.level == 2 and cfg.lowEndBoost or cfg.endBoost, s.start)
  local left
  left, s.beat, s.open = boostLeft(s.gate, s.clock, s.beat)
  s.value = floor + (s.start - floor) * left
  left = boostLeft(s.gate, s.clock + dt * PITCHES[pitch], s.beat)
  s.next = floor + (s.start - floor) * left -- wanted at the next frame
  electrics.values.cr2_gate = s.open
end

local function updateAntilag(dt, throttle, rpm)
  if throttle >= 0.5 and rpm >= cfg.armRPM then
    armTimer = armTimer + dt
    if armTimer >= cfg.armTime then armed = true end
  else
    armTimer = 0
  end
  local wanted = 0
  if phase and level < 3 then
    -- the turbine of the game lags by 0.05 s: give it the power that balances the wanted speed, plus what its inertia
    -- needs to be there at the next frame. No feedback on the measured speed: it can only overshoot from one frame to the next.
    local now, after = interpolate(surge.value, 2, 1) * rpmToAV, interpolate(surge.next, 2, 1) * rpmToAV
    local target = (now + after) * 0.5
    wanted = (target * target * cfg.backPressure + cfg.friction + (after - now) / dt * cfg.inertia) / cfg.power
    wanted = min(max(wanted, 0), 1)
    local fade = 1 - min(max((phaseTimer - cfg.holdTime) / cfg.fadeTime, 0), 1)
    -- enough load to keep the blow-off valve of the game closed: it would make the boost jump
    wanted = max(wanted, cfg.minLoad)
    wanted = wanted * fade
  elseif armed and level < 3 and throttle > cfg.maxThrottle then
    wanted = cfg.minLoad -- ready before lift-off. Too small to be felt: the wastegate takes it back
  end
  if rpm < cfg.stopRPM then armed = false end
  coef = wanted
  engine:setAntilagCoef(coef)
  electrics.values.alsActive = phase and coef > 0
  electrics.values.alsState = LEVELS[level].state

  -- the throttle stays partly open: the exhaust is louder off throttle than with a closed throttle
  local loadTarget = phase and level < 3 and EXHAUSTS[exhaust] or 0
  exhaustLoad = exhaustLoad + (loadTarget - exhaustLoad) * min(dt * 12, 1)
  engine.soundMinLoadMixExhaust = baseMinLoad + exhaustLoad
end

-- plays the recording of the braking phase. Started with the first opening, cut by the throttle, never restarted by a downshift
local function updateGate(dt, w, list, throttle)
  master = surge.on and 1 or master * exp(-dt * 14)
  local mute = level == 3 and previewTimer <= 0 -- no anti-lag: the boost is gone at once, nothing to release
  if mute then master = 0 end
  if surge.begins and not mute then
    if ringing then obj:stopSFX(ringing.id) end
    local voices = list[surge.voice]
    local lost = max((cfg.fullBoost - surge.start) / cfg.span, 0)
    ringing = voices and voices[1] and {id = voices[1], left = surge.gate.length / PITCHES[pitch], volume = 10 ^ (-w.gate.fall * lost / 20) * min(max(surge.start / 3, 0), 1)}
    if ringing then
      obj:setVolumePitchCT(ringing.id, min(ringing.volume * VOLUMES[volume], 1), PITCHES[pitch], 0, 0)
      obj:cutSFX(ringing.id)
      obj:playSFX(ringing.id)
    end
  elseif ringing then
    ringing.left = ringing.left - dt
    if ringing.left <= 0 or master < 0.02 then
      obj:stopSFX(ringing.id)
      ringing = nil
    elseif master < 1 then
      obj:setVolumePitchCT(ringing.id, min(ringing.volume * master * VOLUMES[volume], 1), PITCHES[pitch], 0, 0)
    end
  end
  heard[1], heard[2] = surge.beat, ringing and ringing.volume * master or 0
  playing = ringing ~= nil
end

-- one release per braking phase: started at lift-off, cut by the throttle, never restarted by a downshift
local function updateWhistle(dt, throttle)
  local on, time, first = phase, phaseTimer, startGain
  if previewTimer > 0 then -- car stopped: play a braking phase
    on, time, first = previewTimer > 0.15, previewLength - previewTimer, 1
  end
  local w = WHISTLES[whistle]
  local shot = w.layers[1] and w.layers[1].shot
  if w.gate then return updateGate(dt, w, getSources(w), throttle) end
  local begins = on and not wasOn
  wasOn = on
  shotTime = begins and 0 or shotTime + dt
  if shot and not begins and shotTime > shot / PITCHES[pitch] then -- the recording is over: stop before it loops
    if playing then silence() end
    wasOn = on
    return
  end
  local wanted = 0
  if on then
    slope = min(time / (level < 3 and cfg.fallTime or cfg.fallTime * 0.35), 1)
    wanted = first * (1 - (level < 3 and (shot and 0 or 0.3) or 1) * slope) * (1 - min(max((time - cfg.holdTime) / cfg.fadeTime, 0), 1))
  end
  gain = gain + (wanted - gain) * min(dt * (on and 40 or (throttle > 0.1 and 14 or 2.5)), 1) -- cut by the throttle, otherwise the last pressure bleeds away

  local list = getSources(w)
  if begins then gain = max(gain, wanted) end -- the first beat is the loudest: no fade in
  if gain < 0.02 then
    if playing then silence() end
    wasOn = on
    return
  end
  grainTimer = grainTimer - dt
  for i, layer in ipairs(w.layers) do
    local voices = list[i]
    local start = not playing
    if layer.shot then start = begins end
    if layer.grain and #voices > 0 then
      start = on and grainTimer <= 0
      if start then
        voice = voice % #voices + 1
        grainTimer = RHYTHMS[rhythm]
      end
    end
    local id = voices[layer.grain and max(voice, 1) or 1]
    if id and (start or not layer.grain or not on) then
      local v = min(gain * layer.volume * VOLUMES[volume], 1)
      local p = layer.pitch * (layer.fixed and 1 or PITCHES[pitch])
      if layer.grain then p = p * (0.985 + 0.03 * random()) end -- two grains never sound exactly the same
      obj:setVolumePitchCT(id, v, p, layer.grain and 0.8 or layer.color or 0, layer.texture or 0)
      if layer.grain and not on then -- throttle open again: the grains still ringing fade out together
        for _, other in ipairs(voices) do obj:setVolumePitchCT(other, v, p, 0.8, 0) end
      end
      if start then
        obj:cutSFX(id)
        obj:playSFX(id)
      end
    end
  end
  playing = true
end

-- unburnt fuel in the exhaust: the game takes it from the turbo and ECU parts, whatever the anti-lag does
local function updatePops()
  local share = level == 1 and 1 or level == 2 and cfg.lowPops or cfg.offPops
  engine.instantAfterFireCoef, engine.sustainedAfterFireCoef = pops[1] * share, pops[2] * share
end

local function setMap(value, silent)
  map = value
  level = max(chosen, MAPS[map].als)
  updatePops()
  turbo.setWastegateOffset(-(MAPS[map].cut and cfg[MAPS[map].cut] or 0))
  electrics.values.cr2_map = map
  if not silent then say(string.format("Engine map: %s, anti-lag %s", MAPS[map].name, LEVELS[level].name)) end
end

local function updateMap()
  local mode = electrics.values.cr2_mode
  local wanted = mode and mode ~= 3 and 1 or wet and 3 or 2
  if wanted ~= map then setMap(wanted, map == 0) end
end

local function updateTone(dt)
  if not toneDirty then return end
  toneTimer = toneTimer - dt
  if toneTimer > 0 then return end
  toneDirty = false
  for _, k in ipairs({"exhaust", "engine"}) do
    local id = k == "exhaust" and engine.engineSoundIDExhaust or engine.engineSoundID
    if id and baseTone[k] then
      local params = {}
      for name, v in pairs(baseTone[k]) do params[name] = v + (TONES[tone].eq[name] or 0) end
      engine:setEngineSoundParameterList(id, params, k)
    end
  end
end

-- one line in beamng.log per braking phase: gauge and whistle every quarter of a second
local function updateTrace(dt, throttle, brake, rpm)
  local boost = electrics.values.turboBoost or 0
  if phase or (trace and throttle <= cfg.maxThrottle and trace.time < 6) then
    if not trace then trace = {time = 0, next = 0, rpm = rpm, brake = 0, list = {}, low = boost, rise = 0, frames = 0} end
    trace.time, trace.frames, trace.brake = trace.time + dt, trace.frames + 1, max(trace.brake, brake)
    trace.low = min(trace.low, boost)
    if throttle <= cfg.maxThrottle then trace.rise = max(trace.rise, boost - trace.low) end
    if trace.time >= trace.next then
      trace.next = trace.next + 0.25
      trace.list[#trace.list + 1] = string.format("%.2f/%d/%.2f%s", boost * 0.0689, heard[1], heard[2], phase and "" or "*")
    end
  elseif trace then
    if trace.time > 0.5 then
      log("I", "cherrier_rally2_ecu", string.format("lift %.1f s, brake %.1f, %.0f > %.0f rpm, %.0f fps, climbs back %.2f bar, ALS %s, whistle %d, bar/openings/volume every 0.25 s: %s",
        trace.time, trace.brake, trace.rpm, rpm, trace.frames / trace.time, trace.rise * 0.0689, LEVELS[level].name, whistle, table.concat(trace.list, " ")))
    end
    trace = nil
  end
end

-- cranking time before the engine fires. The game reads it when the starter engages, makes it longer below 20 °C and always
-- releases the engine at its end; here it only gets a new value between two starts. Short after a stall, longer when cold.
local function updateStarter(dt)
  if (engine.starterEngagedCoef or 0) > 0 then
    starter.cranked = true
    return
  end
  if starter.cranked then starter.cranked, starter.spread = false, random() end
  if (engine.outputAV1 or 0) > (engine.starterMaxAV or 0) * 1.1 then starter.off = 0 else starter.off = starter.off + dt end
  local warmth = min(max(((engine.thermals and engine.thermals.engineBlockTemperature or 80) - 20) / 50, 0), 1)
  local time = (cfg.restartTime + (cfg.coldCrankTime - cfg.restartTime) * 0.6 * (1 - warmth)) * (0.9 + 0.2 * starter.spread) -- a cold engine does not restart at once
  if starter.off > cfg.restartWindow and (electrics.values.airspeed or 0) < 3 then
    time = (cfg.coldCrankTime + (cfg.warmCrankTime - cfg.coldCrankTime) * warmth) * (0.8 + 0.4 * starter.spread)
  end
  engine.starterThrottleKillTime = time
end

local function updateGFX(dt)
  if dt <= 0 then return end
  local throttle, brake, rpm = electrics.values.throttle or 0, electrics.values.brake or 0, engine.outputRPM or 0
  previewTimer = max(previewTimer - dt, 0)
  updateStarter(dt)
  updateMap()
  updatePhase(dt, throttle, brake, rpm)
  updateSurge(dt, throttle)
  updateAntilag(dt, throttle, rpm)
  updateWhistle(dt, throttle)
  updateTone(dt)
  updateTrace(dt, throttle, brake, rpm)
end

local function preview()
  if (electrics.values.wheelspeed or 0) < 2 then
    local layer = WHISTLES[whistle].layers[1]
    previewLength = max(PREVIEW, layer and layer.shot and layer.shot + 0.2 or 0)
    previewTimer = previewLength
  end
end

local function nextWhistle(step)
  silence()
  if loadWorkshop() then whistle = 1 else whistle = (whistle - 1 + (step or 1)) % #WHISTLES + 1 end
  say(string.format("Whistle %d/%d: %s", whistle, #WHISTLES, WHISTLES[whistle].name))
  preview()
end

local function nextVolume()
  volume = volume % #VOLUMES + 1
  say(string.format("Whistle volume %d/%d", volume, #VOLUMES))
  preview()
end

local function nextExhaust()
  exhaust = exhaust % #EXHAUSTS + 1
  say(string.format("Exhaust under braking %d/%d", exhaust, #EXHAUSTS))
end

local function nextTone()
  tone = tone % #TONES + 1
  toneDirty, toneTimer = true, 0
  say(string.format("Exhaust tone %d/%d: %s", tone, #TONES, TONES[tone].name))
end

local function nextLevel()
  chosen = chosen % #LEVELS + 1
  level = max(chosen, MAPS[max(map, 1)].als)
  updatePops()
  say("Anti-lag: " .. LEVELS[level].name .. (level ~= chosen and " (" .. MAPS[map].name .. " map)" or ""))
end

local function toggleWet()
  wet = not wet
  updateMap()
  if map == 1 then say("Wet map " .. (wet and "on" or "off") .. ": used in stage mode") end
end

local function reset()
  starter.off, starter.cranked = math.huge, false
  armed, armTimer, coef, exhaustLoad, previewTimer, trace = false, 0, 0, 0, 0, nil
  phase, phaseTimer, throttleTimer, steadyAV = false, 0, 0, 0
  surge.on, surge.begins = false, false
  electrics.values.alsActive = false
  electrics.values.alsState = LEVELS[level].state
end

local function init(jbeamData)
  local turboData = v.data.turbocharger or {}
  cfg = {
    fallTime = jbeamData.fallTime or 2.4, -- [s] fade of the whistles that are not a sound bank
    endBoost = jbeamData.endBoost or 5, -- [psi] boost the drops tend to, ALS HIGH
    lowEndBoost = jbeamData.lowEndBoost or 2,
    minLoad = jbeamData.minLoad or 0.08, -- above the 0.05 where the game opens the valve
    blipTime = jbeamData.blipTime or 0.45, -- [s] throttle with the brake on: shorter is a downshift blip
    armRPM = jbeamData.armRPM or 3500,
    armTime = jbeamData.armTime or 0.3,
    minRPM = jbeamData.minRPM or 2200,
    minSpeed = jbeamData.minSpeed or 3, -- [m/s] of the car, not of the wheels: they can lock
    stopRPM = jbeamData.stopRPM or 600, -- below idle: the engine is stalling
    warmCrankTime = jbeamData.warmCrankTime or 1.3, -- [s] starter time before the engine fires, block at 70 °C
    coldCrankTime = jbeamData.coldCrankTime or 2.2, -- same, block at 20 °C
    restartTime = jbeamData.restartTime or 0.55, -- same, right after a stall: shorter than the 0.65 s of the game engine
    restartWindow = jbeamData.restartWindow or 45, -- [s] engine off for less than this counts as a stall
    maxThrottle = jbeamData.maxThrottle or 0.2,
    minBrake = jbeamData.minBrake or 0.2,
    holdTime = jbeamData.holdTime or 10, -- [s] then fades out, to protect the exhaust
    fadeTime = jbeamData.fadeTime or 3,
    lowPops = jbeamData.lowPops or 0.29, -- share of the after-fire kept with ALS LOW
    offPops = jbeamData.offPops or 0.19, -- same, ALS off and ROAD map
    fullBoost = jbeamData.fullBoost or 19, -- [psi] boost at full throttle
    span = jbeamData.span or 13, -- [psi] pressure lost at the end of a long braking
    roadCut = jbeamData.roadCut or 5.8, -- [psi] boost taken off on the ROAD map
    wetCut = jbeamData.wetCut or 4.35, -- same, WET map
    -- turbocharger data, to hold the turbine without hunting
    backPressure = turboData.backPressureCoef or 0.00002,
    friction = turboData.frictionCoef or 20,
    inertia = 0.075 * (turboData.inertia or 1), -- the game computes the turbine 100 times per second
    power = max(turboData.maxAntilagPower or 2200, 1)
  }
  GATES = {makeGate(0.14, 4, 0.15), makeGate(0.238, 3, 0.1), makeGate(0.6, 0.7, 0.04)}
  cfg.curve = {}
  for _, point in ipairs(turboData.pressurePSI or {}) do
    local x, y = tonumber(point[1]), tonumber(point[2])
    if x and y then cfg.curve[#cfg.curve + 1] = {x, y} end -- skips a header line
  end
  if #cfg.curve < 2 then cfg.curve = {{0, -3.5}, {150000, 35}} end
  table.sort(cfg.curve, function(a, b) return a[1] < b[1] end)
  local function pick(value, count, default) return min(max(math.floor((tonumber(value) or default) + 0.5), 1), count) end
  whistle, volume, pitch = pick(jbeamData.whistle, #WHISTLES, 1), pick(jbeamData.volume, #VOLUMES, 4), pick(jbeamData.pitch, #PITCHES, 3)
  rhythm, exhaust = pick(jbeamData.rhythm, #RHYTHMS, 5), pick(jbeamData.exhaust, #EXHAUSTS, 1)
  tone, chosen = pick(jbeamData.tone, #TONES, 1), pick(jbeamData.level, #LEVELS, 1)
  level, map, wet = chosen, 0, false
  loadWorkshop()
  engine = powertrain.getDevice(jbeamData.controlledEngine or "mainEngine")
  turbo = engine and engine.turbocharger
  if not (engine and turbo and turbo.isExisting and turbo.setAntilagCoef) then
    log("E", "cherrier_rally2_ecu", "No turbocharged engine found, ECU disabled")
    engine, turbo, M.updateGFX = nil, nil, nop
    return
  end
  pops = {engine.instantAfterFireCoef or 0, engine.sustainedAfterFireCoef or 0}
  updatePops()
  reset()
end

local function initSounds()
  if not engine then return end
  baseMinLoad = engine.soundMinLoadMixExhaust or engine.soundMinLoadMix or 0
  for _, k in ipairs({"exhaust", "engine"}) do
    local params = engine.soundConfiguration and engine.soundConfiguration[k] and engine.soundConfiguration[k].params
    if params and not baseTone[k] then
      baseTone[k] = {eq_b_gain = params.eq_b_gain or 0, eq_d_gain = params.eq_d_gain or 0, eq_e_gain = params.eq_e_gain or 0}
    end
  end
  toneDirty, toneTimer = tone > 1, 0.3
  getSources(WHISTLES[whistle]) -- loaded now, ready for the first braking
  log("I", "cherrier_rally2_ecu", string.format("ready: whistle %d, volume %d, pitch %d, tone %d, ALS %s", whistle, volume, pitch, tone, LEVELS[level].name))
end

local function resetSounds()
  silence()
  toneDirty, toneTimer = tone > 1, 0.3
end

M.init, M.reset, M.updateGFX = init, reset, updateGFX
M.initSounds, M.resetSounds = initSounds, resetSounds
M.nextWhistle, M.nextVolume, M.nextExhaust, M.nextTone, M.nextLevel, M.toggleWet = nextWhistle, nextVolume, nextExhaust, nextTone, nextLevel, toggleWet

return M
