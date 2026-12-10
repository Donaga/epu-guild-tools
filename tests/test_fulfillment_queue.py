"""B04 actual queue controls and recovery use current B01/B02 evidence only."""
from simcore import *


def fixture():
    c=Client('Chris Baker')
    c.ex("""
__advance(120);MailFrame._shown=true;SendMailFrame._shown=true;__money=100000
GetSendMailMoney=function() return __mailMoney or 0 end
GetSendMailCOD=function() return __mailCOD or 0 end
GetSendMailPrice=function() local n=0 for _ in pairs(__mailSlots) do n=n+1 end return n*30 end
__ns.G().requests={
 a={who='Tyler Baker',item=2589,qty=5,delivered=2,status='approved',t=__now-3,u=__now,by='Chris Baker'},
 b={who='Tyler Baker',item=4306,qty=4,status='approved',t=__now-2,u=__now,by='Epu Bank'},
 c={who='Pip Baker',item=2589,qty=2,status='pending',t=__now-1,u=__now}}
__bags[0]={{2589,20},{4306,20}}
function __group(who) for _,r in ipairs(__ns.FulfillmentQueueSnapshot().groups) do if r.recipient==who then return r end end end
function __button(who) for _,r in ipairs(EPUGuildDeliveries.rows) do if r.group.recipient==who then return r.button end end end
function __detclick(label) local d=__ns.UI.details; for i=1,d.used.btn do local b=d.pools.btn[i];if b.text:GetText()==label then b:Click();return true end end end
function __dettext() local t={};local d=__ns.UI.details;for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end;return table.concat(t,' / ') end
function __attached() local n=0 for _,s in pairs(__mailSlots) do n=n+s[2] end return n end
""")
    return c

A=fixture();A.ex('__before=__ns.Canonical(__ns.G().requests);SlashCmdList.EPUGUILD("deliveries")')
check('/epu deliveries opens the real pooled window',A.ev('EPUGuildDeliveries:IsShown() and #EPUGuildDeliveries.rows==2'))
check('queue groups current remaining requests by full recipient',A.ev('EPUGuildDeliveries.snapshot.requestCount==3 and EPUGuildDeliveries.snapshot.approved==2 and EPUGuildDeliveries.snapshot.pending==1 and EPUGuildDeliveries.snapshot.remaining==9'))
check('multi-item recipient exposes quantities and recorded approvers',A.ev('#__group("Tyler Baker").items==2 and __group("Tyler Baker").ready==7 and __group("Tyler Baker").approvals[1].by=="Chris Baker"'))
check('pending requests are separate from approved carried stock',A.ev('__group("Pip Baker").pending==1 and __group("Pip Baker").ready==0'))
check('viewing queue changes no requests and does not auto-claim',A.ev('__before==__ns.Canonical(__ns.G().requests) and __ns.G().deliveryClaimsV1==nil and __attached()==0'))
A.ex('__button("Tyler Baker"):Click()')
check('row action opens fresh existing combined preview',A.ev('__ns.UI.details.kind=="membermail" and __ns.UI.details.key=="Tyler Baker" and __attached()==0'))
check('private resume stores only version guild recipient',A.ev('__ns.cdb.fulfillmentResume.recipient=="Tyler Baker" and __ns.cdb.fulfillmentResume.guild==__ns.GuildKey() and __ns.cdb.fulfillmentResume.v==1'))
A.ex('__detclick("Prepare draft")')
check('existing explicit Prepare draft handles multi-item quantities',A.ev('__attached()==7 and __ns.UI.details.kind=="membermaildraft"'))
check('prepared queue counts actual attachments instead of double-counting bag shortages',A.ev('__group("Tyler Baker").ready==7 and __group("Tyler Baker").missing==0 and __group("Tyler Baker").quantityBasis=="attached in current draft"'))
check('prepared/claimed/viewed are never marked delivered',A.ev('__ns.G().requests.a.delivered==2 and __ns.G().requests.b.delivered==nil and __ns.G().requests.a.status=="approved"'))
A.ex('EPUGuildDeliveries:Refresh();__button("Tyler Baker"):Click()')
check('resume opens the actual current draft instead of making another',A.ev('__ns.UI.details.kind=="membermaildraft" and __attached()==7 and __group("Tyler Baker").draft~=nil'))
A.ex('SendMailNameEditBox:SetText("Pip Baker");__detclick("Recheck actual draft")')
check('changed recipient is visible on real draft review','Recipient changed' in A.ev('__dettext()'))
A.ex('__ns.G().requests.a.u=__now+1;EPUGuildDeliveries:Refresh();__button("Tyler Baker"):Click()')
check('changed request revision remains a real review blocker','Requests changed' in A.ev('__dettext()') and not A.ev('__group("Tyler Baker").draft.canSend'))

