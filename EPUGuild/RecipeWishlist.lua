-- Private current-character wishes; output groups never prove missing spells.
local _,ns=...
local AGE=7*86400
local CONTRACT='native-recipe-source-v1'
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Int(v,lo,hi) return Public(v) and type(v)=='number' and v==v and v%1==0 and v>=lo and v<=hi end
local function Text(v,n) return Public(v) and type(v)=='string' and #v<=n and v:find('%S') and not v:find('[%c|]') end
local function Clone(t) local out={} for k,v in pairs(t) do out[k]=type(v)=='table' and Clone(v) or v end return out end
local function Fresh(t) return Int(t,ns.Now()-AGE,ns.Now()+300) end
local function State()
  if not ns.cdb then return end
  ns.cdb.recipeWishlist=ns.cdb.recipeWishlist or {schema=1,entries={}}
  local s=ns.cdb.recipeWishlist
  if s.schema~=1 or type(s.entries)~='table' then return end
  return s
end
local function Player()
  local ok,p=pcall(ns.GuidePlayer)
  return ok and type(p)=='table' and type(p.professions)=='table' and p.professions or {}
end
local function Key(key)
  if not Text(key,120) then return end
  local id=key:match('^item:(%d+)$')
  if id and Int(tonumber(id),1,10000000) and tostring(tonumber(id))==id then return tonumber(id),'item' end
  if key:match('^spell:%S') then return nil,'service' end
end
local function Relevant(e) return type(e)=='table' and ns.GUIDE_PROFESSIONS[e.professionID] and Player()[e.professionID] end
function ns.SaveRecipeWish(key,professionID,note)
  local s=State(); local item,kind=Key(key)
  if not s or not kind or not Int(professionID,1,1000000) or not ns.GUIDE_PROFESSIONS[professionID] or not Player()[professionID] then
    return nil,'Choose an output or service and a currently detected profession.'
  end
  note=note or ''; if not Public(note) or type(note)~='string' or #note>300 or note:find('[%c|]') then return nil,'Use a plain private note of at most 300 characters.' end
  local id=professionID..'/'..key; local e=s.entries[id]
  local count=0 for _ in pairs(s.entries) do count=count+1 end
  if not e and count>=100 then return nil,'Remove a saved wish first (100 maximum).' end
  if e then e.note=note else s.entries[id]={key=key,item=item,kind=kind,professionID=professionID,note=note,added=ns.Now()} end
  return id,'Saved privately for this character.'
end
function ns.RemoveRecipeWish(id)
  local s=State(); if not s or not s.entries[id] then return false end
  s.entries[id]=nil; return true
end
local function Context()
  if type(GetBuildInfo)~='function' or type(GetLocale)~='function' then return end
  local ok,version,build,buildDate,interface=pcall(GetBuildInfo)
  local valid,locale=pcall(GetLocale)
  if not ok or not valid or not Text(version,40) or not Text(build,40) or not Text(buildDate,60)
    or not Int(interface,1,1000000) or not Int(WOW_PROJECT_ID,1,1000) or not Text(locale,12) then return end
  return {version=version,build=build,buildDate=buildDate,interface=interface,project=WOW_PROJECT_ID,locale=locale}
end
local function SameContext(a,b)
  if type(a)~='table' or type(b)~='table' then return false end
  for _,k in ipairs({'version','build','buildDate','interface','project','locale'}) do if a[k]~=b[k] then return false end end
  return true
end
local function Call(t,key,...)
  if type(t[key])~='function' then return end
  local ok,value=pcall(t[key],...); if ok and Public(value) then return value end
