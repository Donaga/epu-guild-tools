"""D12 paced transport, late-join repair, authority and reordering fixtures."""
import sys
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(120)
def ok(label,expr,c=A):check(label,c.ev(expr))
A.ex("""
__ns.G().bank={['Epu Bank']={items={[2589]=10},seen={[2589]=true},v=__now}}
p=__ns.PreviewSupplyContract(2589);id=__ns.CreateSupplyContract(p,'Offline creation',4,__ns.Now()+3600,__ns.GB_KEY)
__ns.PledgeSupplyContract(id,4,false,__ns.SupplyContractContext(id))
""")
tick(10)
B=Client('Tyler Baker');clients[B.name]=B;B.ex('__now='+str(A.ev('__now')));tick(5)
ok('ordinary newcomer sync does not invent supply coverage','#__ns.SupplyContracts()==0',B)
B.ex('refreshed=__ns.RefreshSupplyContracts(0)');tick(20)
ok('explicit late-join query restores contract and own-author pledge','#__ns.SupplyContracts()==1 and __ns.SupplyContracts()[1].pledged==4',B)
B.ex('id=__ns.SupplyContracts()[1].id;__ns.PledgeSupplyContract(id,2,false,__ns.SupplyContractContext(id))');tick(10)
ok('second member own promise reaches officer','__ns.SupplyContractView(id).pledged==6')
A.ex('cancelled=__ns.CloseSupplyContract(id,true,__ns.SupplyContractContext(id))');tick(10)
ok('cancellation reaches existing member','__ns.SupplyContractView(id).status=="cancelled"',B)
# Drop B cache, then use explicit repair to obtain the terminal tombstone.
B.ex('__ns.cdb.guildSupply=nil;__ns.RefreshSupplyContracts(0)');tick(20)
ok('reconnect repair retains cancellation','#__ns.SupplyContracts()==1 and __ns.SupplyContracts()[1].status=="cancelled"',B)
A.ex("""
local c=__ns.SupplyContractView(id)
cw={c.created,c.item,c.quantity,c.deadline,c.recipient,c.title,'open',c.created}
packet={1,__ns.GuildKey(),'c',id,cw}
before=__ns.Canonical(__ns.cdb.guildSupply)
""")
ok('delayed original open cannot resurrect cancellation','not __ns.MergeSupplyContract(__ns.me,packet) and __ns.Canonical(__ns.cdb.guildSupply)==before')
ok('member cannot author contract','not __ns.MergeSupplyContract("Tyler Baker",packet)')
A.ex('packet[2]="Other Guild"')
ok('foreign guild rejected','not __ns.MergeSupplyContract(__ns.me,packet)')
A.ex('packet[2]=__ns.GuildKey();packet[1]=2')
ok('unknown version rejected','not __ns.MergeSupplyContract(__ns.me,packet)')
A.ex("packet={1,__ns.GuildKey(),'p',id..'\\030Tyler Baker',{6,'active',__ns.Now(),__ns.Now()}}")
ok('officer cannot pledge for another member','not __ns.MergeSupplyContract(__ns.me,packet)')
ok('outsider cannot pledge','not __ns.MergeSupplyContract("Outsider",packet)')
A.ex('packet[5][3]=__ns.cdb.guildSupply[__ns.GuildKey()].p[packet[4]].created;packet[5][4]=__ns.Now()+301')
ok('future revision rejected','not __ns.MergeSupplyContract("Tyler Baker",packet)')
A.ex('packet[5][4]=__ns.Now();accepted=__ns.MergeSupplyContract("Tyler Baker",packet)')
ok('current member direct pledge accepted','accepted')
A.ex('packet[5][1]=7;__ns.MergeSupplyContract("Tyler Baker",packet)')
ok('equal revision conflicting pledge quarantined','__ns.SupplyContractView(id).commitments[2].conflict')
# Queries are versioned, bounded, deduplicated and rate limited before replies.
A.ex("""
send=__ns.Send;sent=0;__ns.Send=function(...)sent=sent+1 end
query={1,__ns.GuildKey(),'q','nonce',{__ns.Now(),0}}
accepted=__ns.MergeSupplyContract('Tyler Baker',query);first=sent
__ns.MergeSupplyContract('Tyler Baker',query)
""")
ok('first query replies and replay cannot amplify','accepted and first>0 and sent==first')
A.ex('query[4]="other";__ns.MergeSupplyContract("Tyler Baker",query)')
ok('fresh nonce still subject to rate limit','sent==first')
for change in ['query[1]=2','query[2]="Other Guild"','query[5][2]=84','query[5][1]=__ns.Now()+31']:
    A.ex('query={1,__ns.GuildKey(),"q","next",{__ns.Now(),0}};'+change)
    ok('invalid repair query '+change,'not __ns.MergeSupplyContract("Tyler Baker",query) and sent==first')
