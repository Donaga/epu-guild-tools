local _, ns = ...
-- Explicitly reported units and phases. No loot, movement, sales or terrain inference.
local active, last
local PHASES = {travel = true, gathering = true, bags = true, contested = true, other = true}
local function Number(value, max)
  return type(value) == "number" and value == value and value >= 0 and value <= max
end
local function Accrue(s)
  local now = GetTime()
  local elapsed = math.max(0, now - s.at)
  s.seconds = s.seconds + elapsed
  s.phases[s.phase] = s.phases[s.phase] + elapsed
  s.at = now
end

function ns.GatheringSessionStart(item, map)
  if active then return false, "Stop the current measured session first." end
  if not ns.PositiveInt(item) or not ns.PositiveInt(map) then
    return false, "Start a route for one selected material first."
  end
  active = {item = item, map = map, at = GetTime(), seconds = 0, units = 0, reports = 0,
    phase = "travel", phases = {travel = 0, gathering = 0, bags = 0, contested = 0, other = 0}}
  return true
end

function ns.GatheringSessionUnits(value)
  if not active then return false, "Start a measured session first." end
  if not Number(value, 100000) or value < 1 or value ~= math.floor(value) then
    return false, "Report a whole number of newly gathered units from 1 to 100000."
  end
  if active.units + value > 1000000 then return false, "Session unit limit reached; start a new session." end
  Accrue(active)
  active.units, active.reports = active.units + value, active.reports + 1
  return true
end

function ns.GatheringSessionPhase(phase)
  if not active then return false, "Start a measured session first." end
  if not PHASES[phase] then return false, "Use travel, gathering, bags, contested or other." end
  Accrue(active)
  active.phase = phase
  return true
end

function ns.GatheringSessionPrice(source)
  if not active then return false, "Start a measured session first." end
  if source == "clear" then active.price = nil; return true end
  if source ~= "ledger" and source ~= "tsm" and source ~= "auctionator" then
    return false, "Choose ledger, tsm, auctionator or clear for the price snapshot."
  end
  -- Read the existing market contract. Do not fetch, combine providers or invent missing prices.
  for _, row in ipairs(ns.GatheringMarketRows(source, nil, ns.GatherItemProfession(active.item))) do
    if row.item == active.item and Number(row.price, 1000000000000) and row.price > 0 then
      active.price = {unit = row.price, source = source, basis = row.basis, updated = row.updated,
        market = row.market, snapshot = row.snapshot, capturedAt = GetTime()}
      return true
    end
  end
  active.price = nil
  return false, "No usable price from that source; estimated gold/hour is unavailable."
end

function ns.GatheringSessionStop(reason)
  if not active then return end
  Accrue(active)
  active.reason = reason or "Stopped by player"
  last, active = active, nil
end

function ns.GatheringSessionSummary()
  local s = active or last
  if not s then return end
  if active then Accrue(active) end
  local out = {item = s.item, map = s.map, active = active ~= nil, phase = s.phase,
    seconds = s.seconds, units = s.units, reports = s.reports, reason = s.reason, phases = {}}
  for phase, seconds in pairs(s.phases) do out.phases[phase] = seconds end
  out.sample = s.units == 0 and "No units reported" or (s.seconds < 600 and "Short sample: under 10 min" or "Single session; not a forecast")
  if s.seconds > 0 then out.observedUnitsPerHour = s.units * 3600 / s.seconds end
  -- Realized sale proceeds are not tracked. Never label modeled item value as observed gold.
  if s.price then
    out.price = {}
    for key, value in pairs(s.price) do out.price[key] = value end
    out.priceAge = math.max(0, GetTime() - s.price.capturedAt)
    if out.observedUnitsPerHour then out.estimatedGrossPerHour = out.observedUnitsPerHour * s.price.unit end
  end
  return out
end

function ns.GatheringSessionReport()
  local s = ns.GatheringSessionSummary()
  if not s then return ns.Print("No measured gathering session yet.") end
  local price = s.price and string.format("%s / %s; %s; market %s; source updated %s; captured %.0fs ago",
    s.price.source, s.price.basis or "unknown basis", s.price.snapshot and "provider snapshot" or "provider evidence",
    tostring(s.price.market or "unknown"), tostring(s.price.updated or "unknown"), s.priceAge) or "no price selected"
  ns.Print(string.format("Gathering session (%s): %d manually reported units in %.0fs, %d reports. Observed units/hr: %s. Observed gold/hr: unavailable (no sale evidence). Estimated gross gold/hr: %s (%s). %s. Travel %.0fs; gathering %.0fs; bags full %.0fs; contested %.0fs; other %.0fs. All elapsed time included; phases are manually selected. Estimates assume all units sell, before fees; no guaranteed rate.",
    s.active and "active" or "ended", s.units, s.seconds, s.reports,
    s.observedUnitsPerHour and string.format("%.1f", s.observedUnitsPerHour) or "unavailable",
    s.estimatedGrossPerHour and ns.MoneyText(s.estimatedGrossPerHour, true) or "unavailable", price, s.sample,
    s.phases.travel, s.phases.gathering, s.phases.bags, s.phases.contested, s.phases.other))
end
