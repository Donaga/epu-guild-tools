-- Personal actionable work from existing records. Never sends, approves,
-- gathers, trains, crafts, reloads or prepares mail from a dashboard action.
local _,ns=...
local issued=setmetatable({},{__mode="k"})
local function Public(value) return not (issecretvalue and issecretvalue(value)) end
local function Number(value) return Public(value) and type(value)=="number" and value==value and value~=math.huge and value~=-math.huge end
local function Text(value) return ns.IsReadableString(value) end
local function Age(at)
  if not Number(at) or at<=0 then return "age unknown" end
  local seconds=math.max(0,math.floor(ns.Now()-at))
  if seconds<60 then return seconds.."s ago" end
  if seconds<3600 then return math.floor(seconds/60).."m ago" end
  return math.floor(seconds/3600).."h ago"
end
local function Card(id,title,why,evidence,priority,at,facts,action,key)
  return {id=id,title=title,why=why,evidence=evidence,priority=priority,at=Number(at) and at or 0,
    fingerprint=ns.Canonical(facts),action=action,key=key}
end
local function SupportedDungeon(event)
  for _,d in ipairs(ns.DUNGEON_READINESS or {}) do
    local name=event.dungeon or event.title
    if name==d.id or name==d.name or name==d.name:gsub(" %(Forever%)","") then return true end
  end
end
local function Build()
  local cards={};local stockEvidence={};local g=ns.G();local me=ns.me
  if not g or not Text(me) or not ns.cdb or not ns.Member(me) then return cards end
  local manager=ns.IsBankTrusted(me)==true
  for id,r in pairs(g.requests or {}) do
    if type(r)=="table" then
    local mine=r.who==me;local recipient=(r.to or r.who)==me;local craft=r.crafter==me
    local bank=manager and not r.crafter
    local remaining=ns.Remaining(r)
    if Text(id) and ns.IsActiveRequest(r) and Number(remaining) and remaining>0 and (mine or recipient or craft or bank) then
      local why,title,priority
      if craft then why="You are the requested crafter. Review the request before accepting or delivering.";title="Craft request: ";priority=2
      elseif mine then why="You requested this; "..remaining.." remaining ("..r.status..").";title="Your request: ";priority=1
      elseif recipient then why="This character is the recipient; "..remaining.." remaining ("..r.status..").";title="For this character: ";priority=1
      else why="You currently manage bank requests; "..remaining.." remaining ("..r.status..").";title="Bank review: ";priority=3 end
      local evidence="Recorded request updated "..Age(r.u or r.t).."."
      if r.item and ns.BankStockEvidence then
        local rows=stockEvidence[r.item]
        if not rows then rows=ns.BankStockEvidence(r.item) or {};stockEvidence[r.item]=rows end
        if rows[1] then evidence=evidence.." "..rows[1] end
      end
      cards[#cards+1]=Card("request:"..id,title..ns.RequestName(r,true),why,evidence,priority,r.u or r.t,
        {id=id,status=r.status,remaining=remaining,who=r.who,to=r.to,crafter=r.crafter,item=r.item,spell=r.spell,t=r.t,u=r.u},"request",id)
    end
    end
  end
  for id,event in pairs(g.guildEvents or {}) do
    if type(event)=="table" and Text(id) and Text(event.title) and event.status=="scheduled" and Number(event.starts) and Number(event.ends)
      and event.ends>ns.Now() and event.ends>=event.starts and event.starts>=ns.Now()-86400 and event.starts<=ns.Now()+86400 then
      local own=event.who==me;local response
      for _,r in ipairs(ns.EventResponses(id)) do if r.who==me then response=r;break end end
      if own or response and (response.state=="going" or response.state=="tentative") then
        local why=own and "You organize this upcoming activity." or ("Your current response is "..response.state..".")
        local prep=event.kind=="dungeon" and ns.RunPreparation and SupportedDungeon(event)
        local copy=ns.EventCalendarCopyStatus and ns.EventCalendarCopyStatus(id)
        local evidence="Event record updated "..Age(event.t)..". Starts "..date("%Y-%m-%d %H:%M",event.starts).." local."
        if copy then evidence=evidence.." WoW copy: "..copy.label.." (this client's observation)." end
        if prep then why=why.." Review the existing preparation checklist; readiness is not assumed." end
        cards[#cards+1]=Card("event:"..id,(prep and "Prepare: " or "Upcoming: ")..event.title,why,evidence,2,event.starts,
          {id=id,status=event.status,t=event.t,starts=event.starts,ends=event.ends,organizer=event.who,response=response and {state=response.state,role=response.role,t=response.t,source=response.source}},
          prep and "preparation" or "event",id)
      end
    end
  end
  local materials=ns.cdb.neededMats;local items=type(materials)=="table" and materials.items
  if type(items)=="table" and ns.ShowNeededMats then for id,entry in pairs(items) do
    local quantity=type(entry)=="table" and entry.q;local got=type(entry)=="table" and (entry.got or 0)
    if Number(id) and id>0 and id%1==0 and Number(quantity) and quantity>0 and Number(got) and got>=0 and quantity>got then
      cards[#cards+1]=Card("material:"..id,"Materials: "..ns.ItemName(id,true),"Your tracked target still needs "..(quantity-got)..".",
        "Personal list added "..Age(entry.a).."; progress is gains since adding, not a live bank count.",4,entry.a,
        {item=id,quantity=quantity,got=got,added=entry.a},"materials",id)
    end
  end end
  -- This is a real current action-bar/spellbook comparison, not a guess about
  -- unlearned trainer spells. Intentional downranks are excluded using Scan's kept flag.
  if ns.SpellRanks and ns.SpellRanks.Scan and ns.OpenSpellRanks then
    local ok,rows=pcall(ns.SpellRanks.Scan)
    if ok and type(rows)=="table" then
      local facts={};for _,row in ipairs(rows) do if not row.kept then facts[#facts+1]={slot=row.slot,oldID=row.oldID,newID=row.newID} end end
      if #facts>0 then cards[#cards+1]=Card("training:ranks","After training: spell ranks",#facts.." action-bar button(s) still use an older learned rank.",
        "Action bars and spellbook checked now; this does not claim a trainer has new spells.",4,ns.Now(),facts,"ranks") end
    end
  end
  table.sort(cards,function(a,b)
    if a.priority~=b.priority then return a.priority<b.priority end
    local ae=a.action=="event" or a.action=="preparation";local be=b.action=="event" or b.action=="preparation"
    if ae~=be then return ae end
    if a.at~=b.at then if ae then return a.at<b.at end;return a.at>b.at end
    return a.id<b.id
  end)
  return cards
