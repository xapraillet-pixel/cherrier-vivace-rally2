-- Cherrier Rally2 brakes: brake bias adjustable from the driver's seat.
-- Moves torque from one axle to the other, the total stays the same. Only the brake torque of each wheel is changed,
-- the same way the game does it in wheels.scaleBrakeTorque. The handbrake is not affected.

local M = {}
M.type = "auxiliary"

local min, max, floor = math.min, math.max, math.floor
local front, rear = {}, {}
local base, bias, step, range = 0, 0, 0.01, 0.08 -- share of the front axle

local function apply()
  if base <= 0 then return end
  for _, wd in ipairs(front) do wd.brakeTorque = wd.initialBrakeTorque * bias / base end
  for _, wd in ipairs(rear) do wd.brakeTorque = wd.initialBrakeTorque * (1 - bias) / (1 - base) end
  electrics.values.cr2_bias = bias
end

local function change(direction)
  if base <= 0 then return end
  bias = min(max(floor((bias + direction * step) * 1000 + 0.5) / 1000, base - range), base + range)
  apply()
  guihooks.message(string.format("Brake bias: %.0f%% front%s", bias * 100, math.abs(bias - base) < 0.001 and " (setup)" or ""), 3, "cherrier_rally2_brakes")
end

-- the game gives the wheels their own torque back before this is called: the driver's setting is kept
local function reset()
  apply()
end

local function init(jbeamData)
  step, range = jbeamData.step or 0.01, jbeamData.range or 0.08
  front, rear = {}, {}
  local f, r = 0, 0
  for _, wd in pairs(wheels.wheelRotators) do
    if (wd.initialBrakeTorque or 0) > 0 then
      if string.sub(wd.name, 1, 1) == "F" then
        front[#front + 1], f = wd, f + wd.initialBrakeTorque
      else
        rear[#rear + 1], r = wd, r + wd.initialBrakeTorque
      end
    end
  end
  base = f > 0 and r > 0 and f / (f + r) or 0
  bias = base
  electrics.values.cr2_bias = base > 0 and bias or nil
end

M.init, M.reset = init, reset
M.moreFront = function() change(1) end
M.moreRear = function() change(-1) end

return M
