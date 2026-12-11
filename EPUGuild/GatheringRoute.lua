local _, ns = ...
-- Routable gathering professions: bundled spot table, GatherMate2 database, wording.
local TYPES = {
  [182] = {catalog = "HERB_SPOTS", gatherMate = "Herb Gathering", name = "Herb route", matchNames = true},
  [186] = {catalog = "ORE_SPOTS", gatherMate = "Mining", name = "Ore route"},
}
-- GatherMate2 Mining node IDs. Match deposit types rather than localized item names.
local MINING_NODES = {
  [2770] = {[201] = true}, -- Copper
  [2771] = {[202] = true}, -- Tin
  [2775] = {[204] = true, [209] = true}, -- Silver
  [2772] = {[203] = true}, -- Iron
  [2776] = {[205] = true, [210] = true}, -- Gold
  [3858] = {[206] = true, [207] = true}, -- Mithril
  [7911] = {[208] = true, [211] = true}, -- Truesilver
  [11370] = {[217] = true}, -- Dark Iron
  [10620] = {[212] = true, [213] = true, [214] = true, [215] = true}, -- Thorium
}
local STONE_ORE = {[2835] = 2770, [2836] = 2771, [2838] = 2772, [7912] = 3858, [12365] = 10620}
local ARRIVAL = 12
local AVOID_RADIUS, STUCK_SECONDS = 100, 30
local route, hud
local routeRevision = 0

function ns.GatheringRouteProfession(id)
  return TYPES[id] ~= nil
end

