local _, ns = ...
-- Verified Journalator 173 API v1 only. No raw logs, archive loads or CSV guesses.
local VERIFIED_VERSION = "173"
local METHODS = {"GetRealmSuccessCountByItemName", "GetRealmFailureCountByItemName", "GetRealmLastSoldByItemName"}
local CAPABILITIES = {"journalator.sold", "journalator.failed", "journalator.lastsold"}
local registryReady
local function SharedRegistry()
  if type(ns.RegisterOptionalAddonCapability) ~= "function" then return false end
  if registryReady == nil then
    registryReady = true
    for index, name in ipairs(METHODS) do
      local ok, registered = pcall(ns.RegisterOptionalAddonCapability, {
        id = CAPABILITIES[index], addon = "Journalator", path = {"Journalator", "API", "v1", name},
        returns = "number", contractVersion = 1,
      })
      if not ok or registered ~= true then registryReady = false end
    end
  end
  if not registryReady or type(ns.CallOptionalAddon) ~= "function" then error("registry-unavailable") end
  return true
end
local window
local function Public(value) return not (issecretvalue and issecretvalue(value)) end
local function Number(value, max)
  return Public(value) and type(value) == "number" and value == value and value >= 0 and value <= max
end
local function Text(value)
  return Public(value) and type(value) == "string" and #value > 0 and #value <= 250 and not value:find("[|%c]")
