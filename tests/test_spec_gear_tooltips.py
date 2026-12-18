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
check("different enchants are marked separately from the base recommendation",
      "Enchants differ on this swap" in tooltip)
check("linked items get the same breakdown",
      "Holy Better base stats" in A.ev('__gearTooltip(ItemRefTooltip, "item:30002:42")'))
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30005")')
check("each spec compares against its weaker ring",
      "Holy Better base stats (Ring 1)" in tooltip and "Retribution Better base stats (Ring 2)" in tooltip)
check("equipped rings do not show an upgrade over the other ring",
      "Retribution Equipped" in A.ev('__gearTooltip(GameTooltip, "item:30003")'))
check("effect-only trinkets show a base-stat tie alongside the effect notice",
      "Holy Even on base stats" in A.ev('__gearTooltip(GameTooltip, "item:30006")')
      and "Equip and Use effect details unavailable" in A.ev('__gearTooltip(GameTooltip, "item:30006")'))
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
  [30100]={loc="INVTYPE_2HWEAPON", class=2, sub=5, dps=38.2, speed=3.70, effect="Equip: Increases spell power"},
  [30101]={loc="INVTYPE_2HWEAPON", class=2, sub=5, dps=51.4, speed=3.60, effect="Equip: Attack Power against Undead"},
  [30102]={loc="INVTYPE_SHIELD", class=4, sub=6, set=15},
  [30103]={loc="INVTYPE_CHEST", class=4, sub=4, set=15},
  [30104]={loc="INVTYPE_NECK", class=4, sub=0},
  [30105]={loc="INVTYPE_NECK", class=4, sub=0,
    effect="Equip: Increases healing done by up to 15 and damage done by up to 5 for all magical spells and effects."},
  [30106]={loc="INVTYPE_NECK", class=4, sub=0,
    effect="Equip: Increases damage and healing done by magical spells and effects by up to 15."},
  [13408]={loc="INVTYPE_WEAPONMAINHAND", class=2, sub=0, dps=37.5, effect="Chance on hit: Drains health and mana"},
  [14528]={loc="INVTYPE_SHIELD", class=4, sub=6,
    effect="Equip: Increases healing done by up to 15 and damage done by up to 5 for all magical spells and effects."},
  [18316]={loc="INVTYPE_HOLDABLE", class=4, sub=0,
    effect="Equip: Increases damage and healing done by magical spells and effects by up to 15."},
}
local values = {
  [30100]={ITEM_MOD_SPELL_POWER_SHORT=68, ITEM_MOD_CRIT_RATING_SHORT=14},
  [30101]={ITEM_MOD_ATTACK_POWER_SHORT=22},
  [30102]={ITEM_MOD_STAMINA_SHORT=10},
  [30103]={ITEM_MOD_HIT_RATING_SHORT=30},
  [30104]={ITEM_MOD_HIT_RATING_SHORT=70},
  [30105]={RESISTANCE5_NAME=7, ITEM_MOD_SHADOW_DAMAGE_DONE_SHORT=3, ITEM_MOD_POWER_REGEN0_SHORT=4},
  [30106]={ITEM_MOD_SPELL_POWER_SHORT=15},
  [13408]={},
  [14528]={ITEM_MOD_INTELLECT_SHORT=12, ITEM_MOD_STAMINA_SHORT=7, RESISTANCE0_NAME=2121, ITEM_MOD_SPELL_DAMAGE_DONE_SHORT=5},
  [18316]={ITEM_MOD_INTELLECT_SHORT=9, ITEM_MOD_CRIT_RATING_SHORT=7, ITEM_MOD_SPELL_POWER_SHORT=15},
}
GetItemInfo = function(link)
  local id = __ns.ItemID(link)
  local e = extra[id]
  if not e then return previousInfo(link) end
  local names = {[30100]="Hand of the Zealous", [30101]="Scarlet Bonebreaker", [13408]="Soul Breaker",
    [14528]="Rattlecage Buckler", [18316]="Obsidian Bauble"}
  return names[id] or "Gear", link, 2, 60, 55, "Gear", "", 1, e.loc, "", 0, e.class, e.sub, 2, 0, e.set
