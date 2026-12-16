-- EPU Guild Tools: core helpers, saved variables, slash commands
local ADDON, ns = ...
-- Newer clients keep these under C_Item; the old global names only exist when
-- the game's "deprecated API" fallback is on, which varies from PC to PC.
local GetItemInfo = (C_Item and C_Item.GetItemInfo) or GetItemInfo
local GetItemInfoInstant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant

ns.PREFIX = "EPUGuild"            -- addon message prefix (max 16 chars)
ns.comm = {}                      -- message handlers, keyed by one-letter kind

local getMeta = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
ns.VERSION = (getMeta and getMeta(ADDON, "Version")) or "0.0.0"
local published = getMeta and getMeta(ADDON, "X-CurseForge-Version")
ns.RELEASE_VERSION = published == ns.VERSION and published or nil

---------------------------------------------------------------------------
-- Event dispatch
---------------------------------------------------------------------------
local frame = CreateFrame("Frame")
-- Item categories for the Bank page and the Discord status post.
-- Keyed by Blizzard's item class and subclass numbers (same on every client).
ns.CATEGORIES = { "Cloth", "Leather", "Metal & Stone", "Herbs", "Cooking", "Enchanting", "Elemental",
  "Parts & Engineering", "Other Trade Goods", "Consumables", "Reagents", "Bags", "Weapons & Armor", "Recipes", "Other" }
local classicClassCoords = {
  WARRIOR={0,0.25,0,0.25}, MAGE={0.25,0.5,0,0.25}, ROGUE={0.5,0.75,0,0.25}, DRUID={0.75,1,0,0.25},
  HUNTER={0,0.25,0.25,0.5}, SHAMAN={0.25,0.5,0.25,0.5}, PRIEST={0.5,0.75,0.25,0.5}, WARLOCK={0.75,1,0.25,0.5},
  PALADIN={0,0.25,0.5,0.75},
}
function ns.ClassIcon(classFile)
  if not classFile then return end
  local coords = (CLASS_ICON_TCOORDS and CLASS_ICON_TCOORDS[classFile]) or classicClassCoords[classFile]
  if coords then return "Interface\\TargetingFrame\\UI-Classes-Circles", coords end
end
local TRADE = { [5] = "Cloth", [6] = "Leather", [7] = "Metal & Stone", [9] = "Herbs", [8] = "Cooking",
  [12] = "Enchanting", [10] = "Elemental", [1] = "Parts & Engineering", [2] = "Parts & Engineering", [3] = "Parts & Engineering" }
function ns.CategoryOf(classID, subclassID)
  if classID == 7 then return TRADE[subclassID] or "Other Trade Goods" end
  if classID == 0 then return "Consumables" end
  if classID == 5 then return "Reagents" end
  if classID == 1 or classID == 11 then return "Bags" end
  if classID == 2 or classID == 4 then return "Weapons & Armor" end
  if classID == 9 then return "Recipes" end
  return "Other"
end
function ns.ItemCategory(id)
  local _, _, _, _, _, _, _, _, _, _, _, classID, subclassID = GetItemInfo(id)
  if not classID and ns.db and ns.db.itemClass and ns.db.itemClass[id] then
    classID, subclassID = ns.db.itemClass[id][1], ns.db.itemClass[id][2]
  end
  return ns.CategoryOf(classID, subclassID)
end

ns.LOGO = "Interface\\AddOns\\EPUGuild\\Media\\logo"        -- the EPU guild crest
ns.LOGO_SMALL = "Interface\\AddOns\\EPUGuild\\Media\\logo64"
ns.handlers = {}

