-- Explicit sender-authenticated D.supply v1. Promises are never stock deductions.
local _,ns=...
local DAY=86400
local issued=setmetatable({},{__mode='k'})
local function Public(v)return not(issecretvalue and issecretvalue(v))end
local function Int(v,a,b)return Public(v) and type(v)=='number' and v==v and v%1==0 and v>=a and v<=b end
local function Text(v,n)return Public(v) and type(v)=='string' and #v<=n and v:find('%S') and not v:find('[%c|]')end
local function Copy(t)local out={}for k,v in pairs(t)do out[k]=type(v)=='table' and Copy(v) or v end return out end
local function Count(t)local n=0 for _ in pairs(t)do n=n+1 end return n end
local function Member(who)return Text(who,80) and ns.Member(who)==who end
local function Recipient(who)return who==ns.GB_KEY or Member(who)end
local function State()
  if not ns.cdb or not ns.GuildKey() or not Member(ns.me) then return end
  ns.cdb.guildSupply=ns.cdb.guildSupply or {};local key=ns.GuildKey();local s=ns.cdb.guildSupply[key]
  if not s then s={schema=1,c={},p={},v={},conflicts={},reminders={}};ns.cdb.guildSupply[key]=s end
  if s.schema~=1 then return end
  return s,key
end
local function ContractID(id)
  if type(id)~='string' or #id>120 then return end
  local owner,created,nonce=id:match('^(.-)\031SC:(%d+):(%d+)$')
  if not Member(owner) or not Int(tonumber(created),1,ns.Now()+300) or not Int(tonumber(nonce),100000,999999)
    or tostring(tonumber(created))~=created or tostring(tonumber(nonce))~=nonce then return end
  return owner,tonumber(created)
end
local function PledgeID(id)
  if type(id)~='string' or #id>201 then return end
  local contract,who=id:match('^(.-)\030([^\030]+)$');if not ContractID(contract) or not Member(who)then return end
  return contract,who
end
local function Parse(kind,id,w,actor)
  if not Member(actor) or type(w)~='table' then return end
  local r
  if kind=='c' then
    local owner,created=ContractID(id)
    if not owner or not ns.IsBankTrusted(actor) or Count(w)~=8 or #w~=8 or w[1]~=created or not Int(w[2],1,10000000)
      or not Int(w[3],1,1000000) or not Int(w[4],created+60,created+28*DAY) or not Recipient(w[5]) or not Text(w[6],40)
      or (w[7]~='open' and w[7]~='cancelled' and w[7]~='complete') then return end
    r={who=owner,created=created,item=w[2],quantity=w[3],deadline=w[4],recipient=w[5],title=w[6],status=w[7],t=w[8],by=actor}
  elseif kind=='p' then
    local contract,who=PledgeID(id)
    if not contract or actor~=who or Count(w)~=4 or #w~=4 or not Int(w[1],1,1000000) or (w[2]~='active' and w[2]~='withdrawn') or not Int(w[3],1,ns.Now()+300) then return end
    r={contract=contract,who=who,quantity=w[1],status=w[2],created=w[3],t=w[4],by=actor}
  elseif kind=='v' then
    if not ns.IsBankTrusted(actor) or not Text(id,160) or Count(w)~=9 or #w~=9 or not ContractID(w[1]) or not Member(w[2])
      or not Int(w[3],1,1000000) or not Int(w[4],1,ns.Now()+300) or not Int(w[5],0,ns.Now()+300) or not Recipient(w[6])
      or not Int(w[7],1,10000000) or (w[8]~='verified' and w[8]~='revoked') then return end
    r={contract=w[1],who=w[2],quantity=w[3],donatedAt=w[4],donationRevision=w[5],recipient=w[6],item=w[7],status=w[8],t=w[9],by=actor}
  else return end
  if not Int(r.t,math.max(r.created or r.donatedAt,ns.Now()-60*DAY),ns.Now()+300) then return end
  return r
