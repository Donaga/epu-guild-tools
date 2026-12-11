-- Contextual, observation-driven walkthroughs. Actions only open existing UI;
-- request creation, signup, mail preparation/sending and reload stay manual.
local _,ns=...
local active
local issued=setmetatable({},{__mode="k"})
local kinds={request=true,signup=true,delivery=true}
local stepIDs={request={browse=true,recipient=true,created=true,status=true},signup={event=true,response=true,native=true},delivery={request=true,preview=true,draft=true,review=true}}
local function Panel(kind,key)
  return ns.UI and ns.UI:IsShown() and ns.UI.details and ns.UI.details.kind==kind and (key==nil or ns.UI.details.key==key)
end
local function SaveProgress(ctx,step,dismissed)
  if not ns.cdb then return false end
  local saved=ns.cdb.walkthroughs
  if type(saved)=="table" and saved.version~=1 then return false end
  if type(saved)~="table" then saved={version=1,guides={}};ns.cdb.walkthroughs=saved end
  saved.guides=type(saved.guides)=="table" and saved.guides or {}
  local record=type(saved.guides[ctx.kind])=="table" and saved.guides[ctx.kind] or {skipped={}}
  record.skipped=type(record.skipped)=="table" and record.skipped or {}
  if step then record.skipped[step]=true end
  if dismissed then record.dismissed=true end
  saved.guides[ctx.kind]=record
  return true
end
function ns.WalkthroughPrivateProgress(kind)
  local saved=ns.cdb and ns.cdb.walkthroughs;local record=type(saved)=="table" and saved.version==1 and type(saved.guides)=="table" and saved.guides[kind]
  local result={dismissed=false,skipped={}}
  if type(record)=="table" then
    result.dismissed=record.dismissed==true
    for step,on in pairs(type(record.skipped)=="table" and record.skipped or {}) do if stepIDs[kind] and stepIDs[kind][step] and on==true then result.skipped[step]=true end end
  end
  return result
end
local function RequestIdentity(r)
  return ns.Canonical({who=r.who,to=r.to,item=r.item,qty=r.qty,crafter=r.crafter,t=r.t,made=r.made})
end
local function EventIdentity(r)
  return ns.Canonical({who=r.who,title=r.title,starts=r.starts,ends=r.ends,created=r.created})
end
local function SetRequest(ctx,id,r)
  ctx.request=id;ctx.item=r.item;ctx.identity=RequestIdentity(r)
end
local function RelevantRequest(r)
  return type(r)=="table" and not r.crafter and (r.who==ns.me or (r.to or r.who)==ns.me or (r.made==ns.me and ns.IsBankTrusted(ns.me)))
end
local function Context(ctx)
  if not ctx or ctx~=active or ctx.character~=ns.cdb or ctx.who~=ns.me or ctx.guild~=ns.GuildKey() then return nil,"Character or guild context changed. Start the guide again." end
  if ctx.invalid then return nil,ctx.invalid end
  local g=ns.G();if not g then return nil,"Guild data is unavailable." end
  if ctx.kind=="delivery" and not ns.IsBankTrusted(ns.me) then ctx.invalid="Bank permission changed. Delivery guidance is unavailable.";return nil,ctx.invalid end
  if ctx.request then
    local r=g.requests[ctx.request]
    if type(r)~="table" or not ns.IsActiveRequest(r) or ns.Remaining(r)<=0 or RequestIdentity(r)~=ctx.identity
      or ctx.kind=="request" and not RelevantRequest(r) or ctx.kind=="delivery" and (r.crafter or r.status~="approved") then
      ctx.invalid="The request ended or its recipient/quantity/context changed. Start a new guide; this is not delivery proof.";return nil,ctx.invalid
    end
  end
  if ctx.event then
    local event=(g.guildEvents or {})[ctx.event]
    if type(event)~="table" or event.status~="scheduled" or event.ends<=ns.Now() or EventIdentity(event)~=ctx.identity then
      ctx.invalid="The event ended, was cancelled or changed. Reopen it and start a new guide.";return nil,ctx.invalid
    end
  end
  return g
