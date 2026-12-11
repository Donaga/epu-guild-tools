-- Private reputation browser. Only explicit user edits save favorites/goals/notes.
local _,ns=...
local win,context,selected,noteDraft,categoryDraft,status
local ranks={"Hated","Hostile","Unfriendly","Neutral","Friendly","Honored","Revered","Exalted"}
local sorts={{value="category",label="Category / name"},{value="name",label="Name A-Z"},{value="standing",label="Highest standing"},{value="remaining",label="Closest to goal"},{value="gained",label="Session gains"}}
local function Safe(s)
 if not ns.IsReadableString(s) then return "Unavailable" end
 return s:sub(1,2000):gsub("|","||")
end
local function Num(n)
 if type(n)~="number" or (issecretvalue and issecretvalue(n)) or n~=n or n==math.huge or n==-math.huge then return "--" end
 return (tostring(math.floor(n)):reverse():gsub("(%d%d%d)","%1,"):reverse():gsub("^,",""))
end
local function Signed(n) return n and (n>0 and "+" or "")..Num(n) or "--" end
local function Duration(n)
 if not n or n<=0 then return "--" end
 if n>=86400 then return string.format("%.1f days",n/86400) end
 return string.format("%dh %dm",math.floor(n/3600),math.floor(n%3600/60))