end
local function Wire(kind,r)
  if kind=='c' then return {r.created,r.item,r.quantity,r.deadline,r.recipient,r.title,r.status,r.t}
  elseif kind=='p' then return {r.quantity,r.status,r.created,r.t}
  else return {r.contract,r.who,r.quantity,r.donatedAt,r.donationRevision,r.recipient,r.item,r.status,r.t} end
end
local function SameIdentity(kind,a,b)
  local keys=kind=='c' and {'who','created','item','quantity','deadline','recipient','title'} or kind=='p' and {'contract','who','created'} or {'contract','who','quantity','donatedAt','donationRevision','recipient','item'}
  for _,k in ipairs(keys)do if a[k]~=b[k]then return false end end return true
end
local function Authority(r)
  for actor in pairs(r.attesters or {[r.by]=true})do if Member(actor) and ns.IsBankTrusted(actor)then return true end end
  return false
end
local function Merge(actor,envelope)
  local s,guild=State();if not s or type(envelope)~='table' or #envelope~=5 or Count(envelope)~=5 or envelope[1]~=1 or envelope[2]~=guild then return false end
  local kind,id=envelope[3],envelope[4];local r=Parse(kind,id,envelope[5],actor);if not r then return false end
  local cur=s[kind][id];local conflictKey=kind..id
  if cur then
    if not SameIdentity(kind,cur,r) then s.conflicts[conflictKey]=true;return false end
    local curTerminal=kind=='c' and cur.status~='open' or kind=='v' and cur.status=='revoked'
    local newTerminal=kind=='c' and r.status~='open' or kind=='v' and r.status=='revoked'
    if curTerminal and not newTerminal then return false end
    if r.t==cur.t and not (newTerminal and not curTerminal) then
      if ns.Canonical(Wire(kind,cur))~=ns.Canonical(Wire(kind,r)) then s.conflicts[conflictKey]=true;return false end
      if kind~='p' then
        cur.attesters=cur.attesters or {[cur.by]=true}
        if not cur.attesters[actor] then cur.attesters[actor]=true;return true end
      end
      return false
    end
    if r.t<cur.t and not (newTerminal and not curTerminal) then return false end
  else
    if Count(s[kind])>=(kind=='c' and 100 or 1000) then return false end
  end
  if kind~='p' then r.attesters={[actor]=true} end
  s[kind][id]=r;return true
end
local HandleQuery
function ns.MergeSupplyContract(actor,envelope)
  if type(envelope)=='table' and envelope[3]=='q' then
    local ok,result=pcall(HandleQuery,actor,envelope);return ok and result==true
  end
  local ok,result=pcall(Merge,actor,envelope);return ok and result==true
end
-- Preserve the existing merge dispatcher and trust decisions for all old fields.
local mergePlanning=ns.MergePlanning
ns.MergePlanning=function(sender,b,trusted)
  local changed=mergePlanning(sender,b,trusted)
  if type(b)=='table' and b.supply and ns.MergeSupplyContract(sender,b.supply) then changed=true end
  return changed
end
local function Envelope(kind,id,r,guild)return {supply={1,guild,kind,id,Wire(kind,r)}}end
local function Publish(kind,id,r,target)
  local s,guild=State();if not s then return false,'Guild context unavailable.' end
  local packet=Envelope(kind,id,r,guild)
  local actor,character=ns.me,ns.cdb
  local queued=ns.Send('D',packet,target and 'WHISPER' or 'GUILD',target,function()
    local current,key=State()
    return current==s and key==guild and ns.me==actor and ns.cdb==character and current[kind][id]==r
      and Member(actor) and (not target or Member(target)) and (kind=='p' or ns.IsBankTrusted(actor)) and not current.conflicts[kind..id]
  end)~=false
  return queued,queued and 'Saved; addon delivery queued, not acknowledged.' or 'Saved locally; sharing unavailable. Use Share eligible records.'
end
-- Pledges repair only from their own current character. Current officers may
-- attest and relay immutable contract/receipt evidence, never another pledge.
-- Attestation identifies the actual sender, not a historical signature.
local requests=setmetatable({},{__mode='k'})
local function RequestState(s)
  if not requests[s] then requests[s]={seen={},last={},localAt=0} end
  return requests[s]
