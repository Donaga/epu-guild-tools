local _, ns = ...
local window
function ns.ShowEpuRouteExchange(item)
  if not window then
    local w = ns.InterfaceWindow("EPUGuildRouteExchange",UIParent,"EPU route exchange",700,650)
    window = w
    local label = w:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
    label:SetPoint("TOPLEFT",20,-45); label:SetText("Item ID (personal recordings in current zone)")
    w.item = ns.InterfaceInput(w,85,"",true); w.item:SetPoint("TOPLEFT",20,-65); w.item:SetAutoFocus(false); w.item:SetMaxLetters(8)
    w.export = ns.InterfaceButton(w,"Export my points",155,25); w.export:SetPoint("TOPLEFT",120,-65)
    w.review = ns.InterfaceButton(w,"Review pasted text",165,25); w.review:SetPoint("TOPLEFT",290,-65)
    w.save = ns.InterfaceButton(w,"Confirm private import",190,25); w.save:SetPoint("TOPLEFT",470,-65); w.save:SetEnabled(false)
    w.saved = ns.InterfaceButton(w,"Browse saved routes",170,25); w.saved:SetPoint("TOPLEFT",20,-280)
    w.start = ns.InterfaceButton(w,"Start reviewed route",190,25); w.start:SetPoint("TOPLEFT",205,-280); w.start:SetEnabled(false)
    local inputScroll = CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    inputScroll:SetPoint("TOPLEFT",20,-105); inputScroll:SetPoint("BOTTOMRIGHT",-38,385)
    w.input = ns.InterfaceInput(inputScroll,630,"Paste EPU route text here.")
    w.input:SetPoint("TOPLEFT",0,0); w.input:SetMultiLine(true); w.input:SetAutoFocus(false)
    w.input:SetHeight(170); w.input:SetMaxLetters(4097); w.input:SetJustifyV("TOP")
    inputScroll:SetScrollChild(w.input)
    w.input:SetScript("OnTextChanged",function(self)
      w.snapshot,w.token,w.startToken=nil,nil,nil; w.save:SetEnabled(false); w.start:SetEnabled(false)
      self:SetHeight(math.max(170,(self:GetNumLines() or 1)*16+20))
      if w.result then w:Display("Text changed. Click Review pasted text. Review first; confirmation saves privately and never starts a route.") end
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
      local review, token, reason = ns.PrepareEpuRouteImport(w.input:GetText())
      w.snapshot,w.token=review,token; w.save:SetEnabled(token~=nil)
      local lines=review and ns.EpuRouteReviewLines(review)
      if lines then table.insert(lines,1,"Private route ID: "..review.importID.."\n"..review.importScope) end
      local startReview,startToken,startReason=ns.PreparePrivateRouteStart(w.input:GetText())
      w.startToken=startToken; w.start:SetEnabled(startToken~=nil)
      if lines then
        table.insert(lines,1,startReview and (startReview.startScope.."\nCurrent gathering rank "..startReview.eligibility.rank.."; required "..startReview.eligibility.required..". Start review valid for 60 seconds.") or startReason)
      end
      w:Display(lines and table.concat(lines,"\n\n") or reason)
    end)
    w.save:SetScript("OnClick",function()
      local id,reason=ns.ApplyEpuRouteImport(w.token,w.input:GetText())
      w.token,w.startToken=nil,nil; w.save:SetEnabled(false); w.start:SetEnabled(false)
      w:Display((id and ("Private route ID: "..id.."\n\n") or "")..reason)
    end)
    w.start:SetScript("OnClick",function()
      local ok,reason=ns.StartPrivateReviewedRoute(w.startToken,w.input:GetText())
      w.startToken,w.token=nil,nil; w.start:SetEnabled(false); w.save:SetEnabled(false)
      w:Display(ok and "Private imported route started explicitly. Use the existing Skip, Avoid, Rejoin, Clear avoids and Stop controls. Capture age and map/data revisions remain unknown; live nodes and accessible paths are not verified." or reason)
    end)
    w.saved:SetScript("OnClick",function()
      local ids,reason=ns.PrivateEpuRouteIDs()
      if not ids or #ids==0 then w:Display(reason or "No private imported routes saved."); return end
      w.savedIndex=(w.savedIndex or 0)%#ids+1
      local text,failure=ns.PrivateEpuRouteText(ids[w.savedIndex])
      w.input:SetText(text or "")
      w:Display(failure and not text and failure or ("Saved private route "..ids[w.savedIndex]..". Copy manually to re-export, or Review pasted text in its matching zone. Capture age remains unknown. Nothing started."))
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
