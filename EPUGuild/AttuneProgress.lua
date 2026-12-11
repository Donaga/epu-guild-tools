-- Explicit read-only compatibility view of Attune 16001-51's current-toon record.
-- This is an inspected private schema, NOT a publisher-supported completion API.
local _,ns=...
local VERSION="16001-51"
local MAX_CHAINS,MAX_STEPS,MAX_ROWS=512,20000,128
local CAUTION="Attune-reported progress may include inferred or manually recorded steps. It is not native quest proof, verified readiness or an EPU override. Read time is not provider freshness."
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Table(v) return Public(v) and type(v)=="table" end
local function Text(v,max)
 return Public(v) and type(v)=="string" and #v>0 and #v<=max and not v:find("[%c|]")
end
local function ID(v) return Text(v,80) and not v:find("%s") end
local function Integer(v,max)
 return Public(v) and type(v)=="number" and v>=0 and v<=max and v%1==0
end
local function Field(t,key) if Table(t) then return rawget(t,key) end end
local function Native(name)
 local addons=rawget(_G,"C_AddOns");local fn=Field(addons,name)
 if fn==nil then fn=rawget(_G,name) end
 return Public(fn) and type(fn)=="function" and fn or nil
end
local function Unknown(reason,version,who,at,state)
 return {state=state or "unknown",reason=reason,source="Attune",version=version,character=who,readAt=at,chains={},evidence="provider-reported",caution=CAUTION}
