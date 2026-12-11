local ADDON,ns=...
ns.NOTICE_CATEGORIES.reload='Sync save/reload advice'
local session=tostring(ns.Now())..':'..tostring(GetTime())
local states={}
local FIELDS={req='requests',requests='requests',don='donations',bank='bank',news='news',
  guildEvents='guildEvents',eventResponses='eventResponses',runRequests='runRequests',runInterest='runInterest',
  projects='projects',activityPosts='activityPosts',activityReplies='activityReplies',
  inviteRequests='inviteRequests',inviteOutcomes='inviteOutcomes',discordClaims='discordClaims'}
local OFFICER={request=true,status=true,news=true,news_remove=true,sync_helper=true,checklist=true,guild_invite=true,event_create=true,event_response=true}
local HELPER={request=true,guild_invite=true,event_create=true,event_response=true}
local function State()
  local key=ns.GuildKey();if not key then return end
  if not states[key] then states[key]={changes={},count=0,receipts=0,loadedSeen={},phase=0} end
  return states[key]
end
local function Access()
  if not ns.GuildKey() then return false,'no-guild' end
  if not ns.IsTrusted(ns.me) and not (ns.IsSyncHelper and ns.IsSyncHelper(ns.me)) then return false,'permission' end
  local source=ns.InboxSource()
  if source=='off' then return false,'source-disabled' end
  if source=='addon' or #(ns.InboxEntries() or {})>0 then return true,source end
  return false,'no-loaded-source'
end
local function Mark(key,signature,receipt)
  if not Access() then return end
  local s=State();if not s or s.changes[key]==signature then return end
  if not s.changes[key] then
    if s.count>=1000 then s.more=true;return end
    s.count=s.count+1;if receipt then s.receipts=s.receipts+1 end
  end
  s.changes[key]=signature;s.firstAt=s.firstAt or ns.Now();s.lastAt=ns.Now()
end
local function Capture(packet,presentOnly)
  local out={};local g=ns.G();if not g or type(packet)~='table' then return out end
  local count=0
  for wire,field in pairs(FIELDS) do
    if type(packet[wire])=='table' then
      for id in pairs(packet[wire]) do
        if count>=1000 then return out end
        if type(id)=='string' or type(id)=='number' then
          local row=type(g[field])=='table' and g[field][id]
          if row~=nil or not presentOnly then out[field..'\031'..tostring(id)]=ns.Fingerprint(row);count=count+1 end
        end
      end
    end
  end
  for _,field in ipairs({'needs','policy'}) do
    if type(packet[field])=='table' then out[field]=ns.Fingerprint(g[field]) end
  end
  return out
end
-- Observe published local records; full snapshot retransmission is not a new
-- mutation. This is an in-memory observation, never a disk comparison.
local send=ns.Send
ns.Send=function(kind,packet,...)
  local result=send(kind,packet,...)
  if kind=='D' and type(packet)=='table' and not packet.sync and not packet.relay and Access() then
    for key,signature in pairs(Capture(packet,true)) do Mark('record:'..key,signature) end
  end
  return result
end
local merge=ns.Merge
ns.Merge=function(sender,packet,...)
  local watch=Access();local before=watch and Capture(packet) or nil
  local result=merge(sender,packet,...)
  if before then for key,signature in pairs(Capture(packet)) do if before[key]~=signature then Mark('record:'..key,signature) end end end
  return result
end
local process=ns.ProcessInbox
ns.ProcessInbox=function(...)
  local before={}
  if Access() then
    local done=ns.db and ns.db.inboxDone or {}
    for _,entry in ipairs(ns.InboxEntries()) do if type(entry)=='table' and entry.id then before[entry.id]=done[entry.id] or false end end
  end
  local result=process(...)
  local done=ns.db and ns.db.inboxDone or {}
  for id,old in pairs(before) do if done[id] and done[id]~=old then Mark('receipt:'..tostring(id),ns.Fingerprint(done[id]),true) end end
  return result
