local ADDON,ns=...
local window
local function Copy(value,depth)
  if type(value)~="table" then return value end
  if depth>6 then return nil end
  local out={} for key,item in pairs(value) do out[key]=Copy(item,depth+1) end return out
end
local function Label(parent,text,x,y)
  local label=parent:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
  label:SetPoint("TOPLEFT",x,y);label:SetText(text);return label
end

-- A private, session-only calculator. Never changes batch, spending or source data.
function ns.OpenMarketProfitScenario(row,crafts,plan)
  if type(row)~="table" or not row.recipe then return false end
  if not window then
    local w=ns.InterfaceWindow("EPUGuildProfitScenario",UIParent,"Profit scenario",650,610);window=w
    w.heading=Label(w,"",20,-43);w.heading:SetWidth(610);w.heading:SetWordWrap(true)
    local fields={
      {"feePct","AH fee % (your assumption)",""},
      {"depositCopper","Batch deposit (copper)",""},
      {"failedListings","Failed whole-batch listings","0"},
      {"salePriceCopper","Sale price per item (copper)",""},
      {"vendorDiscountPct","Extra vendor-reference discount %","0"},
    }
    w.inputs={}
    for i,spec in ipairs(fields) do
      local y=-88-(i-1)*32
      Label(w,spec[2],20,y)
      local box=ns.InterfaceInput(w,100,"",false);box:SetPoint("TOPLEFT",365,y+5)
      box:SetSize(135,24);box:SetMaxLetters(16);box:SetAutoFocus(false)
      box:SetText(spec[3]);w.inputs[spec[1]]=box
      box:SetScript("OnEnterPressed",function(self) self:ClearFocus();w.calculate:Click() end)
    end
    w.calculate=ns.InterfaceButton(w,"Calculate scenario",150,25)
    w.calculate:SetPoint("TOPLEFT",20,-255)
    local scroll=CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    scroll:SetPoint("TOPLEFT",20,-293);scroll:SetPoint("BOTTOMRIGHT",-38,24)
    local body=CreateFrame("Frame",nil,scroll);body:SetWidth(585);scroll:SetScrollChild(body)
    w.result=Label(body,"",0,0);w.result:SetWidth(575);w.result:SetWordWrap(true);w.result:SetJustifyH("LEFT")
    w.scroll,w.body=scroll,body
    w.calculate:SetScript("OnClick",function()
      local assumptions={}
      for key,box in pairs(w.inputs) do
        local text=box:GetText():match("^%s*(.-)%s*$")
        if text~="" and tonumber(text)==nil then
          w.result:SetText("Use numbers only. Copper amounts and failed-listing counts must be whole numbers.")
          w.body:SetHeight(100);return
        end
        assumptions[key]=text~="" and tonumber(text) or nil
      end
      local result=ns.MarketProfitScenario(w.row,w.crafts,w.plan,assumptions)
      w.result:SetText(table.concat(ns.MarketProfitScenarioLines(result),"\n\n"))
      w.result:SetHeight(0)
      local height=math.max(100,w.result:GetStringHeight() or 100)
      w.result:SetHeight(height);w.body:SetHeight(height+12);w.scroll:SetVerticalScroll(0)
    end)
  end
  local w=window
  w.row={name=row.name,item=row.item,quantity=row.quantity,cost=row.cost,price=row.price,
    ingredientEvidence=Copy(row.ingredientEvidence,0)}
  w.plan={buyCost=plan and plan.buyCost,direct=Copy(plan and plan.direct,0)};w.crafts=crafts
  w.heading:SetText((row.name or "Selected craft").." · "..tostring(crafts).." crafts\nSnapshot quotes only. Enter your assumptions; this is not a sales forecast.")
  w.inputs.feePct:SetText("");w.inputs.depositCopper:SetText("")
  w.inputs.failedListings:SetText("0");w.inputs.vendorDiscountPct:SetText("0")
  w.inputs.salePriceCopper:SetText(row.price and tostring(row.price) or "")
  w.result:SetText("Enter the fee and whole-batch deposit you want to model, then Calculate. Unknown values stay unavailable. No buying or crafting occurs here.")
  w.result:SetHeight(0);w.body:SetHeight(math.max(100,w.result:GetStringHeight() or 100)+12)
  w.scroll:SetVerticalScroll(0);w:Show();return true
end