end
GetItemStats = function(link) return values[__ns.ItemID(link)] or previousStats(link) end
DPS_TEMPLATE = "(%.1f damage per second)"
C_TooltipInfo = {GetHyperlink=function(link)
  local e = extra[__ns.ItemID(link)] or {}
  local lines = {}
  if e.dps then lines[#lines+1] = {leftText=string.format(DPS_TEMPLATE or "(%.1f damage per second)",e.dps)} end
  if e.speed then lines[#lines+1] = {rightText=string.format("Speed %.2f", e.speed)} end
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
check("conditional attack power has its own line even when equipped tooltip data only gives DPS",
      "Equipped · Equip: Attack Power against Undead" in tooltip
      and "Equip and Use effect details unavailable" not in tooltip)
tooltip_with_maces = A.ev('__gearTooltip(GameTooltip, "item:30100")')
check("the reported two-mace comparison keeps Scarlet Bonebreaker and labels its Undead effect",
      "Retribution (melee) Keep equipped" in tooltip_with_maces
      and "Scarlet Bonebreaker leads on stats with +13.2 Weapon DPS and +22.0 AP" in tooltip_with_maces
      and "Equipped · Equip: Attack Power against Undead" in tooltip_with_maces)
check("Soul Breaker's proc has a separate line while Ret keeps its verdict",
      "Candidate proc: Drains health and mana" in tooltip and "Retribution (melee) Review" not in tooltip)
A.ex('DPS_TEMPLATE="(%.1f damage per second)"; C_TooltipInfo.GetInventoryItem=nil; __worn={[16]="item:30100"}')
A.ex('__worn={[17]="item:14528"}')
healer_tooltip = A.ev('__gearTooltip(GameTooltip, "item:18316")')
check("Holy keeps the Buckler and shows that both off-hands give 15 healing",
      "Holy Keep equipped (Off hand)" in healer_tooltip
      and "Healing bonus 15 → 15 (unchanged)" in healer_tooltip
      and "Rattlecage Buckler leads on stats with +3.0 Intellect" in healer_tooltip)
check("the Bauble gains damage without gaining healing; the shared API bonus is counted once",
      A.ev('__ret("item:18316").changes.heal') == 0
      and A.ev('__ret("item:18316").changes.spell') == 10
      and A.ev('__ret("item:18316").changes.crit') == 7)
A.ex('__worn={[16]="item:30100"}')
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
A.ex(r"""
local roles = {PALADIN="Holy", DRUID="Restoration", PRIEST="Holy", SHAMAN="Restoration"}
__checkedClassSpecs, __checkedHealers=0,0
__worn={[2]="item:30105"}
for class, healer in pairs(roles) do
  UnitClass=function() return class, class end
  local rows=__ns.GearSpecComparisons("item:30106")
  for _, row in ipairs(rows) do
    assert(row.healingBefore==15 and row.healingAfter==15 and row.spellBefore==5 and row.spellAfter==15)
    if row.spec == healer or class == "PRIEST" and row.spec == "Discipline" then
      assert(not row.contributions.spell and not row.contributions.heal)
      __checkedHealers=__checkedHealers+1
    end
    __checkedClassSpecs=__checkedClassSpecs+1
  end
end
for class in pairs(__ns.GUIDE_SPECS) do
  if not roles[class] then
    UnitClass=function() return class, class end
    for _, row in ipairs(__ns.GearSpecComparisons("item:30106")) do
      assert(row.changes.heal==0 and row.changes.spell==10)
      __checkedClassSpecs=__checkedClassSpecs+1
    end
  end
end
UnitClass=function() return "Paladin", "PALADIN" end
""")
check("all specs see separate healing and damage, and all five healer profiles exclude pure damage by default",
      A.ev('__checkedClassSpecs') == 27 and A.ev('__checkedHealers') == 5)
A.ex('__savedShift=IsShiftKeyDown; IsShiftKeyDown=function() return true end; __ns.SaveGearComparisonProfile("Retribution", "", "")')
detail = A.ev('__gearTooltip(GameTooltip, "item:30106")')
check("spell totals and less common API stats are all visible in the comparison",
      "Healing bonus 15 → 15 (unchanged)" in detail and "Spell damage 5 → 15 (+10)" in detail
      and "-7.0 Shadow resistance" in detail and "-3.0 Shadow spell damage" in detail and "-4.0 MP5" in detail)
check("the detailed view exposes weighted gains and losses behind the recommendation",
      "Holy score -6.0 pts (MP5 -6.0)" in detail
      and "Retribution score +3.5 pts (Spell damage +3.5)" in detail)
A.ex(r"""
__worn={[16]="item:30101"}
__defaultSpeedRow=__ret("item:30100")
__speedScaleSaved=__ns.SaveGearComparisonProfile("Retribution",
  '( Pawn: v1: "Speed comparison": Class=Paladin,MeleeDps=1,MainHandSpeed=150,SpeedBaseline=3 )', "")
__weightedSpeedRow=__ret("item:30100")
""")
check("the normal scale shows swing time without applying a universal speed bonus",
      A.ev('__defaultSpeedRow.delta') < 0 and A.ev('__defaultSpeedRow.equippedSpeed') == 3.6
      and A.ev('__defaultSpeedRow.candidateSpeed') == 3.7
      and A.ev('__defaultSpeedRow.contributions.mainSpeed') is None)
check("an explicit speed scale can change the recommendation with the expected arithmetic",
      A.ev('__speedScaleSaved') and abs(A.ev('__weightedSpeedRow.delta') - 1.8) < .01
      and abs(A.ev('__weightedSpeedRow.contributions.mainSpeed.points') - 15) < .01)
weapon_tooltip = A.ev('__gearTooltip(GameTooltip, "item:30100")')
check("weapon detail shows swing time and derived average base damage",
      "Weapon speed 3.60 → 3.70 s" in weapon_tooltip and "Avg. base damage per swing ≈ 185.0 → 141.3" in weapon_tooltip)
A.ex(r"""
local get = C_TooltipInfo.GetHyperlink
C_TooltipInfo.GetHyperlink=function(link)
  if link=="item:30100" then return {lines={{leftText="(38.2 damage per second)"}}} end
  return get(link)
end
__unknownSpeedRow=__ret("item:30100")
C_TooltipInfo.GetHyperlink=get
__ns.SaveGearComparisonProfile("Retribution", __meleeScale, "80")
__worn={[5]="item:30001"}
""")
check("missing speed makes a speed-weighted comparison incomplete",
      A.ev('__unknownSpeedRow.speedUnknown and __unknownSpeedRow.review'))
A.ex('IsShiftKeyDown=__savedShift')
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
# Reference results use real item IDs and the active client talent loadout.
A.ex(r"""
local priorInfo, priorStats = GetItemInfo, GetItemStats
local referenceItems = {
  [276397]={"Hand of the Zealous", "INVTYPE_2HWEAPON", 2, 5},
  [276403]={"Scarlet Bonebreaker", "INVTYPE_2HWEAPON", 2, 5},
  [647]={"Destiny", "INVTYPE_2HWEAPON", 2, 8},
  [226969]={"Soulforge Spaulders", "INVTYPE_SHOULDER", 4, 4, 1673},
  [226971]={"Soulforge Belt", "INVTYPE_WAIST", 4, 4, 1673},
  [226973]={"Soulforge Breastplate", "INVTYPE_CHEST", 4, 4, 1673},
  [226974]={"Soulforge Warboots", "INVTYPE_FEET", 4, 4, 1673},
  [12927]={"Truestrike Shoulders", "INVTYPE_SHOULDER", 4, 3},
  [16725]={"Lightforge Boots", "INVTYPE_FEET", 4, 4, 188},
  [16727]={"Lightforge Helm", "INVTYPE_HEAD", 4, 4, 188},
  [16728]={"Lightforge Legplates", "INVTYPE_LEGS", 4, 4, 188},
  [13967]={"Windreaver Greaves", "INVTYPE_FEET", 4, 3},
  [11815]={"Hand of Justice", "INVTYPE_TRINKET", 4, 0},
  [22321]={"Heart of Wyrmthalak", "INVTYPE_TRINKET", 4, 0},
  [19289]={"Darkmoon Card: Maelstrom", "INVTYPE_TRINKET", 4, 0},
  [280206]={"Abysswalker Greathammer", "INVTYPE_2HWEAPON", 2, 5},
  [279910]={"Beastslayer's Trident", "INVTYPE_2HWEAPON", 2, 6},
}
GetItemInfo = function(link)
  local info=referenceItems[__ns.ItemID(link)]
  if not info then return priorInfo(link) end
  return info[1],link,3,60,55,"Gear","",1,info[2],"",0,info[3],info[4],2,0,info[5]
end
GetItemStats = function(link) if referenceItems[__ns.ItemID(link)] then return {} end return priorStats(link) end
local priorTooltip=C_TooltipInfo.GetHyperlink
C_TooltipInfo.GetHyperlink=function(link)
  if referenceItems[__ns.ItemID(link)] then
    return {lines={{leftText="(51.4 damage per second)",rightText="Speed 3.60"}}}
  end
  return priorTooltip(link)
end
__talentGroup=1
C_SpecializationInfo={
  GetActiveSpecGroup=function() return __talentGroup end,
  GetCombatConfigIDForSpecGroup=function(i) return i+100 end,
}
C_Traits={
  GetConfigInfo=function() return {treeIDs={17}} end,
  GetGroupDisplayInfoByTreeID=function() return {
    {groupID=1,displayName="Holy"}, {groupID=2,displayName="Protection"}, {groupID=3,displayName="Retribution"},
  } end,
  GetGroupCurrencyInfo=function(config)
    local spent=config==101 and {10,0,41} or config==102 and {10,41,0} or config==104 and {41,10,0} or {0,25,25}
    return {
      {traitNodeGroupID=2,currencyInfos={{spent=spent[2]}}},
      {traitNodeGroupID=3,currencyInfos={{spent=spent[3]}}},
      {traitNodeGroupID=1,currencyInfos={{spent=spent[1]}}},
    }
  end,
}
__worn={[16]="item:276403"}
""")
check("the reference catalog has healer, ranged, melee and tank profiles",
      A.ev('__ns.WoWSimsGear.profiles["PALADIN:Holy"].metric') == "hps"
      and A.ev('__ns.WoWSimsGear.profiles["PRIEST:Holy"].metric') == "hps"
      and A.ev('__ns.WoWSimsGear.profiles["PRIEST:Discipline"].metric') == "hps"
      and A.ev('__ns.WoWSimsGear.profiles["HUNTER:Survival"].metric') == "dps"
      and A.ev('__ns.WoWSimsGear.profiles["WARLOCK:Affliction"].metric') == "dps"
      and A.ev('__ns.WoWSimsGear.profiles["PALADIN:Protection"].metric') == "tps"
      and A.ev('__ns.WoWSimsGear.iterations') == 2400)
check("the active spec leads and exact covered pairs read the measured DPS difference",
      A.ev('__ns.GearSpecComparisons("item:276397")[1].active')
      and A.ev('__ns.GearSpecComparisons("item:276397")[1].spec') == "Retribution"
      and abs(A.ev('__ret("item:276397").reference.delta') - A.ev(
          '__ns.WoWSimsGear.profiles["PALADIN:Retribution"].groups[3].items[276397][1]'
          '-__ns.WoWSimsGear.profiles["PALADIN:Retribution"].groups[3].items[276403][1]')) < .0001
      and "WoWSims reference" in A.ev('__gearTooltip(GameTooltip, "item:276397")'))
A.ex('__talentGroup=2')
check("switching talent loadouts moves Protection to the top on the next comparison",
      A.ev('__ns.GearSpecComparisons("item:276397")[1].spec') == "Protection")
A.ex('__talentGroup=3')
check("a tied talent loadout keeps the spec list without an active marker",
      A.ev('__ns.GearActiveSpec()') is None)
A.ex('__gearLevel=59')
check("eligible Ret gear before level 60 shows a clearly labeled endgame preview",
      A.ev('__ret("item:276397").referencePreview and __ret("item:276397").reference ~= nil')
      and "WoWSims level 60 preview" in A.ev('__gearTooltip(GameTooltip, "item:276397")'))
A.ex('__gearLevel=60; __worn[16]=nil')
check("an unmeasured empty slot falls back to the base comparison",
      A.ev('__ret("item:276397").reference') is None)
A.ex('__worn={[3]="item:12927",[6]="item:226971",[5]="item:226973",[8]="item:226974"}')
check("the set comparison uses the reference scenario for the player's 3 → 4 pieces",
      A.ev('__ret("item:226969").reference.setBefore') == 3
      and A.ev('__ret("item:226969").reference.setAfter') == 4
      and "Modeled" in A.ev('__gearTooltip(GameTooltip, "item:226969")'))
A.ex('__worn[8]=nil')
check("a set count outside the measured scenarios keeps its separate set notice",
      A.ev('__ret("item:226969").reference') is None
      and A.ev('__ret("item:226969").setReview'))
A.ex('__talentGroup=4; __worn={[17]="item:14528"}')
holy = A.ev('__ns.GearSpecComparisons("item:18316")[1]')
check("Holy is detected from the current build and models the observed off-hand swap",
      holy['active'] and holy['spec'] == 'Holy' and holy['reference']['metric'] == 'hps'
      and abs(holy['reference']['delta']) < 5 and holy['reference']['close'])
healing = A.ev('__gearTooltip(GameTooltip, "item:18316")')
check("the healing tooltip reports HPS and out-of-mana time alongside separate raw healing stats",
      "HPS" in healing and "10-player raid healing" in healing and "out of mana" in healing
      and "Healing bonus 15 → 15 (unchanged)" in healing)
check("all specs except Restoration Druid have a verified reference profile",
      A.ev(r"""(function()
        local count = 0
        for class, specs in pairs(__ns.GUIDE_SPECS) do
          for _, spec in ipairs(specs) do
            local profile = __ns.WoWSimsGear.profiles[class .. ":" .. spec]
            if profile then count = count + 1
            elseif class ~= "DRUID" or spec ~= "Restoration" then return false end
          end
        end
        return count == 26
      end)()""")
      and A.ev('__ns.WoWSimsGear.profiles["SHAMAN:Restoration"].metric') == "hps"
      and A.ev('__ns.WoWSimsGear.profiles["SHAMAN:Restoration"].label') == "Chain Heal")
A.ex('__talentGroup=1; GetItemSetInfo=function() return nil end; __worn={[1]="item:16727",[7]="item:16728",[8]="item:13967"}')
lightforge = A.ev('__ret("item:16725").reference')
check("the exact Windreaver to Lightforge swap models the 2-to-3-piece threshold",
      lightforge['setName'] == 'Lightforge Armor' and lightforge['setBefore'] == 2 and lightforge['setAfter'] == 3
      and "Modeled Lightforge Armor: 2 → 3 pieces" in A.ev('__gearTooltip(GameTooltip, "item:16725")'))
A.ex('__worn[7]=nil')
check("a different Lightforge count does not borrow the three-piece simulation",
      A.ev('__ret("item:16725").reference') is None)
A.ex('__worn={[13]="item:11815",[14]="item:19289"}')
proc_tip = A.ev('__gearTooltip(GameTooltip, "item:22321")')
check("the Ret trinket estimate names the observed candidate effect and the observed equipped effect",
      "Simulated candidate proc: Wyrmthalak: Flame Lash" in proc_tip
      and ("Simulated equipped proc: Hand of Justice: extra attack" in proc_tip
           or "Simulated equipped proc: Maelstrom: Lightning Strike" in proc_tip))
A.ex('__worn={[16]="item:647"}')
weapon_proc_tip = A.ev('__gearTooltip(GameTooltip, "item:280206")')
check("the expanded weapon swap includes the observed procs from both weapons",
      "Simulated candidate proc: Abysswalker: Light in the Dark" in weapon_proc_tip
      and "Simulated equipped proc: Destiny: Strength proc" in weapon_proc_tip)
A.ex(r"""
__worn={[16]="item:276403"}
local playerLevel=UnitLevel
UnitLevel=function(unit) return unit=="target" and __enemyLevel or playerLevel(unit) end
__enemyLevel=63
UnitExists=function(unit) return unit=="target" and __enemyID ~= nil end
UnitCanAttack=function() return true end
UnitCreatureType=function() return __enemyLocalizedName, __enemyID end
UnitIsPlayer=function() return false end
CR_HIT_MELEE=6
GetCombatRatingBonus=function(id) assert(id==6); return __gearHit end
GetHitModifier=function() return __talentHit end
__gearHit=2; __talentHit=1; __enemyLocalizedName="Bête"; __enemyID=1
""")
beast = A.ev('__ret("item:279910").reference')
check("live melee hit uses rating plus modifiers and recognizes localized Beast IDs",
      beast['liveTarget'] == 'Beast' and beast['hitBefore'] == 3 and abs(beast['hitAfter'] - 4.6) < .001
      and beast['delta'] > 0)
check("the tooltip exposes the real hit change and the target model",
      "Your melee hit 3.0% → 4.6%" in A.ev('__gearTooltip(GameTooltip, "item:279910")')
      and "WoWSims vs Beast" in A.ev('__gearTooltip(GameTooltip, "item:279910")'))
A.ex('__gearHit=8; __enemyID=6; __enemyLocalizedName="Mort-vivant"; __enemyLevel=-1')
undead = A.ev('__ret("item:279910").reference')
check("a skull Undead target uses the boss row and favors Bonebreaker at high hit",
      undead['liveTarget']=='Undead' and undead['modelLevel']==63 and undead['delta'] < 0)
A.ex('__worn[16]="item:279910"; __gearHit=9.6')
reverse = A.ev('__ret("item:276403").reference')
check("reversing the swap keeps the same hit and target scenario",
      abs(reverse['delta'] + undead['delta']) < .001 and abs(reverse['hitAfter'] - 9) < .001)
A.ex('__enemyID=nil')
check("without a hostile target the matchup retains the generic reference",
      A.ev('__ret("item:276403").missingReferenceContext')
      and A.ev('__ret("item:276403").reference.liveTarget') is None)
A.ex('__enemyID=1; __hiddenHit={}; __savedSecret=issecretvalue; issecretvalue=function(v) return v==__hiddenHit end; GetHitModifier=function() return __hiddenHit end')
check("protected hit values fall back without doing arithmetic on them",
      A.ev('__ret("item:276403").missingReferenceContext') and A.ev('__ret("item:276403").reference.liveTarget') is None)
A.ex('issecretvalue=__savedSecret; GetHitModifier=function() return __talentHit end')
sys.exit(1 if check.failed else 0)
