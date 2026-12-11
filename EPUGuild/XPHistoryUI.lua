-- Personal observed XP history. Opening this window never sends or acts in game.
local _,ns=...
local win
local function Number(n)
  if type(n)~="number" or (issecretvalue and issecretvalue(n)) or n~=n or n<0 or n==math.huge then return "--" end
  return (tostring(math.floor(n)):reverse():gsub("(%d%d%d)","%1,"):reverse():gsub("^,",""))
end
local function Duration(n)
  if type(n)~="number" or n<0 or n~=n or n==math.huge then return "--" end
  if n>=3600 then return string.format("%dh %dm",math.floor(n/3600),math.floor(n%3600/60)) end
  return string.format("%dm %ds",math.floor(n/60),math.floor(n%60))
end
local function Scope()
  if ns.GetXPHistoryScope then return ns.GetXPHistoryScope() end
  local r=GetRealmName and GetRealmName()
  if ns.IsReadableString(r) and r~="" then return r,r,true end
  return "","Unknown scope",false
end
local function Realm() local key=Scope();return key end
local function Preferences()
  local d=ns.cdb and ns.cdb.xpHistoryView
  return type(d)=="table" and d.version==1 and d or {}
end
local function Save(self)
  if not ns.cdb or type(ns.cdb.xpHistoryView)=="table" and ns.cdb.xpHistoryView.version~=1 then return end
  ns.cdb.xpHistoryView={version=1,period=self.period,all=self.all==true}
end
local function Context(self)
  local key,label=Scope();self.scopeLabel=label
  if self.who~=ns.me or self.character~=ns.cdb or self.realm~=key then
    local p=Preferences();self.who,self.character,self.realm=ns.me,ns.cdb,key
    self.period=(p.period=="day" or p.period=="week" or p.period=="month") and p.period or "week"
    self.all=p.all==true;self.page=0;self.selected=nil
  end
end
local function Tooltip(hit)
  local b=hit.xpBucket;if not b or hit.xpWho~=ns.me or hit.xpCharacter~=ns.cdb or hit.xpRealm~=Realm() then return end
  GameTooltip:SetOwner(hit,"ANCHOR_RIGHT");GameTooltip:SetText(date("%Y-%m-%d %H:%M",b.start).." - "..date("%m-%d %H:%M",b.finish))
  if b.available==false then GameTooltip:AddLine("Hourly detail unavailable; retained daily summary only.",1,.8,.3,true)
  else
    GameTooltip:AddLine(Number(b.total).." recorded XP",1,1,1)
    for _,cat in ipairs(ns.XPHistoryCategories or {}) do
      local n=(b.bySource or {})[cat.id] or 0
      if n>0 then GameTooltip:AddLine(cat.label..": "..Number(n),1,1,1) end
    end
    if b.coarse then GameTooltip:AddLine("Whole retained summaries; boundary overlap may include XP outside this range.",1,.8,.3,true) end
  end
  GameTooltip:AddLine("Click to keep this column's details below the graph.",.7,.7,.7,true);GameTooltip:Show()
end
function ns.RefreshXPHistory()
  if win and win:IsShown() and not win.refreshing then win:Refresh() end
