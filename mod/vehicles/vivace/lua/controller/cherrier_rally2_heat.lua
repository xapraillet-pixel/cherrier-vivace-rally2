-- Cherrier Rally2 exhaust heat: the header and the turbine housing glow when they are hot enough.
-- The game only knows one exhaust temperature, far too low for this: two metal temperatures are computed here.
-- Each one is heated by the exhaust gas and cooled by radiation, air and conduction. Nothing else in the car is changed.

local M = {}
M.type = "auxiliary"

local min, max, floor, sqrt = math.min, math.max, math.floor, math.sqrt

local STEP = 0.1 -- [s]
-- colour of hot steel, approximate: {temperature [C], light 0 to 1, share of green and blue 0 to 1}
local LIGHT = {{550, 0, 0}, {600, 0.008, 0.04}, {650, 0.032, 0.08}, {700, 0.075, 0.09}, {750, 0.14, 0.12}, {800, 0.25, 0.24}, {900, 0.60, 0.60}, {1000, 1, 1}}

-- heat [J/K], gas: exchange with the gas at full flow [W/K], radiation [W/K4], air: exchange with still air [W/K], cold: conduction to the cooled parts [W/K]
local PARTS = {
  {name = "header", material = "cherrier_rally2_header", heat = 1100, gas = 55, radiation = 2.7e-9, air = 1.5, cold = 1.0, drop = 0},
  {name = "turbine", material = "cherrier_rally2_turbine", heat = 2000, gas = 60, radiation = 1.6e-9, air = 0.9, cold = 3.0, drop = 25}
}

local engine
local ambient, timer = 20, 0
local gasTemperature, gasFlow = 20, 0
local logTimer = 0 -- TEST LOG: remove before release

local function light(t)
  if t <= LIGHT[1][1] then return 0, 0 end
  for i = 2, #LIGHT do
    local a, b = LIGHT[i - 1], LIGHT[i]
    if t <= b[1] then
      local x = (t - a[1]) / (b[1] - a[1])
      return a[2] + (b[2] - a[2]) * x, a[3] + (b[3] - a[3]) * x
    end
  end
  return 1, 1
end

local function show(part)
  local level, tint = light(part.temperature)
  local r = floor(level * 255 + 0.5)
  local g = floor(level * tint * 255 + 0.5)
  if r == part.r and g == part.g then return end
  part.r, part.g = r, g
  for _, id in ipairs(part.switches) do
    obj:setMaterialEmissiveFactor(id, color(r, g, g))
  end
  -- read by the glowMap: switches between the plain and the glowing material
  electrics.values["cr2_heat_" .. part.name] = r / 255
end

-- temperature [C] and flow (0 to 1) of the exhaust gas
local function updateGas()
  gasTemperature, gasFlow = ambient, 0
  if not engine or engine.isDisabled or engine.isStalled or (engine.ignitionCoef or 1) <= 0 then return end
  local av = engine.outputAV1 or 0
  local top = engine.maxAV or 785
  if av < 30 or top <= 0 then return end
  local speed = min(av / top, 1.1)
  local load = min(max(engine.instantEngineLoad or 0, 0), 1)
  local boost = electrics.values.turboBoost -- [psi]
  local charge = boost and 0.4 + 0.6 * min(max(boost / 19, 0), 1) or 0.6
  if electrics.values.alsActive then -- fuel burns in the header
    local high = electrics.values.alsState == "high"
    gasTemperature, gasFlow = high and 1050 or 980, speed * (high and 0.45 or 0.30)
  elseif load < 0.03 and speed > 0.25 then -- overrun, fuel cut: the engine only pumps air
    gasTemperature, gasFlow = 200, speed * 0.10
  else
    gasTemperature, gasFlow = 420 + 530 * sqrt(load), speed * (0.10 + 0.90 * load * charge)
  end
end

local function updatePart(part, dt)
  local t = part.temperature
  local kelvin, outside = t + 273.15, ambient + 273.15
  local wind = 1 + 0.25 * sqrt(min(electrics.values.airspeed or 0, 60)) -- little air behind the engine
  if part.node and obj:inWater(part.node) then wind = 60 end
  local power = part.gas * gasFlow ^ 0.8 * (gasTemperature - part.drop - t)
  power = power - part.radiation * (kelvin ^ 4 - outside ^ 4) - part.air * wind * (t - ambient) - part.cold * max(t - max(ambient, 90), 0)
  part.temperature = max(t + power / part.heat * dt, ambient)
end

local function updateGFX(dt)
  timer = timer + dt
  if timer < STEP then return end
  local elapsed = min(timer, 1)
  timer = 0
  updateGas()
  for _, part in ipairs(PARTS) do
    updatePart(part, elapsed)
    show(part)
  end
  -- TEST LOG: remove before release
  logTimer = logTimer + elapsed
  if logTimer >= 5 then
    logTimer = 0
    local a, b = PARTS[1], PARTS[2]
    log("I", "cr2_heat", string.format("header %.0f C glow %.3f | turbine %.0f C glow %.3f | gas %.0f C flow %.2f | switches %d/%d", a.temperature, (a.r or 0) / 255, b.temperature, (b.r or 0) / 255, gasTemperature, gasFlow, #a.switches, #b.switches))
  end
end

local function reset()
  ambient = obj:getEnvTemperature() - 273.15
  timer = 0
  for _, part in ipairs(PARTS) do
    part.temperature = ambient
    part.r, part.g = nil, nil
    show(part)
  end
end

local function init()
  engine = powertrain.getDevice("mainEngine")
  if engine and (not engine.thermals or engine.requiredEnergyType == "electricEnergy") then engine = nil end
  local triggers = v.data._materials and v.data._materials.triggers or {}
  for _, part in ipairs(PARTS) do
    part.switches = {}
    part.node = engine and engine.engineNodeID
    for _, trigger in pairs(triggers) do
      if trigger.orgMat == part.material and trigger.msc then part.switches[#part.switches + 1] = trigger.msc end
    end
  end
  reset()
end

-- header and turbine housing temperatures [C], gas temperature [C], gas flow 0 to 1
local function getTemperatures()
  return PARTS[1].temperature, PARTS[2].temperature, gasTemperature, gasFlow
end

M.init = init
M.reset = reset
M.updateGFX = updateGFX
M.getTemperatures = getTemperatures

return M