end
local function Read()
 local at=ns.Now and ns.Now()
 if not Integer(at,1e12) or at==0 then return Unknown("Current read time is unavailable.") end
 local loaded,metadata=Native("IsAddOnLoaded"),Native("GetAddOnMetadata")
 if not loaded or not metadata then return Unknown("Attune load/version APIs are unavailable.",nil,nil,at) end
 local ok,value=pcall(loaded,"Attune")
 if not ok or not Public(value) or type(value)~="boolean" then return Unknown("Attune load status is unavailable.",nil,nil,at) end
 if not value then return Unknown("Attune is not loaded.",nil,nil,at,"missing") end
 local versionOK,version=pcall(metadata,"Attune","Version")
 if not versionOK or not Text(version,40) then return Unknown("Attune version is unavailable.",nil,nil,at) end
 if version~=VERSION then return Unknown("Only inspected Attune 16001-51 progress is supported.",version,nil,at) end
 if type(ns.RegionalNames)~="function" then return Unknown("Current Forever character identity is unavailable.",version,nil,at) end
 local regionalOK,regional=pcall(ns.RegionalNames)
 if not regionalOK or not Public(regional) or regional~=true then return Unknown("This adapter requires the verified Forever first/last-name identity.",version,nil,at) end
 if type(UnitName)~="function" then return Unknown("Current character name API is unavailable.",version,nil,at) end
 local nameOK,first,last=pcall(UnitName,"player")
 if not nameOK or not Text(first,100) or not Public(last) or last~=nil and (type(last)~="string" or #last>100 or last:find("[%c|]")) then return Unknown("Current character identity is unreadable.",version,nil,at) end
 local who=first;if last~=nil and last~="" then who=first.." "..last end
 if not Text(ns.me,201) or who~=ns.me then return Unknown("Attune and EPU current-character identity cannot be matched exactly.",version,nil,at) end
 local factionOK,faction=pcall(UnitFactionGroup,"player")
 local classOK,_,class=pcall(UnitClass,"player")
 if not factionOK or not Text(faction,30) or faction~="Alliance" and faction~="Horde" or not classOK or not Text(class,40) then return Unknown("Current faction/class context is unavailable.",version,who,at) end
 local db,data=rawget(_G,"Attune_DB"),rawget(_G,"Attune_Data")
 local dbVersion=Field(db,"version")
 if not Table(db) or not Public(dbVersion) or dbVersion~=VERSION then return Unknown("Attune's inspected progress schema/version is not ready.",version,who,at) end
 local toons=Field(db,"toons");local toon=Field(toons,who) -- Never enumerate/survey other characters.
 local done,percentages=Field(toon,"done"),Field(toon,"attuned")
 local definitions,steps=Field(data,"attunes"),Field(data,"steps")
 if not Table(toons) or not Table(toon) or not Table(done) or not Table(percentages) or not Table(definitions) or not Table(steps) then return Unknown("Attune current-character progress/definition schema is unavailable.",version,who,at) end
 local selected,allIDs={},{};local count=0
 for _,a in next,definitions do
  count=count+1;if count>MAX_CHAINS then return Unknown("Attune chain definition limit was exceeded.",version,who,at) end
  local id,name,side,required=Field(a,"ID"),Field(a,"NAME"),Field(a,"FACTION"),Field(a,"CLASS")
  if not ID(id) or not Text(name,240) or not Text(side,30) or not Public(required) or required~=nil and required~="" and not Text(required,40) then return Unknown("Attune chain definition schema is unsupported or unreadable.",version,who,at) end
  if allIDs[id] then return Unknown("Attune chain identities are ambiguous.",version,who,at) end;allIDs[id]=true
  if side~="Alliance" and side~="Horde" and side~="Both" then return Unknown("Attune faction definition is unsupported.",version,who,at) end
  if (side==faction or side=="Both") and (required==nil or required=="" or required==class) then
   local percent=Field(percentages,id)
   if not Public(percent) then return Unknown("Attune percentage is unsupported or unreadable.",version,who,at) end
   if percent~=nil then
    if not Integer(percent,100) then return Unknown("Attune percentage is unsupported or unreadable.",version,who,at) end
    selected[id]={id=id,name=name,percent=percent,completedSteps=0,totalSteps=0,source="Attune",version=version,readAt=at,evidence="provider-reported",countScope="stored-step-marks",reason=CAUTION}
   end
  end
 end
 if count==0 then return Unknown("Attune chain definitions are not initialized.",version,who,at) end
 local keys={};count=0
 for _,s in next,steps do
  count=count+1;if count>MAX_STEPS then return Unknown("Attune step definition limit was exceeded.",version,who,at) end
  local chain=Field(s,"ID_ATTUNE")
  if not ID(chain) then return Unknown("Attune step identity schema is unsupported.",version,who,at) end
  local row=selected[chain]
  if row then
   local step,kind=Field(s,"ID"),Field(s,"TYPE")
   local follow=Field(s,"FOLLOW")
   if not ID(step) or not Text(kind,60) or not Public(follow) or follow~=nil and type(follow)~="boolean" and follow~=0 and follow~=1 then return Unknown("Attune step schema is unsupported or unreadable.",version,who,at) end
   local key=chain.."-"..step
   -- Provider datasets may repeat a step key (including Spacer/Item variants).
   -- Keep the independently stored percentage; no definition wins a tie.
   local previous=keys[key]
   if previous then previous.ambiguousSteps=true;row.ambiguousSteps=true else keys[key]=row end
   for _,field in ipairs({"NORACE","VALIDFROM","VALIDTO"}) do
    local value=Field(s,field)
    if not Public(value) then return Unknown("Attune step context is unreadable.",version,who,at) end
    if value~=nil then
     if field=="NORACE" then
      if type(value)~="string" or #value>200 then return Unknown("Attune race filter schema is unsupported.",version,who,at) end
     elseif type(value)~="number" or value<0 or value>1000000 or value~=value then return Unknown("Attune patch filter schema is unsupported.",version,who,at) end
     row.filtered=true
    end
   end
   local marked=Field(done,key)
   if not Public(marked) or marked~=nil and marked~=false and marked~=true and marked~=1 then return Unknown("Attune stored step mark is unsupported or unreadable.",version,who,at) end
   if kind~="Spacer" and not follow then row.totalSteps=row.totalSteps+1;if marked==true or marked==1 then row.completedSteps=row.completedSteps+1 end end
  end
 end
 if count==0 then return Unknown("Attune step definitions are not initialized.",version,who,at) end
 local rows={}
 for _,row in next,selected do
  if row.ambiguousSteps then
   row.completedSteps=nil;row.totalSteps=nil;row.countScope="unavailable";row.countsUnavailable="duplicate-step-identities"
   row.reason=CAUTION.." Step counts are unavailable because this chain has duplicate step identities; no definition was selected."
  elseif row.filtered then row.completedSteps=nil;row.totalSteps=nil;row.reason=CAUTION.." Step counts are unavailable because provider race/patch filtering was not invoked."
  elseif row.totalSteps==0 then row.completedSteps=nil;row.totalSteps=nil;row.reason=CAUTION.." No countable definition steps were available."
  else row.reason=CAUTION.." Counts are stored non-spacer/non-follow-up marks, not the provider percentage denominator." end
  row.filtered=nil
  rows[#rows+1]=row
 end
 table.sort(rows,function(a,b) if a.percent~=b.percent then return a.percent>b.percent end;if a.name~=b.name then return a.name<b.name end;return a.id<b.id end)
 local truncated=#rows>MAX_ROWS;while #rows>MAX_ROWS do rows[#rows]=nil end
 return {state="available",reason=CAUTION..(truncated and " The bounded display omits additional chains." or #rows==0 and " No matching current-character chain percentage was stored." or ""),source="Attune",version=version,character=who,readAt=at,chains=rows,evidence="provider-reported",caution=CAUTION,truncated=truncated}
end
function ns.ReadAttuneProgress()
 local ok,result=pcall(Read)
 if ok then return result end
 -- Never expose provider exceptions, private values or partial results.
 return Unknown("Attune progress could not be read safely; no provider data was changed.")
end