end
function ns.OpenXPHistory()
  if not win then
    win=ns.InterfaceWindow("EPUGuildXPHistory",UIParent,"EPU XP History",710,670)
    win:SetFrameStrata("DIALOG")
    local scroll=CreateFrame("ScrollFrame",nil,win);scroll:SetPoint("TOPLEFT",14,-42);scroll:SetPoint("BOTTOMRIGHT",-14,14)
    local child=CreateFrame("Frame",nil,scroll);child:SetWidth(670);child:SetHeight(610);scroll:SetScrollChild(child)
    scroll:EnableMouseWheel(true);scroll:SetScript("OnMouseWheel",function(self,d)
      self:SetVerticalScroll(math.max(0,math.min(math.max(0,child:GetHeight()-self:GetHeight()),self:GetVerticalScroll()-d*36)))
    end)
    win.pool=ns.NewWidgetPool(child);win.child=child;win.scroll=scroll
    win:SetScript("OnUpdate",function(self,dt)
      self.elapsed=(self.elapsed or 0)+dt;if self.elapsed>=5 then self.elapsed=0;self:Refresh() end
    end)
    win:HookScript("OnHide",function(self) self.selected=nil;GameTooltip:Hide() end)
    function win:Refresh()
      if self.refreshing then return end;self.refreshing=true
      Context(self);local pool=self.pool;pool:ReleaseAll()
      local C=ns.InterfaceColors;local y=-4
      local function Text(s,color,size,tag)
        local f=pool:Font(size or 12,color or C.text,tag);f:SetPoint("TOPLEFT",0,y);f:SetWidth(660);f:SetHeight(0)
        f:SetWordWrap(true);f:SetNonSpaceWrap(true);f:SetJustifyV("TOP");f:SetText(s)
        local h=math.max(14,math.ceil(f:GetStringHeight() or 14));f:SetHeight(h)
        y=y-math.max(22,h+8);return f
      end
      local function Row(items)
        local x=0
        for _,it in ipairs(items) do
          local b=pool:Button(it[1],it[2],24,it[4] and "accent" or nil,"controls")
          b:SetPoint("TOPLEFT",x,y)
          local who,character,realm=self.who,self.character,self.realm
          b:SetScript("OnClick",function()
            if who~=ns.me or character~=ns.cdb or realm~=Realm() then Context(self);self:Refresh();return end
            it[3]();Save(self);self:Refresh()
          end)
          if it[5]~=nil then b:SetEnabled(it[5]) end;x=x+it[2]+6
        end;y=y-32
      end
      if not ns.GetXPTrend or not ns.GetXPSummary then Text("XP history is unavailable. Fully restart WoW after installing the complete candidate.");self.refreshing=false;return end
      Row({{"Daily",70,function() self.period="day";self.page=0;self.selected=nil end,self.period=="day"},
        {"Weekly",76,function() self.period="week";self.page=0;self.selected=nil end,self.period=="week"},
        {"Monthly",80,function() self.period="month";self.page=0;self.selected=nil end,self.period=="month"},
        {self.all and (self.realm:match("^@region:") and "All alts (region)" or self.realm=="" and "All alts (scope)" or "All alts (realm)") or "This character",142,function() self.all=not self.all;self.page=0;self.selected=nil end},
        {"Gold tracker",104,function() if ns.OpenGoldTracker then ns.OpenGoldTracker();if _G.EPUGuildGoldTracker and _G.EPUGuildGoldTracker:IsShown() then self:Hide() end end end}})
      local trend=ns.GetXPTrend(self.period,self.page,not self.all)
      self.page=trend.page or self.page;local bins=trend.buckets or {}
      Row({{"Previous period",132,function() self.page=math.min(10000,self.page+1);self.selected=nil end,false,trend.canOlder~=false},
        {"Next period",110,function() self.page=math.max(0,self.page-1);self.selected=nil end,false,self.page>0},
        {"Current period",124,function() self.page=0;self.selected=nil end}})
      Text((self.scopeLabel or "Unknown scope").." - "..(self.all and "all locally recorded characters" or (ns.me or "Current character")),C.gold)
      Text(date("%Y-%m-%d %H:%M",trend.start).." to "..date("%Y-%m-%d %H:%M",trend.finish).." (computer local time)",C.muted,11)
      local summary=ns.GetXPSummary(trend.start,trend.finish,not self.all)
      if summary.available==false then
        Text("XP history unavailable",C.gold,15)
        Text(summary.coverage or "Saved history is preserved; this format cannot be read by the current version.",C.muted,12)
        self.child:SetHeight(math.max(610,-y+12));self.refreshing=false;return
      end
      Text(Number(summary.total)..(summary.coarse and " XP in retained overlapping-period data" or " XP recorded in this period"),C.text,15)
      local session=ns.GetXPSession and ns.GetXPSession() or {}
      Text("This login, current character: "..Number(session.xp).." XP / "..Duration(session.seconds).."; "..Number(session.rate).." XP/hr; level ETA "..Duration(session.eta),C.muted,11)
      if session.coverage then Text(session.coverage,C.muted,11) end
      if summary.coverage then Text(summary.coverage,C.muted,11) end
      if self.realm~="" and ns.GetXPUnscopedSummary then
        local unknown=ns.GetXPUnscopedSummary(0,nil,not self.all)
        if unknown.available~=false and (unknown.total or 0)>0 then
          Text(Number(unknown.total).." earlier XP has no verified region/realm. It remains saved separately and is not added to these totals.",C.gold,11)
        end
      end
      if summary.coarse or trend.coarse then Text("Older summaries retain totals and sources; unavailable hourly detail is not reconstructed.",C.gold,11) end
      Text("XP by source - hover or click a column for exact recorded amounts",C.gold)
      local box,inner=pool:Frame("xp-chart");box:SetSize(660,170);box:SetPoint("TOPLEFT",0,y)
      local bg=inner:Texture("BACKGROUND","bg");bg:SetAllPoints(box);bg:SetTexture("Interface\\BUTTONS\\WHITE8X8");bg:SetVertexColor(.06,.08,.11,1)
      local max=10;for _,b in ipairs(bins) do if b.available~=false then max=math.max(max,b.total or 0) end end
      local count=math.max(1,#bins);local width=600/count;local base=140;local labels={};local measure=inner:Font(10,C.muted,"date-measure");measure:SetWordWrap(false)
      for i,b in ipairs(bins) do
        local x=50+(i-1)*width;local h=0
        if b.available~=false then
          for _,cat in ipairs(ns.XPHistoryCategories or {}) do
            local value=(b.bySource or {})[cat.id] or 0
            if value>0 then
              local hh=math.max(.5,value/max*116);local t=inner:Texture("ARTWORK","source")
              t:SetTexture("Interface\\BUTTONS\\WHITE8X8");local rgb=cat.rgb or {.7,.7,.7};t:SetVertexColor(rgb[1],rgb[2],rgb[3],1)
              t:SetPoint("BOTTOMLEFT",box,"TOPLEFT",x,-base+h);t:SetSize(math.max(2,width-3),hh);h=h+hh
            end
          end
        end
        local hit=inner:Get("xp-hit",function(owner) return CreateFrame("Button",nil,owner) end)
        hit:SetPoint("TOPLEFT",box,"TOPLEFT",x,-12);hit:SetSize(math.max(2,width-2),130);hit:EnableMouse(true);hit.xpBucket=b;hit.xpWho=self.who;hit.xpCharacter=self.character;hit.xpRealm=self.realm
        hit:SetScript("OnEnter",Tooltip);hit:SetScript("OnLeave",function() GameTooltip:Hide() end)
        hit:SetScript("OnClick",function(w)
          if w.xpWho~=ns.me or w.xpCharacter~=ns.cdb or w.xpRealm~=Realm() then Context(self);self:Refresh();return end
          self.selected=w.xpBucket.start;self:Refresh()
        end)
        if count<=7 or i==1 or i==count or i%5==0 then
          local label=b.label or date("%d",b.start);measure:SetText(label)
          local size=math.min(600,math.ceil(measure:GetStringWidth())+2)
          local left=math.max(50,math.min(650-size,x+width/2-size/2))
          if i==count then
            while #labels>0 and labels[#labels].right+6>left do table.remove(labels) end
          end
          if #labels==0 or labels[#labels].right+6<=left then labels[#labels+1]={left=left,right=left+size,text=label} end
        end
        if b.available==false then local f=inner:Font(10,C.muted,"unknown");f:SetPoint("TOPLEFT",box,"TOPLEFT",x,-122);f:SetText("?") end
      end
      measure:Hide()
      for _,label in ipairs(labels) do
        local f=inner:Font(10,C.muted,"x-label");f:SetWordWrap(false);f:SetPoint("TOPLEFT",box,"TOPLEFT",label.left,-145)
        f:SetWidth(label.right-label.left);f:SetText(label.text);f.xpPlotLeft=label.left;f.xpPlotRight=label.right
      end
      for i=0,2 do local f=inner:Font(10,C.muted,"y-label");f:SetPoint("TOPLEFT",box,"TOPLEFT",1,-base+i*58);f:SetText(Number(max*i/2)) end
      y=y-180
      for _,b in ipairs(bins) do if self.selected==b.start then
        Text("Selected: "..date("%Y-%m-%d %H:%M",b.start).." - "..(b.available==false and "hourly detail unavailable" or Number(b.total).." XP"),C.gold)
        if b.available~=false then for _,cat in ipairs(ns.XPHistoryCategories or {}) do local n=(b.bySource or {})[cat.id] or 0;if n>0 then Text(cat.label..": "..Number(n),C.text,11) end end end
      end end
      Text("Period sources",C.gold)
      for _,cat in ipairs(ns.XPHistoryCategories or {}) do
        local value=(summary.bySource or {})[cat.id] or 0
        local pct=summary.total and summary.total>0 and 100*value/summary.total or 0
        Text(cat.label..": "..Number(value).." XP ("..string.format("%.1f",pct).."%)",C.text,12)
      end
      if (summary.total or 0)==0 then Text("No XP recorded in this period. Tracking starts with this installation; older gains cannot be recovered.",C.muted,11) end
      Text("Totals use observed XP changes. Sources require matching game evidence; unknown stays unattributed. Rested/bonus XP is already included in awards. History is private and is not synced to the guild or Discord.",C.muted,11)
      self.child:SetHeight(math.max(610,-y+12));self.refreshing=false
    end
  end
  win:Refresh();win:Show()
end
