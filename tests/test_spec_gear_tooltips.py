"""World and chat-link tooltips compare the actual item against worn gear."""
from simcore import *

A = Client("Chris Baker", setup=r"""
__itemHooks = {}
TooltipDataProcessor.AddTooltipPostCall = function(_, fn)
  table.insert(__itemHooks, fn)
end
UnitClass = function() return "Paladin", "PALADIN" end
__gearLevel = 60
UnitLevel = function() return __gearLevel end
""")
A.ex(r"""
__worn = {[5]="item:30001", [11]="item:30003", [12]="item:30004"}
GetInventoryItemLink = function(_, slot) return __worn[slot] end
local template = {
  [30001] = {"INVTYPE_CHEST",1,1}, [30002] = {"INVTYPE_CHEST",1,1},
  [30003] = {"INVTYPE_FINGER",0,1}, [30004] = {"INVTYPE_FINGER",0,1},
  [30005] = {"INVTYPE_FINGER",0,1}, [30006] = {"INVTYPE_TRINKET",0,1},
}
GetItemInfo = function(link)
  local id = __ns.ItemID(link)
  local t = template[id]
  if not t then return end
  return "Gear", link, 2, 30, t[3], "Armor", "", 1, t[1], "icon", 0, 4, t[2]
end
local stats = {
  ["item:30001"] = {ITEM_MOD_STRENGTH_SHORT=8, ITEM_MOD_HEALING_DONE_SHORT=4},
  ["item:30002"] = {ITEM_MOD_STRENGTH_SHORT=1},
  ["item:30002:42"] = {ITEM_MOD_HEALING_DONE_SHORT=18, ITEM_MOD_STAMINA_SHORT=4},
  ["item:30003"] = {ITEM_MOD_STRENGTH_SHORT=10},
  ["item:30004"] = {ITEM_MOD_HEALING_DONE_SHORT=10},
  ["item:30005"] = {ITEM_MOD_STRENGTH_SHORT=5, ITEM_MOD_HEALING_DONE_SHORT=5},
}
GetItemStats = function(link) return stats[link] end
local function AddDoubleLine(self, left, right) self:AddLine(left .. " " .. right) end
GameTooltip.AddDoubleLine = AddDoubleLine
ItemRefTooltip.AddDoubleLine = AddDoubleLine
ItemRefTooltip.AddLine = GameTooltip.AddLine
TooltipUtil = {GetDisplayedItem=function(tooltip) return "Gear", tooltip.testLink end}
function __gearTooltip(tt, link)
  tt.testLink, tt._lines = link, {}
  for _,hook in ipairs(__itemHooks) do hook(tt, {id=__ns.ItemID(link)}) end
  return table.concat(tt._lines, "\n")
end
""")
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30002:42")')
check("hover uses the actual linked roll for all current-class specs",
      "Holy Better base stats" in tooltip and "Protection Better base stats" in tooltip
      and "Retribution Keep equipped" in tooltip and "Fury" not in tooltip)
check("linked items get the same breakdown",
      "Holy Better base stats" in A.ev('__gearTooltip(ItemRefTooltip, "item:30002:42")'))
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30005")')
check("each spec compares against its weaker ring",
      "Holy Better base stats (Ring 1)" in tooltip and "Retribution Better base stats (Ring 2)" in tooltip)
check("equipped rings do not show an upgrade over the other ring",
      "Retribution Equipped" in A.ev('__gearTooltip(GameTooltip, "item:30003")'))
check("effect-only trinkets show a base-stat tie alongside the effect notice",
      "Holy Even on base stats" in A.ev('__gearTooltip(GameTooltip, "item:30006")')
      and "Check additional Equip and Use effects" in A.ev('__gearTooltip(GameTooltip, "item:30006")'))
A.ex('__worn[5]="item:99999"')
check("uncached equipped stats do not become an empty slot",
      "EPU base stat comparison" not in A.ev('__gearTooltip(GameTooltip, "item:30002:42")'))
A.ex('__worn[5]="item:30001"; __ns.db.worldQoL.specGearTooltips=false')
check("tooltip control disables the calculation",
      "EPU base stat comparison" not in A.ev('__gearTooltip(GameTooltip, "item:30002:42")'))
