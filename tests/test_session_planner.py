"""C12 actual budget, evidence, permission and independent UI controls."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(30)
for c in (A,B): c.ex('''
UnitLevel=function() return 25 end;GetZoneText=function() return 'Duskwood' end
C_Map=C_Map or {};C_Map.GetBestMapForUnit=function() return 47 end
__ns.G().requests={own={who='Tyler Baker',to='Tyler Baker',item=2589,qty=2,status='pending',t=__now,u=__now},other={who='Pip Baker',item=2770,qty=5,status='pending',t=__now,u=__now,note='PRIVATE'}}
__ns.G().activityPosts={localhelp={who='Pip Baker',title='Local help',zone='Duskwood',minLevel=20,maxLevel=30,status='open',expires=__now+600,t=__now},remote={who='Pip Baker',title='Remote help',zone='Westfall',minLevel=20,maxLevel=30,status='open',expires=__now+600,t=__now},high={who='Pip Baker',title='High level help',zone='Duskwood',minLevel=50,maxLevel=60,status='open',expires=__now+600,t=__now}}
__ns.G().guildEvents={near={who='Pip Baker',title='Gather tonight',zone='Duskwood',minLevel=20,maxLevel=30,kind='farming',status='scheduled',starts=__now+1800,ends=__now+7200,t=__now},far={who='Pip Baker',title='Later',minLevel=1,maxLevel=60,status='scheduled',starts=__now+8000,ends=__now+9000,t=__now},ongoing={who='Tyler Baker',title='Ongoing appointment',zone='Westfall',kind='farming',status='scheduled',starts=__now-1800,ends=__now+7200,t=__now}}
for _,r in pairs(__ns.G().activityPosts) do r.kind='help';r.note='';r.slots=5;r.created=__now;r.by=r.who end
function __plan(n,l) return __ns.CreateSessionPlan(n or 45,l~=false) end
function __find(p,id) for _,r in ipairs(p.cards) do if r.id==id then return r end end end
function __all() local ids={}; for _,r in ipairs(__plan(90,false).cards) do ids[r.id]=true end return ids end
''')
check('only exact duration choices accepted',B.ev('__ns.CreateSessionPlan(30,true)') is None or B.ev('__ns.CreateSessionPlan(30,true)')[0] is None)
for n in (20,45,90):
    B.ex(f'__p=__plan({n})')
    check(f'{n}-minute budgets reserve five minutes and stay within selected window',B.ev('(function() local sum=__p.buffer;for _,c in ipairs(__p.cards) do sum=sum+c.minutes end return sum==__p.minutes and __p.ends-__p.created==__p.minutes*60 end)()'))
check('current character zone level context is observed',B.ev("__p.context.level==25 and __p.context.zone=='Duskwood' and __p.context.map==47"))
check('travel and completion assumptions explicitly unknown','not a measured travel estimate' in B.ev('__p.assumptions') and 'not completion estimates' in B.ev('__p.assumptions'))
check('ongoing own appointment not excluded when scheduled end exceeds session',B.ev("__plan(20).cards[1].id=='event:ongoing'"))
check('own appointment explains overrun and unknown travel','outside this session' in B.ev('__plan(20).cards[1].why') and 'Travel time unknown' in B.ev('__plan(20).cards[1].evidence'))
B.ex('__ns.G().guildEvents.ongoing.status="cancelled"')
check('twenty-minute plan excludes later activity outside window',B.ev("__find(__plan(20),'event:near')==nil"))
check('forty-five-minute plan includes qualifying upcoming activity',B.ev("__find(__plan(45),'event:near')~=nil"))
check('help post requires actual level range',B.ev("__find(__plan(20),'help:high')==nil and __find(__plan(20),'help:localhelp')~=nil"))
check('local help explains expiry and distance uncertainty','expiry is not a task duration' in B.ev("__find(__plan(20),'help:localhelp').why") and 'distance and access unknown' in B.ev("__find(__plan(20),'help:localhelp').evidence"))
B.ex('__p=__plan(20);__card=__find(__p,"help:localhelp")')
check('real help navigation opens activity without responding',B.ev('__ns.OpenSessionPlanCard(__card)') is True and B.ev('__ns.UI.details.kind')=='activity' and B.ev('__ns.UI.details.key')=='localhelp')
check('used card cannot navigate twice',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__card=__find(__plan(20),"help:localhelp");__ns.G().activityPosts.localhelp.status="closed"')
check('closed activity rejects captured action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.G().activityPosts.localhelp.status="open";__card=__find(__plan(20),"help:localhelp");GetZoneText=function() return "Westfall" end')
check('zone change rejects captured action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('GetZoneText=function() return "Duskwood" end;__card=__find(__plan(20),"help:localhelp");UnitLevel=function() return 26 end')
check('level change rejects captured action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('UnitLevel=function() return 25 end;__card=__find(__plan(20),"help:localhelp");__cdb=__ns.cdb;__ns.cdb={}')
check('character data scope change rejects captured action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.cdb=__cdb;__card=__find(__plan(20),"help:localhelp");__card.id="help:remote"')
check('mutated or forged cards cannot redirect',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False and B.ev('__ns.OpenSessionPlanCard({id="zone"})')[0] is False)
B.ex('__card=__find(__plan(20),"help:localhelp");__advance(301)')
check('five-minute action freshness bound enforced',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.G().activityPosts={};__ns.G().guildEvents={}')
check('member sees own request but not private bank work',B.ev('__find(__plan(),"today:request:own")~=nil and __find(__plan(),"today:request:other")==nil'))
A.ex('__ns.G().activityPosts={};__ns.G().guildEvents={};__card=__find(__plan(),"today:request:other");__trust=__ns.IsBankTrusted;__ns.IsBankTrusted=function() return false end')
check('revoked bank permissions invalidate navigation',A.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__card=__find(__plan(),"today:request:own");__ns.G().requests.own.delivered=2')
check('resolved personal work disappears and rejects stale action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False and B.ev('__find(__plan(),"today:request:own")==nil'))
B.ex('UnitLevel=function() return -1 end;GetZoneText=function() return nil end;C_Map.GetBestMapForUnit=function() return nil end')
check('unavailable level zone map remain unknown rather than default guesses',B.ev('__plan().context.level==nil and __plan().context.zone==nil and __plan().context.map==nil'))
check('preferences store only bounded static choices',B.ev('__ns.SetSessionPlanPreferences(90,false) and __ns.cdb.sessionPlan.minutes==90 and __ns.cdb.sessionPlan.localFirst==false and __ns.cdb.sessionPlan.zone==nil'))
B.ex('__ns.cdb.sessionPlan={version=99,unknown="preserve"}')
check('future preference format preserved',B.ev('__ns.SetSessionPlanPreferences(20,true)==false and __ns.cdb.sessionPlan.unknown=="preserve"'))
B.ex('''
UnitLevel=function() return 25 end;GetZoneText=function() return 'Duskwood' end;C_Map=C_Map or {};C_Map.GetBestMapForUnit=function() return 47 end
__ns.GatheringSessionSummary=function() return {item=2770,map=47,reports=2,units=4} end
C_SkillInfo={GetSkillLineInfoByID=function(id) if id==186 then return {rank=100,name='Bergbau'} end end}
__routeCalls=0;__ns.GatheringRouteCommand=function() __routeCalls=__routeCalls+1 end
__before=__ns.Canonical(__ns.cdb);__p=__plan();__after=__ns.Canonical(__ns.cdb)
''')
check('plan generation does not write character state',B.ev('__before==__after'))
check('current learned skill and map allow measured gathering review',B.ev('__find(__p,"gather:2770")~=nil'))
check('gathering report age stays explicitly unknown','age unknown' in B.ev('__find(__p,"gather:2770").evidence'))
check('gathering does not promise future nodes','does not prove current nodes' in B.ev('__find(__p,"gather:2770").evidence'))
B.ex('__card=__find(__p,"gather:2770")')
check('gather navigation opens Market without starting route',B.ev('__ns.OpenSessionPlanCard(__card)') is True and B.ev('__ns.UI.view')=='market' and B.ev('__routeCalls==0'))
B.ex('C_SkillInfo=nil')
check('unverified learned gathering profession is not suggested',B.ev('__find(__plan(),"gather:2770")==nil'))
B.ex('SlashCmdList.EPUGUILD("sessionplan");EPUGuildSessionPlan.durations[20]:Click()')
check('actual duration button rebuilds selected plan',B.ev('EPUGuildSessionPlan.plan.minutes==20'))
B.ex('EPUGuildSessionPlan.localButton:Click()')
check('actual local preference button changes choice',B.ev('EPUGuildSessionPlan.localFirst==false'))
B.ex('''
local old=CreateFrame;__made=0;CreateFrame=function(...) __made=__made+1;return old(...) end
local mt=getmetatable(UIParent);local f,t=mt.CreateFontString,mt.CreateTexture
mt.CreateFontString=function(...) __made=__made+1;return f(...) end;mt.CreateTexture=function(...) __made=__made+1;return t(...) end
for i=1,40 do EPUGuildSessionPlan.refresh:Click() end
''')
check('repeated refresh allocates no frames fonts or textures',B.ev('__made==0'))
B.ex('''
__button=nil;for _,r in ipairs(EPUGuildSessionPlan.rows) do if r.open.planID=='zone' then __button=r.open;break end end
__button:Click()
''')
check('actual Review control opens zone guide and hides plan',not B.ev('EPUGuildSessionPlan:IsShown()'))
B.ex('__before=__ns.UI.details.key;__button:Click()')
check('hidden captured control is inert',B.ev('__ns.UI.details.key==__before'))
B.ex("__ns.G().activityPosts={remote={who='Pip Baker',title='Remote first',zone='Westfall',kind='help',note='',slots=5,minLevel=1,maxLevel=60,status='open',expires=__now+800,t=__now},localhelp={who='Pip Baker',title='Local',zone='Duskwood',kind='help',note='',slots=5,minLevel=1,maxLevel=60,status='open',expires=__now+800,t=__now}};__ns.G().requests={}")
check('local preference ranks same-zone help above remote options',B.ev('__plan(20,true).cards[1].id')=='help:localhelp')
B.ex('__card=__find(__plan(20),"help:localhelp");__ns.G().activityPosts.localhelp.expires=__now-1')
check('expired public help no longer navigates',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.G().activityPosts={};__ns.G().guildEvents={d={who="Tyler Baker",title="Dungeon prep",kind="dungeon",dungeon=__ns.DUNGEON_READINESS[1].name,zone="Duskwood",status="scheduled",starts=__now+600,ends=__now+1200,t=__now,slots=5,minLevel=1,maxLevel=60,note=""}};__card=__find(__plan(20),"event:d")')
check('known dungeon preparation opens actual existing checklist',B.ev('__ns.OpenSessionPlanCard(__card)') is True and B.ev('__ns.UI.details.kind')=='runprep')
B.ex('__card=__find(__plan(20),"event:d");__ns.G().guildEvents.d.status="cancelled"')
check('event cancellation rejects captured review action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.G().guildEvents.d.status="scheduled";__card=__find(__plan(20),"event:d");__ns.G().guildEvents.d.starts=__now+1500')
check('event moved outside chosen window rejects stale action',B.ev('__ns.OpenSessionPlanCard(__card)')[0] is False)
B.ex('__ns.G().guildEvents.d.starts=__now+600;__ns.EventPreparation=nil;__card=__find(__plan(20),"event:d")')
check('absent optional preparation opens event without fake readiness',B.ev('__ns.OpenSessionPlanCard(__card)') is True and B.ev('__ns.UI.details.kind')=='event')
B.ex('__ns.G().guildEvents={};__beforeOut=#__out;__beforeGuild=__ns.Canonical(__ns.G());__p=__plan(90)')
check('generation sends no shared updates or guild mutations',B.ev('#__out==__beforeOut and __beforeGuild==__ns.Canonical(__ns.G())'))
B.ex('__ns.ShowSessionPlanner();__old=EPUGuildSessionPlan.rows[1].open:GetScript("OnClick");EPUGuildSessionPlan.durations[90]:Click();__beforeView=__ns.UI.view;__old()')
check('old plan callback is inert after duration change',B.ev('EPUGuildSessionPlan:IsShown() and __ns.UI.view==__beforeView'))
B.ex('C_SkillInfo={GetSkillLineInfoByID=function(id) return {rank=100} end};__ns.GatheringSessionSummary=function() return {item=2770,reports=2,units=4} end;C_Map.GetBestMapForUnit=function() return nil end')
check('missing gathering map is not treated as matching unknown current map',B.ev('__find(__plan(),"gather:2770")==nil'))
B.ex('__ns.G().requests={own={who="Tyler Baker",to="Tyler Baker",item=2589,qty=2,status="pending",t=__now-180,u=__now-120}};__p=__plan()')
check('request provenance retains actual observation age','2m ago' in B.ev('__find(__p,"today:request:own").evidence'))
B.ex('__savedCharacter=__ns.cdb;__ns.cdb={sessionPlan={version=1,minutes=45,localFirst=true}};__ns.ShowSessionPlanner()')
check('reopened window reads new character preferences without copying old choices',B.ev('EPUGuildSessionPlan.minutes==45 and EPUGuildSessionPlan.localFirst==true'))
B.ex('__ns.cdb={sessionPlan={version=1,minutes=20,localFirst=false}};EPUGuildSessionPlan.durations[90]:Click()')
check('old character controls cannot save into changed character scope',B.ev('__ns.cdb.sessionPlan.minutes==20 and EPUGuildSessionPlan.minutes==20 and EPUGuildSessionPlan.localFirst==false'))
print(f"\n{check.failed} failed")
sys.exit(1 if check.failed else 0)
