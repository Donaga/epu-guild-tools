"""B02 v1: disposable authenticated clients, replay permutations and real mail hooks."""
from simcore import *


def fixture(name='Chris Baker'):
    c=Client(name)
    c.ex("""
__advance(120);MailFrame._shown=true;__money=100000
GetSendMailMoney=function() return __mailMoney or 0 end
GetSendMailCOD=function() return __mailCOD or 0 end
GetSendMailPrice=function() local n=0 for _ in pairs(__mailSlots) do n=n+1 end return n*30 end
__ns.G().requests={a={who='Tyler Baker',item=2589,qty=5,delivered=1,status='approved',t=__now-3,u=__now,by='Chris Baker'}}
__bags[0]={{2589,20}}
function __record() return __ns.G().deliveryClaimsV1.requests.a[__ns.me] end
function __attached() local n=0 for _,s in pairs(__mailSlots) do n=n+s[2] end return n end
function __has(r,text) for _,s in ipairs(r.blockers) do if s:find(text,1,true) then return true end end return false end
""")
    return c

A=fixture();B=fixture('Epu Bank')
clients.update({A.name:A,B.name:B})
A.ex('__before=__ns.Canonical(__ns.G().requests);__ok,__message=__ns.ClaimDelivery("a");__claim=__ns.Serialize(__record())')
check('trusted officer records five-minute advisory claim',A.ev('__ok and __record().expires-__record().issued==300 and __ns.DeliveryClaimEvidence("a").status=="mine"'))
check('claim never changes request or delivery status',A.ev('__before==__ns.Canonical(__ns.G().requests)'))
check('queued announcement never claims acknowledgement','not acknowledgement' in A.ev('__message'))
check('authenticated comm transport reaches competing bank owner',tick_until(lambda:B.ev('__ns.DeliveryClaimEvidence("a").status')=='other',20))
check('evidence never asserts exclusivity',B.ev('not __ns.DeliveryClaimEvidence("a").exclusive'))
check('known other claim refuses new local claim',not B.ev('(__ns.ClaimDelivery("a"))'))
B.ex('__preview=__ns.MemberMailPreflight("Tyler Baker");__n=__ns.MailMemberRequests("Tyler Baker",__preview)')
check('real preflight blocks another owner before bag mutations',B.ev('not __preview.canPrepare and __n==nil and __attached()==0 and __bags[0][1][2]==20'))
A.ex('__ok=__ns.ReleaseDeliveryClaim("a");__release=__ns.Serialize(__record())')
check('only own record becomes a release tombstone',A.ev('__ok and not __record().on'))
check('release reaches the other client',tick_until(lambda:B.ev('__ns.DeliveryClaimEvidence("a").status')=='none',20))
claim=A.ev('__claim');release=A.ev('__release')
for c in (A,B):
    c.rt.globals()['__oldPayload']=claim
    c.ex('__accepted=__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__ns.Deserialize(__oldPayload)},"GUILD")')
    check(c.name+' rejects older claim after release',c.ev('not __accepted and __ns.DeliveryClaimEvidence("a").status=="none"'))

# Claims made before either participant receives the other are not exclusive.
clients.clear();C=fixture();D=fixture('Epu Bank')
clients.update({C.name:C,D.name:D})
for c in (C,D):c.ex('__ok=__ns.ClaimDelivery("a")')
check('isolated clients can both record an advisory claim',C.ev('__ok') and D.ev('__ok'))
check('simultaneous claims converge to explicit competition',tick_until(lambda:all(c.ev('__ns.DeliveryClaimEvidence("a").status')=='competing' for c in (C,D)),20))
check('all clients list competing owners in deterministic order',C.ev('__ns.Canonical(__ns.DeliveryClaimEvidence("a").active)')==D.ev('__ns.Canonical(__ns.DeliveryClaimEvidence("a").active)'))
C.ex('__ns.ReleaseDeliveryClaim("a")')
check('one release leaves the other owner active',tick_until(lambda:D.ev('__ns.DeliveryClaimEvidence("a").status')=='mine',20))
check('release never modifies another owner record',C.ev('__ns.G().deliveryClaimsV1.requests.a["Epu Bank"].on'))

