-- Private observed XP. UnitXP is the only amount authority; messages annotate it.
local _,ns=...
local WINDOW,RAW,DAYS,HOUR=3,2000,90,3600
local categories={
 {id="quest",label="Quests",rgb={0.95,0.76,0.31}},
 {id="kill",label="Creature kills",rgb={0.96,0.45,0.35}},
 {id="exploration",label="Exploration",rgb={0.31,0.76,0.97}},
 {id="other",label="Other / unclassified",rgb={0.67,0.67,0.67}},
}
ns.XPHistoryCategories=categories
ns.XPHistoryLimits={entries=RAW,hourlyDays=DAYS,dailyExpiry=false,evidenceSeconds=WINDOW,evidenceLimit=128,schema=1}
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Number(v,max) if Public(v) and type(v)=="number" and v>=0 and v<=(max or 1e12) and v==v then return v end end
local function Integer(v,max) local n=Number(v,max);if n and n%1==0 then return n end end
local function Text(v,max) if Public(v) and type(v)=="string" and #v>0 and #v<=(max or 200) then return v end end
local function Wall() return Integer(ns.Now and ns.Now() or time(),1e12) end
local function Mono() return Number(GetTime and GetTime(),1e12) end
-- Forever has region-wide names and may expose no realm. A reported region
-- is a typed scope, never a guessed assignment of earlier unscoped history.
function ns.GetXPHistoryScope()
 local regional=false;local modeAPI=ns.RegionalNames
 if not Public(modeAPI) or modeAPI~=nil and type(modeAPI)~="function" then return "","Unknown scope",false end
 if type(modeAPI)=="function" then
  local ok,value=pcall(modeAPI)
  if not ok or not Public(value) or type(value)~="boolean" then return "","Unknown scope",false end
  regional=value
 end
 if regional then
  local regionAPI=GetCurrentRegion
  if not Public(regionAPI) or regionAPI~=nil and type(regionAPI)~="function" then return "","Unknown scope",false end
  if type(regionAPI)=="function" then
   local ok,value=pcall(regionAPI);local id=ok and Integer(value,5)
   if id and id>=1 then return "@region:"..id,"Region "..id,true end
   return "","Unknown scope",false
  end
 end
 if type(GetRealmName)=="function" then
  local ok,value=pcall(GetRealmName);local realm=ok and Text(value,200)
  if realm and realm:find("%S") and not realm:find("%c") then return realm,realm,true end
 end
 return "","Unknown scope",false
end
local function Context() local who=Text(ns.me,100);if who then local key=ns.GetXPHistoryScope();return who,key end end
local function DB()
 if type(ns.db)~="table" then return nil,"XP saved data is not ready." end
 local db=ns.db.xpHistory
 if db~=nil and (type(db)~="table" or db.schema~=1) then return nil,"Unsupported XP history format; saved history is preserved read-only." end
 if not db then db={schema=1,entries={},hourly={},daily={},gaps={}};ns.db.xpHistory=db end
 if type(db.entries)~="table" or type(db.hourly)~="table" or type(db.daily)~="table" or type(db.gaps)~="table" then return nil,"Malformed XP history; saved data is preserved read-only." end
 return db
end
local function Day(t)
 local d=date("*t",t);d.hour,d.min,d.sec,d.isdst=0,0,0,nil
 local start=time(d);d=date("*t",start);d.day=d.day+1;d.isdst=nil
 return start,time(d)
end
local function Hour(t)
 local d=date("*t",t);d.min,d.sec=0,0
 local h=time(d);local ds,de=Day(t)
 return math.max(ds,h),math.min(h+HOUR,de),ds,de
end
local function Add(totals,realm,who,cat,n)
 totals[realm]=totals[realm] or {};local chars=totals[realm];chars[who]=chars[who] or {};local cats=chars[who];cats[cat]=(cats[cat] or 0)+n
end
local function Fold(db,e)
 local h,finish,ds,de=Hour(e.t);local b=db.hourly[h]
 if not b then b={finish=finish,dayStart=ds,dayFinish=de,totals={}};db.hourly[h]=b end
 Add(b.totals,e.realm,e.who,e.source,e.xp)
end
local function Maintain(db)
 while #db.entries>RAW do local e=table.remove(db.entries,1);e.pending=nil;Fold(db,e) end
 local cutoff=(Wall() or 0)-DAYS*86400
 for h,b in pairs(db.hourly) do if type(h)=="number" and type(b)=="table" and (b.finish or h+HOUR)<=cutoff then
  local ds,de=b.dayStart,b.dayFinish;if not ds or not de then ds,de=Day(h) end
  local daily=db.daily[ds];if not daily then daily={finish=de,totals={}};db.daily[ds]=daily end
  for realm,chars in pairs(b.totals) do for who,cats in pairs(chars) do for cat,n in pairs(cats) do Add(daily.totals,realm,who,cat,n) end end end
  db.hourly[h]=nil
 end end
