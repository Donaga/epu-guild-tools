local _,ns=...
local window
local function Font(w,text,y,height)
  local f=ns.InterfaceFont(w,12,ns.InterfaceColors.text);f:SetPoint('TOPLEFT',20,y);f:SetWidth(760);f:SetHeight(height);f:SetWordWrap(true);f:SetText(text);return f
end
local function Input(w,width,label,x,y)
  local b=ns.InterfaceInput(w,width,label);b:SetPoint('TOPLEFT',x,y);return b
end
local function Button(w,label,width,x,y,fn)
  local b=ns.InterfaceButton(w,label,width,26);b:SetPoint('TOPLEFT',x,y);b:SetScript('OnClick',fn);return b
end
function ns.ShowRestockTargets(item)
  if not window then
    local w=ns.InterfaceWindow('EPUGuildRestockTargets',UIParent,'Suggested restock targets',800,730);window=w
    function w:Allowed() return self:IsShown() and self.character==ns.cdb and self.guild==ns.GuildKey() and self.who==ns.me end
    function w:Invalidate()
      if self.report then ns.RejectRestockTarget(self.report) end
      self.report=nil;self.minimum:SetEnabled(false);self.target:SetEnabled(false);self.reject:SetEnabled(false)
      self.status:SetText('Review current evidence before applying a policy. Proposals remain private until Apply.')
    end
    Font(w,'Review one item at a time. Edit or reject every proposal. Actual consumption and complete history are unavailable.',-45,38)
    w.item=Input(w,230,'Item link or ID',20,-90)
    w.kit=Button(w,'Optional upcoming kit',280,270,-90,function(button)
      if not w:Allowed() then return end
      local options={{label='No upcoming kit selected',value=''}}
      for id,t in pairs(ns.KitBuilderTemplates and ns.KitBuilderTemplates() or {}) do options[#options+1]={label=t.title,value=id} end
      local character,guild=ns.cdb,ns.GuildKey()
      ns.OpenMenu(button,options,w.template or '',function(value)
        if not w:Allowed() or character~=ns.cdb or guild~=ns.GuildKey() then return end
        w.template=value~='' and value or nil;button:SetLabel(w.template and ns.KitBuilderTemplates()[w.template].title or 'Optional upcoming kit');w:Invalidate()
      end)
    end)
    w.clear=Button(w,'Clear kit',110,570,-90,function() if w:Allowed() then w.template=nil;w.kit:SetLabel('Optional upcoming kit');w:Invalidate() end end)
    w.recipient=Input(w,320,'Kit recipient: full guild name',20,-132)
    w.have=Input(w,180,'Known carried count',355,-132)
    Font(w,'Kit: one selected recipient and item only. For your toon, B10 scans carried bags; for another toon enter its known count (blank is unknown). Existing requests are deducted by B10.',-168,48)
    w.summary=Font(w,'Choose an item and Review.',-222,70)
    w.history=Font(w,'',-296,70)
    w.coverage=Font(w,'',-370,132)
    Font(w,'One policy per item: Apply minimum replaces it with a standing restock threshold. Apply goal replaces it with a one-time target. Goals may close when stock reaches them.',-508,48)
    w.minValue=Input(w,95,'Minimum',20,-566);w.targetValue=Input(w,95,'Target',390,-566)
    local function Apply(kind,box)
      if not w:Allowed() then return end
      local ok,why=ns.ApplyRestockTarget(w.report,tonumber(box:GetText()),kind)
      if ok then w:Invalidate() end;w.status:SetText(why)
    end
    w.minimum=Button(w,'Apply minimum',220,125,-566,function() Apply('restock',w.minValue) end)
    w.target=Button(w,'Apply goal',220,495,-566,function() Apply('goal',w.targetValue) end)
    w.status=Font(w,'',-608,55)
    w.review=Button(w,'Review / refresh',180,20,-678,function()
      if not w:Allowed() then return end
      w:Invalidate();local itemID=ns.ItemID(w.item:GetText());local options
      if w.template then options={template=w.template,recipient=w.recipient:GetText(),counts=itemID and {[itemID]=tonumber(w.have:GetText())} or {},mats='me',wait=true} end
      local r,why=ns.PreviewRestockTarget(itemID,options);w.report=r
      if not r then w.status:SetText(why);return end
      local current,kind=ns.NeedEntry(r.current.value)
      w.summary:SetText(ns.ItemName(r.item,true)..': '..r.ledger.physical..' physical; '..r.ledger.requested..' existing request deductions; '..r.kit.units..' additional kit units. Current policy '..current..' '..kind..'. '..(r.partial and ('Partial known-demand baseline: minimum '..r.minimum..'; target '..r.target..'. Full target UNKNOWN.') or ('Suggested minimum '..r.minimum..'; target '..r.target..'.')))
      w.history:SetText(r.history.units..' units / '..r.history.events..' retained delivery events in 28 days; '..r.history.excluded..' request histories excluded; '..r.history.incomplete..' incomplete. '..r.confidence..'. Minimum = max(requests, 7-day proxy); target = max(minimum, requests + kit + 14-day proxy).')
      w.coverage:SetText(r.unknown..' '..r.kit.coverage..' Unknown craft-material lists: '..#r.ledger.unknownMaterials..'. '..table.concat(r.ledger.evidence,' '))
      w.minValue:SetText(tostring(r.minimum));w.targetValue:SetText(tostring(r.target))
      w.minimum:SetEnabled(ns.IsBankTrusted(ns.me));w.target:SetEnabled(ns.IsBankTrusted(ns.me));w.reject:SetEnabled(true)
      w.status:SetText(r.partial and r.demandMessage or 'Private proposal only. Edit either quantity before applying. Zero does not remove a policy; use the existing needs controls.')
    end)
    w.reject=Button(w,'Reject proposal',180,220,-678,function() if w:Allowed() then w:Invalidate();w.summary:SetText('Proposal rejected privately. Review to generate another.');w.history:SetText('');w.coverage:SetText('');w.status:SetText('No policy changed.') end end)
    for _,box in ipairs({w.item,w.recipient,w.have}) do box:SetScript('OnTextChanged',function() if w.report then w:Invalidate() end end) end
  end
  if window.character~=ns.cdb or window.guild~=ns.GuildKey() or window.who~=ns.me then
    window.character=ns.cdb;window.guild=ns.GuildKey();window.who=ns.me;window.template=nil;window.kit:SetLabel('Optional upcoming kit');window.item:SetText('');window.recipient:SetText(ns.me);window.have:SetText('')
  end
  window:Show();window:Invalidate();if item then window.item:SetText(tostring(item)) end
end
local personal=ns.AddPersonalActions
ns.AddPersonalActions=function(kind,key,det)
  if personal then personal(kind,key,det) end
  if kind=='item' or kind=='need' then det:Buttons({{'Review restock target',function() ns.ShowRestockTargets(tonumber(key)) end}}) end
end
local slash=SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD=function(text)
  if type(text)=='string' and text:lower():match('^%s*restock%s*$') then return ns.ShowRestockTargets() end
  return slash(text)
end
