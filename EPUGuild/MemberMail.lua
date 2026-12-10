-- Combine approved bank requests for one recipient without expanding quantities.
local ADDON, ns = ...
function ns.MemberMailPlan(target)
  local g=ns.G(); local rows={}
  target=ns.Member(target)
  if not g or not target then return rows end
  for id,r in pairs(g.requests) do
    if not r.crafter and r.item and r.status=="approved" and (r.to or r.who)==target and ns.Remaining(r)>0 then
      rows[#rows+1]={id=id,r=r}
    end
  end
  table.sort(rows,function(a,b) if a.r.t~=b.r.t then return (a.r.t or 0)<(b.r.t or 0) end return a.id<b.id end)
  return rows
end
local function GroupItems(rows)
  local items, order, ids = {}, {}, {}
  for _, row in ipairs(rows) do
    local item = row.r.item
    if not items[item] then order[#order+1] = item; items[item] = 0 end
    items[item] = items[item] + ns.Remaining(row.r)
    ids[row.id] = true
  end
  return items, order, ids
end

function ns.MemberMailPreview(rows)
  local items, order = GroupItems(rows)
  local lines, slots = {}, ATTACHMENTS_MAX_SEND or 12
  for _, item in ipairs(order) do
    local count
    count, slots = ns.PreviewMailItem(item, items[item], slots)
    lines[#lines+1] = {item=item, ready=count, remaining=items[item]}
  end
  return lines
end

local prepared
local function CopyRows(rows)
  local copy={}
  for _,row in ipairs(rows) do
    local r={}
    for _,field in ipairs({"item","qty","delivered","status","who","to","crafter","t","u","by","note"}) do r[field]=row.r[field] end
    copy[#copy+1]={id=row.id,r=r}
  end
  return copy
end
local function RequestsFingerprint(rows) return ns.Canonical(CopyRows(rows)) end
local function AddBlocker(report,text) report.blockers[#report.blockers+1]=text end

-- Immutable-by-convention copies: callers can retain this across UI refreshes;
-- request rows never alias the live guild records. Fingerprints are comparison
-- tokens, not authority or a stock reservation.
function ns.MemberMailPreflight(target)
  local report={recipient=ns.Member(target),rows={},items={},blockers={},totalReady=0,totalMissing=0,
    attachmentSlots=0,postageKnown=false,postageBasis="Available from the game after preparing the draft"}
  if not report.recipient then AddBlocker(report,"Choose a current guild member.") end
  if not ns.IsBankTrusted(ns.me) then AddBlocker(report,"Only officers and trusted bank characters can prepare bank request mail.") end
  if not ns.MailboxOpen() then AddBlocker(report,"Open a mailbox first. Requested items must be in this character's bags.") end
  report.rows=CopyRows(ns.MemberMailPlan(report.recipient))
  report.requestFingerprint=RequestsFingerprint(report.rows)
  if #report.rows==0 then AddBlocker(report,"No approved bank requests remain for this recipient.") end
  local capacity=ATTACHMENTS_MAX_SEND or 12
  local slots=capacity
  local quantities,order=GroupItems(report.rows)
  for _,item in ipairs(order) do
    local before=slots
    -- PreviewMailItem reads unlocked, mailable bag stacks without moving them.
    local ready; ready,slots=ns.PreviewMailItem(item,quantities[item],slots)
    local entry={item=item,remaining=quantities[item],ready=ready,missing=quantities[item]-ready,attachmentSlots=before-slots}
    report.items[#report.items+1]=entry
    report.totalReady=report.totalReady+ready; report.totalMissing=report.totalMissing+entry.missing
  end
  report.attachmentSlots=capacity-slots
  report.fingerprint=ns.Canonical({recipient=report.recipient,requests=report.requestFingerprint,items=report.items,capacity=capacity})
  local draft=ns.ReadBankMailDraft()
  if draft.preparing then AddBlocker(report,"EPU is still preparing attachments. Wait for the draft to finish.") end
  if draft.attachmentSlots>0 or draft.pending then AddBlocker(report,"This mail already has attachments. Send or remove them before preparing another request.") end
  if (type(GetSendMailMoney)=="function" and draft.money==nil) or (type(GetSendMailCOD)=="function" and draft.cod==nil) then
    AddBlocker(report,"Gold or COD information is unavailable. Reopen the mailbox before preparing a request.")
  end
  if (draft.money and draft.money>0) or (draft.cod and draft.cod>0) then AddBlocker(report,"This mail already contains gold or COD. Clear it before preparing a request.") end
  if report.totalReady==0 and #report.rows>0 then AddBlocker(report,"No requested items are ready in unlocked, mailable bag stacks.") end
  report.canPrepare=#report.blockers==0 and report.totalReady>0
  return report
end
function ns.MemberMailDraftSnapshot() return prepared end
function ns.ClearMemberMailDraftSnapshot() prepared=nil end

-- Explicit review of an already prepared draft. Nothing here hooks or replaces
-- SendMail/Blizzard's Send button: only the player and game can send this draft.
function ns.ValidateMemberMailDraft(snapshot)
  snapshot=snapshot or prepared
  local report={recipient=snapshot and snapshot.recipient,rows=snapshot and CopyRows(snapshot.rows) or {},
    items={},blockers={},totalReady=0,totalMissing=0,reviewOnly=true}
  local actual=ns.ReadBankMailDraft()
  report.actualRecipient=actual.recipient
  report.attachmentSlots=actual.attachmentSlots
  report.postage,report.postageKnown=actual.postage,actual.postageKnown
  report.postageBasis="Game's current draft"
  if not snapshot then AddBlocker(report,"Prepare a bank request draft before reviewing it.") end
  if not ns.IsBankTrusted(ns.me) then AddBlocker(report,"This character no longer has bank fulfilment permission.") end
  if not ns.MailboxOpen() then AddBlocker(report,"The mailbox is closed.") end
  if snapshot and (not ns.Member(snapshot.recipient) or actual.recipient:lower()~=snapshot.recipient:lower()) then
    AddBlocker(report,"Recipient changed. Do not send this draft until you have checked the full recipient name.")
  end
  if actual.pending or actual.preparing then AddBlocker(report,"Attachment quantities are still unverified. Wait before sending.") end
  if actual.money==nil or actual.cod==nil then AddBlocker(report,"Gold or COD information is unavailable. Check the game's draft before sending.")
  elseif actual.money>0 or actual.cod>0 then AddBlocker(report,"This request draft contains gold or COD. Review and clear it before sending.") end
  local current={}
  local g=ns.G()
  for _,row in ipairs(report.rows) do
    local r=g and g.requests[row.id]
    if r then current[#current+1]={id=row.id,r=r} end
  end
  if snapshot and RequestsFingerprint(current)~=snapshot.requestFingerprint then AddBlocker(report,"Requests changed after this draft was prepared. Recheck remaining quantities before sending.") end
  local expectedWanted,order=GroupItems(report.rows)
  local validCurrent={}
  for _,row in ipairs(current) do
    local r=row.r
    if r.item and not r.crafter and r.status=="approved" and (r.to or r.who)==report.recipient then validCurrent[#validCurrent+1]=row end
  end
  local wanted,currentOrder=GroupItems(validCurrent)
  for _,item in ipairs(currentOrder) do if not expectedWanted[item] then order[#order+1]=item end end
  local planned={}; for _,line in ipairs(snapshot and snapshot.items or {}) do planned[line.item]=line.ready end
  for _,item in ipairs(order) do
    local ready=actual.items[item] or 0
    local remaining=wanted[item] or 0
    local entry={item=item,remaining=remaining,requestedAtPrepare=expectedWanted[item] or 0,ready=ready,missing=math.max(0,remaining-ready)}
    report.items[#report.items+1]=entry
    report.totalReady=report.totalReady+ready; report.totalMissing=report.totalMissing+entry.missing
    if ready~=(planned[item] or 0) then AddBlocker(report,"Attachments changed after preparation. Review "..ns.ItemName(item,true).." before sending.") end
  end
  for item in pairs(actual.items) do if not wanted[item] then AddBlocker(report,"An unrequested item is attached: "..ns.ItemName(item,true)..".") end end
  if not report.postageKnown then AddBlocker(report,"Postage is unavailable. Check the game's displayed cost before sending.")
  elseif actual.balance and actual.balance<report.postage then AddBlocker(report,"Not enough gold for the game's current postage.") end
  if report.totalReady==0 then AddBlocker(report,"No verified requested items are attached.") end
  report.canSend=#report.blockers==0
  return report
end
ns.On("MAIL_CLOSED",function() prepared=nil end)
ns.On("MAIL_SEND_SUCCESS",function() prepared=nil end)

function ns.BankFulfillmentQueue()
  local queue = {ready={}, pull={}, restock={}, review={}, unknown={}}
  local recipients = {}
  for id, request in pairs((ns.G() or {}).requests or {}) do
    if request.item and not request.crafter and ns.IsActiveRequest(request) then
      if request.status == "approved" then
        local who = request.to or request.who
        if ns.Member(who) then recipients[who] = true else queue.review[#queue.review+1] = id end
      else
        queue.review[#queue.review+1] = id
      end
    end
  end
  for who in pairs(recipients) do
    local rows = ns.MemberMailPlan(who)
    local group = {who=who, rows=rows, preview=ns.MemberMailPreview(rows), short=0}
    local ready = false
    for _, entry in ipairs(group.preview) do if entry.ready > 0 then ready = true; break end end
    local bankAvailable = false
    for _, row in ipairs(rows) do
      local short,reason = ns.RequestRestock(row.id)
      if short==nil then group.stockUnknown=reason;group.shortKnown=false else group.short=group.short+short;if short<ns.Remaining(row.r) then bankAvailable=true end end
    end
    local category = ready and queue.ready or group.stockUnknown and queue.unknown or bankAvailable and queue.pull or queue.restock
    category[#category+1] = group
  end
  for _, groups in ipairs({queue.ready, queue.pull, queue.restock, queue.unknown}) do
    table.sort(groups, function(a,b) return a.who < b.who end)
  end
  table.sort(queue.review)
  return queue
end

function ns.MailMemberRequests(target,snapshot)
  local report=ns.MemberMailPreflight(target)
  if snapshot and snapshot.fingerprint~=report.fingerprint then
    ns.Print("The delivery preview changed. Recheck recipient, requests and available bag quantities before preparing the draft.")
    return nil,report,"stale"
  end
  if not report.canPrepare then
    ns.Print(report.blockers[1] or "No requested items are ready to mail.")
    return nil,report,"blocked"
  end
  target=report.recipient
  local rows=report.rows
  if not ns.MailIsEmpty() then return end
  if MailFrameTab2 and not SendMailFrame:IsShown() then MailFrameTab2:Click() end
  if SendMailNameEditBox then SendMailNameEditBox:SetText(target) end
  if SendMailSubjectEditBox then SendMailSubjectEditBox:SetText("Guild bank: "..#rows.." requests") end
  prepared=nil
  ns.BeginBankMailReview(target)
  if ClearCursor then ClearCursor() end
  local items,order,ids=GroupItems(rows)
  ns.mailRequestID=nil; ns.mailRequestIDs=ids
  local index,total,missing=1,0,0
  for _,item in ipairs(order) do
    local n,nextIndex=ns.AttachExactMailItem(item,items[item],index)
    index=nextIndex; total=total+n; missing=missing+items[item]-n
  end
  if total==0 then
    ns.mailRequestIDs=nil
    return ns.Print("No requested items could be attached. Check unlocked, mailable items in your bags.")
  end
  prepared=report
  ns.BeginBankMailReview(target,true)
  ns.Print("Prepared "..total.." item(s) for "..target.." across "..#rows.." approved request(s). Review the draft, then click Send."
    ..(missing>0 and (" "..missing.." item(s) are still missing or exceed the mail attachment limit; those quantities stay open.") or ""))
  return total,ns.ValidateMemberMailDraft(report)
end