end
local baseline,session,gains,evidence,questSeen,lineSeen=nil,nil,{},{},{},{}
local active=false
local overflowUntil=-1
local function Notify() if type(ns.RefreshXPHistory)=="function" then pcall(ns.RefreshXPHistory) end end
local function ResetRuntime() if DB() then for _,g in ipairs(gains) do g.row.pending=nil end end;baseline=nil;gains={};evidence={};questSeen={};lineSeen={};overflowUntil=-1 end
local function Gap(reason)
 if not session then return end
 session.gaps=session.gaps+1;session.warning=reason
 local db=DB();local now=Wall();if not db or not now then return end
 local ds,de=Day(now);db.gaps[ds]=db.gaps[ds] or {finish=de,totals={}}
 local totals=db.gaps[ds].totals;totals[session.realm]=totals[session.realm] or {};local chars=totals[session.realm]
 local r=chars[session.who] or {count=0,reasons={}};chars[session.who]=r;r.count=r.count+1;r.reasons[reason]=(r.reasons[reason] or 0)+1
end
local function Read()
 if type(UnitXP)~="function" or type(UnitXPMax)~="function" or type(UnitLevel)~="function" then return end
 local xp,max,level=Integer(UnitXP("player")),Integer(UnitXPMax("player")),Integer(UnitLevel("player"),1000)
 if not xp or not max or not level or level<1 or xp>max then return end
 return {xp=xp,max=max,level=level}
end
local function Current()
 local who,realm=Context();local now=Mono()
 if not who or not now then return false end
 if not session or session.who~=who or session.realm~=realm then
  ResetRuntime();session={who=who,realm=realm,start=now,xp=0,gaps=0};return true
 end
 return true
