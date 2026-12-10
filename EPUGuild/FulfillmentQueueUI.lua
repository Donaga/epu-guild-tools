local ADDON, ns = ...
local win
local PAGE=4
local function Act(key)
  local ok,message=ns.OpenFulfillmentRecipient(key)
  if not ok and message then ns.Print(message) end
  if win then win:Refresh() end
end
local function Build()
  local C=ns.InterfaceColors
  win=ns.InterfaceWindow("EPUGuildDeliveries",UIParent,"Deliveries",680,600)
  win.page=1;win:SetMovable(true);win:RegisterForDrag("LeftButton")
  win:SetScript("OnDragStart",function(self) self:StartMoving() end)
  win:SetScript("OnDragStop",function(self) self:StopMovingOrSizing() end)
  win.refresh=ns.InterfaceButton(win,"Refresh",85,22);win.refresh:SetPoint("TOPLEFT",14,-43)
  win.refresh:SetScript("OnClick",function() win:Refresh() end)
  win.resume=ns.InterfaceButton(win,"Resume review",130,22);win.resume:SetPoint("LEFT",win.refresh,"RIGHT",8,0)
  win.resume:SetScript("OnClick",function() local who=ns.FulfillmentResumeRecipient();if who then Act(who) end end)
  win.forget=ns.InterfaceButton(win,"Forget choice",115,22);win.forget:SetPoint("LEFT",win.resume,"RIGHT",8,0)
  win.forget:SetScript("OnClick",ns.ClearFulfillmentResume)
  win.summary=ns.InterfaceFont(win,12,C.text);win.summary:SetPoint("TOPLEFT",14,-76);win.summary:SetWidth(650);win.summary:SetWordWrap(true)
  local scroll=CreateFrame("ScrollFrame",nil,win);scroll:SetPoint("TOPLEFT",14,-120);scroll:SetPoint("BOTTOMRIGHT",-14,60)
  local child=CreateFrame("Frame",nil,scroll);child:SetWidth(640);child:SetHeight(400);scroll:SetScrollChild(child)
  win.scroll,win.child,win.pool=scroll,child,ns.NewWidgetPool(child)
  scroll:EnableMouseWheel(true)
  scroll:SetScript("OnMouseWheel",function(self,delta) self:SetVerticalScroll(math.max(0,math.min(math.max(0,child:GetHeight()-self:GetHeight()),self:GetVerticalScroll()-delta*45))) end)
  win.previous=ns.InterfaceButton(win,"Previous",85,22);win.previous:SetPoint("BOTTOMLEFT",14,28)
  win.next=ns.InterfaceButton(win,"Next",85,22);win.next:SetPoint("LEFT",win.previous,"RIGHT",8,0)
  win.previous:SetScript("OnClick",function() win.page=math.max(1,win.page-1);win.scroll:SetVerticalScroll(0);win:Refresh() end)
  win.next:SetScript("OnClick",function() win.page=win.page+1;win.scroll:SetVerticalScroll(0);win:Refresh() end)
  win.pageText=ns.InterfaceFont(win,11,C.muted);win.pageText:SetPoint("LEFT",win.next,"RIGHT",10,0)
  win.hint=ns.InterfaceFont(win,10,C.muted);win.hint:SetPoint("BOTTOMLEFT",14,8);win.hint:SetWidth(650)
  win.hint:SetText("Carried stock is shared between rows. Claims are advisory. Preparing is not delivery.")
  function win:Refresh()
    local snapshot=ns.FulfillmentQueueSnapshot();self.snapshot=snapshot;self.pool:ReleaseAll();self.rows={}
    local pages=math.max(1,math.ceil(#snapshot.groups/PAGE));self.page=math.max(1,math.min(self.page,pages))
    self.summary:SetText(snapshot.requestCount.." open requests / "..snapshot.approved.." approved / "..snapshot.pending.." awaiting review / "..snapshot.remaining.." units remaining"
      ..(snapshot.mailbox and "" or " / Open a mailbox to prepare"))
    self.resume:SetEnabled(snapshot.resume~=nil);self.forget:SetEnabled(snapshot.savedChoice~=nil)
    self.previous:SetEnabled(self.page>1);self.next:SetEnabled(self.page<pages);self.pageText:SetText("Page "..self.page.." / "..pages)
    local y=0
    local function Text(text,size,color,tag,width)
      local fs=self.pool:Font(size,color,tag);fs:SetPoint("TOPLEFT",0,y);fs:SetWidth(width or 630);fs:SetWordWrap(true);fs:SetText(text)
      y=y-math.max(size+4,fs:GetStringHeight() or 0)-4;return fs
    end
    if #snapshot.groups==0 then Text("No remaining active bank item requests. Completed quantities come only from existing request records.",12,C.text,"empty") end
    for i=(self.page-1)*PAGE+1,math.min(self.page*PAGE,#snapshot.groups) do
      local group=snapshot.groups[i];local top=y
      Text(group.label.." / "..group.status,13,C.gold,"title",460)
      local b=self.pool:Button(group.draft and "Review draft" or "Review / resume",145,24,nil,"review")
      b:SetPoint("TOPRIGHT",0,top);local key=group.key;b:SetScript("OnClick",function() Act(key) end);b:SetEnabled(snapshot.trusted)
      Text(group.approved.." approved / "..group.pending.." pending / "..group.ready.." "..group.quantityBasis.." / "..group.missing.." missing",11,C.text,"counts")
      if #group.approvals>0 then
        local owners={};for n,approval in ipairs(group.approvals) do if n<=2 then owners[#owners+1]=approval.by or "approver unavailable" end end
        Text("Recorded approvals: "..table.concat(owners,", ")..(#group.approvals>2 and " (review for full list)" or ""),11,C.muted,"approvals")
      end
      local items={};for n,item in ipairs(group.items) do
        if n<=3 then items[#items+1]=ns.ItemName(item.item,true)..": "..item.ready.." / "..item.remaining end
      end
      if #group.items>3 then items[#items+1]="+"..(#group.items-3).." more item types; review for full list" end
      if #items>0 then Text(table.concat(items,"; "),11,C.muted,"items") end
      Text(group.recovery or group.nextStep,11,C.text,"next")
      if group.recovery then Text(group.nextStep,11,C.muted,"step") end
      if #group.claims>0 then
        local states={};for _,e in ipairs(group.claims) do if e.status=="other" or e.status=="competing" or e.status=="mine" then states[e.status]=true end end
        local labels={};for _,k in ipairs({"competing","other","mine"}) do if states[k] then labels[#labels+1]=k end end
        if #labels>0 then Text("Advisory claims: "..table.concat(labels,", ")..". Review owner evidence before proceeding.",11,C.gold,"claims") end
      end
      y=y-16;self.rows[#self.rows+1]={key=key,button=b,group=group}
    end
    child:SetHeight(math.max(scroll:GetHeight(),-y+8));scroll:SetVerticalScroll(math.min(scroll:GetVerticalScroll(),math.max(0,child:GetHeight()-scroll:GetHeight())))
  end
  win:SetScript("OnShow",function(self) self:Refresh() end)
end
function ns.RefreshFulfillmentQueue()
  if win and win:IsShown() then ns.Debounce("fulfillmentQueue",0.15,function() if win:IsShown() then win:Refresh() end end) end
end
function ns.OpenFulfillmentQueue()
  if not win then Build() end
  win:Show();win:Raise();win:Refresh();return win
end
for _,event in ipairs({"MAIL_SHOW","MAIL_CLOSED","MAIL_FAILED","MAIL_SEND_SUCCESS","MAIL_SEND_INFO_UPDATE","BAG_UPDATE_DELAYED","GUILD_ROSTER_UPDATE"}) do ns.On(event,ns.RefreshFulfillmentQueue) end
local changed=ns.Changed
ns.Changed=function(...) changed(...);ns.RefreshFulfillmentQueue() end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=="fulfillment" or kind=="membermail" or kind=="membermaildraft" or kind=="request" then
    det:Buttons({{"Open deliveries",ns.OpenFulfillmentQueue}})
  end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=="string" and text:lower():match("^%s*deliveries%s*$") then return ns.OpenFulfillmentQueue() end
  return slash(text)
end
