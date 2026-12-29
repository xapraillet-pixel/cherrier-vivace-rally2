-- Cherrier Rally2 dash: display modes (road, warm-up, stage), warm-up on the service stands, launch control.
-- Uses only the temporary rev limiter and the raised idle of the engine: the anti-lag stays with cherrier_rally2_ecu.

local M = {}
M.type = "auxiliary"

local min, max, floor = math.min, math.max, math.floor
local rpmToAV = 0.10471971768

local ROAD, WARM, STAGE = 1, 2, 3
local NAMES = {"ROAD", "WARM-UP", "STAGE"}
-- launch: 0 off, 1 armed, 2 held on the launch limiter, 3 car released
local mode, launch, launchTimer = ROAD, 0, 0
local launchHeld = false -- the handbrake has been seen on since the launch was armed
-- warm-up: 0 off, 1 no engine, 2 not on the stands, 3 water and oil only: the wheels do not turn, 4 working, 5 ready
local warm, idleRaised, progress = 0, 0, 0
-- auto: road or stage mode is chosen each time the engine starts. coldLimit: revs held down until the oil is warm
local auto, wasRunning, coldLimit = false, false, false
-- service stands: names of the groups that hold them. They stay removed after a reset, until they are asked for again
local stands, standsRemoved, standsDone = {}, false, false
local bottleTime, bottleEmpty = 0, false
local STAND_MESHES = {"cherrier_rally2_stand_fl", "cherrier_rally2_stand_fr", "cherrier_rally2_stand_rl", "cherrier_rally2_stand_rr"}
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

local function running()
  local v = electrics.values.engineRunning
  return v == true or (type(v) == "number" and v > 0)
end

local function setLaunch(value)
  if launch == value then return end
  -- the clutch is held down while the car waits on the line, then let go
  if value == 1 and launch == 0 then
    launchHeld = false
    input.event("parkingbrake", 1, 2)
    input.event("clutch", 1, 2)
  elseif (launch == 1 or launch == 2) and (value == 0 or value == 3) then
    input.event("clutch", 0, value == 3 and 0 or 2)
  end
  if engine then
    coldLimit = false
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

-- engine started cold: road mode. Started again hot: stage mode, ready to leave
local function updateStart()
  local now = running()
  if now and not wasRunning and auto and mode ~= WARM then
    local wanted = (electrics.values.watertemp or 0) < cfg.hotStart and ROAD or STAGE
    if wanted ~= mode then setMode(wanted) end
  end
  wasRunning = now
end

-- road and warm-up modes: revs held down while the oil is cold. Stage mode never limits. With the automatic gear changes of the
-- game there is no limit: the game changes up above it and would stay in first gear
local function updateCold()
  if launch > 0 then return end
  local wanted = running() and mode ~= STAGE and electrics.values.gearboxMode ~= "arcade" and (electrics.values.oiltemp or 100) < cfg.coldOil
  if wanted == coldLimit then return end
  coldLimit = wanted
  if wanted then
    engine:setTempRevLimiter(cfg.coldLimitRPM * rpmToAV, cfg.launchOvershoot * rpmToAV)
    say(string.format("Cold oil: %d rpm at most, stage mode removes the limit", cfg.coldLimitRPM))
  else
    engine:resetTempRevLimiter()
  end
end

-- the car is put down and the stands leave with the mechanics
local function hideStands(hidden)
  for _, mesh in ipairs(STAND_MESHES) do
    obj:queueGameEngineLua(string.format("local o = getObjectByID(%d) if o then o:setMeshAlpha(%d, '%s') end", obj:getId(), hidden and 0 or 1, mesh))
  end
end

local function onStands()
  if standsRemoved or #stands < 4 then return false end
  for _, group in ipairs(stands) do
    if beamstate.brokenBreakGroups and beamstate.brokenBreakGroups[group] then return false end
  end
  return true
end

local function updateStands()
  if not standsRemoved or standsDone then return end
  standsDone = true
  for _, group in ipairs(stands) do beamstate.breakBreakGroup(group) end
  hideStands(true)
end

