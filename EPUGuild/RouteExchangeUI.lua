local _, ns = ...
local window
function ns.ShowEpuRouteExchange(item)
  if not window then
    local w = ns.InterfaceWindow("EPUGuildRouteExchange",UIParent,"EPU route exchange - review only",700,650)
    window = w
    local label = w:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
    label:SetPoint("TOPLEFT",20,-45); label:SetText("Item ID (personal recordings in current zone)")
    w.item = ns.InterfaceInput(w,85,"",true); w.item:SetPoint("TOPLEFT",20,-65); w.item:SetAutoFocus(false); w.item:SetMaxLetters(8)
    w.export = ns.InterfaceButton(w,"Export my points",155,25); w.export:SetPoint("TOPLEFT",120,-65)
    w.review = ns.InterfaceButton(w,"Review pasted text",165,25); w.review:SetPoint("TOPLEFT",290,-65)
    local inputScroll = CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    inputScroll:SetPoint("TOPLEFT",20,-105); inputScroll:SetPoint("BOTTOMRIGHT",-38,350)
    w.input = ns.InterfaceInput(inputScroll,630,"Paste EPU route text here.")
    w.input:SetPoint("TOPLEFT",0,0); w.input:SetMultiLine(true); w.input:SetAutoFocus(false)
    w.input:SetHeight(170); w.input:SetMaxLetters(4097); w.input:SetJustifyV("TOP")
    inputScroll:SetScrollChild(w.input)
    w.input:SetScript("OnTextChanged",function(self)
      w.snapshot=nil
      self:SetHeight(math.max(170,(self:GetNumLines() or 1)*16+20))
      if w.result then w:Display("Text changed. Click Review pasted text. Imports are review-only and never start a route.") end
    end)
    local scroll = CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    scroll:SetPoint("TOPLEFT",20,-320); scroll:SetPoint("BOTTOMRIGHT",-38,25)
    local body = CreateFrame("Frame",nil,scroll); body:SetWidth(630); scroll:SetScrollChild(body)
    w.result = body:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
    w.result:SetPoint("TOPLEFT",0,0); w.result:SetWidth(620); w.result:SetJustifyH("LEFT"); w.result:SetWordWrap(true)
    function w:Display(text)
      self.result:SetText(text); self.result:SetHeight(0)
      local height=math.max(100,self.result:GetStringHeight() or 100)
      self.result:SetHeight(height); body:SetHeight(height+12); scroll:SetVerticalScroll(0)
    end
    w.export:SetScript("OnClick",function()
      local text, reason = ns.ExportPersonalEpuRoute(tonumber(w.item:GetText()))
      w.input:SetText(text or ""); w.snapshot=nil
      w:Display(reason or "Export ready. Personal recording coordinates only; source age and map/data revisions unknown. Select the text and copy manually. Nothing was sent. Click Review pasted text to inspect.")
      if text then w.input:SetFocus(); w.input:HighlightText() end
    end)
    w.review:SetScript("OnClick",function()
      local review, reason = ns.ReviewEpuRouteText(w.input:GetText())
      w.snapshot=review
      w:Display(review and table.concat(ns.EpuRouteReviewLines(review),"\n\n") or reason)
    end)
    w.item:SetScript("OnTextChanged",function() w.input:SetText(""); w.snapshot=nil end)
    w:SetScript("OnHide",function() w.input:SetText(""); w.snapshot=nil end)
  end
  window.item:SetText(item and tostring(item) or ""); window.input:SetText("")
  window:Display("Export your personally recorded points or paste EPU route text for review. No provider databases are exported. Only the same project/interface/current outdoor map can be reviewed. Avoid-region exchange is unsupported.")
  window:Show()
end
local previous = SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD = function(text)
  local action, item
  if type(text)=="string" then action,item=text:match("^%s*(%S+)%s*(.-)%s*$") end
  if action and action:lower()=="routexchange" then ns.ShowEpuRouteExchange(tonumber(item)); return end
  return previous(text)
end
