-- Missing-only kit reviews reuse guild templates; plans stay on this character.
local _,ns=...
local issued=setmetatable({},{__mode="k"})
local function Clone(t) local out={};for k,v in pairs(t) do out[k]=type(v)=="table" and Clone(v) or v end;return out end
local function Text(s,n) return ns.IsReadableString(s) and #s<=n end
local function Public(v) return not (issecretvalue and issecretvalue(v)) end
local function Count(t) local n=0;for _ in pairs(t) do n=n+1 end;return n end
local function Store(write)
  if not ns.cdb then return end
  local s=ns.cdb.kitBuilder
  if s==nil and write then s={version=1,templates={},plans={}};ns.cdb.kitBuilder=s end
  if type(s)=="table" and s.version==1 and type(s.templates)=="table" and type(s.plans)=="table" then return s end
end
local function Lines(lines)
  if type(lines)~="table" or #lines<1 or #lines>12 then return nil,"Use 1 to 12 kit lines." end
  local out,seen={},{}
  for _,l in ipairs(lines) do
    if type(l)~="table" or not ns.PositiveInt(l.item) or not ns.PositiveInt(l.qty,1000) or (l.mode~="bank" and l.mode~="craft") then return nil,"Each line needs an item, quantity 1–1000 and bank/craft choice." end
    if seen[l.item] then
      local old=out[seen[l.item]]
      if old.mode~=l.mode or old.qty+l.qty>1000 then return nil,"Use one fulfillment mode per item and at most 1000 total." end
      old.qty=old.qty+l.qty
    else seen[l.item]=#out+1;out[#out+1]={item=l.item,qty=l.qty,mode=l.mode} end
  end
  return out
end
function ns.KitBuilderTemplates()
  local out={}
  for id,r in pairs(ns.KitTemplates()) do if type(r)=="table" and Text(r.title,80) then local clean=Lines(r.lines);if clean then out[id]={title=r.title,lines=clean,private=false} end end end
  local s=Store();for id,r in pairs(s and s.templates or {}) do if Text(id,180) and type(r)=="table" and Text(r.title,80) then local clean=Lines(r.lines);if clean then out[id]={title=r.title,lines=clean,private=true} end end end
  return out
end
function ns.SavePrivateKit(id,title,lines)
  if not Text(title,80) or not title:find("%S") then return nil,"Give the private kit a title (up to 80 characters)." end
  local clean,why=Lines(lines);if not clean then return nil,why end
  local s=Store(true);if not s then return nil,"Private kit format is newer or unavailable; preserved." end
  if id and not s.templates[id] then id=nil end
  if not id and Count(s.templates)>=24 then return nil,"Private kit limit reached (24); edit an existing private kit." end
  if not id then local n=1;repeat id="personal:"..n;n=n+1 until not s.templates[id] end
  s.templates[id]={title=title,lines=clean};return id
end
function ns.KitCarriedCounts()
  local slots=C_Container and C_Container.GetContainerNumSlots or GetContainerNumSlots
  local info=C_Container and C_Container.GetContainerItemInfo or GetContainerItemInfo
  if type(slots)~="function" or type(info)~="function" or not ns.BagList then return nil,"Carried inventory API unavailable; no counts assumed." end
  local out={}
  for _,bag in ipairs(ns.BagList()) do
    local ok,n=pcall(slots,bag)
    if not ok or not Public(n) or type(n)~="number" or n<0 or n>200 or n%1~=0 then return nil,"A carried bag could not be scanned; no counts assumed." end
    for slot=1,n do
      local valid,item,qty
      if C_Container and C_Container.GetContainerItemInfo then
        local good,r=pcall(info,bag,slot);valid=good
        if not Public(r) then return nil,"Carried item information is restricted; no counts assumed." end
        if r then
          if type(r)~="table" then return nil,"Carried item information is unreadable." end
          item,qty=r.itemID or (Text(r.hyperlink,1024) and ns.ItemID(r.hyperlink)),r.stackCount
          if not item then return nil,"An occupied carried slot has unknown item identity." end
        end
      else
        local values;valid,values=pcall(function() return {info(bag,slot)} end)
        if valid and values[7] then item=values[10] or ns.ItemID(values[7]);qty=values[2] end
      end
      if not valid then return nil,"A carried slot could not be scanned; no counts assumed." end
      if not Public(item) or not Public(qty) then return nil,"Carried inventory count is restricted; no counts assumed." end
      if item then
        if not ns.PositiveInt(item) or not ns.PositiveInt(qty,1000000) then return nil,"A carried count is unknown; no counts assumed." end
        out[item]=(out[item] or 0)+qty
      end
    end
  end
  return out
