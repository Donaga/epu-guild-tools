"""EPU route text review: synthetic personal points, no provider databases."""
from simcore import *
A=Client('Chris Baker')
A.ex("""
__map=37; WOW_PROJECT_ID=2
GetBuildInfo=function() return 'fixture','fixture','fixture',16001 end
local hbd={GetPlayerZonePosition=function() return .1,.2,__map end,GetZoneSize=function() return 1000,2000 end}
LibStub=function() return hbd end
C_Map={}
C_Map.GetMapInfo=function(map) if map==37 then return {name='Fixture zone',mapType=3} end end
__ns.cdb.herbSpots={[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}}
__providerReads=0
GatherMate2={GetNodesForZone=function() __providerReads=__providerReads+1; error('do not read') end}
__wire,__reason=__ns.ExportPersonalEpuRoute(2447)
__review=__ns.ReviewEpuRouteText(__wire)
""")
check('own points roundtrip with explicit unknown provenance',A.ev('__review and #__review.points==3 and __review.item==2447 and __review.sourceAge=="unknown" and __review.mapRevision=="unknown" and __review.dataRevision=="unknown" and not __review.sourceVerified'))
check('no optional provider database is queried',A.ev('__providerReads==0'))
check('wire contains only numeric coordinates and fixed context',A.ev('__wire:find("EPUROUTE:1:UiMapID:2:16001:37:unknown:unknown:unknown:personal-recordings:2447:3:none",1,true)==1 and not __wire:find("Chris",1,true)'))
A.ex('__review.points[1].x=.99')
check('review owns its coordinates without editing personal store',A.ev('__ns.cdb.herbSpots[37][2447][1][1]==.2'))
for label,expr in [
 ('version','__wire:gsub("EPUROUTE:1:","EPUROUTE:2:")'),
 ('namespace','__wire:gsub("UiMapID","legacyMap")'),
 ('map revision','__wire:gsub(":unknown:",":2026:",1)'),
 ('source provenance','__wire:gsub("personal%-recordings","gathermate")'),
 ('avoids','__wire:gsub(":none",":circles")'),
 ('unknown trailing avoid block',r'__wire.."\nAVOID:20000,20000,100"'),
 ('negative coordinate','__wire:gsub("20000,20000","-1,20000")'),
 ('coordinate above range','__wire:gsub("20000,20000","100001,20000")'),
 ('exponential coordinate','__wire:gsub("20000,20000","2e4,20000")'),
 ('duplicate coordinate','__wire:gsub("50000,20000","20000,20000")'),
 ('wrong count','__wire:gsub(":3:none",":4:none")'),
 ('excessive count','__wire:gsub(":3:none",":201:none")'),
 ('wrong project','__wire:gsub("UiMapID:2:","UiMapID:1:")'),
 ('wrong interface','__wire:gsub(":16001:",":16002:")'),
 ('wrong zone','__wire:gsub(":37:",":38:")'),
 ('markup','__wire.."|Hplayer:PRIVATE|h"'),
 ('oversize','string.rep("x",4097)'),
 ('executable text','"return loadstring(123)"'),
]:
    # Parenthesize gsub to avoid forwarding its second return.
    check('reject '+label,A.ev('(__ns.ReviewEpuRouteText(('+expr+')))==nil'))
