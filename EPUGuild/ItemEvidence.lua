local ADDON, ns = ...

-- Read-only v1 evidence: numeric item IDs are not exact variant identities.
-- Payloads stay opaque; this is not a canonical item-link parser or wire key.
function ns.ItemIdentityEvidence(value)
  local result = {version=1, scope="unknown", exact=false, variantSupported=false,
    message="Item identity is unavailable; no exact variant is verified."}
  if issecretvalue and issecretvalue(value) then return result end
  if type(value) == "number" and ns.PositiveInt(value) then
    result.item, result.scope = value, "base_item"
  elseif type(value) == "string" and #value <= 1024 then
    local payload = value:match("|H(item:[^|]+)|h") or value:match("^(item:[%d:%-]+)$")
    if not payload then
      local bare = value:match("^%s*(%d+)%s*$")
      if bare and ns.PositiveInt(tonumber(bare)) then result.item, result.scope = tonumber(bare), "base_item" end
    else
      local id, tail = payload:match("^item:(%d+)(.*)$")
      if id and ns.PositiveInt(tonumber(id)) and (tail == "" or tail:sub(1,1) == ":") and not tail:find("[^%d:%-]") then
        local modified = false
        local index = 0
        for field in (tail .. ":"):gmatch("(.-):") do
          if field ~= "" then
            if not field:match("^%-?%d+$") then return result end
            -- Field 9 of the payload (tail index 8) is the linking character's
            -- level, not a suffix. Keep it as evidence without warning on it alone.
            if index ~= 8 and tonumber(field) ~= 0 then modified = true end
          end
          index = index + 1
        end
        result.item, result.payload = tonumber(id), payload
        result.scope = modified and "unsupported_variant" or tail == "" and "base_item" or "unverified_link"
      end
    end
  end
  if result.item then
    result.message = result.scope == "unsupported_variant"
      and "Item-link modifiers are present. Counts combine base item IDs; exact variants are not verified. Inspect each attachment."
      or "Base item ID only; an exact item variant is not verified."
  end
  return result
end

local function Contains(list, wanted)
  for _, value in ipairs(type(list) == "table" and list or {}) do if value == wanted then return true end end
  return false
end

-- Read the existing shared market contract, without enriching it with guesses.
-- A fixed quantity here is a reported per-craft yield, never a delivery promise.
function ns.RecipeOutputEvidence(entry, selectedCrafter)
  local result = {version=1, exact=false, variantSupported=false, kind="unknown", quantityStatus="unknown", observations={}}
  if type(entry) ~= "table" then result.message="Recipe output is unavailable."; return result end
  if not entry.item and type(entry.key) == "string" and entry.key:match("^spell:") then
    result.kind, result.identityScope, result.quantityStatus = "service", "service_name", "not_applicable"
    result.message="Service name only; confirm profession and rank with the crafter. This is not an item output."
    return result
  end
  if not ns.PositiveInt(entry.item) or entry.key ~= "item:" .. entry.item then
    result.message="Recipe output identity is unavailable."; return result
  end
  result.kind, result.item, result.identityScope = "item", entry.item, "base_item"
  local g = ns.G()
  local fixed, unknown, quantity, conflict = 0, 0, nil, false
  for _, crafter in ipairs(entry.crafters or {}) do
    if not selectedCrafter or selectedCrafter == crafter.who then
      local record = g and g.recipes and g.recipes[crafter.who]
      local p = record and record.profs and record.profs[crafter.prof]
      local observation = {who=crafter.who, profession=crafter.prof, status="unknown"}
      if type(p) == "table" and p.m == 1 and Contains(p.items, entry.item)
        and (p.nm == nil or type(p.nm) == "table") and (p.mq == nil or type(p.mq) == "table") then
        observation.at = p.at or record.t
        if Contains(p.nm, entry.item) then
          observation.status="excluded_or_ambiguous"
        else
          local q
          if p.mq then q = p.mq[entry.item] end
          if q == nil then q = 1 end
          if ns.PositiveInt(q, 1000) then
            observation.status, observation.quantity = "reported_fixed", q
            if quantity and quantity ~= q then conflict = true end
            quantity, fixed = q, fixed + 1
          end
        end
      end
      if observation.status ~= "reported_fixed" then unknown=unknown+1 end
      result.observations[#result.observations+1]=observation
    end
  end
  table.sort(result.observations, function(a,b)
    if a.who ~= b.who then return a.who < b.who end
    return a.profession < b.profession
  end)
  result.fixedReports, result.unknownReports = fixed, unknown
  if conflict then
    result.quantityStatus="conflicting"
    result.message="Crafters report different fixed yields for this base item. Confirm the recipe and output quantity."
  elseif fixed > 0 and unknown == 0 then
    result.quantityStatus, result.quantity="reported_fixed", quantity
    result.message="Recorded yield: " .. quantity .. " per craft (base item ID). Exact item variants are not verified."
  else
    result.message="Output quantity is unconfirmed. Variable yields, reagent choices and missing data are not distinguished by shared records."
  end
  return result
end