end
function ns.BeginWalkthrough(kind,subject)
  if not kinds[kind] or not ns.cdb or not ns.GuildKey() or not ns.Member(ns.me) then return nil,"Choose a guide on a current guild character." end
  if kind=="delivery" and not ns.IsBankTrusted(ns.me) then return nil,"Only current bank managers can use delivery guidance." end
  local ctx={kind=kind,who=ns.me,character=ns.cdb,guild=ns.GuildKey(),startedAt=ns.Now(),baseline={},seen={},skipped={}}
  subject=type(subject)=="table" and subject or {}
  local g=ns.G()
  if kind=="request" then
    if subject.request then
      local r=g.requests[subject.request]
      if not RelevantRequest(r) or not ns.IsActiveRequest(r) or ns.Remaining(r)<=0 then return nil,"Choose your active request." end
      SetRequest(ctx,subject.request,r)
    elseif subject.item then
      if not ns.CanBankRequest(subject.item) then return nil,"Choose a currently requestable Bank item." end
      ctx.item=subject.item
    end
    for id in pairs(g.requests) do ctx.baseline[id]=true end
  elseif kind=="signup" and subject.event then
    local event=(g.guildEvents or {})[subject.event]
    if type(event)~="table" or event.status~="scheduled" or event.ends<=ns.Now() then return nil,"Choose an active event." end
    ctx.event=subject.event;ctx.identity=EventIdentity(event)
  elseif kind=="delivery" and subject.request then
    local r=g.requests[subject.request]
    if type(r)~="table" or r.crafter or r.status~="approved" or ns.Remaining(r)<=0 then return nil,"Choose an approved bank request with items remaining." end
    SetRequest(ctx,subject.request,r)
  end
  active=ctx
  return true
end
local function Composer(ctx)
  if not ns.UI or not ns.UI:IsShown() or ns.UI.view~="requests" then return end
  local item=ns.ItemID(ns.UI.itemBox:GetText());local quantity=tonumber(ns.UI.qtyBox:GetText())
  if not item or item~=ctx.item or not ns.PositiveInt(quantity,1000) then return end
  local recipient=ns.UI:ForTarget()
  if ns.UI.forBox:IsShown() then
    local typed=ns.UI.forBox:GetText():match("^%s*(.-)%s*$")
    if typed~="" and typed:lower()~="me" then recipient=ns.FindMember(typed) end
  end
  if not recipient or not ns.Member(recipient) then return end
  return {item=item,quantity=quantity,recipient=recipient}