A.ex(r"""
__ns.db.worldQoL.specGearTooltips = true
local previousInfo, previousStats = GetItemInfo, GetItemStats
local extra = {
  [30100]={loc="INVTYPE_2HWEAPON", class=2, sub=5, dps=38.2, effect="Equip: Increases spell power"},
  [30101]={loc="INVTYPE_2HWEAPON", class=2, sub=5, dps=51.4, effect="Equip: Attack Power against Undead"},
  [30102]={loc="INVTYPE_SHIELD", class=4, sub=6, set=15},
  [30103]={loc="INVTYPE_CHEST", class=4, sub=4, set=15},
  [30104]={loc="INVTYPE_NECK", class=4, sub=0},
  [13408]={loc="INVTYPE_WEAPONMAINHAND", class=2, sub=0, dps=37.5, effect="Chance on hit: Drains health and mana"},
}
local values = {
  [30100]={ITEM_MOD_SPELL_POWER_SHORT=68, ITEM_MOD_CRIT_RATING_SHORT=14},
  [30101]={ITEM_MOD_ATTACK_POWER_SHORT=22},
  [30102]={ITEM_MOD_STAMINA_SHORT=10},
  [30103]={ITEM_MOD_HIT_RATING_SHORT=30},
  [30104]={ITEM_MOD_HIT_RATING_SHORT=70},
  [13408]={},
}
GetItemInfo = function(link)
  local id = __ns.ItemID(link)
  local e = extra[id]
  if not e then return previousInfo(link) end
  local names = {[30100]="Hand of the Zealous", [30101]="Scarlet Bonebreaker", [13408]="Soul Breaker"}
  return names[id] or "Gear", link, 2, 60, 55, "Gear", "", 1, e.loc, "", 0, e.class, e.sub, 2, 0, e.set
end
GetItemStats = function(link) return values[__ns.ItemID(link)] or previousStats(link) end
DPS_TEMPLATE = "(%.1f damage per second)"
C_TooltipInfo = {GetHyperlink=function(link)
  local e = extra[__ns.ItemID(link)] or {}
  local lines = {}
  if e.dps then lines[#lines+1] = {leftText=string.format(DPS_TEMPLATE,e.dps)} end
  if e.effect then lines[#lines+1] = {leftText=e.effect} end
  if e.set then lines[#lines+1] = {leftText="(2) Set: Test set effect."} end
  return {lines=lines}
end}
__worn = {[16]="item:30100"}
function __ret(link)
  for _, row in ipairs(__ns.GearSpecComparisons(link)) do
    if row.spec=="Retribution" then return row end
  end
end
""")
check("Ret sees the exact two-mace stat trade with the target effect flagged",
      A.ev('__ret("item:30101").changes.mainDps') > 13.19
      and A.ev('__ret("item:30101").changes.spell') == -68
      and A.ev('__ret("item:30101").effectReview') is True)
A.ex(r"""
__worn = {[16]="item:30101"}
GetLocale = function() return "enUS" end
DPS_TEMPLATE = nil
C_TooltipInfo.GetInventoryItem = function(_, slot)
  if slot == 16 then return {lines={{rightText="(51.4 damage per second)"}}} end
end
local hyperlink = C_TooltipInfo.GetHyperlink
C_TooltipInfo.GetHyperlink = function(link)
  if link=="item:13408" then
    return {lines={{leftText="(37.5 damage per second)"},{leftText="Chance on hit: Drains health and mana"}}}
  end
  return hyperlink(link)
end
__maceComparison=__ns.GearSpecComparisons("item:13408", {lines={{leftText="Soul Breaker"}}})
""")
check("Soul Breaker uses the DPS line even when the first tooltip payload omits it",
      abs(A.ev('__maceComparison[3].changes.mainDps')+13.9)<.01
      and A.ev('__maceComparison[3].opensOffhand')
      and not A.ev('__maceComparison[3].weaponWeightMissing')
      and not A.ev('__maceComparison[3].weaponDPSUnknown'))
tooltip = A.ev('__gearTooltip(GameTooltip, "item:13408")')
check("the normal hover shows both weapon values and the open off-hand slot",
      "-13.9" in tooltip and "51.4" in tooltip and "37.5" in tooltip
      and "off-hand slot empty" in tooltip and "comparison unavailable" not in tooltip)
