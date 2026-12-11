-- Private session-only quest observations. No chain/attunement inference or export.
local _,ns=...
local LIMIT=128
local rows,order={},{}
local owner,character,scope
local bindings=setmetatable({},{__mode='k'})
local status='absent'
local function Public(v) local ok,s=pcall(function()return issecretvalue and issecretvalue(v)end);return ok and not s end
local function ID(v) if Public(v) and type(v)=='number' and v==v and v>=1 and v<=2147483647 and v%1==0 then return v end end
local function Text(v) if Public(v) and type(v)=='string' and #v<=100 then return v end end
local function Scope()
 if Public(ns.GetXPHistoryScope) and type(ns.GetXPHistoryScope)=='function' then local ok,key=pcall(ns.GetXPHistoryScope);if ok then return Text(key) or '' end end
 if type(GetRealmName)=='function' then local ok,key=pcall(GetRealmName);if ok then return Text(key) or '' end end
 return ''
end
local function Context()
 local who=Text(ns.me);local key=Scope();local db=ns.cdb
 if who~=character or db~=owner or key~=scope then rows={};order={};character,owner,scope=who,db,key end
 return who~=nil and type(db)=='table'
end
local function Now() local ok,t=pcall(ns.Now or time);if ok and Public(t) and type(t)=='number' and t==t and t>=0 then return t end end
local function Record(id)
 local r=rows[id];if not r then
  if #order>=LIMIT then rows[table.remove(order,1)]=nil end
  r={id=id,title='Quest '..id};rows[id]=r;order[#order+1]=id
 end
 return r
end
local function NativeAPI()
 if Public(C_QuestLog) and type(C_QuestLog)=='table' and Public(C_QuestLog.IsQuestFlaggedCompleted) and type(C_QuestLog.IsQuestFlaggedCompleted)=='function' then return C_QuestLog.IsQuestFlaggedCompleted end
 if Public(IsQuestFlaggedCompleted) and type(IsQuestFlaggedCompleted)=='function' then return IsQuestFlaggedCompleted end
end
local function Query(r)
 local fn=NativeAPI();r.nativeChecked=false;r.nativeComplete=nil;r.checkedAt=Now()
 if fn then local ok,v=pcall(fn,r.id);if ok and Public(v) and type(v)=='boolean' then r.nativeChecked=true;r.nativeComplete=v end end
end
local function Copy(r)
 local out={};for k,v in pairs(r)do out[k]=v end
 if r.nativeObserved then out.state='complete';out.source='native_event';out.observedAt=r.nativeObserved;out.reason='observed_turn_in'
 elseif r.nativeComplete==true then out.state='complete';out.source='native_query';out.observedAt=r.checkedAt;out.reason='flagged_complete'
 elseif r.providerReported then out.state='reported';out.source='questie_report';out.observedAt=r.providerAt;out.reason='provider_turn_in_not_native'
 elseif r.nativeChecked then out.state='not_flagged';out.source='native_query';out.observedAt=r.checkedAt;out.reason='not_flagged_not_overall_readiness'
 else out.state='unknown';out.source='unavailable';out.reason='native_completion_unavailable' end
 return out
end
function ns.GetQuestEvidence(id)
 if not ID(id) or not Context() then return {id=ID(id),state='unknown',source='unavailable',reason='invalid_id_or_context',nativeChecked=false} end
 local r=Record(id);Query(r);return Copy(r)
end
function ns.GetQuestEvidenceRows()
 if not Context() then return {} end
 local out={};for _,id in ipairs(order)do Query(rows[id]);out[#out+1]=Copy(rows[id])end;return out
end
local function Observe()
 if not Context() then return end
 local ok=pcall(function()
  if not Public(Questie) or type(Questie)~='table' or not Public(Questie.API) or type(Questie.API)~='table' then status='absent';return end
  local api=Questie.API;local b=bindings[api]
  if b then b.who,b.owner,b.scope=character,owner,scope;status=b.status;return end
  local ready=api.isReady;local reg=api.RegisterForQuestUpdates
  local enums=api.Enums;local reasons=Public(enums) and type(enums)=='table' and enums.QuestUpdateTriggerReason
  local turned=Public(reasons) and type(reasons)=='table' and reasons.QUEST_TURNED_IN
  if not Public(reg) or type(reg)~='function' or not ID(turned) or not Public(ready) or type(ready)~='boolean' then status='unsupported';return end
  b={who=character,owner=owner,scope=scope,status='waiting'};bindings[api]=b
  local function Current() Context();return Questie and Questie.API==api and character==b.who and owner==b.owner and scope==b.scope end
  local function Subscribe()
   local success=pcall(function()
    if not Current() or not Public(api.isReady) or api.isReady~=true or b.attempted then return end
    b.attempted=true
    local good=pcall(reg,function(id,_,reason)
     pcall(function()
      if not Current() or not ID(id) or not Public(reason) or reason~=turned then return end
      local r=Record(id);if not r.providerReported then r.providerReported=true;r.providerAt=Now() end
     end)
    end)
    b.status=good and 'observing' or 'failed'
   end)
   if not success then b.status='failed' end;status=b.status
  end
  if ready then Subscribe()
  elseif Public(api.RegisterOnReady) and type(api.RegisterOnReady)=='function' then
   local good=pcall(api.RegisterOnReady,Subscribe);if not good then b.status='failed' end
  else b.status='unsupported' end
  status=b.status
 end)
 if not ok then status='failed' end
end
function ns.GetQuestEvidenceStatus()
 Observe();local version
 pcall(function()
  local meta=Public(C_AddOns) and type(C_AddOns)=='table' and C_AddOns.GetAddOnMetadata or GetAddOnMetadata
  if Public(meta) and type(meta)=='function' then local ok,v=pcall(meta,'Questie','Version');if ok then version=Text(v)end end
 end)
 return {provider='Questie',status=status,version=version,history='session_only_no_historical_lookup',limit=LIMIT}
end
ns.On('QUEST_TURNED_IN',function(id) if Context() and ID(id) then local r=Record(id);r.nativeObserved=r.nativeObserved or Now() end end)
ns.On('PLAYER_LOGIN',Observe)
ns.On('ADDON_LOADED',function(name)if Public(name) and name=='Questie' then Observe()end end)
