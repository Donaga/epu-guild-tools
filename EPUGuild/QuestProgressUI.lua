-- Local evidence viewer. Provider snapshots are read only after an explicit click.
local _,ns=...
local win,context,snapshot,selected,draft
local COUNTS_NOTE="Counts are stored non-spacer/non-follow-up marks, not the provider percentage denominator."
local labels={complete="Completed (game evidence)",not_flagged="Not flagged complete",reported="Questie-reported turn-in",unknown="Unknown"}
local reasons={observed_turn_in="Turn-in observed this login.",flagged_complete="The game currently flags this quest complete.",provider_turn_in_not_native="Provider report; the game has not confirmed completion.",not_flagged_not_overall_readiness="The game does not currently flag this quest complete; this is not an overall readiness check.",native_completion_unavailable="Native completion is unavailable.",invalid_id_or_context="A valid quest ID and character context are required."}
local sources={native_event="Game turn-in observed this login",native_query="Game completion query",questie_report="Questie callback this login",unavailable="No readable game evidence"}
local function Safe(s)
  if not ns.IsReadableString(s) then return "Unavailable" end
  return s:sub(1,300):gsub("|","||")
end
local function Scope()
  if ns.GetXPHistoryScope then local key=ns.GetXPHistoryScope();return key end
  return ""
