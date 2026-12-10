"""Scanner coverage explains unsupported shapes without claiming missing recipes unlearned."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(10)
A.ex("""
GetNumTradeSkills=nil
C_TradeSkillUI={
 GetBaseProfessionInfo=function() return {professionID=164,professionName='Blacksmithing',skillLevel=150} end,
 GetAllRecipeIDs=function() return {1,2,3,4,5,6,7,8,9,10,11} end,
 GetRecipeInfo=function(id) return {learned=id~=8,name='Recipe '..id} end,
 GetRecipeItemLink=function(id) if id==7 then return 'item:30004' end end,
 GetRecipeSchematic=function(id)
  local basic={{quantityRequired=1,reagents={{itemID=2589}}}}
  if id==7 then return nil end
  if id==4 then return {quantityMin=1,quantityMax=1,reagentSlotSchematics=basic} end
  if id==5 then return {outputItemID=30002,quantityMin=1,quantityMax=1,reagentSlotSchematics={{quantityRequired=1,reagents={{itemID=2589},{itemID=2592}}}}} end
  if id==9 then return {outputItemID=30005,quantityMin=1,quantityMax=1,reagentSlotSchematics={{quantityRequired=1,reagents={}}}} end
  if id==6 then return {outputItemID=30003,reagentSlotSchematics=basic} end
  return {outputItemID=id==3 and 30001 or id==10 and 30006 or id==11 and 999999 or 30000,quantityMin=1,quantityMax=id==3 and 3 or 1,reagentSlotSchematics=basic}
 end,
}
__bop={[30006]=true}
__fire('TRADE_SKILL_SHOW');__advance(2)
__stats=__ns.cdb.recipes.Blacksmithing.stats
__scan=__ns.cdb.recipes.Blacksmithing
__priceCalls=0;AHledgerAPI={GetPrice=function() __priceCalls=__priceCalls+1;error('must not read provider') end}
__coverage=__ns.MarketRecipeCoverage({Blacksmithing=150})
__coverageLines=table.concat(__ns.MarketRecipeCoverageLines(__coverage),' / ')
""")
check('modern scan accounts only exposed learned recipe rows',A.ev('__stats.coverageVersion==2 and __stats.total==10 and __stats.priced==4'))
check('proven variable and unknown yields remain separate',A.ev('__stats.variable==1 and __stats.unknown==2'))
check('alternative-choice subset is distinguished from incomplete reagent data',A.ev('__stats.options==2 and __stats.alternatives==1'))
check('service or unresolved no-item outputs are labelled separately',A.ev('__stats.service==1'))
check('coverage preserves definition totals independent of unique outputs',A.ev('__coverage.definitions.total==10 and __coverage.outputs.total==3'))
check('unique output bindings are confirmed tradable BoP or unknown',A.ev('__coverage.outputs.tradable==1 and __coverage.outputs.bop==1 and __coverage.outputs.unknown==1'))
check('saved scan timestamp remains distinct from current price evidence',A.ev('__coverage.professions[1].scanAt==__scan.t'))
check('coverage never calls a price provider',A.ev('__priceCalls')==0)
check('fixed candidate count never claims every candidate is priced or tradable','not necessarily priced or tradable' in A.ev('__coverageLines'))
check('missing recipes are never reported as not learned','whether unscanned recipes are learned' in A.ev('__coverageLines'))
A.ex('__coverage.professions[1].definitionCounts.total=999')
check('coverage returns independent counters without changing scan records',A.ev('__scan==__ns.cdb.recipes.Blacksmithing and __stats.total==10'))
A.ex('__legacyVersion=__stats.coverageVersion;__stats.coverageVersion=nil;__legacy=__ns.MarketRecipeCoverage({Blacksmithing=150})')
check('legacy scan metadata is unknown rather than complete zero counts',A.ev('__legacy.unknownMetadata==1 and not __legacy.professions[1].statsKnown and __legacy.definitions.total==0'))
A.ex('__stats.coverageVersion=__legacyVersion;__new=__ns.MarketRecipeCoverage({Tailoring=100,Blacksmithing=150})')
check('unscanned profession is distinct from unsupported known rows',A.ev('__new.unscanned==1 and __new.selected==2'))
check('unselected obsolete scans are not included',A.ev('__ns.MarketRecipeCoverage({Tailoring=100}).outputs.total')==0)
check('unknown scope is explicit',A.ev('not __ns.MarketRecipeCoverage(nil).scopeKnown'))
check('empty selection never claims no learned recipes','does not mean no recipes are learned' in A.ev('table.concat(__ns.MarketRecipeCoverageLines(__ns.MarketRecipeCoverage({}))," / ")'))
A.ex('__oldTotal=__stats.total;__stats.total=99;__invalid=__ns.MarketRecipeCoverage({Blacksmithing=150});__stats.total=__oldTotal')
check('inconsistent reason totals cannot claim verified coverage',A.ev('not __invalid.professions[1].statsKnown'))
# Real explicit action hook: opening is requested, never claimed scanned.
A.ex("""
__opened=nil
C_SkillInfo={GetSkillLineInfoByID=function(id) if id==164 then return {skillID=164,name='Blacksmithing',rank=150} end end}
C_TradeSkillUI.OpenTradeSkill=function(id) __opened=id end
__requested,__requestMessage=__ns.RequestMarketProfessionScan(164)
""")
check('known profession open request accepts a nil-returning client API',A.ev('__requested and __opened==164') and 'requested' in A.ev('__requestMessage'))
A.ex('__opened=nil;__requested=__ns.RequestMarketProfessionScan(202)')
check('old or undetected profession cannot trigger the open API',A.ev('not __requested and __opened==nil'))
A.ex('InCombatLockdown=function() return true end;__requested=__ns.RequestMarketProfessionScan(164);InCombatLockdown=function() return false end')
check('open action waits until after combat without forcing anything',A.ev('not __requested and __opened==nil'))
A.ex('C_TradeSkillUI.OpenTradeSkill=nil;__requested,__message=__ns.RequestMarketProfessionScan(164)')
check('missing open API gives a real spellbook fallback',A.ev('not __requested') and 'spellbook' in A.ev('__message'))
A.ex("""
C_TradeSkillUI.OpenTradeSkill=function(id) __opened=id;return true end
SlashCmdList.EPUGUILD('market');EPUGuildGatheringMarket.craftTab:Click()
__beforeSearch=__ns.UI.search:GetText()
GameTooltip._lines={};EPUGuildGatheringMarket.openProfession:GetScript('OnEnter')(EPUGuildGatheringMarket.openProfession)
__tips=table.concat(GameTooltip._lines,' / ')
EPUGuildGatheringMarket.openProfession:Click();EPUGuildMenu.rows[1]:Click()
""")
check('existing Open to scan tooltip exposes actionable coverage','fixed-output/fixed-reagent candidates' in A.ev('__tips') and 'Click to choose a detected profession' in A.ev('__tips'))
check('existing Open to scan menu invokes the validated action',A.ev('__opened')==164)
check('coverage hover preserves search',A.ev('__beforeSearch==__ns.UI.search:GetText()'))
# Classic missing APIs must not become proven variable output or zero learned.
B=Client('Chris Baker')
B.ex("""
GetTradeSkillLine=function() return 'Tailoring',100 end
GetNumTradeSkills=function() return 1 end
GetTradeSkillInfo=function() return 'Classic Recipe','optimal' end
GetTradeSkillItemLink=function() return 'item:30000' end
GetTradeSkillNumReagents=nil
__fire('TRADE_SKILL_SHOW');__advance(2)
""")
check('classic missing reagent API counts an unknown scanned row',B.ev('__ns.cdb.recipes.Tailoring.stats.total==1 and __ns.cdb.recipes.Tailoring.stats.unknown==1'))
B.ex("""
GetTradeSkillNumReagents=function() return 1 end
GetTradeSkillReagentInfo=function() return 'Cloth',nil,1 end
GetTradeSkillReagentItemLink=function() return 'item:2589' end
GetTradeSkillNumMade=nil
__fire('TRADE_SKILL_SHOW');__advance(2)
""")
check('missing classic output API stays unknown not variable',B.ev('__ns.cdb.recipes.Tailoring.stats.unknown==1 and __ns.cdb.recipes.Tailoring.stats.variable==nil'))
# Default stubs intentionally reject Craft events, like clients without them.
# Re-register the real scanner in this isolated fixture with those events present.
B.ex('__missingEvents.CRAFT_SHOW=nil;__missingEvents.CRAFT_UPDATE=nil;__ns.handlers.CRAFT_SHOW=nil;__ns.handlers.CRAFT_UPDATE=nil')
B.ex('assert(loadfile("'+ADDON+'/Data.lua"))("EPUGuild",__ns)')
B.ex("""
GetNumCrafts=function() return 2 end
GetCraftDisplaySkillLine=function() return 'Enchanting',100 end
GetCraftInfo=function(i) return 'Craft '..i,nil,'optimal' end
GetCraftItemLink=function(i) if i==2 then return 'item:30001' end end
__fire('CRAFT_SHOW');__advance(2)
__craft=__ns.MarketRecipeCoverage({Enchanting=100})
""")
check('Craft window records service and unsupported item rows honestly',B.ev('__ns.cdb.recipes.Enchanting.stats.total==2 and __ns.cdb.recipes.Enchanting.stats.service==1 and __ns.cdb.recipes.Enchanting.stats.unknown==1'))
check('Craft window coverage does not invent fixed market quotes',B.ev('__craft.professions[1].craftWindow and __craft.outputs.total==0 and not __craft.professions[1].marketScanAvailable'))
A.ex('__ns.PublishRecipes(true)')
check('coverage metadata stays local and does not change shared recipe protocol',A.ev('__ns.G().recipes[__ns.me].profs.Blacksmithing.stats==nil and __ns.G().recipes[__ns.me].profs.Blacksmithing.coverageVersion==nil'))
check('only fully described selected scans mark metadata complete',A.ev('__coverage.completeMetadata and not __new.completeMetadata'))
check('no runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