check("Ret names the better base-stat weapon and the DPS and AP reasons",
      "Retribution (melee) Keep equipped" in tooltip
      and "Scarlet Bonebreaker leads on stats with +13.9 Weapon DPS and +22.0 AP" in tooltip)
check("Soul Breaker's proc has a separate line while Ret keeps its verdict",
      "Candidate proc: Drains health and mana" in tooltip and "Retribution (melee) Review" not in tooltip)
A.ex('DPS_TEMPLATE="(%.1f damage per second)"; C_TooltipInfo.GetInventoryItem=nil; __worn={[16]="item:30100"}')
A.ex(r"""__meleeScale='( Pawn: v1: "Melee build": Class=Paladin,MeleeDps=5,Ap=1,SpellPower=0.2,CritRating=0.5,HitRating=1 )'
__saved=__ns.SaveGearComparisonProfile("Retribution", __meleeScale, "80")""")
check("imported weights value the weapon and count general spell power once",
      A.ev('__saved') and abs(A.ev('__ret("item:30101").delta') - 67.4) < .01)
A.ex(r"""__ns.SaveGearComparisonProfile("Retribution",
  '( Pawn: v1: "Spell-heavy": Class=Paladin,MeleeDps=0.5,SpellPower=3 )', "")""")
check("a spell-heavy custom scale changes the winner",
      "Hand of the Zealous leads on stats with +68.0 Spell power" in A.ev('__gearTooltip(GameTooltip, "item:30101")'))
A.ex('__ns.SaveGearComparisonProfile("Retribution", __meleeScale, "80"); __worn[17]="item:30102"')
check("two hand swap records removed shield stats and set piece",
      A.ev('__ret("item:30101").offhand') and A.ev('__ret("item:30101").setReview')
      and A.ev('__ret("item:30101").changes.sta') == -10)
A.ex('GetItemSetInfo=function() return "Test Armor Set" end; __worn[5]="item:30103"')
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30101")')
check("losing a two-piece threshold is shown separately from the verdict",
      "Test Armor Set: 2 → 1 pieces" in tooltip and "Lose 2-piece: Test set effect." in tooltip)
A.ex("__worn={[17]='item:30102'}")
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30103")')
check("gaining a two-piece threshold is shown separately from the verdict",
      "Test Armor Set: 1 → 2 pieces" in tooltip and "Gain 2-piece: Test set effect." in tooltip)
A.ex(r"""
__worn={[5]="item:30001"}
__classRows=0
for class in pairs(__ns.GUIDE_SPECS) do
  UnitClass=function() return class, class end
  local rows=__ns.GearSpecComparisons("item:30002:42")
  for _, row in ipairs(rows or {}) do
    if row.contributions and row.candidateName and row.equippedName and not row.review then
      __classRows=__classRows+1
    end
  end
end
UnitClass=function() return "Paladin", "PALADIN" end
""")
check("all 27 current-class specs provide comparable armor stats and reasons",
      A.ev('__classRows')==27)
A.ex('__worn={[5]="item:30001",[2]="item:30104"}')
check("only the first 10 of 30 additional hit rating is credited with 70 of 80 equipped",
      A.ev('__ret("item:30103").hitDelta') == 10)
A.ex(r"""__rejected=__ns.SaveGearComparisonProfile("Retribution",
  '( Pawn: v1: "Other class": Class=Mage,MeleeDps=4 )', "")""")
check("misassigned scales leave existing weights intact",
      A.ev('__rejected') is False and A.ev('__ns.GearComparisonProfile("Retribution").name') == "Melee build")
A.ex("""
__ns.OpenWorldQoLSettings()
for _, widget in ipairs(EPUGuildWorldQoLConfig.pool.used) do
  if widget.text and widget.text:GetText() == "Gear comparison weights" then
    widget:Click()
    break
  end
end
""")
check("settings navigation shows the editor by itself",
      A.ev('EPUGuildGearWeights:IsShown() and not EPUGuildWorldQoLConfig:IsShown()'))
A.ex('__ns.OpenWorldQoLSettings()')
check("returning to settings closes the editor",
      A.ev('EPUGuildWorldQoLConfig:IsShown() and not EPUGuildGearWeights:IsShown()'))
sys.exit(1 if check.failed else 0)
