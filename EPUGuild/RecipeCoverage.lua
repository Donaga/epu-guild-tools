local ADDON, ns = ...

-- Local scanner coverage only. No learned/not-learned claims about recipes the
-- current profession APIs did not expose, and no price-provider reads here.
local REASONS = {"priced", "variable", "options", "service", "unknown"}
local function Count(value)
  if issecretvalue and issecretvalue(value) then return end
  if type(value) == "number" and value >= 0 and value <= 1000000 and value % 1 == 0 then return value end
end
local function ProfessionID(name, scan)
  if type(scan)=="table" and Count(scan.professionID) and scan.professionID > 0 then return scan.professionID end
  for id, label in pairs(ns.GUIDE_PROFESSIONS or {}) do if label == name then return id end end
end

function ns.MarketRecipeCoverage(professions)
  local report = {professions={}, selected=0, unscanned=0, unknownMetadata=0,
    definitions={total=0,priced=0,variable=0,options=0,service=0,unknown=0,alternatives=0},
    outputs={total=0,tradable=0,bop=0,unknown=0}, scopeKnown=type(professions)=="table"}
  if not report.scopeKnown then return report end
  for name, enabled in pairs(professions) do
    if enabled then
      report.selected=report.selected+1
      local scan = ns.cdb and ns.cdb.recipes and ns.cdb.recipes[name]
      local row = {profession=name, hasScan=type(scan)=="table", outputs={total=0,tradable=0,bop=0,unknown=0},
        definitionCounts={}, scanProfessionID=ProfessionID(name,scan)}
      if row.hasScan then
        local stamp=scan.t
        row.scanAt=type(stamp)=="number" and not (issecretvalue and issecretvalue(stamp))
          and stamp>0 and stamp<=ns.Now()+300 and stamp or nil
        local stats=type(scan.stats)=="table" and scan.stats or {}
        local total, sum = Count(stats.total), 0
        row.statsKnown=stats.coverageVersion==2 and total~=nil
        for _, reason in ipairs(REASONS) do
          local count = stats[reason]==nil and 0 or Count(stats[reason])
          if count==nil then row.statsKnown=false end
          row.definitionCounts[reason]=count
          sum=sum+(count or 0)
        end
        if sum~=total then row.statsKnown=false end
        row.definitionCounts.total=total
        row.definitionCounts.alternatives=Count(stats.alternatives or 0)
        if not row.definitionCounts.alternatives or row.definitionCounts.alternatives>(row.definitionCounts.options or 0) then row.statsKnown=false end
        row.marketScanAvailable=type(scan.market)=="table"
        row.craftWindow=stats.craftWindow==true
        if row.statsKnown then
          for key in pairs(report.definitions) do report.definitions[key]=report.definitions[key]+(row.definitionCounts[key] or 0) end
        else report.unknownMetadata=report.unknownMetadata+1 end
        for item in pairs(row.marketScanAvailable and scan.market or {}) do
          row.outputs.total=row.outputs.total+1
          local bound=ns.IsBoP(item)
          local key=bound==true and "bop" or bound==false and "tradable" or "unknown"
          row.outputs[key]=row.outputs[key]+1
        end
      else
        row.statsKnown=false
        report.unscanned=report.unscanned+1
      end
      for key, value in pairs(row.outputs) do report.outputs[key]=report.outputs[key]+value end
      row.needsScan=not row.hasScan or not row.statsKnown
      report.professions[#report.professions+1]=row
    end
  end
  table.sort(report.professions,function(a,b) return a.profession<b.profession end)
  report.completeMetadata=report.selected>0 and report.unscanned==0 and report.unknownMetadata==0
  return report
end

function ns.MarketRecipeCoverageLines(report)
  if type(report)~="table" or not report.scopeKnown then return {"Recipe coverage unavailable: choose currently detected crafting professions."} end
  local out={"Coverage describes saved scanner rows, not every recipe that exists or whether unscanned recipes are learned."}
  for _, row in ipairs(report.professions) do
    if not row.hasScan then out[#out+1]=row.profession..": no saved scan; open the profession window to refresh."
    elseif not row.statsKnown then out[#out+1]=row.profession..": legacy or incomplete coverage metadata; refresh the profession window. Missing counts are unknown, not zero learned recipes."
    else
      local n=row.definitionCounts
      out[#out+1]=row.profession..": "..n.total.." scanned recipe rows; "..n.priced.." fixed-output/fixed-reagent candidates (not necessarily priced or tradable)."
      out[#out+1]="Excluded scanner rows: "..n.variable.." proven variable output; "..n.options.." reagent choices/incomplete data ("..n.alternatives.." proven alternative-choice rows); "..n.service.." no item output (services/unresolved); "..n.unknown.." unsupported or unknown API/yield data."
    end
    if row.hasScan then
      local n=row.outputs
      out[#out+1]="Stored unique fixed-output items: "..n.total.."; "..n.tradable.." confirmed tradable, "..n.bop.." BoP, "..n.unknown.." binding unconfirmed. Multiple recipe variants can share one output."
      if row.craftWindow then out[#out+1]="This Craft-window scan keeps service/recipe lookup data; it does not provide fixed market quotes." end
    end
  end
  if report.selected==0 then out[#out+1]="No crafting professions selected. This does not mean no recipes are learned." end
  out[#out+1]="Open to scan requests the game's profession window; a later scan event updates saved coverage. It does not learn recipes or guarantee a scan completed."
  return out
end

-- Explicit user-action hook, also used by Market's existing Open to scan menu.
function ns.RequestMarketProfessionScan(id)
  if not Count(id) or id<=0 then return false,"Choose a detected crafting profession, or open it from your spellbook." end
  if InCombatLockdown and InCombatLockdown() then return false,"Open the profession from your spellbook after combat to refresh coverage." end
  local ok, player=pcall(ns.GuidePlayer)
  if not ok or type(player)~="table" or type(player.professions)~="table" or not player.professions[id] then
    return false,"That profession is not currently detected; open it from your spellbook to refresh."
  end
  local api=C_TradeSkillUI and C_TradeSkillUI.OpenTradeSkill
  if type(api)~="function" then return false,"Open this profession from your spellbook to scan its learned recipes." end
  local called, result=pcall(api,id)
  if not called or result==false then return false,"The profession window could not be requested. Open it from your spellbook to refresh." end
  return true,"Profession window requested; wait for the game's recipe scan event."
end
