local _,ns=...
local window,tracking
local function Font(w,text,x,y,width,height,size)
  local f=ns.InterfaceFont(w,size or 12,ns.InterfaceColors.muted);f:SetPoint("TOPLEFT",x,y);f:SetWidth(width);f:SetHeight(height);f:SetWordWrap(true);f:SetText(text);return f
end
local function Button(w,text,width,x,y,fn)
  local b=ns.InterfaceButton(w,text,width,25);b:SetPoint("TOPLEFT",x,y);b:SetScript("OnClick",fn);return b
end
local function Input(w,width,placeholder,x,y)
  local b=ns.InterfaceInput(w,width,placeholder);b:SetPoint("TOPLEFT",x,y);return b
end
local function CopyLines(lines)
  local out={};for _,l in ipairs(lines or {}) do out[#out+1]={item=l.item,qty=l.qty,mode=l.mode} end;return out
end
function ns.ShowKitBuilder()
  if not window then
    local w=ns.InterfaceWindow("EPUGuildKitBuilder",UIParent,"Request a reusable kit",900,730);window=w;w.rows={};w.page=1;w.generation=0
    function w:Allowed()
      if not self:IsShown() or self.character~=ns.cdb or self.guild~=ns.GuildKey() or self.who~=ns.me then
        self.report=nil;self.status:SetText("Character/guild context changed. Reopen the kit builder.");return false
      end
      return true
    end
    function w:Invalidate()
      self.report=nil;self.commit:SetEnabled(false);self.status:SetText("Review missing quantities and the full recipient name before creating pending requests.")
    end
    function w:Menu(button,options,current,callback)
      local generation=self.generation
      ns.OpenMenu(button,options,current,function(value) if self:Allowed() and self.generation==generation then callback(value) end end)
    end
    function w:Choose(id)
      local t=ns.KitBuilderTemplates()[id];if not t then return end
      self.template=id;self.templateRevision=ns.Canonical(t);self.draft=CopyLines(t.lines);self.private=t.private;self.title:SetText(t.title);self.dirty=false;self.page=1;self.assignments={};self:Invalidate();self:Refresh()
    end
    w.templateButton=Button(w,"Choose template",270,20,-44,function(self)
      if not w:Allowed() then return end
      local options={};for id,r in pairs(ns.KitBuilderTemplates()) do options[#options+1]={label=(r.private and "Private: " or "Guild/example: ")..r.title,value=id} end
      table.sort(options,function(a,b) return a.label<b.label end)
      w:Menu(self,options,w.template,function(id) w:Choose(id) end)
    end)
    w.title=Input(w,345,"Private kit title",300,-44);w.title:SetMaxLetters(80)
    w.save=Button(w,"Save private copy",225,655,-44,function()
      if not w:Allowed() then return end
      local id,reason=ns.SavePrivateKit(w.private and w.template or nil,w.title:GetText(),w.draft)
      if id then w:Choose(id);w.status:SetText("Saved privately on this character; no guild template or request was changed.") else w.status:SetText(reason) end
    end)
    w.recipientButton=Button(w,"Recipient: current toon",425,20,-80,function(self)
      if not w:Allowed() then return end
      local options={};for full in pairs(ns.roster) do if ns.KitRecipientAllowed(full) then options[#options+1]={label=full..(full==ns.me and " (this toon)" or ""),value=full} end end
      table.sort(options,function(a,b) if a.value==ns.me then return true elseif b.value==ns.me then return false else return a.value<b.value end end)
      w:Menu(self,options,w.recipient,function(full) w.recipient=full;w.counts={};w:Invalidate();w:Refresh() end)
    end)
    w.waitButton=Button(w,"Wait for supply restock: Off",210,455,-80,function() if w:Allowed() then w.wait=not w.wait;w:Invalidate();w:Refresh() end end)
    w.matsButton=Button(w,"Craft materials: me",205,675,-80,function(self)
      if not w:Allowed() then return end
      w:Menu(self,{{label="Requester supplies materials",value="me"},{label="Bank supplies materials (review required)",value="bank"},{label="Crafter supplies materials",value="crafter"}},w.mats,function(value) w.mats=value;w:Invalidate();w:Refresh() end)
    end)
    w.scope=Font(w,"",20,-116,860,34)
    w.addItem=Input(w,235,"Add item: link or ID",20,-153);w.addQty=Input(w,65,"Qty",265,-153);w.addQty:SetText("1")
    w.add=Button(w,"Add bank item",125,340,-153,function()
      if not w:Allowed() then return end
      local item=ns.ItemID(w.addItem:GetText());local qty=tonumber(w.addQty:GetText())
      if not item or not ns.PositiveInt(qty,1000) or #w.draft>=12 then w.status:SetText("Enter an item link/ID and quantity 1–1000; maximum 12 lines.");return end
      w.draft[#w.draft+1]={item=item,qty=qty,mode="bank"};w.dirty=true;w:Invalidate();w:Refresh()
    end)
    w.previous=Button(w,"Previous",90,590,-153,function() if w:Allowed() then w.page=math.max(1,w.page-1);w:Invalidate();w:Refresh() end end)
    w.next=Button(w,"Next",90,690,-153,function() if w:Allowed() and w.page*4<#w.draft then w.page=w.page+1;w:Invalidate();w:Refresh() end end)
    w.counter=Font(w,"",790,-157,90,20)
    w.status=Font(w,"",20,-587,860,65)
    w.review=Button(w,"Review missing",145,20,-680,function()
      if not w:Allowed() then return end
      if ns.Canonical(ns.KitBuilderTemplates()[w.template])~=w.templateRevision then w.report=nil;w.commit:SetEnabled(false);w.status:SetText("The template changed since you selected it. Choose it again and review the new targets.");return end
      if w.dirty then w.status:SetText("Your targets/modes changed. Save a private copy first; guild templates are not edited here.");return end
      local report,reason=ns.PreviewKitBuilder({template=w.template,recipient=w.recipient,counts=w.counts,assignments=w.assignments,mats=w.mats,wait=w.wait})
      w.report=report;w:Refresh()
      w.status:SetText(report and ("FULL RECIPIENT: "..report.recipient..". "..(report.blocker or (report.count.." eligible missing line(s) will become PENDING requests. Excluded or already covered lines are not requested. No approval, reservation, withdrawal or mail."))) or reason)
    end)
    w.commit=Button(w,"Create shown pending requests",265,175,-680,function()
      if not w:Allowed() or not w.report then return end
      local report=w.report;local id,reason=ns.CommitKitBuilder(report);w.report=nil;w:Refresh()
      if id then w.status:SetText(reason);ns.ShowKitBuilderTracking(id) else w.status:SetText(reason) end
    end);w.commit:SetEnabled(false)
    w.history=Button(w,"Track my kits",145,735,-680,function() if w:Allowed() then ns.ShowKitBuilderTracking() end end)
    w.title:SetScript("OnTextChanged",function() if not w.rendering and w:Allowed() then w.dirty=true;w:Invalidate() end end)
    function w:Refresh()
      self.generation=self.generation+1;local generation=self.generation;self.rendering=true
      local pages=math.max(1,math.ceil(#self.draft/4));self.page=math.max(1,math.min(pages,self.page))
      local t=ns.KitBuilderTemplates()[self.template];self.templateButton:SetLabel(t and t.title or "Choose template")
      self.recipientButton:SetLabel("Recipient: "..self.recipient..(self.recipient==ns.me and " (this toon)" or " (different toon)"))
      self.waitButton:SetLabel("Wait for supply restock: "..(self.wait and "On" or "Off"));self.waitButton:SetOn(self.wait)
      self.matsButton:SetLabel("Craft materials: "..self.mats);self.counter:SetText(self.page.." / "..pages)
      self.scope:SetText(self.recipient==ns.me and "Have = current carried bags, including reagent bag; bank/equipped items excluded. Check mail before re-requesting recently delivered supplies." or "Different recipient: enter each known carried Have count, including 0. Blank means UNKNOWN. This toon and alt snapshots are not used.")
      local carried=self.recipient==ns.me and ns.KitCarriedCounts() or nil
      for i=1,4 do
        local row=self.rows[i];local y=-195-(i-1)*95
        if not row then
          row={};self.rows[i]=row
          row.title=Font(self,"",20,y,375,23,13);row.targetLabel=Font(self,"Target",400,y+1,48,22);row.haveLabel=Font(self,"Have",535,y+1,42,22)
          row.target=Input(self,65,"Target",455,y);row.have=Input(self,65,"Have",580,y)
          row.crafter=Button(self,"Choose crafter",185,660,y,function() end)
          row.mode=Button(self,"Bank",90,20,y-26,function() end);row.remove=Button(self,"Remove",75,115,y-26,function() end)
          row.summary=Font(self,"",200,y-27,645,24);row.evidence=Font(self,"",20,y-55,860,35,10)
        end
        local index=(self.page-1)*4+i;local line=self.draft[index];for _,control in pairs(row) do control:SetShown(line~=nil) end
        if line then
          local currentHave;if self.recipient==ns.me then if carried then currentHave=carried[line.item] or 0 end else currentHave=self.counts[line.item] end
          row.title:SetText(ns.ItemName(line.item,true));row.target:SetText(tostring(line.qty));row.have:SetText(currentHave~=nil and tostring(currentHave) or "");row.have:SetEnabled(self.recipient~=ns.me)
          row.mode:SetLabel(line.mode=="bank" and "Bank" or "Craft");row.crafter:SetShown(line.mode=="craft");row.crafter:SetLabel(self.assignments[line.item] or "Choose crafter")
          local r=self.report and self.report.rows[index]
          row.summary:SetText(r and ("Have "..(r.have or "?").." / goal covered "..(r.goalCovered or "?").." / credit "..(r.recordedCredit or 0).." + "..r.outstanding.." active requested; goal missing "..(r.missing or "?").."; NEW "..r.request..(r.wait and " (wait for restock)" or "")) or "Review to calculate missing eligible quantities.")
          local evidence=r and ((r.reason or (r.available and (r.held.." physical / "..r.available.." available; not reserved.") or "Craft request needs review.")).." "..(r.evidence or "").." "..r.source) or "Edit targets/modes only in a private copy. Have counts for another toon must be entered explicitly."
          row.evidence:SetText(evidence);row.mode.tip=evidence
          local function Live() return self:Allowed() and self.generation==generation end
          row.target:SetScript("OnTextChanged",function(box) if not self.rendering and Live() then line.qty=tonumber(box:GetText()) or box:GetText();self.dirty=true;self:Invalidate() end end)
          row.have:SetScript("OnTextChanged",function(box) if not self.rendering and Live() and self.recipient~=ns.me then self.counts[line.item]=tonumber(box:GetText());self:Invalidate() end end)
          row.mode:SetScript("OnClick",function() if Live() then line.mode=line.mode=="bank" and "craft" or "bank";self.dirty=true;self:Invalidate();self:Refresh() end end)
          row.remove:SetScript("OnClick",function() if Live() then table.remove(self.draft,index);self.dirty=true;self:Invalidate();self:Refresh() end end)
          row.crafter:SetScript("OnClick",function(button)
            if not Live() then return end
            local e=ns.RecipeFor("item:"..line.item);local options={};for _,c in ipairs(e and e.crafters or {}) do if ns.Member(c.who)==c.who then options[#options+1]={label=c.who,value=c.who} end end
            self:Menu(button,options,self.assignments[line.item],function(name) self.assignments[line.item]=name;self:Invalidate();self:Refresh() end)
          end)
        end
      end
      self.commit:SetEnabled(self.report~=nil and not self.report.blocker and self.report.count>0);self.rendering=false
    end
  end
  if window.character~=ns.cdb or window.guild~=ns.GuildKey() or window.who~=ns.me then
    window.character=ns.cdb;window.guild=ns.GuildKey();window.who=ns.me;window.recipient=ns.me;window.counts={};window.assignments={};window.wait=false;window.mats="me";window.draft={};window.report=nil
    local first;for id in pairs(ns.KitBuilderTemplates()) do if not first or id<first then first=id end end
    window:Show();if first then window:Choose(first) end
  end
  window:Show();window:Refresh()
end
function ns.ShowKitBuilderTracking(id)
  if not tracking then
    local w=ns.InterfaceWindow("EPUGuildKitTracking",UIParent,"My kit requests",780,650);tracking=w;w.rows={};w.page=1
    function w:Allowed() return self:IsShown() and self.character==ns.cdb and self.guild==ns.GuildKey() and self.who==ns.me end
    w.select=Button(w,"Choose tracked kit",485,20,-44,function(self)
      if not w:Allowed() then return end
      local options={};for _,p in ipairs(ns.KitBuilderPlans()) do options[#options+1]={label=p.title.." → "..p.recipient,value=p.id} end
      local scope=w.planID;ns.OpenMenu(self,options,w.planID,function(value) if w:Allowed() and w.planID==scope then w.planID=value;w.page=1;w.confirm=nil;w:Refresh() end end)
    end)
    w.archive=Button(w,"Start fresh cycle",245,515,-44,function()
      if not w:Allowed() or not w.planID then return end
      w.confirm=nil;w.forget:SetLabel("Forget local entry")
      local progress=ns.KitBuilderProgress(w.planID)
      if not progress then return end
      if w.archiveConfirm~=w.planID then
        w.archiveConfirm=w.planID;w.archive:SetLabel("Confirm fresh cycle")
        w.status:SetText("Check mail and current carried counts first. Confirm archives only this local cycle; it does NOT prove collection or mark any request delivered. A new cycle needs a fresh missing review.");return
      end
      local store=ns.cdb.kitBuilder;local p=store and store.plans[w.planID];local ok,reason=ns.CloseKitBuilderCycle(w.planID)
      w.archiveConfirm=nil;w:Refresh();w.status:SetText(reason)
      if ok and p then
        ns.ShowKitBuilder();window.recipient=p.recipient;window.counts={};window:Choose(p.template);window:Refresh();window.status:SetText(reason)
      end
    end)
    w.summary=Font(w,"",20,-86,740,110)
    w.status=Font(w,"",20,-540,740,55)
    w.refresh=Button(w,"Refresh",90,20,-602,function() if w:Allowed() then w:Refresh() end end)
    w.previous=Button(w,"Previous",90,120,-602,function() if w:Allowed() then w.page=math.max(1,w.page-1);w:Refresh() end end)
    w.next=Button(w,"Next",90,220,-602,function() if w:Allowed() then w.page=w.page+1;w:Refresh() end end)
    w.retry=Button(w,"Retry queue",125,320,-602,function() if w:Allowed() and w.planID then local _,reason=ns.RetryKitBuilder(w.planID);w:Refresh();w.status:SetText(reason or "Queued locally; guild delivery unconfirmed.") end end)
    w.mail=Button(w,"Recipient mail",125,455,-602,function()
      if not w:Allowed() or not w.planID then return end
      local p=ns.KitBuilderProgress(w.planID)
      if not p or not ns.IsBankTrusted(ns.me) or #ns.MemberMailPlan(p.recipient)==0 then w.status:SetText("No approved bank requests or bank permission now. Review Requests first.");return end
      ns.UI:CloseDetails();ns.UI:Show();ns.UI:SetView("requests");ns.UI:OpenDetails("membermail",p.recipient)
    end)
    w.forget=Button(w,"Forget local entry",170,590,-602,function()
      if not w:Allowed() or not w.planID then return end
      w.archiveConfirm=nil;w.archive:SetLabel("Start fresh cycle")
      if w.confirm~=w.planID then w.confirm=w.planID;w.status:SetText("Confirm forget: removes only this private tracking entry. Child requests are NOT cancelled. Press Confirm forget again, or Refresh to cancel.");w.forget:SetLabel("Confirm forget");return end
      ns.ForgetKitBuilder(w.planID);w.confirm=nil;w.planID=nil;w:Refresh()
    end)
    function w:Refresh()
      self.confirm=nil;self.archiveConfirm=nil;self.archive:SetLabel("Start fresh cycle");self.forget:SetLabel("Forget local entry")
      if not self.planID then local all=ns.KitBuilderPlans();self.planID=all[1] and all[1].id end
      local p=self.planID and ns.KitBuilderProgress(self.planID);self.current=p
      self.select:SetLabel(p and (p.title.." → "..p.recipient) or "No local kit tracking")
      self.summary:SetText(p and ((p.closed and "Archived local cycle. " or "Current local cycle. ")..p.queueState..". Full recipient: "..p.recipient..". Known requested quantities "..p.requested.."; recorded delivered "..p.delivered.."; active remaining "..p.remaining.."; unknown child records "..p.unknown..". At first review: "..p.unrequested.." missing units not requested; "..p.unknownCounts.." unknown-count lines. Rejected/cancelled items are not delivered. Recorded delivery does not prove items were collected from mail.") or "No tracked kit is available for this character. Requests may still exist on the Requests page.")
      local pages=p and math.max(1,math.ceil(#p.rows/4)) or 1;self.page=math.max(1,math.min(pages,self.page))
      for i=1,4 do
        local row=self.rows[i]
        if not row then row={};self.rows[i]=row;row.text=Font(self,"",20,-190-(i-1)*80,620,65);row.open=Button(self,"Request",95,665,-190-(i-1)*80,function() end) end
        local r=p and p.rows[(self.page-1)*4+i];row.text:SetShown(r~=nil);row.open:SetShown(r~=nil and r.item~=nil)
        if r then
          local name=r.expectedItem and ns.ItemName(r.expectedItem,true) or r.item and ns.ItemName(r.item,true) or "Unknown item"
          if r.item and r.expectedItem and r.item~=r.expectedItem then name=name.." (current record: "..ns.ItemName(r.item,true)..")" end
          row.text:SetText(name.." · "..r.status..(r.actualQty and (" · original quantity "..(r.expectedQty or "?")..", current "..r.actualQty) or "")..(r.qty and (" · "..r.delivered.." / "..r.qty.." recorded delivered · "..r.remaining.." remaining") or ""))
          local planID=self.planID;local rid=r.id
          row.open:SetScript("OnClick",function()
            if not self:Allowed() or self.planID~=planID then return end
            local current=ns.KitBuilderProgress(planID);local valid=false
            for _,c in ipairs(current and current.rows or {}) do if c.id==rid and c.item then valid=true end end
            if not valid then self.status:SetText("This child record or context changed. Refresh.");return end
            ns.UI:CloseDetails();ns.UI:Show();ns.UI:SetView("requests");ns.UI:OpenDetails("request",rid)
          end)
        end
      end
      self.archive:SetEnabled(p~=nil and not p.closed and p.activeRequests==0 and p.unknown==0 and not p.goalUncertain);self.retry:SetEnabled(p~=nil and p.queued==false);self.forget:SetEnabled(p~=nil);self.mail:SetEnabled(p~=nil and ns.IsBankTrusted(ns.me) and #ns.MemberMailPlan(p.recipient)>0)
      self.archive.tip=p and (p.activeRequests.." active child request(s); goal evidence "..(p.goalUncertain and "unknown" or "from tracked records")..". Check mail before explicitly starting a fresh goal; this is not collection proof.")
      self.status:SetText((p and p.goalUncertain and "Goal coverage unknown; inspect the tracked request changes before allocating more. " or "").."Page "..self.page.." / "..pages..". Progress comes from current child request records, never from a viewed/prepared mail draft.")
    end
  end
  if tracking.character~=ns.cdb or tracking.guild~=ns.GuildKey() or tracking.who~=ns.me then tracking.planID=nil end
  tracking.character=ns.cdb;tracking.guild=ns.GuildKey();tracking.who=ns.me
  if id then tracking.planID=id;tracking.page=1 end
  tracking:Show();tracking:Refresh()
end
local original=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if ns.IsReadableString(text) then local command=text:match("^%s*(.-)%s*$"):lower();if command=="kits" then ns.ShowKitBuilder();return elseif command=="kitprogress" then ns.ShowKitBuilderTracking();return end end
  return original(text)
end
