-- EPU Guild Tools: the in-game half of the Discord link.
--
-- WoW addons can't reach the internet. The EPU Discord companion (a small
-- program on an officer's PC) bridges the gap through two files:
--   * game -> Discord: it reads this addon's SavedVariables, which WoW writes
--     on /reload and logout (/epu save does a /reload).
--   * Discord -> game: it writes requests and approvals made in Discord into
--     EPUGuild_Inbox\Inbox.lua (EPUGuildInboxDrop), a small addon of its own
--     beside this one, which WoW loads at login and /reload. The EPU download
--     doesn't contain that folder, so an update through CurseForge, WowUp or
--     a folder copy can't replace it. Older companions wrote Inbox.lua in this
--     folder (EPUGuildInbox); EPU still reads both and applies each id once.
-- Only officers' clients apply approvals, announcements and other officer
-- actions. The companion runs on one officer's PC; other officers can carry
-- the same actions with the sync helper (marked "officer" in the bot's
-- config), so Discord keeps moving while the organiser is away. Each action
-- has a fixed id, so two officers applying it change one record.
local ADDON, ns = ...
-- Newer clients keep these under C_Item; the old global names only exist when
-- the game's "deprecated API" fallback is on, which varies from PC to PC.
local GetItemInfo = (C_Item and C_Item.GetItemInfo) or GetItemInfo
local GetItemInfoInstant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant

local DAY = 86400

---------------------------------------------------------------------------
-- Item names, so the companion can show and autocomplete items by name
---------------------------------------------------------------------------
function ns.CacheItemNames()
  local g = ns.G()
  if not g or not ns.db then return end
  ns.db.itemNames = ns.db.itemNames or {}
  ns.db.itemClass = ns.db.itemClass or {}        -- [itemID] = { classID, subclassID }, so Discord can group by type
  local names, classes = ns.db.itemNames, ns.db.itemClass
  local function add(id)
    if type(id) ~= "number" or (names[id] and classes[id]) then return end
    local name, _, _, _, _, _, _, _, _, _, _, classID, subclassID = GetItemInfo(id)
    if not classID and GetItemInfoInstant then
      local _,_,_,_,_,c,sc=GetItemInfoInstant(id); classID,subclassID=c,sc
    end
    if name then names[id] = name end
    if classID then classes[id] = { classID, subclassID or 0 } end
  end
  for id in pairs(g.needs.list) do add(id) end
  for _, s in pairs(g.bank) do
    for id in pairs(s.items or {}) do add(id) end
    for id in pairs(s.seen or {}) do add(id) end
  end
  for id in pairs(ns.BankCatalog()) do add(id) end
  for _, r in pairs(g.requests) do add(r.item) end
  for _, d in pairs(g.donations) do add(d.item) end
  for _, rec in pairs(g.recipes or {}) do
    for _, p in pairs(rec.profs or {}) do for _, id in ipairs(p.items or {}) do add(id) end end
  end
  for _, m in pairs(g.mats or {}) do
    for i = 1, #(m.r or {}), 2 do add(m.r[i]) end
  end
  for _, r in pairs(g.neededMats or {}) do          -- the companion's daily "guild needs" post
    for id in pairs(type(r) == "table" and type(r.i) == "table" and r.i or {}) do add(id) end
  end
end

ns.On("PLAYER_LOGOUT", function()
  pcall(ns.CacheItemNames)
end)

---------------------------------------------------------------------------
-- Inbox
---------------------------------------------------------------------------
local INBOX_ADDON = "EPUGuild_Inbox"
local function Drop()
  local d = EPUGuildInboxDrop
  return type(d) == "table" and d or nil
end