end
local function Native(e,recipeID)
  if not Relevant(e) or e.kind~='item' or not Int(recipeID,1,10000000) then return nil,'Exact item recipe mapping required; service sources remain unknown.' end
  local context=Context(); local T=C_TradeSkillUI
  if not context or type(T)~='table' or not ProfessionsFrame or not ProfessionsFrame:IsShown() then return nil,'Open your own profession window; client/build evidence is required.' end
  for _,key in ipairs({'IsTradeSkillLinked','IsTradeSkillGuild','IsTradeSkillGuildMember','IsNPCCrafting'}) do
    if Call(T,key)~=false then return nil,'Own-profession context is unconfirmed or this is a linked/guild/NPC view.' end
  end
  local base=Call(T,'GetBaseProfessionInfo'); local prof=Call(T,'GetProfessionInfoByRecipeID',recipeID)
  if type(base)~='table' or type(prof)~='table' or base.professionID~=e.professionID
    or (prof.parentProfessionID or prof.professionID)~=e.professionID then return nil,'Recipe and open profession must match this character\'s wish.' end
  local info=Call(T,'GetRecipeInfo',recipeID); local sch=Call(T,'GetRecipeSchematic',recipeID,false)
  if type(info)~='table' or type(sch)~='table' or info.recipeID~=recipeID or sch.recipeID~=recipeID
    or sch.outputItemID~=e.item or not Text(info.name,120) or not Public(info.learned) or type(info.learned)~='boolean' then
    return nil,'Native recipe ID/output mapping or learned status is unavailable or mismatched.'
  end
  -- Do not fetch next-rank text and attribute it to this recipe.
  local text=not info.learned and Call(T,'GetRecipeSourceText',recipeID) or nil
  if type(text)=='string' and Public(text) and #text<=2000 then
    text=text:gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r',''):gsub('|H.-|h(.-)|h','%1'):gsub('|T.-|t',''):gsub('|A.-|a',''):gsub('[%c]',' ')
    if not Text(text,2000) then text=nil end
  else text=nil end
  local evidence={schema=1,contract=CONTRACT,recipeID=recipeID,item=e.item,professionID=e.professionID,name=info.name,
    learned=info.learned,sourceText=text,at=ns.Now(),context=context,api='C_TradeSkillUI.GetRecipeSourceText'}
  if Int(sch.quantityMin,1,1000) and Int(sch.quantityMax,sch.quantityMin,1000) then evidence.minimum=sch.quantityMin; evidence.maximum=sch.quantityMax end
  return evidence
end
function ns.CaptureRecipeWishSource(id,recipeID)
  local s=State(); local e=s and s.entries[id]; if not e then return nil,'Select a saved wish.' end
  local ok,evidence,reason=pcall(Native,e,recipeID)
  if not ok then evidence=nil; reason='Native evidence was unavailable or protected.' end
  e.lastAttempt={at=ns.Now(),ok=evidence~=nil,reason=reason}
  if not evidence then return nil,reason end
  e.evidence=evidence
  return true,evidence.sourceText and 'Captured game-reported source text privately; review its build and age.' or 'Recipe mapping captured; source text remains unknown for this recipe.'
end
local function Contains(t,value) for _,v in ipairs(type(t)=='table' and t or {}) do if v==value then return true end end end
local function LocalScan(e)
  local latest
  for name,scan in pairs(ns.cdb and ns.cdb.recipes or {}) do
    if type(scan)=='table' and (scan.professionID==e.professionID or scan.professionID==nil and name==ns.GUIDE_PROFESSIONS[e.professionID])
      and Int(scan.t,1,ns.Now()+300) and (not latest or scan.t>latest.t) then latest=scan end
  end
  if not latest then return {status='unknown',message='No local scan; exact recipe knowledge unknown.'} end
  local seen=e.item and type(latest.ids)=='table' and latest.ids[e.item]==true or e.kind=='service' and Contains(latest.spells,e.key:sub(7))
  return {at=latest.t,status=Fresh(latest.t) and (seen and 'observed_output' or 'not_observed') or 'stale',
    message=not Fresh(latest.t) and 'Local scan is stale; exact recipe knowledge unknown.' or seen and 'Output/service observed locally; exact recipe spell and variant not established.' or 'Not observed in latest local scan; this does not prove the recipe spell is missing.'}
