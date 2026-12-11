-- Private native reputation snapshots and observed changes. No faction pane mutations.
local _,ns=...
local MIN={-42000,-6000,-3000,0,3000,9000,21000,42000}
local LABELS={"Hated","Hostile","Unfriendly","Neutral","Friendly","Honored","Revered","Exalted"}
local MAX_ROWS,MAX_CALLS=512,1000
ns.ReputationTrackerLimits={rows=MAX_ROWS,nativeCalls=MAX_CALLS,dailyExpiry=false,schema=1}
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Num(v,max) return Public(v) and type(v)=="number" and v==v and v>=-(max or 1e9) and v<=(max or 1e9) end
local function Int(v,max) return Num(v,max) and v>=0 and v%1==0 end
local function ID(v) return Int(v,1e9) and v>0 end
local function Text(v,max) return Public(v) and type(v)=="string" and #v<=max and not v:find("[%c|]") end
local function Table(v) return Public(v) and type(v)=="table" end
local function Field(t,k) if Table(t) then return rawget(t,k) end end
local function Bool(v) return Public(v) and (v==nil or type(v)=="boolean") end
local function Now() local n=ns.Now and ns.Now();return Int(n,1e12) and n or nil end
local function Mono() local n=GetTime and GetTime();return Num(n,1e12) and n>=0 and n or nil end
local function Day(t,offset)
 local d=date("*t",t);d.hour,d.min,d.sec,d.isdst=0,0,0,nil;d.day=d.day+(offset or 0)
 local start=time(d);d=date("*t",start);d.day=d.day+1;d.isdst=nil;return start,time(d)
end
local function Scope()
 if type(ns.GetXPHistoryScope)~="function" then return "","Unknown scope",false end
 local ok,key,label,known=pcall(ns.GetXPHistoryScope)
 if not ok or not Text(key,200) or not Text(label,240) or not Public(known) or type(known)~="boolean" then return "","Unknown scope",false end
 return key,label~="" and label or "Unknown scope",known and key~=""
end
local state,pending,active=nil,nil,true
local function Context()
 local key,label,known=Scope();local who=ns.me;local cdb=ns.cdb
 if not Text(who,201) or who=="" or not Table(cdb) then return nil end
 if not state or state.who~=who or state.cdb~=cdb or state.key~=key or state.known~=known then
  state={who=who,cdb=cdb,key=key,label=label,known=known,start=Mono(),baseline={},session={},gaps=0,undated={}};pending=nil
 end
 state.label=label;return state
end
local function CountedMap(map,valid)
 if not Table(map) then return false end
 local n=0;for k,v in next,map do n=n+1;if n>2048 or not ID(k) or not valid(v) then return false end end;return true
end
local function ValidScope(s)
 if not Table(s) or not CountedMap(Field(s,"favorites"),function(v) return Public(v) and type(v)=="boolean" end)
 or not CountedMap(Field(s,"goals"),function(v) return Int(v,8) and v>=4 end)
 or not CountedMap(Field(s,"notes"),function(v) return Text(v,240) end)
 or not CountedMap(Field(s,"categories"),function(v) return Text(v,60) and v:find("%S")~=nil end)
 or not Table(Field(s,"daily")) then return false end
 local days=0
 for day,b in next,s.daily do
  days=days+1;if days>50000 or not Int(day,1e12) or not Table(b) or not Int(Field(b,"finish"),1e12) or b.finish<=day or b.finish-day>90000 or not Table(Field(b,"factions")) then return false end
  local n=0;for id,v in next,b.factions do n=n+1;if n>2048 or not ID(id) or not Table(v) or not Num(Field(v,"gained"),1e15) or v.gained<0 or not Num(Field(v,"lost"),1e15) or v.lost<0 then return false end end
 end
 return true
