local ADDON, ns = ...
local openTrainer=false
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Number(v,lo,hi)
  return Public(v) and type(v)=='number' and v==v and v>=lo and v<=hi and v%1==0 and v or nil
end
local function Text(v)
  return Public(v) and type(v)=='string' and #v>0 and #v<=200 and not v:find('[%c|]') and v or nil
end
local function Call(fn,...)
  if type(fn)~='function' then return end
  local r={pcall(fn,...)}
  if r[1] then return unpack(r,2) end
end
-- Register trusted descriptions once; discovery never invokes the optional addon.
local wtRegistry
if type(ns.RegisterOptionalAddonCapability)=='function' and type(ns.CallOptionalAddon)=='function' then
  wtRegistry={}
  for _,spec in ipairs({{'ready','IsReady','boolean'},{'spells','GetSpells','table'},{'source','GetSource','table'}}) do
    local id='training.wt.'..spec[1]
    wtRegistry[spec[1]]=ns.RegisterOptionalAddonCapability({id=id,addon='WhatsTraining',path={'WT_API',spec[2]},returns=spec[3],contractVersion=1})==true
  end
end
local function ReadWT(key,fn,...)
  if wtRegistry then
    if not wtRegistry[key] then return false end
    return ns.CallOptionalAddon('training.wt.'..key,...)
  end
  -- Standalone older EPU base: preserve the same protected explicit read.
  return pcall(fn,...)
end
local function Store(create)
  if not ns.cdb then return end
  local s=ns.cdb.trainingPlanner
  if s==nil and create then s={v=1,native={},wt={},selected={}};ns.cdb.trainingPlanner=s end
  if type(s)=='table' and s.v==1 and type(s.native)=='table' and type(s.wt)=='table' and type(s.selected)=='table' then return s end
end
local function Known(id,s)
  local bank=Enum and Enum.SpellBookSpellBank and Enum.SpellBookSpellBank.Player
  local known
  if bank~=nil then known=Call(C_SpellBook and C_SpellBook.IsSpellKnown,id,bank) end
  if Public(known) and known==true then return true end
  local a,b=s and s.native[id],s and s.wt[id]
  if a and a.observedStatus=='used' or b and b.sourceKnown then return true end
  if Public(known) and known==false then return false end
end
local function AddQuote(rows,q)
  local old=rows[q.id]
  if old then
    if old.cost~=q.cost then q.cost=nil;q.ambiguous=true end
    if old.observedStatus=='used' then q.observedStatus='used' end
    q.ambiguous=q.ambiguous or old.ambiguous
    q.sourceKnown=q.sourceKnown or old.sourceKnown
  end
  rows[q.id]=q
end
function ns.TrainingTrainerOpen() return openTrainer end

-- Exact Forever trainer contract observed in upstream Forever/Trainer.lua.
function ns.CaptureTrainingQuotes()
  if not openTrainer then return false,'Open a trainer window before capturing its visible quotes.' end
  local kind=Call(C_Trainer and C_Trainer.GetTrainerType)
  local general=Enum and Enum.TrainerType and Enum.TrainerType.General
  if not Public(kind) or general==nil or kind~=general then return false,'Supported general trainer type is unconfirmed; pet training is not included.' end
  local count=Number(Call(GetNumTrainerServices),1,2000)
  if not count or type(GetTrainerServiceInfo)~='function' or type(GetTrainerServiceCost)~='function' then
    return false,'Trainer rows or their read APIs are unavailable. Keep the trainer open and try again.'
  end
  local rows,unknown={},0
  local ok=pcall(function()
    for index=1,count do
      local name,status,_,_,rank=GetTrainerServiceInfo(index)
      name,status=Text(name),Text(status)
      if name then
        local cost=Number(Call(GetTrainerServiceCost,index),0,1000000000000)
        local tip=Call(C_TooltipInfo and C_TooltipInfo.GetTrainerService,index)
        local spellType=Enum and Enum.TooltipDataType and Enum.TooltipDataType.Spell
        local id=Public(tip) and type(tip)=='table' and Public(tip.type) and spellType~=nil and tip.type==spellType and Number(tip.id,1,1000000000)
        if id then
          AddQuote(rows,{id=id,name=name,rank=Text(rank) or (Number(rank,0,1000) and tostring(rank)) or '',cost=cost,
            observedStatus=status=='available' and 'available' or status=='unavailable' and 'blocked' or status=='used' and 'used' or 'unknown',
            source='native',at=ns.Now()})
        else unknown=unknown+1 end
      else unknown=unknown+1 end
    end
  end)
  if not ok then return false,'The trainer read failed safely; previous personal quotes were kept.' end
  local s=Store(true)
  if not s then return false,'Personal planner storage is unavailable or an unsupported version. Keep saved data and ask for help.' end
  for id,q in pairs(rows) do s.native[id]=q end
  s.unidentified=unknown;s.nativeReadAt=ns.Now()
  return true,'Captured visible trainer rows. Filters can hide other services; this is not a complete trainer catalog.'