A.ex('__ns.Send=send')
# Independent officer relay: current attestation, no impersonated member promises.
C=Client('Epu Bank');C.ex('__now='+str(A.ev('__now')))
packet=A.ev('__ns.Serialize({1,__ns.GuildKey(),"c",id,{cw[1],cw[2],cw[3],cw[4],cw[5],cw[6],"cancelled",__ns.Now()}})')
C.rt.globals()['serialized']=packet;C.ex('accepted=__ns.MergeSupplyContract("Chris Baker",__ns.Deserialize(serialized))')
ok('other officer retains cancellation for relay','accepted and __ns.IsBankTrusted(__ns.me)',C)
clients.clear();clients[C.name]=C;B.ex('__ns.cdb.guildSupply=nil');clients[B.name]=B;tick(6)
B.ex('__ns.RefreshSupplyContracts(0)');tick(20)
ok('current officer repairs offline creator contract','#__ns.SupplyContracts()==1 and __ns.SupplyContracts()[1].status=="cancelled"',B)
ok('relay does not manufacture offline member promise','__ns.SupplyContracts()[1].pledged==0 and #__ns.SupplyContracts()[1].commitments==0',B)
# Order-independent terminal records and verification revocations.
for reverse in (False,True):
    T=Client('Chris Baker');T.ex('__advance(120)')
    T.ex("""
id=__ns.me..'\\031SC:'..(__ns.Now()-10)..':123456'
open={1,__ns.GuildKey(),'c',id,{__ns.Now()-10,2589,4,__ns.Now()+100,__ns.GB_KEY,'Order','open',__ns.Now()}}
closed=__ns.Deserialize(__ns.Serialize(open));closed[5][7]='cancelled';closed[5][8]=__ns.Now()-1
""")
    for name in (['closed','open'] if reverse else ['open','closed']):T.ex('__ns.MergeSupplyContract(__ns.me,'+name+')')
    ok('cancellation dominates delayed open '+str(reverse),'__ns.SupplyContractView(id).status=="cancelled"',T)
    T.ex("v={1,__ns.GuildKey(),'v','receipt',{id,__ns.me,4,__ns.Now()-1,0,__ns.GB_KEY,2589,'verified',__ns.Now()}};r=__ns.Deserialize(__ns.Serialize(v));r[5][8]='revoked';r[5][9]=__ns.Now()-1")
    for name in (['r','v'] if reverse else ['v','r']):T.ex('__ns.MergeSupplyContract(__ns.me,'+name+')')
    ok('revocation dominates verified replay '+str(reverse),'__ns.SupplyContractView(id).verified[1].status=="revoked"',T)
# Real reliable queue: force a retained chunk then revoke guild/character/authority.
for change in ["GetGuildInfo=function()return 'Other Guild',__rankName,__rankIndex end",'__ns.cdb={}','__ns.IsBankTrusted=function()return false end']:
    Q=Client('Chris Baker');clients.clear();clients[Q.name]=Q;tick(120)
    Q.ex("""
__ns.G().bank={['Epu Bank']={items={[2589]=10},seen={[2589]=true},v=__now}}
local send=__ns.Send;__ns.Send=function(kind,data,...)if kind=='D' and data.supply then return send(kind,data,...)end end
wire={};C_ChatInfo.SendAddonMessage=function(prefix,msg,channel,target)wire[#wire+1]={msg,channel,target};return Enum.SendAddonMessageResult.ChannelThrottle end
p=__ns.PreviewSupplyContract(2589);id=__ns.CreateSupplyContract(p,'A deliberately long contract title',8,__ns.Now()+3600,__ns.GB_KEY)
first=#wire;queued=__ns.QueueLength()
""")
    ok('fixture retained reliable D traffic '+change,'first>0 and queued>0',Q)
    Q.ex(change+';__advance(15)')
    ok('guard drops retained supply chunks '+change,'#wire==first and __ns.QueueLength()==0',Q)
# Larger caches repair in bounded deterministic pages; private flags never travel.
P=Client('Chris Baker');P.ex('__advance(120)')
P.ex("""
for n=1,31 do
 local id=__ns.me..'\\031SC:'..__ns.Now()..':'..(100000+n)
 assert(__ns.MergeSupplyContract(__ns.me,{1,__ns.GuildKey(),'c',id,{__ns.Now(),2589,1,__ns.Now()+3600,__ns.GB_KEY,'Page '..n,'open',__ns.Now()}}))
end
captured={};__ns.Send=function(kind,data,channel,target,guard)assert(guard());captured[#captured+1]={data=data,channel=channel,target=target}end
__ns.MergeSupplyContract('Tyler Baker',{1,__ns.GuildKey(),'q','page0',{__ns.Now(),0}})
firstPage={};for _,p in ipairs(captured)do firstPage[p.data.supply[4]]=true end
""")
ok('repair page capped at 25 current officer attestations','#captured==25',P)
ok('repair replies privately to actual requester','captured[1].channel=="WHISPER" and captured[1].target=="Tyler Baker"',P)
P.ex("captured={};__advance(6);__ns.MergeSupplyContract('Tyler Baker',{1,__ns.GuildKey(),'q','page1',{__ns.Now(),1}});disjoint=true;for _,p in ipairs(captured)do if firstPage[p.data.supply[4]]then disjoint=false end end")
ok('next explicit page recovers remainder without duplicate IDs','#captured==6 and disjoint',P)
P.ex('captured={};__ns.IsBankTrusted=function()return false end;__advance(6);__ns.MergeSupplyContract("Tyler Baker",{1,__ns.GuildKey(),"q","demoted",{__ns.Now(),0}})')
ok('demoted officer cannot relay cached authority records','#captured==0',P)
ok('no source runtime errors','(__errors or 0)==0')
ok('no recipient runtime errors','(__errors or 0)==0',B)
sys.exit(1 if check.failed else 0)


