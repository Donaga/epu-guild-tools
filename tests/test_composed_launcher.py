"""Composed tools remain discoverable and callable through the actual launcher."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''function __openTool(query,id)
 __ns.ShowToolLauncher();EPUGuildToolLauncher.search:SetText(query)
 for _,b in ipairs(EPUGuildToolLauncher.buttons) do if b:IsShown() and b.toolID==id then b:Click();return true end end
 return false
end''')
check('profiles are discoverable in launcher',A.ev("__openTool('UI profiles','profiles')"))
check('profiles launch actual review window',A.ev('EPUGuildSettingsProfiles and EPUGuildSettingsProfiles:IsShown()'))
check('today is discoverable in launcher',A.ev("__openTool('Today','today')"))
check('today launch actual dashboard',A.ev('EPUGuildToday and EPUGuildToday:IsShown()'))
check('reading settings are discoverable',A.ev("__openTool('Reading text','readability')"))
check('reading settings launch actual preview',A.ev('EPUGuildReadability and EPUGuildReadability:IsShown()'))
check('routing explanation is discoverable',A.ev("__openTool('Why alerts','alertswhy')"))
check('routing explanation opens actual detail',A.ev('__ns.UI.details.kind')=='noticerouting')
A.ex("__ns.SetToolFavorite('profiles',true);__ns.SetToolFavorite('today',true)")
check('new explicit tool IDs participate in bounded favorites',A.ev('__ns.IsToolFavorite("profiles") and __ns.IsToolFavorite("today")'))
check('launcher integration has no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
