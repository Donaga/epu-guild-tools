-- Private session budgets, not estimated task durations. Navigation only.
local _,ns=...
local issued=setmetatable({},{__mode="k"})
local choices={[20]=true,[45]=true,[90]=true}
local function Number(n) return not (issecretvalue and issecretvalue(n)) and type(n)=="number" and n==n and n>=0 and n<math.huge end
local function Text(s) return ns.IsReadableString(s) end
local function Read(fn,...)
  if type(fn)~="function" then return nil end
  local ok,v=pcall(fn,...);if ok then return v end
end
local function Context()
  local level=Read(UnitLevel,"player");if not Number(level) or level<1 or level>100 then level=nil end
  local zone=Read(GetZoneText);if not Text(zone) or zone=="" then zone=nil end
  local map=Read(C_Map and C_Map.GetBestMapForUnit,"player");if not Number(map) or map<1 then map=nil end
  return {who=ns.me,level=level,zone=zone,map=map,guild=ns.GuildKey()}
end
local function Age(at)
  return Number(at) and at>0 and at<=ns.Now()+300 and (math.floor(math.max(0,ns.Now()-at)/60).."m ago") or "age unknown"
end
function ns.SessionPlanPreferences()
  local p=ns.cdb and ns.cdb.sessionPlan
  return {minutes=type(p)=="table" and p.version==1 and choices[p.minutes] and p.minutes or 45,
    localFirst=not(type(p)=="table" and p.version==1 and p.localFirst==false)}
end
function ns.SetSessionPlanPreferences(minutes,localFirst)
  if not choices[minutes] or type(localFirst)~="boolean" or not ns.cdb then return false end
  local p=ns.cdb.sessionPlan
  if p~=nil and (type(p)~="table" or p.version~=1) then return false end
  ns.cdb.sessionPlan={version=1,minutes=minutes,localFirst=localFirst};return true
end
local function Build(minutes,localFirst)
  local ctx=Context();local now=ns.Now();local finish=now+minutes*60;local candidates={};local g=ns.G()
  local function Add(id,title,why,evidence,facts,action,key,priority,zone,starts)
    local same=ctx.zone and Text(zone) and zone==ctx.zone
    candidates[#candidates+1]={id=id,title=title,why=why,evidence=evidence,
      fingerprint=ns.Canonical(facts),action=action,key=key,priority=priority,locality=same and 0 or 1,starts=starts}
  end
  if not g or not ns.cdb or not Text(ns.me) or not ns.Member(ns.me) then return candidates,ctx end
  local tasks=ns.TodayTasks and ns.TodayTasks(24) or {}
  for _,task in ipairs(tasks) do
    -- Scheduled events receive a bounded-window-specific card below.
    if not task.id:match("^event:") then
      Add("today:"..task.id,task.title,task.why.." Review now; task completion time and travel are unknown.",task.evidence,
        {title=task.title,why=task.why,evidence=task.evidence},"today",task,3)
    end
  end
  for id,r in pairs(g.activityPosts or {}) do
    if type(r)=="table" and Text(id) and Text(r.title) and (r.kind=="help" or r.kind=="dungeon") and Number(r.expires) and ns.ActiveActivity(r)
      and Number(ctx.level) and Number(r.minLevel) and Number(r.maxLevel) and ctx.level>=r.minLevel and ctx.level<=r.maxLevel then
      Add("help:"..id,"Guild help: "..r.title,"Your level is in the author's stated range. Ask whether help is still needed; expiry is not a task duration.",
        "Public activity updated "..Age(r.t)..". "..(ctx.zone and r.zone==ctx.zone and "Same zone label; distance and access unknown." or "Travel time and location access unknown."),
        {who=r.who,title=r.title,zone=r.zone,lo=r.minLevel,hi=r.maxLevel,status=r.status,expires=r.expires,t=r.t},"activity",id,2,r.zone)
    end
  end
  for id,r in pairs(g.guildEvents or {}) do
    if type(r)=="table" and Text(id) and Text(r.title) and r.status=="scheduled" and Number(r.starts) and Number(r.ends)
      and ns.Member(r.who)==r.who and r.ends>now and r.ends>r.starts and r.starts<finish then
      local response;for _,v in ipairs(ns.EventResponses(id)) do if v.who==ns.me then response=v;break end end
      local committed=r.who==ns.me or response and (response.state=="going" or response.state=="tentative")
      local relevant=committed or Number(ctx.level) and Number(r.minLevel) and Number(r.maxLevel) and ctx.level>=r.minLevel and ctx.level<=r.maxLevel
      if relevant and (r.who==ns.me or not response or response.state~="declined") then
        local prep=r.kind=="dungeon" and ns.EventPreparation and ns.EventPreparation(id)
        local supported=prep and prep.supported
        Add("event:"..id,(supported and "Prepare: " or "Upcoming: ")..r.title,
          (committed and "You organize this event or have a current signup. " or "Your level is within the stated range; you have not reserved a place. ")..
          (r.ends>finish and "Scheduled end is outside this session; coordinate partial attendance." or "Scheduled interval overlaps this session; attendance and travel remain unconfirmed."),
          "Event updated "..Age(r.t).."; "..date("%H:%M",r.starts).."–"..date("%H:%M",r.ends).." local. "..(ctx.zone and r.zone==ctx.zone and "Same zone label; distance unknown." or "Travel time unknown."),
          {status=r.status,t=r.t,starts=r.starts,ends=r.ends,zone=r.zone,who=r.who,dungeon=r.dungeon,kind=r.kind,lo=r.minLevel,hi=r.maxLevel,response=response and {state=response.state,t=response.t,role=response.role},supported=supported},
          supported and "runprep" or "event",id,committed and 0 or 1,r.zone,r.starts)
      end
    end
  end
  local s=Read(ns.GatheringSessionSummary)
  if type(s)=="table" and Number(s.item) and Number(ctx.map) and s.map==ctx.map and Number(s.reports) and s.reports>0 and ns.ShowGatheringMarket then
    local profession=ns.GatherItemProfession and ns.GatherItemProfession(s.item)
    local learned
    if profession and C_SkillInfo and C_SkillInfo.GetSkillLineInfoByID then
      local info=Read(C_SkillInfo.GetSkillLineInfoByID,profession)
      if type(info)=="table" and not info.isHeader and Number(info.rank) and info.rank>0 then learned=info.rank end
    end
    if not learned and GetProfessions and GetProfessionInfo then
      local ok,indices=pcall(function() return {GetProfessions()} end)
      if ok then for _,index in pairs(indices) do
        local valid,info=pcall(function() return {GetProfessionInfo(index)} end)
        if valid and info[7]==profession and Number(info[3]) and info[3]>0 then learned=info[3] end
      end end
    end
    if learned then
      Add("gather:"..s.item,"Review measured gathering: "..ns.ItemName(s.item,true),
        "You reported units in a measured session on this map and currently know this profession. Review Market before choosing any route.",
        "Manual session evidence: "..s.reports.." report(s); report time unavailable, age unknown. Historical experience does not prove current nodes, access or future yield.",
        {item=s.item,map=s.map,reports=s.reports,units=s.units,profession=profession,learned=learned},"market",nil,2,ctx.zone)
    end
  end
  if ns.OpenZoneGuide then Add("zone","Explore your zone guide",ctx.zone and "Review nearby options for "..ctx.zone.."; choose a suitable activity yourself." or "Current zone is unknown; choose a zone in the guide.",
    "Guide reference; review age unknown, not a live quest route. Travel and completion times unknown.",{zone=ctx.zone,map=ctx.map,level=ctx.level},"zone",ctx.zone,5,ctx.zone) end
  table.sort(candidates,function(a,b)
    if a.priority==0 or b.priority==0 then if a.priority~=b.priority then return a.priority<b.priority end end
    if localFirst and a.locality~=b.locality then return a.locality<b.locality end
    if a.priority~=b.priority then return a.priority<b.priority end
    if (a.starts or math.huge)~=(b.starts or math.huge) then return (a.starts or math.huge)<(b.starts or math.huge) end
    return a.id<b.id
  end)
  return candidates,ctx