function ns.On(event, fn)
  local list = ns.handlers[event]
  if not list then
    list = {}
    ns.handlers[event] = list
    -- Some events (CRAFT_SHOW, TRADE_SKILL_LIST_UPDATE...) only exist in some
    -- clients, and registering an unknown one is an error. Skip those quietly.
    if not pcall(frame.RegisterEvent, frame, event) then return end
  end
  list[#list + 1] = fn
end

frame:SetScript("OnEvent", function(_, event, ...)
  local list = ns.handlers[event]
  if not list then return end
  for i = 1, #list do
    local ok, err = pcall(list[i], ...)
    if not ok then geterrorhandler()(err) end
  end
end)

---------------------------------------------------------------------------
-- Small utilities
---------------------------------------------------------------------------
function ns.Print(msg)
  DEFAULT_CHAT_FRAME:AddMessage("|cff4fc3f7EPU|r " .. tostring(msg))
end

function ns.Now()
  return (GetServerTime and GetServerTime()) or time()
end

-- Check before comparing, measuring, or parsing game-provided strings.
function ns.IsReadableString(value)
  return not (issecretvalue and issecretvalue(value)) and type(value) == "string"
end

-- Version stamps must always increase, even for two edits in the same second.
function ns.NextVersion(prev)
  local now = ns.Now()
  prev = prev or 0
  if now > prev then return now end
  return prev + 1
end

---------------------------------------------------------------------------
-- Character names
--   WoW: Forever: "First Surname". The pair is unique per region and there
--     are no realms. Roster entries and addon-message senders already use it.
--   Other clients: "Name" (realm stripped; a guild lives on one realm).
-- On Forever, UnitName() returns (first, surname), not (name, realm), and
-- names can be "secret" values, so every read goes through these helpers.
---------------------------------------------------------------------------
local function Plain(s)
  return ns.IsReadableString(s) and s ~= ""
end

function ns.RegionalNames()
  return RegionalUniqueNamesEnabled ~= nil and RegionalUniqueNamesEnabled() == true
end

-- Normalise a name from any API: "First Surname", "Name-Realm", extra spaces.
function ns.Short(name)
  if not Plain(name) then return nil end
  if Ambiguate then
    local ok, a = pcall(Ambiguate, name, "none")
    if ok and Plain(a) then name = a end
  end
  name = name:gsub("%-.*$", ""):gsub("^%s+", ""):gsub("%s+$", ""):gsub("%s+", " ")
  if name == "" then return nil end
  return name
end

-- Full name of a unit ("player", "NPC" for the trade partner, ...).
function ns.UnitFullName(unit)
  if GetUnitName then
    local ok, n = pcall(GetUnitName, unit, true)
    if ok and Plain(n) then return ns.Short(n) end
  end
  local n, second = UnitName(unit)
  if not Plain(n) then return nil end
  if ns.RegionalNames() and Plain(second) then return ns.Short(n .. " " .. second) end
  return ns.Short(n)
end

-- Match a name to a guild member. Some places may only give a first name,
-- so a first name counts if exactly one member has it. Returns nil if the
-- name is ambiguous or not in the guild.
-- A guild member from what someone typed: full name, first name, or the start
-- of a name if only one member matches. Returns name, or nil plus the matches.
function ns.FindMember(text)
  text = text and text:match("^%s*(.-)%s*$") or ""
  if text == "" then return nil, {} end
  local exact = ns.Member(text)
  if exact then return exact end
  local lower, hits = text:lower(), {}
  for full in pairs(ns.roster or {}) do
    local l = full:lower()
    if l:sub(1, #lower) == lower or l:find(" " .. lower, 1, true) == (l:find(" ", 1, true)) and l:find(" " .. lower, 1, true) then
      hits[#hits + 1] = full
    end
  end
  table.sort(hits)
  if #hits == 1 then return hits[1] end
  return nil, hits
end

function ns.Member(name)
  name = ns.Short(name)
  if not name or not ns.roster then return nil end
  if ns.roster[name] then return name end
  local lower, hit = name:lower(), nil
  for full in pairs(ns.roster) do
    if full:lower() == lower then return full end
    local first = full:match("^(%S+)")
    if first and first:lower() == lower then
      if hit then return nil end
      hit = full
    end
  end
  return hit
end

ns.me = ns.UnitFullName("player")
ns.On("PLAYER_LOGIN", function() ns.me = ns.UnitFullName("player") or ns.me end)

local pending = {}
-- Run fn once, `delay` seconds after the first call; extra calls meanwhile are folded in.
function ns.Debounce(key, delay, fn)
  if pending[key] then return end
  pending[key] = true
  C_Timer.After(delay, function()
    pending[key] = nil
    fn()
  end)
end

-- Shallow compare of two {key = number} tables.
function ns.SameCounts(a, b)
  if type(a) ~= "table" or type(b) ~= "table" then return false end
  for k, v in pairs(a) do if b[k] ~= v then return false end end
  for k, v in pairs(b) do if a[k] ~= v then return false end end
  return true
end

function ns.VersionNumber(v)
  local a, b, c = tostring(v or ""):match("(%d+)%.(%d+)%.?(%d*)")
  return (tonumber(a) or 0) * 10000 + (tonumber(b) or 0) * 100 + (tonumber(c) or 0)
end

---------------------------------------------------------------------------
-- Items
---------------------------------------------------------------------------
-- Accepts an item link, "item:1234", a bare item ID, or a cached item name.
function ns.ItemID(text)
  if type(text) == "number" then return text end
  if type(text) ~= "string" then return nil end
  local id = text:match("item:(%d+)") or text:match("^%s*(%d+)%s*$")
  if id then return tonumber(id) end
  local name = text:match("^%s*%[?(.-)%]?%s*$")
  if name and name ~= "" then
    local _, link = GetItemInfo(name)
    if link then return tonumber(link:match("item:(%d+)")) end
  end
  return nil
end

function ns.ItemIcon(id)
  if not id then return nil end
  if GetItemInfoInstant then
    local _, _, _, _, icon = GetItemInfoInstant(id)
    if icon then return icon end
  end
  return (select(10, GetItemInfo(id)))
end

-- Turn a Lua error into something a player can read: what went wrong, and
-- where in the addon (file and line), plus the raw message for an officer.
local function Where(text)
  if not text then return nil end
  for file, line in tostring(text):gmatch("EPUGuild[\\/]([%w_]+%.lua):(%d+)") do
    return file .. " line " .. line
  end
end

function ns.ExplainError(err, stack)
  local msg = tostring(err or "unknown error")
  local raw = msg:gsub("^.-EPUGuild[\\/]", "")
  local plain
  local kind, name = msg:match("attempt to call (%a+) '([^']+)' %(a nil value%)")
  if name then
    plain = "The game doesn't have \"" .. name .. "\" here. WoW: Forever may have renamed or removed it, so this needs an addon fix."
  end
  if not plain then
    local a, b = msg:match("attempt to compare (%a+) with (%a+)")
    if a then plain = "Some guild data isn't in the expected form (a " .. a .. " where a " .. b .. " was expected). Syncing again may fix it." end
  end
  if not plain then
    local what = msg:match("attempt to index (.-) %(a nil value%)")
    if what then plain = "Some data the page needs is missing (" .. what:gsub("[%a]+ ", "", 1) .. "). It may not have synced yet." end
  end
  if not plain then
    local what = msg:match("attempt to concatenate (.-) %(a [%a]+ value%)")
    if what then plain = "A piece of text the page shows is missing (" .. what:gsub("[%a]+ ", "", 1) .. "). It may not have synced yet." end
  end
  if not plain then
    local what = msg:match("attempt to perform arithmetic on (.-) %(a [%a]+ value%)")
    if what then plain = "A number in the guild data is missing or isn't a number (" .. what:gsub("[%a]+ ", "", 1) .. ")." end
  end
  if not plain and msg:find("invalid order function", 1, true) then
    plain = "Sorting the list failed because some entries can't be compared."
  end
  if not plain and msg:find("stack overflow", 1, true) then plain = "The addon got stuck in a loop." end
  plain = plain or "Something unexpected went wrong."
  return plain, Where(msg) or Where(stack), raw
end

-- Run fn safely; on error return false plus a readable explanation.
function ns.SafeCall(fn, ...)
  local stack
  local args, n = { ... }, select("#", ...)
  local res = { xpcall(function() return fn(unpack(args, 1, n)) end, function(e)
    stack = debugstack and debugstack(2) or (debug and debug.traceback and debug.traceback("", 2)) or nil
    return e
  end) }
  if res[1] then return true, unpack(res, 2) end
  local plain, where, raw = ns.ExplainError(res[2], stack)
  return false, { plain = plain, where = where, raw = raw }
end

-- "1g 5s", or plain text with no coin icons
function ns.MoneyText(c, plain)
  c = math.floor(tonumber(c) or 0)
  local g, sv, cp = math.floor(c / 10000), math.floor(c / 100) % 100, c % 100
  local parts = {}
  if g > 0 then parts[#parts + 1] = g .. (plain and "g" or "|cffffd700g|r") end
  if sv > 0 then parts[#parts + 1] = sv .. (plain and "s" or "|cffc7c7cfs|r") end
  if cp > 0 or #parts == 0 then parts[#parts + 1] = cp .. (plain and "c" or "|cffeda55fc|r") end
  return table.concat(parts, " ")
end

-- How many the player carries. Newer clients moved GetItemCount to C_Item.
function ns.ItemCount(id)
  local f = (C_Item and C_Item.GetItemCount) or GetItemCount
  if not f or not id then return 0 end
  local ok, n = pcall(f, id)
  return (ok and tonumber(n)) or 0
end

-- Coloured item name, or a placeholder while the client fetches item data.
function ns.ItemName(id, plain)
  local name, _, quality = GetItemInfo(id)
  if not name then return "Loading item " .. tostring(id) .. "..." end
  if plain then return name end
  local c = ITEM_QUALITY_COLORS and ITEM_QUALITY_COLORS[quality]
  return ((c and c.hex) or "|cffffffff") .. name .. "|r"
end

function ns.ItemLink(id)
  local _, link = GetItemInfo(id)
  return link or ("item #" .. tostring(id))
end

-- Split "<item> <qty> <note>" where <item> is a link, an ID, or [Name].
function ns.ParseItemArgs(msg)
  msg = msg or ""
  local id, rest
  if msg:find("|Hitem:") then
    id = tonumber(msg:match("|Hitem:(%d+)"))
    rest = msg:match("|h|r(.*)$") or ""
  elseif msg:match("^%s*%d+") then
    local first, r = msg:match("^%s*(%d+)%s*(.*)$")
    id, rest = tonumber(first), r
  else
    local name, r = msg:match("^%s*%[(.-)%]%s*(.*)$")
    if name then id, rest = ns.ItemID(name), r end
  end
  rest = rest or ""
  local qty, note = rest:match("^%s*(%d+)%s*(.*)$")
  if not qty then note = rest:match("^%s*(.-)%s*$") end
  return id, tonumber(qty), note or ""
end

ns.On("GET_ITEM_INFO_RECEIVED", function()
  if ns.Changed then ns.Changed() end
end)

---------------------------------------------------------------------------
-- Saved variables
---------------------------------------------------------------------------
ns.On("ADDON_LOADED", function(name)
  if name ~= ADDON then return end
  EPUGuildDB = EPUGuildDB or {}
  EPUGuildDB.guilds = EPUGuildDB.guilds or {}
  EPUGuildDB.settings = EPUGuildDB.settings or {}
  if EPUGuildDB.settings.minimapAngle == nil then EPUGuildDB.settings.minimapAngle = 200 end
  -- Random per-account ID for publishing this player's main/alt group.
  if not EPUGuildDB.accountId then
    EPUGuildDB.accountId = string.format("%x%05x", time(), math.random(0, 0xFFFFF))
  end
  EPUGuildCharDB = EPUGuildCharDB or {}
  EPUGuildCharDB.recipes = EPUGuildCharDB.recipes or {}
  ns.db = EPUGuildDB
  ns.cdb = EPUGuildCharDB
  if ns.ApplyGuildMapDefaults then ns.guildMapReset=ns.ApplyGuildMapDefaults() end
end)

---------------------------------------------------------------------------
-- Slash commands
---------------------------------------------------------------------------
local HELP = {
  "|cffffd100/epu|r - open or close the window",
  "|cffffd100/epu need <item> <qty> [goal]|r - (officers) set a restock minimum, or a one-time goal; qty 0 removes it",
  "|cffffd100/epu request <item> <qty> [note]|r - ask the guild bank for an item",
  "|cffffd100/epu who <item>|r - ask the guild who can craft an item",
  "|cffffd100/epu post|r - post the top open needs to guild chat",
  "|cffffd100/epu shop|r - save the shopping list to Auctionator",
  "|cffffd100/epu bankalt on|off|r - mark this character as a guild bank alt",
  "|cffffd100/epu main <name>|r - choose which of your characters is your main",
  "|cffffd100/epu alts|r - list your characters the addon knows about",
  "|cffffd100/epu officerrank <n>|r - ranks 0..n are trusted (default 1: GM + officers)",
  "|cffffd100/epu sync|r - ask online officers for a full resync",
  "|cffffd100/epu net|r - show EPU's queued messages, throttle counts and cooldown",
  "|cffffd100/epu save|r - save now (a /reload) so the Discord companion sees the latest",
  "|cffffd100/epu groups|r - see who wants a group; /epu lfg starts one",
  "|cffffd100/epu lfglist|r - the game's Group Finder players with their zones, sorted by role or class; /epu lfglist auto on opens it beside the Group Finder, zones off takes zones off the game's list",
  "|cffffd100/epu who|r - guildmates online and where they are (/epu who <item> asks who can craft it)",
  "|cffffd100/epu link <code>|r - link your characters to Discord with the code from /link there; /epu link off stops",
  "|cffffd100/epu mail <member>|r - combine their approved bank requests into one mail draft",
  "|cffffd100/epu mailtools|r - Take all on one mail, and collect only the gold from auction house mail (/epu ahgold at a mailbox)",
  "|cffffd100/epu guides|r, |cffffd100calendar|r, |cffffd100quests|r, |cffffd100catchup|r, |cffffd100notifications|r - personal guild tools",
  "|cffffd100/epu zone [name]|r - open the Zone Visitor's Guide (defaults to your current zone)",
  "|cffffd100/epu leveling|r, |cffffd100dungeons|r, |cffffd100writs|r - Forever leveling advisor, dungeon readiness & 12-level XP guard, and Waylaid Crates/Writs",
  "|cffffd100/epu rep|r - personal reputation categories, goals, favorites and observed history",
  "|cffffd100/epu questprogress|r - current-character quest evidence and optional Attune progress",
  "|cffffd100/epu dungeonloot|r - your dungeon drops, run gold and time",
  "|cffffd100/epu xp|r - personal XP history by source, daily/weekly/monthly trends and this-login leveling rate",
  "|cffffd100/epu bar|r - show or hide the rate bar (XP per hour, time to level, gold per hour); /epu bar settings picks stats and size, /epu bar scale 1.2, lock, unlock, reset",
  "|cffffd100/epu ranks|r - action bar buttons still on an old spell rank after training, with one-click updates",
  "|cffffd100/epu levelboard|r - levels guildmates gained this week (/epu levelboard last for last week)",
  "|cffffd100/epu mats|r - your needed mats list; /epu mats add <item> [amount] puts a material on guildmates' tooltips; /epu mats bank shows the ones the bank already holds",
  "|cffffd100/epu banktabs|r - the Bank page grouped by guild bank tab; /epu banktabs tidy lists items that look out of place in their tab",
  "|cffffd100/epu vault|r - the guild bank grouped by category; /epu vault beside or instead opens it with the guild bank by itself (off turns that off)",
  "|cffffd100/epu bankgear|r - weapons and armor in the guild bank that fit you, with upgrades marked",
  "|cffffd100/epu market|r - compare gathering prices, craft profit at the current lowest listing for you or the guild, and cheap skill-ups",
  "|cffffd100/epu route|r - follow recorded herb spots in this zone; /epu route ore for mining, next to skip, stop to end",
  "|cffffd100/epu sharespots on|off|r - share the gathering spots you record with the guild (on by default)",
  "|cffffd100/epu activities|r - scheduled activities, signups, quick help and starter kits",
  "|cffffd100/epu map|r - guild map settings; /epu sharelocation on|off changes sharing",
  "|cffffd100/epu minimap|r - show or hide the minimap button",
  "|cffffd100/epu button|r - position, spacing, lock and reset the minimap button",
  "|cffffd100/epu invites|r - Discord guild invite requests (guild-invite permission required)",
  "|cffffd100/epu synchelper add / remove <First Last>|r - officers: whitelist each helper character",
  "|cffffd100/epu synchelper rank <rank name / off>|r - officers: set or turn off rank approval",
  "|cffffd100/epu scale <0.6-1.5>|r - make the window smaller or bigger",
  "|cffffd100/epu tooltips|r, |cffffd100markers|r, |cffffd100notices|r, |cffffd100donate|r - turn tooltip lines, bag coins, pop-ups or the mailbox panel on/off",
  "|cffffd100/epu milestones|r - guildmates' milestone pop-ups on/off;  |cffffd100/epu milestonechat|r - also announce your own in guild chat",
  "|cffffd100/epu news|r - show unread guild announcements",
  "|cffffd100/epu welcome|r - show the welcome tips again",
  "|cffffd100/epu resetwindow|r - put the window back in the middle at its normal size",
}

SLASH_EPUGUILD1 = "/epu"
SLASH_EPUGUILD2 = "/epuguild"
-- Key bindings (Bindings.xml; set them under Options > Keybindings > AddOns).
BINDING_HEADER_EPUGUILD = "EPU Guild Tools"
BINDING_NAME_EPUGUILD_TOGGLE = "Open or close EPU Guild Tools"
BINDING_NAME_EPUGUILD_GROUPS = "Open Groups (find a group)"
BINDING_NAME_EPUGUILD_LFG = "Create a group or run request"
BINDING_NAME_EPUGUILD_GUILDMATES = "Open Guildmates (who's online)"
function EPUGuild_Binding(cmd) SlashCmdList.EPUGUILD(cmd or "") end
SlashCmdList.EPUGUILD = function(msg)
  msg = msg or ""
  local cmd, args = msg:match("^%s*(%S*)%s*(.-)%s*$")
  cmd = (cmd or ""):lower()

  if cmd == "" then
    ns.UI:Toggle()
  elseif cmd == "help" or cmd == "?" then
    for _, line in ipairs(HELP) do ns.Print(line) end
  elseif cmd == "need" then
    local id, qty, extra = ns.ParseItemArgs(args)
    if not id or not qty then return ns.Print("Usage: /epu need <item link> <qty> [goal]") end
    ns.SetNeed(id, qty, (extra or ""):lower():find("goal") and "goal" or "restock")
  elseif cmd == "request" or cmd == "req" then
    local id, qty, note = ns.ParseItemArgs(args)
    if not id then return ns.Print("Usage: /epu request <item link> <qty> [note]") end
    ns.NewRequest(id, qty or 1, note)
  elseif cmd == "who" and (args or ""):match("%S") then
    ns.AskWhoCrafts(args)
  elseif cmd == "shop" then
    ns.ExportAuctionator()
  elseif cmd == "post" then
    ns.PostNeeds()
  elseif cmd == "main" then
    if args == "" then return ns.Print("Your main is " .. tostring(ns.MyMain()) .. ". Change it with /epu main <name>.") end
    ns.SetMain(args)
  elseif cmd == "alts" then
    ns.Print("Your characters here: " .. table.concat(ns.MyChars(), ", ") .. " (main: " .. tostring(ns.MyMain()) .. ")")
  elseif cmd == "bankalt" then
    ns.SetBankAlt(args:lower() ~= "off")
  elseif cmd == "officerrank" then
    local n = tonumber(args)
    local g = ns.G()
    if not n or not g then return ns.Print("Usage: /epu officerrank <number> (you must be in a guild)") end
    g.officerRank = n
    ns.Print("Ranks 0 to " .. n .. " are now trusted for bank, needs and donation data.")
  elseif cmd == "save" then
    if ns.CacheItemNames then pcall(ns.CacheItemNames) end
    ReloadUI()
  elseif cmd == "sync" then
    ns.FullSync()
  elseif cmd == "mail" then
    ns.MailMemberRequests(args)
  elseif cmd == "mailtools" then
    if ns.OpenMailTools then ns.OpenMailTools() end
  elseif cmd == "ahgold" then
    if ns.MailTools then ns.MailTools.CollectAHGold() end
  elseif (cmd == "mats" or cmd == "neededmats") and (args or ""):lower():match("^%s*bank%s*$") and ns.ShowNeededMatsBank then
    ns.ShowNeededMatsBank()
  elseif cmd == "mats" or cmd == "neededmats" then
    ns.NeededMatsCommand(args)
  elseif cmd == "market" then
    ns.ShowGatheringMarket()
  elseif cmd == "route" then
    ns.GatheringRouteCommand(args)
  elseif cmd == "groups" or cmd == "lfg" or cmd == "group" then
    if ns.UI then ns.UI:Show(); ns.ShowGroups(); if cmd ~= "groups" then ns.UI:OpenDetails("groupform", "new") end end
  elseif cmd == "lfglist" or cmd == "findgroup" or cmd == "groupfinder" then
    if ns.LFGListCommand then ns.LFGListCommand(args) end
  elseif cmd == "who" or cmd == "online" or cmd == "guildmates" then
    if ns.UI then ns.UI:Show(); ns.UI.state.roster.filter = "online"; ns.UI:SetView("roster") end
  elseif cmd == "link" then
    ns.DiscordLinkCommand(args)
  elseif cmd == "sharespots" then
    if args ~= "on" and args ~= "off" then return ns.Print("Usage: /epu sharespots on|off") end
    ns.SetSpotSharing(args == "on")
  elseif cmd == "invites" then
    ns.UI:Show(); ns.UI:CloseDetails(); ns.UI.search:SetText(""); ns.UI:SetView("invites")
  elseif cmd == "guides" or cmd == "quests" or cmd == "catchup" or cmd == "notifications" then
    ns.OpenMemberTools(cmd)
  elseif cmd == "zone" or cmd == "zones" or cmd == "zoneguide" then
    if ns.OpenZoneGuide then ns.OpenZoneGuide(args) end
  elseif cmd == "leveling" or cmd == "advisor" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("advisor") end
  elseif cmd == "levelboard" then
    if ns.OpenLevelingBoard then ns.OpenLevelingBoard(args == "last" and "last" or "this") end
  elseif cmd == "dungeons" or cmd == "ready" or cmd == "xpguard" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("dungeons") end
  elseif cmd == "writs" or cmd == "crates" or cmd == "waylaid" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("writs") end
  elseif cmd == "camping" or cmd == "camp" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("camping") end
  elseif cmd == "banktabs" or cmd == "tabs" then
    if ns.OpenBankTabs then ns.OpenBankTabs((args or ""):lower():find("tidy", 1, true) ~= nil) end
  elseif cmd == "vault" or cmd == "gbank" then
    if ns.GuildVaultCommand then ns.GuildVaultCommand(args) end
  elseif cmd == "bankgear" or cmd == "mygear" then
    if ns.ShowBankGear then ns.ShowBankGear() end
  elseif cmd == "gear" or cmd == "drops" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("gear") end
  elseif cmd == "runs" or cmd == "attendance" or cmd == "guildstats" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("runs") end
  elseif cmd == "raid" or cmd == "raids" or cmd == "raidprep" then
    if ns.OpenLevelingTools then ns.OpenLevelingTools("raid") end
  elseif cmd == "logs" then
    local sub = (args or ""):lower()
    if sub == "xp" or sub == "system" then
      if ns.ToggleLogWindow then ns.ToggleLogWindow(sub) end
    elseif ns.OpenPopoutChatSettings then
      ns.OpenPopoutChatSettings()
    end
  elseif cmd == "bars" or cmd == "infobars" then
    if ns.OpenInfoBarsSettings then ns.OpenInfoBarsSettings() end
  elseif cmd == "qol" or cmd == "travel" or cmd == "flight" or cmd == "flights" then
    if ns.OpenWorldQoLSettings then ns.OpenWorldQoLSettings() end
  elseif cmd == "way" then
    if ns.HandleWayCommand then ns.HandleWayCommand(args) end
  elseif cmd == "rep" or cmd == "reputation" or cmd == "reps" then
    if ns.OpenReputationTracker then ns.OpenReputationTracker() end
  elseif cmd == "questprogress" or cmd == "readiness" then
    if ns.OpenQuestProgress then ns.OpenQuestProgress() end
  elseif cmd == "xp" or cmd == "xphistory" or cmd == "experience" then
    if ns.OpenXPHistory then ns.OpenXPHistory() end
  elseif cmd == "dungeonloot" or cmd == "dungeongold" or cmd == "runs" then
    if ns.OpenDungeonRuns then ns.OpenDungeonRuns() end
  elseif cmd == "gold" or cmd == "budget" then
    if ns.OpenGoldTracker then ns.OpenGoldTracker() end
  elseif cmd == "trackers" or cmd == "lockouts" or cmd == "cds" or cmd == "rested" then
    if ns.OpenPersonalTrackers then
      ns.OpenPersonalTrackers(({ lockouts = "lockouts", cds = "cooldowns", rested = "rested" })[cmd])
    end
  elseif cmd == "bar" or cmd == "ratebar" or cmd == "rates" then
    if ns.RateBarCommand then ns.RateBarCommand(args) end
  elseif cmd == "ranks" or cmd == "spellranks" or cmd == "rank" then
    if ns.OpenSpellRanks then ns.OpenSpellRanks() end
  elseif cmd == "calendar" then
    ns.UI.state.activities.kind="events"
    ns.UI:Show(); ns.UI:CloseDetails(); ns.UI.search:SetText(""); ns.UI:SetView("activities")
  elseif cmd == "activities" then
    ns.UI:Show(); ns.UI:SetView("activities")
  elseif cmd == "map" then
    ns.ShowGuildMapSettings()
  elseif cmd == "chat" or cmd == "whispers" then
    if args:lower() == "pop" then ns.ToggleMessenger() else ns.ShowChatHistory() end
  elseif cmd == "chatdebug" then
    if ns.ChatDebug then ns.ChatDebug() end
  elseif cmd == "messenger" or cmd == "msg" then
    ns.ToggleMessenger()
  elseif cmd == "sharelocation" then
    if args~="on" and args~="off" then return ns.Print("Usage: /epu sharelocation on|off") end
    ns.SetLocationSharing(args=="on")
  elseif cmd == "net" then
    ns.PrintNetworkStatus()
  elseif cmd == "news" then
    if #ns.UnreadNews() == 0 then ns.Print("No unread announcements.") else ns.ShowUnreadNews(true) end
  elseif cmd == "milestonechat" then
    ns.db.settings.milestoneChat = not ns.db.settings.milestoneChat
    ns.Print("Announcing your milestones in guild chat: " .. (ns.db.settings.milestoneChat and "on" or "off"))
  elseif cmd == "tooltips" or cmd == "markers" or cmd == "notices" or cmd == "donate" or cmd == "officernotices" or cmd == "milestones" then
    local key = ({ tooltips = "tooltips", markers = "bagMarkers", notices = "notices", donate = "donatePanel", officernotices = "officerNotices", milestones = "milestones" })[cmd]
    local on = ns.db.settings[key] == false
    ns.db.settings[key] = on
    ns.Print(({ tooltips = "Tooltip lines", markers = "Bag coins for needed items", notices = "Pop-up notices",
      donate = "Mailbox donate panel", officernotices = "New-request pop-ups for officers", milestones = "Milestone pop-ups" })[cmd] .. (on and " on." or " off."))
    if ns.RefreshBagMarkers then ns.RefreshBagMarkers() end
  elseif cmd == "welcome" then
    ns.UI:Show()
    ns.ShowWelcome()
  elseif cmd == "scale" then
    local s = tonumber(args)
    if not s or s < 0.6 or s > 1.5 then return ns.Print("Usage: /epu scale 0.9  (between 0.6 and 1.5)") end
    ns.db.settings.scale = s
    ns.UI:SetScale(s)
  elseif cmd == "resetwindow" then
    ns.db.settings.window, ns.db.settings.scale = nil, nil
    ns.UI:SetScale(1)
    ns.UI:SetSize(700, 470)
    ns.UI:ClearAllPoints()
    ns.UI:SetPoint("CENTER")
  elseif cmd=='synchelper' then
    local action,name=args:match('^(%S+)%s+(.+)$')
    if action=='add' or action=='remove' then ns.SetSyncHelper(name,action=='add')
    elseif action=='rank' then ns.SetSyncHelperRank(name)
    else ns.Print('Use /epu synchelper add First Last, remove First Last, or rank Rank Name. Use rank off to turn off rank approval.') end
  elseif cmd == "button" or cmd == "minimap" then
    local action=args:lower()
    if action=="reset" then ns.ResetMinimapButton()
    elseif cmd=="button" or action=="settings" then ns.ShowMinimapButtonSettings()
    elseif action=="show" or action=="hide" or action=="" then
      ns.db.settings.hideMinimap=action=="hide" or (action=="" and not ns.db.settings.hideMinimap)
      ns.UpdateMinimapButton()
    else ns.Print("Use /epu button, /epu minimap show, /epu minimap hide or /epu minimap reset.") end
  else
    for _, line in ipairs(HELP) do ns.Print(line) end
  end
end