end
HandleQuery=function(actor,e)
  local s,guild=State();local w=e[5]
  if not s or actor==ns.me or not Member(actor) or Count(e)~=5 or #e~=5 or e[1]~=1 or e[2]~=guild
    or not Text(e[4],120) or type(w)~='table' or Count(w)~=2 or #w~=2
    or not Int(w[1],ns.Now()-30,ns.Now()+5) or not Int(w[2],0,83) then return false end
  local tracker=RequestState(s);local key=actor..'|'..e[4]
  if tracker.seen[key] or ns.Now()-(tracker.replyAt or 0)<5 or ns.Now()-(tracker.last[actor] or 0)<5 then return false end
  for k,t in pairs(tracker.seen)do if t<ns.Now()-60 then tracker.seen[k]=nil end end
  if Count(tracker.seen)>=100 then return false end
  tracker.seen[key]=ns.Now();tracker.last[actor]=ns.Now();tracker.replyAt=ns.Now()
  local rows={}
  for _,kind in ipairs({'c','p','v'})do for id,r in pairs(s[kind])do
    if not s.conflicts[kind..id] and (kind=='p' and r.who==ns.me or kind~='p' and ns.IsBankTrusted(ns.me)) then rows[#rows+1]={kind,id,r} end
  end end
  table.sort(rows,function(a,b)return a[1]..a[2]<b[1]..b[2] end)
  for n=w[2]*25+1,math.min(#rows,(w[2]+1)*25)do local r=rows[n];Publish(r[1],r[2],r[3],actor) end
  return true
end
function ns.RefreshSupplyContracts(page)
  local s,guild=State();if not s or not Int(page,0,83)then return false,'Invalid refresh page.' end
  local tracker=RequestState(s);local now=ns.Now()
  if now-tracker.localAt<5 then return false,'Wait five seconds between refresh pages.' end
  tracker.localAt=now;local actor,character=ns.me,ns.cdb
  local packet={supply={1,guild,'q',actor..':'..now..':'..math.random(100000,999999),{now,page}}}
  local queued=ns.Send('D',packet,'GUILD',nil,function()
    local current,key=State();return current==s and key==guild and ns.me==actor and ns.cdb==character and Member(actor) and ns.Now()-now<=30
  end)~=false
  return queued,queued and 'Refresh requested: up to 25 records per online responder per page. Offline/old clients and completeness remain unknown.' or 'Refresh unavailable.'
end
local function Commit(kind,id,r)
  local s,guild=State();if not s or s.conflicts[kind..id] then return nil,'Conflicting evidence; no mutation accepted.' end
  if not Parse(kind,id,Wire(kind,r),ns.me) then return nil,'Invalid contract evidence.' end
  if not Merge(ns.me,{1,guild,kind,id,Wire(kind,r)}) then return nil,'Stale, conflicting or full contract store.' end
  local _,message=Publish(kind,id,s[kind][id]);return id,message
end
local function Restock(item,options)
  if type(ns.PreviewRestockTarget)~='function' then return nil,'B12 restock evidence is unavailable.' end
  local report,reason=ns.PreviewRestockTarget(item,options)
  if not report then return nil,reason end
  -- This consumer never applies policy or commits a kit/request.
  local out=Copy(report);ns.RejectRestockTarget(report);return out
end
local function UnknownDemand(report)
  local ledger=report.ledger
  return ledger.availabilityKnown==false or #(ledger.unknownMaterials or {})>0 or #(ledger.stockUncertainty or {})>0
end
local function DemandReason(report)
  local ledger=report.ledger
  local first=(ledger.unknownMaterials or {})[1]
  local reason=first and first.reason
  if not Text(reason,600) then first=(ledger.stockUncertainty or {})[1];reason=first and first.reason end
  if not Text(reason,600) then reason='Recipe/output evidence is unresolved.' end
  local lower=reason:lower()
  local missing=lower:find('not shared',1,true) or lower:find('missing',1,true) or lower:find('outdated',1,true)
    or lower:find('rescan',1,true) or lower:find('identity is unavailable',1,true)
  local action=missing and 'Have the selected crafter rescan and share the profession on the current client, then review again.'
    or 'Review requirements with the crafter or arrange materials manually; exact demand remains unknown.'
  return 'Approved craft material demand is unknown. '..reason..' '..action
end
function ns.PreviewSupplyContract(item,options)
  local s,guild=State();if not s or not ns.IsBankTrusted(ns.me) then return nil,'Current bank officer permission required.' end
  local report,why=Restock(item,options);if not report then return nil,why end
  local unknown=UnknownDemand(report)
  local out={item=item,restock=report,demandKnown=not unknown,reason=unknown and DemandReason(report) or nil}
  if not unknown then out.suggested=math.max(0,report.target-report.ledger.physical) end
  issued[out]={who=ns.me,character=ns.cdb,guild=guild,at=ns.Now(),fingerprint=ns.Canonical(out),options=options and Copy(options)}
  return out
end
function ns.CreateSupplyContract(preview,title,quantity,deadline,recipient)
  local token=issued[preview];local s,guild=State()
  if not token or not s or token.who~=ns.me or token.character~=ns.cdb or token.guild~=guild or ns.Now()<token.at or ns.Now()-token.at>180
    or token.fingerprint~=ns.Canonical(preview) or not ns.IsBankTrusted(ns.me) then return nil,'Proposal or permission changed; review again.' end
  local report,why=Restock(preview.item,token.options)
  if report and not report.ledger.reconciled and UnknownDemand(report) then return nil,DemandReason(report) end
  if not report or ns.Canonical(report)~=ns.Canonical(preview.restock) or not report.ledger.reconciled then return nil,why or 'Stock, policy, history or kit changed; review again.' end
  local now=ns.Now();local id
  repeat id=ns.me..'\031SC:'..now..':'..math.random(100000,999999) until not s.c[id]
  local r={who=ns.me,created=now,item=preview.item,quantity=quantity,deadline=deadline,recipient=recipient,title=title,status='open',t=now,by=ns.me}
  local result,message=Commit('c',id,r);if result then issued[preview]=nil end;return result,message
end
function ns.SupplyContractContext(id)
  local s,guild=State();local c=s and s.c[id]
  return c and {id=id,who=ns.me,character=ns.cdb,guild=guild,t=c.t,pledgeRevision=s.p[id..'\030'..ns.me] and s.p[id..'\030'..ns.me].t or 0}
end
local function Current(id,context)
  local current=ns.SupplyContractContext(id)
  if not current or type(context)~='table' then return false end
  for k,v in pairs(current)do if context[k]~=v then return false end end return true
end
function ns.PledgeSupplyContract(id,quantity,withdraw,context)
  local s=State();local c=s and s.c[id]
  if not c or not Current(id,context) or c.status~='open' or c.deadline<=ns.Now() or s.conflicts['c'..id] then return nil,'Contract changed or deadline passed; review again.' end
  local key=id..'\030'..ns.me;local old=s.p[key]
  if withdraw and not old then return nil,'No own commitment to withdraw.' end
  local r={contract=id,who=ns.me,quantity=withdraw and old.quantity or quantity,status=withdraw and 'withdrawn' or 'active',created=old and old.created or ns.Now(),t=ns.NextVersion(old and old.t),by=ns.me}
  return Commit('p',key,r)
end
local function Receipt(c,id,donor)
  local g=ns.G();local d=g and g.donations[id]
  if not d or d.void or d.dup or ns.Unconf(g,'don',id) or d.item~=c.item or d.who~=donor or d.to~=c.recipient
    or not Int(d.n,1,1000000) or not Int(d.t,c.created,ns.Now()) or not Int(d.u or 0,0,ns.Now()+300) then return end
  return d
end
function ns.SupplyContractView(id)
  local s=State();local c=s and s.c[id];if not c then return end
  local out=Copy(c);out.id=id;out.context=ns.SupplyContractContext(id);out.conflict=s.conflicts['c'..id]==true
  out.pledged=0;out.delivered=0;out.pendingEvidence=0;out.commitments={};out.receipts={};out.verified={}
  for key,p in pairs(s.p)do if p.contract==id then
    local row=Copy(p);row.id=key;row.conflict=s.conflicts['p'..key]==true
    if not out.conflict and p.status=='active' and Member(p.who) and not row.conflict then out.pledged=out.pledged+p.quantity end
    out.commitments[#out.commitments+1]=row
  end end
  for receipt,v in pairs(s.v)do if v.contract==id then
    local d=Receipt(c,receipt,v.who);local pledge=s.p[id..'\030'..v.who]
    local valid=v.status=='verified' and not out.conflict and not s.conflicts['v'..receipt] and Authority(v) and pledge and not s.conflicts['p'..id..'\030'..v.who]
      and pledge.created<=v.donatedAt and d and d.n==v.quantity and d.t==v.donatedAt and (d.u or 0)==v.donationRevision and v.item==c.item and v.recipient==c.recipient
    local row=Copy(v);row.receipt=receipt;row.counted=not not valid;row.late=v.donatedAt>c.deadline;out.verified[#out.verified+1]=row
    if valid then out.delivered=out.delivered+v.quantity elseif v.status=='verified' then out.pendingEvidence=out.pendingEvidence+1 end
  end end
  for key,p in pairs(s.p)do if p.contract==id and p.status=='active' and Member(p.who) and not s.conflicts['p'..key] then
    for receipt in pairs(ns.G().donations)do local d=Receipt(c,receipt,p.who)
      if d and d.t>=p.created and not s.v[receipt] then
        local row={id=receipt,who=p.who,quantity=d.n,at=d.t,late=d.t>c.deadline};out.receipts[#out.receipts+1]=row
        issued[row]={kind='receipt',contract=id,receipt=receipt,donation=ns.Canonical(d),pledge=ns.Canonical(p),actor=ns.me,character=ns.cdb,guild=ns.GuildKey(),at=ns.Now()}
      end
    end
  end end
  table.sort(out.commitments,function(a,b)return a.who<b.who end);table.sort(out.receipts,function(a,b)return a.id<b.id end);table.sort(out.verified,function(a,b)return a.receipt<b.receipt end)
  out.context.progress=ns.Canonical({delivered=out.delivered,pending=out.pendingEvidence,verified=out.verified,commitments=out.commitments})
  out.ledger=ns.BankItemLedger(c.item);out.remaining=math.max(0,c.quantity-out.delivered);out.overdue=c.deadline<=ns.Now()
  return out
end
function ns.VerifySupplyReceipt(id,receipt,context,preview)
  local s=State();local c=s and s.c[id]
  if not c or s.conflicts['c'..id] or not Current(id,context) or c.status~='open' or not ns.IsBankTrusted(ns.me) then return nil,'Current officer and unchanged, nonconflicting open contract required.' end
  local token=type(preview)=='table' and issued[preview]
  local donation=ns.G().donations[receipt];local pledge=token and donation and s.p[id..'\030'..donation.who]
  if not token or token.kind~='receipt' or token.contract~=id or token.receipt~=receipt or token.actor~=ns.me or token.character~=ns.cdb or token.guild~=ns.GuildKey()
    or ns.Now()<token.at or ns.Now()-token.at>180 or not pledge or token.donation~=ns.Canonical(donation) or token.pledge~=ns.Canonical(pledge) then return nil,'Receipt or commitment changed; review again.' end
  for _,row in ipairs(ns.SupplyContractView(id).receipts)do if row.id==receipt then
    local d=Receipt(c,receipt,row.who);issued[preview]=nil
    return Commit('v',receipt,{contract=id,who=row.who,quantity=d.n,donatedAt=d.t,donationRevision=d.u or 0,recipient=d.to,item=d.item,status='verified',t=ns.Now(),by=ns.me})
  end end
  return nil,'Receipt changed, is already allocated or has no eligible opted-in donor.'
end
function ns.RevokeSupplyReceipt(receipt,expected,context)
  local s=State();local v=s and s.v[receipt]
  if not v or not ns.IsBankTrusted(ns.me) or v.t~=expected or not Current(v.contract,context) then return nil,'Current officer, verification revision and character context required.' end
  local r=Copy(v);r.status='revoked';r.t=ns.NextVersion(v.t);r.by=ns.me;return Commit('v',receipt,r)
end
function ns.CloseSupplyContract(id,cancel,context)
  local s=State();local c=s and s.c[id]
  if not c or c.status~='open' or not Current(id,context) or not ns.IsBankTrusted(ns.me) then return nil,'Current officer and unchanged open contract required.' end
  local view=ns.SupplyContractView(id)
  if not cancel and (context.progress~=view.context.progress or view.conflict or view.remaining>0 or view.pendingEvidence>0)then return nil,'Completion requires sufficient current verified donation evidence.'end
  local r=Copy(c);r.status=cancel and 'cancelled' or 'complete';r.t=ns.NextVersion(c.t);r.by=ns.me;return Commit('c',id,r)
end
function ns.SupplyContracts()
  local s=State();local rows={};for id,c in pairs(s and s.c or {})do rows[#rows+1]=ns.SupplyContractView(id)end
  table.sort(rows,function(a,b)if a.deadline~=b.deadline then return a.deadline<b.deadline end return a.id<b.id end);return rows
end
function ns.ShareOwnSupplyContracts()
  local s=State();if not s then return 0,0 end;local sent,refused=0,0
  for _,kind in ipairs({'c','p','v'})do for id,r in pairs(s[kind])do
    if not s.conflicts[kind..id] and (kind=='p' and r.who==ns.me or kind~='p' and ns.IsBankTrusted(ns.me))then local ok=Publish(kind,id,r);if ok then sent=sent+1 else refused=refused+1 end end
  end end return sent,refused
end

-- Private opt-in deadline reminders reuse C07 routing/quiet hours, never send traffic.
function ns.SetSupplyReminder(id,on,context)
  local s=State();if not s or type(on)~='boolean' or not Current(id,context) then return false end
  s.reminders[id]=on or nil;return true
end
local function Reminder(id)
  if type(id)~='string' then return end
  local s=State();local c=s and s.c[id];local p=s and s.p[id..'\030'..ns.me]
  return s and s.reminders[id] and c and c.status=='open' and c.deadline>ns.Now() and c.deadline-ns.Now()<=3600
    and not s.conflicts['c'..id] and p and p.status=='active' and not s.conflicts['p'..id..'\030'..ns.me] and c
end
function ns.CheckSupplyReminders()
  local s=State();if not s then return end
  for id in pairs(s.reminders)do local c=Reminder(id)
    if c then ns.QueueCommunityNotice('reminders','supplycontract',id,'Supply deadline approaching',c.title..' — review your voluntary promise and recorded receipts. No reservation or payment.',c.deadline) end
  end
end
local policy=ns.NotificationPolicyDetails
ns.NotificationPolicyDetails=function(category,key,kind)
  local result=policy(category,key,kind)
  if category=='reminders' and kind=='supplycontract' and not Reminder(key)then result.policy='off';result.reason='supply-inactive';result.message='Supply reminder is no longer applicable.' end
  return result
end
local openNotice=ns.OpenPersonalNotice
ns.OpenPersonalNotice=function(context)
  if context and context.kind=='supplycontract' then
    if not ns.SupplyContractView(context.key) or not ns.OpenSupplyContracts then return false end
    ns.OpenSupplyContracts(context.key);return true
  end
  return openNotice(context)
end
ns.On('PLAYER_LOGIN',function()
  local function Check()ns.CheckSupplyReminders();C_Timer.After(60,Check)end
  C_Timer.After(60,Check)
end)