B=fixture();B.ex('SlashCmdList.EPUGUILD("deliveries");__button("Tyler Baker"):Click();__ns.G().requests.a.qty=6;__detclick("Prepare draft")')
check('stale existing Prepare callback cannot move bag items',B.ev('__attached()==0 and __bags[0][1][2]==20 and __ns.G().requests.a.status=="approved"'))
B.ex('__detclick("Prepare draft")')
check('fresh preview after stale rejection can be explicitly prepared',B.ev('__attached()==8'))

C=fixture();C.ex('SlashCmdList.EPUGUILD("deliveries");__stale=__button("Tyler Baker"):GetScript("OnClick");__ns.G().requests.a.to="Pip Baker";__ns.G().requests.b.to="Pip Baker";__stale()')
check('stale queue row cannot deliver to the old recipient',C.ev('__attached()==0 and __ns.FulfillmentResumeRecipient()==nil'))
C.ex('EPUGuildDeliveries:Refresh();__button("Pip Baker"):Click()')
check('updated row opens the newly recorded recipient',C.ev('__ns.UI.details.kind=="membermail" and __ns.UI.details.key=="Pip Baker"'))

D=fixture();D.ex('SlashCmdList.EPUGUILD("deliveries");__button("Tyler Baker"):Click();__detclick("Prepare draft");MailFrame._shown=false;__fire("MAIL_CLOSED");__advance(.3)')
check('mailbox closure leaves requests open and explains resume',D.ev('__ns.G().requests.a.delivered==2 and __group("Tyler Baker").status=="Mailbox closed" and __group("Tyler Baker").lastAttempt.state=="closed"'))
D.ex('MailFrame._shown=true;__mailSlots={};__fire("MAIL_SHOW");EPUGuildDeliveries.resume:Click()')
check('reopening resumes a fresh preview rather than trusting old draft',D.ev('__ns.UI.details.kind=="membermail" and __attached()==0'))

E=fixture();E.ex("""
SlashCmdList.EPUGUILD('deliveries');__button('Tyler Baker'):Click();__detclick('Prepare draft')
local after=C_Timer.After;C_Timer.After=function(d,f) if d~=.1 then after(d,f) end end
SendMail('Tyler Baker');C_Timer.After=after;__fire('MAIL_FAILED');EPUGuildDeliveries:Refresh()
""")
check('mail failure leaves actual attachments and requests open',E.ev('__attached()==7 and __ns.G().requests.a.delivered==2 and __ns.G().requests.b.delivered==nil'))
check('failed mail exposes a current draft recovery action',E.ev('__group("Tyler Baker").lastAttempt.state=="failed" and __group("Tyler Baker").recovery:find("Mail failed",1,true)~=nil'))
E.ex('__button("Tyler Baker"):Click()')
check('failure resume reviews retained draft without adding attachments',E.ev('__ns.UI.details.kind=="membermaildraft" and __attached()==7'))

F=fixture();F.ex("""
__bags[0]={{2589,2},{4306,1}};SlashCmdList.EPUGUILD('deliveries')
__partial=__group('Tyler Baker');__button('Tyler Baker'):Click();__detclick('Prepare draft')
SendMail('Tyler Baker');__advance(1);EPUGuildDeliveries:Refresh()
""")
check('partial stock is explicit before preparation',F.ev('__partial.ready==3 and __partial.missing==4 and __partial.status=="Partial stock ready"'))
check('partial success uses existing delivered accounting only',F.ev('__ns.G().requests.a.delivered==4 and __ns.G().requests.b.delivered==1 and __group("Tyler Baker").remaining==4'))
check('partial success leaves resumable outstanding quantities',F.ev('__ns.G().requests.a.status=="approved" and __ns.G().requests.b.status=="approved" and __group("Tyler Baker").lastAttempt.state=="send_reported"'))

G=fixture();G.ex("""
__ns.G().requests.b=nil;for i=2,16 do __bags[0][i]={4306,20} end;C_Container.GetContainerNumFreeSlots=function() return 0 end;C_Container.SplitContainerItem=function() end
SlashCmdList.EPUGUILD('deliveries');__button('Tyler Baker'):Click();__detclick('Prepare draft')
""")
check('failed split/full-bag-style pickup creates no false delivery',G.ev('__attached()==0 and __ns.G().requests.a.delivered==2 and __ns.G().requests.a.status=="approved"'))
check('preparation failure offers current locks/bag/draft recovery',G.ev('__group("Tyler Baker").lastAttempt.state=="prepare_blocked" and __group("Tyler Baker").recovery:find("bag space",1,true)~=nil'))

H=fixture();H.ex("""
__ns.ClaimDelivery('a');local own=__ns.G().deliveryClaimsV1.requests.a[__ns.me]
local r=__ns.Deserialize(__ns.Serialize(own));r.owner='Epu Bank';__ns.MergeDeliveryClaim('Epu Bank',{v=1,guild=__ns.GuildKey(),record=r},'GUILD')
SlashCmdList.EPUGUILD('deliveries');__conflict=__group('Tyler Baker');__button('Tyler Baker'):Click()
""")
check('queue includes real advisory claim conflict evidence',H.ev('__conflict.status=="Blocked" and __conflict.claims[1].status=="competing"'))
check('conflict review cannot offer a preparation action',not H.ev('__detclick("Prepare draft")') and H.ev('__attached()==0'))