end
local function Loaded(s,now)
  local ids,oldest,count={},nil,0
  local done=ns.db and ns.db.inboxDone or {}
  local permitted=ns.IsTrusted(ns.me) and OFFICER or HELPER
  for _,entry in ipairs(ns.InboxEntries()) do
    if type(entry)=='table' and (type(entry.id)=='string' or type(entry.id)=='number') and permitted[entry.kind] and not done[entry.id] then
      local valid=true
      if entry.bridge then
        local key=ns.GuildKey()
        valid=type(entry.guild)=='string' and (key==entry.guild or key:sub(1,#entry.guild+3)==entry.guild..' - ')
          and type(entry.bridgeIssued)=='number' and entry.bridgeIssued<=now+300 and now-entry.bridgeIssued<=86400
      end
      if valid then
        local id=tostring(entry.id);ids[id]=true;count=count+1
        s.loadedSeen[id]=s.loadedSeen[id] or now
        if not oldest or s.loadedSeen[id]<oldest then oldest=s.loadedSeen[id] end
      end
    end
  end
  for id in pairs(s.loadedSeen) do if not ids[id] then s.loadedSeen[id]=nil end end
  return count,oldest
end
function ns.ReloadAdviceSnapshot()
  local allowed,source=Access()
  if not allowed then
    local messages={['no-guild']='No current guild context is available.',permission='Only a current officer or approved sync helper is eligible for local bridge advice.',
      ['source-disabled']='The local Discord inbox addon is not loaded. Reload alone may not enable it; review the AddOns setting.',
      ['no-loaded-source']='No loaded local bridge source is visible. New inbox files written after login cannot be detected by this addon.'}
    return {eligible=false,stage=source,detail=messages[source],pending=0,records=0,receipts=0,unseenDisk='unknown'}
  end
  local s=State();local now=ns.Now();local pending,loadedAt=Loaded(s,now)
  local first=s.firstAt
  if loadedAt and (not first or loadedAt<first) then first=loadedAt end
  local out={eligible=true,stage=s.count>0 and 'save-observed-memory' or pending>0 and 'loaded-inbox-waiting' or 'idle',
    pending=pending,records=s.count-s.receipts,receipts=s.receipts,more=s.more,age=first and math.max(0,now-first) or 0,
    snoozedUntil=s.snoozedUntil,paused=s.paused,notified=s.notified,revision='reload-advice:'..session..':'..s.phase,
    unseenDisk='unknown',source=source}
  if out.stage=='save-observed-memory' then
    out.detail='Recorded in-memory bridge-related updates can be saved by a convenient /reload or logout. This is not a disk comparison or proof the companion needs or received this copy.'
  elseif out.stage=='loaded-inbox-waiting' then
    out.detail='These entries are ALREADY loaded but unhandled. Review Discord tools first: item information, catalog/sync or permissions may block them. Reload retries startup processing but is not a guaranteed fix.'
  else out.detail='No recorded pending work is visible in this session. New inbox files written after login remain unknown until the game loads them.' end
  return out
end
function ns.SnoozeReloadAdvice(minutes)
  if not Access() or type(minutes)~='number' or minutes%1~=0 or minutes<1 or minutes>120 then return false end
  local s=State();s.snoozedUntil=ns.Now()+minutes*60;s.phase=s.phase+1;s.notified=false;s.paused=false;return true
end
function ns.PauseReloadAdvice(paused)
  if not Access() then return false end
  local s=State();s.paused=paused==true
  if not s.paused then s.phase=s.phase+1;s.notified=false;s.snoozedUntil=nil end
  return true
end
local function Combat()
  if InCombatLockdown then local ok,value=pcall(InCombatLockdown);if not ok or value then return true end end
  if UnitAffectingCombat then local ok,value=pcall(UnitAffectingCombat,'player');if not ok or value then return true end end
  return false
end
local policy=ns.NotificationPolicyDetails
ns.NotificationPolicyDetails=function(category,key,kind)
  local result=policy(category,key,kind)
  if result.policy=='off' or category~='reload' then return result end
  local snapshot=ns.ReloadAdviceSnapshot()
  if not snapshot.eligible or snapshot.stage=='idle' then result.policy='off';result.reason='reload-inactive';result.message='No eligible recorded bridge work needs advice.'
  elseif snapshot.paused then result.policy='off';result.reason='reload-paused';result.message='Sync save/reload advice is paused for this session.'
  elseif snapshot.snoozedUntil and snapshot.snoozedUntil>ns.Now() then result.policy='off';result.reason='reload-snoozed';result.message='Sync save/reload advice is snoozed for this session.'
  elseif Combat() then result.policy='digest';result.reason='reload-combat';result.message='Combat is active; existing save/reload advice is retained quietly in Catch-up.' end
  return result
end
function ns.CheckReloadAdvice()
  local snapshot=ns.ReloadAdviceSnapshot()
  if not snapshot.eligible or snapshot.stage=='idle' or snapshot.age<300 or snapshot.notified or snapshot.paused
    or snapshot.snoozedUntil and snapshot.snoozedUntil>ns.Now() or Combat() then return false end
  local decision=ns.NotificationPolicyDetails('reload','current','reloadadvice')
  if decision.policy=='off' or not decision.toastEnabled then return false end
  local s=State();s.notified=true
  local title=snapshot.stage=='save-observed-memory' and 'Save recorded guild updates when convenient' or 'Loaded Discord updates need review'
  ns.QueueCommunityNotice('reload','reloadadvice','current',title,snapshot.detail,snapshot.revision)
  return true
end
ns.On('PLAYER_LOGIN',function()
  local function Tick() ns.CheckReloadAdvice();C_Timer.After(30,Tick) end
  C_Timer.After(30,Tick)
end)