end
local function Scope() if ns.GetXPHistoryScope then return ns.GetXPHistoryScope() end return "" end
local function Current(c) return c and c.who==ns.me and c.character==ns.cdb and c.scope==Scope() end
local function Bind() return {who=ns.me,character=ns.cdb,scope=Scope()} end
function ns.OpenReputationTracker()
 if not win then
  win=ns.InterfaceWindow("EPUGuildReputation",UIParent,"Reputation - categories, goals and history",760,690)
  win.view={sort="category",search=""};win.page=1
  local function Guard(fn)
   return function(button) if not Current(context) then win:Refresh();return end;fn(button) end
  end
  local function Control(label,width,x,y,fn)
   local b=ns.InterfaceButton(win,label,width,24);b:SetPoint("TOPLEFT",x,y);b:SetScript("OnClick",Guard(fn));return b
  end
  local search=ns.InterfaceInput(win,340,"Search factions / notes");search:SetPoint("TOPLEFT",14,-44);win.search=search
  search:SetScript("OnTextChanged",function(self)
   local text=self:GetText();if ns.IsReadableString(text) then win.view.search=text:sub(1,120);win.page=1;win.searchPending=.2 end
  end)
  Control("Refresh",106,364,-44,function() if ns.RefreshReputationTracker then ns.RefreshReputationTracker() end;win:Refresh() end)
  Control("Clear filters",126,478,-44,function() win.view={sort="category",search=""};search:SetText("");win.page=1;win:Refresh() end)
  local function Pick(button,items,current,fn)
   local captured,generation=context,win.generation
   ns.OpenMenu(button,items,current,function(value)
    if captured~=context or generation~=win.generation or not Current(captured) or not win:IsShown() then return end
    fn(value);win.page=1;win.scroll:SetVerticalScroll(0);win:Refresh()
   end)
  end
  local function Categories(button,page)
   local previousPage,nextPage={},{}
   local items={{label="All categories",value=false}};local cats=win.report and win.report.categories or {};page=page or 1
   for i=(page-1)*12+1,math.min(#cats,page*12) do
    local c=cats[i];local value=type(c)=="table" and (c.label or c.name or c.id) or c
    items[#items+1]={label=Safe(value),value=value}
   end
   if page>1 then items[#items+1]={label="Previous categories...",value=previousPage} end
   if page*12<#cats then items[#items+1]={label="More categories...",value=nextPage} end
   local captured,generation=context,win.generation
   ns.OpenMenu(button,items,win.view.category,function(value)
    if captured~=context or generation~=win.generation or not Current(captured) or not win:IsShown() then return end
    if value==nextPage then Categories(button,page+1);return elseif value==previousPage then Categories(button,page-1);return end
    win.view.category=value or nil;win.page=1;win.scroll:SetVerticalScroll(0);win:Refresh()
   end)
  end
  win.category=Control("All categories",230,14,-78,function(button) Categories(button,1) end)
  win.standing=Control("Any standing",166,252,-78,function(button)
   local items={{label="Any standing",value=false}};for id,name in ipairs(ranks) do items[#items+1]={label=name,value=id} end
   Pick(button,items,win.view.standing,function(value) win.view.standing=value or nil end)
  end)
  win.sort=Control("Sort: Category",166,426,-78,function(button) Pick(button,sorts,win.view.sort,function(value) win.view.sort=value end) end)
  win.favorites=Control("Tracked only: Off",166,14,-110,function() win.view.favoritesOnly=not win.view.favoritesOnly;win.page=1;win:Refresh() end)
  win.changed=Control("Changed this login: Off",202,188,-110,function() win.view.changedOnly=not win.view.changedOnly;win.page=1;win:Refresh() end)
  local scroll=CreateFrame("ScrollFrame",nil,win);scroll:SetPoint("TOPLEFT",14,-146);scroll:SetPoint("BOTTOMRIGHT",-14,14);scroll:EnableMouseWheel(true)
  local child=CreateFrame("Frame",nil,scroll);child:SetWidth(710);child:SetHeight(520);scroll:SetScrollChild(child)
  scroll:SetScript("OnMouseWheel",function(self,d) self:SetVerticalScroll(math.max(0,math.min(math.max(0,child:GetHeight()-self:GetHeight()),self:GetVerticalScroll()-d*36))) end)
  win.pool=ns.NewWidgetPool(child);win.scroll=scroll
  function win:Refresh()
   if not Current(context) then
    context=Bind();selected=nil;noteDraft=nil;categoryDraft=nil;status=nil;self.view={sort="category",search=""};self.page=1;search:SetText("");scroll:SetVerticalScroll(0)
   end
   self.generation=(self.generation or 0)+1;local generation=self.generation
   local captured=context;local C,pool=ns.InterfaceColors,self.pool;pool:ReleaseAll();local y=-4
   local function Text(text,color,size)
    local f=pool:Font(size or 12,color or C.text,"rep-text");f:SetPoint("TOPLEFT",0,y);f:SetWidth(708);f:SetHeight(0);f:SetWordWrap(true);f:SetNonSpaceWrap(true);f:SetJustifyV("TOP");f:SetText(text)
    local h=math.max(16,math.ceil(f:GetStringHeight() or 16));f:SetHeight(h);y=y-h-8
   end
   local function Button(label,width,x,fn,enabled)
    local b=pool:Button(label,width,24,nil,"rep-button");b:SetPoint("TOPLEFT",x,y)
    b:SetScript("OnClick",function(button) if captured~=context or generation~=self.generation or not Current(captured) then self:Refresh();return end;local result=fn(button);if result~="menu" then self:Refresh() end end)
    if enabled==false then b:SetEnabled(false) end;return b
   end
   local function Result(ok,why) status=why or (ok and "Saved for this character." or "This setting could not be saved.") end
   local report=ns.GetReputationTracker and ns.GetReputationTracker(self.view) or {available=false,reason="Tracker unavailable",rows={},categories={}}
   self.report=report;local rows=report.rows or {}
   self.category:SetText("Category: "..Safe(self.view.category or "All"):sub(1,27));self.standing:SetText(self.view.standing and (ranks[self.view.standing] or "Unknown") or "Any standing")
   for _,sort in ipairs(sorts) do if sort.value==self.view.sort then self.sort:SetText("Sort: "..sort.label) end end
   self.favorites:SetText(self.view.favoritesOnly and "Tracked only: On" or "Tracked only: Off");self.changed:SetText(self.view.changedOnly and "Changed this login: On" or "Changed this login: Off")
   Text(Safe(ns.me or "Current character").." - private reputation history",C.gold,14)
   if report.reason then Text(Safe(report.reason),C.gold) end
   Text(Safe(report.coverage or "Only native visible factions are listed. Expand game Reputation headers to discover hidden factions. Initial reads and reloads do not count as earned reputation."),C.muted,11)
   if status then Text(Safe(status),C.gold) end
   -- Locate the selected faction in the unfiltered native snapshot so filters do not change its identity.
   local all=ns.GetReputationTracker and ns.GetReputationTracker({sort="name"}) or {rows={}};local detail
   for _,row in ipairs(all.rows or {}) do if row.id==selected then detail=row;break end end
   if selected and not detail then selected=nil;noteDraft=nil;categoryDraft=nil;Text("The selected faction is no longer readable in the native list.",C.gold) end
   local function Progress(row)
    if type(row.percent)=="number" then
     local fraction=math.max(0,math.min(1,row.percent/100))
     local bg=pool:Texture("BACKGROUND","rep-bar-bg");bg:SetTexture("Interface\\BUTTONS\\WHITE8X8");bg:SetVertexColor(.12,.15,.19,1);bg:SetPoint("TOPLEFT",0,y);bg:SetSize(700,7)
     if fraction>0 then local fill=pool:Texture("ARTWORK","rep-bar");fill:SetTexture("Interface\\BUTTONS\\WHITE8X8");fill:SetVertexColor(.35,.75,.5,1);fill:SetPoint("TOPLEFT",0,y);fill:SetSize(700*fraction,7) end;y=y-14
    end
   end
   if detail then
    Text(Safe(detail.name).." - "..Safe(detail.standingName or ranks[detail.standing] or "Unknown standing"),C.gold,14)
    Text("Category: "..Safe(detail.category)..(detail.customCategory and (" / native: "..Safe(detail.nativeCategory)) or ""),C.muted)
    Progress(detail)
    if detail.maxReached then Text("Exalted reached - no further standard standing goal.")
    else Text("Next rank: "..Num(detail.remaining).." reputation remaining"..(detail.percent and (" / "..string.format("%.1f",detail.percent).."% of current rank") or "; progress unknown")) end
    if detail.reason then Text(Safe(detail.reason),C.muted,11) end
    local id=detail.id
    Button(detail.favorite and "Untrack faction" or "Track faction",144,0,function() Result(ns.SetReputationFavorite(id,not detail.favorite)) end,report.storageAvailable~=false)
    Button("Goal: "..Safe(detail.goalName or "Next rank")..(detail.goalAutomatic and " (auto)" or ""),176,152,function(button)
     local items={{label="Next rank (automatic)",value=0}};for rank=4,8 do items[#items+1]={label=ranks[rank],value=rank} end
     Pick(button,items,detail.goalAutomatic and 0 or detail.goalRank or 0,function(value) local target=value;if target==0 then target=nil end;Result(ns.SetReputationGoal(id,target)) end);return "menu"
    end,detail.standard==true and report.storageAvailable~=false)
    Button("Close details",126,336,function() selected=nil;noteDraft=nil;categoryDraft=nil end);y=y-34
    if detail.goalRemaining==0 then Text("Your standard standing goal is reached.",C.gold) end
    Text("Goal remaining: "..Num(detail.goalRemaining).." / ETA: "..Duration(detail.session and detail.session.eta).." at this login's observed net rate",C.muted)
    local session=detail.session or {}
    Text("This login: +"..Num(session.gained).." gained / -"..Num(session.lost).." lost / "..Signed(session.net).." net / "..Signed(session.rate).." net rep/hr")
    local history=detail.history or {}
    for _,entry in ipairs({{"Today",history.today},{"Last 7 local dates",history.week},{"Last 30 local dates",history.month}}) do
     local h=entry[2];if h then
      if h.available==false then Text(entry[1]..": exact total unavailable (missing history or overlapping/unknown dates)",C.muted)
      else Text(entry[1]..": +"..Num(h.gained).." / -"..Num(h.lost).." / "..Signed(h.net).." net",C.muted) end
     end
    end
    Text("Daily summaries have no automatic expiry. Observed changes only; no historical recovery or quest/source attribution. ETA is an estimate, not guaranteed turn-ins.",C.muted,11)
    if ns.SetReputationNote then
     self.note=pool:Input(530,"Plain notes: goal / reward / vendor (240 characters)","rep-note");self.note:SetPoint("TOPLEFT",0,y);self.note:SetText(noteDraft or detail.note or "")
     Button("Save note",128,538,function() Result(ns.SetReputationNote(id,self.note:GetText()));noteDraft=nil end,report.storageAvailable~=false)
     self.note:SetScript("OnTextChanged",function(input) if generation==self.generation and Current(captured) then noteDraft=input:GetText() end end);y=y-34
    end
    if ns.SetReputationCategory then
     self.group=pool:Input(530,"Custom category: 60 characters; blank uses native","rep-group");self.group:SetPoint("TOPLEFT",0,y);self.group:SetText(categoryDraft or detail.customCategory or "")
     Button("Save category",128,538,function() Result(ns.SetReputationCategory(id,self.group:GetText()));categoryDraft=nil end,report.storageAvailable~=false)
     self.group:SetScript("OnTextChanged",function(input) if generation==self.generation and Current(captured) then categoryDraft=input:GetText() end end);y=y-34
    end
   end
   Text(Num(#rows).." matching factions",C.gold)
   local count=math.max(1,math.ceil(#rows/10));self.page=math.max(1,math.min(self.page,count))
   Button("Previous",102,0,function() self.page=self.page-1;scroll:SetVerticalScroll(0) end,self.page>1)
   Button("Next",102,110,function() self.page=self.page+1;scroll:SetVerticalScroll(0) end,self.page<count);y=y-34
   if #rows==0 then Text(report.available==false and "Native reputation data is unavailable." or "No factions match. Clear filters, or expand headers in the game's Reputation pane.",C.muted) end
   local category
   for i=(self.page-1)*10+1,math.min(#rows,self.page*10) do
    local row=rows[i];local id=row.id
    if self.view.sort=="category" and category~=row.category then category=row.category;Text(Safe(category),C.gold) end
    local title=pool:Font(13,C.text,"rep-title");title:SetPoint("TOPLEFT",0,y-2);title:SetWidth(538);title:SetHeight(0);title:SetWordWrap(true);title:SetText((row.favorite and "* " or "")..Safe(row.name).." - "..Safe(row.standingName or ranks[row.standing] or "Unknown"))
    Button(selected==id and "Selected" or "Details",126,570,function() selected=id;noteDraft=nil;categoryDraft=nil;scroll:SetVerticalScroll(0) end)
    y=y-math.max(32,math.ceil(title:GetStringHeight() or 16)+10)
    Progress(row)
    Text((row.goalRemaining~=nil and (Num(row.goalRemaining).." to "..Safe(row.goalName or "next rank")) or "Goal distance unavailable").." / session "..Signed(row.session and row.session.net),C.muted,11)
   end
   child:SetHeight(math.max(520,-y+12));scroll:SetVerticalScroll(math.max(0,math.min(scroll:GetVerticalScroll(),math.max(0,child:GetHeight()-scroll:GetHeight()))))
  end
  win:SetScript("OnUpdate",function(self,dt)
   if self.searchPending then self.searchPending=self.searchPending-dt;if self.searchPending<=0 then self.searchPending=nil;self:Refresh() end end
   self.elapsed=(self.elapsed or 0)+dt
   if self.elapsed>=2 then self.elapsed=0
    if not Current(context) or not ((self.note and self.note:HasFocus()) or (self.group and self.group:HasFocus()) or (_G.EPUGuildMenu and _G.EPUGuildMenu:IsShown())) then self:Refresh() end
   end
  end)
  win:HookScript("OnHide",function() context=nil;selected=nil;noteDraft=nil;categoryDraft=nil;if _G.EPUGuildMenu then _G.EPUGuildMenu:Hide() end end)
 end
 if ns.RefreshReputationTracker then ns.RefreshReputationTracker() end
 win:Refresh();win:Show()
end
function ns.RefreshReputationUI() if win and win:IsShown() then win.elapsed=2 end end
