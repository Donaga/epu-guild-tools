-- EPU Guild Tools: help outside the main window.
--   * item tooltips show what the guild bank needs / holds, and which guildmates need it (needed mats)
--   * a gold marker on items in your bags that the bank needs
--   * a "Donate" panel at the mailbox: pick items and amounts, then Fill mail
--   * pop-up notices when your request changes (and new requests for officers)
--   * a welcome card the first time the window opens
local ADDON, ns = ...
-- Newer clients keep these under C_Item; the old global names only exist when
-- the game's "deprecated API" fallback is on, which varies from PC to PC.
local GetItemInfo = (C_Item and C_Item.GetItemInfo) or GetItemInfo
local GetItemInfoInstant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant

local GOLD = { 0.95, 0.76, 0.31 }
local MUTED = ns.InterfaceColors.muted

local function Setting(key, default)
  if not ns.db then return default end
  local v = ns.db.settings[key]
  if v == nil then return default end
  return v
end

local function MyChars()
  local set = {}
  for _, c in ipairs(ns.MyChars()) do set[c] = true end
  if ns.me then set[ns.me] = true end
  return set
end

---------------------------------------------------------------------------
-- 1. Tooltips
---------------------------------------------------------------------------
local CraftLines
local RECIPE_CLASS = (Enum and Enum.ItemClass and Enum.ItemClass.Recipe) or 9

