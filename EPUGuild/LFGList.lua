-- EPU Guild Tools: the Group Finder's players, sortable by role and class,
-- with the zone each one is in (/epu lfglist).
--
-- WoW: Forever's Group Finder (the Looking For Group window, Find a group
-- tab) lists solo players and groups. For every listed player the game gives
-- addons their level, class, the roles they listed (or their role in the
-- group) and, most of the time, the zone they're in
-- (C_LFGList.GetSearchResultPlayerInfo). The game's own list doesn't show the
-- zone and can't be sorted, so this window does both:
--   * one line per listed player: name, level, class, role, zone, and what
--     they're listed for (solo, or the group they're in)
--   * sort by role, class, zone, level, name or listing order
--   * show only tanks, healers or DPS, one class, solo players or groups
--   * left-click a line to whisper, right-click a solo player to invite
-- When the game leaves a zone out, a guildmate's zone comes from the guild
-- roster instead (marked "roster"); anyone else shows "Unknown".
--
-- It reads the game's last Group Finder search: search in the Find a group
-- tab and this window follows along. Nothing here searches by itself.
-- Ways in: the Group Finder tile in the main window's Member tools, the
-- "EPU list" button on the Find a group tab, or /epu lfglist. It can also
-- open beside the Group Finder by itself (/epu lfglist auto on). The zone is
-- also added to solo players' lines in the game's own list (off with
-- /epu lfglist zones off).
local _, ns = ...

local BLIZZ = "Blizzard_GroupFinder_VanillaStyle"
local ROLE_ORDER = { "tank", "healer", "dps" }
local ROLE_LABEL = { tank = "Tank", healer = "Healer", dps = "DPS" }
local ROLE_RANK = { tank = 1, healer = 2, dps = 3 }
local ASSIGNED = { TANK = "tank", HEALER = "healer", DAMAGER = "dps" }
local CLASSES = { "WARRIOR", "PALADIN", "HUNTER", "ROGUE", "PRIEST", "SHAMAN", "MAGE", "WARLOCK", "DRUID" }
local CLASS_NAME = { WARRIOR = "Warrior", PALADIN = "Paladin", HUNTER = "Hunter", ROGUE = "Rogue", PRIEST = "Priest",
  SHAMAN = "Shaman", MAGE = "Mage", WARLOCK = "Warlock", DRUID = "Druid" }
local SORTS = {
  { "role", "Role" }, { "class", "Class" }, { "zone", "Zone" }, { "level", "Level" }, { "name", "Name" }, { "list", "Listed" },
}
local WHO = { { "all", "Everyone" }, { "solo", "Solo players" }, { "group", "In groups" } }
local MAX_ROWS = 300
local searchedAt

local function Opt()
  if not ns.db then return {} end
  ns.db.lfgList = ns.db.lfgList or {}
  return ns.db.lfgList
end

local function Readable(s)
  if ns.IsReadableString then return ns.IsReadableString(s) and s ~= "" end
  return type(s) == "string" and s ~= ""
end

local function Call(fn, ...)
  if type(fn) ~= "function" then return nil end
  local ok, a, b = pcall(fn, ...)
  if ok then return a, b end
end