A.ex(r'__crlf=__wire:gsub("\n","\r\n").."\r\n"')
check('clipboard CRLF and one trailing newline accepted',A.ev('__ns.ReviewEpuRouteText(__crlf)~=nil'))
A.ex('__ns.cdb.herbSpots[37][2447][1][1]=math.huge; __bad=__ns.ExportPersonalEpuRoute(2447); __ns.cdb.herbSpots[37][2447][1][1]=.2')
check('invalid personal points fail whole export',A.ev('__bad==nil'))
A.ex('__ns.cdb.herbSpots[37][2447][4]={.2,.2}; __bad=__ns.ExportPersonalEpuRoute(2447); __ns.cdb.herbSpots[37][2447][4]=nil')
check('duplicate quantized personal points never silently discarded',A.ev('__bad==nil'))
A.ex('__before=issecretvalue; issecretvalue=function(v) return v==__wire end; __bad=__ns.ReviewEpuRouteText(__wire); issecretvalue=__before')
check('secret pasted string rejected',A.ev('__bad==nil'))
A.ex('C_Map.GetMapInfo=function() return {name="Continent",mapType=2} end; __bad=__ns.ReviewEpuRouteText(__wire); C_Map.GetMapInfo=function() return {name="Fixture",mapType=3} end')
check('non-zone map rejected',A.ev('__bad==nil'))
A.ex("SlashCmdList.EPUGUILD('routexchange 2447')")
check('actual slash opens empty independent UI without exporting',A.ev('EPUGuildRouteExchange:IsShown() and EPUGuildRouteExchange.input:GetText()=="" and EPUGuildRouteExchange.snapshot==nil'))
A.ex('EPUGuildRouteExchange.export:Click(); EPUGuildRouteExchange.review:Click()')
check('actual export and review controls display bounded points',A.ev('EPUGuildRouteExchange.snapshot and #EPUGuildRouteExchange.snapshot.points==3 and EPUGuildRouteExchange.result:GetText():find("not a travel plan",1,true)'))
A.ex('EPUGuildRouteExchange.input:SetText(__wire.."BAD"); EPUGuildRouteExchange.review:Click()')
check('editing or invalid import clears stale snapshot',A.ev('EPUGuildRouteExchange.snapshot==nil'))
A.ex('__map=38; EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click(); __map=37')
check('review rechecks current map on explicit action',A.ev('EPUGuildRouteExchange.snapshot==nil'))
A.ex('EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click(); EPUGuildRouteExchange:GetScript("OnHide")(EPUGuildRouteExchange)')
check('closing clears import and personal export text from window',A.ev('EPUGuildRouteExchange.snapshot==nil and EPUGuildRouteExchange.input:GetText()==""'))
A.ex("""
GatherMate2=nil
GetPlayerFacing=function() return 0 end
__ns.HERB_SPOTS[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}
__ns.GatheringRouteCommand('start',2447)
EPUGuildRouteArrow.avoid:Click(); EPUGuildRouteArrow.skip:Click()
__ns.GatheringSessionStart(2447,37); __ns.GatheringSessionUnits(2)
__oldTitle=EPUGuildRouteArrow.title:GetText(); __oldProgress=EPUGuildRouteArrow.progress:GetText()
__ns.ShowEpuRouteExchange(2447); EPUGuildRouteExchange.export:Click(); EPUGuildRouteExchange.review:Click()
""")
check('active route target avoids and skips unchanged by review',A.ev('EPUGuildRouteArrow:IsShown() and EPUGuildRouteArrow.title:GetText()==__oldTitle and EPUGuildRouteArrow.progress:GetText()==__oldProgress'))
check('review never modifies personal point catalogue',A.ev('#__ns.cdb.herbSpots[37][2447]==3 and __ns.cdb.routeExchange==nil'))
check('measured session stays active with the same reports and units',A.ev('(function() local s=__ns.GatheringSessionSummary(); return s.active and s.units==2 and s.reports==1 end)()'))
A.ex("SlashCmdList.EPUGUILD('route stop')")
check('existing route slash remains chained',A.ev('not EPUGuildRouteArrow:IsShown()'))
A.ex('__saved=__ns.cdb.herbSpots[37][2447]; __ns.cdb.herbSpots[37][2447]={}; for i=1,200 do __ns.cdb.herbSpots[37][2447][i]={i/200,0} end; __max=__ns.ExportPersonalEpuRoute(2447); __maxReview=__ns.ReviewEpuRouteText(__max)')
check('200 points including coordinate endpoints roundtrip',A.ev('__maxReview and #__maxReview.points==200 and __maxReview.points[200].x==1 and __maxReview.points[1].y==0'))
A.ex('__ns.cdb.herbSpots[37][2447][201]={0,.5}; __bad=__ns.ExportPersonalEpuRoute(2447); __ns.cdb.herbSpots[37][2447]=__saved')
check('201 points rejected instead of truncated',A.ev('__bad==nil'))
A.ex('GetBuildInfo=function() error("PRIVATE BUILD ERROR") end; __bad,__msg=__ns.ReviewEpuRouteText(__wire)')
check('unavailable context uses fixed safe explanation',A.ev('__bad==nil and not __msg:find("PRIVATE",1,true)'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
