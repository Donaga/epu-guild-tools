-- Read-only explanation of BankRequestStock; no new reservations or persistence.
local _, ns = ...
local function Sort(rows)
  table.sort(rows, function(a,b)
    if a.t ~= b.t then return a.t < b.t end
    return tostring(a.id) < tostring(b.id)
  end)
end

function ns.BankItemLedger(item)
  if not ns.PositiveInt(item) then return nil end
  local g = ns.G()
  local out = {item=item, requests={}, donations={}, unknownMaterials={},
    itemRequested=0, craftRequested=0, recordedDonations=0}
  out.physical, out.requested, out.available, out.stockUncertainty = ns.BankRequestStock(item)
  out.availabilityKnown=#out.stockUncertainty==0
  out.shortage = math.max(0, out.requested-out.physical)
  out.holdings = ns.BankHoldings(item)
  out.evidence = ns.BankStockEvidence(item)
  for id,r in pairs(g and g.requests or {}) do
    local active = ns.IsActiveRequest(r)
    local perCraft,scaled,plan=0,0,nil
    if r.crafter and r.mats == 'bank' and ns.Remaining(r)>0 then
      plan=ns.CraftMaterialPlan(r)
      if active and r.status=='approved' and not plan.known then out.unknownMaterials[#out.unknownMaterials+1]={id=id,t=r.t or 0,key=r.key,reason=plan.reason} end
      if plan.known then
        for _,m in ipairs(plan.perCraft) do if m.id==item then perCraft=perCraft+m.n end end
        for _,m in ipairs(plan.materials) do if m.id==item then scaled=scaled+m.n end end
      end
    end
    local direct = not r.crafter and r.item == item
    if direct or perCraft > 0 then
      local remaining = ns.Remaining(r)
      local deduction = active and (direct or r.status == 'approved') and (direct and remaining or scaled) or 0
      local row = {id=id,t=r.t or 0,kind=direct and 'item' or 'craft',
        who=r.who,to=r.to or r.who,status=r.status,key=r.key,
        quantity=tonumber(r.qty) or 0,delivered=tonumber(r.delivered) or 0,
        remaining=remaining,perCraft=perCraft,crafts=plan and plan.crafts,yield=plan and plan.yield,deduction=deduction}
      out.requests[#out.requests+1] = row
      if direct then out.itemRequested=out.itemRequested+deduction
      else out.craftRequested=out.craftRequested+deduction end
    end
  end
  for id,d in pairs(g and g.donations or {}) do
    if d.item == item then
      local counted = not d.void and not d.dup
      out.donations[#out.donations+1] = {id=id,t=d.t or 0,who=d.who,to=d.to,
        quantity=d.n or 1,void=d.void and true or false,duplicate=d.dup and true or false,counted=counted}
      if counted then out.recordedDonations=out.recordedDonations+(d.n or 1) end
    end
  end
  Sort(out.requests); Sort(out.donations); Sort(out.unknownMaterials)
  out.knownReconciled=out.requested==out.itemRequested+out.craftRequested
  out.reconciled = out.knownReconciled and out.availabilityKnown
  return out
end

-- Presentation hook: ordered plain text rows, optional existing details targets.
-- Call again on refresh; never retain this snapshot as an action preflight.
function ns.BankItemLedgerRows(item)
  local ledger = ns.BankItemLedger(item)
  if not ledger then return {} end
  local rows = {}
  local function Add(kind,text,target,id)
    rows[#rows+1] = {kind=kind,text=text,detailKind=target,detailKey=id}
  end
  if not ledger.availabilityKnown then Add('summary',ledger.physical..' recorded physical; '..ledger.requested..' known requested. Available quantity UNKNOWN; unverified craft materials are not treated as zero.') else Add('summary', ledger.physical..' physical - '..ledger.itemRequested..' item requests - '..ledger.craftRequested..' craft materials = '..ledger.available..' available (minimum 0)') end
  if ledger.shortage > 0 then Add('shortage',ledger.shortage..' requested beyond recorded stock; restock needed') end
  if not ledger.knownReconciled then Add('warning','Accounting rules changed; request breakdown does not reconcile. Refresh and review stock before acting.') end
  for _,text in ipairs(ledger.evidence) do Add('evidence',text) end
  Add('note','Availability is shared snapshot accounting, not a transactional reservation or withdrawal permission.')
  for _,r in ipairs(ledger.requests) do
    local units = r.kind == 'craft' and ' requested output items/services' or ' items'
    Add('request',tostring(r.to)..' ['..tostring(r.status)..']: '..r.quantity..units..', '..r.delivered..' recorded delivered, '..r.remaining..' remaining'..
      (r.kind == 'craft' and (' → '..r.crafts..' fresh crafts at '..r.yield..' output/craft x '..r.perCraft..' materials/craft') or '')..'; deduct '..r.deduction,'request',r.id)
  end
  for _,r in ipairs(ledger.unknownMaterials) do
    Add('warning','Approved bank-funded craft material quantity is unknown. Review request '..tostring(r.id)..': '..(r.reason or 'paired recipe evidence missing'),'request',r.id)
  end
  Add('note','Recorded deliveries reduce remaining request quantity only. Craft deliveries are output items/services, not proof of craft operations or material withdrawals. Donations are history, not additional stock; history may be incomplete.')
  Add('donationSummary',ledger.recordedDonations..' recorded donated items (excluding voided/duplicate records); stock adjustment 0')
  for _,d in ipairs(ledger.donations) do
    Add('donation',tostring(d.who)..' to '..tostring(d.to)..': '..d.quantity..' donated'..
      (d.void and ' (voided)' or '')..(d.duplicate and ' (duplicate)' or '')..'; stock adjustment 0','donation',d.id)
  end
  return rows,ledger
end
