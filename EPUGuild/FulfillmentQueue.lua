local ADDON, ns = ...
local notes, noteGuild, attempt = {}, nil, nil
local function Notes()
  local key=ns.GuildKey()
  if noteGuild~=key then notes={};noteGuild=key;attempt=nil end
  return notes
end
local function Recipient(raw)
  if not ns.IsReadableString(raw) then return end
  local who=ns.Member(raw)
  if who and raw:lower()==who:lower() then return who end
end
local function Remember(who)
  if ns.cdb then ns.cdb.fulfillmentResume={v=1,guild=ns.GuildKey(),recipient=who} end
end
function ns.FulfillmentResumeRecipient()
  local r=ns.cdb and ns.cdb.fulfillmentResume
  if type(r)=="table" and r.v==1 and r.guild==ns.GuildKey() then return Recipient(r.recipient) end
end
function ns.ClearFulfillmentResume()
  if ns.cdb then ns.cdb.fulfillmentResume=nil end
  if ns.RefreshFulfillmentQueue then ns.RefreshFulfillmentQueue() end
end
local function Note(who,state)
  if not who then return end
  Notes()[who]={state=state,at=ns.Now()}
  if ns.RefreshFulfillmentQueue then ns.RefreshFulfillmentQueue() end
end
function ns.FulfillmentQueueSnapshot()
  local result={groups={},requestCount=0,approved=0,pending=0,remaining=0,mailbox=ns.MailboxOpen(),trusted=ns.IsBankTrusted(ns.me),
    notice="Carried stock is shared between rows, not reserved. Claims are advisory. Preparing is not delivery."}
  local g=ns.G();local groups={}
  for id,r in pairs(g and g.requests or {}) do
    if r.item and not r.crafter and ns.IsActiveRequest(r) and ns.Remaining(r)>0 then
      local who=Recipient(r.to or r.who)
      local key=who or ("request:"..id)
      local group=groups[key]
      if not group then
        group={key=key,recipient=who,label=who or tostring(r.to or r.who or "Unknown recipient"),ids={},approvals={},pending=0,approved=0,remaining=0}
        groups[key]=group;result.groups[#result.groups+1]=group
      end
      group.ids[#group.ids+1]=id;group.remaining=group.remaining+ns.Remaining(r)
      result.requestCount=result.requestCount+1;result.remaining=result.remaining+ns.Remaining(r)
      if r.status=="approved" then
        group.approved=group.approved+1;result.approved=result.approved+1
        group.approvals[#group.approvals+1]={id=id,by=r.by,revision=r.u,remaining=ns.Remaining(r),item=r.item}
      else group.pending=group.pending+1;result.pending=result.pending+1 end
    end
  end
  local prepared=ns.MemberMailDraftSnapshot()
  local currentNotes=Notes()
  for _,group in ipairs(result.groups) do
    table.sort(group.ids);table.sort(group.approvals,function(a,b) return a.id<b.id end)
    group.items,group.blockers,group.claims,group.stock={},{},{},{}
    group.ready,group.missing,group.quantityBasis=0,0,"carried for next mail"
    if group.recipient and group.approved>0 then
      local report=ns.MemberMailPreflight(group.recipient)
      group.items,group.blockers=report.items,report.blockers
      group.ready,group.missing=report.totalReady,report.totalMissing
      group.claims=report.deliveryClaims and report.deliveryClaims.evidence or {}
      for _,item in ipairs(group.items) do group.stock[item.item]=ns.BankStockEvidence(item.item) end
      if prepared and prepared.recipient==group.recipient and result.mailbox then
        group.draft=ns.ValidateMemberMailDraft(prepared)
        group.items,group.ready,group.missing=group.draft.items,group.draft.totalReady,group.draft.totalMissing
        group.quantityBasis="attached in current draft"
        group.status=group.draft.canSend and "Review prepared draft" or "Draft needs review"
        group.nextStep="Review current recipient, attachments and warnings. Use WoW's Send button only after checking."
      elseif not result.mailbox then
        group.status="Mailbox closed";group.nextStep="Open a mailbox, then resume a fresh delivery preview."
      elseif #group.blockers>0 then
        group.status="Blocked";group.nextStep=group.blockers[1]
      elseif group.ready>0 then
        group.status=group.missing>0 and "Partial stock ready" or "Ready to review"
        group.nextStep="Review this recipient, then explicitly prepare a draft. Missing quantities remain open."
      else group.status="Waiting for carried stock";group.nextStep="Bring unlocked, mailable items to your bags; bank snapshots are not carried stock." end
    else
      group.status="Requests need review"
      group.nextStep=group.recipient and "Review pending approvals before preparing delivery." or "Correct the full recipient on the request before preparing delivery."
    end
    local note=group.recipient and currentNotes[group.recipient]
    if note then
      group.lastAttempt={state=note.state,at=note.at}
      if note.state=="failed" then group.recovery="Mail failed. Requests stay open; review any retained draft before retrying."
      elseif note.state=="closed" then group.recovery="Mailbox closed. Reopen it and recheck current requests, bags and draft."
      elseif note.state=="prepare_blocked" then group.recovery="Preparation did not produce a verified draft. Check locks, quantities, bag space and the current mail draft."
      elseif note.state=="send_reported" then group.recovery="WoW reported mail success. Remaining quantities shown here come from current request records."
      else group.recovery="Draft preparation was requested. Viewing or preparing never proves delivery." end
    end
  end
  table.sort(result.groups,function(a,b) if a.label~=b.label then return a.label<b.label end return a.key<b.key end)
  result.savedChoice=ns.FulfillmentResumeRecipient()
  for _,group in ipairs(result.groups) do if group.recipient==result.savedChoice then result.resume=result.savedChoice;break end end
  return result
end
function ns.OpenFulfillmentRecipient(key)
  if not ns.IsBankTrusted(ns.me) then return false,"Only current bank managers can prepare request deliveries." end
  local found
  for _,group in ipairs(ns.FulfillmentQueueSnapshot().groups) do if group.key==key then found=group;break end end
  if not found then return false,"No remaining requests match this row. Refresh the queue." end
  if found.recipient then Remember(found.recipient) end
  ns.UI:Show()
  if not found.recipient or found.approved==0 then ns.UI:OpenDetails("request",found.ids[1])
  else
    local prepared=ns.MemberMailDraftSnapshot()
    ns.UI:OpenDetails(prepared and prepared.recipient==found.recipient and ns.MailboxOpen() and "membermaildraft" or "membermail",found.recipient)
  end
  return true
end
local mail=ns.MailMemberRequests
ns.MailMemberRequests=function(target,snapshot)
  local who=Recipient(target)
  local total,report,reason=mail(target,snapshot)
  if who then
    Remember(who);Note(who,total and total>0 and "prepared" or "prepare_blocked")
    if total and total>0 then attempt={recipient=who,guild=ns.GuildKey()} end
  end
  return total,report,reason
end
for event,state in pairs({MAIL_FAILED="failed",MAIL_CLOSED="closed",MAIL_SEND_SUCCESS="send_reported"}) do
  local value=state
  ns.On(event,function()
    local who=attempt and attempt.guild==ns.GuildKey() and attempt.recipient
    if value=="closed" then who=who or ns.FulfillmentResumeRecipient() end
    Note(who,value)
    if value=="closed" or value=="send_reported" then attempt=nil end
  end)
end