end
function ns.CreateSessionPlan(minutes,localFirst)
  if not choices[minutes] or type(localFirst)~="boolean" then return nil,"Choose 20, 45 or 90 minutes." end
  local candidates,ctx=Build(minutes,localFirst);local now=ns.Now()
  local plan={minutes=minutes,created=now,ends=now+minutes*60,context=ctx,cards={},buffer=5,
    assumptions="Five minutes reserved for your own travel/setup review, not a measured travel estimate. Blocks are planning budgets, not completion estimates or a timetable. Scheduled events take precedence; check their times before starting another block. No XP, gold, availability or node guarantees."}
  local count=math.min(3,#candidates);local remaining=minutes-5
  for i=1,count do
    local c=candidates[i];local budget=i==count and remaining or math.floor(remaining/(count-i+1));remaining=remaining-budget
    local card={id=c.id,title=c.title,why=c.why,evidence=c.evidence,minutes=budget}
    plan.cards[i]=card
    issued[card]={id=c.id,fingerprint=c.fingerprint,ctx=ns.Canonical(ctx),character=ns.cdb,minutes=minutes,localFirst=localFirst,created=now,ends=plan.ends}
  end
  return plan
end
function ns.OpenSessionPlanCard(card)
  local r=type(card)=="table" and issued[card]
  if not r or card.id~=r.id or ns.cdb~=r.character or ns.Now()<r.created or ns.Now()>=math.min(r.ends,r.created+300) then return false,"Plan expired or changed. Refresh your plan." end
  local all,ctx=Build(r.minutes,r.localFirst)
  if ns.Canonical(ctx)~=r.ctx then return false,"Character, zone or level changed. Refresh your plan." end
  for _,c in ipairs(all) do if c.id==r.id and c.fingerprint==r.fingerprint then
    issued[card]=nil
    if c.action=="today" then return ns.OpenTodayTask(c.key)
    elseif c.action=="market" then ns.ShowGatheringMarket()
    elseif c.action=="zone" then ns.OpenZoneGuide(c.key)
    else ns.UI:CloseDetails();ns.UI:Show();ns.UI.state.activities.kind=c.action=="activity" and "all" or "events";ns.UI:SetView("activities");ns.UI:OpenDetails(c.action,c.key) end
    return true
  end end
  return false,"This activity, permission or source changed. Refresh your plan."
end
