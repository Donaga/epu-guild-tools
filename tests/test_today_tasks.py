"""A10 relevant Today cards, current permissions and actual revalidated actions."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(30)
for c in (A,B):c.ex('''
__ns.G().requests={
 mine={who='Tyler Baker',to='Pip Baker',item=2589,qty=5,delivered=1,status='pending',t=__now-120,u=__now-60,note='private request note'},
 recipient={who='Chris Baker',to='Tyler Baker',item=2996,qty=3,status='approved',t=__now-300,u=__now-120},
 craft={who='Pip Baker',to='Pip Baker',crafter='Tyler Baker',item=4238,qty=1,status='pending',t=__now-120,u=__now-60},
 other={who='Pip Baker',to='Pip Baker',item=2770,qty=4,status='pending',t=__now-120,u=__now-60,note='other private note'},
 othercraft={who='Pip Baker',crafter='Chris Stone',item=4238,qty=1,status='pending',t=__now-120,u=__now-60},
 done={who='Tyler Baker',item=2589,qty=2,delivered=2,status='approved',t=__now,u=__now},
 rejected={who='Tyler Baker',item=2589,qty=2,status='rejected',t=__now,u=__now},
 corrupt='not a record'}
__ns.G().guildEvents={
 joined={who='Chris Baker',title='Fishing together',zone='Canals',note='',kind='fishing',status='scheduled',starts=__now+3600,ends=__now+7200,t=__now-60,slots=5},
 far={who='Tyler Baker',title='Later event',zone='',note='',kind='fishing',status='scheduled',starts=__now+172800,ends=__now+180000,t=__now,slots=5},
 other={who='Pip Baker',title='Other people event',zone='',note='',kind='fishing',status='scheduled',starts=__now+3600,ends=__now+7200,t=__now,slots=5},
 dungeon={who='Chris Baker',title='Unknown custom dungeon',zone='',note='',kind='dungeon',status='scheduled',starts=__now+1800,ends=__now+7200,t=__now,slots=5},
 corrupt='not an event'}
__ns.G().eventResponses={
 ['joined\\030Tyler Baker']={who='Tyler Baker',event='joined',state='going',role='g',note='',t=__now},
 ['dungeon\\030Tyler Baker']={who='Tyler Baker',event='dungeon',state='tentative',role='d',note='',t=__now}}
function __find(id) local cards=__ns.TodayTasks(24);for _,card in ipairs(cards) do if card.id==id then return card end end end
''')
B.ex("__ns.cdb.neededMats={items={[2589]={q=10,got=3,a=__now-600},[2996]={q=5,got=5,a=__now-600},[2770]={q=0,got=0,a=__now}}}")
check('ordinary member sees their requested recipient and craft work',all(B.ev('__find('+repr(id)+')~=nil') for id in ['request:mine','request:recipient','request:craft']))
check('ordinary member never sees other bank or crafter tasks',B.ev("__find('request:other')==nil and __find('request:othercraft')==nil"))
check('bank manager sees actionable bank review but no unrelated crafts',A.ev("__find('request:other')~=nil and __find('request:othercraft')==nil"))
check('filled quantity and rejected requests disappear',B.ev("__find('request:done')==nil and __find('request:rejected')==nil"))
check('source evidence states recorded request age', 'Recorded request updated' in B.ev("__find('request:mine').evidence"))
check('request cards explain recipient relevance', 'recipient' in B.ev("__find('request:recipient').why"))
check('private request notes are never copied into cards',B.ev("(function() for _,r in ipairs(__ns.TodayTasks(24)) do if r.why:find('private',1,true) or r.evidence:find('private',1,true) then return false end end return true end)()"))
check('only current character personal material deficits appear',B.ev("__find('material:2589')~=nil and __find('material:2996')==nil and __find('material:2770')==nil") and A.ev("__find('material:2589')==nil"))
check('material evidence does not claim current bags or bank totals','not a live bank count' in B.ev("__find('material:2589').evidence"))
check('joined near events appear but unrelated or distant events do not',B.ev("__find('event:joined')~=nil and __find('event:dungeon')~=nil and __find('event:other')==nil and __find('event:far')==nil"))
check('unverified native copy is labelled without publication claim','Not verified' in B.ev("__find('event:joined').evidence"))
B.ex("__card=__find('event:dungeon')")
check('unknown dungeon opens real event instead of placeholder preparation',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('__ns.UI.details.kind')=='event')
B.ex("__ns.G().guildEvents.dungeon.dungeon=__ns.DUNGEON_READINESS[1].name;__card=__find('event:dungeon')")
check('supported dungeon opens existing preparation workflow',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('__ns.UI.details.kind')=='runprep')
B.ex("__prep=__ns.RunPreparation;__ns.RunPreparation=nil;__card=__find('event:dungeon')")
check('missing optional prep feature falls back to real event workflow',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('__ns.UI.details.kind')=='event')
B.ex('__ns.RunPreparation=__prep')
B.ex("__card=__find('material:2589')")
check('material card opens actual personal materials window',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('EPUGuildNeededMats:IsShown()'))
B.ex("__card=__find('request:mine');__ns.G().requests.mine.status='cancelled'")
check('resolved request rejects captured action',B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex("__ns.G().requests.mine.status='pending';__card=__find('request:mine');__ns.G().requests.mine.u=__now+1")
check('changed request revision rejects captured action',B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex("__card=__find('request:mine');__card.id='request:other'")
check('mutated public card cannot redirect its action',B.ev('__ns.OpenTodayTask(__card)')[0] is False)
check('forged public card has no issued action handle',B.ev("__ns.OpenTodayTask({id='request:mine'})")[0] is False)
A.ex("__card=__find('request:other');__bankTrust=__ns.IsBankTrusted;__ns.IsBankTrusted=function() return false end")
check('revoked bank permission rejects an old action',A.ev('__ns.OpenTodayTask(__card)')[0] is False)
A.ex('__ns.IsBankTrusted=__bankTrust')
B.ex("__card=__find('request:mine');__cdb=__ns.cdb;__ns.cdb={}")
check('character change rejects old action',B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex('__ns.cdb=__cdb')
B.ex("__card=__find('request:mine')")
check('current request card opens actual request details',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('__ns.UI.details.kind')=='request' and B.ev('__ns.UI.details.key')=='mine')
check('opened card is a one-shot navigation handle',B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex("__card=__find('event:joined');__ns.G().eventResponses['joined\\030Tyler Baker'].state='declined'")
check('declining a joined event removes task and rejects stale action',B.ev("__find('event:joined')==nil") and B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex("__card=__find('material:2589');__ns.cdb.neededMats.items[2589].got=10")
check('resolved material target removes task and rejects stale action',B.ev("__find('material:2589')==nil") and B.ev('__ns.OpenTodayTask(__card)')[0] is False)
B.ex('''
__spellIDs={116,837};__oldAction=116
GetNumSpellTabs=function() return 1 end
GetSpellTabInfo=function() return 'Frost','icon',0,2 end
GetSpellInfo=function(id) return 'Frostbolt',nil,'icon',0,0,0,id end
GetSpellSubtext=function(id) return id==116 and 'Rank 1' or 'Rank 3' end
GetSpellBookItemInfo=function(i) return 'SPELL',__spellIDs[i] end
GetSpellBookItemName=function(i) return 'Frostbolt',GetSpellSubtext(__spellIDs[i]) end
GetActionInfo=function(slot) if slot==1 then return 'spell',__oldAction end end
__placed=0;PlaceAction=function() __placed=__placed+1 end
''')
check('actual old learned action-bar rank creates a training follow-up',B.ev("__find('training:ranks')~=nil"))
check('rank card does not invent unlearned trainer availability','does not claim a trainer' in B.ev("__find('training:ranks').evidence"))
B.ex("__card=__find('training:ranks')")
check('training action opens real rank review without changing buttons',B.ev('__ns.OpenTodayTask(__card)') is True and B.ev('EPUGuildSpellRanks:IsShown() and __placed==0'))
B.ex('__oldAction=837')
check('updating the actual action bar resolves training task',B.ev("__find('training:ranks')==nil"))
B.ex('__oldAction=116;__ns.cdb.spellRanksKept[116]=true')
check('intentional downrank is not an actionable training task',B.ev("__find('training:ranks')==nil"))
B.ex('''
__ns.cdb.neededMats.items[2589].got=3
SlashCmdList.EPUGUILD('today')
__cardID=nil
for _,row in ipairs(EPUGuildToday.rows) do if row.open:IsShown() and row.open.taskID=='request:recipient' then __cardID=row.open.taskID;row.open:Click();break end end
''')
check('actual Today Open button navigates to current request',B.ev('__cardID')=='request:recipient' and B.ev('__ns.UI.details.key')=='recipient' and not B.ev('EPUGuildToday:IsShown()'))
B.ex('''
__ns.ShowTodayTasks()
local oldCreate=CreateFrame;__made=0
CreateFrame=function(...) __made=__made+1;return oldCreate(...) end
local mt=getmetatable(UIParent);local oldFont=mt.CreateFontString;local oldTexture=mt.CreateTexture
mt.CreateFontString=function(...) __made=__made+1;return oldFont(...) end
mt.CreateTexture=function(...) __made=__made+1;return oldTexture(...) end
for i=1,30 do EPUGuildToday:Refresh() end
''')
check('repeated Today refresh creates no widgets',B.ev('__made')==0)
B.ex("for i=1,30 do __ns.G().requests['more'..i]={who=__ns.me,item=2589,qty=1,status='pending',t=__now,u=__now} end;EPUGuildToday:Refresh()")
check('short dashboard caps displayed cards while retaining honest total',B.ev('#EPUGuildToday.cards')==24 and B.ev('EPUGuildToday.total')>24)
check('request backlog cannot hide all event or materials workflows',B.ev("(function() local event,mats=false,false;for _,r in ipairs(EPUGuildToday.cards) do event=event or r.id=='event:dungeon';mats=mats or r.id=='material:2589' end;return event and mats end)()"))
B.ex('EPUGuildToday.next:Click()')
check('actual dashboard pager reaches next card group',B.ev('EPUGuildToday.page')==2)
B.ex('EPUGuildToday.previous:Click()')
check('actual Previous restores first card group',B.ev('EPUGuildToday.page')==1)
B.ex('__stockCalls=0;__stock=__ns.BankStockEvidence;__ns.BankStockEvidence=function(item) __stockCalls=__stockCalls+1;return __stock(item) end;__ns.TodayTasks(24);__ns.BankStockEvidence=__stock')
check('one dashboard build reuses stock evidence for repeated item requests',B.ev('__stockCalls')==3)
B.ex('__sent=#__out;__before=__ns.Canonical(__ns.G());__ns.TodayTasks(24)')
check('building cards sends no messages and mutates no shared records',B.ev('#__out==__sent and __ns.Canonical(__ns.G())==__before'))
check('new card UI produces no runtime errors',(B.ev('__errors') or 0)==0)
if check.failed:sys.exit(1)
