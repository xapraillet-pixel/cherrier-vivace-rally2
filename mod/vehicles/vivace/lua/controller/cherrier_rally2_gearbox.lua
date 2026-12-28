-- Cherrier Rally2 gearbox sound: metallic clack of a dog-ring sequential gearbox, on each gear change.
-- One sound on the gearbox, one in the cabin (bare shell). The engine and the road cover it: the higher the revs,
-- the load and the speed, the quieter it is. Loudest when the car crawls, and for the first gear at a standstill.
-- Sounds made by Outils/clac_boite.py. It only plays sounds: no force on the car, no change to the gearbox.

local M = {}
M.type = "auxiliary"

local abs, min, max, random = math.abs, math.min, math.max, math.random

local SOUND = "file:>art>sound>cherrier_rally2>gearbox_"
local SHIFTS = 3 -- recordings of a gear change, never the same twice in a row

local gearbox, cfg
local lastGear, lastShift = 0, 0

local function play(file, node, volume, pitch)
  if volume > 0 then obj:playSFXOnceCT(SOUND .. file .. ".wav", node, volume, pitch, 0, 0) end
end

local function updateGFX(dt)
  local gear = gearbox.gearIndex or 0
  if gear == lastGear then return end
  local rpm, throttle = electrics.values.rpm or 0, min(max(electrics.values.throttle or 0, 0), 1)
  local speed = abs(electrics.values.wheelspeed or 0)
  local still = speed < 1
  local pitch = 0.98 + 0.04 * random()
  if still and gear ~= 0 and (lastGear == 0 or lastGear * gear < 0) then
    -- first gear or reverse at a standstill: the dogs hit a gear that is not turning
    local force = rpm > 300 and min(max(rpm / cfg.idleRPM, 0.6), 1.5) or 0.4
    play("engage", cfg.node, cfg.engageVolume * force, pitch)
    play("cabin", cfg.cabinNode, cfg.cabinVolume * 0.7 * force, pitch)
  else
    local force = gear == 0 and 0.3 or 0.66 * (1 - 0.3 * min(rpm / cfg.fullRPM, 1)) * (1 - 0.22 * throttle) * (1 - 0.28 * min(speed / cfg.fullSpeed, 1))
    lastShift = (lastShift + random(SHIFTS - 1) - 1) % SHIFTS + 1
    play("shift_" .. lastShift, cfg.node, cfg.shiftVolume * force, pitch)
    play("cabin_shift", cfg.cabinNode, cfg.cabinVolume * force, pitch)
  end
  lastGear = gear
end

local function reset()
  lastGear = gearbox and gearbox.gearIndex or 0
end

local function init(jbeamData)
  gearbox = powertrain.getDevice(jbeamData.gearboxName or "gearbox")
  local node = jbeamData.soundNode_nodes and jbeamData.soundNode_nodes[1]
  if not gearbox or type(node) ~= "number" then
    log("W", "cherrier_rally2_gearbox", "gearbox or sound node not found, sound disabled")
    M.updateGFX = nop
    return
  end
  local cabin = jbeamData.cabinNode_nodes and jbeamData.cabinNode_nodes[1]
  cfg = {
    node = node,
    cabinNode = type(cabin) == "number" and cabin or node,
    shiftVolume = jbeamData.shiftVolume or 3,
    engageVolume = jbeamData.engageVolume or 3,
    cabinVolume = jbeamData.cabinVolume or 1.5,
    idleRPM = jbeamData.idleRPM or 1500,
    fullRPM = jbeamData.fullRPM or 7000, -- the engine covers the gearbox the most from here
    fullSpeed = jbeamData.fullSpeed or 45 -- [m/s] same for the road and wind noise
  }
  reset()
end

M.init, M.reset, M.updateGFX = init, reset, updateGFX

return M