end
local function Resolve()
  if not Public(Journalator) or type(Journalator) ~= "table" then return nil, "missing" end
  local loaded = C_AddOns and C_AddOns.IsAddOnLoaded or IsAddOnLoaded
  if type(loaded) ~= "function" then return nil, "load-state-unknown" end
  local statsLoaded = loaded("Journalator_Statistics")
  if not Public(statsLoaded) or statsLoaded ~= true then return nil, "statistics-not-loaded" end
  local metadata = C_AddOns and C_AddOns.GetAddOnMetadata or GetAddOnMetadata
  if type(metadata) ~= "function" then return nil, "version-unverified" end
  for _, addon in ipairs({"Journalator", "Journalator_Statistics"}) do
    local version = metadata(addon, "Version")
    if not Public(version) or version ~= VERIFIED_VERSION then return nil, "version-unverified" end
  end
  local api = Journalator.API
  if not Public(api) or type(api) ~= "table" then return nil, "incompatible" end
  api = api.v1
  if not Public(api) or type(api) ~= "table" then return nil, "incompatible" end
  local functions = {}
  for _, name in ipairs(METHODS) do
    local fn = api[name]
    if not Public(fn) or type(fn) ~= "function" then return nil, "incompatible" end
    functions[#functions + 1] = fn
  end
  return functions, "available"
end

-- Shape/version checks alone do not read statistics or prove recording completeness.
function ns.PersonalSaleEvidenceCapability()
  local ok, _, status = pcall(Resolve)
  return {status = ok and status or "incompatible", source = "Journalator API v1", verifiedVersion = VERIFIED_VERSION}
end

function ns.ReadPersonalSaleEvidence(itemID)
  local result = {item = itemID, source = "Journalator API v1", status = "invalid-item",
    window = "unknown", scope = "personal records across the API-associated realms/ruleset and characters",
    identity = "localized item name; variants may be combined", queriedAt = ns.Now()}
  if not Number(itemID, 10000000) or itemID < 1 or itemID ~= math.floor(itemID) then return result end
  local named, itemName = pcall(GetItemInfo, itemID)
  if not named or not Text(itemName) then result.status = "item-name-unavailable"; return result end
  result.itemName = itemName
  local resolved, functions, status = pcall(Resolve)
  if not resolved then result.status = "incompatible"; return result end
  if not functions then result.status = status; return result end
  local failure
  local ok, sold, failed, lastSold = pcall(function()
    local shared = SharedRegistry()
    local values = {}
    for index = 1, 3 do
      local success, value
      if shared then
        success, value = ns.CallOptionalAddon(CAPABILITIES[index], "EPUGuild", itemName)
      else
        success, value = pcall(functions[index], "EPUGuild", itemName)
      end
      if not success then
        failure = value == "invalid-result" and "invalid-result" or "read-failed"
        return
      end
      local valid = Public(value) and (index == 3 and value == nil or
        (Number(value, 1e12) and (index == 3 or value == math.floor(value))))
      if not Public(value) or not valid then
        if shared and type(ns.OptionalAddonDeferredFailure) == "function" then
          ns.OptionalAddonDeferredFailure(CAPABILITIES[index])
        end
        failure = "invalid-result"; return
      end
      values[index] = value
    end
    return values[1], values[2], values[3]
  end)
  if not ok or failure then result.status = failure or "read-failed"; return result end
  result.soldUnits, result.expiredOrCancelledUnits = sold, failed
  result.sampleUnits = sold + failed
  result.lastSoldUnitCopper = lastSold
  result.status = result.sampleUnits > 0 and "recorded-outcomes" or "no-recorded-outcomes"
  result.sample = result.sampleUnits < 20 and "Small recorded outcome sample" or "Recorded outcomes only; completeness unknown"
  if result.sampleUnits > 0 then result.resolvedSaleFraction = sold / result.sampleUnits end
  -- No listing IDs, timestamps, pending counts or expiry/cancel split are returned by this API.
  -- These intentionally remain nil, not zero: windowStart/windowEnd, expiredUnits,
  -- cancelledUnits, unresolvedPostings, partialPostings, listingSaleRate, lastSoldAt.
  return result
end

local STATUS_TEXT = {
  missing = "Journalator is not available. EPU market tools still work normally.",
  ["load-state-unknown"] = "Cannot verify whether Journalator Statistics is loaded.",
  ["statistics-not-loaded"] = "Journalator Statistics is not loaded. Core placeholder zeros are not sale evidence.",
  ["version-unverified"] = "This adapter has verified source semantics only for Journalator and Statistics version 173.",
  incompatible = "Journalator API shape is incompatible or unavailable.",
  ["read-failed"] = "Journalator could not provide the snapshot; no previous values are reused.",
  ["invalid-result"] = "Journalator returned unsupported values; no rate is calculated.",
  ["invalid-item"] = "Enter a positive whole item ID.",
  ["item-name-unavailable"] = "Item name is not cached. Try again after the game has loaded that item.",
}
function ns.PersonalSaleEvidenceLines(result)
  local lines = {"Personal evidence: Journalator API v1; verified source version 173."}
  if result and result.itemName then lines[#lines + 1] = "Item name: " .. result.itemName .. " (item ID " .. result.item .. ")" end
  if not result or STATUS_TEXT[result.status] then
    lines[#lines + 1] = STATUS_TEXT[result and result.status] or "No snapshot read yet."
    return lines
  end
  lines[#lines + 1] = string.format("Recorded sold units: %.0f. Expired/cancelled units combined: %.0f. Outcome sample: %.0f units (not listings).",
    result.soldUnits, result.expiredOrCancelledUnits, result.sampleUnits)
  lines[#lines + 1] = "Window: unknown; API aggregates retained statistics without dates. Refresh time does not establish source freshness."
  lines[#lines + 1] = result.resolvedSaleFraction and string.format("Personal recorded-outcome sold fraction: %.1f%% = sold / (sold + expired/cancelled units).", result.resolvedSaleFraction * 100)
    or "Personal recorded-outcome sold fraction: unavailable; no outcomes returned. Zero counts do not prove no trading."
  lines[#lines + 1] = result.sample .. ". Repeated reposting can count the same units more than once."
  lines[#lines + 1] = "Scope: " .. result.scope .. ". Match: " .. result.identity .. "."
  lines[#lines + 1] = "Unresolved postings, partial postings, expiration-only count and per-listing success rate: unknown. No posting/outcome correlations are supplied."
  lines[#lines + 1] = "Last recorded unit sale amount: " .. (result.lastSoldUnitCopper and ns.MoneyText(result.lastSoldUnitCopper, true) or "unavailable")
    .. "; sale time unknown; not verified net profit."
  lines[#lines + 1] = "This fraction is not market-wide sell-through or a forecast. Monitoring gaps, removed history and name ambiguity can change the sample."
  return lines
end

-- Copies rendered public market evidence, never retaining the mutable Market row.
function ns.PersonalSaleMarketReview(row)
  if type(row) ~= "table" or not Number(row.item, 10000000) then return nil end
  local lines = {"MARKET COMPARISON — displayed Market row snapshot (not refreshed)",
    "Market quote per unit: " .. (Number(row.price, 1e12) and ns.MoneyText(row.price, true) or "unavailable"),
    "Market units/day: " .. (Number(row.volume, 1e12) and tostring(row.volume) or "unavailable")
      .. "; market sell-through: " .. (Number(row.rate, 1) and string.format("%.1f%%", row.rate * 100) or "unavailable")}
  for _, line in ipairs(ns.MarketEvidenceLines(row)) do lines[#lines + 1] = line end
  lines[#lines + 1] = "Different time windows and scopes: not a like-for-like performance comparison. No market rankings or estimates are changed."
  return {item = row.item, text = table.concat(lines, "\n\n")}
end

function ns.PersonalSaleComparisonLines(itemID, review)
  local result = ns.ReadPersonalSaleEvidence(itemID)
  local lines = ns.PersonalSaleEvidenceLines(result)
  if result.status == "invalid-item" or result.status == "item-name-unavailable" then return lines, result end
  if review and review.item == itemID then
    lines[#lines + 1] = review.text
    return lines, result
  end
  lines[#lines + 1] = "MARKET COMPARISON — independent current source snapshot"
  local ok, price, info, source = pcall(ns.ItemMarketValue, itemID)
  if not ok or not source or type(info) ~= "table" then
    lines[#lines + 1] = "Market estimate unavailable. Personal evidence has not been substituted."
  else
    lines[#lines + 1] = "Market quote per unit: " .. (Number(price, 1e12) and ns.MoneyText(price, true) or "unavailable")
    lines[#lines + 1] = "Market units/day: " .. (Number(info.volume, 1e12) and tostring(info.volume) or "unavailable")
      .. "; market sell-through: " .. (Number(info.rate, 1) and string.format("%.1f%%", info.rate * 100) or "unavailable")
    for _, line in ipairs(ns.MarketEvidenceLines({metricEvidence = info.metricEvidence})) do lines[#lines + 1] = line end
    lines[#lines + 1] = "Different time windows and scopes: these values are not a like-for-like performance comparison. No market rankings or estimates are changed."
  end
  return lines, result
end

function ns.ShowPersonalSaleEvidence(itemID, marketRow)
  if not window then
    local w = ns.InterfaceWindow("EPUGuildPersonalSaleEvidence", UIParent, "Personal sale evidence", 680, 590)
    window = w
    local label = w:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
    label:SetPoint("TOPLEFT",20,-47); label:SetText("Item ID")
    w.item = ns.InterfaceInput(w,100,"",true); w.item:SetPoint("TOPLEFT",80,-42)
    w.item:SetMaxLetters(8); w.item:SetAutoFocus(false)
    w.read = ns.InterfaceButton(w,"Read snapshot",125,25); w.read:SetPoint("TOPLEFT",195,-42)
    local scroll = CreateFrame("ScrollFrame",nil,w,"UIPanelScrollFrameTemplate")
    scroll:SetPoint("TOPLEFT",20,-85); scroll:SetPoint("BOTTOMRIGHT",-38,24)
    local body = CreateFrame("Frame",nil,scroll); body:SetWidth(620); scroll:SetScrollChild(body)
    w.result = body:CreateFontString(nil,"OVERLAY","GameFontHighlightSmall")
    w.result:SetPoint("TOPLEFT",0,0); w.result:SetWidth(610); w.result:SetWordWrap(true); w.result:SetJustifyH("LEFT")
    w.scroll,w.body = scroll,body
    function w:Display(text)
      self.result:SetText(text); self.result:SetHeight(0)
      local height = math.max(100,self.result:GetStringHeight() or 100)
      self.result:SetHeight(height); self.body:SetHeight(height+12); self.scroll:SetVerticalScroll(0)
    end
    function w:ClearSnapshot()
      self.snapshot, self.marketReview = nil, nil
      self:Display("Click Read snapshot to query the verified optional Journalator API and your selected market source. Nothing is read on opening this window. Window/recording coverage and unresolved postings may remain unknown. Results stay in memory only.")
    end
    w.read:SetScript("OnClick",function()
      local lines, result = ns.PersonalSaleComparisonLines(tonumber(w.item:GetText()), w.marketReview)
      w.snapshot = result; w:Display(table.concat(lines,"\n\n"))
    end)
    w.item:SetScript("OnTextChanged",function() w:ClearSnapshot() end)
    w.item:SetScript("OnEnterPressed",function(self) self:ClearFocus(); w.read:Click() end)
    w:SetScript("OnHide",function() w:ClearSnapshot() end)
  end
  window.item:SetText(itemID and tostring(itemID) or "")
  window:ClearSnapshot()
  if marketRow and marketRow.item == itemID then
    window.marketReview = ns.PersonalSaleMarketReview(marketRow)
    if window.marketReview then
      window:Display("Personal evidence: not read. Click Read snapshot to query Journalator explicitly. Results remain private in memory.\n\n" .. window.marketReview.text)
    end
  end
  window:Show()
end

local originalSlash = SlashCmdList.EPUGUILD
SlashCmdList.EPUGUILD = function(text)
  local action, argument
  if type(text) == "string" then action, argument = text:match("^%s*(%S+)%s*(.-)%s*$") end
  if action and action:lower() == "sales" then
    ns.ShowPersonalSaleEvidence(tonumber(argument)); return
  end
  return originalSlash(text)
end