local function NameList(list, max)
  local names = {}
  for i = 1, math.min(max, #list) do
    local c = list[i]
    local n = c.who:match("^(%S+)") or c.who
    if ns.IsDesignated(c.who, c.prof) then n = "|TInterface\\TargetingFrame\\UI-RaidTargetingIcon_1:0|t" .. n end
    if ns.roster[c.who] and ns.roster[c.who].online then n = "|cff4ade80" .. n .. "|r" end
    names[#names + 1] = n
  end
  if #list > max then names[#names + 1] = "+" .. (#list - max) .. " more" end
  return table.concat(names, ", ")
end

-- Who in the guild crafts this item; for recipes/patterns, whether anyone knows it.
CraftLines = function(tt, id)
  local crafters = ns.CraftersOf("item:" .. id)
  local added = false
  if #crafters > 0 then
    tt:AddLine("Guild crafters: " .. NameList(crafters, 3), 0.85, 0.86, 0.88)
    added = true
  end
  local name, _, _, _, _, _, subType, _, _, _, _, classID = GetItemInfo(id)
  if classID == RECIPE_CLASS and name then
    local made = name:match("^[^:]+:%s*(.+)$") or name    -- "Pattern: Woolen Bag" -> "Woolen Bag"
    local e = ns.RecipeByName(made)
    if e then
      tt:AddLine("Known in the guild by " .. NameList(ns.CraftersOf(e.key), 3), MUTED[1], MUTED[2], MUTED[3])
      added = true
    elseif #ns.RecipeIndex() > 0 then
      tt:AddLine("Nobody in the guild knows this recipe yet", GOLD[1], GOLD[2], GOLD[3])
      local g, who = ns.G(), {}
      for n, c in pairs((g and g.crafters) or {}) do
        local skill = c.profs and subType and c.profs[subType]
        if skill then who[#who + 1] = { n = n, s = skill } end
      end
      table.sort(who, function(a, b) return a.s > b.s end)
      local parts = {}
      for i = 1, math.min(3, #who) do parts[#parts + 1] = (who[i].n:match("^(%S+)") or who[i].n) .. " " .. who[i].s end
      if #parts > 0 then tt:AddLine(subType .. " in the guild: " .. table.concat(parts, ", "), MUTED[1], MUTED[2], MUTED[3]) end
      added = true
    end
  end
  return added
end
local function TooltipLines(tt, id)
  if not id or not Setting("tooltips", true) then return end
  local g = ns.G()
  if not g then return end
  local added = false
  local v = g.needs.list[id]
  local have = ns.BankCount(id)
  if v then
    local target, kind = ns.NeedEntry(v)
    local rem = math.max(0, target - have)
    if rem > 0 then
      tt:AddLine("Guild bank needs " .. rem .. " more (" .. have .. "/" .. target .. ")", GOLD[1], GOLD[2], GOLD[3])
    else
      tt:AddLine("Guild bank: stocked (" .. have .. "/" .. target .. ")", MUTED[1], MUTED[2], MUTED[3])
    end
    added = true
  elseif have > 0 then
    tt:AddLine("In guild bank: " .. have, MUTED[1], MUTED[2], MUTED[3])
    added = true
  end
  local mine = MyChars()
  for _, r in pairs(g.requests) do
    if r.item == id and mine[r.who] and ns.IsActiveRequest(r) then
      local st = (r.status == "open") and "pending" or r.status
      if r.crafter then
        st = (r.status == "approved") and "accepted" or st
        tt:AddLine("Your craft request to " .. r.crafter .. ": " .. st .. " (x" .. r.qty .. ")", GOLD[1], GOLD[2], GOLD[3])
      else
        tt:AddLine("Your guild bank request: " .. st .. " (x" .. r.qty .. ")", GOLD[1], GOLD[2], GOLD[3])
      end
      added = true
    end
  end
  if ns.NeededMatsTooltip and ns.NeededMatsTooltip(tt, id) then added = true end
  if CraftLines(tt, id) then added = true end
  if added then tt:Show() end
end
ns.TooltipLines = TooltipLines

if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
  TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Item, function(tt, data)
    if tt ~= GameTooltip and tt ~= ItemRefTooltip then return end
    local id = data and data.id
    if not id and tt.GetItem then id = ns.ItemID(select(2, tt:GetItem())) end
    pcall(TooltipLines, tt, id)
  end)
else
  for _, tt in ipairs({ GameTooltip, ItemRefTooltip }) do
    if tt and tt.HookScript then
      tt:HookScript("OnTooltipSetItem", function(self)
        local _, link = self:GetItem()
        pcall(TooltipLines, self, ns.ItemID(link))
      end)
    end
  end
end

---------------------------------------------------------------------------
-- 2. Bag markers (Blizzard bags and Baganator)
---------------------------------------------------------------------------
local function Needed(id)
  if not id or not Setting("bagMarkers", true) then return false end
  local g = ns.G()
  local v = g and g.needs.list[id]
  if not v then return false end
  local target = ns.NeedEntry(v)
  return ns.BankCount(id) < target
end
ns.ItemIsNeeded = Needed

local function Marker(parent)
  local t = parent:CreateTexture(nil, "OVERLAY", nil, 7)
  t:SetSize(12, 12)
  t:SetTexture("Interface\\Icons\\INV_Misc_Coin_01")
  t:SetTexCoord(0.1, 0.9, 0.1, 0.9)
  return t
end

-- Blizzard container frames
local function MarkButton(button, id)
  if not button then return end
  if Needed(id) then
    if not button.epuMarker then
      button.epuMarker = Marker(button)
      button.epuMarker:SetPoint("TOPLEFT", 2, -2)
    end
    button.epuMarker:Show()
  elseif button.epuMarker then
    button.epuMarker:Hide()
  end
end

local function ItemIDAt(bag, slot)
  if C_Container and C_Container.GetContainerItemID then return C_Container.GetContainerItemID(bag, slot) end
  if GetContainerItemID then return GetContainerItemID(bag, slot) end
end

local function UpdateContainerFrame(frame)
  if not frame or not frame.IsShown or not frame:IsShown() then return end
  if frame.EnumerateValidItems then
    for _, button in frame:EnumerateValidItems() do
      local bag = button.GetBagID and button:GetBagID()
      local slot = button.GetID and button:GetID()
      if bag and slot then MarkButton(button, ItemIDAt(bag, slot)) end
    end
  else
    local bag = frame.GetID and frame:GetID()
    local name = frame.GetName and frame:GetName()
    for i = 1, (frame.size or 0) do
      local button = name and _G[name .. "Item" .. i]
      if button and bag then MarkButton(button, ItemIDAt(bag, button:GetID())) end
    end
  end
end

function ns.RefreshBagMarkers()
  for i = 1, (NUM_CONTAINER_FRAMES or 13) do pcall(UpdateContainerFrame, _G["ContainerFrame" .. i]) end
  pcall(UpdateContainerFrame, _G.ContainerFrameCombinedBags)
  if ns.OptionalAddonAvailable("baganator.refresh") then
    local ok, reason = pcall(function()
      return Baganator.Constants and Baganator.Constants.RefreshReason and Baganator.Constants.RefreshReason.ItemWidgets
    end)
    ns.CallOptionalAddon("baganator.refresh", {ok and reason or nil})
  end
end

ns.On("PLAYER_LOGIN", function()
  -- Blizzard bags: re-mark whenever a bag frame redraws
  for i = 1, (NUM_CONTAINER_FRAMES or 13) do
    local f = _G["ContainerFrame" .. i]
    if f and f.UpdateItems then hooksecurefunc(f, "UpdateItems", function(self) pcall(UpdateContainerFrame, self) end) end
  end
  local combined = _G.ContainerFrameCombinedBags
  if combined and combined.UpdateItems then hooksecurefunc(combined, "UpdateItems", function(self) pcall(UpdateContainerFrame, self) end) end
  if ContainerFrame_Update then hooksecurefunc("ContainerFrame_Update", function(self) pcall(UpdateContainerFrame, self) end) end

  -- Baganator: a corner widget users can move in Baganator's settings
  if ns.OptionalAddonAvailable("baganator.widget") then
    local function GuardWidget(callback)
      return function(...)
        if not ns.OptionalAddonAvailable("baganator.widget") then return nil end
        local ok, value = pcall(callback, ...)
        if ok then return value end
        ns.OptionalAddonDeferredFailure("baganator.widget")
        return nil
      end
    end
    ns.CallOptionalAddon("baganator.widget", "EPU: guild bank needs this", "epu_guild_needs",
      GuardWidget(function(corner, details)
        local id = details and (details.itemID or ns.ItemID(details.itemLink))
        if id == nil then return nil end
        return Needed(id)
      end),
      GuardWidget(function(itemButton) return Marker(itemButton) end),
      { corner = "top_left", priority = 1 })
  end
end)
ns.On("BAG_UPDATE_DELAYED", function() ns.Debounce("bagmarkers", 0.2, ns.RefreshBagMarkers) end)

---------------------------------------------------------------------------
-- 4. Notices (toasts)
---------------------------------------------------------------------------
local toast = CreateFrame("Frame", "EPUGuildToast", UIParent)
toast:SetSize(330, 54)
toast:SetPoint("TOP", 0, -140)
toast:SetFrameStrata("DIALOG")
toast:Hide()
do
  local bg = toast:CreateTexture(nil, "BACKGROUND")
  bg:SetAllPoints()
  bg:SetColorTexture(0.056, 0.066, 0.086, 1)
  local edge = toast:CreateTexture(nil, "BORDER")
  edge:SetPoint("TOPLEFT"); edge:SetPoint("BOTTOMLEFT"); edge:SetWidth(3)
  edge:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 1)
  toast.icon = toast:CreateTexture(nil, "ARTWORK")
  toast.icon:SetSize(34, 34)
  toast.icon:SetPoint("LEFT", 12, 0)
  toast.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
  toast.title = ns.InterfaceFont(toast,14)
  toast.title:SetTextColor(1, 1, 1)
  toast.title:SetPoint("TOPLEFT", 54, -10)
  toast.title:SetWidth(260)
  toast.title:SetJustifyH("LEFT")
  toast.text = ns.InterfaceFont(toast,12,MUTED)
  toast.text:SetTextColor(MUTED[1], MUTED[2], MUTED[3])
  toast.text:SetPoint("TOPLEFT", 54, -28)
  toast.text:SetWidth(260)
  toast.text:SetJustifyH("LEFT")
  toast:EnableMouse(true)
  toast:SetScript("OnMouseUp", function()
    toast:Hide()
    if ns.OpenPersonalNotice and ns.OpenPersonalNotice(toast.context) then return end
    ns.UI:Show()
    ns.UI:SetView("requests")
  end)
end

local toastQueue, toastBusy = {}, false
local function NextToast()
  local t = table.remove(toastQueue, 1)
  while t and ns.DeferQueuedNotice and ns.DeferQueuedNotice(t) do t=table.remove(toastQueue,1) end
  if not t then toastBusy = false; toast:Hide() return end
  toastBusy = true
  toast.icon:SetTexture(t.icon or ns.LOGO)
  if t.icon then toast.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92) else toast.icon:SetTexCoord(0, 1, 0, 1) end   -- the crest is round; don't crop it
  toast.context=t.context
  toast.title:SetText(t.title)
  toast.text:SetText(t.text or "")
  toast:SetAlpha(1)
  toast:Show()
  if t.sound ~= false and (not ns.PersonalSoundsEnabled or ns.PersonalSoundsEnabled()) then pcall(PlaySound, (SOUNDKIT and SOUNDKIT.TELL_MESSAGE) or 3081) end
  C_Timer.After(6, NextToast)
end

function ns.Notify(title, text, icon, context)
  if not Setting("notices", true) then return end
  context=context or ns.noticeContext
  if ns.RoutePersonalNotice and not ns.RoutePersonalNotice(title,text,icon,context) then return end
  if context then
    for _,queued in ipairs(toastQueue) do
      local c=queued.context
      if c and c.category==context.category and c.kind==context.kind and c.key==context.key then
        queued.title,queued.text,queued.icon,queued.context=title,text,icon,context
        return
      end
    end
  end
  if #toastQueue>=30 then
    if ns.DeferOverflowNotice then ns.DeferOverflowNotice(title,text,icon,context) end
    return
  end
  ns.Print(title .. (text and text ~= "" and (" - " .. text) or ""))
  table.insert(toastQueue, { title = title, text = text, icon = icon, context=context })
  if not toastBusy then NextToast() end
end

-- Called by Merge when a request changes because of someone else.
function ns.OnRequestChanged(rid, r, oldStatus)
  if not r or not ns.me then return end
  local mine = MyChars()
  local name = ns.RequestName(r, true)
  local icon = r.item and ns.ItemIcon(r.item) or "Interface\\Icons\\Trade_Engraving"
  if r.crafter then
    local short = r.crafter:match("^(%S+)") or r.crafter
    if mine[r.who] and oldStatus and oldStatus ~= r.status then
      if r.status == "approved" then
        ns.Notify("Craft accepted", short .. " will make " .. name .. " x" .. r.qty .. "."
          .. (r.mats == "me" and " Mail them the materials." or ""), icon)
      elseif r.status == "filled" then
        ns.Notify("Craft done", short .. " made " .. name .. " x" .. r.qty .. ".", icon)
      elseif r.status == "rejected" then
        ns.Notify("Craft declined", short .. " can't make " .. name .. ((r.reason and r.reason ~= "") and (": " .. r.reason) or ""), icon)
      end
    elseif not oldStatus and mine[r.crafter] and not mine[r.who] and (r.status == "pending" or r.status == "open") then
      ns.Notify("Craft request", ns.WhoLabel(r.who) .. " asks you to make " .. name .. " x" .. r.qty .. ".", icon)
    elseif ns.IsBankTrusted(ns.me) and r.mats == "bank" and r.status == "approved" and oldStatus ~= "approved"
      and Setting("officerNotices", true) and not mine[r.crafter] then
      ns.Notify("Bank materials needed", short .. " accepted " .. name .. " x" .. r.qty .. " for " .. r.who .. ". The bank sends the materials.", icon)
    end
    return
  end
  if mine[r.who] and not oldStatus and r.made and not mine[r.made] then
    ns.Notify("Request added for you", ns.WhoLabel(r.made) .. " requested " .. name .. " x" .. r.qty .. " for you. It'll be mailed to " .. (r.to or r.who) .. ".", icon)
    return
  end
  if mine[r.who] and oldStatus and oldStatus ~= r.status then
    if r.status == "approved" then
      ns.Notify("Request approved", name .. " x" .. r.qty .. ". It'll be mailed to " .. (r.to or r.who) .. ".", icon)
    elseif r.status == "filled" then
      ns.Notify("Request filled", name .. " x" .. r.qty .. " is on its way to " .. (r.to or r.who) .. "'s mailbox.", icon)
    elseif r.status == "rejected" then
      ns.Notify("Request declined", name .. ((r.reason and r.reason ~= "") and (": " .. r.reason) or ""), icon)
    end
  elseif not oldStatus and not mine[r.who] and ns.IsBankTrusted(ns.me) and ns.IsActiveRequest(r)
    and Setting("officerNotices", true) then
    ns.Notify("New guild bank request", ns.WhoLabel(r.who) .. " wants " .. name .. " x" .. r.qty .. ".", icon)
  end
end

---------------------------------------------------------------------------
-- 3. Donate at the mailbox: choose items and amounts, then Fill mail
---------------------------------------------------------------------------
local don = CreateFrame("Frame", "EPUGuildDonate", UIParent)
don:SetSize(300, 440)
don:SetFrameStrata("HIGH")
don:Hide()
don:EnableMouse(true)
ns.DonatePanel = don
don.rows, don.pick = {}, {}

local function DText(parent, size, c)
  return ns.InterfaceFont(parent,size,c)
end

local function DBtn(parent, label, w, style)
  return ns.InterfaceButton(parent,label,w,20,style)
end

do
  local bg = don:CreateTexture(nil, "BACKGROUND")
  bg:SetAllPoints()
  bg:SetColorTexture(0.056, 0.066, 0.086, 1)
  local top = don:CreateTexture(nil, "BORDER")
  top:SetPoint("TOPLEFT"); top:SetPoint("TOPRIGHT"); top:SetHeight(2)
  top:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 1)
  don.crest = don:CreateTexture(nil, "ARTWORK")
  don.crest:SetTexture(ns.LOGO_SMALL)
  don.crest:SetSize(20, 20)
  don.crest:SetPoint("TOPLEFT", 10, -7)
  don.title = DText(don, 13, { 1, 1, 1 })
  don.title:SetPoint("TOPLEFT", 36, -10)
  don.title:SetText("Donate to the guild bank")
  don.sub = DText(don, 11, MUTED)
  don.sub:SetPoint("TOPLEFT", 12, -28)
  don.sub:SetWidth(276)
  local close = DBtn(don, "x", 20)
  close:SetPoint("TOPRIGHT", -8, -8)
  close:SetScript("OnClick", function() don:Hide(); don.dismissed = true end)
  don.toBtn = DBtn(don, "", 276)
  don.toBtn:SetPoint("TOPLEFT", 12, -48)
  don.toBtn:SetScript("OnClick", function()
    if don.mode == "vault" then return end
    local alts = ns.BankAlts()
    if #alts == 0 then return end
    don.toIndex = (don.toIndex or 1) % #alts + 1
    don:Update()
  end)
  don.list = CreateFrame("Frame", nil, don)
  don.list:SetPoint("TOPLEFT", 8, -74)
  don.list:SetPoint("BOTTOMRIGHT", -8, 96)
  don.list:EnableMouseWheel(true)
  don.list:SetScript("OnMouseWheel", function(_, delta) don:Scroll(-delta) end)
  don.thumbTrack = don:CreateTexture(nil, "BORDER")
  don.thumbTrack:SetPoint("TOPRIGHT", don.list, "TOPRIGHT", 2, 0)
  don.thumbTrack:SetPoint("BOTTOMRIGHT", don.list, "BOTTOMRIGHT", 2, 0)
  don.thumbTrack:SetWidth(3)
  don.thumbTrack:SetColorTexture(0.16, 0.18, 0.21, 1)
  don.thumb = don:CreateTexture(nil, "ARTWORK")
  don.thumb:SetWidth(3)
  don.thumb:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 0.8)
  don.empty = DText(don.list, 11, MUTED)
  don.empty:SetPoint("TOP", 0, -20)
  don.empty:SetWidth(260)
  don.empty:SetJustifyH("CENTER")
  don.allBtn = DBtn(don, "Show everything", 160)
  don.allBtn:SetPoint("BOTTOMLEFT", 12, 40)
  don.allBtn:SetScript("OnClick", function() don.showAll = not don.showAll; don.offset = 0; don:Update() end)
  -- gold: click to add, right-click to take back
  don.money = 0
  don.moneyLabel = DText(don, 11, MUTED)
  don.moneyLabel:SetPoint("BOTTOMLEFT", 12, 72)
  don.moneyLabel:SetText("Gold:")
  don.coinBtns = {}
  local x = 46
  for _, c in ipairs({ { "5s", 500 }, { "10s", 1000 }, { "20s", 2000 }, { "1g", 10000 } }) do
    local b = DBtn(don, "+" .. c[1], 38)
    b:SetPoint("BOTTOMLEFT", x, 66)
    b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    b:SetScript("OnClick", function(_, button)
      local step = (button == "RightButton") and -c[2] or c[2]
      local cap = math.max(0, (GetMoney() or 0) - (don.mode == "vault" and 0 or 3000))   -- leave room for postage
      don.money = math.max(0, math.min(cap, don.money + step))
      if step > 0 and don.money == cap then ns.Print("That's all the gold you can spare after postage.") end
      don:Update()
    end)
    b:HookScript("OnEnter", function(self)
      GameTooltip:SetOwner(self, "ANCHOR_TOP")
      GameTooltip:AddLine("Add " .. c[1] .. " to the donation", 1, 1, 1)
      GameTooltip:AddLine("Right-click to take it back off.", 0.8, 0.8, 0.8)
      GameTooltip:Show()
    end)
    b:HookScript("OnLeave", GameTooltip_Hide)
    don.coinBtns[#don.coinBtns + 1] = b
    x = x + 42
  end
  don.moneyText = DText(don, 12, GOLD)
  don.moneyText:SetPoint("BOTTOMRIGHT", -12, 72)
  don.total = DText(don, 11, MUTED)
  don.total:SetPoint("BOTTOMRIGHT", -12, 44)
  don.fill = DBtn(don, "Fill mail", 276,"accent")
  don.fill:SetPoint("BOTTOMLEFT", 12, 12)
  don.fill:SetScript("OnClick", function() if don.mode == "vault" then ns.DepositDonation() else ns.FillDonation() end end)
end

-- Items in your bags you could actually give: { [id] = count }.
-- Soulbound items, the Hearthstone and quest items are left out.
local HEARTHSTONE = 6948
local function Carried()
  local counts = {}
  for _, bag in ipairs(ns.BagList()) do
    local n = (C_Container and C_Container.GetContainerNumSlots or GetContainerNumSlots)(bag) or 0
    for slot = 1, n do
      local id, count, bound
      if C_Container and C_Container.GetContainerItemInfo then
        local info = C_Container.GetContainerItemInfo(bag, slot)
        if info then id, count, bound = info.itemID, info.stackCount, info.isBound end
      else
        local _, c, _, _, _, _, link, _, _, _, b = GetContainerItemInfo(bag, slot)
        if link then id, count, bound = ns.ItemID(link), c, b end
      end
      if id and not bound and id ~= HEARTHSTONE then counts[id] = (counts[id] or 0) + (count or 1) end
    end
  end
  return counts
end

-- What kind of thing is it, and is it worth offering to the bank?
-- Default view: what the bank needs, crafting materials and recipes, and
-- green-or-better Bind on Equip gear.
local GEAR = "Gear (Bind on Equip)"
-- item classes the bank stocks: consumables (potions, elixirs, scrolls, bandages,
-- food), bags, gems, reagents, ammo, trade goods, recipes, quivers
local USEFUL = { [0] = true, [1] = true, [3] = true, [5] = true, [6] = true, [7] = true, [9] = true, [11] = true }
local function Kind(id)
  local _, _, quality, _, _, _, _, _, _, _, _, classID, subclassID, bindType = GetItemInfo(id)
  if not classID and GetItemInfoInstant then
    local _, _, _, _, _, c, sc = GetItemInfoInstant(id)
    classID, subclassID = c, sc
  end
  if classID == 12 then return nil end                                   -- quest items
  local cat = (classID == 3 and "Gems") or (classID == 6 and "Ammo") or ns.CategoryOf(classID, subclassID)
  if classID == 2 or classID == 4 then
    local useful = (tonumber(quality) or 0) >= 2 and bindType == 2
    return useful and GEAR or "Other gear", useful
  end
  if (tonumber(quality) or 1) == 0 then return "Junk", false end        -- grey items: only under Show everything
  return cat, USEFUL[classID] == true
end
ns.DonateKind = Kind

local ORDER = { ["Bank needs"] = 0 }
for i, c in ipairs(ns.CATEGORIES) do ORDER[c] = i end
ORDER[GEAR] = ORDER["Weapons & Armor"] or 50
ORDER["Other gear"] = 98
ORDER["Junk"] = 99
ORDER["Gems"] = (ORDER["Reagents"] or 11) + 0.5
ORDER["Ammo"] = (ORDER["Bags"] or 12) + 0.5

local ROW_H, HEAD_H = 32, 20

local function DonateRow(i)
  local r = don.rows[i]
  if r then return r end
  r = CreateFrame("Frame", nil, don.list)
  r:SetSize(270, ROW_H - 2)
  r:EnableMouseWheel(true)
  r.head = DText(r, 11, GOLD)
  r.head:SetPoint("BOTTOMLEFT", 4, 3)
  r.headLine = r:CreateTexture(nil, "BORDER")
  r.headLine:SetPoint("BOTTOMLEFT", 4, 0); r.headLine:SetPoint("BOTTOMRIGHT", -4, 0); r.headLine:SetHeight(1)
  r.headLine:SetColorTexture(0.25, 0.27, 0.31, 1)
  r.icon = r:CreateTexture(nil, "ARTWORK")
  r.icon:SetSize(24, 24)
  r.icon:SetPoint("LEFT", 4, 0)
  r.icon:SetTexCoord(0.08, 0.92, 0.08, 0.92)
  r.name = DText(r, 11, { 1, 1, 1 })
  r.name:SetPoint("TOPLEFT", 34, -2)
  r.name:SetWidth(110)
  r.info = DText(r, 10, MUTED)
  r.info:SetPoint("TOPLEFT", 34, -16)
  r.info:SetWidth(110)
  r.minus = DBtn(r, "-", 20)
  r.minus:SetPoint("LEFT", 146, 0)
  r.qty = DText(r, 12, GOLD)
  r.qty:SetPoint("LEFT", r.minus, "RIGHT", 2, 0)
  r.qty:SetWidth(26)
  r.qty:SetJustifyH("CENTER")
  r.plus = DBtn(r, "+", 20)
  r.plus:SetPoint("LEFT", r.qty, "RIGHT", 2, 0)
  r.max = DBtn(r, "Max", 40)
  r.max:SetPoint("LEFT", r.plus, "RIGHT", 4, 0)
  r.max.text:SetPoint("LEFT", 2, 0); r.max.text:SetPoint("RIGHT", -2, 0)
  -- Small targets: let a near miss above or below still count as a click.
  for _, b in ipairs({ r.minus, r.plus, r.max }) do b:SetHitRectInsets(-1, -1, -5, -5) end
  local function Change(delta, absolute)
    local id = r.id
    if not id then return end
    local cur = don.pick[id] or 0
    local new = absolute or (cur + delta)
    don.pick[id] = math.max(0, math.min(r.carry or 0, new))
    don:Update()
  end
  -- shift-click +/- moves 10 at a time
  r.minus:SetScript("OnClick", function() Change(IsShiftKeyDown() and -10 or -1) end)
  r.plus:SetScript("OnClick", function() Change(IsShiftKeyDown() and 10 or 1) end)
  -- The label says what the click does: "Need" fills what the bank still
  -- needs, then the button turns into "Max" for everything you carry.
  r.max:SetScript("OnClick", function()
    Change(0, r.NeedFirst and r:NeedFirst() and r.suggest or r.carry)
  end)
  function r:NeedFirst()
    local s = self.suggest or 0
    return s > 0 and s < (self.carry or 0) and (don.pick[self.id] or 0) < s
  end
  -- the wheel scrolls the list; hold Ctrl to change the amount instead
  r:SetScript("OnMouseWheel", function(_, delta)
    if IsControlKeyDown and IsControlKeyDown() and r.id then Change(delta) else don:Scroll(-delta) end
  end)
  r:SetScript("OnEnter", function(self)
    if not self.id then return end
    GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
    GameTooltip:SetHyperlink("item:" .. self.id)
    GameTooltip:AddLine("Use - / + (shift for 10). Need picks what the bank still needs; Max picks everything you carry. Ctrl + mouse wheel also changes the amount.", 1, 1, 1, true)
    GameTooltip:Show()
  end)
  r:SetScript("OnLeave", GameTooltip_Hide)
  don.rows[i] = r
  return r
end

function don:Scroll(step)
  self.offset = math.max(0, math.min((self.offset or 0) + (step or 0) * 2, math.max(0, (self.entryCount or 0) - 1)))
  self:Update()
end

-- the item row showing this item, if it's on screen
function don:RowFor(id)
  for _, r in ipairs(self.rows) do if r:IsShown() and r.id == id then return r end end
end

function don:Update()
  if self.mode == "vault" then
    local tab = (GetCurrentGuildBankTab and GetCurrentGuildBankTab()) or 1
    local name = GetGuildBankTabInfo and GetGuildBankTabInfo(tab)
    self.to = ns.GB_KEY or "Guild Bank"
    self.toBtn.text:SetText("Deposit into: " .. tostring(name or ("tab " .. tab)) .. "  (pick the tab in the guild bank)")
  else
    local alts = ns.BankAlts()
    if #alts == 0 then self:Hide() return end
    self.toIndex = math.min(self.toIndex or 1, #alts)
    self.to = alts[self.toIndex]
    self.toBtn.text:SetText("Send to: " .. self.to .. ((#alts > 1) and "  (click to change)" or ""))
  end
  self.sub:SetText(self.showAll and "Everything you could give (soulbound items are left out)."
    or "What the bank needs, crafting materials, recipes, consumables, bags and green+ Bind on Equip gear.")
  local g = ns.G()
  local carry = Carried()
  local groups, hidden = {}, 0
  for id, n in pairs(carry) do
    local v = g and g.needs.list[id]
    local target = v and ns.NeedEntry(v) or 0
    local still = math.max(0, target - ns.BankCount(id))
    local cat, useful = Kind(id)
    if cat then
      if still > 0 then cat = "Bank needs" end
      if still > 0 or useful or self.showAll or (self.pick[id] or 0) > 0 then
        groups[cat] = groups[cat] or {}
        table.insert(groups[cat], { id = id, carry = n, still = still, name = ns.ItemName(id, true), q = select(3, GetItemInfo(id)) })
      else
        hidden = hidden + 1
      end
    end
  end
  local cats = {}
  for c in pairs(groups) do cats[#cats + 1] = c end
  table.sort(cats, function(a, b) return (ORDER[a] or 99) < (ORDER[b] or 99) end)
  local entries = {}
  for _, c in ipairs(cats) do
    table.sort(groups[c], function(a, b) return a.name < b.name end)
    entries[#entries + 1] = { head = c .. "  (" .. #groups[c] .. ")" }
    for _, e in ipairs(groups[c]) do entries[#entries + 1] = e end
  end
  self.entryCount, self.entries = #entries, entries
  self.offset = math.max(0, math.min(self.offset or 0, #entries - 1))

  -- lay out from the scroll offset until the list is full
  local listH = self.list:GetHeight() or 280
  local y, slot = 0, 0
  for i = self.offset + 1, #entries do
    local e = entries[i]
    local h = e.head and HEAD_H or ROW_H
    if y + h > listH then break end
    slot = slot + 1
    local r = DonateRow(slot)
    r:ClearAllPoints()
    r:SetPoint("TOPLEFT", 0, -y)
    r:SetHeight(h - 2)
    local isHead = e.head ~= nil
    r.head:SetShown(isHead); r.headLine:SetShown(isHead)
    for _, w in ipairs({ r.icon, r.name, r.info, r.minus, r.qty, r.plus, r.max }) do w:SetShown(not isHead) end
    if isHead then
      r.id = nil
      r.head:SetText(e.head)
    else
      r.id, r.carry, r.suggest = e.id, e.carry, math.min(e.carry, e.still)
      r.icon:SetTexture(ns.ItemIcon(e.id))
      local c = e.q and ITEM_QUALITY_COLORS and ITEM_QUALITY_COLORS[e.q]
      r.name:SetText(e.name)
      if c and c.r then r.name:SetTextColor(c.r, c.g, c.b) else r.name:SetTextColor(1, 1, 1) end
      r.info:SetText((e.still > 0) and ("needs " .. e.still .. "  ·  you have " .. e.carry) or ("you have " .. e.carry))
      r.qty:SetText(tostring(self.pick[e.id] or 0))
      r.max:SetLabel(r:NeedFirst() and "Need" or "Max")
    end
    r:Show()
    y = y + h
  end
  for i = slot + 1, #self.rows do self.rows[i]:Hide(); self.rows[i].id = nil end
  self.shown = slot
  -- scroll bar
  local more = self.offset > 0 or (self.offset + slot) < #entries
  self.thumbTrack:SetShown(more); self.thumb:SetShown(more)
  if more then
    local frac = slot / math.max(1, #entries)
    local th = math.max(16, listH * frac)
    self.thumb:SetHeight(th)
    self.thumb:ClearAllPoints()
    self.thumb:SetPoint("TOP", self.thumbTrack, "TOP", 0, -(listH - th) * (self.offset / math.max(1, #entries - slot)))
  end

  local items, stacks = 0, 0
  for id, n in pairs(self.pick) do
    if n > 0 then
      items = items + n
      local _, _, _, _, _, _, _, stackSize = GetItemInfo(id)
      stacks = stacks + math.ceil(n / math.max(1, tonumber(stackSize) or 20))
    end
  end
  self.empty:SetText(self.showAll and "Nothing in your bags can be given (soulbound items are left out)."
    or "Nothing the bank collects in your bags right now. Use \"Show everything\" to give something else.")
  self.empty:SetShown(#entries == 0)
  self.allBtn.text:SetText(self.showAll and "Show only useful items" or ("Show everything" .. (hidden > 0 and (" (+" .. hidden .. ")") or "")))
  self.total:SetText(items > 0 and (items .. " item" .. (items == 1 and "" or "s")) or "")
  self.moneyText:SetText(self.money > 0 and ns.MoneyText(self.money) or "")
  self.fill.text:SetText((items > 0 or self.money > 0) and (self.mode == "vault" and "Deposit" or "Fill mail") or "Pick something to give")
  self.stacks = stacks
end

function ns.FillDonation()
  if not ns.MailboxOpen() then return ns.Print("Open a mailbox first.") end
  local picks = {}
  for id, n in pairs(don.pick) do if n > 0 then picks[#picks + 1] = { id, n } end end
  local money = don.money or 0
  if #picks == 0 and money <= 0 then return ns.Print("Pick something to give first (use + or Max, or the gold buttons).") end
  if not ns.MailIsEmpty() then return end
  if MailFrameTab2 and SendMailFrame and not SendMailFrame:IsShown() then MailFrameTab2:Click() end
  if SendMailNameEditBox then SendMailNameEditBox:SetText(don.to) end
  if SendMailSubjectEditBox then SendMailSubjectEditBox:SetText("Donation for the guild bank") end
  if ClearCursor then ClearCursor() end
  local slotIndex, maxSlots = 1, ATTACHMENTS_MAX_SEND or 12
  local left = {}
  for _, p in ipairs(picks) do
    local id, need = p[1], p[2]
    local got
    got, slotIndex = ns.AttachExactMailItem(id, need, slotIndex)
    need = need - got
    if need > 0 then left[#left + 1] = ns.ItemLink(id) .. " x" .. need end
  end
  -- gold, and a line in the letter saying what it's for
  if money > 0 then
    if SendMailSendMoneyButton and SendMailSendMoneyButton.Click then SendMailSendMoneyButton:Click() end
    if MoneyInputFrame_SetCopper and SendMailMoney then MoneyInputFrame_SetCopper(SendMailMoney, money) end
  end
  local lines = {}
  for _, p in ipairs(picks) do lines[#lines + 1] = (GetItemInfo(p[1]) or ("item " .. p[1])) .. " x" .. p[2] end
  if money > 0 then lines[#lines + 1] = ns.MoneyText(money, true) .. " in gold" end
  local body = "Donation for the guild bank: " .. table.concat(lines, ", ") .. "."
  local edit = SendMailBodyEditBox or (MailEditBox and MailEditBox.GetEditBox and MailEditBox:GetEditBox())
  if edit and edit.SetText then edit:SetText(body:sub(1, 500)) end
  if SendMailSubjectEditBox and #picks == 0 then SendMailSubjectEditBox:SetText("Gold for the guild bank") end
  wipe(don.pick)
  don.money = 0
  don:Update()
  if #picks == 0 then
    ns.Print("Mail ready for " .. don.to .. " with " .. ns.MoneyText(money) .. ". Check it, then click Send. Thank you!")
    return
  end
  if #left > 0 then
    ns.Print("A mail holds " .. maxSlots .. " stacks, so these didn't fit: " .. table.concat(left, ", ") .. ". Send this one, then pick them again.")
  else
    ns.Print("Mail ready for " .. don.to .. ". Check it, then click Send. Thank you!")
  end
end

-- Beside the guild bank, or beside EPU's category window when that's open
-- at the bank (it may stand in for the guild bank window), or the mailbox.
local function AnchorDonate()
  local anchor
  if don.mode == "vault" then
    anchor = (ns.GuildVaultDonateAnchor and ns.GuildVaultDonateAnchor()) or GuildBankFrame
  else
    anchor = MailFrame
  end
  don:ClearAllPoints()
  if anchor then don:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 4, 0) else don:SetPoint("RIGHT", UIParent, "RIGHT", -40, 0) end
end

local function ShowDonate(mode)
  mode = mode or "mail"
  if not Setting("donatePanel", true) or not ns.G() then return end
  if mode == "mail" then
    if not MailFrame or ns.IsBankAlt() or #ns.BankAlts() == 0 then return end
    for _, a in ipairs(ns.BankAlts()) do if a == ns.me then return end end
  end
  don.mode = mode
  AnchorDonate()
  wipe(don.pick)
  don.showAll, don.dismissed, don.offset, don.money = false, false, 0, 0
  don:Show()
  don:Update()
end
ns.ShowDonate = ShowDonate
function ns.HideDonate(mode) if not mode or don.mode == mode then don:Hide() end end
function ns.ReanchorDonate() if don:IsShown() and don.mode == "vault" then AnchorDonate() end end

---------------------------------------------------------------------------
-- Depositing at the guild bank vault: move each picked stack (or part of
-- one) into an empty slot of the tab you're looking at, a little apart so
-- the server keeps up. Officers' addons turn the bank log into donations.
---------------------------------------------------------------------------
local function EmptySlots(tab)
  local free = {}
  for slot = 1, (MAX_GUILDBANK_SLOTS_PER_TAB or 98) do
    local tex = GetGuildBankItemInfo(tab, slot)
    if not tex then free[#free + 1] = slot end
  end
  return free
end

function ns.DepositDonation()
  if don.mode ~= "vault" then return end
  local tab = (GetCurrentGuildBankTab and GetCurrentGuildBankTab()) or 1
  local free = EmptySlots(tab)
  local moves, left = {}, {}
  for id, want in pairs(don.pick) do
    for _, bag in ipairs(ns.BagList()) do
      local n = (C_Container and C_Container.GetContainerNumSlots or GetContainerNumSlots)(bag) or 0
      for slot = 1, n do
        if want <= 0 then break end
        local info = C_Container and C_Container.GetContainerItemInfo and C_Container.GetContainerItemInfo(bag, slot)
        if info and info.itemID == id and not info.isBound then
          local take = math.min(want, info.stackCount or 1)
          moves[#moves + 1] = { bag = bag, slot = slot, n = take, whole = take == (info.stackCount or 1) }
          want = want - take
        end
      end
    end
    if want > 0 then left[#left + 1] = ns.ItemLink(id) .. " x" .. want end
  end
  if #moves > #free then
    return ns.Print("This guild bank tab only has " .. #free .. " empty slot" .. (#free == 1 and "" or "s")
      .. " and that needs " .. #moves .. ". Pick another tab, or give less at once.")
  end
  local money = don.money or 0
  if #moves == 0 and money <= 0 then return ns.Print("Pick something to give first (use + or Max, or the gold buttons).") end
  if money > 0 and DepositGuildBankMoney then DepositGuildBankMoney(money) end
  wipe(don.pick)
  don.money = 0
  don:Update()
  local i = 0
  local function step()
    i = i + 1
    local m = moves[i]
    if not m then
      ns.Print("Deposited into the guild bank. Thank you!" .. (money > 0 and (" (" .. ns.MoneyText(money) .. " of gold too)") or ""))
      if #left > 0 then ns.Print("Couldn't find all of: " .. table.concat(left, ", ")) end
      return
    end
    if ClearCursor then ClearCursor() end
    if m.whole then
      if C_Container and C_Container.PickupContainerItem then C_Container.PickupContainerItem(m.bag, m.slot) else PickupContainerItem(m.bag, m.slot) end
    else
      if C_Container and C_Container.SplitContainerItem then C_Container.SplitContainerItem(m.bag, m.slot, m.n) else SplitContainerItem(m.bag, m.slot, m.n) end
    end
    PickupGuildBankItem(tab, free[i])          -- drop it in an empty slot
    if ClearCursor then ClearCursor() end
    C_Timer.After(0.4, step)
  end
  step()
end

ns.On("MAIL_SHOW", function() C_Timer.After(0.1, function() ShowDonate("mail") end) end)
ns.On("MAIL_CLOSED", function() ns.HideDonate("mail") end)
local MAILBOX = (Enum and Enum.PlayerInteractionType and Enum.PlayerInteractionType.MailInfo) or 17
ns.On("PLAYER_INTERACTION_MANAGER_FRAME_HIDE", function(kind) if kind == MAILBOX then ns.HideDonate("mail") end end)
if MailFrame and MailFrame.HookScript then MailFrame:HookScript("OnHide", function() ns.HideDonate("mail") end) end
ns.On("BAG_UPDATE_DELAYED", function() if don:IsShown() then don:Update() end end)

---------------------------------------------------------------------------
-- 6. Welcome card (first time the window opens; /epu welcome to see it again)
---------------------------------------------------------------------------
local welcome
local function BuildWelcome()
  local UI = ns.UI
  welcome = CreateFrame("Frame", nil, UI)
  welcome:SetAllPoints()
  welcome:SetFrameLevel(UI:GetFrameLevel() + 40)
  welcome:EnableMouse(true)
  local shade = welcome:CreateTexture(nil, "BACKGROUND")
  shade:SetAllPoints()
  shade:SetColorTexture(0, 0, 0, 0.6)
  local card = CreateFrame("Frame", nil, welcome)
  card:SetSize(440, 340)
  card:SetPoint("CENTER")
  local bg = card:CreateTexture(nil, "BACKGROUND")
  bg:SetAllPoints()
  bg:SetColorTexture(0.106, 0.118, 0.137, 1)
  local top = card:CreateTexture(nil, "BORDER")
  top:SetPoint("TOPLEFT"); top:SetPoint("TOPRIGHT"); top:SetHeight(2)
  top:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 1)
  local crest = card:CreateTexture(nil, "ARTWORK")
  crest:SetTexture(ns.LOGO)
  crest:SetSize(44, 44)
  crest:SetPoint("TOPRIGHT", -14, -10)
  local title = DText(card, 15, { 1, 1, 1 })
  title:SetPoint("TOPLEFT", 18, -16)
  title:SetText("Welcome to the EPU guild bank")
  local tips = {
    { "Interface\\Icons\\INV_Letter_15", "Need something?", "Requests: pick an item, set a number, click Request. You'll get a pop-up when it's approved and mailed." },
    { "Interface\\Icons\\INV_Misc_Coin_01", "Want to help?", "Items the bank needs get a gold coin in your bags and a line on their tooltip. At a mailbox, the Donate panel fills the mail for you." },
    { "Interface\\Icons\\INV_Misc_Note_01", "Colors", "Red bars are badly needed, yellow below target, green stocked. Gold numbers in the sidebar mean something's waiting." },
    { "Interface\\Icons\\INV_Misc_Spyglass_02", "Find anything", "Use the search box at the top, and click any row for details." },
  }
  local y = -48
  for _, t in ipairs(tips) do
    local ic = card:CreateTexture(nil, "ARTWORK")
    ic:SetSize(28, 28)
    ic:SetPoint("TOPLEFT", 18, y)
    ic:SetTexture(t[1])
    ic:SetTexCoord(0.08, 0.92, 0.08, 0.92)
    local h = DText(card, 12, GOLD)
    h:SetPoint("TOPLEFT", 56, y)
    h:SetText(t[2])
    local b = DText(card, 11, { 0.85, 0.86, 0.88 })
    b:SetPoint("TOPLEFT", 56, y - 16)
    b:SetWidth(366)
    b:SetWordWrap(true)
    b:SetText(t[3])
    y = y - 58
  end
  welcome.mainLine = DText(card, 11, MUTED)
  welcome.mainLine:SetPoint("BOTTOMLEFT", 18, 52)
  welcome.mainBtn = DBtn(card, "Change main", 100)
  welcome.mainBtn:SetPoint("BOTTOMRIGHT", -18, 48)
  welcome.mainBtn:SetScript("OnClick", function()
    local chars, cur = ns.MyChars(), ns.MyMain()
    local idx = 1
    for i, c in ipairs(chars) do if c == cur then idx = i end end
    ns.SetMain(chars[idx % #chars + 1])
    welcome:Refresh()
  end)
  local ok = DBtn(card, "Got it", 120,"accent")
  ok:SetPoint("BOTTOMRIGHT", -18, 14)
  ok:SetScript("OnClick", function()
    ns.db.settings.welcomed = true
    welcome:Hide()
  end)
  function welcome:Refresh()
    local chars = ns.MyChars()
    if #chars > 1 then
      self.mainLine:SetText("Your main: |cffffffff" .. tostring(ns.MyMain()) .. "|r  (your alts count toward it)")
      self.mainLine:Show(); self.mainBtn:Show()
    else
      self.mainLine:Hide(); self.mainBtn:Hide()
    end
  end
end

function ns.ShowWelcome()
  if not ns.UI then return end
  if not welcome then BuildWelcome() end
  welcome:Refresh()
  welcome:Show()
end

ns.On("PLAYER_LOGIN", function()
  ns.UI:HookScript("OnShow", function()
    if ns.db and not ns.db.settings.welcomed then ns.ShowWelcome() end
  end)
end)


---------------------------------------------------------------------------
-- Our own pop-up. Blizzard's shared StaticPopup boxes get "tainted" when an
-- addon shows one, which can block Blizzard's own dialogs later (Release
-- Spirit, delete item...). So notices use this frame instead.
--   ns.Dialog(title, body, { {label, fn}, {label, fn} })
---------------------------------------------------------------------------
local dialog
local function BuildDialog()
  dialog = CreateFrame("Frame", "EPUGuildDialog", UIParent)
  dialog:SetSize(360, 160)
  dialog:SetPoint("TOP", 0, -140)
  dialog:SetFrameStrata("DIALOG")
  dialog:EnableMouse(true)
  dialog:SetMovable(true)
  dialog:RegisterForDrag("LeftButton")
  dialog:SetScript("OnDragStart", dialog.StartMoving)
  dialog:SetScript("OnDragStop", dialog.StopMovingOrSizing)
  dialog:SetClampedToScreen(true)
  tinsert(UISpecialFrames, "EPUGuildDialog")
  local bg = dialog:CreateTexture(nil, "BACKGROUND")
  bg:SetAllPoints()
  bg:SetColorTexture(0.106, 0.118, 0.137, 0.97)
  local top = dialog:CreateTexture(nil, "BORDER")
  top:SetPoint("TOPLEFT"); top:SetPoint("TOPRIGHT"); top:SetHeight(2)
  top:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 1)
  local crest = dialog:CreateTexture(nil, "ARTWORK")
  crest:SetTexture(ns.LOGO)
  crest:SetSize(30, 30)
  crest:SetPoint("TOPLEFT", 12, -10)
  dialog.title = DText(dialog, 14, GOLD)
  dialog.title:SetPoint("TOPLEFT", 50, -12)
  dialog.title:SetPoint("RIGHT", -14, 0)
  dialog.body = DText(dialog, 12, { 0.85, 0.86, 0.88 })
  dialog.body:SetPoint("TOPLEFT", 50, -34)
  dialog.body:SetPoint("RIGHT", -16, 0)
  dialog.body:SetWordWrap(true)
  dialog.buttons = {}
  for i = 1, 2 do
    local b = DBtn(dialog, "", 110,i==1 and "accent" or nil)
    b:SetHeight(22)
    dialog.buttons[i] = b
  end
  dialog.buttons[1]:SetPoint("BOTTOMRIGHT", -14, 12)
  dialog.buttons[2]:SetPoint("RIGHT", dialog.buttons[1], "LEFT", -8, 0)
end

function ns.Dialog(title, body, buttons)
  if not dialog then BuildDialog() end
  dialog.title:SetText(title or "")
  dialog.body:SetText(body or "")
  buttons = buttons or { { "Okay" } }
  for i, b in ipairs(dialog.buttons) do
    local spec = buttons[i]
    if spec then
      b.text:SetText(spec[1])
      b:SetWidth(math.max(80, (b.text:GetStringWidth() or 60) + 24))
      b:SetScript("OnClick", function()
        dialog:Hide()
        if spec[2] then spec[2]() end
      end)
      b:Show()
    else
      b:Hide()
    end
  end
  dialog:SetHeight(math.max(120, (dialog.body:GetStringHeight() or 40) + 86))
  dialog:Show()
  return dialog
end
