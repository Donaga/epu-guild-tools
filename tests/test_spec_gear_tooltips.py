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
  [30001] = {"INVTYPE_CHEST",4,1}, [30002] = {"INVTYPE_CHEST",4,1},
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
      "Holy Upgrade" in tooltip and "Protection Upgrade" in tooltip
      and "Retribution Downgrade" in tooltip and "Fury" not in tooltip)
check("linked items get the same breakdown",
      "Holy Upgrade" in A.ev('__gearTooltip(ItemRefTooltip, "item:30002:42")'))
tooltip = A.ev('__gearTooltip(GameTooltip, "item:30005")')
check("each spec compares against its weaker ring",
      "Holy Upgrade +5.0 (Ring 1)" in tooltip and "Retribution Upgrade" in tooltip
      and tooltip.split("Retribution", 1)[1].startswith(" Upgrade +6.0 (Ring 2)"))
check("equipped rings do not show an upgrade over the other ring",
      "Retribution Equipped" in A.ev('__gearTooltip(GameTooltip, "item:30003")'))
check("effect-heavy trinkets do not get numeric predictions",
      "EPU base stat comparison" not in A.ev('__gearTooltip(GameTooltip, "item:30006")'))
A.ex('__worn[5]="item:99999"')
check("uncached equipped stats do not become an empty slot",
      "EPU base stat comparison" not in A.ev('__gearTooltip(GameTooltip, "item:30002:42")'))
A.ex('__worn[5]="item:30001"; __ns.db.worldQoL.specGearTooltips=false')
check("tooltip control disables the calculation",
      "EPU base stat comparison" not in A.ev('__gearTooltip(GameTooltip, "item:30002:42")'))
sys.exit(1 if check.failed else 0)