local function toggleStands()
  if #stands == 0 then
    say("Stands: not fitted. Parts > Body > Service Stands")
  elseif not standsRemoved then
    standsRemoved = true
    say("Stands removed")
  else
    if (electrics.values.wheelspeed or 0) > 1 then
      say("Stands: stop the car first")
      return
    end
    -- the game puts the car back on its stands at the same place, repaired as after a service
    standsRemoved, standsDone = false, false
    say("Stands fitted")
    obj:queueGameEngineLua(string.format("local o = getObjectByID(%d) if o then spawn.safeTeleport(o, o:getPosition(), quatFromDir(o:getDirectionVector(), o:getDirectionVectorUp())) end", obj:getId()))
  end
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

-- fire system: one bottle, 8 s of agent in the cabin and the engine bay. It stops the engine and cuts the battery, as the FIA rule asks
local function fireSystem()
  if bottleEmpty then
    say("Fire system: bottle empty, refilled at the next car reset")
    return
  end
  bottleEmpty, bottleTime = true, 8
  electrics.setIgnitionLevel(0)
  say("Fire system released: engine and battery off")
end

local function updateBottle(dt)
  if bottleTime <= 0 then return end
  -- twice a second: puts out what is burning and stops hot parts from lighting up again
  if math.floor(bottleTime * 2) ~= math.floor((bottleTime - dt) * 2) then fire.extinguishVehicle() end
  bottleTime = bottleTime - dt
end

-- one press is enough: the game keeps cranking until the engine fires, then goes back to ignition on by itself.
-- Releasing the starter earlier would leave the engine without fuel
local function startEngine()
  if not engine then return end
  if engine.isDisabled then
    say("Engine cannot start: no fuel or broken")
  elseif running() and (electrics.values.ignitionLevel or 0) >= 2 then
    say("Engine already running")
  else
    electrics.setIgnitionLevel(3)
  end
end

-- the co-driver belongs to the rally mode of the game, outside of the car
local function moveNotes(earlier)
  obj:queueGameEngineLua(earlier and "if gameplay_rally then gameplay_rally.actionCodriverCallsEarlier() end" or "if gameplay_rally then gameplay_rally.actionCodriverCallsLater() end")
end

-- one button: stage mode, handbrake and clutch are done by the car. Full throttle, then let the handbrake go
local function toggleLaunch()
  if launch > 0 then
    setLaunch(0)
    say("Launch control: off")
  elseif not running() then
    say("Launch control: start the engine first")
  elseif (electrics.values.wheelspeed or 0) > 0.5 then
    say("Launch control: stop the car first")
  elseif electrics.values.gearboxMode ~= "arcade" and (electrics.values.gearIndex or 0) < 1 then
    say("Launch control: select first gear")
  else
    if mode ~= STAGE then setMode(STAGE, true) end
    setLaunch(1)
    say("Launch control ready: full throttle, then tap the handbrake to go")
  end
end

local function updateLaunch(dt)
  if launch == 0 then return end
  launchTimer = launchTimer + dt
  local throttle, handbrake = electrics.values.throttle or 0, electrics.values.parkingbrake or 0
  if handbrake > 0.5 then launchHeld = true end
  if launch == 3 then
    if launchTimer > 1.5 then setLaunch(0) end
  elseif not launchHeld then
    if launchTimer > 1 then setLaunch(0) end -- the handbrake does not work
  elseif handbrake < 0.1 then
    setLaunch(launch == 2 and 3 or 0) -- handbrake released: full revs again
  elseif launch == 1 and throttle > 0.8 and (engine.outputRPM or 0) > cfg.launchRPM * 0.9 then
    launch = 2 -- held on the limiter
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
    if wd.enableBrakeThermals and wd.brakeCoreTemperature < cfg.brakeTarget and math.abs(wd.angularVelocity or 0) > 2 then
      -- the same energy for each kilogram: the four discs are ready together
      wd.brakeSurfaceTemperature = wd.brakeSurfaceTemperature + cfg.brakeRate / 0.15 * dt
    end
  end
end

