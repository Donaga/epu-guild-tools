local _, ns = ...
-- EPU-owned review format. Never calls Routes/GatherMate or modifies route state.
local MAX_BYTES, MAX_POINTS, SCALE = 4096, 200, 100000
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Int(v, maximum)
  return Public(v) and type(v) == "number" and v == v and v >= 0 and v <= maximum and v == math.floor(v)
end
local function Digits(v, maximum)
  if type(v) ~= "string" or #v > 10 or not v:match("^%d+$") then return end
  local n = tonumber(v)
  if Int(n, maximum) then return n end
end
local function Context()
  local ok, context = pcall(function()
    local project = WOW_PROJECT_ID
    local _, _, _, interface = GetBuildInfo()
    local hbd = LibStub and LibStub("HereBeDragons-2.0", true)
    if not hbd or not Int(project, 1000) or project == 0 or not Int(interface, 1000000) or interface == 0 then return end
    local x, y, map = hbd:GetPlayerZonePosition()
    if not Int(map, 100000) or map == 0 or not Public(x) or not Public(y)
      or type(x) ~= "number" or type(y) ~= "number" or not (x >= 0 and x <= 1 and y >= 0 and y <= 1) then return end
    local info = C_Map.GetMapInfo(map)
    if not Public(info) or type(info) ~= "table" or not Public(info.mapType) or info.mapType ~= 3 then return end
    return {project = project, interface = interface, map = map}
  end)
  return ok and context or nil
end
local function Item(item)
  if not Int(item, 10000000) or item == 0 then return false end
  local profession = ns.GatherItemProfession(item)
  return profession == 182 or profession == 186
end
local function Header(c, item, count)
  return table.concat({"EPUROUTE", "1", "UiMapID", c.project, c.interface, c.map,
    "unknown", "unknown", "unknown", "personal-recordings", item, count, "none"}, ":")
end
local function Parse(text)
  if not Public(text) or type(text) ~= "string" or #text > MAX_BYTES or #text == 0 then
    return nil, "Use an EPU route text of 1-4096 bytes."
  end
  text = text:gsub("\r\n", "\n")
  if text:find("[^%w%-%_:,\n]") then return nil, "Unsupported characters; paste only EPU route text." end
  -- One final newline is accepted; empty lines or extra records are not.
  text = text:gsub("\n$", "")
  local head, body = text:match("^([^\n]+)\n(.+)$")
  if not head then return nil, "A versioned header and coordinates are required." end
  local project, interface, map, item, count = head:match(
    "^EPUROUTE:1:UiMapID:(%d+):(%d+):(%d+):unknown:unknown:unknown:personal%-recordings:(%d+):(%d+):none$")
  project, interface, map = Digits(project,1000), Digits(interface,1000000), Digits(map,100000)
  item, count = Digits(item,10000000), Digits(count,MAX_POINTS)
  if not project or not interface or not map or not count or count < 1 or not Item(item) then
    return nil, "Unsupported version, map namespace/revision, source age, item, count or avoid data. EPU v1 accepts no avoids."
  end
  local context = Context()
  if not context or project ~= context.project or interface ~= context.interface or map ~= context.map then
    return nil, "Review requires the same project, client interface and current outdoor zone UiMapID. Map content revision remains unknown."
  end
  local points, seen = {}, {}
  for line in (body .. "\n"):gmatch("([^\n]*)\n") do
    local a, b = line:match("^(%d+),(%d+)$")
    a, b = Digits(a,SCALE), Digits(b,SCALE)
    if not a or not b or #points >= MAX_POINTS then return nil, "Invalid or excessive coordinates; nothing imported." end
    local key = a .. "," .. b
    if seen[key] then return nil, "Duplicate coordinates; nothing imported." end
    seen[key] = true
    points[#points+1] = {x = a / SCALE, y = b / SCALE}
  end
  if #points ~= count then return nil, "Point count does not match the header; nothing imported." end
  return {version=1, mapID=map, mapNamespace="UiMapID", project=project, clientInterface=interface,
    mapRevision="unknown", dataRevision="unknown", sourceAge="unknown", source="personal-recordings",
    sourceVerified=false, item=item, points=points, avoids="none", reviewOnly=true}
end
function ns.ReviewEpuRouteText(text)
  local ok, review, reason = pcall(Parse, text)
  if not ok then return nil, "Route review unavailable; no data or route state changed." end
  return review, reason
end
function ns.ExportPersonalEpuRoute(item)
  local ok, text, reason = pcall(function()
    if not Item(item) then return nil, "Enter a known Herbalism or Mining item ID." end
    local context = Context()
    if not context then return nil, "Export requires a known current outdoor zone and client context." end
    local byMap = ns.cdb and ns.cdb.herbSpots and ns.cdb.herbSpots[context.map]
    local list = byMap and byMap[item]
    if type(list) ~= "table" or #list == 0 or #list > MAX_POINTS then
      return nil, "Export requires 1-200 personal recordings for this item in this zone; no truncation is performed."
    end
    local lines = {Header(context,item,#list)}
    for _, point in ipairs(list) do
      if type(point) ~= "table" then return nil, "Invalid personal coordinate; nothing exported." end
      local x, y = point[1], point[2]
      if not Public(x) or not Public(y) or type(x) ~= "number" or type(y) ~= "number"
        or not (x >= 0 and x <= 1 and y >= 0 and y <= 1) then return nil, "Invalid personal coordinate; nothing exported." end
      lines[#lines+1] = string.format("%d,%d",math.floor(x*SCALE+.5),math.floor(y*SCALE+.5))
    end
    local encoded = table.concat(lines,"\n")
    local review, failure = Parse(encoded)
    if not review then return nil, failure end
    return encoded
  end)
  if not ok then return nil, "Route export unavailable; no data or route state changed." end
  return text, reason
end
function ns.EpuRouteReviewLines(review)
  local lines = {
    "EPU-only review. Not a Routes adapter. No route started, saved or applied.",
    "Declared source: personal recordings (sender claim, not authenticated). Source age: unknown; no observation dates are recorded.",
    string.format("Item %d; %d points; UiMapID %d; project %d; client interface %d.",review.item,#review.points,review.mapID,review.project,review.clientInterface),
    "Map revision unknown; data revision unknown. Matching client interface is not proof of matching map data.",
    "Historical coordinates only: live nodes, access, safe paths and optimal travel are unknown. Point order is recording order, not a travel plan.",
    "Avoid regions are not included or accepted. Existing skip/avoid state and measured sessions are unchanged.",
  }
  for index, point in ipairs(review.points) do
    lines[#lines+1] = string.format("%d: %.3f%%, %.3f%%",index,point.x*100,point.y*100)
  end
  return lines
end
