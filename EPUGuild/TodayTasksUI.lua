-- Independent Today window; a fixed card pool keeps repeated refresh bounded.
local _,ns=...
local window
function ns.ShowTodayTasks()
  if not window then
    local w=ns.InterfaceWindow("EPUGuildToday",UIParent,"Today",760,650);window=w
    w.rows={};w.page=1
    w.scope=ns.InterfaceFont(w,12,ns.InterfaceColors.muted);w.scope:SetPoint("TOPLEFT",20,-46);w.scope:SetWidth(720);w.scope:SetHeight(34);w.scope:SetWordWrap(true)
    w.scope:SetText("Your current character's active work and, when permitted, bank review. Recorded evidence can be stale; Open always checks again.")
    function w:Refresh()
      self.cards,self.total=ns.TodayTasks(24)
      local pages=math.max(1,math.ceil(#self.cards/6));self.page=math.max(1,math.min(self.page,pages))
      for index=1,6 do
        local controls=self.rows[index]
        if not controls then
          controls={};local y=-88-(index-1)*78
          controls.title=ns.InterfaceFont(self,14,ns.InterfaceColors.text);controls.title:SetPoint("TOPLEFT",20,y);controls.title:SetWidth(610);controls.title:SetHeight(20)
          controls.why=ns.InterfaceFont(self,12,ns.InterfaceColors.text);controls.why:SetPoint("TOPLEFT",20,y-22);controls.why:SetWidth(610);controls.why:SetHeight(30);controls.why:SetWordWrap(true)
          controls.evidence=ns.InterfaceFont(self,10,ns.InterfaceColors.muted);controls.evidence:SetPoint("TOPLEFT",20,y-54);controls.evidence:SetWidth(720);controls.evidence:SetHeight(22);controls.evidence:SetWordWrap(true)
          controls.open=ns.InterfaceButton(self,"Open",90,26);controls.open:SetPoint("TOPRIGHT",-20,y-8);self.rows[index]=controls
        end
        local card=self.cards[(self.page-1)*6+index]
        controls.title:SetShown(card~=nil);controls.why:SetShown(card~=nil);controls.evidence:SetShown(card~=nil);controls.open:SetShown(card~=nil)
        if card then
          controls.title:SetText(card.title);controls.why:SetText(card.why);controls.evidence:SetText(card.evidence);controls.open.taskID=card.id;controls.open.tip=card.title.."\n"..card.why.."\n"..card.evidence
          controls.open:SetScript("OnClick",function()
            local ok,reason=ns.OpenTodayTask(card)
            if ok then self:Hide() else self.status:SetText(reason);self:Refresh() end
          end)
        else controls.open.taskID=nil;controls.open:SetScript("OnClick",nil) end
      end
      self.counter:SetText(self.page.." / "..pages.." pages · "..#self.cards.." of "..self.total.." tasks")
      self.empty:SetShown(#self.cards==0)
      self.empty:SetText("No actionable tasks found in the available records. This does not prove every system is current.")
    end
    w.counter=ns.InterfaceFont(w,11,ns.InterfaceColors.muted);w.counter:SetPoint("BOTTOM",0,48)
    w.status=ns.InterfaceFont(w,11,ns.InterfaceColors.muted);w.status:SetPoint("BOTTOMLEFT",20,14);w.status:SetWidth(720);w.status:SetHeight(24)
    w.status:SetText("Open reviews the real workflow; it never sends mail, confirms places or updates spell buttons.")
    w.empty=ns.InterfaceFont(w,13,ns.InterfaceColors.muted);w.empty:SetPoint("TOPLEFT",20,-96);w.empty:SetWidth(720);w.empty:SetHeight(40);w.empty:SetWordWrap(true)
    w.refresh=ns.InterfaceButton(w,"Refresh",90,24);w.refresh:SetPoint("BOTTOMLEFT",20,42);w.refresh:SetScript("OnClick",function() w:Refresh() end)
    w.previous=ns.InterfaceButton(w,"Previous",90,24);w.previous:SetPoint("BOTTOMRIGHT",-120,42);w.previous:SetScript("OnClick",function() w.page=math.max(1,w.page-1);w:Refresh() end)
    w.next=ns.InterfaceButton(w,"Next",90,24);w.next:SetPoint("BOTTOMRIGHT",-20,42);w.next:SetScript("OnClick",function() if w.page*6<#w.cards then w.page=w.page+1 end;w:Refresh() end)
  end
  window:Show();window:Refresh()
end
local original=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=="string" and text:match("^%s*(.-)%s*$"):lower()=="today" then ns.ShowTodayTasks();return end
  return original(text)
end
