"""D07 route controls: sampled geometry, not live terrain or node evidence."""
from simcore import *
A = Client('Chris Baker')
A.ex("""
__x, __y, __map = .1, .2, 37
local hbd = {GetPlayerZonePosition=function() return __x,__y,__map end,
 GetZoneSize=function() return 1000,2000 end}
LibStub=function() return hbd end
GetPlayerFacing=function() return 0 end
GatherMate2=nil
__ns.HERB_SPOTS[37]={[2447]={{.2,.2},{.25,.22},{.5,.2},{.9,.2}}}
__ns.Print=function(text) __said=text end
function start() __ns.GatheringRouteCommand('start',2447) end
function tickRoute() EPUGuildRouteArrow:GetScript('OnUpdate')(EPUGuildRouteArrow,1) end
function title() return EPUGuildRouteArrow.title:GetText() end
start()
""")
check('standalone route offers reachable controls', A.ev("EPUGuildRouteArrow:IsShown() and EPUGuildRouteArrow.skip:GetText()=='Skip' and title():find('100 yd',1,true)~=nil"))
A.ex('EPUGuildRouteArrow.avoid:Click()')
check('avoid excludes target and nearby region without stopping', A.ev("EPUGuildRouteArrow:IsShown() and title():find('400 yd',1,true)~=nil"))
check('avoid explains straight-line limitation', A.ev("__said:find('does not plan a path',1,true)~=nil"))
A.ex('__x=.85; EPUGuildRouteArrow.rejoin:Click()')
check('rejoin selects nearest remaining point without consuming old target', A.ev("title():find('50 yd',1,true)~=nil"))
A.ex('EPUGuildRouteArrow.skip:Click()')
check('skip does not reselect skipped point', A.ev("title():find('350 yd',1,true)~=nil"))
A.ex('EPUGuildRouteArrow.avoid:Click(); tickRoute()')
check('all remaining avoided pauses with clear recovery', A.ev("EPUGuildRouteArrow:IsShown() and title()=='Remaining spots are avoided' and not EPUGuildRouteArrow.arrow:IsShown()"))
A.ex('EPUGuildRouteArrow.clearavoids:Click()')
check('clear avoids restores excluded spots but not skipped spots', A.ev("title():find('350 yd',1,true)~=nil"))
A.ex("SlashCmdList.EPUGUILD('route stop'); start()")
check('new pass clears skips and avoids', A.ev("title():find('50 yd',1,true)~=nil"))
A.ex('__advance(31); tickRoute()')
check('stationary player gets honest no-progress advice', A.ev("EPUGuildRouteArrow.advice:GetText():find('No closer for 30s',1,true)~=nil"))
A.ex('__x=.87; tickRoute()')
check('meaningful approach clears advice', A.ev("EPUGuildRouteArrow.advice:GetText():find('terrain and live nodes unknown',1,true)~=nil"))
A.ex('__map=nil; __advance(31); tickRoute(); EPUGuildRouteArrow.skip:Click()')
check('unknown position refuses skip and clears progress evidence', A.ev("title()=='Waiting for player position' and __said:find('known coordinates',1,true)~=nil"))
A.ex('__map=37; tickRoute()')
check('position recovery starts fresh progress window and retains target', A.ev("title():find('30 yd',1,true)~=nil and not EPUGuildRouteArrow.advice:GetText():find('No closer',1,true)"))
A.ex('__x=.9; tickRoute()')
check('arrival advances without harvesting claim', A.ev("title():find('400 yd',1,true)~=nil"))
A.ex("SlashCmdList.EPUGUILD('route next')")
check('legacy next remains a skip alias', A.ev("title():find('651 yd',1,true)~=nil"))
A.ex('__map=42; tickRoute()')
check('zone exit ends route', not A.ev('EPUGuildRouteArrow:IsShown()'))
A.ex("__map=37; __x=.1; __ns.HERB_SPOTS[37]={[2447]={{.2,.2}}}; start(); EPUGuildRouteArrow.skip:Click()")
check('last skip ends pass with no harvest claim', A.ev("not EPUGuildRouteArrow:IsShown() and __said:find('does not confirm',1,true)~=nil"))
check('route controls never save avoid regions or alter recorded catalogue', A.ev("__ns.cdb.avoids==nil and #__ns.HERB_SPOTS[37][2447]==1"))
A.ex("__ns.HERB_SPOTS[37]={[2447]={{.2,.2},{.2,.26}}}; start(); EPUGuildRouteArrow.avoid:Click()")
check('avoid radius scales y by map height rather than width', A.ev("title():find('156 yd',1,true)~=nil"))
A.ex('GetPlayerFacing=function() return nil end; tickRoute(); __advance(31); GetPlayerFacing=function() return 0 end; tickRoute()')
check('unknown facing also resets no-progress evidence', A.ev("not EPUGuildRouteArrow.advice:GetText():find('No closer',1,true)"))
A.ex('EPUGuildRouteArrow.avoid:Click(); EPUGuildRouteArrow.skip:Click()')
check('skip while all avoided keeps recovery available', A.ev("EPUGuildRouteArrow:IsShown() and __said:find('clear avoids',1,true)~=nil"))
A.ex('EPUGuildRouteArrow.stop:Click(); EPUGuildRouteArrow.rejoin:Click()')
check('inactive rejoin asks for a route', A.ev("__said=='Start a route first.'"))
check('no runtime errors', (A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
