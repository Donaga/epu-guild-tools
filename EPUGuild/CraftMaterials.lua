-- Fixed output and ingredients must come from the same crafter/profession scan.
-- Global mats and market aggregates are never evidence for this contract.
local _,ns=...
local MAX=262144
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Text(s,n) return ns.IsReadableString(s) and #s>0 and #s<=n end
local function Integer(n,max) return Public(n) and ns.PositiveInt(n,max) end
local function Clone(t) local out={};for k,v in pairs(t) do out[k]=type(v)=="table" and Clone(v) or v end;return out end
local function ValidContext(c)
  if type(c)~="table" then return false end
  for key in pairs(c) do if key~="api" and key~="version" and key~="build" and key~="interface" and key~="project" then return false end end
  return c.api=="GetBuildInfo" and Text(c.version,40) and Text(c.build,40) and Integer(c.interface,10000000)
    and (c.project==nil or Integer(c.project,1000))
end
function ns.CraftClientContext()
  if type(GetBuildInfo)~="function" then return nil end
  local ok,version,build,_,interface=pcall(GetBuildInfo)
  if not ok or not Public(build) then return nil end
  if type(build)=="number" and Integer(build,1e12) then build=tostring(build) end
  local c={api="GetBuildInfo",version=version,build=build,interface=interface}
  if WOW_PROJECT_ID~=nil then if not Integer(WOW_PROJECT_ID,1000) then return nil end;c.project=WOW_PROJECT_ID end
  return ValidContext(c) and c or nil
end
local function RefreshClientContext() if ns.db then ns.db.gameClientContext=ns.CraftClientContext() end end
ns.On("ADDON_LOADED",function(name) if name=="EPUGuild" then RefreshClientContext() end end)
ns.On("PLAYER_LOGIN",RefreshClientContext)
local function Ingredients(value,flat)
  if type(value)~="table" then return nil end
  local out,count={},0
  if flat then
    if #value<2 or #value>64 or #value%2~=0 then return nil end
    for i=1,#value,2 do
      local id,n=value[i],value[i+1]
      if not Integer(id) or not Integer(n) then return nil end
      local key="item:"..id;out[key]=(out[key] or 0)+n
      if out[key]>1000000 then return nil end
    end
  else
    for key,n in pairs(value) do
      if not Text(key,24) or not key:match("^item:%d+$") or not Integer(tonumber(key:match("%d+"))) or not Integer(n) then return nil end
      count=count+1;if count>32 then return nil end;if "item:"..tonumber(key:match("%d+"))~=key then return nil end
      out[key]=n
    end
    if count==0 then return nil end
  end
  return out