# Arrival order and same-revision release collisions converge.
clients.clear()
for reverse in (False,True):
    c=fixture('Epu Bank');c.rt.globals()['__claim']=claim;c.rt.globals()['__release']=release
    c.ex('__active=__ns.Deserialize(__claim);__off=__ns.Deserialize(__release);__off.revision=__active.revision')
    for record in (['__off','__active'] if reverse else ['__active','__off']):
        c.ex('__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record='+record+'},"GUILD")')
    check('release wins equal revision regardless of arrival '+str(reverse),c.ev('not __ns.G().deliveryClaimsV1.requests.a["Chris Baker"].on'))

# Authentication and strict protocol shape; no owner may erase another owner.
for label,mutation,sender,channel in [
 ('spoofed owner','r.owner="Epu Bank"','Chris Baker','GUILD'),
 ('unknown sender','r.owner="Outsider"','Outsider','GUILD'),
 ('untrusted sender','r.owner="Tyler Baker"','Tyler Baker','GUILD'),
 ('unsupported schema','r.v=2','Chris Baker','GUILD'),
 ('future record','r.issued=__now+31;r.revision=r.issued;r.expires=r.issued+300','Chris Baker','GUILD'),
 ('expired record','r.issued=__now-301;r.revision=r.issued;r.expires=r.issued+300','Chris Baker','GUILD'),
 ('extended lease','r.expires=r.issued+301','Chris Baker','GUILD'),
 ('invalid quantity','r.remaining=0','Chris Baker','GUILD'),
 ('invalid token','r.requestToken={}','Chris Baker','GUILD'),
 ('wrong channel','r.v=1','Chris Baker','PARTY'),
]:
    c=fixture('Epu Bank');c.rt.globals()['__claim']=claim
    c.ex('local r=__ns.Deserialize(__claim);'+mutation+';__accepted=__ns.MergeDeliveryClaim('+repr(sender)+',{v=1,guild=__ns.GuildKey(),record=r},'+repr(channel)+')')
    check(label+' is rejected',c.ev('not __accepted and __ns.G().deliveryClaimsV1==nil'))

for label,change in [('request revision','r.u=r.u+1'),('recipient','r.to="Pip Baker"'),('remaining','r.delivered=2'),('item','r.item=4306'),('status','r.status="filled"')]:
    c=fixture();c.ex('__ns.ClaimDelivery("a");local r=__ns.G().requests.a;'+change+';__e=__ns.DeliveryClaimEvidence("a")')
    check(label+' invalidates the claim',c.ev('#__e.active==0 and __e.records[1].status=="request_changed"'))
c=fixture();c.ex('__ns.ClaimDelivery("a");__now=__now+301;__e=__ns.DeliveryClaimEvidence("a")')
check('expiry is derived without automatic renewal or request edits',c.ev('__e.status=="none" and __e.records[1].status=="expired" and __ns.G().requests.a.delivered==1'))
c.ex('__ok=__ns.ClaimDelivery("a")')
check('expired claim can be explicitly renewed with a new revision',c.ev('__ok and __ns.DeliveryClaimEvidence("a").status=="mine"'))
c=fixture('Epu Bank');c.rt.globals()['__claim']=claim
c.ex('__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__ns.Deserialize(__claim)},"GUILD");__ns.roster["Chris Baker"].rank=4;__ns.roster["Chris Baker"].rankName="Member"')
check('revoked authority is excluded at read time',c.ev('__ns.DeliveryClaimEvidence("a").records[1].status=="authority_changed"'))
c.rt.globals()['__release']=release
c.ex('__ok=__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__ns.Deserialize(__release)},"GUILD")')
check('revoked owner can still release its existing record',c.ev('__ok and not __ns.G().deliveryClaimsV1.requests.a["Chris Baker"].on'))

# Real B01 preparation and actual-draft validation wrappers.
for label,change in [('new claim','__ns.ClaimDelivery("a")'),('request change','__ns.G().requests.a.u=__now+1'),('inventory change','__bags[0][1][2]=2')]:
    c=fixture();c.ex('__p=__ns.MemberMailPreflight("Tyler Baker");'+change+';__n,__fresh,__why=__ns.MailMemberRequests("Tyler Baker",__p)')
    check(label+' invalidates retained preparation preview',c.ev('__n==nil and __why=="stale" and __attached()==0'))
