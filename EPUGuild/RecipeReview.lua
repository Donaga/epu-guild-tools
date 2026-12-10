local ADDON, ns = ...

-- Explicit-call snapshot of the recipe list's filter decisions. Never change
-- search text, page filters, recipe/crafter records or SavedVariables.
local ORDER = {"bop", "profession", "category", "level", "crafter", "offline", "designated", "skillup", "search", "unusable", "unknown_use"}
local LABELS = {
  bop="Bind-on-pickup output", profession="Other profession", category="Other category", level="Required-level filter",
  crafter="Selected crafter does not know it", offline="No crafter recorded online", designated="No designated guild crafter",
  skillup="No crafter has a skill-up marker", search="Does not match search", unusable="Character requirements not met",
  unknown_use="Character requirements unconfirmed",
}
local function Public(value) return not (issecretvalue and issecretvalue(value)) end
local function Match(query, ...)
  if query == "" then return true end
  for i = 1, select("#", ...) do
    local value = select(i, ...)
    if value and tostring(value):lower():find(query, 1, true) then return true end
  end
  return false
end

function ns.RecipeExclusionReview(state, query)
  state = type(state) == "table" and state or {}
  if not Public(query) then return nil, "Search text is unavailable." end
  query = type(query) == "string" and query:lower():gsub("^%s+", ""):gsub("%s+$", "") or ""
  local report = {catalog=0, shareable=0, visible=0, hidden=0, matchedSearch=0,
    useEligible=0, useExcluded=0, unknownUse=0, entries={}, primaryCounts={}, reasonCounts={}, reasons={}}
  for _, reason in ipairs(ORDER) do
    report.primaryCounts[reason], report.reasonCounts[reason] = 0, 0
    report.reasons[#report.reasons+1] = {key=reason, label=LABELS[reason]}
  end
  for _, entry in ipairs(ns.RecipeIndex()) do
    local name = entry.item and ns.ItemName(entry.item, true) or entry.name
    local bound = ns.IsBoP(entry.item or 0)
    local category = ns.RecipeCategory(entry)
    local required = ns.RecipeRequiredLevel(entry)
    local flags = {bop=bound == true, profession=not not (state.prof and entry.prof ~= state.prof),
      category=not not (state.category and category ~= state.category), level=not ns.RecipeLevelMatches(entry, state.level)}
    local anyOnline, anyDesignated, anySkill, hasCrafter = false, false, false, state.crafter == nil
    local names = {}
    for _, crafter in ipairs(entry.crafters) do
      local roster = ns.roster[crafter.who]
      anyOnline = anyOnline or roster ~= nil and roster.online == true
      anyDesignated = anyDesignated or ns.IsDesignated(crafter.who, crafter.prof)
      anySkill = anySkill or crafter.diff ~= nil
      if crafter.who == state.crafter then hasCrafter = true end
      names[#names+1] = crafter.who
    end
    local matchesSearch = Match(query, name, entry.prof, table.concat(names, " "))
    flags.crafter, flags.offline = not hasCrafter, not not (state.online and not anyOnline)
    flags.designated, flags.skillup = not not (state.designated and not anyDesignated), not not (state.skillup and not anySkill)
    flags.search = not matchesSearch
    local inScope = true
    for _, reason in ipairs(ORDER) do if flags[reason] then inScope = false end end
    local usable, useReason, useStatus = true, nil, "not_checked"
    if inScope and state.usable then
      usable, useReason = ns.RecipeUseStatus(entry)
      useStatus = usable == true and "met" or usable == false and "not_met" or "unknown"
      flags.unusable, flags.unknown_use = usable == false, usable == nil
      if usable == nil then report.unknownUse = report.unknownUse + 1 end
      if usable then report.useEligible=report.useEligible+1 else report.useExcluded=report.useExcluded+1 end
    end
    local visible = inScope and not not (usable or state.usable and state.showExcluded)
    local primary
    for _, reason in ipairs(ORDER) do
      flags[reason] = flags[reason] == true
      if flags[reason] then
        report.reasonCounts[reason] = report.reasonCounts[reason] + 1
        if not visible and not primary then primary = reason end
      end
    end
    report.catalog=report.catalog+1
    if bound ~= true then report.shareable=report.shareable+1 end
    if matchesSearch then report.matchedSearch=report.matchedSearch+1 end
    if visible then report.visible=report.visible+1 else
      report.hidden=report.hidden+1
      report.primaryCounts[primary]=report.primaryCounts[primary]+1
    end
    report.entries[#report.entries+1] = {key=entry.key, item=entry.item, name=name, profession=entry.prof,
      category=category, requiredLevel=required, levelKnown=required ~= nil,
      bindingStatus=bound == true and "bound" or bound == false and "tradable" or "unknown",
      visible=visible, primaryReason=primary, flags=flags, matchesSearch=matchesSearch,
      useStatus=useStatus, useReason=useReason, output=ns.RecipeOutputEvidence(entry, state.crafter)}
  end
  table.sort(report.entries, function(a,b)
    if a.name ~= b.name then return a.name < b.name end
    return a.key < b.key
  end)
  return report
end