end
local function MaterialRows(value,multiplier)
  local out={};for key,n in pairs(value) do out[#out+1]={id=tonumber(key:match("%d+")),n=n*(multiplier or 1)} end
  table.sort(out,function(a,b) return a.id<b.id end);return out
end
function ns.ObserveCraftOutput(observations,key,minimum,maximum,reagents,source,identity,complete,service)
  if type(observations)~="table" or not Text(key,180) then return end
  if observations[key] then observations[key]={key=key,state="ambiguous",source=source};return end
  local mats=Ingredients(reagents,true)
  local proof={key=key,source=source,state="unknown"}
  if type(identity)=="number" and Integer(identity,100000000) then proof.recipeID=identity elseif Text(identity,160) then proof.name=identity end
  if not complete or not mats then proof.state="options"
  elseif service then proof.state="service";proof.quantity=1;proof.reagents=mats
  elseif Integer(minimum,1000) and Integer(maximum,1000) and minimum==maximum then proof.state="fixed";proof.quantity=minimum;proof.reagents=mats
  elseif Integer(minimum,1000) and Integer(maximum,1000) and maximum>minimum then proof.state="variable";proof.minimum=minimum;proof.maximum=maximum;proof.reagents=mats end
  observations[key]=proof
end
local function HasRecipe(p,key)
  local id=key:match("^item:(%d+)$")
  if id then for _,item in pairs(type(p.items)=="table" and p.items or {}) do if item==tonumber(id) then return true end end
  else local name=key:match("^spell:(.+)$");for _,sp in pairs(type(p.spells)=="table" and p.spells or {}) do if sp==name then return true end end end
  return false
end
local function Proof(proof,key)
  if type(proof)~="table" or proof.key~=key then return nil,"Paired output evidence was not shared; ask the crafter to reopen this profession." end
  if proof.source~="trade" and proof.source~="craft" and proof.source~="modern" then return nil,"Unknown recipe observation source." end
  if proof.state~="fixed" and proof.state~="service" then
    local labels={variable="variable",ambiguous="ambiguous",options="optional ingredient choices",unknown="unknown"}
    return nil,"Recipe output/ingredients are "..(labels[proof.state] or "unknown").."; exact material quantities are unavailable."
  end
  if not (Integer(proof.recipeID,100000000) or Text(proof.name,160)) then return nil,"Observed recipe identity is unavailable." end
  local service=key:match("^spell:")~=nil
  if (proof.state=="service")~=service or not Integer(proof.quantity,1000) or service and proof.quantity~=1 then return nil,"Output units do not match the selected item/service recipe." end
  local mats=Ingredients(proof.reagents)
  if not mats then return nil,"The paired ingredient evidence is incomplete or malformed." end
  return {quantity=proof.quantity,reagents=mats,unit=service and "service applications" or "output items",source=proof.source,name=proof.name,recipeID=proof.recipeID}
end
function ns.VerifiedRecipeOutput(key,crafter)
  if not Text(key,180) or not Text(crafter,80) or ns.Member(crafter)~=crafter then return nil,"Choose a current guild crafter and recipe." end
  local g=ns.G();local record=g and g.recipes and g.recipes[crafter];local found,observedAt,professions
  if ns.Unconf(g,"recipes",crafter) then return nil,"The recipe source is unconfirmed; wait for a direct crafter/officer sync." end
  local currentClient=ns.CraftClientContext()
  for profession,p in pairs(type(record)=="table" and type(record.profs)=="table" and record.profs or {}) do
    if type(p)=="table" and HasRecipe(p,key) then
      if not Text(profession,80) then return nil,"Profession proof identity is malformed." end
      local e=p.outputEvidence
      if type(e)~="table" or e.version~=1 or e.who~=crafter or e.profession~=profession or e.guild~=ns.GuildKey() or e.at~=p.at or not Integer(e.at,1e12) or e.at>ns.Now()+300 or type(e.recipes)~="table" then return nil,"Matching character/profession/guild scan evidence is missing or outdated; ask this crafter to rescan." end
      if not currentClient or not ValidContext(e.client) or ns.Canonical(e.client)~=ns.Canonical(currentClient) then return nil,"Observed client build/interface/project is missing or differs; rescan on the current client." end
      local current,reason=Proof(e.recipes[key],key);if not current then return nil,reason end
      if found and (found.quantity~=current.quantity or ns.Canonical(found.reagents)~=ns.Canonical(current.reagents)) then return nil,"This crafter knows conflicting same-output recipes; select an unambiguous recipe before exact material planning." end
      found=current;observedAt=math.min(observedAt or e.at,e.at);professions=(professions and (professions.." / ") or "")..profession
    end
  end
  if not found then return nil,"This crafter has not shared the selected recipe." end
  found.crafter=crafter;found.profession=professions;found.observedAt=observedAt;found.perCraft=MaterialRows(found.reagents)
  return found
end
function ns.CommonRecipeOutput(key)
  local e=ns.RecipeFor(key);local result,seen=nil,{}
  for _,c in ipairs(e and e.crafters or {}) do if not seen[c.who] then
    seen[c.who]=true;local current,reason=ns.VerifiedRecipeOutput(key,c.who);if not current then return nil,reason end
    if result and (result.quantity~=current.quantity or ns.Canonical(result.reagents)~=ns.Canonical(current.reagents)) then return nil,"Guild recipe sources disagree; choose a specific crafter for exact quantities." end
    result=current
  end end
  return result,result and nil or "No paired recipe observation has been shared."
end
function ns.CraftMaterialPlan(r)
  if type(r)~="table" or not Text(r.key,180) or not Text(r.crafter,80) then return {known=false,reason="Choose a specific crafter/recipe; output quantity is unknown.",materials={}} end
  local outputID=r.key:match("^item:(%d+)$");local service=r.key:match("^spell:(.+)$")
  if outputID and r.item~=tonumber(outputID) or service and (r.item~=nil or r.spell~=service) or not outputID and not service then return {known=false,reason="Request output identity does not match its recipe key.",materials={}} end
  if not Integer(r.qty) then return {known=false,reason="Requested output quantity is invalid.",materials={}} end
  local units=ns.Remaining(r)
  if not Public(units) or type(units)~="number" or units<0 or units>1000000 or units%1~=0 then return {known=false,reason="Remaining output quantity is invalid.",materials={}} end
  local evidence,reason=ns.VerifiedRecipeOutput(r.key,r.crafter)
  if not evidence then return {known=false,reason=reason,units=units,materials={}} end
  local crafts=math.ceil(units/evidence.quantity)
  return {known=true,units=units,unit=evidence.unit,yield=evidence.quantity,crafts=crafts,output=crafts*evidence.quantity,extra=crafts*evidence.quantity-units,
    perCraft=Clone(evidence.perCraft),materials=MaterialRows(evidence.reagents,crafts),crafter=evidence.crafter,profession=evidence.profession,observedAt=evidence.observedAt,source=evidence.source,
    caution="Fresh-craft calculation from observed API base yield (specialization/proc/optional extras are not guaranteed). Existing outputs, materials already supplied and consumption are unknown; confirm with the crafter."}
end
-- Bounds include the ACTUAL serialized D payload, not just the new evidence.
-- Keep all legacy profession fields; omit evidence beyond budget as unknown.
function ns.AddPublishedOutputEvidence(record,newMats)
  local payload={recipes={[ns.me]=record},mats=newMats};local separate=false
  if #("D"..ns.Serialize(payload))>MAX and newMats then payload.mats=nil;separate=true end
  local baseline=#("D"..ns.Serialize(payload));local budget=math.max(0,math.min(8192,MAX-baseline-512));local used,count=0,0;local candidates={};local wanted={}
  for _,r in pairs((ns.G() or {}).requests or {}) do if type(r)=="table" and Public(r.crafter) and r.crafter==ns.me and Text(r.key,180) and ns.IsActiveRequest(r) then wanted[r.key]=true end end
  for profession,p in pairs(record.profs) do
    local localScan=ns.cdb.recipes[profession]
    for key,proof in pairs(localScan and localScan.outputEvidence or {}) do
      if Text(profession,80) and Text(ns.me,80) and Text(ns.GuildKey(),200) and Text(key,180) and HasRecipe(p,key) then candidates[#candidates+1]={profession=profession,key=key,proof=proof,client=localScan.outputClient,wanted=wanted[key]==true} end
    end
  end
  table.sort(candidates,function(a,b) if a.wanted~=b.wanted then return a.wanted end;if a.profession~=b.profession then return a.profession<b.profession end;return a.key<b.key end)
  local added={}
  for _,entry in ipairs(candidates) do
    local p=record.profs[entry.profession];local proof=entry.proof
    -- Only fixed bounded local observation fields enter the shared record.
    if type(proof)=="table" and proof.key==entry.key and Text(proof.state,24) and (proof.source=="trade" or proof.source=="craft" or proof.source=="modern") then
      local clean={key=entry.key,state=proof.state,source=proof.source}
      if Integer(proof.quantity,1000) then clean.quantity=proof.quantity end
      if Integer(proof.minimum,1000) and Integer(proof.maximum,1000) then clean.minimum=proof.minimum;clean.maximum=proof.maximum end
      if Integer(proof.recipeID,100000000) then clean.recipeID=proof.recipeID elseif Text(proof.name,160) then clean.name=proof.name end
      local mats=Ingredients(proof.reagents);if mats then clean.reagents=mats end
      local cost=#ns.Serialize({[entry.key]=clean})+200+#entry.profession+#ns.me+#(ns.GuildKey() or "")
      if count<512 and used+cost<=budget then
        if not p.outputEvidence then p.outputEvidence={version=1,who=ns.me,profession=entry.profession,guild=ns.GuildKey(),at=p.at,client=ValidContext(entry.client) and Clone(entry.client) or nil,recipes={}} end
        p.outputEvidence.recipes[entry.key]=clean;added[#added+1]={p=p,key=entry.key};used=used+cost;count=count+1
      end
    end
  end
  local size=#("D"..ns.Serialize(payload))
  while #added>0 and (size>MAX or size-baseline>8192) do
    local entry=table.remove(added);entry.p.outputEvidence.recipes[entry.key]=nil;if not next(entry.p.outputEvidence.recipes) then entry.p.outputEvidence=nil end
    size=#("D"..ns.Serialize(payload))
  end
  local signatures={};for profession,p in pairs(record.profs) do if p.outputEvidence then signatures[profession]={version=1,who=p.outputEvidence.who,profession=profession,guild=p.outputEvidence.guild,client=p.outputEvidence.client,recipes=p.outputEvidence.recipes} end end
  return payload,separate,ns.Canonical(signatures),size<=MAX
end