end
function ns.TodayTasks(limit)
  local all=Build();local rows={};local count=Number(limit) and math.max(1,math.min(24,math.floor(limit))) or 12
  -- Reserve a visible example of each available workflow before filling the
  -- rest. A long request backlog must not hide today's event or personal mats.
  local chosen,seen={},{}
  local function Group(source)
    return (source.action=="event" or source.action=="preparation") and "event" or source.action
  end
  for _,group in ipairs({"request","event","materials","ranks"}) do
    if #chosen<count then for _,source in ipairs(all) do
      if Group(source)==group then chosen[#chosen+1]=source;seen[source.id]=true;break end
    end end
  end
  for _,source in ipairs(all) do if #chosen<count and not seen[source.id] then chosen[#chosen+1]=source;seen[source.id]=true end end
  for _,source in ipairs(chosen) do
    local card={id=source.id,title=source.title,why=source.why,evidence=source.evidence}
    issued[card]={id=source.id,who=ns.me,character=ns.cdb,guild=ns.GuildKey(),fingerprint=source.fingerprint}
    rows[#rows+1]=card
  end
  return rows,#all
end
function ns.OpenTodayTask(card)
  local receipt=type(card)=="table" and issued[card]
  if not receipt or card.id~=receipt.id or receipt.who~=ns.me or receipt.character~=ns.cdb or receipt.guild~=ns.GuildKey() then return false,"Task context changed. Refresh Today." end
  local current
  for _,row in ipairs(Build()) do if row.id==receipt.id then current=row;break end end
  if not current or receipt.fingerprint~=current.fingerprint then return false,"Task resolved or changed. Refresh Today." end
  issued[card]=nil
  if current.action=="materials" then ns.ShowNeededMats()
  elseif current.action=="ranks" then ns.OpenSpellRanks()
  else
    ns.UI:Show()
    if current.action=="request" then ns.UI:SetView("requests");ns.UI:OpenDetails("request",current.key)
    else
      ns.UI.state.activities.kind="events";ns.UI:SetView("activities")
      ns.UI:OpenDetails(current.action=="preparation" and "runprep" or "event",current.key)
    end
  end
  return true
end
