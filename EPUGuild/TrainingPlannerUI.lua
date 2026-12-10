local ADDON,ns=...
local win,status,capDraft,context
local function Owner(c) return c and c.character==ns.cdb and c.who==ns.me and c.guild==ns.GuildKey() end
local function Current(c) return Owner(c) and c.store==(ns.cdb and ns.cdb.trainingPlanner) end
local function Bind() return {character=ns.cdb,who=ns.me,guild=ns.GuildKey(),store=ns.cdb and ns.cdb.trainingPlanner} end
local function Money(value) return value~=nil and ns.MoneyText(value) or 'Unavailable' end
function ns.OpenTrainingPlanner()
  if not win then
    win=ns.InterfaceWindow('EPUGuildTrainingPlanner',UIParent,'Personal training cost plan',560,520)
    local scroll=CreateFrame('ScrollFrame',nil,win)
    scroll:SetPoint('TOPLEFT',12,-44);scroll:SetPoint('BOTTOMRIGHT',-12,12);scroll:EnableMouseWheel(true)
    local child=CreateFrame('Frame',nil,scroll);child:SetWidth(530);child:SetHeight(440);scroll:SetScrollChild(child)
    scroll:SetScript('OnMouseWheel',function(self,delta) self:SetVerticalScroll(math.min(math.max(0,child:GetHeight()-self:GetHeight()),math.max(0,self:GetVerticalScroll()-delta*36))) end)
    win.pool=ns.NewWidgetPool(child)
    function win:Refresh()
      if not Current(context) then capDraft=nil;status=nil;context=Bind() end
      local pool,C=self.pool,ns.InterfaceColors
      pool:ReleaseAll()
      local y=-4
      local function Line(text,color)
        local label=pool:Font(11,color or C.text,'training-line')
        label:SetPoint('TOPLEFT',0,y);label:SetWidth(520);label:SetWordWrap(true);label:SetText(text)
        y=y-math.max(20,(label:GetStringHeight() or 28)+6)
      end
      local function Button(text,width,x,callback,enabled)
        local b=pool:Button(text,width,22)
        local captured=context
        b:SetPoint('TOPLEFT',x,y);b:SetScript('OnClick',function()
          if captured~=context or not Current(captured) then
            if not Current(context) then win:Refresh() end
            ns.Print('Character, guild or planner store changed; reopen the training plan.');return
          end
          callback()
          if Owner(captured) then captured.store=ns.cdb and ns.cdb.trainingPlanner end
          win:Refresh()
        end)
        if enabled==false then b:SetEnabled(false) end
        return b
      end
      Button('Capture trainer',124,0,function() local _,message=ns.CaptureTrainingQuotes();status=message end,ns.TrainingTrainerOpen())
      Button("Read WT estimates",144,130,function() local _,message=ns.ImportTrainingEstimates();status=message end)
      Button('Refresh plan',108,280,function() status=nil end)
      Button('Clear selections',126,394,function() ns.ClearTrainingSelections();status='Selections cleared; quotes and spending budgets kept.' end)
      y=y-30
      Line('Quotes only: use the game trainer to learn. No training, buying or changes to Gold Tracker spending limits happen here.',C.muted)
      if status then Line(status,C.gold) end
      local summary=ns.TrainingPlanSummary()
      if summary.storageUnavailable then Line('Personal planner data has an unsupported version/shape. Keep saved data and ask for help; nothing was replaced.',C.gold) end
      Line('Selected: '..summary.selected..' / quoted cost subtotal: '..Money(summary.quotedSubtotal)..(summary.complete and '' or ' (incomplete)'),C.gold)
      Line('Already learned excluded: '..summary.excludedKnown..'; unknown price: '..summary.unknownCost..'; unknown learned state: '..summary.unknownKnowledge..'; requirements unconfirmed: '..summary.requirementsUnconfirmed..'.',C.muted)
      Line('On hand: '..Money(summary.cash)..'; quoted shortfall: '..Money(summary.shortfall)..'. Missing prices/requirements can increase what you need.',C.muted)
      if summary.unidentified>0 then Line(summary.unidentified..' trainer rows lacked a verified spell identity and cannot enter the plan.',C.gold) end
      local draft=capDraft or (summary.cap and tostring(summary.cap/10000) or '')
      win.capInput=pool:Input(110,'My plan cap (g)','training-cap');win.capInput:SetPoint('TOPLEFT',0,y);win.capInput:SetText(draft)
      local captured=context
      win.capInput:SetScript('OnTextChanged',function(self) if captured==context and Current(captured) then capDraft=self:GetText() end end)
      Button('Set plan cap',108,118,function()
        local text=win.capInput:GetText()
        local gold=tonumber(text)
        if text=='' then ns.SetTrainingPlanCap(nil);status='Planning cap cleared.'
        elseif gold and gold>=0 and gold<=100000000 and gold==gold and ns.SetTrainingPlanCap(math.floor(gold*10000+.5)) then status='Personal planning cap saved.'
        else status='Enter a nonnegative gold amount, or clear the field.' end
      end)
      y=y-30
      Line('My planning cap: '..Money(summary.cap)..(summary.overCap and ' / selected quoted subtotal exceeds it' or '')..'. This is a comparison, not money reserved or a spending limit.',summary.overCap and C.gold or C.muted)
      if #summary.rows==0 then Line('No personal quotes yet. Open a trainer and capture visible services, or explicitly read compatible WT_API v1 estimates.',C.muted) end
      for _,row in ipairs(summary.rows) do
        local current=row
        Button(row.known==true and 'Learned' or row.selected and 'Remove' or 'Add',74,0,function() ns.SelectTrainingQuote(current.id,not current.selected) end,row.known~=true)
        local label=pool:Font(12,C.text,'training-title');label:SetPoint('TOPLEFT',84,y-2);label:SetWidth(430);label:SetWordWrap(true);label:SetText(row.name..(row.rank~='' and (' / '..row.rank) or ''))
        y=y-math.max(28,(label:GetStringHeight() or 20)+8)
        local evidence=row.source=='native' and ('Native trainer quote; observed '..(row.age and (math.floor(row.age/60)..' minutes ago') or 'at an unconfirmed time'))
          or ("What's Training API v1 estimate; read "..(row.age and (math.floor(row.age/60)..' minutes ago') or 'at an unconfirmed time')..'; underlying data age unknown')
        Line(Money(row.cost)..' / '..evidence..'.',C.muted)
        if not row.sourceActive then Line('The latest optional source no longer reports this row. Historical selection is kept; its price and availability are unconfirmed.',C.gold) end
        Line((row.known==true and 'Learned; excluded from selected cost.' or row.known==nil and 'Learned state unavailable; excluded from cost subtotal.' or row.ambiguous and 'Conflicting duplicate quote prices; price unavailable.' or ('Source availability: '..row.status..(row.level and (' / source level '..row.level) or '')..'; confirm requirements at the trainer.')),C.muted)
      end
      child:SetHeight(math.max(440,-y+16))
    end
  end
  win:Refresh();win:Show()
end
function ns.RefreshTrainingPlanner()
  if win and win:IsShown() and (not Current(context) or not (win.capInput and win.capInput.HasFocus and win.capInput:HasFocus())) then win:Refresh() end
end
SLASH_EPUTRAINING1='/eputraining'
SlashCmdList.EPUTRAINING=function() ns.OpenTrainingPlanner() end