end
local function Flush()
 local now=Mono();if not now or not Current() then return end
 local db=DB();if not db then ResetRuntime();return end
 local changed=false
 for _,g in ipairs(gains) do if not g.closed and now-g.at>WINDOW then
  changed=true
  local source,conflict=nil,false
  for _,e in ipairs(evidence) do if e.xp==g.row.xp and math.abs(e.at-g.at)<=WINDOW then
   local candidates=0
   for _,other in ipairs(gains) do if other.row.xp==e.xp and math.abs(other.at-e.at)<=WINDOW then candidates=candidates+1 end end
   if candidates~=1 or source and source~=e.source then conflict=true end
   source=source or e.source
  end end
  if g.row.pending and source and not conflict and g.at>overflowUntil then g.row.source=source end
  g.row.pending=nil;g.closed=true
 end end
 local function Keep(list)
  local out={};for _,r in ipairs(list) do if now-r.at<=WINDOW*3 then out[#out+1]=r end end;return out
 end
 gains,evidence=Keep(gains),Keep(evidence)
 for key,t in pairs(questSeen) do if now-t>30 then questSeen[key]=nil end end
 for key,t in pairs(lineSeen) do if now-t>WINDOW*3 then lineSeen[key]=nil end end
 Maintain(db);if changed then Notify() end
end
local timerGeneration,queued=0,false
local function QueueFlush(delay)
 if queued or not C_Timer or not C_Timer.After then return end
 queued=true;local generation=timerGeneration
 C_Timer.After(delay or WINDOW+0.1,function()
  if generation~=timerGeneration then return end
  queued=false;Flush()
  for _,g in ipairs(gains) do if not g.closed then QueueFlush(0.25);break end end
 end)
end
local function Award(n)
 local db=DB();local now,wall=Mono(),Wall();if not db or not now or not wall or not session then return end
 -- Evidence overflow loses attribution, never observed XP totals.
 if #gains>=128 then for _,g in ipairs(gains) do g.row.pending=nil end;gains={};evidence={};overflowUntil=now+WINDOW end
 local row={t=wall,who=session.who,realm=session.realm,xp=n,source="other",pending=true}
 db.entries[#db.entries+1]=row;gains[#gains+1]={at=now,row=row};session.xp=session.xp+n
 Maintain(db);QueueFlush();Notify()
end
local retry=0
local function Capture(unit,deferred)
 if not Public(unit) or unit~=nil and (not Text(unit,30) or unit~="player") then return end
 if not active or not Current() then return end
 local db,why=DB();if not db then baseline=nil;session.warning=why;return end
 local read=Read()
 if not read then if baseline then Gap("XP or level reading unavailable; progress in this interval is unobserved.") end;baseline=nil;return end
 if not baseline then baseline=read;if session.gaps==0 then session.warning=nil end;return end
 if read.level==baseline.level and read.xp<baseline.xp and not deferred and C_Timer and C_Timer.After then
  retry=retry+1;local ticket=retry;local who,realm=session.who,session.realm
  C_Timer.After(0.25,function() if ticket==retry and session and session.who==who and session.realm==realm then Capture("player",true) end end);return
 end
 local delta
 if read.level==baseline.level and read.max==baseline.max and read.xp>=baseline.xp then delta=read.xp-baseline.xp
 elseif read.level==baseline.level+1 and baseline.max>0 then delta=baseline.max-baseline.xp+read.xp
 else Gap("XP baseline changed or multiple levels were crossed; interval XP is unobserved.") end
 baseline=read;retry=retry+1
 if delta and delta>0 then Award(delta) end
end
local function Observe(source,n,key,origin)
 n=Integer(n);local now=Mono();if not n or n<=0 or not now or not active or not Current() or not DB() then return end
 local seen,seconds
 if origin=="quest-event" then seen,seconds=questSeen,30 elseif origin=="line" then seen,seconds=lineSeen,WINDOW*3 end
 if seen and key then
  if seen[key] and now-seen[key]<=seconds then return end
  local count=0;for k,t in pairs(seen) do if now-t>seconds then seen[k]=nil else count=count+1 end end
  if count>=128 then overflowUntil=now+WINDOW;return end
  seen[key]=now
 end
 if #evidence>=128 then evidence={};overflowUntil=now+WINDOW end
 evidence[#evidence+1]={at=now,xp=n,source=source};QueueFlush()
end
-- Compile only native runtime formats. Argument positions survive localization.
-- Unsupported widths/floats/precision/positional inconsistencies are ignored.
local function FormatPattern(fmt,amountArg)
 if not Text(fmt,1200) then return end
 local out,args,index,i={}, {},0,1
 while i<=#fmt do
  local c=fmt:sub(i,i)
  if c=="%" then
   if fmt:sub(i+1,i+1)=="%" then out[#out+1]="%%";i=i+2
   else
    local rest=fmt:sub(i);local full,pos,kind=rest:match("^(%%(%d+)%$([sd]))")
    if not full then full,kind=rest:match("^(%%([sd]))");pos=nil end
    if not full then return end
    index=index+1;args[index]=pos and tonumber(pos) or index
    out[#out+1]=kind=="d" and "(%d+)" or "(.-)";i=i+#full
   end
  else out[#out+1]=c:gsub("([%^%$%(%)%%%.%[%]%*%+%-%?])","%%%1");i=i+1 end
 end
 local capture
 for k,v in ipairs(args) do if v==amountArg then if capture then return end;capture=k end end
 if capture then return "^"..table.concat(out).."$",capture end
end
local killFormats={"COMBATLOG_XPGAIN_FIRSTPERSON","COMBATLOG_XPGAIN_FIRSTPERSON_GROUP","COMBATLOG_XPGAIN_FIRSTPERSON_RAID",
 "COMBATLOG_XPGAIN_EXHAUSTION1","COMBATLOG_XPGAIN_EXHAUSTION1_GROUP","COMBATLOG_XPGAIN_EXHAUSTION1_RAID",
 "COMBATLOG_XPGAIN_EXHAUSTION2","COMBATLOG_XPGAIN_EXHAUSTION2_GROUP","COMBATLOG_XPGAIN_EXHAUSTION2_RAID",
 "COMBATLOG_XPGAIN_EXHAUSTION4","COMBATLOG_XPGAIN_EXHAUSTION4_GROUP","COMBATLOG_XPGAIN_EXHAUSTION4_RAID",
 "COMBATLOG_XPGAIN_EXHAUSTION5","COMBATLOG_XPGAIN_EXHAUSTION5_GROUP","COMBATLOG_XPGAIN_EXHAUSTION5_RAID"}
local function Parsed(msg,formats,arg)
 if not Text(msg,2000) then return end
 local found
 for _,name in ipairs(formats) do local pattern,capture=FormatPattern(_G[name],arg)
  if pattern then local values={msg:match(pattern)};local n=Integer(tonumber(values[capture]))
   if n then if found and found~=n then return end;found=n end
  end
 end
 return found
end
local function Chat(msg,kind,line)
 if not Text(msg,2000) then return end
 local matches={}
 local function Match(source,formats,arg)
  local amount=Parsed(msg,formats,arg);if amount then matches[#matches+1]={source=source,amount=amount} end
 end
 if kind=="combat" then Match("kill",killFormats,2) end
 Match("quest",{"ERR_QUEST_REWARD_EXP_I"},1)
 Match("exploration",{"ERR_ZONE_EXPLORED_XP"},2)
 -- A modified/ambiguous set of globals must not choose the first taxonomy.
 if #matches~=1 then return end
 Observe(matches[1].source,matches[1].amount,Integer(line) and tostring(line) or nil,"line")
end
ns.On("PLAYER_LOGIN",function()
 timerGeneration=timerGeneration+1;queued=false;ResetRuntime();session=nil;active=true;Current();baseline=Read();local db=DB();if db then for _,e in ipairs(db.entries) do e.pending=nil end;Maintain(db) end;Notify()
end)
ns.On("PLAYER_ENTERING_WORLD",function() Capture("player") end)
ns.On("PLAYER_XP_UPDATE",function(unit) Capture(unit) end)
ns.On("PLAYER_LEVEL_UP",function() if C_Timer and C_Timer.After then C_Timer.After(0.1,function() Capture("player") end) end end)
ns.On("QUEST_TURNED_IN",function(id,xp) local q=Integer(id);if q and q>0 then Observe("quest",xp,tostring(q),"quest-event") end end)
ns.On("CHAT_MSG_COMBAT_XP_GAIN",function(msg,...) local args={...};Chat(msg,"combat",args[10]) end)
ns.On("CHAT_MSG_SYSTEM",function(msg,...) local args={...};Chat(msg,"system",args[10]) end)
ns.On("UI_INFO_MESSAGE",function(_,msg) Chat(msg,"system") end)
ns.On("PLAYER_LOGOUT",function() Capture("player");if DB() then for _,g in ipairs(gains) do g.row.pending=nil end end;if session then session.ended=Mono() end;active=false;timerGeneration=timerGeneration+1;queued=false;ResetRuntime() end)
local function Empty()
 local out={};for _,c in ipairs(categories) do out[c.id]=0 end;return out
end
local function Summary(since,untilTime,thisChar,scopeOverride)
 local result={total=0,bySource=Empty(),coarse=false,unobserved=0};local db,why=DB()
 if not db then result.available=false;result.coverage=why;return result end
 Flush();Maintain(db)
 since=Number(since) or 0;untilTime=Number(untilTime) or 1e12
 local who,realm=Context();if scopeOverride~=nil then realm=scopeOverride end;realm=realm or "";thisChar=thisChar~=false
 local function Relevant(r,w) return r==realm and (not thisChar or w==who) end
 local function Include(totals)
  for r,chars in pairs(totals) do for w,cats in pairs(chars) do if Relevant(r,w) then
   for cat,n in pairs(cats) do local key=result.bySource[cat] and cat or "other";result.bySource[key]=result.bySource[key]+n;result.total=result.total+n end
  end end end
 end
 for _,e in ipairs(db.entries) do if e.t>=since and e.t<untilTime and Relevant(e.realm,e.who) then result.total=result.total+e.xp;result.bySource[e.source]=(result.bySource[e.source] or 0)+e.xp;if e.pending then result.pending=true end end end
 for h,b in pairs(db.hourly) do if h<untilTime and b.finish>since then Include(b.totals);if since>h or untilTime<b.finish then result.coarse=true end end end
 for ds,b in pairs(db.daily) do if ds<untilTime and b.finish>since then Include(b.totals);result.coarse=true;if since>ds or untilTime<b.finish then result.partialDaily=true end end end
 for ds,b in pairs(db.gaps) do if ds<untilTime and b.finish>since then for r,chars in pairs(b.totals) do for w,v in pairs(chars) do if Relevant(r,w) then result.unobserved=result.unobserved+v.count end end end end end
 result.coverage=result.partialDaily and "Daily summaries overlap this range; exact sub-day XP is unavailable." or result.coarse and "Includes retained summaries; raw award timestamps are unavailable for archived XP." or "Observed UnitXP gains only; unclassified XP has no proven source."
 if result.unobserved>0 then result.coverage=result.coverage.." Unobserved baseline intervals: "..result.unobserved.."." end
 if realm=="" then
  result.coverage=result.coverage..(scopeOverride=="" and " Unscoped history only: region/realm identity was not observed; these gains stay separate." or " Region/realm scope is unknown; only separate unscoped history is shown.")
 end
 if result.pending then result.coverage=result.coverage.." Source evidence may reconcile for up to 3 seconds." end
 return result
end
function ns.GetXPSummary(since,untilTime,thisChar) return Summary(since,untilTime,thisChar) end
function ns.GetXPUnscopedSummary(since,untilTime,thisChar) return Summary(since,untilTime,thisChar,"") end
function ns.GetXPSession()
 Current();local s=session;local out={xp=s and s.xp or 0,seconds=0,rate=0,coverage="Current login's observed XP only."}
 if s then out.seconds=math.max(0,(s.ended or Mono() or s.start)-s.start);out.rate=out.seconds>0 and out.xp*3600/out.seconds or 0
  if s.gaps>0 or s.warning then out.coverage=s.warning or "Some XP intervals are unobserved.";out.warning=out.coverage end
 end
 if not baseline then out.warning=out.warning or "XP baseline is unavailable; unobserved progress is not estimated.";out.coverage=out.warning end
 local read=Read();if read and read.max>0 then out.remaining=read.max-read.xp;if out.rate>0 then out.eta=out.remaining*3600/out.rate end end
 local db,why=DB();if not db then out.coverage=why;out.warning=why;out.remaining=nil;out.eta=nil end
 return out
end
local function CivilDay(d)
 local y,m=d.year,d.month;if m<=2 then y=y-1 end
 local era=math.floor(y/400);local year=y-era*400;local month=m+(m>2 and -3 or 9)
 return era*146097+year*365+math.floor(year/4)-math.floor(year/100)+math.floor((153*month+2)/5)+d.day-1
end
function ns.GetXPTrend(period,page,thisChar)
 period=Text(period,10);period=(period=="day" or period=="week" or period=="month") and period or "day"
 local db,why=DB();if db then Flush();Maintain(db) end
 local now=Wall() or time();local earliest=now;local who,realm=Context();realm=realm or ""
 local function HasRelevant(totals)
  local chars=totals[realm];if type(chars)~="table" then return false end
  return thisChar==false and next(chars)~=nil or chars[who]~=nil
 end
 if db then
  for _,e in ipairs(db.entries) do if e.realm==realm and (thisChar==false or e.who==who) then earliest=math.min(earliest,e.t) end end
  for h,b in pairs(db.hourly) do if HasRelevant(b.totals) then earliest=math.min(earliest,h) end end
  for ds,b in pairs(db.daily) do if HasRelevant(b.totals) then earliest=math.min(earliest,ds) end end
  for ds,b in pairs(db.gaps) do if HasRelevant(b.totals) then earliest=math.min(earliest,ds) end end
 end
 local d,first=date("*t",now),date("*t",earliest);local maxPage
 if period=="month" then maxPage=(d.year-first.year)*12+d.month-first.month
 elseif period=="week" then maxPage=math.floor((CivilDay(d)-((d.wday+5)%7)-CivilDay(first)+((first.wday+5)%7))/7)
 else maxPage=CivilDay(d)-CivilDay(first) end
 page=math.min(Integer(page,1e12) or 0,math.max(0,maxPage));d.hour,d.min,d.sec,d.isdst=0,0,0,nil
 if period=="month" then d.day=1;d.month=d.month-page
 elseif period=="week" then d.day=d.day-((d.wday+5)%7)-page*7
 else d.day=d.day-page end
 local start=time(d);local stop=date("*t",start);stop.isdst=nil
 if period=="month" then stop.month=stop.month+1 elseif period=="week" then stop.day=stop.day+7 else stop.day=stop.day+1 end
 local finish=time(stop);local result={start=start,finish=finish,page=page,canNewer=page>0,canOlder=page<maxPage,buckets={},coarse=false,period=period}
 if not db then result.coverage=why;return result end
 local summary=ns.GetXPSummary(start,finish,thisChar);result.coverage=summary.coverage;result.coarse=summary.coarse
 local cursor=start
 while cursor<finish and #result.buckets<32 do
  local nextTime
  if period=="day" then nextTime=math.min(finish,cursor+HOUR)
  else local nextDay=date("*t",cursor);nextDay.day=nextDay.day+1;nextDay.isdst=nil;nextTime=time(nextDay) end
  if nextTime<=cursor then break end
  local s=ns.GetXPSummary(cursor,nextTime,thisChar);local b={start=cursor,finish=nextTime,label=date(period=="day" and "%H:%M" or "%d %b",cursor),total=s.total,bySource=s.bySource,coarse=s.coarse,available=true}
  if s.partialDaily then b.total=nil;b.bySource=Empty();b.available=false;b.coarse=true end
  result.buckets[#result.buckets+1]=b;cursor=nextTime
 end
 return result
end