c=fixture();c.ex('__ns.ClaimDelivery("a");__p=__ns.MemberMailPreflight("Tyler Baker");__n,__review=__ns.MailMemberRequests("Tyler Baker",__p)')
check('unchanged own advisory claim permits B01 preparation',c.ev('__n==4 and __review.canSend and __attached()==4'))
check('prepared draft still leaves the request undelivered',c.ev('__ns.G().requests.a.delivered==1 and __ns.G().requests.a.status=="approved"'))
c.ex('__ns.ReleaseDeliveryClaim("a");__r=__ns.ValidateMemberMailDraft()')
check('claim release after preparation blocks the final review',c.ev('not __r.canSend and __has(__r,"claim evidence changed")'))
for label,change,reason in [('recipient','SendMailNameEditBox:SetText("Pip Baker")','Recipient changed'),('quantity','__mailSlots[1][2]=3','Attachments changed'),('request','__ns.G().requests.a.u=__now+1','Requests changed'),('expiry','__now=__now+301','claim evidence changed')]:
    c=fixture();c.ex('__ns.ClaimDelivery("a");__p=__ns.MemberMailPreflight("Tyler Baker");__ns.MailMemberRequests("Tyler Baker",__p);'+change+';__r=__ns.ValidateMemberMailDraft()')
    check('final '+label+' revalidation remains effective',c.ev('not __r.canSend and __has(__r,'+repr(reason)+')'))

c=fixture();c.rt.globals()['__claim']=claim
c.ex("""
__ns.ClaimDelivery('a');__p=__ns.MemberMailPreflight('Tyler Baker');__ns.MailMemberRequests('Tyler Baker',__p)
local r=__ns.Deserialize(__claim);r.owner='Epu Bank';__ns.MergeDeliveryClaim('Epu Bank',{v=1,guild=__ns.GuildKey(),record=r},'GUILD')
""")
check('post-prepare competing claim refreshes the visible native warning',c.ev('EPUGuildBankMailReview.warning:GetText():find("Competing advisory claims",1,true)~=nil and __attached()==4 and __ns.G().requests.a.delivered==1'))

# A genuinely new client can ask the original owner; replies do not relay others.
clients.clear();E=fixture();F=fixture('Epu Bank')
E.ex('__ns.ClaimDelivery("a");__out={}')
clients.update({E.name:E,F.name:F});F.ex('__ns.RefreshDeliveryClaims()')
check('explicit refresh obtains direct owner evidence',tick_until(lambda:F.ev('__ns.DeliveryClaimEvidence("a").status')=='other',20))
E.ex('__out={};__ns.comm.v("Epu Bank",{v=1,guild=__ns.GuildKey(),query=true},"WHISPER");__count=#__out;__ns.comm.v("Epu Bank",{v=1,guild=__ns.GuildKey(),query=true},"WHISPER")')
check('repeated query is throttled',E.ev('#__out==__count'))

# Replay bounds, persisted tombstones, storage limits and read-only evidence.
c=fixture();c.ex('__ns.ClaimDelivery("a");__ns.ReleaseDeliveryClaim("a");__saved=__ns.Serialize(__ns.G().deliveryClaimsV1)')
restored=fixture();restored.rt.globals()['__saved']=c.ev('__saved');restored.rt.globals()['__claim']=claim
restored.ex('__ns.G().deliveryClaimsV1=__ns.Deserialize(__saved);__ok=__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__ns.Deserialize(__claim)},"GUILD")')
check('persisted tombstone rejects replay after reload',restored.ev('not __ok and __ns.DeliveryClaimEvidence("a").status=="none"'))
restored.ex('__now=__now+1000;__ns.ClaimDelivery("a");__before=__ns.Canonical(__ns.G());__ns.DeliveryClaimEvidence("a")')
check('old tombstone can be pruned after every old lease expired',restored.ev('__ns.DeliveryClaimEvidence("a").status=="mine"'))
check('evidence reads do not mutate stored guild state',restored.ev('__before==__ns.Canonical(__ns.G())'))
restored.ex('__ok=__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__ns.Deserialize(__claim)},"GUILD")')
check('old claim still rejected after tombstone replay window',restored.ev('not __ok'))
c=fixture();c.rt.globals()['__claim']=claim
c.ex("""
for i=1,65 do local r=__ns.Deserialize(__claim);r.request='quota'..i;__last=__ns.MergeDeliveryClaim('Chris Baker',{v=1,guild=__ns.GuildKey(),record=r},'GUILD') end
__count=0;for _ in pairs(__ns.G().deliveryClaimsV1.requests) do __count=__count+1 end
""")
check('per-owner storage is capped at 64 records',c.ev('__count==64 and not __last'))
c.ex("local r=__ns.G().deliveryClaimsV1.requests.quota1['Chris Baker'];r=__ns.Deserialize(__ns.Serialize(r));r.on=false;r.expires=__now;r.issued=__now;r.revision=r.revision+1;__ok=__ns.MergeDeliveryClaim('Chris Baker',{v=1,guild=__ns.GuildKey(),record=r},'GUILD')")
check('release remains possible at storage capacity',c.ev('__ok'))
for label,change in [('alias recipient','__ns.G().requests.a.to="Tyler"'),('pending request','__ns.G().requests.a.status="pending"'),('service request','__ns.G().requests.a.item=nil'),('no guild','IsInGuild=function() return false end'),('unconfirmed request','__ns.Unconf=function() return true end')]:
    c=fixture();c.ex(change+';__ok=__ns.ClaimDelivery("a")')
    check(label+' cannot create a claim',c.ev('not __ok and __ns.G().deliveryClaimsV1==nil'))
