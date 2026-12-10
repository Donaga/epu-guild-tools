"""Actual B10/B04 mail and optional B12 consumer across two synthetic clients."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(30)
for c in (A,B):c.ex('''
local g=__ns.G();g.requests={};g.bank={['Epu Bank']={items={[2589]=6,[4306]=2},seen={[2589]=true,[4306]=true},v=__now}}
g.kitTemplates.delivery={title='Delivery kit',lines={{item=2589,qty=10,mode='bank'},{item=4306,qty=4,mode='bank'}},t=__now}
function __options() return {template='delivery',recipient='Tyler Baker',wait=true,counts={[2589]=2,[4306]=0},mats='me'} end
function __kit() return __ns.PreviewKitBuilder(__options()) end
function __group() for _,v in ipairs(__ns.FulfillmentQueueSnapshot().groups) do if v.recipient=='Tyler Baker' then return v end end end
function __detclick(label) local d=__ns.UI.details;for i=1,d.used.btn do local b=d.pools.btn[i];if b.text:GetText()==label then b:Click();return true end end end
''')
B.ex('__bags[0]={{2589,2}};__initial=__kit();__plan=__ns.CommitKitBuilder(__initial)')
ids=[B.ev(f'__ns.cdb.kitBuilder.plans[__plan].batch.ids[{i}]') for i in (1,2)]
check('actual member kit starts with exact missing pending children',B.ev('__ns.KitBuilderProgress(__plan).requested==12'))
check('both pending children reach officer through existing transport',tick_until(lambda:all(A.ev('__ns.G().requests['+repr(i)+']~=nil') for i in ids),60))
A.ex('''
MailFrame._shown=true;SendMailFrame._shown=true;__money=100000;__bags[0]={{2589,6},{4306,2}}
GetSendMailMoney=function() return 0 end;GetSendMailCOD=function() return 0 end
GetSendMailPrice=function() local n=0;for _ in pairs(__mailSlots) do n=n+1 end;return n*30 end
for id,r in pairs(__ns.G().requests) do if r.who=='Tyler Baker' then __ns.SetRequestStatus(id,'approved') end end
__ns.OpenFulfillmentRecipient('Tyler Baker');__prepared=__detclick('Prepare draft')
''')
check('real combined queue review prepares only carried partial quantities',A.ev('__prepared==true and __group().ready==8 and __group().missing==4'))
check('preparing mail alone never credits kit delivery',B.ev('__ns.KitBuilderProgress(__plan).delivered==0'))
A.ex("SendMail('Tyler Baker');__advance(1)")
check('real mail success records partial delivery on member client',tick_until(lambda:B.ev('__ns.KitBuilderProgress(__plan).delivered==8 and __ns.KitBuilderProgress(__plan).remaining==4'),60))
B.ex('__after=__kit()')
check('mail not yet collected does not become newly missing kit demand',B.ev('__after.rows[1].missing==0 and __after.rows[2].missing==0'))
check('partial-mail re-review creates no duplicate requests',B.ev('__after.count==0 and __after.blocker~=nil'))
if B.ev('type(__ns.PreviewRestockTarget)=="function"'):
    B.ex('__forecast=__ns.PreviewRestockTarget(2589,__options())')
    check('actual B12 selected kit does not duplicate mailed units',B.ev('__forecast.kit.units==0 and __forecast.ledger.requested==2'))
else:print('SKIP optional B12 partial-mail consumer; integrate RestockTargets to verify it.')
check('fulfillment credit is explicitly distinct from carried inventory',B.ev('__after.rows[1].have==2 and __after.rows[1].recordedCredit==6') and 'not carried inventory' in B.ev('__after.rows[1].source'))
B.ex('__bags[0]={{2589,8},{4306,2}};__collected=__kit()')
check('collecting mailed items does not double count carried and fulfillment credit',B.ev('__collected.rows[1].missing==0 and __collected.rows[1].goalCovered==8'))
B.ex('__bags[0]={{2589,2}}')
A.ex("__bags[0]={{2589,2},{4306,2}};__ns.OpenFulfillmentRecipient('Tyler Baker');__detclick('Prepare draft');SendMail('Tyler Baker');__advance(1)")
check('second real delivery resolves exact remaining child quantities',tick_until(lambda:B.ev('__ns.KitBuilderProgress(__plan).delivered==12 and __ns.KitBuilderProgress(__plan).remaining==0'),60))
B.ex('__done=__kit();__before=0;for _ in pairs(__ns.G().requests) do __before=__before+1 end;__ns.ShowKitBuilderTracking(__plan);EPUGuildKitTracking.archive:Click()')
check('completed tracked goal does not silently create a fresh inventory resupply',B.ev('__done.count==0 and __done.rows[1].missing==0'))
check('fresh-cycle control requires an explicit second acknowledgement',B.ev('EPUGuildKitTracking.archiveConfirm==__plan and __ns.cdb.kitBuilder.plans[__plan].closed~=true'))
B.ex('EPUGuildKitTracking.archive:Click();__afterCount=0;for _ in pairs(__ns.G().requests) do __afterCount=__afterCount+1 end')
check('fresh-cycle acknowledgement preserves archived history and creates no requests',B.ev('__ns.cdb.kitBuilder.plans[__plan].closed==true and __afterCount==__before and EPUGuildKitBuilder:IsShown()'))
B.ex('EPUGuildKitBuilder.review:Click()')
check('fresh cycle reviews current carried counts without old goal credit',B.ev('EPUGuildKitBuilder.report.cycle==nil and EPUGuildKitBuilder.report.rows[1].missing==8 and EPUGuildKitBuilder.report.rows[1].recordedCredit==0'))
# A stock-capped first batch can be topped up within the same private goal.
E=Client('Chris Stone');E.ex('''
local g=__ns.G();g.requests={};g.bank={['Epu Bank']={items={[2589]=4},seen={[2589]=true},v=__now}}
g.kitTemplates.topup={title='Topup kit',lines={{item=2589,qty=10,mode='bank'}},t=__now}
function __top() return __ns.PreviewKitBuilder({template='topup',recipient=__ns.me,mats='me'}) end
__first=__top();__cycle=__ns.CommitKitBuilder(__first);__id=__ns.cdb.kitBuilder.plans[__cycle].batch.ids[1]
g.requests[__id].status='filled';g.requests[__id].delivered=4;g.bank['Epu Bank'].items[2589]=6
__topup=__top();__same=__ns.CommitKitBuilder(__topup)
''')
check('topup requests only original uncovered goal after exact delivered credit',E.ev('__topup.rows[1].recordedCredit==4 and __topup.rows[1].missing==6 and __topup.rows[1].request==6'))
check('topup appends related pending child to same private kit cycle',E.ev('__same==__cycle and #__ns.cdb.kitBuilder.plans[__cycle].extraBatches==1 and __ns.KitBuilderProgress(__cycle).requested==10 and __ns.KitBuilderProgress(__cycle).delivered==4 and __ns.KitBuilderProgress(__cycle).remaining==6'))
check('active cycle cannot be archived to discard pending work',E.ev('__ns.CloseKitBuilderCycle(__cycle)')[0] is False)
E.ex('__id2=__ns.cdb.kitBuilder.plans[__cycle].extraBatches[1].ids[1];__saved=__ns.G().requests[__id2];__ns.G().requests[__id2]=nil;__unknown=__top()')
check('missing tracked child blocks guessed goal credit and new allocation',E.ev('__unknown.rows[1].missing==nil and __unknown.count==0'))
if E.ev('type(__ns.PreviewRestockTarget)=="function"'):
    check('actual B12 refuses unknown tracked delivery coverage',E.ev('__ns.PreviewRestockTarget(2589,{template="topup",recipient=__ns.me,mats="me"})')[0] is None)
E.ex('__ns.G().requests[__id2]=__saved;__saved.qty=7;__changed=__top()')
check('changed tracked child quantity needs explicit goal review',E.ev('__changed.rows[1].missing==nil and __changed.count==0'))
check('no runtime errors in composed actual workflows',all((c.ev('__errors') or 0)==0 for c in (A,B,E)))
F=Client('Pip Baker');F.ex('''
local g=__ns.G();g.requests={outside={who='Tyler Baker',to='Pip Baker',item=2589,qty=5,status='approved',t=__now,u=__now,by='Chris Baker'}}
g.bank={['Epu Bank']={items={[2589]=5,[4306]=5},seen={[2589]=true,[4306]=true},v=__now}}
g.kitTemplates.existing={title='Existing incoming',lines={{item=2589,qty=5,mode='bank'},{item=4306,qty=2,mode='bank'}},t=__now}
function __existing() return __ns.PreviewKitBuilder({template='existing',recipient=__ns.me,mats='me'}) end
__first=__existing();__cycle=__ns.CommitKitBuilder(__first);g.requests.outside.status='filled';g.requests.outside.delivered=5;__after=__existing()
''')
check('exact pre-existing incoming request fulfillment is credited once',F.ev('__after.rows[1].recordedCredit==5 and __after.rows[1].missing==0'))
F.ex('__ns.G().requests.outside.to="Chris Baker";__changed=__existing()')
check('changed incoming recipient cannot supply goal credit',F.ev('__changed.rows[1].missing==nil and __changed.count==0'))
# Failed top-up queue stays grouped and retries only the same new child IDs.
G=Client('Chris Stone');G.ex('''
local g=__ns.G();g.requests={};g.bank={['Epu Bank']={items={[2589]=3},seen={[2589]=true},v=__now}}
g.kitTemplates.topup={title='Queue topup',lines={{item=2589,qty=5,mode='bank'}},t=__now}
function __top() return __ns.PreviewKitBuilder({template='topup',recipient=__ns.me,mats='me'}) end
__first=__top();__cycle=__ns.CommitKitBuilder(__first);local id=__ns.cdb.kitBuilder.plans[__cycle].batch.ids[1];g.requests[id].status='filled';g.requests[id].delivered=3
__send=__ns.Send;__ns.Send=function() return false end;__topup=__top();__same=__ns.CommitKitBuilder(__topup);__failed=__ns.KitBuilderProgress(__cycle)
''')
check('refused topup remains in same cycle with exact queue evidence',G.ev('__same==__cycle and __failed.requested==5 and __failed.delivered==3 and __failed.queueUnconfirmed==1'))
G.ex('__before=0;for _ in pairs(__ns.G().requests) do __before=__before+1 end;__ns.Send=__send;__retry=__ns.RetryKitBuilder(__cycle);__after=0;for _ in pairs(__ns.G().requests) do __after=__after+1 end')
check('topup retry queues same child without duplicating original batch',G.ev('__retry==true and __before==__after and __ns.KitBuilderProgress(__cycle).queueUnconfirmed==0'))
H=Client('Chris Baker');H.ex('''
local g=__ns.G();g.requests={};g.bank={['Epu Bank']={items={[2589]=30},seen={[2589]=true},v=__now}}
g.kitTemplates.identity={title='Linen kit',lines={{item=2589,qty=5,mode='bank'}},by=__ns.me,t=__now};__bags[0]={}
__r=__ns.PreviewKitBuilder({template='identity',recipient=__ns.me,mats='me'});__plan=__ns.CommitKitBuilder(__r)
__id=__ns.cdb.kitBuilder.plans[__plan].batch.ids[1];__original=__ns.Deserialize(__ns.Serialize(g.requests[__id]));g.requests[__id].item=4306;g.requests[__id].status='filled';__p=__ns.KitBuilderProgress(__plan)
''')
check('different item plus filled cannot credit original kit delivery',H.ev('__p.delivered==0 and __p.unknown==1 and __p.goalUncertain and __p.rows[1].expectedItem==2589'))
H.ex('__ns.G().requests[__id]=__ns.Deserialize(__ns.Serialize(__original));__ns.G().requests[__id].crafter="Tyler Baker";__ns.G().requests[__id].key="item:2589";__ns.G().requests[__id].mats="bank";__ns.G().requests[__id].status="filled";__p=__ns.KitBuilderProgress(__plan)')
check('bank-to-craft assignment mutation cannot credit delivery',H.ev('__p.delivered==0 and __p.unknown==1 and __p.goalUncertain'))
H.ex('__ns.G().requests[__id]=__ns.Deserialize(__ns.Serialize(__original));__ns.G().requests[__id].key="spell:Other";__ns.G().requests[__id].status="filled";__p=__ns.KitBuilderProgress(__plan)')
check('changed recipe key cannot credit original delivery',H.ev('__p.delivered==0 and __p.unknown==1 and __p.goalUncertain'))
H.ex('__ns.G().requests[__id]=__ns.Deserialize(__ns.Serialize(__original));__ns.G().requests[__id].qty=7;__ns.G().requests[__id].status="filled";__p=__ns.KitBuilderProgress(__plan)')
check('changed child quantity is explicitly unknown with original/current evidence',H.ev('__p.delivered==0 and __p.unknown==1 and __p.rows[1].expectedQty==5 and __p.rows[1].actualQty==7'))
H.ex('__ns.ShowKitBuilderTracking(__plan)')
check('actual tracking shows changed quantity warning without completion amount',H.ev('EPUGuildKitTracking.rows[1].text:GetText():find("original quantity 5, current 7",1,true)~=nil and EPUGuildKitTracking.current.delivered==0'))
H.ex('''
local g=__ns.G();g.recipes['Tyler Baker']={t=__now,profs={Tailoring={items={2996},rank=100}}};g.recipes['Pip Baker']={t=__now,profs={Tailoring={items={2996},rank=100}}};__ns.recipeIndex=nil
__craft=__ns.SavePrivateKit(nil,'Assigned craft',{{item=2996,qty=2,mode='craft'}})
__r=__ns.PreviewKitBuilder({template=__craft,recipient=__ns.me,mats='me',assignments={[2996]='Tyler Baker'}});__craftPlan=__ns.CommitKitBuilder(__r)
__craftID=__ns.cdb.kitBuilder.plans[__craftPlan].batch.ids[1];__craftOriginal=__ns.Deserialize(__ns.Serialize(g.requests[__craftID]));g.requests[__craftID].crafter='Pip Baker';g.requests[__craftID].status='filled';__p=__ns.KitBuilderProgress(__craftPlan)
''')
check('different eligible crafter still cannot credit the original assigned child',H.ev('__p.delivered==0 and __p.unknown==1 and __p.goalUncertain'))
H.ex('__ns.G().requests[__craftID]=__ns.Deserialize(__ns.Serialize(__craftOriginal));__ns.G().requests[__craftID].mats="bank";__ns.G().requests[__craftID].status="filled";__p=__ns.KitBuilderProgress(__craftPlan)')
check('changed material-supplier mode cannot credit original craft delivery',H.ev('__p.delivered==0 and __p.unknown==1 and __p.goalUncertain'))
print(f"\n{check.failed} failed")
sys.exit(1 if check.failed else 0)
