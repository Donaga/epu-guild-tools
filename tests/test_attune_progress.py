"""Read only synthetic Attune schema, never load provider code or live SavedVariables."""
from simcore import *
from pathlib import Path
A=Client('Chris Baker')
path=(Path(__file__).resolve().parents[1]/'EPUGuild'/'AttuneProgress.lua').as_posix()
A.ex('if not __ns.ReadAttuneProgress then assert(loadfile('+repr(path)+'))("EPUGuild",__ns) end')
A.ex("""
__metadata=C_AddOns.GetAddOnMetadata
function __setupAttune()
 __ns.me="Chris Baker"
 __calls=0;__version='16001-51';__loaded=true
 C_AddOns.GetAddOnMetadata=function(addon,key) if addon=='Attune' then __calls=__calls+1;return key=='Version' and __version or nil end;return __metadata(addon,key) end
 C_AddOns.IsAddOnLoaded=function(addon) __calls=__calls+1;return __loaded end
 __ns.RegionalNames=function() return true end
 UnitName=function(unit) assert(unit=='player');return 'Chris','Baker' end
 UnitFactionGroup=function() return 'Alliance' end;UnitClass=function() return 'Warrior','WARRIOR' end
 Attune_DB={version='16001-51',toons={['Chris Baker']={done={['100-1']=1,['100-2']=true,['100-4']=1,['100-5']=1},attuned={['100']=75,['200']=100,['300']=100,['400']=100,['600']=50},notes='PRIVATE CURRENT NOTES'},['Tyler Baker']=setmetatable({private='PRIVATE OTHER TOON'}, {__index=function() error('NEVER READ OTHER TOON') end})}}
 Attune_Data={attunes={{ID='100',NAME='Synthetic trial',FACTION='Both'},{ID='200',NAME='Synthetic inferred end',FACTION='Alliance'},{ID='300',NAME='Other faction',FACTION='Horde'},{ID='400',NAME='Other class',FACTION='Both',CLASS='MAGE'},{ID='500',NAME='Not observed',FACTION='Both'},{ID='600',NAME='Conditional trial',FACTION='Both'}},steps={
 {ID_ATTUNE='100',ID='1',TYPE='Quest'},{ID_ATTUNE='100',ID='2',TYPE='Turn In'},{ID_ATTUNE='100',ID='3',TYPE='End'},{ID_ATTUNE='100',ID='4',TYPE='Spacer'},{ID_ATTUNE='100',ID='5',TYPE='Quest',FOLLOW=true},
 {ID_ATTUNE='200',ID='1',TYPE='End'},{ID_ATTUNE='600',ID='1',TYPE='Quest',NORACE='SyntheticRace'}}}
 Attune={SendCommMessage=function() error('NO SURVEY') end};Attune_CheckComplete=function() error('NO PROVIDER ACTION') end;Attune_QuestFlaggedCompleted=function() error('NO INTERNAL API') end
 issecretvalue=nil
end
__setupAttune()
__before=__ns.Canonical(Attune_DB)..__ns.Canonical(Attune_Data);__outBefore=__ns.Canonical(__out)
""")
check('adapter installation does not read or survey the provider',A.ev('__calls==0'))
A.ex('__view=__ns.ReadAttuneProgress()')
check('known pinned source reports explicit version character and read time',A.ev('__view.state=="available" and __view.source=="Attune" and __view.version=="16001-51" and __view.character=="Chris Baker" and __view.readAt==__ns.Now()'))
check('only current-faction class-matching stored percentages appear',A.ev('#__view.chains==3 and __view.chains[1].id=="200" and __view.chains[2].id=="100" and __view.chains[3].id=="600"'))
check('stored percentage is not recalculated from marked step counts',A.ev('__view.chains[2].percent==75 and __view.chains[2].completedSteps==2 and __view.chains[2].totalSteps==3'))
check('forced or inferred provider completion remains explicitly reported only',A.ev('__view.chains[1].percent==100 and __view.chains[1].completedSteps==0 and __view.chains[1].totalSteps==1 and __view.chains[1].evidence=="provider-reported" and __view.chains[1].reason:find("not native quest proof",1,true)~=nil'))
check('conditional race or patch counts stay unavailable without provider execution',A.ev('__view.chains[3].completedSteps==nil and __view.chains[3].totalSteps==nil and __view.chains[3].reason:find("filtering was not invoked",1,true)~=nil'))
check('read time does not claim provider observation freshness',A.ev('__view.providerObservedAt==nil and __view.reason:find("Read time is not provider freshness",1,true)~=nil'))
check('provider tables are byte-for-byte unchanged',A.ev('__before==__ns.Canonical(Attune_DB)..__ns.Canonical(Attune_Data)'))
check('no survey or addon message is emitted',A.ev('__outBefore==__ns.Canonical(__out)'))
check('private current notes and other toon data never enter reports',A.ev('not __ns.Canonical(__view):find("PRIVATE",1,true) and not __ns.Canonical(__view):find("Tyler Baker",1,true)'))
A.ex('__view.chains[2].percent=1;__view.chains[2].name="changed";__again=__ns.ReadAttuneProgress()')
check('returned report is detached from provider state',A.ev('__again.chains[2].percent==75 and __again.chains[2].name=="Synthetic trial"'))
for version in ('16001-50','16001-52','unknown'):
 A.ex('__version='+repr(version)+';__view=__ns.ReadAttuneProgress()')
 check('unsupported provider version stays unknown '+version,A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();__loaded=false;__view=__ns.ReadAttuneProgress()')
check('unloaded installed provider is missing rather than current progress',A.ev('__view.state=="missing" and #__view.chains==0'))
A.ex('__setupAttune();Attune_DB.toons["Chris Baker"]=nil;__view=__ns.ReadAttuneProgress()')
check('missing exact current toon never falls back to another toon',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();UnitName=function() return "Chris","Stone" end;__view=__ns.ReadAttuneProgress()')
check('same-first-name character mismatch is rejected',A.ev('__view.state=="unknown" and __view.character==nil'))
A.ex('__setupAttune();__ns.RegionalNames=function() return false end;__view=__ns.ReadAttuneProgress()')
check('unsupported realm-name identity mode does not guess a provider key',A.ev('__view.state=="unknown"'))
for mutation in ('Attune_DB.version="future"','Attune_DB.toons["Chris Baker"].done=23','Attune_DB.toons["Chris Baker"].attuned=23','Attune_Data.attunes={}','Attune_Data.steps={}','Attune_Data.attunes[1].FACTION="unknown"','Attune_Data.steps[1].TYPE={}','Attune_Data.steps[1].FOLLOW="yes"','Attune_DB.toons["Chris Baker"].done["100-1"]=0','Attune_DB.toons["Chris Baker"].attuned["100"]=101','Attune_DB.toons["Chris Baker"].attuned["100"]=0/0'):
 A.ex('__setupAttune();'+mutation+';__view=__ns.ReadAttuneProgress()')
 check('unsupported schema fails closed '+mutation,A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();Attune_DB.toons=setmetatable(Attune_DB.toons,{__index=function() error("PRIVATE LOOKUP") end});__view=__ns.ReadAttuneProgress()')
check('exact raw current-key read never invokes other-toon lookup metamethod',A.ev('__view.state=="available"'))
A.ex('__setupAttune();__secret={};issecretvalue=function(v) return rawequal(v,__secret) end;Attune_DB.version=__secret;__view=__ns.ReadAttuneProgress()')
check('secret provider schema marker is rejected before comparison',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();issecretvalue=function(v) return v==75 end;__view=__ns.ReadAttuneProgress()')
check('secret numeric percentage is rejected before comparison',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();__secret={};issecretvalue=function(v) return rawequal(v,__secret) end;Attune_Data.attunes[1].NAME=__secret;__view=__ns.ReadAttuneProgress()')
check('secret provider definition never leaks a partial report',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();C_AddOns.GetAddOnMetadata=function() error("PRIVATE TOKEN PATH") end;__view=__ns.ReadAttuneProgress()')
check('provider/native exceptions are sanitized without private diagnostics',A.ev('__view.state=="unknown" and not __ns.Canonical(__view):find("PRIVATE",1,true)'))
A.ex('__setupAttune();Attune_Data.attunes[7]=Attune_Data.attunes[1];__view=__ns.ReadAttuneProgress()')
check('duplicate chain identities do not merge arbitrary provider progress',A.ev('__view.state=="unknown"'))
A.ex('__setupAttune();Attune_Data.steps[8]=Attune_Data.steps[1];__view=__ns.ReadAttuneProgress()')
check('duplicate step identities suppress only affected chain counts',A.ev('__view.state=="available" and __view.chains[2].percent==75 and __view.chains[2].completedSteps==nil and __view.chains[2].totalSteps==nil and __view.chains[2].countsUnavailable=="duplicate-step-identities"'))
A.ex("""__setupAttune();Attune_Data.attunes={};Attune_Data.steps={};local p=Attune_DB.toons[__ns.me].attuned
for i=1,129 do local id=tostring(i);Attune_Data.attunes[i]={ID=id,NAME='Synthetic '..i,FACTION='Both'};Attune_Data.steps[i]={ID_ATTUNE=id,ID='1',TYPE='Quest'};p[id]=i%100 end
__view=__ns.ReadAttuneProgress()""")
check('large compatible result is bounded and explicitly truncated',A.ev('__view.state=="available" and #__view.chains==128 and __view.truncated==true'))
A.ex("""for i=130,513 do Attune_Data.attunes[i]={ID=tostring(i),NAME='Synthetic '..i,FACTION='Both'} end;__view=__ns.ReadAttuneProgress()""")
check('definition traversal is bounded before untrusted catalog growth',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex("""__setupAttune();Attune_Data.steps={};for i=1,20001 do Attune_Data.steps[i]={ID_ATTUNE='100',ID=tostring(i),TYPE='Quest'} end;__view=__ns.ReadAttuneProgress()""")
check('step traversal is bounded before oversized provider data',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();UnitName=function() return "Laurelin","Féredis" end;__ns.me="Laurelin Féredis";Attune_DB.toons[__ns.me]=Attune_DB.toons["Chris Baker"];__view=__ns.ReadAttuneProgress()')
check('exact accented full-name identity needs no copied toon index',A.ev('__view.state=="available" and __view.character=="Laurelin Féredis"'))
A.ex('__setupAttune();Attune_Data.steps[5].FOLLOW=0;__view=__ns.ReadAttuneProgress()')
check('numeric zero follow flag retains Lua truthiness and excludes follow-up count',A.ev('__view.state=="available" and __view.chains[2].completedSteps==2 and __view.chains[2].totalSteps==3'))
A.ex('__setupAttune();Attune_Data.steps[5].FOLLOW=false;__view=__ns.ReadAttuneProgress()')
check('explicit false follow flag counts as an ordinary stored step',A.ev('__view.state=="available" and __view.chains[2].completedSteps==3 and __view.chains[2].totalSteps==4 and __view.chains[2].percent==75'))
A.ex('__setupAttune();Attune_Data.steps[1].ID=1;__view=__ns.ReadAttuneProgress()')
check('unverified numeric identifier schema is rejected rather than coercing lookup keys',A.ev('__view.state=="unknown"'))
A.ex('__setupAttune();C_AddOns.IsAddOnLoaded=function() return 1 end;__view=__ns.ReadAttuneProgress()')
check('wrong-type load status cannot authorize provider reads',A.ev('__view.state=="unknown"'))
A.ex('__setupAttune();Attune_Data.steps[8]=Attune_Data.steps[1];__beforeDuplicate=__ns.Canonical(Attune_DB)..__ns.Canonical(Attune_Data);__outBeforeDuplicate=__ns.Canonical(__out);__view=__ns.ReadAttuneProgress()')
check('unaffected chain remains readable beside an ambiguous definition',A.ev('__view.state=="available" and #__view.chains==3 and __view.chains[1].id=="200" and __view.chains[1].percent==100 and __view.chains[1].completedSteps==0 and __view.chains[1].totalSteps==1'))
check('duplicate-count reason preserves provider-only and no-definition-selection caveats',A.ev('__view.chains[2].reason:find("duplicate step identities",1,true)~=nil and __view.chains[2].reason:find("no definition was selected",1,true)~=nil and __view.chains[2].reason:find("not native quest proof",1,true)~=nil'))
check('duplicate read never mutates provider progress definitions or outbound traffic',A.ev('__beforeDuplicate==__ns.Canonical(Attune_DB)..__ns.Canonical(Attune_Data) and __outBeforeDuplicate==__ns.Canonical(__out)'))
A.ex('__setupAttune();Attune_Data.steps[8]=Attune_Data.steps[1];Attune_Data.steps[9]=Attune_Data.steps[1];Attune_Data.steps[10]={ID_ATTUNE="100",ID="1",TYPE="Spacer",FOLLOW=true};__view=__ns.ReadAttuneProgress()')
check('repeated and conflicting duplicate definitions never pick a count or recompute percent',A.ev('__view.state=="available" and __view.chains[2].percent==75 and __view.chains[2].completedSteps==nil and __view.chains[2].totalSteps==nil and __view.chains[2].ambiguousSteps'))
A.ex('Attune_Data.steps[8],Attune_Data.steps[9],Attune_Data.steps[10]=nil,nil,nil;__view=__ns.ReadAttuneProgress()')
check('fresh read restores counts after ambiguous definitions are removed',A.ev('__view.state=="available" and __view.chains[2].completedSteps==2 and __view.chains[2].totalSteps==3 and not __view.chains[2].ambiguousSteps'))
A.ex('__setupAttune();Attune_Data.steps[8]={ID_ATTUNE="100",ID="1",TYPE="Item",NORACE="SyntheticRace"};__view=__ns.ReadAttuneProgress()')
check('conditional duplicate counts remain explicitly duplicate-unknown without invoking filters',A.ev('__view.state=="available" and __view.chains[2].countsUnavailable=="duplicate-step-identities" and __view.chains[2].totalSteps==nil'))
for field,value in (('TYPE','{}'),('FOLLOW','"unsupported"'),('NORACE','{}'),('VALIDFROM','{}')):
    A.ex('__setupAttune();Attune_Data.steps[8]={ID_ATTUNE="100",ID="1",TYPE="Quest",'+field+'='+value+'};__view=__ns.ReadAttuneProgress()')
    check('duplicate cannot hide malformed field '+field,A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();Attune_Data.steps[8]={ID_ATTUNE="100",ID="1",TYPE="Quest",NORACE="SECRET_DUPLICATE"};issecretvalue=function(v) return v=="SECRET_DUPLICATE" end;__view=__ns.ReadAttuneProgress()')
check('duplicate still validates secret conditional fields after detecting repeated identity',A.ev('__view.state=="unknown" and #__view.chains==0 and not __ns.Canonical(__view):find("SECRET_DUPLICATE",1,true)'))
A.ex('__setupAttune();Attune_Data.steps[8]=Attune_Data.steps[1];Attune_DB.toons["Chris Baker"].done["100-1"]=0;__view=__ns.ReadAttuneProgress()')
check('duplicate cannot bypass validation of the stored completion mark',A.ev('__view.state=="unknown" and #__view.chains==0'))
A.ex('__setupAttune();Attune_Data.steps[8]={ID_ATTUNE="200",ID="1",TYPE="Spacer"};__view=__ns.ReadAttuneProgress()')
check('ambiguous completed chain keeps independently stored100percent and unaffected chain counts',A.ev('__view.state=="available" and __view.chains[1].percent==100 and __view.chains[1].totalSteps==nil and __view.chains[2].totalSteps==3 and __view.chains[2].percent==75'))
check('all adapter fixtures have no event handler errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