c=fixture();c.ex('__ns.ClaimDelivery("a");__now=__now-31')
check('clock rollback does not present future evidence as active',c.ev('__ns.DeliveryClaimEvidence("a").records[1].status=="clock_uncertain"'))
c=fixture();c.ex('local send=SendMail;local click=SendMailMailButton and SendMailMailButton:GetScript("OnClick");__nativeSend=send;__ns.ClaimDelivery("a");__ns.ReleaseDeliveryClaim("a")')
check('claims never replace native SendMail',c.ev('SendMail==__nativeSend'))

# Query responses contain only the sender-owned records and obey throttling.
c=fixture();c.rt.globals()['__claim']=claim
c.ex("""
__ns.ClaimDelivery('a');local r=__ns.Deserialize(__claim);r.owner='Epu Bank';__ns.MergeDeliveryClaim('Epu Bank',{v=1,guild=__ns.GuildKey(),record=r},'GUILD')
__sent={};__ns.Send=function(k,p,ch,to) __sent[#__sent+1]={k=k,p=p,ch=ch,to=to} end
__ns.comm.v('Epu Bank',{v=1,guild=__ns.GuildKey(),query=true},'WHISPER');__first=#__sent
__ns.comm.v('Epu Bank',{v=1,guild=__ns.GuildKey(),query=true},'WHISPER')
""")
check('refresh replies only with its own direct-author record',c.ev('__first==1 and __sent[1].p.record.owner=="Chris Baker" and __sent[1].ch=="WHISPER" and __sent[1].to=="Epu Bank"'))
check('query throttling actually suppresses a second response',c.ev('#__sent==1'))
c.ex('__now=__now+31;__ns.comm.v("Epu Bank",{v=1,guild=__ns.GuildKey(),query=true},"WHISPER")')
check('query can refresh again after cooldown',c.ev('#__sent==2'))

# Render actual request-details controls without editing shared navigation.
c=fixture();c.ex('__ns.UI:Show();__ns.UI:SetView("requests");__ns.UI:OpenDetails("request","a")')
# Independently capture the installed hook's real action callbacks.
c.ex("""
__buttons={};__texts={}
local d={stockEvidenceShown={[2589]=true},Gap=function() end,Section=function() end,Text=function(_,s) __texts[#__texts+1]=s end,Buttons=function(_,rows) for _,r in ipairs(rows) do __buttons[r[1]]=r[2] end end}
__ns.AddPersonalActions('request','a',d)
__buttons['Claim / renew (5 min)']()
__ns.AddPersonalActions('request','a',d)
""")
check('real details hook offers explicit claim refresh and release controls',c.ev('__ns.UI.details.kind=="request" and __buttons["Refresh claims"]~=nil and __buttons["Release my claim"]~=nil and __ns.DeliveryClaimEvidence("a").status=="mine"'))
c.ex('__buttons["Release my claim"]()')
check('release control uses owner-only API',c.ev('__ns.DeliveryClaimEvidence("a").status=="none"'))
check('no runtime errors',all((x.ev('__errors') or 0)==0 and not x.ev('__ns.lastMessageError') for x in (A,B,C,D,E,F,c)))
sys.exit(1 if check.failed else 0)
