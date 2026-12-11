"""Camping catalog coverage and rendered source/ownership boundaries."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A
tick(60)
A.ex("""
function __blueprint(name) for _,bp in ipairs(__ns.CAMPING_BLUEPRINTS) do if bp.name=='Blueprint: '..name then return bp end end end
""")
check('all twelve professions have both blueprint tiers', A.ev("""(function()
 local tiers={} local names={}
 for _,bp in ipairs(__ns.CAMPING_BLUEPRINTS) do
  if names[bp.name] or not bp.boss or not bp.dungeon or not bp.dungeonId or not bp.reviewed then return false end
  names[bp.name]=true;tiers[bp.profession]=tiers[bp.profession] or {};tiers[bp.profession][bp.tier]=true
  if bp.source:find('Endgame') or bp.source:find(' / ') then return false end
 end
 local n=0 for _,t in pairs(tiers) do n=n+1;if not t[2] or not t[3] then return false end end
 return n==12 and #__ns.CAMPING_BLUEPRINTS==26
end)()"""))
check('expert campfire no longer directs players to BRD', A.ev('__blueprint("Expert Campfire").dungeonId=="kroldok_stronghold" and __blueprint("Expert Campfire").skill==200'))
check('greenhouse identifies the actual boss', A.ev('__blueprint("Greenhouse").boss=="Shadetooth"'))
check('corrected learning thresholds distinguish profession exceptions', A.ev('__blueprint("Tanning Rack").skill==125 and __blueprint("Journeyman Campfire").skill==90'))
check('conflicting alternate sources stay explicitly attributed', A.ev('__blueprint("Arcane Salvager").sourceNote:find("disagree")~=nil and __blueprint("Trapper\'s Workbench").sourceNote:find("not independently confirmed")~=nil'))
A.ex('__ns.ToggleMyCampingStation("Blueprint: Master Greenhouse");__ns.ToggleMyCampingStation("Blueprint: Anvil")')
check('incorrect legacy station cannot become a new learned claim', A.ev('#__ns.GetGuildCampingCoverage("Blueprint: Seed Hybridizer")==0 and #__ns.GetGuildCampingCoverage("Blueprint: Master Greenhouse")==1'))
check('unchanged station ownership is retained', A.ev('#__ns.GetGuildCampingCoverage("Blueprint: Anvil")==1'))
A.ex('__ns.OpenLevelingTools("camping")')
check('camping page opens with corrected catalog', A.ev('EPUGuildLevelingWindow:IsShown()'))
print("Camping checks:", check.failed, "failed")
sys.exit(bool(check.failed))
