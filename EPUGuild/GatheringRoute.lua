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
local route, hud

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
  if not sized or type(width) ~= "number" or type(height) ~= "number" or width <= 0 or height <= 0 then return end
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
  local counts = {bundled = 0, personal = 0, guild = 0, gathermate = 0}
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
  route = nil
  if hud then hud:Hide() end
  if message then ns.Print(message) end
end

local function Next(current, x, y)
  local nearest, distance
  for _, point in ipairs(current.points) do
    if not point.visited then
      local dx, dy = Offset(current, point, x, y)
      local candidate = dx * dx + dy * dy
      if not nearest or candidate < distance then nearest, distance = point, candidate end
    end
  end
  current.target = nearest
  if not nearest then Stop("Route complete.") end
end

local function Advance(current, x, y)
  current.target.visited = true
  current.visited = current.visited + 1
  Next(current, x, y)
end

local function Update()
  local current = route
  if not current then return end
  local x, y, map = Position()
  if map and map ~= current.map then return Stop("Route ended when you left the zone.") end
  local facing = GetPlayerFacing and GetPlayerFacing()
  if not x or (issecretvalue and issecretvalue(facing)) or type(facing) ~= "number" then
    hud.arrow:Hide()
    hud.title:SetText("Waiting for player position")
    return
  end
  local dx, dy = Offset(current, current.target, x, y)
  local distance = math.sqrt(dx * dx + dy * dy)
  if distance <= ARRIVAL then
    Advance(current, x, y)
    if not route then return end
    dx, dy = Offset(current, current.target, x, y)
    distance = math.sqrt(dx * dx + dy * dy)
  end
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
  hud.progress:SetText(string.format("Recorded spot %d of %d", current.visited + 1, #current.points))
end

local function MakeHUD()
  hud = CreateFrame("Frame", "EPUGuildRouteArrow", UIParent, "BackdropTemplate")
  hud:SetSize(390, 53)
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
  hud.arrow:SetPoint("LEFT", 8, 0)
  hud.strokes = {}
  for _, endpoint in ipairs({{0, -11}, {-8, 4}, {8, 4}}) do
    local line = hud.arrow:CreateLine(nil, "ARTWORK")
    line:SetColorTexture(1, .78, .24, 1)
    line:SetThickness(4)
    hud.strokes[#hud.strokes + 1] = {line = line, x = endpoint[1], y = endpoint[2]}
  end
  hud.title = ns.InterfaceFont(hud,14,{.95,.76,.31})
  hud.title:SetPoint("TOPLEFT", 49, -9)
  hud.progress = ns.InterfaceFont(hud,12,{.64,.69,.76})
  hud.progress:SetPoint("TOPLEFT", 49, -29)
  local function Button(label, width, offset, command)
    local button = ns.InterfaceButton(hud,label,width,23)
    button:SetPoint("RIGHT", offset, 0)
    button:SetScript("OnClick", function() ns.GatheringRouteCommand(command) end)
  end
  Button("Next spot", 74, -61, "next")
  Button("Stop", 51, -7, "stop")
  local elapsed = 0
  hud:SetScript("OnUpdate", function(_, delta)
    elapsed = elapsed + delta
    if elapsed < .12 then return end
    elapsed = 0
    Update()
  end)
end

function ns.GatheringRouteCommand(action, item, profession)
  action = (action or ""):lower():match("^%s*(.-)%s*$")
  if action == "sources" then return ns.GatheringRouteSourceReport() end
  if action == "stop" then return Stop(route and "Route stopped.") end
  if action == "ore" or action == "ores" or action == "mining" then action, profession = "start", 186 end
  if action == "herb" or action == "herbs" then action, profession = "start", 182 end
  if action == "next" then
    if not route then return ns.Print("Start a route first.") end
    local x, y, map = Position()
    if map == route.map then
      Advance(route, x, y)
      Update()
    end
    return
  end
  if action ~= "" and action ~= "start" then
    return ns.Print("Use /epu route, /epu route ore, /epu route next, or /epu route stop.")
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
  if not hud then MakeHUD() end
  route = {map = map, width = width, height = height, points = points, visited = 0, sourceEvidence = SourceEvidence(points, map),
    name = item and ns.ItemName(item, true) or kind.name}
  Next(route, x, y)
  hud:Show()
  ns.GatheringRouteSourceReport()
  Update()
  return true
end
