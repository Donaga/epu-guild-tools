-- Explicit reviewed pending batches. Legacy NewRequest/NewCraftRequest remain unchanged.
local _,ns=...
local issued=setmetatable({},{__mode="k"});local sequence=0
local function Text(s,max) return ns.IsReadableString(s) and #s<=max end
local function Clone(t) local out={};for k,v in pairs(t) do out[k]=type(v)=="table" and Clone(v) or v end;return out end
function ns.KitRecipientAllowed(name)
  if not Text(name,80) or ns.Member(name)~=name then return false end
  if name==ns.me or ns.IsBankTrusted(ns.me) then return true end
  for _,v in ipairs(ns.MyChars()) do if v==name then return true end end
  return false
end
local function Build(recipient,lines,note)
  local g=ns.G()
  if not g or not ns.cdb or not ns.Member(ns.me) or not IsInGuild() then return nil,"Current guild/character is unavailable." end
  if not ns.KitRecipientAllowed(recipient) then return nil,"Choose the full name of your character, or a permitted current guild recipient." end
  if type(lines)~="table" or #lines<1 or #lines>12 then return nil,"Choose 1 to 12 eligible missing items." end
  local rows,facts,seen,bankCount={},{},{},0
  for _,line in ipairs(lines) do
    if type(line)~="table" or not ns.PositiveInt(line.item) or not ns.PositiveInt(line.qty,1000) or seen[line.item] then return nil,"Batch items must be unique, with whole quantities from 1 to 1000." end
    seen[line.item]=true
    local row={item=line.item,qty=line.qty,mode=line.mode}
    if line.mode=="bank" then
      if not ns.CanBankRequest(line.item) then return nil,"A bank item is no longer requestable from current stock/history." end
      local ledger=ns.BankItemLedger and ns.BankItemLedger(line.item)
      if ledger and (not ledger.reconciled or #ledger.unknownMaterials>0) then return nil,"Bank supply accounting is incomplete; review the ledger before creating kit requests." end
      local held,asked,free=ns.BankRequestStock(line.item)
      if line.qty>free and not (line.wait==true and ns.ItemCategory(line.item)~="Weapons & Armor" and ns.ItemCategory(line.item)~="Other") then return nil,"Available stock changed; review missing items and restock choice again." end
      bankCount=bankCount+1;facts[#facts+1]={item=line.item,held=held,asked=asked,free=free,wait=line.wait==true,category=ns.ItemCategory(line.item)}
    elseif line.mode=="craft" then
      local e=ns.RecipeFor("item:"..line.item);local capable=false
      if not Text(line.crafter,80) or ns.Member(line.crafter)~=line.crafter then return nil,"Choose a current guild crafter's full name." end
      for _,c in ipairs(e and e.crafters or {}) do if c.who==line.crafter then capable=true end end
      if not capable or not e or e.item~=line.item then return nil,"The selected crafter no longer shares this item recipe." end
      if line.mats~="me" and line.mats~="bank" and line.mats~="crafter" then return nil,"Choose who supplies craft materials." end
      row.crafter=line.crafter;row.mats=line.mats;row.key="item:"..line.item
      facts[#facts+1]={item=line.item,crafter=row.crafter,mats=row.mats,key=row.key,recipe=e.name}
    else return nil,"Choose bank or craft fulfillment." end
    rows[#rows+1]=row
  end
  local limit=tonumber(g.policy.maxOpen) or 0;local open=ns.OpenCountFor(ns.me)
  if not ns.IsBankTrusted(ns.me) and limit>0 and open+bankCount>limit then return nil,"This batch would exceed the guild's open bank-request limit (including alts)." end
  note=Text(note or "",80) and (note or "") or "Kit supplies"
  return {recipient=recipient,rows=rows,note=note,fingerprint=ns.Canonical({rows=rows,stock=facts,recipient=recipient,note=note,limit=limit,open=open,bankTrusted=ns.IsBankTrusted(ns.me)==true})}
end
function ns.PreviewReviewedRequests(recipient,lines,note)
  local plan,reason=Build(recipient,lines,note);if not plan then return nil,reason end
  local report={recipient=recipient,rows=Clone(plan.rows),count=#plan.rows}
  issued[report]={plan=plan,lines=Clone(lines),who=ns.me,guild=ns.GuildKey(),character=ns.cdb,at=ns.Now()}
  return report
end
local function Queue(batch)
  local g=ns.G();local payload={}
  for _,id in ipairs(batch.ids) do payload[id]=g.requests[id] end
  local ok,result=pcall(ns.Send,"D",{req=payload})
  batch.queued=ok and result~=false;batch.queueState=batch.queued and "Queued locally; guild delivery unconfirmed" or "Saved locally; queue not confirmed. Retry explicitly."
  return batch.queued
end
function ns.CommitReviewedRequests(report)
  local r=type(report)=="table" and issued[report]
  if not r or r.who~=ns.me or r.guild~=ns.GuildKey() or r.character~=ns.cdb or ns.Now()<r.at or ns.Now()-r.at>180 then return nil,"Review expired or character/guild changed." end
  if ns.Canonical(report.rows)~=ns.Canonical(r.plan.rows) or report.recipient~=r.plan.recipient then return nil,"Review contents changed." end
  local current,reason=Build(r.plan.recipient,r.lines,r.plan.note)
  if not current or current.fingerprint~=r.plan.fingerprint then return nil,reason or "Stock, recipient, permission or request capacity changed; review again." end
  local now=ns.Now();local records={};local batch={version=1,who=ns.me,guild=ns.GuildKey(),recipient=current.recipient,ids={},signatures={},references={},at=now,queued=false}
  for _,line in ipairs(current.rows) do
    local id
    repeat sequence=sequence+1;id=ns.me.."-"..now.."-kit-"..sequence.."-"..math.random(100000,999999) until not ns.G().requests[id] and not records[id]
    local child={who=ns.me,item=line.item,qty=line.qty,note=current.note,status="pending",t=now,u=now}
    if current.recipient~=ns.me then child.to=current.recipient end
    if line.mode=="craft" then child.crafter=line.crafter;child.key=line.key;child.mats=line.mats end
    if not ns.ValidRequest(child) or not ns.MemberMayUpdate(ns.me,nil,child) then return nil,"A child request failed validation; nothing was created." end
    records[id]=child;batch.ids[#batch.ids+1]=id;batch.signatures[id]=ns.Canonical(child);batch.references[id]={item=child.item,who=child.who,to=child.to or child.who,qty=child.qty,delivered=0,t=child.t,crafter=child.crafter,key=child.key,mats=child.mats}
  end
  -- No yield or send before all children pass validation. This is one client's
  -- commit, not a distributed bank reservation or a delivery acknowledgement.
  issued[report]=nil
  for id,child in pairs(records) do ns.G().requests[id]=child end
  Queue(batch);ns.Changed();return batch
end
function ns.RetryReviewedRequests(batch)
  if type(batch)~="table" or batch.version~=1 or batch.who~=ns.me or batch.guild~=ns.GuildKey() or batch.queued~=false or not ns.KitRecipientAllowed(batch.recipient)
    or type(batch.ids)~="table" or #batch.ids<1 or #batch.ids>12 or type(batch.signatures)~="table" then return false,"Retry context is unavailable or already queued." end
  local g=ns.G();if not g or not IsInGuild() then return false,"Join the original guild before retrying." end
  local seen={}
  for _,id in ipairs(batch.ids) do
    local child=g.requests[id]
    if seen[id] or not child or child.who~=ns.me or (child.to or child.who)~=batch.recipient or child.status~="pending" or ns.Canonical(child)~=batch.signatures[id] then return false,"Child requests changed or resolved; review their current state instead of retrying this batch." end
    seen[id]=true
  end
  return Queue(batch),batch.queueState
end