end
local function Evaluate(ctx)
  local g,reason=Context(ctx);if not g then return nil,reason end
  if ctx.kind=="request" then
    if not ctx.item and Panel("item") and ns.CanBankRequest(ns.UI.details.key) then ctx.item=ns.UI.details.key end
    if not ctx.request and ctx.item then
      local choices={};for id,r in pairs(g.requests) do
        if type(r)=="table" and not ctx.baseline[id] and RelevantRequest(r) and r.item==ctx.item and ns.IsActiveRequest(r) and ns.StampOK(r.t) and r.t>=ctx.startedAt then choices[#choices+1]=id end
      end
      table.sort(choices);local id=choices[1];if id then SetRequest(ctx,id,g.requests[id]) end
    end
  elseif ctx.kind=="signup" and not ctx.event and Panel("event") then
    local id=ns.UI.details.key;local event=(g.guildEvents or {})[id]
    if event and event.status=="scheduled" and event.ends>ns.Now() then ctx.event=id;ctx.identity=EventIdentity(event) end
  elseif ctx.kind=="delivery" and not ctx.request and Panel("request") then
    local id=ns.UI.details.key;local r=g.requests[id]
    if r and not r.crafter and r.status=="approved" and ns.Remaining(r)>0 then SetRequest(ctx,id,r) end
  end
  local report={kind=ctx.kind,title=ctx.kind=="request" and "Request and recipient" or ctx.kind=="signup" and "Event signup" or "Bank delivery review",steps={},
    limitation="Discord is not live here. Internet updates may need a helper login or /reload, then guild sync. This guide never forces a reload or claims an import/delivery succeeded."}
  local actions,acks,basis={},{},{}
  local function Step(id,title,text,done,action,ack)
    local row={id=id,title=title,text=text,observed=done==true,skipped=ctx.skipped[id]==true,canOpen=action~=nil,canAcknowledge=ack~=nil}
    report.steps[#report.steps+1]=row;actions[id]=action;acks[id]=ack
  end
  if ctx.kind=="request" then
    local r=ctx.request and g.requests[ctx.request];local composer=Composer(ctx)
    if ctx.item and (Panel("item",ctx.item) or composer or r) then ctx.seen.browse=true end
    local values=r and {item=r.item,quantity=r.qty,recipient=r.to or r.who} or composer
    local recipientBasis=values and ns.Canonical(values)
    Step("browse","Choose the Bank item","Open Bank and select a stocked or historically requestable item. Equipment must actually be in stock.",ctx.seen.browse,
      {kind=ctx.item and "item" or "bank",key=ctx.item})
    Step("recipient","Check quantity and full recipient",values and ("Quantity "..values.quantity.."; mail to "..values.recipient..". The composer defaults to your current toon; use Mail to to choose an alt, or Change recipient + Save changes on a pending request.") or
      "On Requests, enter the quantity and inspect Mail to. It defaults to your current toon; click it to choose an alt. No request is created by this guide.",
      recipientBasis and ctx.recipientReviewed==recipientBasis,{kind=r and "request" or "composer",key=ctx.request},recipientBasis and (composer or r and Panel("request",ctx.request)) and {kind="recipient",basis=recipientBasis})
    Step("created","Create in the real request form",r and ("An active request record exists ("..r.status.."). This is a saved request, not delivery or instant guild-sync proof.") or
      "Use the main window's Request button yourself. Refresh this guide after the request is saved. Existing requests are not mistaken for a new submission.",r~=nil,
      {kind=r and "request" or "composer",key=ctx.request})
    Step("status","Follow the saved request",r and ("Open its details to check Mail to, delivered/remaining quantities and current status: "..r.status..". Ask a bank manager about approval/restock.") or
      "After creating the request, open its details under Requests. Pending and restock states are not a promise of delivery.",r and Panel("request",ctx.request),r and {kind="request",key=ctx.request})
    basis={request=ctx.request,identity=ctx.identity,revision=r and r.u,status=r and r.status,composer=composer,review=ctx.recipientReviewed}
  elseif ctx.kind=="signup" then
    local event=ctx.event and g.guildEvents[ctx.event];local response=ctx.event and (g.eventResponses or {})[ctx.event.."\030"..ns.me]
    if type(response)~="table" then response=nil end
    local native=ctx.event and ns.CalendarSignupSnapshot(ctx.event);local ownNative=native and native.rows[ns.me]
    if event and Panel("event",ctx.event) then ctx.seen.event=true end
    Step("event","Open the activity",event and ("Selected: "..event.title..". Review local/server start time, levels and meeting place in its event details.") or "Open Guild activities and select an active event. No event is chosen or joined automatically.",ctx.seen.event,
      {kind=event and "event" or "activities",key=ctx.event})
    Step("response","Choose role and response",response and ("Your EPU response is "..response.state.." as "..(ns.EVENT_ROLES[response.role] or response.role)..". Going is interest unless the organizer confirms a reserved place.") or
      "In the event's Your response section, choose your role and click Going, Tentative or Can't make it yourself. Opening this guide does not sign you up.",response~=nil,event and {kind="event",key=ctx.event})
    Step("native","Optional: check the native calendar",ownNative and ("Fresh local WoW attendee observation: "..ownNative.state..". EPU response: "..(response and response.state or "not recorded")..". This says nothing about current internet Discord state.") or
      "If a linked WoW calendar event exists, open it and Refresh open event. No fresh native signup is known here; EPU signup alone is not proof the other calendars match.",
      ownNative and response and ownNative.state==response.state,event and {kind="calendar",key=ctx.event})
    basis={event=ctx.event,identity=ctx.identity,revision=event and event.t,response=response and {state=response.state,role=response.role,t=response.t},native=ownNative and {state=ownNative.state,at=native.at}}
  else
    local r=ctx.request and g.requests[ctx.request];local recipient=r and (r.to or r.who)
    local preview=recipient and ns.MemberMailPreflight(recipient);local draft=ns.MemberMailDraftSnapshot();local includes=false
    if draft and draft.recipient==recipient then for _,row in ipairs(draft.rows or {}) do if row.id==ctx.request then includes=true end end end
    local actual=includes and ns.ValidateMemberMailDraft(draft)
    local actualBasis=actual and actual.canSend and ns.Canonical({recipient=actual.actualRecipient,items=actual.items,postage=actual.postage,slots=actual.attachmentSlots,requests=draft.requestFingerprint})
    if r and Panel("request",ctx.request) then ctx.seen.request=true end
    if r and Panel("membermail",recipient) then ctx.seen.preview=true end
    Step("request","Review the approved request",r and ("Recipient "..recipient.."; "..ns.Remaining(r).." remaining. Check stock confidence and approval before using the existing delivery buttons.") or
      "Open an approved bank request with items remaining. Only a current bank manager can use this walkthrough.",ctx.seen.request,{kind=r and "request" or "fulfillment",key=ctx.request})
    Step("preview","Review the combined delivery preview",preview and ("Open Delivery preview for "..recipient..". Current blockers: "..#preview.blockers..". Previewing does not attach anything or reserve stock.") or
      "Use the request's combined delivery preview to review recipient, remaining quantities and bag readiness.",ctx.seen.preview,r and {kind="preview",key=recipient})
    Step("draft","Prepare only from the real preview",includes and "A local combined draft snapshot includes this request. It has not been proven sent or received." or
      "At a mailbox, use Prepare draft in the real Delivery preview yourself. This guide never prepares attachments. Blockers must be resolved there.",includes,r and {kind="preview",key=recipient})
    Step("review","Inspect the actual draft before Send",actual and ("Current draft validation: "..(actual.canSend and "clear" or (#actual.blockers.." blocker(s)"))..". Inspect full recipient, quantities, gold/COD and actual postage. Send remains manual; checklist review is not delivery proof.") or
      "After preparation, open Review actual mail draft. No current matching draft is available to verify. The guide will not claim delivery or click Send.",
      actualBasis and ctx.draftReviewed==actualBasis,includes and {kind="draft",key=recipient},actualBasis and Panel("membermaildraft",recipient) and {kind="draft",basis=actualBasis})
    basis={request=ctx.request,identity=ctx.identity,revision=r and r.u,preview=preview and preview.fingerprint,draft=includes and draft.fingerprint,actual=actualBasis,review=ctx.draftReviewed}
  end
  report.observed=0;for _,step in ipairs(report.steps) do if step.observed then report.observed=report.observed+1 end end
  report.summary=report.observed.." / "..#report.steps.." steps observed/reviewed. Navigation and skipped explanations are not proof of request delivery or cross-app sync."
  local fingerprint=ns.Canonical({basis=basis,view=ns.UI and ns.UI.view,panel=ns.UI and ns.UI.details and {kind=ns.UI.details.kind,key=ns.UI.details.key}})
  issued[report]={ctx=ctx,fingerprint=fingerprint,actions=actions,acks=acks}
  return report
end
function ns.WalkthroughReport()
  if not active then return nil,"Choose a guide. Progress follows real controls and saved records." end
  return Evaluate(active)
end
function ns.BindWalkthroughWindow(report,window)
  local receipt=type(report)=="table" and issued[report]
  if receipt and window==_G.EPUGuildWalkthrough then receipt.window=window;return true end
  return false
end
local function CurrentReport(report)
  local receipt=type(report)=="table" and issued[report]
  if not receipt or receipt.ctx~=active or (receipt.window and not receipt.window:IsShown()) then return nil,"Guide context expired. Refresh or start again." end
  local current,reason=Evaluate(active);if not current then return nil,reason end
  local fresh=issued[current]
  if receipt.fingerprint~=fresh.fingerprint then return nil,"The real controls or records changed. Refresh the guide first." end
  return fresh
end
function ns.OpenWalkthroughStep(report,step)
  local receipt,reason=CurrentReport(report);if not receipt then return false,reason end
  local action=receipt.actions[step];if not action then return false,"No current navigation is available for this step." end
  ns.UI:Show()
  if action.kind=="bank" then ns.UI:SetView("bank")
  elseif action.kind=="item" then ns.UI:SetView("bank");ns.UI:OpenDetails("item",action.key)
  elseif action.kind=="composer" then ns.UI:SetView("requests");if active.item then ns.UI.itemBox:SetText(ns.ItemLink(active.item)) end
  elseif action.kind=="request" then ns.UI:SetView("requests");ns.UI:OpenDetails("request",action.key)
  elseif action.kind=="activities" then ns.UI.state.activities.kind="events";ns.UI:SetView("activities")
  elseif action.kind=="event" or action.kind=="calendar" then ns.UI.state.activities.kind="events";ns.UI:SetView("activities");ns.UI:OpenDetails(action.kind=="event" and "event" or "eventcalendar",action.key)
  elseif action.kind=="fulfillment" then ns.UI:SetView("requests");ns.UI:OpenDetails("fulfillment","all")
  elseif action.kind=="preview" or action.kind=="draft" then ns.UI:SetView("requests");ns.UI:OpenDetails(action.kind=="preview" and "membermail" or "membermaildraft",action.key)
  else return false,"Unknown guide action." end
  return true
end
function ns.AcknowledgeWalkthroughStep(report,step)
  local receipt,reason=CurrentReport(report);if not receipt then return false,reason end
  local ack=receipt.acks[step];if not ack then return false,"Open and inspect the current real controls first." end
  if ack.kind=="recipient" then active.recipientReviewed=ack.basis else active.draftReviewed=ack.basis end
  return true
end
function ns.SkipWalkthroughStep(report,step)
  local receipt,reason=CurrentReport(report);if not receipt then return false,reason end
  if not stepIDs[active.kind][step] then return false,"Unknown step." end
  active.skipped[step]=true;SaveProgress(active,step);return true
end
function ns.DismissWalkthrough()
  if active and Context(active) then SaveProgress(active,nil,true) end
  active=nil
end
