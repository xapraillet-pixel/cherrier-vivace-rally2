-- Cherrier Rally2 dash: display modes (road, warm-up, stage), warm-up at standstill, launch control.
-- Uses only the temporary rev limiter and the raised idle of the engine: the anti-lag stays with cherrier_rally2_ecu.

local M = {}
M.type = "auxiliary"

local min, max, floor = math.min, math.max, math.floor
local rpmToAV = 0.10471971768

local ROAD, WARM, STAGE = 1, 2, 3
local NAMES = {"ROAD", "WARM-UP", "STAGE"}
-- launch: 0 off, 1 armed, 2 held on the launch limiter, 3 car released
local mode, launch, launchTimer = ROAD, 0, 0
-- warm-up: 0 off, 1 no engine, 2 handbrake off, 3 not in neutral, 4 working, 5 ready
local warm, idleRaised, progress = 0, 0, 0
local page, dim, peak, tripStart = 1, 0, 0, 0
local engine, cfg
-- alerts: code of the worst one (0 none), number of them, and 1 for a few seconds after a new one appears
local alert, alertCount, alertNew, alertTimer, alertShown = 0, 0, 0, 0, {}
local front, rear = {}, {}

local function say(text)
  guihooks.message(text, 3, "cherrier_rally2_dash")
end

local function raiseIdle(rpm)
  if not engine or idleRaised == rpm then return end
  idleRaised = rpm
  engine.idleAVOverwrite = rpm * rpmToAV
  engine.maxIdleThrottleOverwrite = rpm > 0 and cfg.idleThrottle or 0
end

local function setLaunch(value)
  if launch == value then return end
  if engine then
    if value == 1 or value == 2 then
      engine:setTempRevLimiter(cfg.launchRPM * rpmToAV, cfg.launchOvershoot * rpmToAV)
    else
      engine:resetTempRevLimiter()
    end
  end
  launch, launchTimer = value, 0
end

local function setMode(value, silent)
  mode = min(max(floor(value or ROAD), ROAD), STAGE)
  if mode ~= STAGE then setLaunch(0) end
  if mode ~= WARM then
    raiseIdle(0)
    warm = 0
  end
  if not silent then say("Display: " .. NAMES[mode]) end
end

local function nextMode()
  setMode(mode % STAGE + 1)
end

local function previousMode()
  setMode((mode + 1) % STAGE + 1)
end

local function nextPage()
  page = page % 2 + 1
end

local function toggleDim()
  dim = 1 - dim
end

local function resetTrip()
  tripStart = electrics.values.trip or 0
  say("Trip distance: back to zero")
end

local function resetPeak()
  peak = 0
  say("Highest boost: back to zero")
end

-- ignition switch: position 2, or back to 1 (engine off, displays still on). MASTER cuts everything
-- STARTING RECORDER: writes to beamng.log what the key and the starter really do. To be removed before release.
local seen = ""
local function record(what)
  log("I", "cherrier_rally2_dash", string.format("%s: ignition %s, starter %.0f, running %s, %.0f rpm, stalled %s, broken %s", what, tostring(electrics.values.ignitionLevel),
    engine.starterEngagedCoef or 0, tostring(electrics.values.engineRunning), engine.outputRPM or 0, tostring(engine.isStalled), tostring(engine.isDisabled)))
end
local function recordChanges()
  local now = string.format("%s %.0f %s %s %s", tostring(electrics.values.ignitionLevel), engine.starterEngagedCoef or 0, tostring(electrics.values.engineRunning), tostring(engine.isStalled), tostring(engine.isDisabled))
  if now ~= seen then
    seen = now
    record("change")
  end
end

local function toggleIgnition()
  if (electrics.values.ignitionLevel or 0) >= 2 then
    electrics.setIgnitionLevel(1)
    say("Ignition: off")
  else
    electrics.setIgnitionLevel(2)
    say("Ignition: on, press START")
  end
end

local function masterOff()
  electrics.setIgnitionLevel(0)
  say("Master switch: everything off")
end

-- one press is enough: the game keeps cranking until the engine fires, then goes back to ignition on by itself.
-- Releasing the starter earlier would leave the engine without fuel
local function startEngine()
  if not engine then return end
  record("START button")
  local running = electrics.values.engineRunning
  if engine.isDisabled then
    say("Engine cannot start: no fuel or broken")
  elseif running and running ~= 0 and (electrics.values.ignitionLevel or 0) >= 2 then
    say("Engine already running")
  else
    electrics.setIgnitionLevel(3)
  end
end

-- ignition key of the game (V on a keyboard). In the game a short press only moves the ignition one step and the starter
-- must be held until the engine fires. Here one short press does it all: ignition, then starter. Engine running: a press stops it.
local key = {time = -1, stop = false}

local function keyDown()
  record("ignition key")
  if key.time >= 0 then return end
  local running = (electrics.values.engineRunning or 0) ~= 0 and (electrics.values.ignitionLevel or 0) >= 2
  key.stop = running
  if running then return end
  if engine.isDisabled then
    say("Engine cannot start: no fuel or broken")
    return
  end
  key.time = 0
  electrics.setIgnitionLevel(2)