end
local function Crafters(e)
  local out={}; local g=ns.G(); local prof=ns.GUIDE_PROFESSIONS[e.professionID]
  for who,rec in pairs(g and g.recipes or {}) do
    local c=g.crafters[who]; local p=type(rec.profs)=='table' and rec.profs[prof]
    if ns.Member(who)==who and c and type(c.profs)=='table' and Int(c.profs[prof],1,1000) and Fresh(c.t)
      and type(p)=='table' and Fresh(p.at) and Fresh(rec.t)
      and (e.item and Contains(p.items,e.item) or e.kind=='service' and Contains(p.spells,e.key:sub(7))) then
      out[#out+1]={who=who,prof=prof,at=p.at,rank=c.profs[prof],online=ns.roster[who] and ns.roster[who].online==true}
    end
  end
  table.sort(out,function(a,b) return a.who<b.who end); return out
end
function ns.RecipeWishView(id)
  local s=State(); local e=s and s.entries[id]; if not e then return end
  local row={id=id,key=e.key,item=e.item,kind=e.kind,professionID=e.professionID,profession=ns.GUIDE_PROFESSIONS[e.professionID],note=e.note,
    relevant=not not Relevant(e),localScan=LocalScan(e),sourceStatus='unknown',knowledge='unknown',crafters={}}
  if row.relevant then row.crafters=Crafters(e) end
  row.output=ns.RecipeOutputEvidence({key=e.key,item=e.item,crafters=row.crafters})
  local v=e.evidence
  if type(v)=='table' then
    row.evidence=Clone(v)
    local matches=v.schema==1 and v.contract==CONTRACT and v.item==e.item and v.professionID==e.professionID and Int(v.recipeID,1,10000000)
    row.sourceStatus=not matches and 'unsupported_evidence' or not row.relevant and 'profession_inactive' or not Fresh(v.at) and 'stale'
      or not SameContext(v.context,Context()) and 'build_or_locale_changed' or e.lastAttempt and not e.lastAttempt.ok and 'latest_capture_failed' or 'current_observation'
    if row.sourceStatus=='current_observation' then
      row.knowledge=v.learned==true and 'reported_learned' or v.learned==false and 'reported_unlearned' or 'unknown'
      if not v.sourceText then row.sourceStatus='source_unknown' end
    end
  end
  row.lastAttempt=e.lastAttempt and Clone(e.lastAttempt)
  return row
end
function ns.RecipeWishList()
  local s=State(); local list={}; local hidden=0
  for id,e in pairs(s and s.entries or {}) do
    if Relevant(e) then list[#list+1]=ns.RecipeWishView(id) else hidden=hidden+1 end
  end
  table.sort(list,function(a,b) return a.id<b.id end); return list,hidden
end
function ns.RecipeWishCandidates()
  local out={}; local current=Player(); local g=ns.G(); local seen={}
  for _,rec in pairs(g and g.recipes or {}) do
    for prof,p in pairs(rec.profs or {}) do
      local professionID for id in pairs(current) do if ns.GUIDE_PROFESSIONS[id]==prof then professionID=id end end
      if professionID then
        local function Add(key)
          local _,kind=Key(key); local id=professionID..'/'..key
          local item=Key(key)
          if kind and not seen[id] and #Crafters({key=key,item=item,kind=kind,professionID=professionID})>0 then
            seen[id]=true; out[#out+1]={key=key,professionID=professionID,profession=prof}
          end
        end
        for _,item in ipairs(p.items or {}) do if Int(item,1,10000000) then Add('item:'..item) end end
        for _,name in ipairs(p.spells or {}) do if Text(name,100) then Add('spell:'..name) end end
      end
    end
  end
  table.sort(out,function(a,b) return a.profession..a.key<b.profession..b.key end); return out
end