-- on the stands with the engine running: the heater of the service crew is plugged in, water and oil warm up. The brakes only
-- warm up when the wheels turn: first gear, pads dragging, faster with the brake pedal
local function updateWarm(dt, frontTemp, rearTemp)
  if mode ~= WARM then return end
  local v = electrics.values
  local water, oil = v.watertemp or 0, v.oiltemp or 0
  local function part(value, target) return min(max((value - 20) / (target - 20), 0), 1) end
  progress = min(part(water, cfg.waterTarget), part(oil, cfg.oilTarget), part(frontTemp, cfg.brakeTarget - 5), part(rearTemp, cfg.brakeTarget - 5))
  local turning = (v.wheelspeed or 0) > 1
  if not onStands() then
    warm = 2
  elseif not running() then
    warm = 1
  else
    warm = (progress >= 1 or (warm == 5 and progress > 0.93)) and 5 or turning and 4 or 3
  end
  if warm == 3 or warm == 4 then
    -- no high revs before the oil is warm
    raiseIdle(oil < cfg.coldOil and cfg.coldRPM or cfg.warmRPM)
    local t = engine.thermals
    if t and t.coolantTemperature and t.coolantTemperature < cfg.waterTarget + 2 then
      t.coolantTemperature = t.coolantTemperature + cfg.waterRate * dt
      if t.engineBlockTemperature < t.coolantTemperature then t.engineBlockTemperature = t.engineBlockTemperature + cfg.waterRate * dt end
    end
    if t and t.oilTemperature and t.oilTemperature < cfg.oilTarget + 2 then t.oilTemperature = t.oilTemperature + cfg.waterRate * dt end
    if turning then
      local pedal = 1 + min(v.brake or 0, 0.5) * 2
      heat(front, dt * pedal)
      heat(rear, dt * pedal)
    end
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
  updateBottle(dt)
  updateStands()
  updateStart()
  updateCold()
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
  setLaunch(0)
  raiseIdle(0)
  if coldLimit then engine:resetTempRevLimiter() end
  coldLimit, wasRunning, standsDone = false, false, false
  if #stands > 0 and not standsRemoved then hideStands(false) end
  idleRaised, warm, progress = 0, 0, 0
  peak, tripStart = 0, 0
  bottleTime, bottleEmpty = 0, false
  alert, alertCount, alertNew, alertTimer, alertShown = 0, 0, 0, 1, {}
end

local function init(jbeamData)
  cfg = {
    launchRPM = jbeamData.launchRPM or 4500, -- peak of the torque curve
    launchOvershoot = jbeamData.launchOvershoot or 150,
    hotStart = jbeamData.hotStart or 60, -- [C] water: above it, the engine is started hot
    coldLimitRPM = jbeamData.coldLimitRPM or 5000,
    waterRate = jbeamData.waterRate or 0.6, -- [K/s] about two minutes from 20 to 80, much longer on the real car
    waterTarget = jbeamData.waterTarget or 80, -- [C]
    oilTarget = jbeamData.oilTarget or 90,
    brakeTarget = jbeamData.brakeTarget or 300,
    brakeRate = jbeamData.brakeRate or 1.8, -- [K/s] whole disc
    coldOil = jbeamData.coldOil or 50,
    coldRPM = jbeamData.coldRPM or 2000,
    warmRPM = jbeamData.warmRPM or 3000,
    idleThrottle = jbeamData.idleThrottle or 0.35
  }
  engine = powertrain.getDevice("mainEngine")
  front, rear = {}, {}
  for i = 0, wheels.wheelRotatorCount - 1 do
    local wd = wheels.wheelRotators[i]
    table.insert(string.sub(wd.name, 1, 1) == "F" and front or rear, wd)
  end
  launch, launchTimer, idleRaised, warm, progress = 0, 0, 0, 0, 0
  alert, alertCount, alertNew, alertTimer, alertShown = 0, 0, 0, 1, {}
  auto = (jbeamData.mode or 0) < 1
  setMode(auto and ROAD or jbeamData.mode, true)
  coldLimit, wasRunning = false, false
  stands, standsRemoved, standsDone = {}, false, false
  local seen = {}
  for _, b in pairs(v.data.beams) do
    local group = b.breakGroup
    if type(group) == "string" and not seen[group] and group:find("^cherrier_rally2_stand_") then
      seen[group] = true
      table.insert(stands, group)
    end
  end
  M.updateGFX = engine and updateGFX or nop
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
M.fireSystem = fireSystem
M.startEngine = startEngine
M.toggleStands = toggleStands
M.moveNotes = moveNotes
M.toggleMapLight = function()
  electrics.values.cr2_maplight = (electrics.values.cr2_maplight or 0) > 0 and 0 or 1
end

return M
