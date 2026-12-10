-- Original read-only consumer of Syndicator 295 public APIs; no source/data bundled.
local _,ns=...
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Text(v) return Public(v) and type(v)=='string' and #v>0 and #v<=160 and not v:find('[%c|]') and v or nil end
local function Count(v) return Public(v) and type(v)=='number' and v==v and v>=0 and v<=1000000000 and v%1==0 and v or nil end
local registered={}
if ns.RegisterOptionalAddonCapability then
  for _,spec in ipairs({{'ready','IsReady','boolean'},{'current','GetCurrentCharacter','string'},{'character','GetCharacter','table'},{'item','GetInventoryInfoByItemID','table'}}) do
    registered[spec[1]]=ns.RegisterOptionalAddonCapability({id='inventory.syndicator.'..spec[1],addon='Syndicator',path={'Syndicator','API',spec[2]},returns=spec[3],contractVersion=1})==true
  end
end
local function Read(key,...)
  if not registered[key] or not ns.CallOptionalAddon then return false end
  return ns.CallOptionalAddon('inventory.syndicator.'..key,...)
end
local locations={'bags','bank','mail','auctions','equipped','void'}
-- Explicit-call personal review only. Never use cached alt counts as carried stock.
function ns.PersonalInventoryReview(item,needed)
  local out={item=Count(item),needed=Count(needed),rows={},source='Syndicator',sourceAge=nil,readAt=ns.Now(),status='unavailable',
    excluded=0,duplicates=0,conflicts=0,carriedAdjustment=0,bankAdjustment=0,purchaseAdjustment=0}
  if not out.item or out.item<1 then out.status='invalid-item';return out end
  local ok,ready=Read('ready')
  if not ok or ready~=true then return out end
  local currentOK,current=Read('current')
  if not currentOK or not Text(current) then out.status='context-unknown';return out end
  local detailOK,data=Read('character',current)
  local parseOK,result=pcall(function()
    local d=detailOK and Public(data) and type(data)=='table' and data.details
    if not Public(d) or type(d)~='table' or not Text(d.character) or not Text(d.realmNormalized)
      or d.character~=ns.me or current~=d.character..'-'..d.realmNormalized then return end
    return {realm=d.realmNormalized,current=current}
  end)
  if not parseOK or not result then out.status='context-unknown';return out end
  out.realm=result.realm;out.character=ns.me
  local itemOK,summary=Read('item',out.item,true,true)
  if not itemOK then out.status='source-failed';return out end
  local success=pcall(function()
    assert(Public(summary) and type(summary)=='table' and Public(summary.characters) and type(summary.characters)=='table')
    local allowed={};for _,name in ipairs(ns.MyChars and ns.MyChars() or {}) do if Text(name) then allowed[name]=true end end
    allowed[ns.me]=true
    local seen={};local n=0
    for key,record in pairs(summary.characters) do
      n=n+1;assert(n<=2000 and type(key)=='number' and key%1==0 and key>=1 and key<=#summary.characters)
      assert(Public(record) and type(record)=='table')
      local name,realm=Text(record.character),Text(record.realmNormalized)
      if not name or realm~=out.realm or not allowed[name] then out.excluded=out.excluded+1
      else
        local identity=name..'-'..realm
        local charOK,char=Read('character',identity)
        local d=charOK and Public(char) and type(char)=='table' and char.details
        local show=Public(d) and type(d)=='table' and Public(d.show) and type(d.show)=='table' and d.show.inventory
        if not charOK then error('source failed') end
        if not Public(d) or type(d)~='table' or not Public(show) or show~=true or d.character~=name or d.realmNormalized~=realm then
          out.excluded=out.excluded+1
        else
          local row={character=name,realm=realm,identity=identity,current=identity==current,source='Syndicator',sourceAge=nil,counts={},unknown=false}
          for _,location in ipairs(locations) do row.counts[location]=Count(record[location]);if row.counts[location]==nil then row.unknown=true end end
          local prior=seen[identity]
          if prior then
            out.duplicates=out.duplicates+1
            for _,location in ipairs(locations) do if prior.counts[location]~=row.counts[location] then prior.conflict=true end end
            if prior.conflict then prior.unknown=true;prior.counts={} end
          else seen[identity]=row end
        end
      end
    end
    assert(n==#summary.characters)
    for _,row in pairs(seen) do
      if row.conflict then out.conflicts=out.conflicts+1 end
      -- Current bags/equipped are intentionally omitted from optional evidence.
      row.excludedCurrentBags=row.current and row.counts.bags or nil
      if row.current then row.counts.bags=nil;row.counts.equipped=nil end
      out.rows[#out.rows+1]=row
    end
  end)
  if not success then out.rows={};out.status='incompatible';return out end
  table.sort(out.rows,function(a,b) return a.identity<b.identity end)
  out.status='review';return out
end
function ns.PersonalInventoryReviewLines(review)
  local lines={}
  if not review or review.status~='review' then
    return {'Personal inventory evidence is unavailable ('..tostring(review and review.status or 'unknown')..'). Normal EPU stock, requests and shopping are unchanged.'}
  end
  lines[#lines+1]='Syndicator item-ID snapshot review: '..review.item..' / '..review.realm..'. Variants are combined by the source.'
  lines[#lines+1]='Source snapshot age: unknown. Read now is not a fresh inventory scan. Counts are not accessible, transferable or reserved stock.'
  if review.needed then lines[#lines+1]='Reviewing '..review.needed..' needed; no amount is subtracted from purchases or guild requests.' end
  for _,row in ipairs(review.rows) do
    lines[#lines+1]=row.character..' - '..row.realm..(row.current and ' (current bags/equipment excluded)' or ' (own account character)')
    if row.unknown then lines[#lines+1]=row.conflict and 'Conflicting duplicate source records; quantities unavailable.' or 'Incomplete source quantities; missing values remain unknown.' end
    local values={}
    for _,location in ipairs(locations) do
      if not (row.current and (location=='bags' or location=='equipped')) then values[#values+1]=location..': '..(row.counts[location]~=nil and tostring(row.counts[location]) or '?') end
    end
    lines[#lines+1]=table.concat(values,' / ')
  end
  if #review.rows==0 then lines[#lines+1]='No matching visible own-account records in this exact realm/context. This is not proof nobody owns the item.' end
  lines[#lines+1]='Check the character and exact item before buying/requesting. Mail and auctions are snapshot locations, not a completed transfer or sale. Guild/warband counts are excluded.'
  if review.excluded>0 then lines[#lines+1]=review.excluded..' out-of-scope/hidden/unconfirmed records excluded.' end
  return lines
end
