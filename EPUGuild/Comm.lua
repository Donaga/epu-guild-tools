-- EPU Guild Tools: serialization and throttled, chunked addon messaging
local ADDON, ns = ...

---------------------------------------------------------------------------
-- Serializer for nested tables of strings, numbers and booleans.
--   number  #<n>;      string  $<escaped>;      true T   false F   nil N
--   table   { key value key value ... }
-- Strings escape ~ ; | and newlines so ';' always ends a value.
---------------------------------------------------------------------------
local function esc(s)
  s = s:gsub("~", "~~"):gsub(";", "~s"):gsub("|", "~p"):gsub("\n", "~n"):gsub("[%z\r]", "")
  return s
end

local UNESC = { ["~"] = "~", s = ";", p = "|", n = "\n" }
local function unesc(s)
  return (s:gsub("~(.)", UNESC))
end

local function ser(v, out)
  local t = type(v)
  if t == "number" then
    out[#out + 1] = "#" .. tostring(v) .. ";"
  elseif t == "string" then
    out[#out + 1] = "$" .. esc(v) .. ";"
  elseif t == "boolean" then
    out[#out + 1] = v and "T" or "F"
  elseif t == "table" then
    out[#out + 1] = "{"
    for k, val in pairs(v) do
      ser(k, out)
      ser(val, out)
    end
    out[#out + 1] = "}"
  else
    out[#out + 1] = "N"
  end
end

function ns.Serialize(v)
  local out = {}
  ser(v, out)
  return table.concat(out)
end

local function de(s, i, depth)
  depth = depth or 0
  if depth > 24 then error("too deeply nested") end
  local c = s:sub(i, i)
  if c == "#" or c == "$" then
    local e = s:find(";", i, true)
    if not e then error("truncated") end
    local raw = s:sub(i + 1, e - 1)
    if c == "#" then return tonumber(raw), e + 1 end
    return unesc(raw), e + 1
  elseif c == "T" then return true, i + 1
  elseif c == "F" then return false, i + 1
  elseif c == "N" then return nil, i + 1
  elseif c == "{" then
    local t = {}
    i = i + 1
    while s:sub(i, i) ~= "}" do
      if i > #s then error("truncated") end
      local k, v
      k, i = de(s, i, depth + 1)
      v, i = de(s, i, depth + 1)
      if type(k) ~= "string" and type(k) ~= "number" then error("invalid key") end
      t[k] = v
    end
    return t, i + 1
  end
  error("bad data at " .. i)
end

function ns.Deserialize(s)
  if type(s) ~= "string" or #s > 262144 then error("payload too large") end
  local v, pos = de(s, 1)
  if pos ~= #s + 1 then error("trailing data") end
  return v
end

---------------------------------------------------------------------------
-- Sending. Messages over 250 bytes are split into numbered parts.
-- Both prefix and shared connection limits can reject traffic. Keep initial
-- bursts small, pace packets, and retain refused packets for a longer retry.
---------------------------------------------------------------------------
local MAX_SINGLE = 250
local CHUNK = 230
-- Other addons share the character's connection. Avoid the large login burst
-- even when our own prefix still has tokens available.
local BURST, REFILL, SPACING = 2, 1.1, 0.55

local queue, sending, msgCounter = {}, false, 0
local tokens, lastRefill = BURST, 0
local pauseUntil, lastThrottle, lastAttempt, recovering = 0, nil, nil, false
local backoff = 0
local net = { attempts=0, refused=0, warnings=0, sent=0 }

local function Pause()
  local now=GetTime()
  if lastThrottle and now-lastThrottle<2 then return end -- same refusal, two event paths
  backoff=(lastThrottle and now-lastThrottle<60) and math.min(60,math.max(5,backoff*2)) or 5
  lastThrottle=now
  pauseUntil=math.max(pauseUntil,now+backoff)
  tokens,lastRefill,recovering=0,now,true
end
function ns.NetworkStatus()
  return {queued=#queue,attempts=net.attempts,sent=net.sent,refused=net.refused,warnings=net.warnings,
    pause=math.max(0,math.ceil(pauseUntil-GetTime()))}
end
function ns.PrintNetworkStatus()
  local s=ns.NetworkStatus()
  ns.Print("Network: "..s.queued.." queued, "..s.sent.." accepted, "..s.refused.." refused, "..s.warnings
    .." recent-send throttle warning(s), "..s.pause.."s cooldown. Counts are for EPU this session; a shared warning cannot identify its source.")
end
ns.On("CHAT_MSG_SYSTEM",function(msg)
  if lastAttempt and GetTime()-lastAttempt<=2 and ns.IsReadableString(msg)
    and ns.IsReadableString(ERR_CHAT_THROTTLED) and msg==ERR_CHAT_THROTTLED then
    net.warnings=net.warnings+1
    Pause()
  end
end)

-- An addon whisper to someone who has just logged off makes the game print
-- "No player named 'X' is currently playing." for every piece EPU sends.
-- When that happens, drop what's still queued for them and hide those lines,
-- unless you typed a whisper to them yourself just now.
local addonWhisperAt, typedWhisperAt = {}, {}
local function NameKey(n)
  if type(n) ~= "string" then return "" end
  return (n:gsub("%-.*$", "")):lower()
end
local notFoundPattern
local function NotFoundName(msg)
  if not ns.IsReadableString(msg) then return nil end
  if not notFoundPattern then
    local fmt = ns.IsReadableString(ERR_CHAT_PLAYER_NOT_FOUND_S) and ERR_CHAT_PLAYER_NOT_FOUND_S
      or "No player named '%s' is currently playing."
    notFoundPattern = "^" .. fmt:gsub("([%%%(%)%.%+%-%*%?%[%]%^%$])", "%%%1"):gsub("%%%%s", "(.+)") .. "$"
  end
  return msg:match(notFoundPattern)
end
ns.WhisperNotFoundName = NotFoundName
local function OurWhisperFailed(msg)
  local name = NotFoundName(msg)
  local key = name and NameKey(name)
  local t = key and addonWhisperAt[key]
  return t and GetTime() - t < 120 and key or nil
end
function ns.DropWhispersTo(name)
  local key, n = NameKey(name), 0
  for i = #queue, 1, -1 do
    if queue[i][2] == "WHISPER" and NameKey(queue[i][3]) == key then table.remove(queue, i); n = n + 1 end
  end
  return n
end
ns.On("CHAT_MSG_SYSTEM", function(msg)
  local key = OurWhisperFailed(msg)
  if key then ns.DropWhispersTo(key) end
end)
if ChatFrame_AddMessageEventFilter then
  ChatFrame_AddMessageEventFilter("CHAT_MSG_SYSTEM", function(_, _, msg)
    local key = OurWhisperFailed(msg)
    if key and not (typedWhisperAt[key] and GetTime() - typedWhisperAt[key] < 10) then return true end
    return false
  end)
end
local function TypedWhisper(_, chatType, _, target)
  if chatType == "WHISPER" and type(target) == "string" then typedWhisperAt[NameKey(target)] = GetTime() end
end
if hooksecurefunc then
  if type(SendChatMessage) == "function" then hooksecurefunc("SendChatMessage", TypedWhisper) end
  if C_ChatInfo and type(C_ChatInfo.SendChatMessage) == "function" then hooksecurefunc(C_ChatInfo, "SendChatMessage", TypedWhisper) end
end

local THROTTLED = {}
if Enum and Enum.SendAddonMessageResult then
  local R = Enum.SendAddonMessageResult
  for _, k in ipairs({ "AddonMessageThrottle", "ChannelThrottle", "GeneralError" }) do
    if R[k] ~= nil then THROTTLED[R[k]] = true end
  end
end

local function Refused(result)
  if result == false then return true end                 -- older clients: false = not sent
  return type(result) == "number" and THROTTLED[result] == true
end

local function QueueValid(m)
  if not m.valid then return true end
  if m.expires and GetTime()>m.expires then return false end
  local ok,keep=pcall(m.valid)
  return ok and not (issecretvalue and issecretvalue(keep)) and keep and true or false
end
local function pump()
  local m = queue[1]
  while m and not QueueValid(m) do
    table.remove(queue,1)
    m=queue[1]
  end
  if not m then sending = false return end
  local now = GetTime()
  if now<pauseUntil then C_Timer.After(pauseUntil-now+0.05,pump); return end
  if recovering then tokens,lastRefill,recovering=1,now,false end
  tokens = math.min(BURST, tokens + (now - lastRefill) / REFILL)
  lastRefill = now
  if tokens < 1 then
    C_Timer.After(REFILL * (1 - tokens) + 0.05, pump)
    return
  end
  lastAttempt=now
  net.attempts=net.attempts+1
  if m[2]=="WHISPER" then addonWhisperAt[NameKey(m[3])]=now end
  local chat=m[4]=="CHAT"
  local ok,result
  if chat then ok,result=pcall(SendChatMessage,m[1],"GUILD")
  else ok,result=pcall(C_ChatInfo.SendAddonMessage,ns.PREFIX,m[1],m[2],m[3]) end
  if ok and ((chat and result==false) or (not chat and Refused(result))) then
    net.refused=net.refused+1
    Pause()                                              -- retain the packet and cool down
    C_Timer.After(math.max(REFILL,pauseUntil-now)+0.05, pump)
    return
  end
  table.remove(queue, 1)
  if ok then net.sent=net.sent+1 end
  tokens = tokens - 1
  C_Timer.After(SPACING, pump)
end

-- Only bounded interactive control/request shapes may use the existing FIFO
-- priority lane. Receiver/producers still own validation and authority.
local function PriorityCount(t,limit)
  if type(t)~='table' then return end
  local n=0;for _ in pairs(t) do n=n+1;if n>limit then return end end;return n
end
local function PriorityText(v,limit) return ns.IsReadableString(v) and #v>0 and #v<=limit end
local function PriorityInt(v,lo,hi)
  return not (issecretvalue and issecretvalue(v)) and type(v)=='number' and v==v and v>=lo and v<=hi and v%1==0
end
local function SmallPriority(kind,data,channel,bytes)
  if type(data)~='table' or (channel~='GUILD' and channel~='WHISPER') or bytes>8192 then return false end
  if kind=='D' and next(data)=='req' and next(data,'req')==nil and channel=='GUILD' then
    local n=PriorityCount(data.req,12)
    if not n or n<1 or type(ns.ValidRequest)~='function' then return false end
    for id,record in pairs(data.req) do if not PriorityText(id,180) or not ns.ValidRequest(record) then return false end end
    return true
  elseif kind=='D' and bytes<=512 and next(data)=='supply' and next(data,'supply')==nil then
    local e=data.supply
    return PriorityCount(e,5)==5 and #e==5 and e[1]==1 and PriorityText(e[2],256) and e[2]==ns.GuildKey()
      and e[3]=='q' and PriorityText(e[4],120) and PriorityCount(e[5],2)==2 and #e[5]==2
      and PriorityInt(e[5][1],1,1e12) and PriorityInt(e[5][2],0,83)
  elseif kind=='v' and bytes<=2048 and data.v==1 and PriorityText(data.guild,256) and data.guild==ns.GuildKey() then
    if data.query==true then return bytes<=512 and PriorityCount(data,3)==3 and data.record==nil end
    if PriorityCount(data,3)~=3 or data.query~=nil or PriorityCount(data.record,10)~=10 then return false end
    local r=data.record
    return r.v==1 and PriorityText(r.owner,96) and PriorityText(r.request,128) and PriorityText(r.recipient,96)
      and PriorityText(r.requestToken,1024) and type(r.on)=='boolean' and PriorityInt(r.remaining,1,1000000)
      and PriorityInt(r.revision,1,1e12) and PriorityInt(r.issued,1,1e12) and PriorityInt(r.expires,1,1e12)
      and r.revision>=r.issued and r.expires==r.issued+(r.on and 300 or 0)
  end
  return false
end

function ns.Send(kind, data, channel, target, valid)
  if valid~=nil and type(valid)~="function" then return false end
  channel = channel or "GUILD"
  if channel == "GUILD" and not IsInGuild() then return end
  local body = kind .. ns.Serialize(data)
  if #body > 262144 or #queue > 12000 then return false end
  -- Small reviewed request batches, supply queries and claims should not
  -- expire behind bulk recipes. Budget, retry and chunk order are unchanged.
  local priorityOK,priority=pcall(SmallPriority,kind,data,channel,#body)
  priority=priorityOK and priority==true
  local position = #queue + 1
  if priority then
    position = 1
    while queue[position] and queue[position].request do position = position + 1 end
  end
  local function Enqueue(message)
    table.insert(queue, position, { message, channel, target, request = priority, valid = valid })
    position = position + 1
  end
  if #body + 1 <= MAX_SINGLE then
    Enqueue("S" .. body)
  else
    msgCounter = (msgCounter % 999) + 1
    local n = math.ceil(#body / CHUNK)
    for i = 1, n do
      local part = body:sub((i - 1) * CHUNK + 1, i * CHUNK)
      Enqueue("P" .. msgCounter .. ":" .. i .. ":" .. n .. ":" .. part)
    end
  end
  if not sending then
    sending = true
    pump()
  end
end

function ns.QueueLength() return #queue end

-- Disposable, single-packet updates use the same budget but never survive a
-- long cooldown, guild change or a revoked sharing preference.
function ns.CancelEphemeral(kind)
  for i=#queue,1,-1 do
    if queue[i].ephemeral==kind then table.remove(queue,i) end
  end
end
function ns.SendEphemeral(kind,data,ttl,valid,key)
  key=key or kind
  ns.CancelEphemeral(key)
  if not IsInGuild() then return false end
  local body="S"..kind..ns.Serialize(data)
  if #body>MAX_SINGLE then return false end
  queue[#queue+1]={body,"GUILD",ephemeral=key,expires=GetTime()+ttl,valid=valid}
  if not sending then sending=true; pump() end
  return true
end

-- User-requested needs posts and optional milestone announcements share the
-- same budget instead of sending several visible guild-chat lines at once.
function ns.SendGuildChat(text)
  if not IsInGuild() or type(text)~="string" or #text>255 or #queue>=12000 then return false end
  queue[#queue+1]={text,"GUILD",nil,"CHAT"}
  if not sending then sending=true; pump() end
end

---------------------------------------------------------------------------
-- Receiving
---------------------------------------------------------------------------
local partial = {}
local TTL = 1800
local function Expire()
  local now = GetTime()
  for key,p in pairs(partial) do if now - p.at > TTL then partial[key] = nil end end
  if ns.ExpireSync then ns.ExpireSync() end
  C_Timer.After(30, Expire)
end
C_Timer.After(30, Expire)
function ns.PartialCount() local n=0; for _ in pairs(partial) do n=n+1 end; return n end

-- Who uses EPU: anyone whose EPU has sent us anything (saved per guild on
-- this PC), plus anyone seen in sync reports.
local heardAt = {}
function ns.HeardEPU(name)
  if type(name) ~= "string" or name == "" then return end
  local now = GetTime()
  if heardAt[name] and now - heardAt[name] < 60 then return end
  heardAt[name] = now
  local g = ns.G and ns.G()
  if not g then return end
  g.epuHeard = g.epuHeard or {}
  local t = ns.Now()
  g.epuHeard[name] = t
  for n, at in pairs(g.epuHeard) do
    if type(at) ~= "number" or t - at > 60 * 86400 then g.epuHeard[n] = nil end
  end
end
function ns.UsesEPU(name, days)
  if name == ns.me then return true end
  local g = ns.G and ns.G()
  if not g or type(name) ~= "string" then return false end
  local now, limit = ns.Now(), (days or 30) * 86400
  local h = g.epuHeard and g.epuHeard[name]
  local s = g.syncSeen and g.syncSeen[name]
  return (type(h) == "number" and now - h < limit) or (s and type(s.t) == "number" and now - s.t < limit) or false
end

function ns.HandleAddonMessage(prefix, msg, channel, sender)
  if not ns.IsReadableString(prefix) or prefix ~= ns.PREFIX
    or not ns.IsReadableString(msg) or #msg > 255 or not ns.IsReadableString(channel) then return end
  if channel ~= "GUILD" and channel ~= "WHISPER" and channel ~= "OFFICER" then return end
  sender = ns.Short(sender)
  if not sender or sender == ns.me then return end
  -- The server already authenticates membership on GUILD/OFFICER. A new member
  -- may speak before our roster refresh; only whispers require a roster match.
  if channel == "WHISPER" and ns.roster and next(ns.roster) and not ns.roster[sender] then return end
  ns.HeardEPU(sender)

  local body
  local t = msg:sub(1, 1)
  if t == "S" then
    body = msg:sub(2)
  elseif t == "P" then
    local id, i, n, part = msg:match("^P(%d+):(%d+):(%d+):(.*)$")
    if not id then return end
    i, n = tonumber(i), tonumber(n)
    if n < 1 or n > 1140 or i < 1 or i > n then return end
    local key = channel .. ":" .. sender .. ":" .. id
    local p = partial[key]
    if p and (p.n ~= n or GetTime() - p.at > TTL) then partial[key]=nil; return end
    if not p then
      local total, own = 0, 0
      for _,v in pairs(partial) do total=total+1; if v.sender==sender then own=own+1 end end
      if total>=32 or own>=4 then return end
      p = { n = n, parts = {}, got = 0, bytes = 0, at=GetTime(), sender=sender }
      partial[key] = p
    end
    if not p.parts[i] then
      p.parts[i] = part
      p.got = p.got + 1
      p.bytes = p.bytes + #part
      if p.bytes > 262144 then partial[key]=nil; return end
    end
    if ns.sync and channel=="GUILD" and ns.IsBankTrusted(sender) then ns.sync.lastPart=GetTime() end
    if p.got < p.n then return end
    partial[key] = nil
    body = table.concat(p.parts)
  else
    return
  end

  local kind = body:sub(1, 1)
  local ok, data = pcall(ns.Deserialize, body:sub(2))
  if not ok then return end
  local handler = ns.comm[kind]
  if handler then
    local ok,err = pcall(handler, sender, data, channel)
    if not ok then ns.lastMessageError = tostring(err) end
  end
end

ns.On("CHAT_MSG_ADDON", ns.HandleAddonMessage)

ns.On("PLAYER_LOGIN", function()
  C_ChatInfo.RegisterAddonMessagePrefix(ns.PREFIX)
end)
