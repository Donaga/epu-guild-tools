"""Explicit private route application, using synthetic recorded coordinates only."""
from simcore import *
from pathlib import Path
A=Client('Chris Baker')
A.ex("""
__map=37; WOW_PROJECT_ID=2
GetBuildInfo=function() return 'fixture','fixture','fixture',16001 end
LibStub=function() return {GetPlayerZonePosition=function() return .1,.2,__map end,GetZoneSize=function() return 1000,2000 end} end
C_Map={GetMapInfo=function() return {name='Fixture',mapType=3} end}
GetPlayerFacing=function() return 0 end
__ns.cdb.herbSpots={[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}}
__wire=__ns.ExportPersonalEpuRoute(2447)
__ns.HERB_SPOTS[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}
__ns.GatheringRouteCommand('start',2447); EPUGuildRouteArrow.avoid:Click(); EPUGuildRouteArrow.skip:Click()
__title=EPUGuildRouteArrow.title:GetText(); __progress=EPUGuildRouteArrow.progress:GetText()
__ns.GatheringSessionStart(2447,37); __ns.GatheringSessionUnits(2)
__ns.PublishGatherSpots=function() error('must not publish') end
SlashCmdList.EPUGUILD('routexchange 2447')
EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click()
""")
check('preview names exact private addition scope before confirmation',A.ev('EPUGuildRouteExchange.snapshot.importID and EPUGuildRouteExchange.result:GetText():find("Replaces nothing",1,true) and __ns.cdb.privateGatherRoutes==nil'))
A.ex('EPUGuildRouteExchange.save:Click(); __id=__ns.PrivateEpuRouteIDs()[1]')
check('actual confirmation saves one private route',A.ev('__id and #__ns.PrivateEpuRouteIDs()==1 and __ns.PrivateEpuRouteText(__id)==__wire'))
check('apply never touches personal sharing catalogue or starts new route',A.ev('#__ns.cdb.herbSpots[37][2447]==3 and EPUGuildRouteArrow.title:GetText()==__title and EPUGuildRouteArrow.progress:GetText()==__progress'))
check('apply preserves active measured session',A.ev('(function() local s=__ns.GatheringSessionSummary(); return s.active and s.units==2 and s.reports==1 end)()'))
A.ex('EPUGuildRouteExchange.save:Click()')
check('confirmation token is one-use',A.ev('#__ns.PrivateEpuRouteIDs()==1 and not EPUGuildRouteExchange.save:IsEnabled()'))
A.ex('__store=__ns.cdb.privateGatherRoutes; __record=__store.routes[__id]; EPUGuildRouteExchange.review:Click(); EPUGuildRouteExchange.save:Click()')
check('repeat import is idempotent and never overwrites saved time',A.ev('__ns.cdb.privateGatherRoutes==__store and __store.routes[__id]==__record'))
A.ex('__r,__token=__ns.PrepareEpuRouteImport(__wire); __map=38; __bad,__reason=__ns.ApplyEpuRouteImport(__token,__wire); __map=37')
check('map changed after preview fails fresh confirmation',A.ev('__bad==nil and __ns.cdb.privateGatherRoutes==__store'))
A.ex('__bad=__ns.ApplyEpuRouteImport(__token,__wire)')
check('failed confirmation also consumes token',A.ev('__bad==nil'))
A.ex('__r,__token=__ns.PrepareEpuRouteImport(__wire); __bad=__ns.ApplyEpuRouteImport(__token,__wire.."BAD")')
check('changed pasted payload cannot reuse old confirmation',A.ev('__bad==nil and __ns.cdb.privateGatherRoutes==__store'))
A.ex('EPUGuildRouteExchange.review:Click(); EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.save:Click()')
check('even same-text edit invalidates UI confirmation',A.ev('not EPUGuildRouteExchange.save:IsEnabled()'))
A.ex('EPUGuildRouteExchange:GetScript("OnHide")(EPUGuildRouteExchange); __ns.ShowEpuRouteExchange(); EPUGuildRouteExchange.saved:Click()')
check('saved route can be browsed and re-exported after closing',A.ev('EPUGuildRouteExchange.input:GetText()==__wire and EPUGuildRouteExchange.token==nil'))
A.ex('__r,__token=__ns.PrepareEpuRouteImport(__wire)')
A.ex('(function(...) '+Path(ADDON,'RouteExchange.lua').read_text(encoding='utf-8')+' end)("EPUGuild",__ns)')
check('private collection survives module reload with stable identity',A.ev('__ns.PrivateEpuRouteIDs()[1]==__id and __ns.PrivateEpuRouteText(__id)==__wire'))
A.ex('__bad=__ns.ApplyEpuRouteImport(__token,__wire)')
check('reload invalidates old confirmation token',A.ev('__bad==nil'))
A.ex(r'__crlf=__wire:gsub("\n","\r\n"); __r,__token=__ns.PrepareEpuRouteImport(__crlf); __again=__ns.ApplyEpuRouteImport(__token,__crlf)')
check('canonical identity survives clipboard newline differences',A.ev('__again==__id and #__ns.PrivateEpuRouteIDs()==1'))
A.ex("""
for i=1,8 do local text=__wire:gsub('20000,20000',tostring(20000+i)..',20000'); local r,t=__ns.PrepareEpuRouteImport(text); assert(__ns.ApplyEpuRouteImport(t,text)) end
__eleven=__wire:gsub('20000,20000','30000,20000'); __r,__token=__ns.PrepareEpuRouteImport(__eleven)
local ten=__wire:gsub('20000,20000','40000,20000'); local r,t=__ns.PrepareEpuRouteImport(ten); assert(__ns.ApplyEpuRouteImport(t,ten))
__full=__ns.cdb.privateGatherRoutes; __bad=__ns.ApplyEpuRouteImport(__token,__eleven)
""")
check('capacity is rechecked after preview without replacing records',A.ev('__bad==nil and #__ns.PrivateEpuRouteIDs()==10 and __ns.cdb.privateGatherRoutes==__full'))
A.ex('__r,__token,__reason=__ns.PrepareEpuRouteImport(__eleven)')
check('full collection cannot offer a fresh confirmation',A.ev('__r==nil and __token==nil and __reason:find("full",1,true)'))
A.ex('__ns.cdb.privateGatherRoutes={version=2,routes={}}; __future=__ns.cdb.privateGatherRoutes; __r,__token=__ns.PrepareEpuRouteImport(__wire)')
check('unsupported stored schema is not reset or migrated implicitly',A.ev('__r==nil and __ns.cdb.privateGatherRoutes==__future'))
A.ex('__ns.cdb.privateGatherRoutes=__full; __full.routes[__id].text="BAD"; __r,__token=__ns.PrepareEpuRouteImport(__wire)')
check('corrupt prior route prevents partial collection rewrite',A.ev('__r==nil and __ns.cdb.privateGatherRoutes==__full and __full.routes[__id].text=="BAD"'))
check('invalid confirmation handles fail without table indexing errors',A.ev('__ns.ApplyEpuRouteImport(0/0,__wire)==nil and __ns.ApplyEpuRouteImport(nil,__wire)==nil'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
