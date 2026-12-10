local ADDON, ns = ...

-- EPU contract version 1 describes only operations already used in this repo.
-- It is not a claim about an installed addon's release or live-client support.
local contracts = {
  {id='ledger.price',addon='AHledger',path={'AHledgerAPI','GetPrice'},returns='table'},
  {id='tsm.price',addon='TradeSkillMaster',path={'TSM_API','GetCustomPriceValue'},returns='number'},
  {id='auctionator.price',addon='Auctionator',path={'Auctionator','API','v1','GetAuctionPriceByItemID'},returns='number'},
  {id='auctionator.age',addon='Auctionator',path={'Auctionator','API','v1','GetAuctionAgeByItemID'},returns='number'},
  {id='auctionator.search',addon='Auctionator',path={'Auctionator','API','v1','ConvertToSearchString'},returns='string'},
  {id='auctionator.shopping',addon='Auctionator',path={'Auctionator','API','v1','CreateShoppingList'}},
  {id='gathermate.nodes',addon='GatherMate2',path={'GatherMate2','GetNodesForZone'},method=true,returns='function'},
  {id='gathermate.decode',addon='GatherMate2',path={'GatherMate2','DecodeLoc'},method=true,returns='coordinates'},
  {id='gathermate.name',addon='GatherMate2',path={'GatherMate2','GetNameForNode'},method=true,returns='string'},
  {id='baganator.refresh',addon='Baganator',path={'Baganator','API','RequestItemButtonsRefresh'}},
  {id='baganator.widget',addon='Baganator',path={'Baganator','API','RegisterCornerWidget'}},
}
local byID, states = {}, {}
for _, contract in ipairs(contracts) do byID[contract.id]=contract end
local function Public(value) return not (issecretvalue and issecretvalue(value)) end
local function Pack(...) return {n=select('#',...),...} end
-- Trusted EPU adapter modules can extend the same guarded registry. This
-- accepts descriptions only, never executable callbacks or SavedVariables.
function ns.RegisterOptionalAddonCapability(spec)
  local ok,contract=pcall(function()
    if type(spec)~='table' then return end
    local allowed={id=true,addon=true,path=true,method=true,returns=true,contractVersion=true}
    for key in pairs(spec) do if not allowed[key] then return end end
    local function Text(value,limit,pattern)
      return Public(value) and type(value)=='string' and #value>0 and #value<=limit and value:match(pattern)
    end
    if not Text(spec.id,80,'^[a-z][a-z0-9_.-]+$') or not Text(spec.addon,80,'^[^%c|]+$') then return end
    local version=spec.contractVersion
    if not Public(version) or (version~=nil and version~=1) then return end
    local method=spec.method
    if not Public(method) or (method~=nil and type(method)~='boolean') then return end
    local result=spec.returns
    local results={number=true,string=true,table=true,boolean=true,['function']=true,coordinates=true}
    if not Public(result) or (result~=nil and not results[result]) then return end
    if type(spec.path)~='table' or #spec.path<2 or #spec.path>8 then return end
    local path,count={},0
    for key,value in pairs(spec.path) do
      if type(key)~='number' or key%1~=0 or key<1 or key>#spec.path
        or not Text(value,80,'^[A-Za-z_][A-Za-z0-9_]*$') then return end
      count=count+1;path[key]=value
    end
    if count~=#spec.path then return end
    return {id=spec.id,addon=spec.addon,path=path,method=method==true,returns=result}
  end)
  if not ok or not contract then return false,'invalid-contract' end
  if byID[contract.id] then return false,'duplicate-contract' end
  contracts[#contracts+1]=contract;byID[contract.id]=contract
  return true
end
local function Resolve(contract)
  local value, owner = _G, nil
  for index, key in ipairs(contract.path) do
    if not Public(value) or type(value) ~= 'table' then return nil,nil,index==2 and 'missing' or 'incompatible' end
    owner=value; value=value[key]
    if not Public(value) then return nil,nil,'incompatible' end
    if value==nil then return nil,nil,index==1 and 'missing' or 'incompatible' end
  end
  if type(value)~='function' then return nil,nil,'incompatible' end
  return value,owner,'available'
end
local function Probe(contract)
  local ok,fn,owner,status=pcall(Resolve,contract)
  if not ok then return nil,nil,'incompatible' end
  local state=states[contract.id]
  -- A replaced/late-loaded API can recover without running an old failed API.
  if state and fn and state.fn~=fn then states[contract.id]=nil; state=nil end
  if state and state.disabled then return fn,owner,'disabled' end
  return fn,owner,status
end
local function Number(value)
  return Public(value) and type(value)=='number' and value==value and value>=0 and value<math.huge
end
local function Valid(contract,values)
  for i=2,values.n do if not Public(values[i]) then return false end end
  local kind,value=contract.returns,values[2]
  if not kind then return true end
  if kind=='coordinates' then return Number(value) and value<=1 and Number(values[3]) and values[3]<=1 end
  if kind=='function' then return type(value)=='function' end
  if value==nil then return true end -- no cached price/name/data is not an API failure
  if kind=='number' then return Number(value) end
  return type(value)==kind
end

-- Presence/shape inspection never calls the external API. "available" means
-- callable shape only; it is not proof of fresh data or successful execution.
function ns.OptionalAddonCapability(id)
  local contract=byID[id]
  if not contract then return {id=id,status='unknown',contractVersion=1,tested=false} end
  local _,_,status=Probe(contract)
  local state=states[id]
  return {id=id,addon=contract.addon,api=table.concat(contract.path,'.'),contractVersion=1,
    status=status,tested=state and state.tested==true or false,
    reason=state and state.disabled and state.reason or nil}
end
function ns.OptionalAddonCapabilities()
  local out={}
  for _,contract in ipairs(contracts) do out[#out+1]=ns.OptionalAddonCapability(contract.id) end
  return out
end
function ns.OptionalAddonAvailable(id)
  return ns.OptionalAddonCapability(id).status=='available'
end

-- Returns (true, original API returns...) or (false, safe fixed reason).
-- Method contracts receive their owning object automatically. Static contracts
-- receive exactly the supplied arguments. No raw exception text is retained.
function ns.CallOptionalAddon(id,...)
  local contract=byID[id]
  if not contract then return false,'unknown' end
  local fn,owner,status=Probe(contract)
  if status~='available' then return false,status end
  local values
  if contract.method then values=Pack(pcall(fn,owner,...)) else values=Pack(pcall(fn,...)) end
  if not values[1] or not Valid(contract,values) then
    local reason=values[1] and 'invalid-result' or 'api-error'
    states[id]={fn=fn,tested=true,disabled=true,reason=reason}
    return false,reason
  end
  -- Some APIs invoke callbacks synchronously while registering them. Keep a
  -- quarantine recorded by such a callback rather than overwriting it here.
  local deferred=states[id]
  if deferred and deferred.fn==fn and deferred.disabled then return false,deferred.reason end
  states[id]={fn=fn,tested=true}
  return true,unpack(values,2,values.n)
end
function ns.ResetOptionalAddonCapability(id)
  if not byID[id] then return false end
  states[id]=nil
  return true
end

-- Deferred iterators/widget callbacks execute after their initial API call.
-- Consumers catch those failures locally, then quarantine only that contract.
function ns.OptionalAddonDeferredFailure(id)
  local contract=byID[id]
  if not contract then return false end
  local fn=Probe(contract)
  if not fn then return false end
  states[id]={fn=fn,tested=true,disabled=true,reason='deferred-error'}
  return true
end
