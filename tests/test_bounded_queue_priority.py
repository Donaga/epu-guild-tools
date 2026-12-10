"""Actual paced pump: bounded reviewed work does not expire behind bulk snapshots."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(120)
for c in (A,B):
 c.ex("""
 local send=__ns.Send;__allowSend=false
 __ns.Send=function(...)if __allowSend then return send(...)end return false end
 __ns.G().bank={['Epu Bank']={items={[2589]=100,[4306]=100},seen={[2589]=true,[4306]=true},v=__now}}
 __ns.G().requests={claim={who='Tyler Baker',item=2589,qty=1,status='approved',by='Chris Baker',t=__now-1,u=__now}}
 """)
B.ex("""
 __observed={};local d=__ns.comm.D
 __ns.comm.D=function(sender,body,channel)
  if body.req then for id in pairs(body.req)do if id:find('-kit-',1,true)then __observed.batch=__observed.batch or GetTime() end end end
  if body.supply and body.supply[3]=='q' then __observed.query=GetTime() end
  return d(sender,body,channel)
 end
 local v=__ns.comm.v;__ns.comm.v=function(sender,body,channel)if body.record then __observed.claim=GetTime() end;return v(sender,body,channel)end
""")
A.ex("""
 __wire={};local send=C_ChatInfo.SendAddonMessage
 C_ChatInfo.SendAddonMessage=function(prefix,message,channel,target) __wire[#__wire+1]={at=GetTime(),message=message};return send(prefix,message,channel,target)end
 __allowSend=true;__started=GetTime()
 __ns.Send('D',{recipes={bulk=string.rep('x',130000)}})
 __review=__ns.PreviewReviewedRequests('Tyler Baker',{{item=2589,qty=1,mode='bank'},{item=4306,qty=1,mode='bank'}},'Fixture kit')
 __batch=__ns.CommitReviewedRequests(__review)
 __query=__ns.RefreshSupplyContracts(0);__claim=__ns.ClaimDelivery('claim')
 __allowSend=false
""")
check('fixture commits actual reviewed two-request batch and guarded producers',A.ev('__batch~=nil and __query and __claim and __ns.QueueLength()>500'))
tick(20)
check('reviewed batch reaches receiver before bulk snapshot drains',B.ev('__observed.batch~=nil') and A.ev('__ns.QueueLength()>450'))
check('actual supply query arrives before its 30-second guard expiry',B.ev('__observed.query~=nil') and B.ev('__observed.query')-A.ev('__started')<=30)
check('actual claim arrives well inside its five-minute lease',B.ev('__observed.claim~=nil') and B.ev('__observed.claim')-A.ev('__started')<300)
check('priority traffic preserves the existing prefix/server budget',A.ev('__dropped')==0)
check('actual request records remain pending and distinct',B.ev('(function() local n=0;for id,r in pairs(__ns.G().requests)do if id:find("-kit-",1,true)then n=n+1;if r.status~="pending"then return false end end end;return n==2 end)()'))
# Observe the actual pump's second packet: bulk first chunk is already sent;
# only an eligible bounded message may overtake its remaining chunks.
def prioritized(setup,send):
    c=Client('Chris Baker')
    c.ex("""__advance(120);__wire={};local real=C_ChatInfo.SendAddonMessage
C_ChatInfo.SendAddonMessage=function(prefix,message,channel,target)__wire[#__wire+1]=message;return real(prefix,message,channel,target)end
function __r()return {who=__ns.me,item=2589,qty=1,status='pending',t=__ns.Now(),u=__ns.Now()}end
function __batch(n)local t={}for i=1,n do t['id'..i]=__r()end return {req=t}end
function __q()return {supply={1,__ns.GuildKey(),'q','nonce',{__ns.Now(),0}}}end
function __v()local now=__ns.Now();return {v=1,guild=__ns.GuildKey(),record={v=1,owner=__ns.me,request='claim',revision=now,issued=now,expires=now+300,on=true,recipient='Tyler Baker',remaining=1,requestToken='fixture'}}end
__ns.Send('D',{recipes={bulk=string.rep('x',130000)}});__bulk=__wire[1]:match('^P(%d+):')
""")
    c.ex(setup);c.ex(send);c.ex('__advance(2)')
    return c.ev('#__wire>1 and __wire[2]:match("^P(%d+):")~=__bulk')
for label,setup,send,want in [
 ('twelve valid requests','data=__batch(12)',"__ns.Send('D',data)",True),
 ('thirteen requests','data=__batch(13)',"__ns.Send('D',data)",False),
 ('exact eight KiB batch',"data=__batch(12);data.req.id1.extra='';data.req.id1.extra=string.rep('x',8192-#('D'..__ns.Serialize(data)))","__ns.Send('D',data)",True),
 ('over eight KiB batch',"data=__batch(12);data.req.id1.extra='';data.req.id1.extra=string.rep('x',8193-#('D'..__ns.Serialize(data)))","__ns.Send('D',data)",False),
 ('mixed full snapshot','data=__batch(2);data.recipes={}',"__ns.Send('D',data)",False),
 ('invalid request record','data=__batch(2);data.req.id1.u=nil',"__ns.Send('D',data)",False),
 ('tiny supply query','data=__q()',"__ns.Send('D',data)",True),
 ('supply record rather than query',"data=__q();data.supply[3]='c'","__ns.Send('D',data)",False),
 ('unsupported query page','data=__q();data.supply[5][2]=84',"__ns.Send('D',data)",False),
 ('mixed supply snapshot','data=__q();data.recipes={}',"__ns.Send('D',data)",False),
 ('bounded claim','data=__v()',"__ns.Send('v',data)",True),
 ('tiny claim query',"data={v=1,guild=__ns.GuildKey(),query=true}","__ns.Send('v',data)",True),
 ('wrong guild claim',"data=__v();data.guild='Other Guild'","__ns.Send('v',data)",False),
 ('wrong guild query',"data=__q();data.supply[2]='Other Guild'","__ns.Send('D',data)",False),
 ('mixed claim envelope',"data=__v();data.query=true","__ns.Send('v',data)",False),
 ('oversized escaped claim',"data=__v();data.record.requestToken=string.rep('~',1024)","__ns.Send('v',data)",False),
 ('uppercase different protocol','data=__v()',"__ns.Send('V',data)",False),
 ('unrelated map traffic','data={map=1,x=.2,y=.3}',"__ns.Send('G',data)",False),
 ('unrelated ephemeral update','data={q=true}',"__ns.SendEphemeral('M',data,30,function()return true end,'fixture')",False),
]:
    check('bounded priority classification: '+label,prioritized(setup,send)==want)
# Actual multi-message FIFO and part ordering use the normal receiver reassembly.
C=Client('Chris Baker');D=Client('Tyler Baker');clients.clear();clients.update({C.name:C,D.name:D});tick(120)
D.ex("__order={};__ns.comm.D=function(sender,b)if b.req then __order[#__order+1]='batch' elseif b.supply then __order[#__order+1]='query'end end;__ns.comm.v=function()__order[#__order+1]='claim'end")
C.ex("""
__wire={};local real=C_ChatInfo.SendAddonMessage
C_ChatInfo.SendAddonMessage=function(prefix,message,channel,target)__wire[#__wire+1]=message;return real(prefix,message,channel,target)end
__ns.Send('D',{recipes={bulk=string.rep('x',130000)}})
local now=__ns.Now();local req={};for i=1,12 do req['id'..i]={who=__ns.me,item=2589,qty=1,status='pending',t=now,u=now}end
__ns.Send('D',{req=req})
__ns.Send('v',{v=1,guild=__ns.GuildKey(),record={v=1,owner=__ns.me,request='claim',revision=now,issued=now,expires=now+300,on=true,recipient='Tyler Baker',remaining=1,requestToken='fixture'}})
__ns.Send('D',{supply={1,__ns.GuildKey(),'q','nonce',{now,0}}})
""")
tick(25)
check('priority messages retain FIFO across a multi-part batch claim and query',D.ev('table.concat(__order,",")=="batch,claim,query"'))
C.ex("""
__ordered=true;local last={}
for _,message in ipairs(__wire)do local id,part=message:match('^P(%d+):(%d+):');if id then part=tonumber(part);if part~=(last[id]or 0)+1 then __ordered=false end;last[id]=part end end
""")
check('each message retains ascending chunk order while interleaved with bulk',C.ev('__ordered and __dropped==0'))
# Sustained allowed control cadence still leaves the paced bulk lane progress.
F=Client('Chris Baker');clients.clear();clients[F.name]=F;tick(120)
F.ex("""
__wire={};local real=C_ChatInfo.SendAddonMessage
C_ChatInfo.SendAddonMessage=function(prefix,message,channel,target)__wire[#__wire+1]={at=GetTime(),message=message};return real(prefix,message,channel,target)end
__ns.G().requests.claim={who='Tyler Baker',item=2589,qty=1,status='approved',by=__ns.me,t=__ns.Now()-1,u=__ns.Now()}
__ns.Send('D',{recipes={bulk=string.rep('x',130000)}});__bulk=__wire[1].message:match('^P(%d+):');__started=GetTime();__qcount=0
local function query()
 __qcount=__qcount+1;local at=__ns.Now();local guild=__ns.GuildKey()
 __ns.Send('D',{supply={1,guild,'q',string.rep('~',100)..__qcount,{at,0}}},'GUILD',nil,function()return __ns.GuildKey()==guild and __ns.Now()-at<=30 end)
 if GetTime()-__started<330 then C_Timer.After(5.1,query)end
end
query();__ns.ClaimDelivery('claim');C_Timer.After(300,function()__ns.ClaimDelivery('claim')end);__advance(340)
__bulkCount=0;__maxWindow=0
for i,row in ipairs(__wire)do
 if row.message:match('^P(%d+):')==__bulk then __bulkCount=__bulkCount+1 end
 local n=0;for j=i,#__wire do if __wire[j].at-row.at<1 then n=n+1 else break end end;__maxWindow=math.max(__maxWindow,n)
end
""")
check('bulk progresses under five-second two-part query cadence and five-minute claims',F.ev('__qcount>60 and __bulkCount>100 and __ns.QueueLength()>0'))
check('sustained control traffic still honors the original paced/server budget',F.ev('__dropped==0 and __maxWindow<=2'))
# Priority classification cannot bypass fifth-argument validity or server backoff.
G=Client('Chris Baker')
G.ex("""__advance(120);__wire={};__refuse=true;local real=C_ChatInfo.SendAddonMessage
C_ChatInfo.SendAddonMessage=function(prefix,message,channel,target)__wire[#__wire+1]=message;if __refuse then return Enum.SendAddonMessageResult.ChannelThrottle end;return real(prefix,message,channel,target)end
local at=__ns.Now();__data={supply={1,__ns.GuildKey(),'q','retry',{at,0}}}
__ns.Send('D',__data,'GUILD',nil,function()return true end)
""")
check('priority refusal retains the packet and starts original five-second cooldown',G.ev('#__wire==1 and __ns.QueueLength()==1 and __ns.NetworkStatus().pause==5'))
G.ex('__advance(4.9)')
check('priority retry cannot send during original cooldown',G.ev('#__wire==1'))
G.ex('__advance(.2)')
check('priority retry doubles original refusal cooldown',G.ev('#__wire==2 and __ns.NetworkStatus().pause==10'))
G.ex('__refuse=false;__advance(11)')
check('priority retry eventually sends the identical packet',G.ev('#__wire==3 and __wire[1]==__wire[3] and __ns.QueueLength()==0'))
G.ex("""__advance(1);__wire={};local at=__ns.Now()
local data={req={one={who=__ns.me,item=2589,qty=1,status='pending',t=at,u=at},two={who=__ns.me,item=4306,qty=1,status='pending',t=at,u=at}}}
__keep=true;__ns.Send('D',data,'GUILD',nil,function()return __keep end);__keep=false;__advance(10)
""")
check('remaining priority batch chunks are discarded when fifth-argument guard changes',G.ev('#__wire==1 and __ns.QueueLength()==0'))
G.ex("""__wire={};local data={supply={1,__ns.GuildKey(),'q','guard',{__ns.Now(),0}}}
__ns.Send('D',data,'GUILD',nil,function()error('fixture')end)
__secret={};issecretvalue=function(v)return v==__secret end
__ns.Send('D',data,'GUILD',nil,function()return __secret end);__advance(5);issecretvalue=nil
""")
check('throwing or secret-result guards never send priority packets',G.ev('#__wire==0 and __ns.QueueLength()==0'))
check('no runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