-- The class order the game uses, limited to the classes WoW: Forever has.
function ns.LFGClassOrder()
  local out, seen = {}, {}
  for _, c in ipairs(type(CLASS_SORT_ORDER) == "table" and CLASS_SORT_ORDER or CLASSES) do
    if CLASS_NAME[c] and not seen[c] then out[#out + 1] = c; seen[c] = true end
  end
  for _, c in ipairs(CLASSES) do if not seen[c] then out[#out + 1] = c end end
  return out
end

function ns.LFGClassName(classFile, given)
  if Readable(given) then return given end
  local loc = LOCALIZED_CLASS_NAMES_MALE and LOCALIZED_CLASS_NAMES_MALE[classFile]
  return loc or CLASS_NAME[classFile] or classFile or "Unknown"
end

local function ActivityText(ids)
  if type(ids) ~= "table" or #ids == 0 then return "" end
  if #ids > 1 then return #ids .. " activities" end
  local info = C_LFGList and Call(C_LFGList.GetActivityInfoTable, ids[1])
  if type(info) ~= "table" then return "" end
  local n = info.fullName or info.shortName or info.name
  return Readable(n) and n or ""
end

local function Roles(p, solo)
  local roles, any = {}, false
  local function From(t)
    if type(t) ~= "table" then return end
    for _, r in ipairs(ROLE_ORDER) do if t[r] then roles[r] = true; any = true end end
  end
  local assigned = ASSIGNED[p.assignedRole or ""]
  if solo then
    From(p.lfgRoles)
    if not any and assigned then roles[assigned] = true; any = true end
  else
    if assigned then roles[assigned] = true; any = true else From(p.lfgRoles) end
  end
  local list = {}
  for _, r in ipairs(ROLE_ORDER) do if roles[r] then list[#list + 1] = r end end
  return roles, list
end

---------------------------------------------------------------------------
-- What the Group Finder shows (pure apart from the game calls)
---------------------------------------------------------------------------
-- Every player in the game's last Group Finder search, one row each:
--   { resultID, index, name, level, classFile, className, roles = {tank=true},
--     roleList, zone, zoneFrom ("lfg", "roster" or nil), solo, leader,
--     leaderName, groupSize, activity, comment, age, order, guildmate, self }
-- Second return: false when this client has no Group Finder for addons.
function ns.LFGPlayers()
  local api = C_LFGList
  if type(api) ~= "table" or type(api.GetSearchResultPlayerInfo) ~= "function" then return {}, false end
  local _, results = Call(api.GetFilteredSearchResults)
  if type(results) ~= "table" then _, results = Call(api.GetSearchResults) end
  local rows = {}
  for order, id in ipairs(type(results) == "table" and results or {}) do
    local info = Call(api.GetSearchResultInfo, id)
    if type(info) == "table" and not info.isDelisted then
      local size = tonumber(info.numMembers) or 1
      local solo = size <= 1
      local leaderName = Readable(info.leaderName) and ns.Short(info.leaderName) or nil
      local activity = ActivityText(info.activityIDs)
      local comment = Readable(info.comment) and info.comment or nil
      for i = 1, math.max(1, math.min(size, 40)) do
        local p = Call(api.GetSearchResultPlayerInfo, id, i)
        if type(p) == "table" then
          local name = Readable(p.name) and ns.Short(p.name) or (solo and leaderName) or nil
          if name then
            local roles, roleList = Roles(p, solo)
            local zone, zoneFrom = Readable(p.areaName) and p.areaName or nil, nil
            if zone then zoneFrom = "lfg" end
            local member = ns.roster and ns.roster[name]
            if not zone and member and member.online and Readable(member.zone) then zone, zoneFrom = member.zone, "roster" end
            local classFile = Readable(p.classFilename) and p.classFilename or (member and member.classFile) or nil
            rows[#rows + 1] = {
              resultID = id, index = i, name = name, level = tonumber(p.level) or (member and member.level) or 0,
              classFile = classFile, className = ns.LFGClassName(classFile, p.className),
              roles = roles, roleList = roleList, zone = zone, zoneFrom = zoneFrom,
              solo = solo, leader = p.isLeader == true or (solo and i == 1), leaderName = leaderName,
              groupSize = size, activity = activity, comment = comment, age = tonumber(info.age) or 0,
              order = order, guildmate = member ~= nil, self = info.hasSelf == true,
            }
          end
        end
      end
    end
  end
  return rows, true
end

-- Filter and sort rows for the window. Pure.
--   opts.roles  { tank = true, ... }: show players offering any of these (none: everyone)
--   opts.class  a class file ("MAGE"): that class only
--   opts.who    "all", "solo" or "group"
--   opts.query  lower-case text matched against name, zone, class and activity
--   opts.sort   "role", "class", "zone", "level", "name" or "list"; opts.desc reverses it
-- Returns the rows to show and counts { total, roles = {tank=n}, classes = {MAGE=n} }
-- for everything the other filters let through (so the class buttons show
-- how many of each class fit the role filter, and the reverse).
function ns.LFGFilterSort(rows, opts)
  opts = opts or {}
  local wantRole = {}
  local anyRole = false
  for _, r in ipairs(ROLE_ORDER) do if opts.roles and opts.roles[r] then wantRole[r] = true; anyRole = true end end
  local query = opts.query and opts.query ~= "" and opts.query:lower() or nil
  local classRank = {}
  for i, c in ipairs(ns.LFGClassOrder()) do classRank[c] = i end
  local counts = { total = 0, roles = { tank = 0, healer = 0, dps = 0 }, classes = {} }

  local function RoleOK(r)
    if not anyRole then return true end
    for role in pairs(wantRole) do if r.roles[role] then return true end end
    return false
  end
  local function Base(r)
    if opts.who == "solo" and not r.solo then return false end
    if opts.who == "group" and r.solo then return false end
    if query then
      local hay = (r.name .. "\n" .. (r.zone or "") .. "\n" .. (r.className or "") .. "\n" .. (r.activity or "")):lower()
      if not hay:find(query, 1, true) then return false end
    end
    return true
  end

  local out = {}
  for _, r in ipairs(rows or {}) do
    if Base(r) then
      if not opts.class or r.classFile == opts.class then
        for _, role in ipairs(r.roleList or {}) do counts.roles[role] = counts.roles[role] + 1 end
      end
      if RoleOK(r) then
        if r.classFile then counts.classes[r.classFile] = (counts.classes[r.classFile] or 0) + 1 end
        if not opts.class or r.classFile == opts.class then
          out[#out + 1] = r
          counts.total = counts.total + 1
        end
      end
    end
  end

  -- A player's role for sorting: the best one they listed that the role
  -- filter asks for (Tank, then Healer, then DPS); no role sorts last.
  local function RoleKey(r)
    for _, role in ipairs(r.roleList or {}) do
      if not anyRole or wantRole[role] then return ROLE_RANK[role] end
    end
    return 9
  end
  local function ClassKey(r) return classRank[r.classFile or ""] or 99 end
  local function Tie(a, b)
    if a.level ~= b.level then return a.level > b.level end
    if a.name ~= b.name then return a.name < b.name end
    return a.order < b.order
  end
  local sort, desc = opts.sort or "role", opts.desc == true
  local function Less(a, b)
    if sort == "role" then
      local x, y = RoleKey(a), RoleKey(b)
      if x ~= y then return x < y end
      x, y = ClassKey(a), ClassKey(b)
      if x ~= y then return x < y end
    elseif sort == "class" then
      local x, y = ClassKey(a), ClassKey(b)
      if x ~= y then return x < y end
      x, y = RoleKey(a), RoleKey(b)
      if x ~= y then return x < y end
    elseif sort == "zone" then
      local x, y = a.zone, b.zone
      if (x == nil) ~= (y == nil) then return x ~= nil end   -- unknown zones last
      if x and x ~= y then return x < y end
    elseif sort == "level" then
      if a.level ~= b.level then return a.level > b.level end
    elseif sort == "name" then
      if a.name ~= b.name then return a.name < b.name end
    elseif sort == "list" then
      if a.order ~= b.order then return a.order < b.order end
      return a.index < b.index
    end
    return Tie(a, b)
  end
  table.sort(out, function(a, b)
    if desc then return Less(b, a) end
    return Less(a, b)
  end)
  return out, counts
end

---------------------------------------------------------------------------
-- Window
---------------------------------------------------------------------------
local function ClassHex(cf)
  local c = cf and RAID_CLASS_COLORS and RAID_CLASS_COLORS[cf]
  if not c then return "|cffffffff" end
  if c.colorStr then return "|c" .. c.colorStr end
  return string.format("|cff%02x%02x%02x", math.floor((c.r or 1) * 255 + 0.5),
    math.floor((c.g or 1) * 255 + 0.5), math.floor((c.b or 1) * 255 + 0.5))
end

function ns.LFGRoleText(r)
  local t = {}
  for _, role in ipairs(r.roleList or {}) do t[#t + 1] = ROLE_LABEL[role] end
  return #t > 0 and table.concat(t, ", ") or "-"
end

local function ListedFor(r)
  local what = r.activity ~= "" and r.activity or nil
  if r.solo then return what or "Solo" end
  local g = "Group of " .. r.groupSize
  if not r.leader and r.leaderName then g = g .. " (" .. r.leaderName .. ")" end
  return what and (g .. ": " .. what) or g
end

local function CanInvite()
  if IsInGroup and IsInGroup() then
    return (UnitIsGroupLeader and UnitIsGroupLeader("player")) or (UnitIsGroupAssistant and UnitIsGroupAssistant("player"))
  end
  return true
end

local function Invite(name)
  local invite = (C_PartyInfo and C_PartyInfo.InviteUnit) or InviteUnit
  if invite then invite(name) end
end

-- Columns: key, heading, x, width
local COLS = {
  { "name", "Name", 0, 132 }, { "level", "Lvl", 136, 30 }, { "class", "Class", 170, 70 },
  { "role", "Role", 244, 92 }, { "zone", "Zone", 340, 128 }, { "list", "Listed for", 472, 152 },
}
local WIDTH = 624

local win

local function GroupFinderFrame() return LFGParentFrame end

-- Dock beside the game's Group Finder when it's open, otherwise stand alone.
local function Place()
  if not win then return end
  local gf = GroupFinderFrame()
  win:ClearAllPoints()
  if gf and gf:IsVisible() then
    win:SetPoint("TOPLEFT", gf, "TOPRIGHT", 8, 0)
    win.docked = true
  else
    if not win.moved then win:SetPoint("CENTER") end
    win.docked = false
  end
end

local function UpdateBlizzButton()
  local b = ns.lfgListBlizzButton
  if b then b:SetShown(not (win and win:IsShown())) end
end

local rowTooltip
local function PlayerTooltip()
  if not rowTooltip then
    rowTooltip = CreateFrame("GameTooltip", "EPUGuildLFGTooltip", UIParent, "GameTooltipTemplate")
    rowTooltip:SetFrameStrata("TOOLTIP")
    rowTooltip:SetClampedToScreen(true)
  end
  return rowTooltip
end
local function HidePlayerTooltip()
  if rowTooltip then rowTooltip:Hide() end
end

local function Row(owner)
  local b = CreateFrame("Button", nil, owner)
  b:SetHeight(20)
  b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
  b.hl = b:CreateTexture(nil, "BACKGROUND")
  b.hl:SetAllPoints()
  b.hl:SetColorTexture(1, 1, 1, 0.06)
  b.hl:Hide()
  b.cells = {}
  for i, col in ipairs(COLS) do
    local fs = ns.InterfaceFont(b, 11, ns.InterfaceColors.text)
    fs:SetPoint("LEFT", col[3], 0)
    fs:SetWidth(col[4])
    b.cells[i] = fs
  end
  b:SetScript("OnEnter", function(self)
    self.hl:Show()
    local r = self.row
    if not r then return end
    local tip = PlayerTooltip()
    tip:SetOwner(self, "ANCHOR_CURSOR")
    tip:SetText(ClassHex(r.classFile) .. r.name .. "|r", 1, 1, 1)
    tip:AddLine("Level " .. r.level .. " " .. (r.className or ""), 1, 1, 1)
    tip:AddLine((r.solo and "Listed as: " or "Role in the group: ") .. ns.LFGRoleText(r), 1, 1, 1)
    if r.zone then
      tip:AddLine("Zone: " .. r.zone .. (r.zoneFrom == "roster" and " (from the guild roster)" or ""), 1, 1, 1)
    else
      tip:AddLine("Zone: the game didn't say", 0.64, 0.69, 0.76)
    end
    tip:AddLine(ListedFor(r), 0.95, 0.76, 0.31, true)
    if r.comment then tip:AddLine(r.comment, 0.64, 0.69, 0.76, true) end
    if r.guildmate then tip:AddLine("Guildmate", 0.29, 0.87, 0.5) end
    tip:AddLine("Click to write a whisper in EPU. Right-click for player options.", 0.64, 0.69, 0.76)
    tip:Show()
  end)
  b:SetScript("OnLeave", function(self) self.hl:Hide(); HidePlayerTooltip() end)
  b:SetScript("OnClick", function(self, button)
    local r = self.row
    if not r or r.self then return end
    HidePlayerTooltip()
    if button == "RightButton" then
      ns.PlayerMenu(nil, r.name)
    else
      ns.OpenPlayerWhisper(r.name)
    end
  end)
  return b
end

local function Refresh()
  if not win or not win:IsShown() then return end
  local o, pool = Opt(), win.pool
  pool:ReleaseAll()
  win.rowPool:ReleaseAll()
  local rows, supported = ns.LFGPlayers()
  win.allRows = rows
  local shown, counts = ns.LFGFilterSort(rows, {
    roles = o.roles, class = o.class, who = o.who, query = win.query, sort = o.sort or "role", desc = o.desc,
  })
  win.shown, win.counts = shown, counts

  -- Row 1: roles, who, search
  local x = 0
  win.roleButtons = {}
  for _, role in ipairs(ROLE_ORDER) do
    local on = o.roles and o.roles[role]
    local b = pool:Button(ROLE_LABEL[role] .. " " .. counts.roles[role], 82, 22, nil, "role")
    b:SetPoint("TOPLEFT", win.top, "TOPLEFT", x, 0)
    b:SetOn(on == true)
    b.tip = on and ("Showing players listed as " .. ROLE_LABEL[role] .. ". Click to stop.")
      or ("Show only players listed as " .. ROLE_LABEL[role] .. " (pick more than one to show any of them).")
    b:SetScript("OnClick", function()
      o.roles = o.roles or {}
      o.roles[role] = not o.roles[role] or nil
      Refresh()
    end)
    win.roleButtons[role] = b
    x = x + 86
  end
  local whoLabel = "Everyone"
  for _, w in ipairs(WHO) do if w[1] == (o.who or "all") then whoLabel = w[2] end end
  local who = pool:Button(whoLabel, 104, 22, nil, "who")
  who:SetPoint("TOPLEFT", win.top, "TOPLEFT", x + 6, 0)
  who.tip = "Click to switch between everyone, solo players and players already in groups."
  who:SetScript("OnClick", function()
    local nxt = { all = "solo", solo = "group", group = "all" }
    o.who = nxt[o.who or "all"]
    if o.who == "all" then o.who = nil end
    Refresh()
  end)
  win.whoButton = who

  -- Row 2: classes
  x = 0
  win.classButtons = {}
  local all = pool:Button("All", 40, 22, nil, "class")
  all:SetPoint("TOPLEFT", win.top, "TOPLEFT", 0, -28)
  all:SetOn(o.class == nil)
  all.tip = "Show every class."
  all:SetScript("OnClick", function() o.class = nil; Refresh() end)
  x = 44
  for _, cf in ipairs(ns.LFGClassOrder()) do
    local n = counts.classes[cf] or 0
    local b = pool:Button(tostring(n), 60, 22, nil, "class")
    b:SetPoint("TOPLEFT", win.top, "TOPLEFT", x, -28)
    local tex, coords = ns.ClassIcon(cf)
    if tex then
      b:SetIcon(tex)
      if coords and b.icon then b.icon:SetTexCoord(coords[1], coords[2], coords[3], coords[4]) end
    end
    b:SetOn(o.class == cf)
    b.fullLabel = ns.LFGClassName(cf)
    b.tip = n .. " listed. " .. (o.class == cf and "Click to show every class." or ("Click to show only " .. ns.LFGClassName(cf) .. "s."))
    b:SetScript("OnClick", function() o.class = (o.class ~= cf) and cf or nil; Refresh() end)
    win.classButtons[cf] = b
    x = x + 64
  end

  -- Column headings: click to sort, click again to reverse.
  for _, col in ipairs(COLS) do
    local h = pool:Button(col[2], col[4], 20, nil, "head")
    h:SetPoint("TOPLEFT", win.head, "TOPLEFT", col[3], 0)
    h:SetOn((o.sort or "role") == col[1])
    h.tip = (col[1] == "list" and "Sort in the order the Group Finder lists them." or ("Sort by " .. col[2]:lower() .. "."))
      .. ((o.sort or "role") == col[1] and " Click again to reverse the order." or "")
    h:SetScript("OnClick", function()
      if (o.sort or "role") == col[1] then o.desc = not o.desc or nil else o.sort, o.desc = col[1], nil end
      Refresh()
    end)
    win["head_" .. col[1]] = h
  end

  -- Rows
  local y = 0
  for i, r in ipairs(shown) do
    if i > MAX_ROWS then break end
    local b = win.rowPool:Get("row", Row)
    b:SetPoint("TOPLEFT", win.child, "TOPLEFT", 0, y)
    b:SetWidth(WIDTH)
    b.row = r
    local zone = r.zone and (r.zoneFrom == "roster" and (r.zone .. " |cffa3afc2(roster)|r") or r.zone) or "|cffa3afc2Unknown|r"
    local name = ClassHex(r.classFile) .. r.name .. "|r"
    if r.self then name = name .. " |cffa3afc2(you)|r" elseif r.guildmate then name = name .. " |cff4ade80*|r" end
    local vals = { name, tostring(r.level), r.className or "", ns.LFGRoleText(r), zone, ListedFor(r) }
    for c, fs in ipairs(b.cells) do fs:SetText(vals[c]) end
    y = y - 20
  end
  win.child:SetHeight(math.max(10, -y))

  local status
  if not supported then
    status = "This game version doesn't share the Group Finder's list with addons."
  elseif #rows == 0 then
    status = "Nobody to show yet. Search in the game's Group Finder (Find a group tab), and the players it finds show here."
  elseif #shown == 0 then
    status = "Nobody in the last search fits these filters."
  else
    local unknown = 0
    for _, r in ipairs(shown) do if not r.zone then unknown = unknown + 1 end end
    status = #shown .. (#shown == 1 and " player" or " players") .. " from the last Group Finder search"
      .. (#shown < #rows and (" (" .. #rows .. " in all)") or "") .. "."
      .. (unknown > 0 and (" The game didn't give the zone for " .. unknown .. ".") or "")
      .. (#shown > MAX_ROWS and (" Showing the first " .. MAX_ROWS .. ".") or "")
  end
  win.baseStatus=status
  if searchedAt then status = status .. " Search received " .. math.max(0, math.floor(GetTime()-searchedAt)) .. "s ago; search again in Group Finder for fresh results." end
  win.status:SetText(status)
  win.statusText = status
  win.auto:SetText(o.auto and "Opens with Group Finder: on" or "Opens with Group Finder: off")
end
ns.RefreshLFGList = Refresh

-- Open the game's Group Finder on its Find a group tab.
function ns.OpenGameGroupFinder()
  if not LFGParentFrame then
    local load = (C_AddOns and C_AddOns.LoadAddOn) or LoadAddOn
    if load then pcall(load, BLIZZ) end
  end
  if LFGVanilla_ShowFrame then pcall(LFGVanilla_ShowFrame, LFGPARENT_BROWSING_TAB_INDEX or 2) end
end

function ns.OpenLFGList()
  if not win then
    win = ns.InterfaceWindow("EPUGuildLFGList", UIParent, "Group Finder players", WIDTH + 24, 480)
    win:SetMovable(true)
    win:RegisterForDrag("LeftButton")
    win:SetScript("OnDragStart", function(self) if not self.docked then self:StartMoving() end end)
    win:SetScript("OnDragStop", function(self) self:StopMovingOrSizing(); self.moved = true end)
    win.top = CreateFrame("Frame", nil, win)
    win.top:SetPoint("TOPLEFT", 12, -42); win.top:SetSize(WIDTH, 52)
    win.search = ns.InterfaceInput(win, 150, "Search name, zone...")
    win.search:SetPoint("TOPRIGHT", -12, -42)
    win.search.onChange = function(self)
      win.query = self:GetText()
      ns.Debounce("lfgListSearch", 0.2, Refresh)
    end
    win.head = CreateFrame("Frame", nil, win)
    win.head:SetPoint("TOPLEFT", 12, -98); win.head:SetSize(WIDTH, 20)
    local scroll = CreateFrame("ScrollFrame", nil, win)
    scroll:SetPoint("TOPLEFT", 12, -122)
    scroll:SetPoint("BOTTOMRIGHT", -12, 92)
    scroll:EnableMouseWheel(true)
    local child = CreateFrame("Frame", nil, scroll)
    child:SetWidth(WIDTH); child:SetHeight(10)
    scroll:SetScrollChild(child)
    scroll:SetScript("OnMouseWheel", function(self, delta)
      local maxV = math.max(0, child:GetHeight() - self:GetHeight())
      self:SetVerticalScroll(math.min(maxV, math.max(0, self:GetVerticalScroll() - delta * 40)))
    end)
    win.child = child
    win.pool = ns.NewWidgetPool(win)
    win.rowPool = ns.NewWidgetPool(child)
    win.status = ns.InterfaceFont(win, 11, ns.InterfaceColors.muted)
    win.status:SetPoint("BOTTOMLEFT", 12, 34)
    local needed=ns.InterfaceButton(win,"Needed roles",110,22)
    needed:SetPoint("BOTTOMRIGHT",-12,32)
    needed.tip="Filter for the roles your current party still needs. You choose whom to invite."
    needed:SetScript("OnClick",function() ns.FindMissingPlayers() end)
    win.needed=needed
    win:SetScript("OnUpdate",function(self,elapsed)
      self.ageElapsed=(self.ageElapsed or 0)+elapsed
      if self.ageElapsed>=15 then
        self.ageElapsed=0
        if searchedAt and self.baseStatus then
          local text=self.baseStatus.." Search received "..math.max(0,math.floor(GetTime()-searchedAt)).."s ago; search again in Group Finder for fresh results."
          self.status:SetText(text); self.statusText=text
        end
      end
    end)
    win.status:SetWidth(WIDTH-122)
    win.status:SetWordWrap(true)
    local open = ns.InterfaceButton(win, "Open Group Finder", 140, 22)
    open:SetPoint("BOTTOMLEFT", 12, 8)
    open.tip = "Open the game's Group Finder on the Find a group tab. Search there; this list follows."
    open:SetScript("OnClick", function() ns.OpenGameGroupFinder(); Place() end)
    win.openButton = open
    local auto = ns.InterfaceButton(win, "", 200, 22)
    auto:SetPoint("LEFT", open, "RIGHT", 6, 0)
    auto.tip = "Open this list beside the game's Group Finder every time you open its Find a group tab."
    auto:SetScript("OnClick", function() ns.SetLFGListAuto(not Opt().auto) end)
    win.auto = auto
    local zones = ns.InterfaceButton(win, "", 220, 22)
    zones:SetPoint("LEFT", auto, "RIGHT", 6, 0)
    zones.tip = "Add the zone to solo players' lines in the game's own Group Finder list."
    zones:SetScript("OnClick", function() ns.SetLFGListZones(Opt().zones == false) end)
    win.zones = zones
    win:HookScript("OnShow", UpdateBlizzButton)
    win:HookScript("OnHide", function()
      HidePlayerTooltip()
      UpdateBlizzButton()
    end)
  end
  win.zones:SetText(Opt().zones == false and "Zones on the game's list: off" or "Zones on the game's list: on")
  win:Show()
  Place()
  Refresh()
  UpdateBlizzButton()
  return win
end

function ns.SetLFGListAuto(on)
  Opt().auto = on and true or nil
  ns.Print("Group Finder players list " .. (on and "opens beside the Group Finder's Find a group tab." or "no longer opens by itself."))
  if win and win:IsShown() then Refresh() end
end

function ns.SetLFGListZones(on)
  if on then Opt().zones = nil else Opt().zones = false end
  ns.Print("Zones on the game's Group Finder list: " .. (on and "on." or "off."))
  if win and win.zones then win.zones:SetText(on and "Zones on the game's list: on" or "Zones on the game's list: off") end
  -- The game's list picks this up the next time it draws (a new search or a scroll).
end

-- /epu lfglist [auto on|off | zones on|off]
function ns.LFGListCommand(args)
  local a, b = (args or ""):lower():match("^%s*(%S*)%s*(%S*)")
  if a == "auto" and (b == "on" or b == "off") then return ns.SetLFGListAuto(b == "on") end
  if a == "zones" and (b == "on" or b == "off") then return ns.SetLFGListZones(b == "on") end
  if a ~= "" then return ns.Print("Use /epu lfglist, /epu lfglist auto on|off or /epu lfglist zones on|off.") end
  if win and win:IsShown() then win:Hide() else ns.OpenLFGList() end
end

---------------------------------------------------------------------------
-- The game's Group Finder
---------------------------------------------------------------------------
-- The zone a search result's leader (or solo player) is in, if the game says.
function ns.LFGResultZone(resultID)
  if not (C_LFGList and C_LFGList.GetSearchResultPlayerInfo) then return nil end
  local info = Call(C_LFGList.GetSearchResultInfo, resultID)
  local n = type(info) == "table" and tonumber(info.numMembers) or 1
  for i = 1, math.max(1, math.min(n or 1, 40)) do
    local p = Call(C_LFGList.GetSearchResultPlayerInfo, resultID, i)
    if type(p) == "table" and (n <= 1 or p.isLeader) then
      if Readable(p.areaName) then return p.areaName end
      local name = Readable(p.name) and ns.Short(p.name)
      local m = name and ns.roster and ns.roster[name]
      if m and m.online and Readable(m.zone) then return m.zone end
      return nil
    end
  end
end

local hooked
local function AttachToGroupFinder()
  if hooked or not LFGBrowseFrame then return end
  hooked = true
  -- A button on the Find a group tab that opens this list beside it.
  local b = ns.InterfaceButton(LFGBrowseFrame, "EPU list", 84, 22)
  b:SetPoint("TOPLEFT", LFGParentFrame or LFGBrowseFrame, "TOPRIGHT", 4, -40)
  b.tip = "Every player in this search with their zone, sortable by role and class (EPU Guild Tools)."
  b:SetScript("OnClick", function() ns.OpenLFGList() end)
  ns.lfgListBlizzButton = b
  UpdateBlizzButton()
  LFGBrowseFrame:HookScript("OnShow", function()
    if Opt().auto then ns.OpenLFGList() elseif win and win:IsShown() then Place() end
  end)
  if LFGParentFrame then
    LFGParentFrame:HookScript("OnHide", function() if win and win:IsShown() and win.docked then Place() end end)
  end
  -- Add the zone to solo players' activity line in the game's list. Runs
  -- after the game draws a line and only changes that line's text.
  if type(LFGBrowseSearchEntry_Update) == "function" then
    hooksecurefunc("LFGBrowseSearchEntry_Update", function(entry)
      if Opt().zones == false or not entry or not entry.resultID or not entry.ActivityName then return end
      pcall(function()
        local info = C_LFGList.GetSearchResultInfo(entry.resultID)
        if not info or info.hasSelf or (tonumber(info.numMembers) or 1) > 1 then return end
        local zone = ns.LFGResultZone(entry.resultID)
        if not zone then return end
        local text = entry.ActivityName:GetText() or ""
        entry.ActivityName:SetText(text ~= "" and (text .. "  |cff8fb0d0" .. zone .. "|r") or ("|cff8fb0d0" .. zone .. "|r"))
      end)
    end)
  end
end
ns.AttachLFGList = AttachToGroupFinder

ns.On("ADDON_LOADED", function(name) if name == BLIZZ then AttachToGroupFinder() end end)
ns.On("PLAYER_LOGIN", AttachToGroupFinder)

local function Changed()
  if win and win:IsShown() then ns.Debounce("lfgList", 0.3, Refresh) end
end
ns.On("LFG_LIST_SEARCH_RESULTS_RECEIVED", function() searchedAt=GetTime(); Changed() end)
ns.On("LFG_LIST_SEARCH_RESULT_UPDATED", Changed)
ns.On("LFG_LIST_SEARCH_FAILED", Changed)

-- User-selected filters never initiate a protected Group Finder search.
function ns.SetLFGWorkflowFilter(query, roles)
  local o=Opt(); o.query=query or ""; o.roles=roles or {}; o.class=nil; o.who="solo"
  if not win or not win:IsShown() then ns.OpenLFGList() end
  if win and win.search then win.search:SetText(o.query) end
  Refresh()
end
function ns.LFGSearchAge() return searchedAt and math.max(0,GetTime()-searchedAt) end