---------------------------------------------------------------------------
-- Guild-shared spots: each member's recorded spots, synced like other guild
-- records so one person's recording helps everyone. A member can only publish
-- their own; turning sharing off publishes an empty record.
---------------------------------------------------------------------------
ns.CASUAL_FIELDS[#ns.CASUAL_FIELDS + 1] = "gatherSpots"
local SHARE_MAX, SHARE_MAPS, SHARE_MEMBERS = 400, 100, 1000

local function SpotStore()
  local g = ns.CasualStore and ns.CasualStore()
  return g and g.gatherSpots
end

local function Sharing()
  return not (ns.cdb and ns.cdb.shareSpots == false)
end

-- {[map] = {[item] = {x, y, x, y, ...}}}, at most SHARE_MAX points.
local function Packed(catalog)
  local out, total, maps = {}, 0, {}
  for map in pairs(catalog or {}) do maps[#maps + 1] = map end
  table.sort(maps)
  for _, map in ipairs(maps) do
    local items = {}
    for item in pairs(catalog[map]) do items[#items + 1] = item end
    table.sort(items)
    for _, item in ipairs(items) do
      for _, point in ipairs(catalog[map][item]) do
        if total >= SHARE_MAX then return out end
        out[map] = out[map] or {}
        out[map][item] = out[map][item] or {}
        local list = out[map][item]
        list[#list + 1] = math.floor(point[1] * 10000 + .5) / 10000
        list[#list + 1] = math.floor(point[2] * 10000 + .5) / 10000
        total = total + 1
      end
    end
  end
  return out
end

-- Returns a clean copy, or nil if anything is out of shape.
local function CleanSpots(s)
  if type(s) ~= "table" then return end
  local out, total, maps = {}, 0, 0
  for map, items in pairs(s) do
    maps = maps + 1
    if maps > SHARE_MAPS or not ns.PositiveInt(map, 100000) or type(items) ~= "table" then return end
    out[map] = {}
    for item, list in pairs(items) do
      if not ns.PositiveInt(item, 10000000) or type(list) ~= "table" or #list % 2 ~= 0 then return end
      local copy = {}
      for i = 1, #list do
        local v = list[i]
        if type(v) ~= "number" or v ~= v or v < 0 or v > 1 then return end
        copy[i] = v
      end
      total = total + #list / 2
      if total > SHARE_MAX then return end
      out[map][item] = copy
    end
  end
  return out
end

function ns.MergeGatherSpots(sender, b, trusted)
  if type(b) ~= "table" or type(b.gatherSpots) ~= "table" then return false end
  local store = SpotStore()
  if not store then return false end
  local size, changed = 0, false
  for _ in pairs(store) do size = size + 1 end
  for who, r in pairs(b.gatherSpots) do
    if type(who) == "string" and #who <= 80 and type(r) == "table" and r.who == who
      and (trusted or who == ns.Short(sender)) and ns.StampOK(r.t) and r.t <= ns.Now() + 300 then
      local spots = CleanSpots(r.s)
      local cur = store[who]
      if spots and (cur or size < SHARE_MEMBERS) and ns.Newer(r, cur, "t") then
        store[who] = {who = who, t = r.t, s = spots}
        if not cur then size = size + 1 end
        changed = true
      end
    end
  end
  if changed then ns.Changed() end
  return changed
end

function ns.PublishGatherSpots()
  local store = SpotStore()
  if not store or not ns.me then return end
  local spots = Sharing() and Packed(ns.cdb and ns.cdb.herbSpots) or {}
  local cur = store[ns.me]
  if not cur and next(spots) == nil then return end   -- nothing recorded, nothing to say
  if cur and ns.Fingerprint(cur.s) == ns.Fingerprint(spots) then return end
  local r = {who = ns.me, t = ns.NextVersion(cur and cur.t), s = spots}
  store[ns.me] = r
  ns.Send("D", {gatherSpots = {[ns.me] = r}})
end

function ns.SetSpotSharing(on)
  if not ns.cdb then return end
  ns.cdb.shareSpots = on and true or false
  ns.PublishGatherSpots()
  ns.Print(on and "Your recorded gathering spots are shared with the guild."
    or "Your recorded gathering spots are no longer shared. Guildmates' copies are cleared at their next sync.")
end

ns.On("PLAYER_LOGIN", function()
  C_Timer.After(30, function() if ns.PublishGatherSpots then ns.PublishGatherSpots() end end)
end)

local function Coordinate(value)
  return not (issecretvalue and issecretvalue(value)) and type(value) == "number" and value >= 0 and value <= 1
end

local function Position()
  local hbd = LibStub and LibStub("HereBeDragons-2.0", true)
  if not hbd then return end
  -- Position reads can fail in instances and other restricted places: treat that as "unknown".
  local ok, x, y, map = pcall(hbd.GetPlayerZonePosition, hbd)
  if not ok or not (Coordinate(x) and Coordinate(y) and ns.PositiveInt(map)) then return end
  local sized, width, height = pcall(hbd.GetZoneSize, hbd, map)
  if not sized or (issecretvalue and (issecretvalue(width) or issecretvalue(height)))
    or type(width) ~= "number" or type(height) ~= "number"
    or not (width > 0 and width < math.huge and height > 0 and height < math.huge) then return end
  return x, y, map, width, height
end

local function Points(map, item, profession)
  local points, seen = {}, {}
  profession = profession or (item and ns.GatherItemProfession(item)) or 182
  local kind = TYPES[profession]
  if not kind then return points end
  local function Add(x, y, source)
    if not Coordinate(x) or not Coordinate(y) then return end
    local key = math.floor(x * 2000 + .5) * 2001 + math.floor(y * 2000 + .5)
    local point = seen[key]
    if not point then
      point = {x = x, y = y, mapID = map, sources = {}}
      seen[key] = point
      points[#points + 1] = point
    end
    point.sources[source] = true
  end
  local function AddCatalog(catalog, source)
    for id, spots in pairs((catalog and catalog[map]) or {}) do
      if (item and id == item) or (not item and ns.GatherItemProfession(id) == profession) then
        for _, point in ipairs(spots) do Add(point[1], point[2], source) end
      end
    end
  end
  AddCatalog(ns[kind.catalog], "bundled")
  AddCatalog(ns.cdb and ns.cdb.herbSpots, "personal")   -- the member's own recorded spots, herbs and ores alike
  for who, r in pairs(SpotStore() or {}) do
    local shared = who ~= ns.me and ns.InGuild(who) and type(r.s) == "table" and r.s[map]
    for id, list in pairs(shared or {}) do
      if (item and id == item) or (not item and ns.GatherItemProfession(id) == profession) then
        for i = 1, #list - 1, 2 do Add(list[i], list[i + 1], "guild") end
      end
    end
  end
  -- GatherMate2 is optional and its API is not ours: a failure there must never break a route.
  local nodes = profession == 186 and MINING_NODES[STONE_ORE[item] or item]
  if ns.OptionalAddonAvailable("gathermate.nodes") and ns.OptionalAddonAvailable("gathermate.decode")
      and (not item or kind.matchNames or nodes) then
    local external = {}
    local ran = pcall(function()
      local name = item and kind.matchNames and ns.ItemName(item, true)
      local ok, iterator, state, initial = ns.CallOptionalAddon("gathermate.nodes", map, kind.gatherMate, true)
      if not ok then return end
      for key, node in iterator, state, initial do
        local matches = not item or (nodes and nodes[node])
        if not matches and name then
          local named, nodeName = ns.CallOptionalAddon("gathermate.name", kind.gatherMate, node)
          matches = named and nodeName == name
        end
        if matches then
          local decoded, x, y = ns.CallOptionalAddon("gathermate.decode", key)
          if decoded then external[#external + 1] = {x = x, y = y} end
        end
      end
    end)
    if not ran then
      -- Commit neither points nor source tags from a failed deferred iterator.
      ns.OptionalAddonDeferredFailure("gathermate.nodes")
    else
      for _, point in ipairs(external) do Add(point.x, point.y, "gathermate") end
    end
  end
  return points
end

local function Version(addon)
  local ok, value = pcall(function()
    local getter = C_AddOns and C_AddOns.GetAddOnMetadata or GetAddOnMetadata
    if type(getter) == "function" then return getter(addon, "Version") end
  end)
  if not ok or (issecretvalue and issecretvalue(value)) or type(value) ~= "string"
    or #value > 80 or not value:match("^[%w%.%-%_]+$") then return "unknown" end
  return value
end

local function SourceEvidence(points, map)
  local counts = {bundled = 0, personal = 0, guild = 0, gathermate = 0, imported = 0}
  for _, point in ipairs(points) do
    for source in pairs(point.sources) do counts[source] = counts[source] + 1 end
  end
  local clientInterface
  if type(GetBuildInfo) == "function" then
    local ok, _, _, _, interface = pcall(GetBuildInfo)
    if ok and not (issecretvalue and issecretvalue(interface)) and ns.PositiveInt(interface) then clientInterface = interface end
  end
  return {mapID = map, mapNamespace = "UiMapID", mapRevision = "unknown", dataRevision = "unknown",
    clientInterface = clientInterface, counts = counts, uniquePoints = #points,
    gatherMateVersion = counts.gathermate > 0 and Version("GatherMate2") or "not used",
    historical = true, routesExchange = "not verified"}
end

function ns.GatheringRoutePreview(item, profession)
  local _, _, map = Position()
  local info = map and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
  local points = map and Points(map, item, profession) or {}
  return points, info and info.name or "this area", map, SourceEvidence(points, map)
end

function ns.GatheringRouteSourceReport()
  if not route then return ns.Print("Start a route first to inspect its source snapshot.") end
  local s = route.sourceEvidence
  if s.privateRouteID then
    return ns.Print("Private imported route " .. s.privateRouteID .. ": " .. s.uniquePoints .. " historical points; sender provenance, capture age and map/data revisions unknown. Not a Routes adapter; no live-node or safe-path claim.")
  end
  ns.Print(string.format("Route sources: %d unique recorded locations; bundled %d, personal %d, guild %d, GatherMate2 %d (addon %s). Counts overlap at shared coordinates. UiMapID %d; client interface %s; map revision unknown; data revision unknown. Historical locations, not live nodes. Routes exchange not verified.",
    s.uniquePoints, s.counts.bundled, s.counts.personal, s.counts.guild, s.counts.gathermate,
    s.gatherMateVersion, s.mapID, tostring(s.clientInterface or "unknown")))
end

function ns.RecordGatheringSpot(item)
  local x, y, map = Position()
  if not map then return ns.Print("Record gathering spots while outdoors in a zone with map coordinates.") end
  local catalog = ns.cdb.herbSpots or {}
  ns.cdb.herbSpots = catalog
  catalog[map] = catalog[map] or {}
  local spots = catalog[map][item] or {}
  catalog[map][item] = spots
  for _, point in ipairs(spots) do
    if math.abs(point[1] - x) < .002 and math.abs(point[2] - y) < .002 then
      return ns.Print("You already recorded this spot.")
    end
  end
  if #spots >= 1000 then return ns.Print("This material already has 1,000 recorded spots in this zone.") end
  spots[#spots + 1] = {x, y}
  ns.Print("Recorded " .. ns.ItemName(item, true) .. " at your current location."
    .. (Sharing() and " Guildmates will see it too." or ""))
  ns.Debounce("gatherSpots", 5, ns.PublishGatherSpots)
end

local function Offset(current, point, x, y)
  return (point.x - x) * current.width, (point.y - y) * current.height
end

local function Stop(message)
  routeRevision = routeRevision + 1
  ns.GatheringSessionStop(message)
  route = nil
  if hud then hud:Hide() end
  if message then ns.Print(message) end
end

local function Avoided(current, point)
  for _, region in ipairs(current.avoids) do
    local dx, dy = Offset(current, point, region.x, region.y)
    if dx * dx + dy * dy <= AVOID_RADIUS * AVOID_RADIUS then return true end
  end
  return false
end

local function Next(current, x, y)
  routeRevision = routeRevision + 1
  local nearest, distance
  for _, point in ipairs(current.points) do
    if not point.visited and not point.skipped and not Avoided(current, point) then
      local dx, dy = Offset(current, point, x, y)
      local candidate = dx * dx + dy * dy
      if not nearest or candidate < distance then nearest, distance = point, candidate end
    end
  end
  current.target = nearest
  current.bestDistance, current.progressAt = nil, nil
  if not nearest then
    local pending = false
    for _, point in ipairs(current.points) do
      if not point.visited and not point.skipped then pending = true end
    end
    if not pending then Stop("Route pass ended; arrival does not confirm a live node or harvest.") end
  end
end

local function Advance(current, x, y)
  current.target.visited = true
  current.visited = current.visited + 1
  Next(current, x, y)
end

local function Update()
  local current = route
  if not current then return end
  local session = ns.GatheringSessionSummary()
  local measuring = session and session.active
  hud.sessionToggle:SetText(measuring and "End session" or "Track session")
  hud.sessionPhase:SetText("Phase: " .. (measuring and session.phase or "travel"))
  hud.sessionText:SetText(measuring and string.format("Reported: %d units / %.0fs (all time)", session.units, session.seconds)
    or "Optional session: manually report new units; Enter to add.")
  local x, y, map = Position()
  if map and map ~= current.map then return Stop("Route ended when you left the zone.") end
  if not current.target then
    hud.arrow:Hide()
    hud.title:SetText("Remaining spots are avoided")
    hud.progress:SetText("Clear avoids to continue, or Stop")
    hud.advice:SetText("Avoid regions apply only to this route pass.")
    return
  end
  local facing = GetPlayerFacing and GetPlayerFacing()
  if not x or (issecretvalue and issecretvalue(facing)) or type(facing) ~= "number" then
    hud.arrow:Hide()
    current.bestDistance, current.progressAt = nil, nil
    hud.title:SetText("Waiting for player position")
    hud.advice:SetText("Position or facing unavailable; progress cannot be assessed.")
    return
  end
  local dx, dy = Offset(current, current.target, x, y)
  local distance = math.sqrt(dx * dx + dy * dy)
  if distance <= ARRIVAL then
    Advance(current, x, y)
    if not route or not current.target then return end
    dx, dy = Offset(current, current.target, x, y)
    distance = math.sqrt(dx * dx + dy * dy)
  end
  local now = GetTime()
  if not current.bestDistance or distance <= current.bestDistance - 5 then
    current.bestDistance, current.progressAt = distance, now
  end
  hud.advice:SetText(now - current.progressAt >= STUCK_SECONDS
    and "No closer for 30s. Check terrain; Skip, Avoid or Rejoin."
    or "Recorded locations only; terrain and live nodes unknown.")
  local atan2 = math.atan2 or math.atan
  local angle = atan2(-dx, -dy) - facing
  local sin, cos = math.sin(angle), math.cos(angle)
  for _, stroke in ipairs(hud.strokes) do
    stroke.line:SetStartPoint("CENTER", hud.arrow, -12 * sin, 12 * cos)
    stroke.line:SetEndPoint("CENTER", hud.arrow,
      stroke.x * cos - stroke.y * sin, stroke.x * sin + stroke.y * cos)
  end
  hud.arrow:Show()
  hud.title:SetText(string.format("%s · %d yd", current.name, math.floor(distance + .5)))
  hud.progress:SetText(string.format("Recorded spot %d of %d", current.visited + current.skipped + 1, #current.points))
end

local function MakeHUD()
  hud = CreateFrame("Frame", "EPUGuildRouteArrow", UIParent, "BackdropTemplate")
  hud:SetSize(430, 173)
  hud:SetClampedToScreen(true)
  hud:SetMovable(true)
  hud:EnableMouse(true)
  hud:RegisterForDrag("LeftButton")
  hud:SetBackdrop({bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1})
  hud:SetBackdropColor(.05, .06, .08, .92)
  hud:SetBackdropBorderColor(.24, .29, .36, 1)
  hud:SetScript("OnDragStart", function(self) self:StartMoving() end)
  hud:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    self:SetUserPlaced(false)
    local x, y = self:GetCenter()
    if x and y then ns.cdb.herbArrow = {x / UIParent:GetWidth(), y / UIParent:GetHeight()} end
  end)
  local saved = ns.cdb.herbArrow
  if saved then
    hud:SetPoint("CENTER", UIParent, "BOTTOMLEFT", saved[1] * UIParent:GetWidth(), saved[2] * UIParent:GetHeight())
  else
    hud:SetPoint("TOP", UIParent, "TOP", 0, -120)
  end
  hud.arrow = CreateFrame("Frame", nil, hud)
  hud.arrow:SetSize(34, 34)
  hud.arrow:SetPoint("TOPLEFT", 8, -7)
  hud.strokes = {}
  for _, endpoint in ipairs({{0, -11}, {-8, 4}, {8, 4}}) do
    local line = hud.arrow:CreateLine(nil, "ARTWORK")
    line:SetColorTexture(1, .78, .24, 1)
    line:SetThickness(4)
    hud.strokes[#hud.strokes + 1] = {line = line, x = endpoint[1], y = endpoint[2]}
  end
  hud.title = ns.InterfaceFont(hud,14,{.95,.76,.31})
  hud.title:SetPoint("TOPLEFT", 49, -9)
  hud.title:SetWidth(370)
  hud.title:SetJustifyH("LEFT")
  hud.progress = ns.InterfaceFont(hud,12,{.64,.69,.76})
  hud.progress:SetPoint("TOPLEFT", 49, -29)
  hud.advice = ns.InterfaceFont(hud,12,{.8,.8,.8})
  hud.advice:SetPoint("TOPLEFT", 8, -48)
  hud.advice:SetWidth(414)
  hud.advice:SetJustifyH("LEFT")
  local function Button(label, width, offset, command)
    local button = ns.InterfaceButton(hud,label,width,23)
    button:SetPoint("TOPLEFT", offset, -81)
    button:SetScript("OnClick", function() ns.GatheringRouteCommand(command) end)
    hud[command] = button
  end
  Button("Skip", 49, 8, "skip")
  Button("Avoid 100 yd", 102, 61, "avoid")
  Button("Rejoin", 62, 167, "rejoin")
  Button("Clear avoids", 104, 233, "clearavoids")
  Button("Stop", 51, 341, "stop")
  hud.sessionText = ns.InterfaceFont(hud,12,{.8,.8,.8})
  hud.sessionText:SetPoint("TOPLEFT", 8, -112)
  hud.sessionText:SetWidth(414)
  hud.sessionText:SetJustifyH("LEFT")
  local function SessionButton(key, label, width, x, callback)
    local button = ns.InterfaceButton(hud,label,width,23)
    button:SetPoint("BOTTOMLEFT", x, 8)
    button:SetScript("OnClick", callback)
    hud[key] = button
  end
  SessionButton("sessionToggle", "Track session", 107, 8, function()
    local s = ns.GatheringSessionSummary()
    ns.GatheringRouteCommand(s and s.active and "session stop" or "session start")
  end)
  SessionButton("sessionPhase", "Phase: travel", 125, 119, function()
    local s = ns.GatheringSessionSummary()
    local nextPhase = {travel = "gathering", gathering = "bags", bags = "contested", contested = "other", other = "travel"}
    ns.GatheringRouteCommand("session phase " .. (s and nextPhase[s.phase] or "travel"))
  end)
  SessionButton("sessionReport", "Report", 60, 248, ns.GatheringSessionReport)
  hud.sessionUnits = ns.InterfaceInput(hud,102,"",true)
  hud.sessionUnits:SetSize(102, 23)
  hud.sessionUnits:SetPoint("BOTTOMLEFT", 312, 8)
  hud.sessionUnits:SetAutoFocus(false)
  hud.sessionUnits:SetNumeric(true)
  hud.sessionUnits:SetMaxLetters(6)
  hud.sessionUnits:SetScript("OnEnterPressed", function(self)
    local ok, message = ns.GatheringSessionUnits(tonumber(self:GetText()))
    if ok then self:SetText(""); self:ClearFocus() else ns.Print(message) end
    Update()
  end)
  local elapsed = 0
  hud:SetScript("OnUpdate", function(_, delta)
    elapsed = elapsed + delta
    if elapsed < .12 then return end
    elapsed = 0
    Update()
  end)
end

local function StartPoints(item,map,width,height,points,x,y,avoids,sourceEvidence,name)
  if not hud then MakeHUD() end
  ns.GatheringSessionStop("New route started")
  route = {item=item,map=map,width=width,height=height,points=points,visited=0,skipped=0,avoids=avoids,
    sourceEvidence=sourceEvidence,name=name}
  Next(route,x,y)
  hud:Show()
  ns.GatheringRouteSourceReport()
  Update()
  return true
end
function ns.GatheringRouteStartContext()
  return routeRevision, route and #route.avoids or 0
end
function ns.StartImportedGatheringRoute(text,expectedRevision)
  if expectedRevision~=routeRevision then return nil,"Active route changed; review again." end
  local review,reason=ns.ReviewSavedEpuRouteText(text)
  if not review then return nil,reason end
  local eligible,detail=ns.ImportedRouteGatheringEligibility(review.item)
  if not eligible then return nil,detail end
  local x,y,map,width,height=Position()
  if not map or map~=review.mapID or width~=width or height~=height or width==math.huge or height==math.huge then
    return nil,"Current route position or zone dimensions unavailable; review again."
  end
  if route and #route.avoids>0 and route.map~=map then return nil,"Existing avoids belong to another map; stop that route explicitly first." end
  local avoids={}
  for _,region in ipairs(route and route.avoids or {}) do avoids[#avoids+1]={x=region.x,y=region.y} end
  local points={}
  for _,point in ipairs(review.points) do points[#points+1]={x=point.x,y=point.y,mapID=map,sources={imported=true}} end
  local evidence=SourceEvidence(points,map); evidence.privateRouteID=review.privateID
  return StartPoints(review.item,map,width,height,points,x,y,avoids,evidence,"Imported "..ns.ItemName(review.item,true))
end

function ns.GatheringRouteCommand(action, item, profession)
  action = (action or ""):lower():match("^%s*(.-)%s*$")
  local sessionAction, value = action:match("^session%s+(%S+)%s*(.-)$")
  if sessionAction then
    local ok, message
    if sessionAction == "start" then
      ok, message = ns.GatheringSessionStart(route and route.item, route and route.map)
    elseif sessionAction == "stop" then ns.GatheringSessionStop(); ns.GatheringSessionReport(); ok = true
    elseif sessionAction == "units" then ok, message = ns.GatheringSessionUnits(tonumber(value))
    elseif sessionAction == "phase" then ok, message = ns.GatheringSessionPhase(value)
    elseif sessionAction == "price" then ok, message = ns.GatheringSessionPrice(value)
    elseif sessionAction == "report" then ns.GatheringSessionReport(); ok = true
    else message = "Use /epu route session start|stop|units N|phase travel|price ledger|report." end
    if not ok then ns.Print(message) end
    Update()
    return
  end
  if action == "sources" then return ns.GatheringRouteSourceReport() end
  if action == "stop" then return Stop(route and "Route stopped.") end
  if action == "ore" or action == "ores" or action == "mining" then action, profession = "start", 186 end
  if action == "herb" or action == "herbs" then action, profession = "start", 182 end
  if action == "next" then action = "skip" end
  if action == "skip" or action == "avoid" or action == "rejoin" or action == "clearavoids" then
    if not route then return ns.Print("Start a route first.") end
    local x, y, map = Position()
    if map ~= route.map then return ns.Print("Return to the route zone with known coordinates first.") end
    if action == "skip" then
      if not route.target then return ns.Print("All remaining spots are avoided; clear avoids or stop.") end
      route.target.skipped = true
      route.skipped = route.skipped + 1
    elseif action == "avoid" then
      if not route.target then return ns.Print("All remaining spots are already avoided.") end
      route.avoids[#route.avoids + 1] = {x = route.target.x, y = route.target.y}
      ns.Print("Avoiding recorded spots within 100 yd of the target for this pass. This does not plan a path around terrain.")
    elseif action == "clearavoids" then
      route.avoids = {}
    end
    Next(route, x, y)
    Update()
    if action == "rejoin" and route and route.target then
      ns.Print("Rejoined the nearest remaining recorded spot by straight-line distance; access and live nodes are unknown.")
    end
    return
  end
  if action ~= "" and action ~= "start" then
    return ns.Print("Use /epu route [ore|skip|avoid|rejoin|clearavoids|stop]. Next is an alias for skip.")
  end
  profession = profession or (item and ns.GatherItemProfession(item)) or 182
  local kind = TYPES[profession]
  if not kind then return ns.Print("Routes cover Herbalism and Mining.") end
  local x, y, map, width, height = Position()
  if not map then return ns.Print("Start a route outdoors in a zone with map coordinates.") end
  local points = Points(map, item, profession)
  if #points == 0 then
    return ns.Print("No recorded spots for this route in your current zone yet. When you find a node, open Market, choose Gather, select the material and press Record spot.")
  end
  return StartPoints(item,map,width,height,points,x,y,{},SourceEvidence(points,map),item and ns.ItemName(item,true) or kind.name)
end