end
local function Outstanding(recipient,item)
  local n,facts=0,{}
  for id,r in pairs(ns.G().requests) do
    if type(r)=="table" and ns.IsActiveRequest(r) and r.item==item and (r.to or r.who)==recipient then
      local remaining=ns.Remaining(r);n=n+remaining
      facts[id]={qty=r.qty,delivered=r.delivered,status=r.status,t=r.t,u=r.u,crafter=r.crafter}
    end
  end
  return n,facts
end
local function Build(options)
  if type(options)~="table" or not Text(options.template,180) then return nil,"Choose a kit template." end
  local kit=ns.KitBuilderTemplates()[options.template]
  if not kit then return nil,"The kit template was removed or is unavailable." end
  local lines,why=Lines(kit.lines);if not lines then return nil,why end
  if not ns.G() or not ns.cdb or not ns.KitRecipientAllowed(options.recipient) then return nil,"Choose a permitted recipient's full current guild name." end
  local mine=options.recipient==ns.me;local counts,unknown
  if mine then counts,unknown=ns.KitCarriedCounts() else counts=type(options.counts)=="table" and options.counts or {} end
  local rows,requests,facts={},{},{}
  for i,l in ipairs(lines) do
    local row={item=l.item,target=l.qty,mode=l.mode};local have=counts and counts[l.item]
    if mine and counts and have==nil then have=0 end
    local existing,requested=Outstanding(options.recipient,l.item);row.outstanding=existing
    row.source=mine and "Current carried bags only (includes reagent bag; bank/equipped/alt snapshots excluded)." or "User-entered recipient count; not an inventory scan or alt snapshot."
    if type(have)~="number" or have<0 or have>1000000 or have%1~=0 then
      row.reason=unknown or "Enter this recipient's known carried count explicitly, including 0; unknown is not zero.";row.missing=nil
    else
      row.have=have;row.missing=math.max(0,l.qty-have-existing)
      if row.missing==0 then row.reason="Already covered by carried items and remaining active requests; no new request." end
      if row.missing>0 and l.mode=="bank" then
        local ledger=ns.BankItemLedger(l.item);local held,asked,free=ns.BankRequestStock(l.item)
        row.held=held;row.available=free;row.asked=asked
        local evidence=ns.BankStockEvidence and ns.BankStockEvidence(l.item) or {};row.evidence=table.concat(evidence," ")
        if not ns.CanBankRequest(l.item) then row.reason="Not eligible from bank stock/history. Sold-out equipment and unknown historical metadata are excluded."
        elseif ledger and not ledger.reconciled then row.reason="Bank accounting does not reconcile; review the bank ledger first."
        elseif ledger and #ledger.unknownMaterials>0 then row.reason="Approved bank-funded craft materials are unshared; available supply is uncertain. Review the bank ledger first."
        else
          local category=ns.ItemCategory(l.item);local wait=options.wait==true and category~="Weapons & Armor" and category~="Other"
          row.request=wait and row.missing or math.min(row.missing,free);row.wait=wait and row.request>free
          if row.request==0 then row.reason="No available stock. Eligible supplies may wait only after you explicitly enable restock requests."
          else requests[#requests+1]={item=l.item,qty=row.request,mode="bank",wait=wait} end
        end
      elseif row.missing>0 then
        local crafter=type(options.assignments)=="table" and options.assignments[l.item];local e=ns.RecipeFor("item:"..l.item);local capable=false
        for _,c in ipairs(e and e.crafters or {}) do if c.who==crafter and ns.Member(crafter)==crafter then capable=true end end
        if not capable then row.reason="Select a current guild crafter who has shared this recipe."
        elseif options.mats~="me" and options.mats~="bank" and options.mats~="crafter" then row.reason="Choose who supplies craft materials."
        else row.request=row.missing;row.crafter=crafter;requests[#requests+1]={item=l.item,qty=row.request,mode="craft",crafter=crafter,mats=options.mats} end
        row.evidence="Shared recipe, not bank inventory or promised craft completion. Materials are not withdrawn or reserved."
      end
    end
    row.request=row.request or 0;rows[#rows+1]=row
    facts[#facts+1]={line=l,have=row.have,outstanding=requested,request=row.request,held=row.held,available=row.available,reason=row.reason,crafter=row.crafter,evidence=row.evidence}
  end
  return {title=kit.title,recipient=options.recipient,template=options.template,rows=rows,requests=requests,fingerprint=ns.Canonical({template=kit,facts=facts,recipient=options.recipient,mats=options.mats,wait=options.wait==true})}
end
function ns.PreviewKitBuilder(options)
  local plan,why=Build(options);if not plan then return nil,why end
  local batch,blocker
  if #plan.requests>0 then batch,blocker=ns.PreviewReviewedRequests(plan.recipient,plan.requests,("Kit: "..plan.title):sub(1,80)) else blocker="No eligible missing items to request." end
  local report={title=plan.title,recipient=plan.recipient,rows=Clone(plan.rows),count=#plan.requests,blocker=blocker}
  issued[report]={options=Clone(options),fingerprint=plan.fingerprint,batch=batch,who=ns.me,guild=ns.GuildKey(),character=ns.cdb,at=ns.Now(),display=ns.Canonical(report)}
  return report
end
function ns.CommitKitBuilder(report)
  local receipt=type(report)=="table" and issued[report]
  if not receipt or not receipt.batch or ns.Canonical(report)~=receipt.display or receipt.who~=ns.me or receipt.guild~=ns.GuildKey() or receipt.character~=ns.cdb or ns.Now()<receipt.at or ns.Now()-receipt.at>180 then return nil,"Review expired, unavailable or changed; prepare a fresh review." end
  local current,why=Build(receipt.options)
  if not current or current.fingerprint~=receipt.fingerprint then return nil,why or "Carried counts, template, recipient or stock changed; review missing items again." end
  local s=Store(true);if not s then return nil,"Private plan format unavailable; nothing requested." end
  if Count(s.plans)>=50 then return nil,"Private plan history is full; remove an old local tracking entry first." end
  local batch,reason=ns.CommitReviewedRequests(receipt.batch);if not batch then return nil,reason end
  issued[report]=nil
  local id=batch.ids[1];s.plans[id]={title=current.title,recipient=current.recipient,template=current.template,targets=Clone(current.rows),batch=batch,at=ns.Now()}
  return id,batch.queueState
end
function ns.KitBuilderProgress(id)
  local s=Store();local p=s and s.plans[id];local g=ns.G()
  if not Text(id,180) or not g or type(p)~="table" or type(p.batch)~="table" or p.batch.version~=1 or type(p.batch.ids)~="table" or #p.batch.ids>12 or type(p.targets)~="table" or not ns.KitRecipientAllowed(p.recipient) or p.batch.who~=ns.me or p.batch.guild~=ns.GuildKey() then return nil end
  local out={title=p.title,recipient=p.recipient,queueState=p.batch.queueState,queued=p.batch.queued,rows={},requested=0,delivered=0,remaining=0,unknown=0,unrequested=0,unknownCounts=0}
  for _,target in ipairs(p.targets) do
    if type(target)~="table" or type(target.missing)~="number" or type(target.request)~="number" then out.unknownCounts=out.unknownCounts+1 else out.unrequested=out.unrequested+math.max(0,target.missing-target.request) end
  end
  for _,rid in ipairs(p.batch.ids) do
    local r=ns.G().requests[rid];local row={id=rid}
    if ns.ValidRequest(r) and r.who==ns.me and (r.to or r.who)==p.recipient then
      row.item=r.item;row.status=r.status;row.qty=r.qty;row.delivered=math.min(r.qty,tonumber(r.delivered) or 0);row.remaining=ns.Remaining(r)
      -- Filled is the existing shared workflow's explicit completion state.
      if r.status=="filled" then row.delivered=r.qty;row.remaining=0 end
      row.active=ns.IsActiveRequest(r);out.requested=out.requested+r.qty;out.delivered=out.delivered+row.delivered
      if row.active then out.remaining=out.remaining+row.remaining end
    else row.status="Unknown or unavailable child record";out.unknown=out.unknown+1 end
    out.rows[#out.rows+1]=row
  end
  out.notDelivered=out.requested-out.delivered
  return out
end
function ns.KitBuilderPlans()
  local out={};local s=Store();for id in pairs(s and s.plans or {}) do local p=ns.KitBuilderProgress(id);if p then out[#out+1]={id=id,title=p.title,recipient=p.recipient} end end
  table.sort(out,function(a,b) return a.id<b.id end);return out
end
function ns.RetryKitBuilder(id)
  local s=Store();local p=s and s.plans[id];if not p or not ns.KitBuilderProgress(id) then return false,"Plan unavailable in this character/guild context." end
  return ns.RetryReviewedRequests(p.batch)
end
function ns.ForgetKitBuilder(id)
  local s=Store();if not s or not s.plans[id] then return false end
  s.plans[id]=nil;return true -- private tracking only, never cancels child requests
end
