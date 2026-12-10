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
local function Parse(text, stored)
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
  local context = not stored and Context()
  if not stored and (not context or project ~= context.project or interface ~= context.interface or map ~= context.map) then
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

-- Private imported recordings stay separate from herbSpots, which can be guild-shared.
local MAX_ROUTES = 10
local pending = setmetatable({}, {__mode="k"})
local function Canonical(review)
  local lines={Header({project=review.project,interface=review.clientInterface,map=review.mapID},review.item,#review.points)}
  for _, point in ipairs(review.points) do
    lines[#lines+1]=string.format("%d,%d",math.floor(point.x*SCALE+.5),math.floor(point.y*SCALE+.5))
  end
  return table.concat(lines,"\n")
end
local function Identity(text)
  -- Stable checksum key, not authentication. Any collision is rejected by full-text comparison.
  local a,b=1,0
  for i=1,#text do a=(a+text:byte(i))%65521; b=(b+a)%65521 end
  return string.format("epur1-%u-%d",b*65536+a,#text)
end
local function Store()
  local store=ns.cdb.privateGatherRoutes
  if store==nil then return {version=1,routes={}},0 end
  if type(store)~="table" or store.version~=1 or type(store.routes)~="table" then error("unsupported-store") end
  for key in pairs(store) do if key~="version" and key~="routes" then error("unsupported-store") end end
  local count=0
  for id,record in pairs(store.routes) do
    count=count+1
    if count>MAX_ROUTES or type(id)~="string" or #id>40 or type(record)~="table" then error("invalid-store") end
    for key in pairs(record) do if key~="text" and key~="savedAt" then error("invalid-store") end end
    local review=Parse(record.text,true)
    if not review or Canonical(review)~=record.text or Identity(record.text)~=id or not Int(record.savedAt,1e12) then error("invalid-store") end
  end
  return store,count
end
function ns.PrepareEpuRouteImport(text)
  local review,reason=ns.ReviewEpuRouteText(text)
  if not review then return nil,nil,reason end
  local ok,store,count=pcall(Store)
  if not ok then return nil,nil,"Private route collection is invalid or unsupported; nothing will be replaced." end
  local canonical=Canonical(review)
  local id=Identity(canonical)
  local existing=store.routes[id]
  if existing and existing.text~=canonical then return nil,nil,"Route identity collision; nothing will be replaced." end
  if not existing and count>=MAX_ROUTES then return nil,nil,"Private collection is full (10 routes). Nothing will be replaced." end
  local token={}
  pending[token]={raw=text,text=canonical,id=id}
  review.importID=id
  review.importScope=existing and "Already saved: confirmation makes no changes. Replaces nothing." or
    "Confirmation adds ONE private imported route (up to 200 points). Replaces nothing; local and guild recordings are untouched."
  return review,token
end
function ns.ApplyEpuRouteImport(token,currentText)
  if not Public(token) or type(token)~="table" then return nil,"Review the exact text again before confirming." end
  local staged=pending[token]
  if token then pending[token]=nil end -- one-use confirmation, including failed attempts
  if not staged or not Public(currentText) or currentText~=staged.raw then return nil,"Review the exact text again before confirming." end
  local review,reason=ns.ReviewEpuRouteText(currentText) -- fresh map/project/interface and full payload validation
  if not review then return nil,reason end
  local canonical=Canonical(review)
  if canonical~=staged.text then return nil,"Review changed; nothing saved." end
  local ok,store,count=pcall(Store)
  if not ok then return nil,"Private route collection is invalid or unsupported; nothing saved." end
  local existing=store.routes[staged.id]
  if existing then
    if existing.text~=canonical then return nil,"Route identity collision; nothing replaced." end
    return staged.id,"Already saved. No records replaced; route and session unchanged."
  end
  if count>=MAX_ROUTES then return nil,"Private collection became full; nothing replaced. Review again." end
  local savedAt=ns.Now()
  if not Int(savedAt,1e12) then return nil,"Local save time unavailable; nothing saved." end
  local nextStore={version=1,routes={}}
  for id,record in pairs(store.routes) do nextStore.routes[id]=record end
  nextStore.routes[staged.id]={text=canonical,savedAt=savedAt}
  ns.cdb.privateGatherRoutes=nextStore -- single final assignment after all checks
  return staged.id,"Saved one private imported route. Capture age remains unknown; saved time is not observation time. Nothing started or shared."
end
function ns.PrivateEpuRouteIDs()
  local ok,store=pcall(Store)
  if not ok then return nil,"Private route collection is invalid or unsupported." end
  local ids={}
  for id in pairs(store.routes) do ids[#ids+1]=id end
  table.sort(ids)
  return ids
end
function ns.PrivateEpuRouteText(id)
  local ok,store=pcall(Store)
  if not ok then return nil,"Private route collection is invalid or unsupported." end
  local record=store.routes[id]
  return record and record.text or nil,"No saved private route selected."
end


local startPending=setmetatable({}, {__mode="k"})
function ns.ReviewSavedEpuRouteText(text)
  local review,reason=ns.ReviewEpuRouteText(text)
  if not review then return nil,reason end
  local ok,store=pcall(Store)
  if not ok then return nil,"Private collection is invalid; nothing started." end
  local canonical=Canonical(review)
  local id=Identity(canonical)
  if not store.routes[id] or store.routes[id].text~=canonical then return nil,"Save this route privately, then review again before starting." end
  review.privateID=id
  return review
end
function ns.PreparePrivateRouteStart(text)
  local review,reason=ns.ReviewSavedEpuRouteText(text)
  if not review then return nil,nil,reason end
  local eligible,detail=ns.ImportedRouteGatheringEligibility(review.item)
  if not eligible then return nil,nil,detail end
  local revision,avoids=ns.GatheringRouteStartContext()
  local now=GetTime()
  if not Public(now) or type(now)~="number" or not (now>=0 and now<math.huge) then return nil,nil,"Review time unavailable; nothing started." end
  local token={}
  startPending[token]={raw=text,revision=revision,at=now}
  review.startScope="Start replaces the current route pass and stops any measured session; it does not start session tracking. Retains "..avoids.." existing same-map avoid circles. Skips/visited counts begin a new pass."
  review.eligibility=detail
  return review,token
end
function ns.StartPrivateReviewedRoute(token,text)
  if not Public(token) or type(token)~="table" then return nil,"Review the saved route before starting." end
  local staged=startPending[token]; startPending[token]=nil
  if not staged or not Public(text) or staged.raw~=text then return nil,"Reviewed text changed; review again." end
  local now=GetTime()
  if not Public(now) or type(now)~="number" or not (now>=0 and now<math.huge) then return nil,"Review time unavailable; nothing started." end
  local elapsed=now-staged.at
  if elapsed<0 or elapsed>60 then return nil,"Start review expired after 60 seconds; review again." end
  return ns.StartImportedGatheringRoute(text,staged.revision)
end