I=fixture();I.ex('SlashCmdList.EPUGUILD("deliveries");__button("Pip Baker"):Click()')
check('pending recipient opens actual request approval review',I.ev('__ns.UI.details.kind=="request" and __ns.UI.details.key=="c"'))
I.ex('__detclick("Open deliveries")')
check('AddPersonalActions hook opens deliveries from request details',I.ev('EPUGuildDeliveries:IsShown()'))
I.ex('__ns.G().requests.a.to="Tyler";EPUGuildDeliveries:Refresh()')
check('short recipient alias is kept in request-review scope',I.ev('(function() for _,g in ipairs(EPUGuildDeliveries.snapshot.groups) do if g.key=="request:a" then return g.recipient==nil and g.status=="Requests need review" end end end)()'))

J=fixture();J.ex("""
SlashCmdList.EPUGUILD('deliveries');__button('Tyler Baker'):Click();__detclick('Prepare draft');SendMail('Tyler Baker');__advance(1);EPUGuildDeliveries:Refresh()
""")
check('fully satisfied recipient disappears based on current request records',J.ev('__group("Tyler Baker")==nil and EPUGuildDeliveries.snapshot.resume==nil'))
J.ex('EPUGuildDeliveries.forget:Click();__advance(.2)')
check('Forget choice clears only private resume selection',J.ev('__ns.cdb.fulfillmentResume==nil and __ns.G().requests.a.status=="filled"'))

L=fixture();L.ex('SlashCmdList.EPUGUILD("deliveries");__button("Tyler Baker"):Click();__fire("MAIL_FAILED")')
check('unrelated mail failure is not attributed to a merely viewed recipient',L.ev('__group("Tyler Baker").lastAttempt==nil'))
L.ex('__old=__button("Tyler Baker"):GetScript("OnClick");__ns.IsBankTrusted=function() return false end;__old()')
check('retained row callback rechecks lost bank authority',L.ev('__attached()==0 and __ns.G().requests.a.delivered==2'))
L.ex("local old=GetGuildInfo;GetGuildInfo=function(unit) local _,r,i=old(unit);return 'Other Guild',r,i end")
check('private resume does not cross guild boundaries',L.ev('__ns.FulfillmentResumeRecipient()==nil'))
M=fixture()
check('private resume choices do not cross character fixtures',M.ev('__ns.cdb.fulfillmentResume==nil'))
M.ex('__ns.G().bank["Epu Bank"]={v=__now,items={[2589]=500,[4306]=500}};__bags[0]={};__q=__group("Tyler Baker")')
check('recorded bank stock is never counted as carried items',M.ev('__q.ready==0 and __q.missing==7 and #__q.stock[2589]>0'))

# Large queue pagination creates at most four rows of widgets, then reuses them.
K=fixture();K.ex("""
local g=__ns.G();g.requests={}
for i=1,45 do local who=string.format('Recipient %02d',i);__ns.roster[who]={rank=3,rankName='Member',online=true}
g.requests['q'..i]={who=who,item=2589,qty=2,status='approved',t=__now,u=__now,by='Chris Baker'} end
SlashCmdList.EPUGUILD('deliveries');__pageOne=EPUGuildDeliveries.rows[1].key
EPUGuildDeliveries.next:Click();__pageTwo=EPUGuildDeliveries.rows[1].key
for i=1,15 do EPUGuildDeliveries.next:Click() end
__lastPage=EPUGuildDeliveries.page;__made=EPUGuildDeliveries.pool:Made()
for i=1,100 do EPUGuildDeliveries:Refresh() end
""")
check('pagination shows bounded distinct recipient pages',K.ev('__pageOne~=__pageTwo and __lastPage==12 and #EPUGuildDeliveries.rows==1'))
check('repeated queue refresh creates no new pooled widgets',K.ev('EPUGuildDeliveries.pool:Made()==__made and __made<=33'))
K.ex('EPUGuildDeliveries.scroll:SetVerticalScroll(99999);__ns.G().requests={};EPUGuildDeliveries:Refresh()')
check('shrinking queue clamps page and scroll',K.ev('EPUGuildDeliveries.page==1 and EPUGuildDeliveries.scroll:GetVerticalScroll()==0 and #EPUGuildDeliveries.rows==0'))
check('empty queue states current remaining-record basis',K.ev('EPUGuildDeliveries.snapshot.requestCount==0'))
check('no runtime errors',all((x.ev('__errors') or 0)==0 for x in (A,B,C,D,E,F,G,H,I,J,K,L,M)))
sys.exit(1 if check.failed else 0)
