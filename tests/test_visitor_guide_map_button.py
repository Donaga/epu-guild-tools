"""The guide button belongs to the map canvas, clear of the quest log."""
from simcore import *

A = Client("Chris Baker")
A.ex(r"""
WorldMapFrame = NewMock()
function WorldMapFrame:Hide()
  local wasShown = self:IsShown()
  self._shown = false
  local onHide = self:GetScript("OnHide")
  if wasShown and onHide then onHide(self) end
end
WorldMapFrame.ScrollContainer = NewMock()
WorldMapFrame.QuestLog = NewMock()
InCombatLockdown = function() return __inCombat end
local button = __ns.InterfaceButton
__ns.InterfaceButton = function(parent, label, width, height, ...)
  local frame = button(parent, label, width, height, ...)
  if label == "Visitor's Guide" then
    __guideButton = frame
    frame.ClearAllPoints = function(self) self.anchor = nil end
    frame.SetPoint = function(self, ...)
      self.anchor = {...}
      self.anchors = (self.anchors or 0) + 1
    end
    frame.GetPoint = function(self) if self.anchor then return unpack(self.anchor) end end
  end
  return frame
end
__fire("ADDON_LOADED", "Blizzard_WorldMap")
WorldMapFrame:Show()
""")
check("the button is placed inside the map canvas away from the quest header",
      A.ev('__guideButton.anchor[1] == "BOTTOMLEFT"'
           ' and __guideButton.anchor[2] == WorldMapFrame.ScrollContainer'
           ' and __guideButton.anchor[3] == "BOTTOMLEFT" and __guideButton:IsShown()'))
A.ex('__inCombat=true; __anchorCount=__guideButton.anchors; WorldMapFrame:Hide()')
check("closing the map in combat hides the button", not A.ev('__guideButton:IsShown()'))
A.ex('WorldMapFrame:Show()')
check("reopening the map in combat retains the safe anchor",
      A.ev('__guideButton:IsShown() and __guideButton.anchors == __anchorCount'))
A.ex('__inCombat=false; WorldMapFrame:Hide(); WorldMapFrame.ScrollContainer=false; WorldMapFrame:Show()')
check("maps without a dedicated canvas use the map frame's lower left",
      A.ev('__guideButton.anchor[1] == "BOTTOMLEFT" and __guideButton.anchor[2] == WorldMapFrame'))
sys.exit(1 if check.failed else 0)
