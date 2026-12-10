local _,ns=...
local window
function ns.ShowSessionPlanner()
  if not window then
    local w=ns.InterfaceWindow("EPUGuildSessionPlan",UIParent,"Plan a casual session",790,665);window=w;w.rows={}
    local p=ns.SessionPlanPreferences();w.minutes=p.minutes;w.localFirst=p.localFirst;w.character=ns.cdb
    w.durations={}
    for i,n in ipairs({20,45,90}) do
      local b=ns.InterfaceButton(w,n.." minutes",100,25);b:SetPoint("TOPLEFT",20+(i-1)*108,-45)
      b:SetScript("OnClick",function() if not w:IsShown() then return end;w.minutes=n;w:Refresh(true) end);w.durations[n]=b
    end
    w.localButton=ns.InterfaceButton(w,"Prefer this zone",190,25);w.localButton:SetPoint("TOPRIGHT",-20,-45)
    w.localButton:SetScript("OnClick",function() if not w:IsShown() then return end;w.localFirst=not w.localFirst;w:Refresh(true) end)
    local function Label(size,y,height)
      local f=ns.InterfaceFont(w,size,ns.InterfaceColors.muted);f:SetPoint("TOPLEFT",20,y);f:SetWidth(750);f:SetHeight(height);f:SetWordWrap(true);return f
    end
    w.context=Label(12,-81,36);w.assumptions=Label(11,-121,72)
    w.empty=Label(13,-211,48);w.empty:SetText("No usable records found. Check your guild/character context; missing evidence is not a healthy sync result.")
    w.status=Label(11,-604,40)
    function w:Refresh(save)
      if self.character~=ns.cdb then
        local current=ns.SessionPlanPreferences();self.character=ns.cdb;self.minutes=current.minutes;self.localFirst=current.localFirst;save=false
        self.status:SetText("Character changed; loaded this character's preferences without saving the old controls.")
      end
      if save and not ns.SetSessionPlanPreferences(self.minutes,self.localFirst) then self.status:SetText("Preference format is newer or unavailable; preserved. This plan remains session-only.") end
      self.plan=ns.CreateSessionPlan(self.minutes,self.localFirst)
      local plan=self.plan;local ctx=plan.context
      self.context:SetText((ctx.who or "Unknown character").." · Level "..(ctx.level or "unknown").." · "..(ctx.zone or "Zone unknown").." · until "..date("%H:%M",plan.ends).." local")
      self.assumptions:SetText(plan.assumptions.." Five minutes are outside these blocks. Refresh after five minutes or a context change.")
      for n,b in pairs(self.durations) do b:SetOn(n==self.minutes) end
      self.localButton:SetLabel("Prefer this zone: "..(self.localFirst and "On" or "Off"));self.localButton:SetOn(self.localFirst)
      self.empty:SetShown(#plan.cards==0)
      for i=1,3 do
        local row=self.rows[i]
        if not row then
          row={};self.rows[i]=row;local y=-203-(i-1)*126
          row.title=Label(14,y,23);row.title:SetWidth(625)
          row.why=Label(12,y-26,48);row.why:SetWidth(635)
          row.evidence=Label(10,y-76,43)
          row.open=ns.InterfaceButton(self,"Review",90,25);row.open:SetPoint("TOPRIGHT",-20,y)
        end
        local card=plan.cards[i]
        for _,c in pairs(row) do c:SetShown(card~=nil) end
        if card then
          row.title:SetText(card.minutes.."m budget · "..card.title);row.why:SetText(card.why);row.evidence:SetText(card.evidence);row.open.planID=card.id
          row.open:SetScript("OnClick",function()
            if not self:IsShown() or self.plan~=plan then return end
            local ok,reason=ns.OpenSessionPlanCard(card)
            if ok then self:Hide() else self.status:SetText(reason);self:Refresh() end
          end)
        else row.open.planID=nil;row.open:SetScript("OnClick",nil) end
      end
    end
    w.refresh=ns.InterfaceButton(w,"Refresh plan",120,25);w.refresh:SetPoint("BOTTOMLEFT",20,15);w.refresh:SetScript("OnClick",function() if w:IsShown() then w:Refresh() end end)
    w.close=ns.InterfaceButton(w,"Close",90,25);w.close:SetPoint("BOTTOMRIGHT",-20,15);w.close:SetScript("OnClick",function() w.plan=nil;w:Hide() end)
  end
  window:Show();window:Refresh()
end
local original=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if ns.IsReadableString(text) and text:match("^%s*(.-)%s*$"):lower()=="sessionplan" then ns.ShowSessionPlanner();return end
  return original(text)
end