end

local function keyUp()
  if key.stop then electrics.setIgnitionLevel(1) end
  key.stop = false
end

local function updateKey(dt)
  if key.time < 0 then return end
  key.time = key.time + dt
  local level = electrics.values.ignitionLevel or 0
  if level < 2 or engine.isDisabled then -- switched off meanwhile
    key.time = -1
  elseif key.time < cfg.keyDelay then
    return
  elseif (electrics.values.engineRunning or 0) ~= 0 then
    key.time = -1
  elseif key.time > cfg.keyTimeout then
    key.time = -1
    electrics.setIgnitionLevel(2)
    say("Engine did not start")
  elseif (engine.starterEngagedCoef or 0) == 0 then -- also tries again if the engine was still slowing down
    electrics.setIgnitionLevel(3)
  end
end

-- the co-driver belongs to the rally mode of the game, outside of the car
local function moveNotes(earlier)
  obj:queueGameEngineLua(earlier and "if gameplay_rally then gameplay_rally.actionCodriverCallsEarlier() end" or "if gameplay_rally then gameplay_rally.actionCodriverCallsLater() end")
end

-- as on the start line: handbrake on, stage mode, then the launch button
local function toggleLaunch()
  if launch > 0 then
    setLaunch(0)
    say("Launch control: off")
  elseif mode ~= STAGE then
    say("Launch control: select stage mode first")
  elseif (electrics.values.parkingbrake or 0) < 0.5 or (electrics.values.wheelspeed or 0) > 0.5 then
    say("Launch control: stop the car and pull the handbrake")
  else
    setLaunch(1)
    say("Launch control: armed")
  end
end

local function updateLaunch(dt)
  if launch == 0 then return end
  launchTimer = launchTimer + dt
  local throttle, handbrake = electrics.values.throttle or 0, electrics.values.parkingbrake or 0
  if launch == 3 then
    if launchTimer > 1.5 then setLaunch(0) end
  elseif handbrake < 0.1 then
    setLaunch(launch == 2 and 3 or 0) -- handbrake released: full revs again
  elseif launch == 1 and throttle > 0.8 and (engine.outputRPM or 0) > cfg.launchRPM * 0.9 then
    launch = 2
  elseif launch == 2 and throttle < 0.5 then
    launch = 1
  end
end

local function average(list)
  local sum = 0
  for _, wd in ipairs(list) do sum = sum + (wd.brakeCoreTemperature or 0) end
  return #list > 0 and sum / #list or 0
end

local function heat(list, dt)
  for _, wd in ipairs(list) do
    if wd.enableBrakeThermals and wd.brakeCoreTemperature < cfg.brakeTarget then
      -- the same energy for each kilogram: the four discs are ready together
      wd.brakeSurfaceTemperature = wd.brakeSurfaceTemperature + cfg.brakeRate / 0.15 * dt
    end
  end
end

local function updateWarm(dt, frontTemp, rearTemp)
  if mode ~= WARM then return end
  local v = electrics.values
  local water, oil = v.watertemp or 0, v.oiltemp or 0
  local function part(value, target) return min(max((value - 20) / (target - 20), 0), 1) end
  progress = min(part(water, cfg.waterTarget), part(oil, cfg.oilTarget), part(frontTemp, cfg.brakeTarget - 5), part(rearTemp, cfg.brakeTarget - 5))
  if (v.engineRunning or 0) == 0 or v.engineRunning == false then
    warm = 1
  elseif (v.parkingbrake or 0) < 0.5 or (v.wheelspeed or 0) > 0.5 then
    warm = 2
  elseif (v.gearIndex or 0) ~= 0 then
    warm = 3
  else
    warm = (progress >= 1 or (warm == 5 and progress > 0.93)) and 5 or 4
  end
  if warm == 4 then
    -- no high revs before the oil is warm
    raiseIdle(oil < cfg.coldOil and cfg.coldRPM or cfg.warmRPM)
    heat(front, dt)
    heat(rear, dt)
  else
    raiseIdle(0)
  end
end

local function hurt(...)
  for _, name in ipairs({...}) do
    if damageTracker.getDamage("engine", name) then return true end
  end
  return false
end

local function deformed(name)
  local group = beamstate.deformGroupDamage and beamstate.deformGroupDamage[name]
  return group and (group.eventCount or 0) > 0
end

-- worst first. The texts of the displays are in the same order in screen.html
local ALERTS = {
  {"Engine failure", function() return hurt("engineLockedUp", "engineHydrolocked", "blockMelted", "cylinderWallsMelted", "catastrophicOverrevDamage", "catastrophicOverTorqueDamage") end},
  {"Oil pressure low: stop the engine", function() return hurt("starvedOfOil", "oilLevelCritical") end},
  {"Water temperature too high", function(v) return (v.watertemp or 0) > 110 or hurt("coolantOverheating") end},
  {"Oil temperature too high", function(v) return (v.oiltemp or 0) > 135 or hurt("oilOverheating") end},
  {"Turbo damaged", function() return deformed("mainEngine_turbo") end},
  {"Intake damaged: less power", function() return deformed("mainEngine_intercooler") or deformed("mainEngine_intercoolerPiping") or hurt("inductionSystemDamaged") and not deformed("mainEngine_turbo") end},
  {"Water leak", function() return hurt("radiatorLeak") end},
  {"Oil leak", function() return hurt("oilpanLeak", "oilRadiatorLeak") end},
  {"Engine damaged", function() return hurt("headGasketDamaged", "pistonRingsDamaged", "rodBearingsDamaged", "impactDamage", "mildOverrevDamage", "engineReducedTorque") end},
  {"Puncture", function() return beamstate.lowpressure end}
}