end
local function Current(c) return c and c.who==ns.me and c.character==ns.cdb and c.scope==Scope() end
local function Bind() return {who=ns.me,character=ns.cdb,scope=Scope()} end
function ns.OpenQuestProgress()
  if not win then
    win=ns.InterfaceWindow("EPUGuildQuestProgress",UIParent,"Quest progress - personal evidence",710,620)
    local scroll=CreateFrame("ScrollFrame",nil,win)
    scroll:SetPoint("TOPLEFT",14,-42);scroll:SetPoint("BOTTOMRIGHT",-14,14);scroll:EnableMouseWheel(true)
    local child=CreateFrame("Frame",nil,scroll);child:SetWidth(668);child:SetHeight(550);scroll:SetScrollChild(child)
    scroll:SetScript("OnMouseWheel",function(self,d) self:SetVerticalScroll(math.max(0,math.min(math.max(0,child:GetHeight()-self:GetHeight()),self:GetVerticalScroll()-d*36))) end)
    win.pool=ns.NewWidgetPool(child);win.attunePage=1;win.questPage=1
    function win:Refresh()
      if not Current(context) then context=Bind();snapshot=nil;selected=nil;draft=nil;self.attunePage=1;self.questPage=1;scroll:SetVerticalScroll(0) end
      local captured=context
      local pool,C=self.pool,ns.InterfaceColors;pool:ReleaseAll();local y=-4
      local function Text(text,color)
        local f=pool:Font(12,color or C.text,"quest-progress-text")
        f:SetPoint("TOPLEFT",0,y);f:SetWidth(660);f:SetHeight(0);f:SetWordWrap(true);f:SetNonSpaceWrap(true);f:SetJustifyV("TOP");f:SetText(text)
        local h=math.max(16,math.ceil(f:GetStringHeight() or 16));f:SetHeight(h);y=y-h-9
      end
      local function Button(text,width,x,fn,enabled)
        local b=pool:Button(text,width,24,nil,"quest-progress-button");b:SetPoint("TOPLEFT",x,y)
        b:SetScript("OnClick",function()
          if captured~=context or not Current(captured) then self:Refresh();return end
          fn();scroll:SetVerticalScroll(0);self:Refresh()
        end)
        if enabled==false then b:SetEnabled(false) end
      end
      Text(Safe(ns.me or "Current character").." - private, current-character evidence",C.gold)
      Text("This view never changes readiness, signups or provider data. Not flagged complete does not mean unavailable or unready. Provider reports do not prove dungeon entry eligibility.",C.muted)
      Button("Refresh evidence",146,0,function() end)
      Button("Read Attune progress",174,154,function()
        snapshot=ns.ReadAttuneProgress and ns.ReadAttuneProgress() or {state="unknown",reason="Adapter unavailable"};self.attunePage=1
      end)
      y=y-34
      self.questInput=pool:Input(130,"Quest ID","quest-progress-id");self.questInput:SetPoint("TOPLEFT",0,y);self.questInput:SetText(draft or "")
      self.questInput:SetScript("OnTextChanged",function(input) if captured==context and Current(captured) then local s=input:GetText();if ns.IsReadableString(s) then draft=s:sub(1,12) end end end)
      Button("Check quest ID",142,138,function()
        local id=type(draft)=="string" and draft:match("^%d+$") and tonumber(draft)
        selected=id and id>0 and id<=2147483647 and id or false
      end)
      y=y-34
      local function Evidence(row)
        Text(Safe(row.title or ("Quest "..tostring(row.id))).." (#"..tostring(row.id).."): "..(labels[row.state] or "Unknown"))
        Text((sources[row.source] or "Unknown source")..(row.providerReported and "; Questie also reported a turn-in" or "")..". "..(reasons[row.reason] or "Evidence status unavailable.")..(row.observedAt and (" Read/observed "..date("%Y-%m-%d %H:%M",row.observedAt)..".") or ""),C.muted)
      end
      if selected==false then Text("Enter a numeric quest ID greater than zero.",C.gold)
      elseif selected and ns.GetQuestEvidence then Evidence(ns.GetQuestEvidence(selected)) end
      local observer=ns.GetQuestEvidenceStatus and ns.GetQuestEvidenceStatus() or {}
      local statuses={absent="not installed/loaded",unsupported="unsupported API",waiting="waiting for readiness",observing="listening for updates",failed="unavailable after a provider error"}
      Text("Questie: "..(statuses[observer.status] or "unknown")..(observer.version and (" / "..Safe(observer.version)) or ""),C.muted)
      Text("Quests checked or observed this login",C.gold)
      Text("Questie uses its supported ready/update callbacks. It does not expose a supported historical completion lookup here. Earlier quests can be checked by ID using the game API.",C.muted)
      local rows=ns.GetQuestEvidenceRows and ns.GetQuestEvidenceRows() or {}
      local pages=math.max(1,math.ceil(#rows/12));self.questPage=math.min(self.questPage,pages)
      if #rows==0 then Text("No quest observations yet. Turn in a quest, or check a known quest ID above.",C.muted) end
      for i=(self.questPage-1)*12+1,math.min(#rows,self.questPage*12) do Evidence(rows[i]) end
      if pages>1 then
        Button("Previous quests",140,0,function() self.questPage=self.questPage-1 end,self.questPage>1)
        Button("Next quests",140,148,function() self.questPage=self.questPage+1 end,self.questPage<pages);y=y-34
      end
      Text("Attune progress",C.gold)
      if not snapshot then Text("Click Read Attune progress to inspect only this character's runtime records. Attune is optional; no data is imported into guild readiness.",C.muted)
      elseif snapshot.state~="available" and snapshot.state~="ok" then Text("Attune: "..Safe(snapshot.reason or snapshot.state)..". Nothing was changed.",C.gold)
      else
        Text("Attune "..Safe(snapshot.version).." / "..Safe(snapshot.character).." / read "..(snapshot.readAt and date("%Y-%m-%d %H:%M",snapshot.readAt) or "time unavailable"),C.muted)
        Text("Provider-reported snapshot; underlying record age unknown. Attune can infer or manually mark progress. Even 100% is not game-confirmed attunement. Read again after changes.",C.muted)
        if ns.IsReadableString(snapshot.caution) then Text(Safe(snapshot.caution),C.muted) end
        Text(COUNTS_NOTE,C.muted)
        local chains=snapshot.chains or {};local count=math.max(1,math.ceil(#chains/16));self.attunePage=math.min(self.attunePage,count)
        if #chains==0 then Text("No readable chain records for this character.",C.muted) end
        for i=(self.attunePage-1)*16+1,math.min(#chains,self.attunePage*16) do
          local row=chains[i]
          Text(Safe(row.name)..": "..(row.percent~=nil and tostring(row.percent).."% reported" or "percentage unknown")..(row.completedSteps and row.totalSteps and (" / "..row.completedSteps.." of "..row.totalSteps.." stored step marks") or ""))
          if row.reason then
            -- Explain shared caveats once per page, retaining chain-specific warnings.
            local reason=row.reason
            if not ns.IsReadableString(reason) then
              Text("Unavailable",C.muted)
            else
              if ns.IsReadableString(snapshot.caution) and reason:sub(1,#snapshot.caution)==snapshot.caution then
                reason=reason:sub(#snapshot.caution+1):gsub("^%s+","")
              end
              if reason~="" and reason~=COUNTS_NOTE then Text(Safe(reason),C.muted) end
            end
          end
        end
        if count>1 then
          Button("Previous chains",140,0,function() self.attunePage=self.attunePage-1 end,self.attunePage>1)
          Button("Next chains",140,148,function() self.attunePage=self.attunePage+1 end,self.attunePage<count);y=y-34
        end
      end
      child:SetHeight(math.max(550,-y+12))
      scroll:SetVerticalScroll(math.max(0,math.min(scroll:GetVerticalScroll(),math.max(0,child:GetHeight()-scroll:GetHeight()))))
    end
    win:SetScript("OnUpdate",function(self,dt)
      self.elapsed=(self.elapsed or 0)+dt
      if self.elapsed>=2 then self.elapsed=0;if not Current(context) then self:Refresh() end end
    end)
    win:HookScript("OnHide",function() snapshot=nil;selected=nil;draft=nil;context=nil end)
  end
  win:Refresh();win:Show()
end
