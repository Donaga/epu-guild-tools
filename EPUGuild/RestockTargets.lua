-- v1 private advisory proposals. Recorded deliveries are not measured consumption.
local _,ns=...
local issued=setmetatable({},{__mode='k'})
local WINDOW=28*86400
local function Copy(t) local o={};for k,v in pairs(t) do o[k]=type(v)=='table' and Copy(v) or v end;return o end
local function History(item)
  local g=ns.G();local h={units=0,events=0,excluded=0,incomplete=0,days=28}
  for id,r in pairs(g.requests) do
    if type(r)=='table' and r.item==item and not r.crafter then
      local valid=ns.ValidRequest(r) and not ns.Unconf(g,'req',id) and not r.reopenedAt
      local rows=type(r.deliveries)=='table' and r.deliveries or {}
      local total,units,events,seen=0,0,0,{}
      for _,e in pairs(rows) do
        if type(e)~='table' or not ns.PositiveInt(e.n) or not ns.PositiveInt(e.t,1000000000000) or e.t>ns.Now() or type(e.by)~='string' or not ns.IsBankTrusted(e.by) then valid=false
        else
          local key=ns.Canonical({e.t,e.by,e.n});if seen[key] then valid=false end;seen[key]=true
          total=total+e.n
          if e.t>=ns.Now()-WINDOW then units=units+e.n;events=events+1 end
        end
      end
      if total>(tonumber(r.delivered) or 0) then valid=false end
      if valid then
        h.units=h.units+units;h.events=h.events+events
        if total<(r.delivered or 0) or (r.status=='filled' and total<r.qty) then h.incomplete=h.incomplete+1 end
      else h.excluded=h.excluded+1 end
    end
  end
  return h
end
local function Kit(item,options)
  if not options then return {units=0,coverage='No upcoming kit selected; other upcoming demand is unknown.'} end
  if type(ns.PreviewKitBuilder)~='function' then return nil,'Kit review module unavailable. Clear the kit selection or integrate B10.' end
  local report,why=ns.PreviewKitBuilder(Copy(options))
  if not report then return nil,why end
  for _,r in ipairs(report.rows or {}) do
    if r.item==item then
      if r.mode~='bank' then return {units=0,coverage='Selected kit line is crafted output; material consumption is unknown.',row=Copy(r)} end
      if type(r.missing)~='number' or r.missing<0 or r.missing%1~=0 then return nil,r.reason or 'Selected kit counts or tracked coverage are unknown. Review the kit first.' end
      if type(r.recordedCredit)~='number' or r.recordedCredit<0 or r.recordedCredit%1~=0 or type(r.goalCovered)~='number' or r.goalCovered<0 or r.goalCovered%1~=0 then return nil,'Kit preview lacks tracked fulfillment coverage. Update the kit review module before including upcoming demand.' end
      return {units=r.missing,recordedCredit=r.recordedCredit,goalCovered=r.goalCovered,coverage='One selected kit / '..report.recipient..': missing after carried/tracked goal coverage and active requests. '..r.recordedCredit..' recorded fulfillment credit; collection unverified, not carried stock. Other kits unknown. '..(r.source or '')..' '..(r.reason or ''),title=report.title,row=Copy(r)}
    end
  end
  return nil,'Selected item is not in this kit.'
end
local function Build(item,options)
  if not ns.G() or not ns.PositiveInt(item) then return nil,'Choose a valid item while in a guild.' end
  local ledger=ns.BankItemLedger(item);local kit,why=Kit(item,options);if not kit then return nil,why end
  local h=History(item)
  local partial=ledger.availabilityKnown==false or #ledger.unknownMaterials>0
  local unresolved=ledger.unknownMaterials[1] or (ledger.stockUncertainty and ledger.stockUncertainty[1])
  local reason=unresolved and unresolved.reason or 'Approved craft material quantities are unresolved.'
  local detail=reason:lower()
  local needsScan=detail:find('missing',1,true) or detail:find('outdated',1,true) or detail:find('not shared',1,true) or detail:find('reopen',1,true) or detail:find('rescan',1,true)
  local guidance=needsScan and 'Ask the crafter to rescan the missing or outdated proof, then refresh this proposal.' or 'Review the exact requirements manually with the crafter, then refresh this proposal; the full target remains unknown until the evidence is resolved.'
  local action='Full target unknown. '..reason..' '..guidance
  local minimum=math.max(ledger.requested,math.ceil(h.units*7/28))
  local target=math.max(minimum,ledger.requested+kit.units+math.ceil(h.units*14/28))
  local out={version=1,item=item,history=h,ledger=ledger,kit=kit,minimum=minimum,target=target,partial=partial,demandMessage=partial and action or nil,
    confidence=partial and ('Unknown: unresolved craft demand. '..reason) or h.events>0 and 'Limited: retained delivery proxy, not consumption' or 'Unknown: no usable recent delivery detail',
    current=Copy({value=ns.G().needs.list[item]}),unknown='History retention/start coverage and actual consumption are unknown. Craft completions and donations are not consumption. Item-ID totals do not promise exact variants.'}
  return out
end
function ns.PreviewRestockTarget(item,options)
  local out,why=Build(item,options);if not out then return nil,why end
  issued[out]={item=item,options=options and Copy(options),fingerprint=ns.Canonical(out),who=ns.me,guild=ns.GuildKey(),character=ns.cdb,at=ns.Now()}
  return out
end
function ns.RejectRestockTarget(report)
  if not issued[report] then return false end
  issued[report]=nil;return true -- session-private; no guild policy write
end
function ns.ApplyRestockTarget(report,quantity,kind)
  local receipt=type(report)=='table' and issued[report]
  if not receipt or receipt.who~=ns.me or receipt.guild~=ns.GuildKey() or receipt.character~=ns.cdb or ns.Now()<receipt.at or ns.Now()-receipt.at>180 or ns.Canonical(report)~=receipt.fingerprint then return false,'Proposal expired or changed. Review again.' end
  if not ns.IsBankTrusted(ns.me) then return false,'Only current bank officers may apply a policy.' end
  if not ns.PositiveInt(quantity) or (kind~='restock' and kind~='goal') then return false,'Enter a whole quantity from 1 to 1000000 and choose minimum or goal.' end
  local fresh,why=Build(receipt.item,receipt.options)
  if not fresh or ns.Canonical(fresh)~=receipt.fingerprint then return false,why or 'Demand, history, kit or policy changed. Review again.' end
  if fresh.partial then return false,fresh.demandMessage end
  if not fresh.ledger.reconciled then return false,'Ledger does not reconcile. Resolve accounting before applying.' end
  issued[report]=nil
  ns.SetNeed(receipt.item,quantity,kind)
  local q,k=ns.NeedEntry(ns.G().needs.list[receipt.item])
  if q~=quantity or k~=kind then return false,'Policy was not retained. Refresh the current needs list.' end
  return true,'Applied '..quantity..' as '..kind..' through the existing needs policy. No request or purchase created.'
end