end
local function Storage(create)
 local s=Context();if not s then return nil,"Character identity is unavailable." end
 if not s.known then return nil,"Region/realm scope is unknown; private history and preferences are not assigned." end
 local db=rawget(s.cdb,"reputationTracker")
 if db~=nil and (not Table(db) or not Public(Field(db,"schema")) or Field(db,"schema")~=1 or not Text(Field(db,"character"),201) or Field(db,"character")~=s.who or not Table(Field(db,"scopes"))) then return nil,"Unknown reputation history format; saved data is preserved read-only." end
 if not db then
  if not create then return nil,"Private reputation history has not been initialized." end
  db={schema=1,character=s.who,scopes={}};s.cdb.reputationTracker=db
 end
 local part=rawget(db.scopes,s.key)
 if part~=nil and not ValidScope(part) then return nil,"Malformed reputation history/preferences; saved data is preserved read-only." end
 if not part and create then part={favorites={},goals={},notes={},categories={},daily={}};db.scopes[s.key]=part end
 if part then return part end;return nil,"Private reputation history has not been initialized."
end
local function Standing(rank)
 local name=_G["FACTION_STANDING_LABEL"..rank]
 return Text(name,100) and name~="" and name or LABELS[rank] or "Unknown standing"
end
local function NativeTable(name) local t=rawget(_G,name);return Table(t) and t or nil end
local function Function(t,key) local f=t and rawget(t,key);return Public(f) and type(f)=="function" and f or nil end
local function Global(name) local f=rawget(_G,name);return Public(f) and type(f)=="function" and f or nil end
local function Probe(fn,id,budget)
 if not fn then return true,nil,false end
 if budget.calls>=MAX_CALLS then return false,nil,true end
 budget.calls=budget.calls+1;local ok,v=pcall(fn,id);return ok and Public(v),v,true
end
local function Standard(row,budget)
 local rank=row.standing
 if not Int(rank,8) or rank<1 or row.minimum~=MIN[rank] then return false,"Native bar is not a verified standard standing." end
 if rank<8 and row.maximum~=MIN[rank+1] or rank==8 and row.maximum~=42000 and row.maximum~=43000 then return false,"Native thresholds are nonstandard; goal projection is unavailable." end
 local rep,gossip=NativeTable("C_Reputation"),NativeTable("C_GossipInfo")
 for _,name in ipairs({"IsFactionParagon","IsMajorFaction"}) do
  local fn=Function(rep,name);local ok,v,present=Probe(fn,row.id,budget)
  if present and (not ok or type(v)~="boolean") then return false,"Special reputation type could not be verified within the native read budget." end
  if present and v then return false,"Paragon/major-faction progression is not projected as a classic goal." end
 end
 local friend=Function(gossip,"GetFriendshipReputation") or Global("GetFriendshipReputation")
 local ok,v,present=Probe(friend,row.id,budget)
 if present then
  if not ok then return false,"Friendship reputation type is unavailable." end
  if v~=nil then
   local id=Table(v) and Field(v,"friendshipFactionID") or v
   if not Int(id,1e9) then return false,"Friendship reputation schema is unknown." end
   if id>0 then return false,"Friendship progression is not projected as a classic goal." end
  end
 end
 return true