-- twice a second. A new alert is also written once as a message of the game
local function updateAlerts(dt)
  if alertNew > 0 then alertNew = max(alertNew - dt, 0) end
  alertTimer = alertTimer - dt
  if alertTimer > 0 then return end
  alertTimer = 0.5
  local worst, count, fresh = 0, 0, nil
  for i, one in ipairs(ALERTS) do
    local on = one[2](electrics.values) and true or false
    if on then
      count = count + 1
      if worst == 0 then worst = i end
      if not alertShown[i] then fresh = fresh or i end
    end
    alertShown[i] = on
  end
  alert, alertCount = worst, count
  if fresh then
    alertNew = 5
    guihooks.message(ALERTS[fresh][1], 5, "cherrier_rally2_alert")
  end
  if count == 0 then alertNew = 0 end
end

local function updateGFX(dt)
  updateAlerts(dt)
  updateKey(dt)
  recordChanges()
  local frontTemp, rearTemp = average(front), average(rear)
  updateLaunch(dt)
  updateWarm(dt, frontTemp, rearTemp)
  local v = electrics.values
  v.cr2_mode, v.cr2_launch, v.cr2_launchRPM = mode, launch, cfg.launchRPM
  peak = max(peak, v.turboBoost or 0)
  local trip = v.trip or 0
  if trip < tripStart then tripStart = 0 end
  v.cr2_page, v.cr2_dim, v.cr2_peak, v.cr2_trip = page, dim, peak, trip - tripStart
  v.cr2_warm, v.cr2_progress = warm, progress
  v.cr2_alert, v.cr2_alertCount, v.cr2_alertNew = alert, alertCount, alertNew > 0 and 1 or 0
  v.cr2_brakeF, v.cr2_brakeR = frontTemp, rearTemp
end

local function reset()
  key.time, key.stop = -1, false
  setLaunch(0)
  raiseIdle(0)
  idleRaised, warm, progress = 0, 0, 0
  peak, tripStart = 0, 0
  alert, alertCount, alertNew, alertTimer, alertShown = 0, 0, 0, 1, {}
end

local function init(jbeamData)
  cfg = {
    launchRPM = jbeamData.launchRPM or 4500, -- peak of the torque curve
    launchOvershoot = jbeamData.launchOvershoot or 150,
    waterTarget = jbeamData.waterTarget or 80, -- [C]
    oilTarget = jbeamData.oilTarget or 90,
    brakeTarget = jbeamData.brakeTarget or 300,
    brakeRate = jbeamData.brakeRate or 1.8, -- [K/s] whole disc
    coldOil = jbeamData.coldOil or 50,
    coldRPM = jbeamData.coldRPM or 2000,
    warmRPM = jbeamData.warmRPM or 3000,
    idleThrottle = jbeamData.idleThrottle or 0.35,
    keyDelay = jbeamData.keyDelay or 0.4, -- [s] ignition on before the starter turns
    keyTimeout = jbeamData.keyTimeout or 8 -- [s] gives up after this
  }
  engine = powertrain.getDevice("mainEngine")
  front, rear = {}, {}
  for i = 0, wheels.wheelRotatorCount - 1 do
    local wd = wheels.wheelRotators[i]
    table.insert(string.sub(wd.name, 1, 1) == "F" and front or rear, wd)
  end
  launch, launchTimer, idleRaised, warm, progress = 0, 0, 0, 0, 0
  alert, alertCount, alertNew, alertTimer, alertShown = 0, 0, 0, 1, {}
  setMode(jbeamData.mode or ROAD, true)
  M.updateGFX = engine and updateGFX or nop
  if engine then -- this car only: each vehicle has its own electrics
    electrics.toggleIgnitionLevelOnDown, electrics.toggleIgnitionLevelOnUp = keyDown, keyUp
  end
end

M.init = init
M.reset = reset
M.updateGFX = nop
M.setMode = setMode
M.nextMode = nextMode
M.toggleLaunch = toggleLaunch
M.previousMode = previousMode
M.nextPage = nextPage
M.toggleDim = toggleDim
M.resetTrip = resetTrip
M.resetPeak = resetPeak
M.toggleIgnition = toggleIgnition
M.masterOff = masterOff
M.startEngine = startEngine
M.moveNotes = moveNotes
M.toggleMapLight = function()
  electrics.values.cr2_maplight = (electrics.values.cr2_maplight or 0) > 0 and 0 or 1
end

return M
