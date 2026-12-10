local ADDON, ns = ...
local KIND, TTL, KEEP, SKEW = "v", 300, 630, 30
local MAX_OWNER, MAX_TOTAL = 64, 2048
local FIELDS = {"v","owner","request","revision","issued","expires","on","requestToken","recipient","remaining"}
local function Text(s,n) return ns.IsReadableString(s) and #s>0 and #s<=n and not s:find("[%c]") end
local function Member(who) return IsInGuild() and Text(who,96) and ns.roster[who] ~= nil end
local function Store(create)
  local g=ns.G(); if not g then return end
  if not g.deliveryClaimsV1 and create then g.deliveryClaimsV1={v=1,requests={}} end
  local s=g.deliveryClaimsV1
  if type(s)=="table" and s.v==1 and type(s.requests)=="table" then return s.requests end
end
local function Copy(r)
  local c={}; for _,k in ipairs(FIELDS) do c[k]=r[k] end; return c
end
local function Context(id)
  local g=ns.G(); local r=g and g.requests[id]
  if not r or r.status~="approved" or r.crafter or not ns.PositiveInt(r.item)
    or not ns.PositiveInt(ns.Remaining(r)) or (ns.Unconf and ns.Unconf(g,"req",id)) then
    return nil,"A current, officer-confirmed approved bank item request is required."
  end
  local rawTo=r.to or r.who
  local to=ns.Member(rawTo)
  if not Text(rawTo,96) or not to or rawTo:lower()~=to:lower() or not Member(to) then return nil,"The request recipient is not in the current guild roster." end
  local fields={id=id}
  for _,k in ipairs({"item","qty","delivered","status","who","to","crafter","t","u","by"}) do fields[k]=r[k] end
  return {recipient=to,remaining=ns.Remaining(r),requestToken=ns.Canonical(fields)}
end
local function Prune(rows)
  local now=ns.Now()
  for id,owners in pairs(rows) do
    for owner,r in pairs(owners) do if r.expires+KEEP<now then owners[owner]=nil end end
    if not next(owners) then rows[id]=nil end
  end
end
local function Valid(r)
  if type(r)~="table" or r.v~=1 or not Text(r.owner,96) or not Text(r.request,128)
    or not Text(r.recipient,96) or not Text(r.requestToken,1024) or type(r.on)~="boolean"
    or not ns.PositiveInt(r.remaining) then return false end
  local now=ns.Now()
  for _,k in ipairs({"revision","issued","expires"}) do if not ns.PositiveInt(r[k],1e12) then return false end end
  if r.issued>now+SKEW or r.revision<r.issued or r.revision>now+SKEW then return false end
  if r.on then return r.expires==r.issued+TTL and r.expires>now end
  return r.expires==r.issued and r.issued+KEEP>=now
end
-- Bind the unreleased v1 envelope to its exact guild. Missing/older unbound
-- envelopes fail closed; no live request or ordinary sync field is migrated.
local function Bound(payload)
  return type(payload)=='table' and payload.v==1 and Text(payload.guild,200) and payload.guild==ns.GuildKey()
end
local function SendClaim(record,query,channel,target)
  local guild=ns.GuildKey()
  if not Text(guild,200) then return false end
  local payload={v=1,guild=guild,record=record,query=query}
  return ns.Send(KIND,payload,channel,target,function()
    return ns.GuildKey()==guild and Member(ns.me) and (not record or Valid(record) and (not record.on or ns.IsBankTrusted(ns.me)))
  end)
end
local function Newer(a,b)
  if not b or a.revision~=b.revision then return not b or a.revision>b.revision end
  if a.on~=b.on then return not a.on end -- release wins an equal-revision collision
  return ns.Canonical(a)>ns.Canonical(b)
end
function ns.MergeDeliveryClaim(sender,payload,channel)
  if (channel~="GUILD" and channel~="WHISPER") or not Member(sender) or not Bound(payload) then return false end
  local r=payload.record
  if not Valid(r) or r.owner~=sender then return false end
  local existing=Store(); local old=existing and existing[r.request] and existing[r.request][sender]
  if r.on and not ns.IsBankTrusted(sender) then return false end
  if not r.on and not old and not ns.IsBankTrusted(sender) then return false end
  r=Copy(r)
  if not Newer(r,old) then return false end
  local rows=Store(true); if not rows then return false end
  Prune(rows)
  local total,own=0,0
  for _,owners in pairs(rows) do for owner in pairs(owners) do total=total+1; if owner==sender then own=own+1 end end end
  if not old and (total>=MAX_TOTAL or own>=MAX_OWNER) then return false end
  rows[r.request]=rows[r.request] or {}; rows[r.request][sender]=r
  ns.Changed()
  -- Refresh an existing advisory draft panel; never create attachments or send.
  local prepared=ns.MemberMailDraftSnapshot and ns.MemberMailDraftSnapshot()
  if prepared and ns.MailboxOpen() then ns.BeginBankMailReview(prepared.recipient,true) end
  return true
