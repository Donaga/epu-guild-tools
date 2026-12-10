"""D10 provenance: synthetic coordinates, no third-party data or live client."""
from simcore import *
A = Client('Chris Baker')
A.ex("""
__map=37
LibStub=function() return {GetPlayerZonePosition=function() return .1,.2,__map end,GetZoneSize=function() return 1000,1000 end} end
GetPlayerFacing=function() return 0 end
GetBuildInfo=function() return 'fixture','build','date',16001 end
C_AddOns.GetAddOnMetadata=function(addon,key) assert(addon=='GatherMate2' and key=='Version'); return '1.52.7' end
__ns.HERB_SPOTS[37]={[2447]={{.5,.2},{.7,.2}}}
__ns.cdb.herbSpots={[37]={[2447]={{.5,.2},{.6,.2}}}}
__ns.CasualStore().gatherSpots={['Tyler Baker']={s={[37]={[2447]={.5,.2}}}}}
__ns.Print=function(text) __said=text end
function preview() __points,__name,__mapOut,__evidence=__ns.GatheringRoutePreview(2447) end
preview()
""")
check('standalone sources merge duplicate coordinates while retaining all origins', A.ev("#__points==3 and __points[1].sources.bundled and __points[1].sources.personal and __points[1].sources.guild"))
check('source counts explicitly overlap unique points', A.ev('__evidence.uniquePoints==3 and __evidence.counts.bundled==2 and __evidence.counts.personal==2 and __evidence.counts.guild==1'))
check('map identity and client context do not pretend to version the dataset', A.ev("__evidence.mapID==37 and __evidence.clientInterface==16001 and __evidence.mapRevision=='unknown' and __evidence.dataRevision=='unknown' and __evidence.historical"))
check('absent provider has no invented version or points', A.ev("__evidence.gatherMateVersion=='not used' and __evidence.counts.gathermate==0"))
A.ex("""
GatherMate2={GetNodesForZone=function(self,map,kind,ignore)
 assert(self==GatherMate2 and map==37 and kind=='Herb Gathering' and ignore)
 return ipairs({1,2}) end,
 GetNameForNode=function() return __ns.ItemName(2447,true) end,
 DecodeLoc=function(self,key) return key==1 and .5 or .8,.2 end}
preview()
""")
check('verified optional method contract contributes labeled historical points', A.ev("#__points==4 and __evidence.counts.gathermate==2 and __points[1].sources.gathermate and __evidence.gatherMateVersion=='1.52.7'"))
A.ex("""
GatherMate2.GetNodesForZone=function()
 local i=0; return function() i=i+1; if i==3 then error('private failure') end; return i,i end end
preview()
""")
check('deferred failure rolls back both unique points and overlapping source tags', A.ev("#__points==3 and __evidence.counts.gathermate==0 and not __points[1].sources.gathermate and __ns.OptionalAddonCapability('gathermate.nodes').status=='disabled'"))
A.ex("""
GatherMate2.GetNodesForZone=function() return ipairs({1}) end
C_AddOns.GetAddOnMetadata=function() error('private metadata') end
preview()
""")
check('version lookup failure preserves route points but says unknown', A.ev("__evidence.gatherMateVersion=='unknown' and __evidence.counts.gathermate==1"))
A.ex("C_AddOns.GetAddOnMetadata=function() return '|Hmalicious|h' end; preview()")
check('metadata formatting injection is not displayed', A.ev("__evidence.gatherMateVersion=='unknown'"))
A.ex("C_AddOns.GetAddOnMetadata=function() return '1.52.7' end; __ns.GatheringRouteCommand('start',2447)")
check('route start exposes source and map limits visibly', A.ev("__said:find('UiMapID 37',1,true) and __said:find('map revision unknown',1,true) and __said:find('not live nodes',1,true) and __said:find('Counts overlap',1,true)"))
A.ex("GatherMate2.GetNodesForZone=function() error('report must not reread nodes') end; C_AddOns.GetAddOnMetadata=function() return 'new-version' end; SlashCmdList.EPUGUILD('route sources')")
check('active route report uses its original provenance snapshot', A.ev("__said:find('addon 1.52.7',1,true)~=nil"))
A.ex("__ns.GatheringRouteCommand('stop'); SlashCmdList.EPUGUILD('route sources')")
check('source report without route does not fetch data', A.ev("__said=='Start a route first to inspect its source snapshot.'"))
A.ex('__map=nil; preview()')
check('unknown position produces empty evidence without a made-up map', A.ev("#__points==0 and __evidence.mapID==nil and __evidence.uniquePoints==0"))
check('no runtime errors', (A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