end
local function ReadNative()
 local rep=NativeTable("C_Reputation");local num,get=Function(rep,"GetNumFactions"),Function(rep,"GetFactionDataByIndex");local modern=num and get
 if not modern then num,get=Global("GetNumFactions"),Global("GetFactionInfo") end
 if not num or not get then return nil,"Native reputation APIs are unavailable." end
 local ok,n=pcall(num);if not ok or not Int(n,100000) then return nil,"Native faction count is unavailable." end
 local budget={calls=1};local rows,byID={},{};local parent,child=nil,nil;local skipped=0;local limited=false
 for index=1,math.min(n,MAX_ROWS) do
  if budget.calls>=MAX_CALLS then limited=true;break end
  budget.calls=budget.calls+1
  local success,d
  if modern then success,d=pcall(get,index)
  else
   local name,desc,rank,min,max,current,war,toggle,header,collapsed,hasRep,watched,isChild,id
   success,name,desc,rank,min,max,current,war,toggle,header,collapsed,hasRep,watched,isChild,id=pcall(get,index)
   d={name=name,reaction=rank,currentReactionThreshold=min,nextReactionThreshold=max,currentStanding=current,isHeader=header,isCollapsed=collapsed,isHeaderWithRep=hasRep,isWatched=watched,isChild=isChild,factionID=id}
  end
  if not success or not Table(d) then skipped=skipped+1;parent,child=nil,nil
  else
   local name,header,isChild,hasRep=Field(d,"name"),Field(d,"isHeader"),Field(d,"isChild"),Field(d,"isHeaderWithRep")
   if not Text(name,240) or name=="" or not Bool(header) or not Bool(isChild) or not Bool(hasRep) then skipped=skipped+1;parent,child=nil,nil
   else
    if header then if isChild and parent then child=parent.." / "..name else parent=name;child=nil end elseif not isChild then child=nil end
    local category=(isChild and child) or parent or "Uncategorized"
    if not header or hasRep then
     local id,rank,min,max,current=Field(d,"factionID"),Field(d,"reaction"),Field(d,"currentReactionThreshold"),Field(d,"nextReactionThreshold"),Field(d,"currentStanding")
     if not ID(id) then skipped=skipped+1
     else
      local row={id=id,name=name,category=category,nativeCategory=category,isHeader=header==true,isChild=isChild==true,index=index,standing=Int(rank,100) and rank or nil,available=false,standard=false}
      if byID[id] then
       local old=byID[id];old.ambiguous=true;old.available=false;old.standard=false;old.current=nil;old.minimum=nil;old.maximum=nil;old.reason="Duplicate visible faction ID; progress is ambiguous and not tracked."
      else
       byID[id]=row;rows[#rows+1]=row
       if row.standing and row.standing>0 and Num(min) and Num(max) and Num(current) and max>=min and current>=min and current<=max then
        row.minimum,row.maximum,row.current=min,max,current;row.available=true
        row.standard,row.reason=Standard(row,budget)
       else row.reason="Native standing/bar values are unavailable or inconsistent." end
      end
     end
    end
   end
  end
 end
 return rows,nil,{skipped=skipped,truncated=n>MAX_ROWS or limited,reads=budget.calls,api=modern and "C_Reputation.GetFactionDataByIndex" or "GetFactionInfo"}
end
local function Notify() local fn=ns.RefreshReputationUI or ns.ReputationTrackerChanged;if type(fn)=="function" then pcall(fn) end end
local function Refresh()
 local s=Context();if not s then return false,"Current character is unavailable." end
 local rows,reason,meta=ReadNative()
 if not rows then s.rows={};s.available=false;s.reason=reason;s.baseline={};s.gaps=s.gaps+1;Notify();return false,reason end
 local part,privateReason=Storage(true);local now=Now();local day,finish;if now then day,finish=Day(now) end
 local nextBase={}
 for _,row in ipairs(rows) do
  if row.available and row.standard and not row.ambiguous and active then
   local previous=s.baseline[row.id];nextBase[row.id]=row.current
   if previous~=nil then
    local delta=row.current-previous
    if delta~=0 then
     local t=s.session[row.id] or {gained=0,lost=0};s.session[row.id]=t
     local gained,lost=math.max(0,delta),math.max(0,-delta);t.gained=t.gained+gained;t.lost=t.lost+lost
     if part and day then
      local b=part.daily[day];if not b then b={finish=finish,factions={}};part.daily[day]=b end
      local v=b.factions[row.id];if not v then v={gained=0,lost=0};b.factions[row.id]=v end
      v.gained=v.gained+gained;v.lost=v.lost+lost
     elseif not day then s.undated[row.id]=true end
    end
   end
  end
 end
 for id in pairs(s.baseline) do if nextBase[id]==nil then s.gaps=s.gaps+1 end end
 s.baseline=nextBase;s.rows=rows;s.available=true;s.reason=privateReason;s.privateReason=privateReason;s.meta=meta;s.readAt=now;Notify();return true
end
function ns.RefreshReputationTracker()
 local ok,a,b=pcall(Refresh)
 if ok then return a,b end
 local s=Context();if s then s.rows={};s.available=false;s.reason="Native reputation snapshot could not be read safely.";s.baseline={};s.gaps=s.gaps+1 end
 return false,"Native reputation snapshot could not be read safely."
end
local function Totals(part,id,since,untilTime,clockKnown,undated)
 if not part or not clockKnown or undated then return {available=false,clockUnknown=not clockKnown or undated or nil} end
 local out={gained=0,lost=0,net=0,available=true}
 for start,b in next,part.daily do
  local v=b.factions[id]
  if v then
   if start>=untilTime then out.future=true
   elseif b.finish>since and start<untilTime then
    if start<since or b.finish>untilTime then out.available=false;out.coarse=true
    else out.gained=out.gained+v.gained;out.lost=out.lost+v.lost end
   end
  end
 end
 if out.available then out.net=out.gained-out.lost else out.gained=nil;out.lost=nil;out.net=nil end
 return out
end
local function Snapshot(options)
 local s=Context();if not s then return {rows={},categories={},available=false,reason="Current character is unavailable.",coverage="No private history was changed.",scope="Unknown scope"} end
 if not s.rows then ns.RefreshReputationTracker();s=state end
 local part,privateReason=Storage(false);local rows,categories,seen={}, {},{};local future,coarse=false,false;local now=Now();local today,week,month,finish=0,0,0,0
 if now then today,finish=Day(now);week=Day(now,-6);month=Day(now,-29) end
 local elapsed=math.max(0,(s.ended or Mono() or s.start or 0)-(s.start or 0))
 options=Table(options) and options or {};local search=Field(options,"search");search=Text(search,240) and search:lower() or ""
 for _,native in ipairs(s.rows or {}) do
  local row={};for k,v in pairs(native) do row[k]=v end
  row.favorite=part and part.favorites[row.id]==true or false;row.note=part and part.notes[row.id] or "";row.customCategory=part and part.categories[row.id] or nil
  row.category=row.customCategory or row.nativeCategory;row.categoryID=row.category
  if not seen[row.category] then seen[row.category]=true;categories[#categories+1]={id=row.category,label=row.category} end
  row.standingName=row.standing and Standing(row.standing) or "Unknown standing"
  if row.available and not row.ambiguous then
   row.progress=row.current-row.minimum;row.progressMax=row.maximum-row.minimum
   row.maxReached=row.standard and row.standing==8
   row.percent=row.maxReached and 100 or row.progressMax>0 and row.progress*100/row.progressMax or nil
   if row.standard then
    row.remaining=row.standing<8 and math.max(0,row.maximum-row.current) or 0
    row.goalAutomatic=not (part and part.goals[row.id]);row.goalRank=part and part.goals[row.id] or math.min(8,row.standing+1);row.goalName=Standing(row.goalRank);row.goalRemaining=math.max(0,MIN[row.goalRank]-row.current)
   end
  end
  local t=s.session[row.id] or {gained=0,lost=0};local net=t.gained-t.lost
  row.session={gained=t.gained,lost=t.lost,net=net,rate=elapsed>0 and net*3600/elapsed or 0,seconds=elapsed,coverage="Observed net changes this login only."}
  if row.standard and row.goalRemaining and row.goalRemaining>0 and row.session.rate>0 then row.session.eta=row.goalRemaining*3600/row.session.rate end
  row.history={today=Totals(part,row.id,today,finish,now~=nil,s.undated[row.id]),week=Totals(part,row.id,week,finish,now~=nil,s.undated[row.id]),month=Totals(part,row.id,month,finish,now~=nil,s.undated[row.id]),available=part~=nil}
  if row.history.month.future then future=true end
  if row.history.today.coarse or row.history.week.coarse or row.history.month.coarse then coarse=true end
  local category=Field(options,"category");local standing=Field(options,"standing")
  local onlyFavorites,onlyChanged=Field(options,"favoritesOnly"),Field(options,"changedOnly")
  onlyFavorites=Public(onlyFavorites) and onlyFavorites==true;onlyChanged=Public(onlyChanged) and onlyChanged==true
  if (search=="" or row.name:lower():find(search,1,true) or row.category:lower():find(search,1,true) or row.note:lower():find(search,1,true))
   and (not Text(category,240) or category=="" or category==row.category)
   and (not Int(standing,100) or standing==row.standing)
   and (not onlyFavorites or row.favorite)
   and (not onlyChanged or t.gained+t.lost>0) then rows[#rows+1]=row end
 end
 local sort=Field(options,"sort");if not Text(sort,30) then sort="name" end
 table.sort(rows,function(a,b)
  if sort=="category" and a.category~=b.category then return a.category<b.category
  elseif sort=="standing" and (a.standing or 0)~=(b.standing or 0) then return (a.standing or 0)>(b.standing or 0)
  elseif sort=="remaining" and (a.goalRemaining or math.huge)~=(b.goalRemaining or math.huge) then return (a.goalRemaining or math.huge)<(b.goalRemaining or math.huge)
  elseif sort=="gained" and a.session.gained~=b.session.gained then return a.session.gained>b.session.gained end
  if a.name~=b.name then return a.name<b.name end;return a.id<b.id
 end)
 table.sort(categories,function(a,b) return a.label<b.label end)
 local coverage="Visible native factions only; expand game Reputation headers to discover hidden factions. No native groups are changed. Session and 7/30-local-day history contain observed standard cumulative changes only; collapsed/missing/error intervals are not estimated."
 if s.gaps>0 then coverage=coverage.." Unobserved row intervals this login: "..s.gaps.."." end
 if s.meta and (s.meta.skipped>0 or s.meta.truncated) then coverage=coverage.." Some native rows are unavailable or outside bounded reads." end
 if privateReason then coverage=coverage.." "..privateReason end
 if future then coverage=coverage.." Future-dated saved days were excluded from current totals; check the computer clock. They remain preserved." end
 if coarse then coverage=coverage.." Retained daily buckets overlap current local-date boundaries; exact affected totals are unavailable, not split or guessed." end
 if not now then coverage=coverage.." Current date/time is unavailable; daily history totals are unknown and changes cannot be dated." end
 if next(s.undated) then coverage=coverage.." Some observed changes lacked calendar time and were not assigned to daily history." end
 return {rows=rows,categories=categories,available=s.available==true,reason=s.reason,coverage=coverage,scope=s.label,scopeKey=s.key,knownScope=s.known,storageAvailable=part~=nil,clockUncertainty=future or coarse or now==nil,readAt=s.readAt,reads=s.meta and s.meta.reads or 0}
end
function ns.GetReputationTracker(options)
 local ok,result=pcall(Snapshot,options)
 if ok then return result end
 return {rows={},categories={},available=false,reason="Reputation data could not be presented safely; saved data was preserved.",coverage="Unknown data is not interpreted.",scope="Unknown scope"}
end
local function Change(id,field,value)
 if not active then return false,"Reputation session is not active." end
 if not ID(id) then return false,"Choose a valid native faction ID." end
 ns.RefreshReputationTracker();local s=Context();local found
 for _,row in ipairs(s and s.rows or {}) do if row.id==id and row.available and not row.ambiguous then found=row;break end end
 if not found then return false,"Refresh a unique visible native faction before changing its preferences." end
 if field=="goals" and value~=nil and not found.standard then return false,"Goals are available only for verified standard standings." end
 local part,why=Storage(true);if not part then return false,why end
 part[field][id]=value;Notify();return true
end
function ns.SetReputationFavorite(id,value)
 if not Public(value) or type(value)~="boolean" then return false,"Favorite must be true or false." end
 return Change(id,"favorites",value and true or nil)
end
function ns.SetReputationGoal(id,rank)
 if not Public(rank) or rank~=nil and (not Int(rank,8) or rank<4) then return false,"Choose a standard target rank from Neutral through Exalted, or reset to next rank." end
 return Change(id,"goals",rank)
end
local function SaveText(id,field,value,max)
 if not Text(value,max) then return false,"Use plain text within the displayed length limit." end
 value=value:gsub("^%s+",""):gsub("%s+$","");return Change(id,field,value~="" and value or nil)
end
function ns.SetReputationNote(id,text) return SaveText(id,"notes",text,240) end
function ns.SetReputationCategory(id,text) return SaveText(id,"categories",text,60) end
ns.On("UPDATE_FACTION",function()
 local s=Context();if not s or not active or pending or not C_Timer or not C_Timer.After then return end
 local ticket={owner=s};pending=ticket
 C_Timer.After(0.2,function()
  if pending~=ticket then return end;pending=nil
  local current=Context();if active and current==ticket.owner then ns.RefreshReputationTracker() end
 end)
end)
ns.On("PLAYER_LOGIN",function() state=nil;pending=nil;active=true;ns.RefreshReputationTracker() end)
ns.On("PLAYER_LOGOUT",function() if state then state.ended=Mono() end;active=false;pending=nil;if state then state.baseline={} end end)
