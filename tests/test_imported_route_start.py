"""Explicit private route navigation reuses the controller without provider reads."""
from simcore import *
A=Client('Chris Baker')
A.ex("""
__map=37; __rank=100; __interface=16001; WOW_PROJECT_ID=2
GetBuildInfo=function() return 'fixture','fixture','fixture',__interface end
LibStub=function() return {GetPlayerZonePosition=function() return .1,.2,__map end,GetZoneSize=function() return 1000,2000 end} end
C_Map={GetMapInfo=function() return {name='Fixture',mapType=3} end}
C_SkillInfo={GetSkillLineInfoByID=function(id) if id==182 and __rank then return {skillID=id,name='Localized gathering',rank=__rank} end end}
GetPlayerFacing=function() return 0 end
__ns.cdb.herbSpots={[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}}
__wire=__ns.ExportPersonalEpuRoute(2447)
__r,__t=__ns.PrepareEpuRouteImport(__wire); __id=__ns.ApplyEpuRouteImport(__t,__wire)
__ns.HERB_SPOTS[37]={[2447]={{.2,.2},{.5,.2},{.9,.2}}}
__ns.GatheringRouteCommand('start',2447); EPUGuildRouteArrow.avoid:Click()
__ns.GatheringSessionStart(2447,37); __ns.GatheringSessionUnits(3)
__before=EPUGuildRouteArrow.title:GetText()
__ns.ShowEpuRouteExchange(); EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click()
__providerReads=0
GatherMate2={GetNodesForZone=function() __providerReads=__providerReads+1; error('no provider reads') end}
__ns.Print=function(text) __said=text end
""")
check('review enables explicit start and discloses retained avoids and session scope',A.ev('EPUGuildRouteExchange.start:IsEnabled() and EPUGuildRouteExchange.result:GetText():find("Retains 1 existing same-map avoid circles",1,true) and EPUGuildRouteArrow.title:GetText()==__before and __ns.GatheringSessionSummary().active'))
A.ex('EPUGuildRouteExchange.start:Click()')
check('actual click starts private points and preserves existing avoid region',A.ev('EPUGuildRouteArrow:IsShown() and EPUGuildRouteArrow.title:GetText():find("Imported",1,true) and EPUGuildRouteArrow.title:GetText():find("400 yd",1,true)'))
check('old measured session stops without starting another or losing totals',A.ev('(function() local s=__ns.GatheringSessionSummary(); return not s.active and s.units==3 and s.reason=="New route started" end)()'))
check('provider data is never read and imported capture/revisions remain unknown',A.ev('__providerReads==0 and __said:find("capture age and map/data revisions unknown",1,true)'))
A.ex('EPUGuildRouteArrow.skip:Click()')
check('imported route skip uses existing controller',A.ev('EPUGuildRouteArrow.title:GetText():find("800 yd",1,true)'))
A.ex('EPUGuildRouteArrow.avoid:Click()')
check('all remaining imported points avoided keeps recovery controls',A.ev('EPUGuildRouteArrow.title:GetText()=="Remaining spots are avoided" and EPUGuildRouteArrow:IsShown()'))
A.ex('EPUGuildRouteArrow.clearavoids:Click(); EPUGuildRouteArrow.rejoin:Click()')
check('clear avoids and rejoin do not resurrect skipped imported point',A.ev('EPUGuildRouteArrow.title:GetText():find("100 yd",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); __old=EPUGuildRouteArrow.title:GetText(); EPUGuildRouteArrow.avoid:Click(); __after=EPUGuildRouteArrow.title:GetText(); EPUGuildRouteExchange.start:Click()')
check('active avoid changes after review make start stale without state reset',A.ev('EPUGuildRouteArrow.title:GetText()==__after and EPUGuildRouteExchange.result:GetText():find("Active route changed",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); __advance(61); EPUGuildRouteExchange.start:Click()')
check('expired start preview refuses without replacing route',A.ev('EPUGuildRouteArrow.title:GetText()==__after and EPUGuildRouteExchange.result:GetText():find("expired",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); __rank=nil; EPUGuildRouteExchange.start:Click()')
check('profession removed after review refuses fresh start',A.ev('EPUGuildRouteArrow.title:GetText()==__after and EPUGuildRouteExchange.result:GetText():find("unavailable",1,true)'))
A.ex('__rank=100; EPUGuildRouteExchange.review:Click(); __map=nil; EPUGuildRouteExchange.start:Click(); __map=37')
check('unknown map at click refuses without replacing route',A.ev('EPUGuildRouteArrow.title:GetText()==__after and EPUGuildRouteExchange.result:GetText():find("current outdoor zone",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); __interface=16002; EPUGuildRouteExchange.start:Click(); __interface=16001')
check('client context changed after review refuses start',A.ev('EPUGuildRouteArrow.title:GetText()==__after and EPUGuildRouteExchange.result:GetText():find("client interface",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); EPUGuildRouteExchange.input:SetText(__wire.."BAD")')
check('editing pasted text disables start immediately',A.ev('not EPUGuildRouteExchange.start:IsEnabled() and EPUGuildRouteExchange.startToken==nil'))
A.ex('EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click(); __record=__ns.cdb.privateGatherRoutes.routes[__id]; __ns.cdb.privateGatherRoutes.routes[__id]=nil; EPUGuildRouteExchange.start:Click(); __ns.cdb.privateGatherRoutes.routes[__id]=__record')
check('removed saved route cannot be started from stale review',A.ev('EPUGuildRouteExchange.result:GetText():find("Save this route privately",1,true)'))
A.ex('EPUGuildRouteExchange.review:Click(); __token=EPUGuildRouteExchange.startToken; EPUGuildRouteExchange.start:Click(); __again=__ns.StartPrivateReviewedRoute(__token,__wire)')
check('start token can be used only once',A.ev('__again==nil'))
A.ex('GetPlayerFacing=function() return nil end; EPUGuildRouteArrow:GetScript("OnUpdate")(EPUGuildRouteArrow,1)')
check('unknown facing falls back to waiting without movement',A.ev('EPUGuildRouteArrow.title:GetText()=="Waiting for player position"'))
A.ex('GetPlayerFacing=function() return 0 end; __map=38; EPUGuildRouteArrow:GetScript("OnUpdate")(EPUGuildRouteArrow,1); __map=37')
check('zone exit stops imported navigation through existing controller',A.ev('not EPUGuildRouteArrow:IsShown()'))
A.ex('EPUGuildRouteExchange.review:Click(); EPUGuildRouteExchange.start:Click(); EPUGuildRouteArrow.stop:Click()')
check('explicit Stop works on imported routes',A.ev('not EPUGuildRouteArrow:IsShown()'))
A.ex('__rank=1; __low,__why=__ns.ImportedRouteGatheringEligibility(13468); __unknown,__unknownWhy=__ns.ImportedRouteGatheringEligibility(248821)')
check('known low skill and unknown acquisition requirements both fail closed',A.ev('__low==nil and __why:find("too low",1,true) and __unknown==nil and __unknownWhy:find("unknown",1,true)'))
# Detect drift against the existing EPU thresholds without changing market source code.
A.ex("""
GatherMate2=nil; __rank=1000
__matches=true
for _,profession in ipairs({182,186}) do
 C_SkillInfo.GetSkillLineInfoByID=function(id) if id==profession then return {skillID=id,rank=1000} end end
 for _,row in ipairs(__ns.GatheringMarketRows('ledger',nil,profession)) do
  local eligible,info=__ns.ImportedRouteGatheringEligibility(row.item)
  if row.skill then if not eligible or info.required~=row.skill then __matches=false end
  elseif eligible then __matches=false end
 end
end
""")
check('provider-free eligibility thresholds match existing EPU catalog',A.ev('__matches'))
check('stored private points and personal catalogue never altered by navigation',A.ev('__record.text==__wire and #__ns.cdb.herbSpots[37][2447]==3'))
A.ex('C_SkillInfo.GetSkillLineInfoByID=function(id) if id==182 then return {skillID=id,rank=100} end end; __originalTime=GetTime; GetTime=function() return 0/0 end; __bad,__token,__timeReason=__ns.PreparePrivateRouteStart(__wire); GetTime=__originalTime')
check('unknown review time cannot authorize a start',A.ev('__bad==nil and __token==nil and __timeReason:find("time unavailable",1,true)'))
A.ex('C_SkillInfo.GetSkillLineInfoByID=function(id) if id==182 then return {skillID=id,rank=100} end end; EPUGuildRouteExchange.input:SetText(__wire); EPUGuildRouteExchange.review:Click(); LibStub=function() return {GetPlayerZonePosition=function() return .1,.2,37 end,GetZoneSize=function() return 0/0,2000 end} end; EPUGuildRouteExchange.start:Click()')
check('unknown map dimensions refuse start through shared position guard',A.ev('not EPUGuildRouteArrow:IsShown() and EPUGuildRouteExchange.result:GetText():find("dimensions unavailable",1,true)'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