-- Entries from EPUGuild_Inbox, then any still in the old Inbox.lua, once per id.
function ns.InboxEntries()
  local out, seen = {}, {}
  local function add(list)
    if type(list) ~= "table" then return end
    for _, e in ipairs(list) do
      if type(e) == "table" and e.id ~= nil and not seen[e.id] then seen[e.id] = true; out[#out + 1] = e end
    end
  end
  local d = Drop()
  add(d and d.entries)
  add(EPUGuildInbox)
  return out
end

-- The last day of Discord guild chat, from either file.
function ns.InboxChat()
  local d = Drop()
  local new, old = d and type(d.chat) == "table" and d.chat or nil, type(EPUGuildDiscordChat) == "table" and EPUGuildDiscordChat or nil
  if not new or not old then return new or old end
  local out, seen = {}, {}
  for _, list in ipairs({ new, old }) do
    for _, line in ipairs(list) do
      local id = type(line) == "table" and line.id
      if id and not seen[id] then seen[id] = true; out[#out + 1] = line end
    end
  end
  table.sort(out, function(a, b) return (tonumber(a.t) or 0) < (tonumber(b.t) or 0) end)
  return out
end

-- Where Discord updates are arriving, for the Officer page.
--   "addon": EPUGuild_Inbox is loaded; "off": it's installed but not loaded
--   (reason says why); "legacy": only the old Inbox.lua (an older companion,
--   or a PC without the inbox folder at all).
-- EPU lists EPUGuild_Inbox as an optional dependency, so WoW names it on every
-- PC, with reason MISSING where the folder isn't there. Only the PC that runs
-- the Discord bot ever has that folder, so MISSING is the normal case for
-- everyone else and isn't "turned off".
function ns.InboxSource()
  if Drop() then return "addon" end
  local info = (C_AddOns and C_AddOns.GetAddOnInfo) or GetAddOnInfo
  if info then
    local ok, name, _, _, _, reason = pcall(info, INBOX_ADDON)
    if ok and name and tostring(reason or ""):upper() ~= "MISSING" then return "off", reason end
  end
  return "legacy"
end

local function NoteInboxSource()
  local source, reason = ns.InboxSource()
  if source == "addon" and ns.db then
    -- The companion empties the old Inbox.lua once it sees this.
    ns.db.inboxDropSeen = ns.Now()
  elseif source == "off" and (ns.IsTrusted(ns.me) or (ns.IsSyncHelper and ns.IsSyncHelper(ns.me))) then
    ns.Print("The EPU Discord inbox addon (EPU Guild Tools: Discord inbox) is installed but not loaded"
      .. (reason and (" (" .. tostring(reason):lower():gsub("_", " ") .. ")") or "")
      .. ". Turn it on in the AddOns list at character select so Discord updates reach the game.")
  end
end

local function ResolveItem(e)
  if tonumber(e.item) then return tonumber(e.item) end
  if type(e.itemName) == "string" and e.itemName ~= "" then
    local id = ns.ItemID(e.itemName)
    if id then return id end
    local want = e.itemName:lower()
    for cid, name in pairs((ns.db and ns.db.itemNames) or {}) do
      if name:lower() == want then return cid end
    end
  end
  return nil
end

-- A request made on someone's behalf (from Discord). rid is fixed by the
-- companion ("d-<entry id>") so it can tie its Discord message to it.
function ns.CreateRequestFor(who, item, qty, note, discord, rid, to)
  local g = ns.G()
  if not g then return end
  if g.requests[rid] then return rid end
  if not ns.CanBankRequest(item) or not ns.PositiveInt(tonumber(qty) or 1,1000) then return end
  local now = ns.Now()
  local r = { who = ns.Member(who) or ns.Short(who), item = item, qty = tonumber(qty) or 1, note = (note or ""):sub(1, 80),
    status = "pending", t = now, u = now, via = "discord", discord = discord }
  to = to and (ns.Member(to) or ns.Short(to))
  if to and to ~= r.who then r.to = to end
  g.requests[rid] = r
  ns.Send("D", { req = { [rid] = r } })
  ns.Changed()
  return rid
end

local function ObserveInbox(e)
  if ns.BeginInboxOutcome then local ok,value=pcall(ns.BeginInboxOutcome,e);if ok then return value end end
end

function ns.ProcessInbox()
  local inbox = ns.InboxEntries()
  local g = ns.G()
  if type(inbox) ~= "table" or not g or not ns.db then return end
  ns.db.inboxDone = ns.db.inboxDone or {}
  local done = ns.db.inboxDone
  local now = ns.Now()
  for id, t in pairs(done) do
    if now - t > 30 * DAY then done[id] = nil end
  end

  local pending = 0
  for _, e in ipairs(inbox) do
    if type(e) == "table" and e.id and not done[e.id] then pending = pending + 1 end
  end
  if pending == 0 then return end
  local officer=ns.IsTrusted(ns.me)
  if not officer and not (ns.IsSyncHelper and ns.IsSyncHelper(ns.me)) then return end

  local applied, waiting = 0, 0
  for _, e in ipairs(inbox) do
    if type(e) == "table" and e.id and not done[e.id] then
      local observation=ObserveInbox(e)
      local outcomeReason
      local ok = false
      local key=ns.GuildKey()
      local wrongGuild=e.bridge and (type(e.guild)~='string' or (key~=e.guild and key:sub(1,#e.guild+3)~=e.guild..' - '))
      local staleBridge=e.bridge and (wrongGuild or type(e.bridgeIssued)~='number' or now-e.bridgeIssued>86400 or e.bridgeIssued>now+300)
      if staleBridge then
        outcomeReason='stale_bridge'
        ok=true -- stale/cross-guild helper actions are discarded, never applied
      elseif e.kind == "guild_invite" then
        ok=ns.ImportGuildInvite(e)
      elseif e.kind=='event_response' then
        ok=ns.ImportEventResponse(e)
      elseif e.kind=="event_create" then
        ok=ns.ImportEventCreate(e)
      elseif not officer and e.kind=='request' then
        local item=ResolveItem(e)
        if item and e.who then ok=ns.CreateRequestFor(e.who,item,e.qty,e.note,e.discord,'d-'..e.id,e.to)~=nil end
      elseif not officer then
        outcomeReason='role_blocked'
        ok=false -- whitelisted helpers cannot import officer-only actions
      elseif e.kind=='sync_helper' then
        ok=ns.SetSyncHelper(e.who,e.enabled==true)
      elseif e.kind == "request" then
        local item = ResolveItem(e)
        if item and e.who then
          ok = ns.CreateRequestFor(e.who, item, e.qty, e.note, e.discord, "d-" .. e.id, e.to)~=nil
          if not ok and now-(tonumber(e.t) or now)>7*DAY then
            outcomeReason='expired_request'
            ok=true; ns.Print('Dropped a Discord request outside the bank catalog: '..tostring(e.itemName or item))
          end
        elseif now - (tonumber(e.t) or now) > 7 * DAY then
          outcomeReason='expired_request'
          ok = true    -- item never resolved; give up
          ns.Print("Dropped a Discord request for an unknown item: " .. tostring(e.itemName or e.item))
        end
      elseif e.kind == "checklist" then
        ok = ns.SetChecklist(e.who, e.step, e.done, e.note)
      elseif e.kind == "status" then
        local r = e.rid and g.requests[e.rid]
        if r then
          if ns.IsActiveRequest(r) then ns.SetRequestStatus(e.rid, e.status, e.reason, e.by) end
          ok = true
        elseif now - (tonumber(e.t) or now) > 7 * DAY then
          ok = true
        end
      elseif e.kind == "news" then
        -- /announce, or a post copied from the Discord announcements channel.
        -- e.nid is the post's own id, so edits update the same announcement.
        local g2 = ns.GuildStore()
        local nid = e.nid or ("d-" .. e.id)
        local cur = g2 and g2.news[nid]
        if g2 and (not cur or (e.edit and not cur.removed)) then
          ns.PostNews(e.title, e.text, nid, e.by and (e.by .. " (Discord)") or nil,
            { quiet = e.quiet, t = tonumber(e.posted) })
          if g2.news[nid] then g2.news[nid].via = "discord" end
        end
        ok = true
      elseif e.kind == "news_remove" then
        local g2 = ns.GuildStore()
        if g2 and e.nid and g2.news[e.nid] and not g2.news[e.nid].removed then ns.RemoveNews(e.nid) end
        ok = true
      else
        outcomeReason='unsupported_kind'
        ok = true      -- unknown kind from a newer companion
      end
      if ns.FinishInboxOutcome then pcall(ns.FinishInboxOutcome,e,observation,ok,outcomeReason) end
      if ok then
        done[e.id] = now
        if not staleBridge and e.kind~="sync_helper" then applied = applied + 1 end
      else
        waiting = waiting + 1
      end
    elseif type(e)=='table' and e.id and done[e.id] and ns.BeginInboxOutcome and ns.FinishInboxOutcome then
      pcall(ns.FinishInboxOutcome,e,ObserveInbox(e),true,'already_handled')
    end
  end
  if applied > 0 then
    ns.Print("Processed " .. applied .. " Discord update(s). When convenient, /reload or log out to save the results back to Discord.")
  end
  if waiting > 0 then
    ns.Print(waiting .. " Discord update(s) are waiting on item info, bank catalog or sync; they'll retry on the next /reload.")
  end
end

ns.On("PLAYER_ENTERING_WORLD", function(isLogin, isReload)
  if isLogin == false and isReload == false then return end
  C_Timer.After(15, function() pcall(NoteInboxSource); pcall(ns.ProcessInbox) end)
end)

---------------------------------------------------------------------------
-- Linking characters to Discord with a code.
-- /link in Discord gives a code; /epu link CODE stores it for this WoW
-- account. Every character on the account then publishes a claim that the
-- companion checks against the codes it handed out. The claim carries only
-- a hash of code + character name, so guildmates can't use it to tell which
-- characters share an account, and only its own character (or an officer
-- relaying it) can publish one.
---------------------------------------------------------------------------
local CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
function ns.NormalizeLinkCode(s)
  s = tostring(s or ""):upper():gsub("[%s%-]", "")
  if #s ~= 8 or s:find("[^" .. CODE_CHARS .. "]") then return nil end
  return s
end
-- Two 32-bit rolling hashes; the companion computes the same (shared_bridge.claim_hash).
function ns.LinkClaimHash(code, who)
  local s, M = code .. "\0" .. who, 4294967296
  local a, b = 0, 0
  for i = 1, #s do
    local c = s:byte(i)
    a = (a * 131 + c) % M
    b = (b * 257 + c) % M
  end
  return tostring(a) .. "-" .. tostring(b)
end
local function ClaimStore()
  local g = ns.CasualStore and ns.CasualStore()
  return g and g.discordClaims
end
local function ValidClaim(r, who)
  if type(r) ~= "table" or r.who ~= who or not ns.StampOK(r.t) or r.t > ns.Now() + 300 then return false end
  if r.off == true then return r.h == nil end
  return type(r.h) == "string" and #r.h <= 24 and r.h:match("^%d+%-%d+$") ~= nil
end
function ns.MergeDiscordClaims(sender, b, trusted)
  if type(b) ~= "table" or type(b.discordClaims) ~= "table" then return false end
  local store = ClaimStore()
  if not store then return false end
  local size, changed = 0, false
  for _ in pairs(store) do size = size + 1 end
  for who, r in pairs(b.discordClaims) do
    if type(who) == "string" and #who <= 80 and (trusted or who == ns.Short(sender)) and ValidClaim(r, who) then
      local cur = store[who]
      if (cur or size < 2000) and ns.Newer(r, cur, "t") then
        store[who] = { who = who, t = r.t, h = r.h, off = r.off }
        if not cur then size = size + 1 end
        changed = true
      end
    end
  end
  if changed then ns.Changed() end
  return changed
end
function ns.PublishDiscordClaim()
  local store = ClaimStore()
  if not store or not ns.me or not ns.db then return end
  local code = ns.NormalizeLinkCode(ns.db.discordCode)
  local cur = store[ns.me]
  local h = code and ns.LinkClaimHash(code, ns.me)
  if not h and (not cur or cur.off) then return end           -- never linked, nothing to withdraw
  if cur and cur.h == h and not cur.off == not not h then return end
  local r = { who = ns.me, t = ns.NextVersion(cur and cur.t), h = h, off = (not h) or nil }
  store[ns.me] = r
  ns.Send("D", { discordClaims = { [ns.me] = r } })
  ns.Changed()
end
function ns.DiscordLinkCommand(args)
  args = tostring(args or ""):match("^%s*(.-)%s*$")
  if args == "" then
    local linked = ns.db and ns.db.discordCode
    ns.Print(linked and ("Discord link is on for this WoW account. Each character links when it logs in; the bot finishes linking at an officer's next save. /epu link off stops.")
      or "Not linked. In Discord, use /link to get a code, then type /epu link CODE here.")
    return
  end
  if args:lower() == "off" then
    if ns.db then ns.db.discordCode = nil end
    ns.PublishDiscordClaim()
    return ns.Print("Discord linking is off for new characters on this account. Already linked characters stay linked until you /unlink them in Discord.")
  end
  local code = ns.NormalizeLinkCode(args)
  if not code then return ns.Print("That isn't a link code. In Discord, use /link; the code looks like ABCD-EF23.") end
  if not ns.db then return end
  ns.db.discordCode = code
  ns.PublishDiscordClaim()
  ns.Print("Linking " .. tostring(ns.me) .. " to Discord. Your other characters on this WoW account link when they log in. The bot sees it at an officer's next save (usually within a day).")
end
ns.On("PLAYER_LOGIN", function()
  C_Timer.After(40, function() if ns.PublishDiscordClaim then pcall(ns.PublishDiscordClaim) end end)
end)
