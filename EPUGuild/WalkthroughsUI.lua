-- A movable companion guide. It observes real panels/records on refresh;
-- Open never clicks Request, Going, Prepare draft, Send or Reload for a player.
local _,ns=...
local window
function ns.ShowWalkthrough(kind,subject)
  if kind then
    local ok,reason=ns.BeginWalkthrough(kind,subject)
    if not ok then ns.Print(reason);return false end
  else ns.DismissWalkthrough() end
  if not window then
    local w=ns.InterfaceWindow("EPUGuildWalkthrough",UIParent,"Walkthroughs",460,690);window=w
    w:ClearAllPoints();w:SetPoint("TOPRIGHT",UIParent,"TOPRIGHT",-24,-64)
    w:SetMovable(true);w:RegisterForDrag("LeftButton");w:SetScript("OnDragStart",function(self) self:StartMoving() end);w:SetScript("OnDragStop",function(self) self:StopMovingOrSizing() end)
    w.rows={}
    local function Text(text,x,y,width,height,size)
      local f=ns.InterfaceFont(w,size or 11,ns.InterfaceColors.muted);f:SetPoint("TOPLEFT",x,y);f:SetWidth(width);f:SetHeight(height);f:SetWordWrap(true);f:SetText(text);return f
    end
    local function Button(label,width,x,y,fn)
      local b=ns.InterfaceButton(w,label,width,22);b:SetPoint("TOPLEFT",x,y);b:SetScript("OnClick",fn);return b
    end
    w.request=Button("Request help",130,20,-44,function() ns.ShowWalkthrough("request") end)
    w.signup=Button("Event signup",130,164,-44,function() ns.ShowWalkthrough("signup") end)
    w.delivery=Button("Bank delivery",130,308,-44,function() ns.ShowWalkthrough("delivery") end)
    w.status=Text("",20,-74,420,32,12)
    function w:Refresh()
      self.delivery:SetEnabled(ns.IsBankTrusted(ns.me)==true)
      self.delivery.disabledTip="Requires current bank-management permission; this guide cannot grant it."
      local report,reason=ns.WalkthroughReport();self.report=report
      if report then ns.BindWalkthroughWindow(report,self) end
      self.status:SetText(report and report.summary or reason or "Choose a guide, then open the real controls beside it.")
      for index=1,4 do
        local controls=self.rows[index]
        if not controls then
          controls={};local y=-114-(index-1)*112
          controls.title=Text("",20,y,420,20,13)
          controls.body=Text("",20,y-24,420,57,11)
          controls.open=Button("Open",100,20,y-84,function() end)
          controls.review=Button("I checked this",140,132,y-84,function() end)
          controls.skip=Button("Skip",90,284,y-84,function() end)
          self.rows[index]=controls
        end
        local row=report and report.steps[index]
        controls.title:SetShown(row~=nil);controls.body:SetShown(row~=nil);controls.open:SetShown(row~=nil);controls.review:SetShown(row~=nil and row.canAcknowledge);controls.skip:SetShown(row~=nil)
        if row then
          local step=row.id;controls.open.stepID=step;controls.review.stepID=step;controls.skip.stepID=step
          controls.title:SetText(index..". "..row.title.." · "..(row.observed and (row.canAcknowledge and "Reviewed" or "Observed") or row.skipped and "Skipped" or "Waiting"))
          controls.body:SetText(row.text);controls.open:SetEnabled(row.canOpen)
          controls.open.tip=row.text
          controls.open:SetScript("OnClick",function()
            local ok,message=ns.OpenWalkthroughStep(report,step)
            self:Refresh();if not ok then self.status:SetText(message) end
          end)
          controls.review:SetLabel(row.observed and "Reviewed" or "I checked this");controls.review:SetEnabled(not row.observed)
          controls.review:SetScript("OnClick",function()
            local ok,message=ns.AcknowledgeWalkthroughStep(report,step)
            self:Refresh();if not ok then self.status:SetText(message) end
          end)
          controls.skip:SetScript("OnClick",function()
            local ok,message=ns.SkipWalkthroughStep(report,step)
            self:Refresh();if not ok then self.status:SetText(message) end
          end)
        else
          controls.open.stepID=nil;controls.review.stepID=nil;controls.skip.stepID=nil
          controls.open:SetScript("OnClick",nil);controls.review:SetScript("OnClick",nil);controls.skip:SetScript("OnClick",nil)
        end
      end
      self.limits:SetText(report and report.limitation or "Drag this guide aside to use the main addon. Discord is not live: helper login/reload and guild sync may be needed; this guide never forces reloads or claims import/delivery proof. Open only navigates. Skipped explanations are not completed outcomes.")
    end
    w.limits=Text("",20,-570,420,65,11)
    w.refresh=Button("Refresh evidence",150,20,-648,function() w:Refresh() end)
    w.dismiss=Button("Dismiss guide",140,308,-648,function() ns.DismissWalkthrough();w:Hide() end)
    w:SetScript("OnHide",function() ns.DismissWalkthrough() end)
    w:SetScript("OnUpdate",function(self,elapsed)
      self.elapsed=(self.elapsed or 0)+elapsed
      if self.elapsed>=1 then self.elapsed=0;self:Refresh() end
    end)
  end
  window:Show();window:Refresh();return true
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  local g=ns.G()
  if kind=="item" and ns.CanBankRequest(key) then
    det:Buttons({{"Request walkthrough",function() ns.ShowWalkthrough("request",{item=key}) end}})
  elseif kind=="request" then
    local r=g and g.requests[key]
    if r and not r.crafter and ns.IsActiveRequest(r) and ns.Remaining(r)>0 then
      if r.who==ns.me or (r.to or r.who)==ns.me then det:Buttons({{"Recipient walkthrough",function() ns.ShowWalkthrough("request",{request=key}) end}}) end
      if ns.IsBankTrusted(ns.me) and r.status=="approved" then det:Buttons({{"Delivery walkthrough",function() ns.ShowWalkthrough("delivery",{request=key}) end}}) end
    end
  elseif kind=="event" then
    local event=g and g.guildEvents and g.guildEvents[key]
    if event and event.status=="scheduled" and event.ends>ns.Now() then det:Buttons({{"Signup walkthrough",function() ns.ShowWalkthrough("signup",{event=key}) end}}) end
  elseif kind=="fulfillment" and ns.IsBankTrusted(ns.me) then det:Buttons({{"Delivery walkthrough",function() ns.ShowWalkthrough("delivery") end}}) end
end
local original=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=="string" and text:match("^%s*(.-)%s*$"):lower()=="walkthrough" then ns.ShowWalkthrough();return end
  return original(text)
end