end

-- WT_API v1 is read-only and explicitly checked. No private wt tables or callbacks.
function ns.ImportTrainingEstimates()
  local api=WT_API
  local compatible,shape=pcall(function()
    return Public(api) and type(api)=='table' and Public(api.version) and api.version==1 and type(api.IsReady)=='function'
      and type(api.GetSpells)=='function' and type(api.GetSource)=='function' and type(api.Status)=='table'
  end)
  if not compatible or not shape then
    return false,"What's Training WT_API v1 is unavailable/incompatible. Native quotes work independently."
  end
  local readyOK,ready=ReadWT('ready',api.IsReady)
  if not readyOK or not Public(ready) or ready~=true then return false,"What's Training is not ready; wait for its data and try again." end
  local rows,unsupported={},0
  local ok=pcall(function()
    local readOK,list=ReadWT('spells',api.GetSpells);assert(readOK);assert(Public(list) and type(list)=='table' and #list<=2000)
    local skipped={};for _,key in ipairs({'PET','KNOWN_PET','IGNORED_PET','IGNORED','WEAPON_IGNORED'}) do local v=Text(api.Status[key]);if v then skipped[v]=true end end
    local known={};for _,key in ipairs({'KNOWN','WEAPON_KNOWN'}) do local v=Text(api.Status[key]);if v then known[v]=true end end
    assert(Text(api.Status.KNOWN) and Text(api.Status.AVAILABLE))
    for _,record in ipairs(list) do
      local id=Public(record) and type(record)=='table' and Number(record.id,1,1000000000)
      if id and not skipped[Text(record.status)] and Public(record.quest) and Public(record.isItem) and record.quest~=true and record.isItem~=true then
        local sourceOK,source=ReadWT('source',api.GetSource,id);assert(sourceOK)
        if Public(source) and type(source)=='table' and (Text(source.kind)=='trainer' or Text(source.kind)=='weaponMaster') then
          local status=Text(record.status)
          local cost=Number(record.cost,0,1000000000000)
          local sourceCost=Number(source.cost,0,1000000000000)
          if cost~=sourceCost then cost=nil end
          AddQuote(rows,{id=id,name=Text(record.name) or ('Spell '..id),rank=Text(record.subText) or '',cost=cost,
            sourceKnown=known[status]==true,observedStatus=(status==Text(api.Status.AVAILABLE) or status==Text(api.Status.WEAPON_AVAILABLE)) and 'available' or 'unknown',
            level=Number(record.level,1,1000),source='wt',sourceActive=true,at=ns.Now()})
        else unsupported=unsupported+1 end
      else unsupported=unsupported+1 end
    end
  end)
  if not ok then return false,"What's Training returned incompatible data; previous personal quotes were kept." end
  local s=Store(true)
  if not s then return false,'Personal planner storage is unavailable or an unsupported version.' end
  for _,q in pairs(s.wt) do q.sourceActive=false end
  for id,q in pairs(rows) do s.wt[id]=q end
  s.wtReadAt=ns.Now();s.wtUnsupported=unsupported
  return true,"Read WT_API v1 player estimates. Prices use its selected faction; underlying source-data age is unknown."
end

function ns.SelectTrainingQuote(id,on)
  id=Number(id,1,1000000000)
  local s=Store(false)
  if not id or not s or not(s.native[id] or s.wt[id]) then return false end
  if on and Known(id,s)==true then return false end
  s.selected[id]=on and true or nil
  return true
end
function ns.SetTrainingPlanCap(copper)
  local s=Store(true);if not s then return false end
  if copper~=nil and not Number(copper,0,1000000000000) then return false end
  s.cap=copper;return true
end
function ns.ClearTrainingSelections()
  local s=Store(false);if s then s.selected={} end
end
function ns.TrainingPlanSummary(now)
  now=Number(now,1,5000000000) or ns.Now()
  local s=Store(false)
  local out={rows={},quotedSubtotal=0,selected=0,excludedKnown=0,unknownCost=0,unknownKnowledge=0,requirementsUnconfirmed=0,
    unidentified=s and s.unidentified or 0,cap=s and s.cap or nil,storageUnavailable=ns.cdb and ns.cdb.trainingPlanner~=nil and not s or false}
  local ids={};for id in pairs(s and s.native or {}) do ids[id]=true end;for id in pairs(s and s.wt or {}) do ids[id]=true end
  for id in pairs(ids) do
    local q=s.native[id] or s.wt[id]
    local known=Known(id,s)
    local selected=s.selected[id]==true
    local active=q.source~='wt' or q.sourceActive~=false
    local cost=active and Number(q.cost,0,1000000000000) or nil
    local at=Number(q.at,1,5000000000)
    local row={id=id,name=Text(q.name) or ('Spell '..id),rank=Text(q.rank) or '',source=q.source=='native' and 'native' or 'wt',cost=cost,selected=selected,known=known,
      sourceActive=active,status=active and (Text(q.observedStatus) or 'unknown') or 'unknown',level=Number(q.level,1,1000),ambiguous=q.ambiguous==true,
      age=at and at<=now and now-at or nil,at=at}
    if selected then
      out.selected=out.selected+1
      if known==true then out.excludedKnown=out.excludedKnown+1
      else
        if known==nil then out.unknownKnowledge=out.unknownKnowledge+1 end
        if cost==nil or row.ambiguous then out.unknownCost=out.unknownCost+1
        elseif known==false then
          if out.quotedSubtotal>9007199254740991-cost then out.unknownCost=out.unknownCost+1
          else out.quotedSubtotal=out.quotedSubtotal+cost end
        end
      end
      if known~=true and row.status~='available' then out.requirementsUnconfirmed=out.requirementsUnconfirmed+1 end
    end
    out.rows[#out.rows+1]=row
  end
  table.sort(out.rows,function(a,b) if a.name~=b.name then return a.name<b.name end;if a.rank~=b.rank then return a.rank<b.rank end;return a.id<b.id end)
  out.complete=out.unknownCost==0 and out.unknownKnowledge==0 and out.requirementsUnconfirmed==0
  out.overCap=out.cap~=nil and out.quotedSubtotal>out.cap
  out.cash=Number(Call(GetMoney),0,1000000000000)
  out.shortfall=out.cash and math.max(0,out.quotedSubtotal-out.cash) or nil
  return out
end

if ns.On then
  ns.On('TRAINER_SHOW',function() openTrainer=true;if ns.RefreshTrainingPlanner then ns.RefreshTrainingPlanner() end end)
  ns.On('TRAINER_CLOSED',function() openTrainer=false;if ns.RefreshTrainingPlanner then ns.RefreshTrainingPlanner() end end)
  ns.On('SPELLS_CHANGED',function() if ns.RefreshTrainingPlanner then ns.RefreshTrainingPlanner() end end)
end