end
function ns.DeliveryClaimEvidence(id)
  local context,why=Context(id)
  local out={v=1,request=id,advisory=true,exclusive=false,records={},active={},status="none",context=context}
  local rows=Store(); local now=ns.Now()
  for owner,r in pairs(rows and rows[id] or {}) do
    local state
    if not r.on then state="released"
    elseif r.expires<=now then state="expired"
    elseif r.issued>now+SKEW then state="clock_uncertain"
    elseif not Member(owner) or not ns.IsBankTrusted(owner) then state="authority_changed"
    elseif not context or r.requestToken~=context.requestToken or r.recipient~=context.recipient or r.remaining~=context.remaining then state="request_changed"
    else state="active" end
    local line={owner=owner,revision=r.revision,expires=r.expires,status=state}
    out.records[#out.records+1]=line
    if state=="active" then out.active[#out.active+1]=line end
  end
  local function sort(a,b) return a.owner<b.owner end
  table.sort(out.records,sort);table.sort(out.active,sort)
  if not context then out.status="unavailable";out.message=why
  elseif #out.active>1 then out.status="competing";out.message="Competing advisory claims. Coordinate with the listed owners before preparing or sending."
  elseif #out.active==1 then
    out.status=out.active[1].owner==ns.me and "mine" or "other"
    out.message="Advisory claim by "..out.active[1].owner.." until "..date("%H:%M:%S",out.active[1].expires)..". This is not exclusive ownership or proof of delivery."
  else out.message="No active claim is recorded here. Other clients may be offline, delayed or unsupported; this is not a reservation." end
  out.fingerprint=ns.Canonical({status=out.status,records=out.records})
  return out
end
function ns.ClaimDelivery(id)
  if not Text(id,128) or not Member(ns.me) or not ns.IsBankTrusted(ns.me) then return false,"Current bank fulfilment permission is required." end
  local context,why=Context(id); if not context then return false,why end
  local evidence=ns.DeliveryClaimEvidence(id)
  if evidence.status=="other" or evidence.status=="competing" then return false,evidence.message end
  local rows=Store();local old=rows and rows[id] and rows[id][ns.me]
  local now=ns.Now()
  local r={v=1,owner=ns.me,request=id,revision=ns.NextVersion(old and old.revision),issued=now,expires=now+TTL,on=true,
    requestToken=context.requestToken,recipient=context.recipient,remaining=context.remaining}
  if not ns.MergeDeliveryClaim(ns.me,{v=1,guild=ns.GuildKey(),record=r},"GUILD") then return false,"Claim could not be recorded. Check the clock or claim storage limit." end
  local queued=SendClaim(r)
  return true,queued==false and "Claim recorded locally; announcement could not be queued. Refresh and coordinate before proceeding."
    or "Advisory claim recorded for five minutes. Announcement is not acknowledgement by other clients."
end
function ns.ReleaseDeliveryClaim(id)
  local rows=Store();local old=rows and rows[id] and rows[id][ns.me]
  if not old or not Member(ns.me) then return false,"No claim owned by this character is recorded." end
  local r=Copy(old);r.on=false;r.issued=ns.Now();r.expires=r.issued;r.revision=ns.NextVersion(old.revision)
  if not ns.MergeDeliveryClaim(ns.me,{v=1,guild=ns.GuildKey(),record=r},"GUILD") then return false,"Release could not be recorded; check the clock." end
  SendClaim(r)
  return true,"Your advisory claim was released. Other owners' records are unchanged."
end
local replies={}
function ns.RefreshDeliveryClaims()
  if not Member(ns.me) then return false end
  SendClaim(nil,true)
  return true -- requested only, never a complete-fleet acknowledgement
end
ns.comm[KIND]=function(sender,payload,channel)
  if not Bound(payload) or not Member(sender) or (channel~="GUILD" and channel~="WHISPER") then return end
  if payload.query==true then
    local g=ns.G(); local now=ns.Now(); local previous=replies[sender]
    if previous and previous.guild==g and now-previous.at<30 then return end
    replies[sender]={guild=g,at=now}
    local rows=Store(); if not rows then return end
    local ids={};for id,owners in pairs(rows) do if owners[ns.me] then ids[#ids+1]=id end end;table.sort(ids)
    for i=1,math.min(#ids,MAX_OWNER) do
      local r=rows[ids[i]][ns.me]
      if Valid(r) and (not r.on or ns.IsBankTrusted(ns.me)) then SendClaim(r,nil,"WHISPER",sender) end
    end
  else return ns.MergeDeliveryClaim(sender,payload,channel) end
end

-- Focused B01 hooks: changed evidence invalidates previews; known conflicts block
-- addon preparation/review only. Never hook SendMail or the native Send button.
local function Annotate(report)
  local evidence,token={},{}
  for _,row in ipairs(report.rows or {}) do
    local e=ns.DeliveryClaimEvidence(row.id); evidence[#evidence+1]=e;token[#token+1]={id=row.id,fingerprint=e.fingerprint}
    if e.status=="other" or e.status=="competing" then report.blockers[#report.blockers+1]=e.message end
  end
  table.sort(token,function(a,b) return a.id<b.id end)
  report.deliveryClaims={v=1,fingerprint=ns.Canonical(token),evidence=evidence,exclusive=false}
end
local preflight=ns.MemberMailPreflight
ns.MemberMailPreflight=function(target)
  local report=preflight(target); Annotate(report)
  report.fingerprint=ns.Canonical({inventory=report.fingerprint,claims=report.deliveryClaims.fingerprint})
  report.canPrepare=report.canPrepare and #report.blockers==0
  return report
end
local draft=ns.ValidateMemberMailDraft
ns.ValidateMemberMailDraft=function(snapshot)
  snapshot=snapshot or ns.MemberMailDraftSnapshot()
  local report=draft(snapshot); Annotate(report)
  if snapshot and (not snapshot.deliveryClaims or snapshot.deliveryClaims.v~=1 or snapshot.deliveryClaims.fingerprint~=report.deliveryClaims.fingerprint) then
    report.blockers[#report.blockers+1]="Delivery claim evidence changed or is missing. Review the current request and coordinate before sending."
  end
  report.canSend=report.canSend and #report.blockers==0
  return report
end
