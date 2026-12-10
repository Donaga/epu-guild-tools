local _,ns=...
local window,review,draft,context
local function Current(c)
  return c and c.character==ns.cdb and c.who==ns.me and c.guild==ns.GuildKey() and c.database==ns.db and c.account==(ns.db and ns.db.accountChars)
end
local function Bind() return {character=ns.cdb,who=ns.me,guild=ns.GuildKey(),database=ns.db,account=ns.db and ns.db.accountChars} end
local function ResetContext() if not Current(context) then review=nil;draft=nil;context=Bind() end end
local function Allowed(c)
  if c==context and Current(c) then return true end
  if not Current(context) then ResetContext();if window then window:Refresh() end end
  ns.Print('Character, guild or inventory context changed; reopen the private review.');return false
end
function ns.OpenPersonalInventory(item,needed)
  ResetContext()
  if item then draft=tostring(item);review=ns.PersonalInventoryReview(item,needed) end
  if not window then
    window=ns.InterfaceWindow('EPUGuildPersonalInventory',UIParent,'Review my other inventory',560,470)
    local scroll=CreateFrame('ScrollFrame',nil,window);scroll:SetPoint('TOPLEFT',12,-44);scroll:SetPoint('BOTTOMRIGHT',-12,12);scroll:EnableMouseWheel(true)
    local child=CreateFrame('Frame',nil,scroll);child:SetWidth(530);child:SetHeight(390);scroll:SetScrollChild(child)
    scroll:SetScript('OnMouseWheel',function(self,delta) self:SetVerticalScroll(math.min(math.max(0,child:GetHeight()-self:GetHeight()),math.max(0,self:GetVerticalScroll()-delta*36))) end)
    window.pool=ns.NewWidgetPool(child)
    function window:Refresh()
      ResetContext();local captured=context
      local pool=self.pool;pool:ReleaseAll();local y=-4
      self.itemInput=pool:Input(160,'Item ID','personal-inventory-item');self.itemInput:SetPoint('TOPLEFT',0,y);self.itemInput:SetText(draft or '')
      self.itemInput:SetScript('OnTextChanged',function(self) if captured==context and Current(captured) then draft=self:GetText() end end)
      local read=pool:Button('Review item',120,22);read:SetPoint('TOPLEFT',170,y);read:SetScript('OnClick',function() if not Allowed(captured) then return end;review=ns.PersonalInventoryReview(tonumber(window.itemInput:GetText()));window:Refresh() end)
      local clear=pool:Button('Clear view',110,22);clear:SetPoint('TOPLEFT',300,y);clear:SetScript('OnClick',function() if not Allowed(captured) then return end;review=nil;draft='';window:Refresh() end)
      y=y-32
      local lines=review and ns.PersonalInventoryReviewLines(review) or {'Enter an item ID and choose Review item. This explicit read does not scan, move, buy or reserve anything.','Only visible same-context characters already known on your EPU account are included. Syndicator is optional; its snapshot age is unknown.','Current bags and equipped items, guild banks and warband data are excluded to avoid overlap. Shopping and request quantities are unchanged.'}
      for _,text in ipairs(lines) do local label=pool:Font(11,ns.InterfaceColors.text,'personal-inventory-line');label:SetPoint('TOPLEFT',0,y);label:SetWidth(520);label:SetWordWrap(true);label:SetText(text);y=y-math.max(22,(label:GetStringHeight() or 28)+8) end
      child:SetHeight(math.max(390,-y+12))
    end
  end
  window:Refresh();window:Show()
end
SLASH_EPUINVENTORY1='/epuinventory'
SlashCmdList.EPUINVENTORY=function(text) local id=tonumber(text);ns.OpenPersonalInventory(id) end
