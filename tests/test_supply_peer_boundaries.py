"""Independent D12 receipt allocation/repair and exact-author consent review."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(120)
A.ex("""
local g=__ns.G();g.requests={};g.donations={};g.bank={['Epu Bank']={items={[2589]=10},seen={[2589]=true},v=__now}}
p=__ns.PreviewSupplyContract(2589);one=__ns.CreateSupplyContract(p,'First',5,__ns.Now()+3600,__ns.GB_KEY)
p=__ns.PreviewSupplyContract(2589);two=__ns.CreateSupplyContract(p,'Second',5,__ns.Now()+3600,__ns.GB_KEY)
__ns.PledgeSupplyContract(one,5,false,__ns.SupplyContractContext(one));__ns.PledgeSupplyContract(two,5,false,__ns.SupplyContractContext(two))
g.donations.shared={who=__ns.me,item=2589,n=5,to=__ns.GB_KEY,t=__ns.Now()}
a=__ns.SupplyContractView(one);b=__ns.SupplyContractView(two)
__ns.VerifySupplyReceipt(one,'shared',a.context,a.receipts[1])
second=__ns.VerifySupplyReceipt(two,'shared',b.context,b.receipts[1])
""")
check('stale simultaneous local receipt review cannot allocate twice',A.ev('not second and __ns.SupplyContractView(one).delivered==5 and __ns.SupplyContractView(two).delivered==0'))
A.ex("""
local v=__ns.cdb.guildSupply[__ns.GuildKey()].v.shared
forged={1,__ns.GuildKey(),'v','shared',{two,v.who,v.quantity,v.donatedAt,v.donationRevision,v.recipient,v.item,v.status,v.t}}
accepted=__ns.MergeSupplyContract('Epu Bank',forged)
""")
check('same receipt ID with another contract is quarantined',A.ev('not accepted and __ns.cdb.guildSupply[__ns.GuildKey()].conflicts.vshared and __ns.SupplyContractView(one).delivered==0 and __ns.SupplyContractView(two).delivered==0'))
A.ex("""
local v=__ns.cdb.guildSupply[__ns.GuildKey()].v.shared
again={1,__ns.GuildKey(),'v','shared',{one,v.who,v.quantity,v.donatedAt,v.donationRevision,v.recipient,v.item,v.status,v.t+1}}
__ns.MergeSupplyContract('Chris Baker',again)
""")
check('newer replay cannot silently resolve cross-contract receipt ambiguity',A.ev('__ns.SupplyContractView(one).delivered==0 and __ns.cdb.guildSupply[__ns.GuildKey()].conflicts.vshared'))
# Direct late-order receipt evidence needs all local prerequisites before credit.
B=Client('Epu Bank');B.ex('__advance(120)');clients[B.name]=B
B.rt.globals()['origin']=A.ev('one');B.rt.globals()['when']=A.ev('__now')
B.ex("""
__now=when;created=tonumber(origin:match('SC:(%d+):'))
c={1,__ns.GuildKey(),'c',origin,{created,2589,5,when+3600,__ns.GB_KEY,'First','open',when}}
v={1,__ns.GuildKey(),'v','late-receipt',{origin,'Pip Baker',5,when,0,__ns.GB_KEY,2589,'verified',when}}
p={1,__ns.GuildKey(),'p',origin..string.char(30)..'Pip Baker',{5,'active',created,when}}
__ns.MergeSupplyContract('Chris Baker',v);noContract=__ns.SupplyContractView(origin)
__ns.MergeSupplyContract('Chris Baker',c);afterContract=__ns.SupplyContractView(origin)
wrongAuthor=__ns.MergeSupplyContract('Chris Baker',p)
__ns.MergeSupplyContract('Pip Baker',p);withoutDonation=__ns.SupplyContractView(origin)
__ns.G().donations['late-receipt']={who='Pip Baker',item=2589,n=5,to=__ns.GB_KEY,t=when}
withAll=__ns.SupplyContractView(origin)
""")
check('receipt arriving before contract is retained without invented contract',B.ev('noContract==nil'))
check('officer proof without donor pledge does not become delivery credit',B.ev('afterContract.delivered==0 and afterContract.pendingEvidence==1'))
check('current officer cannot impersonate donor consent during repair',B.ev('not wrongAuthor'))
check('own donor consent without a local matching donation remains unknown',B.ev('withoutDonation.delivered==0 and withoutDonation.pendingEvidence==1'))
check('late-order exact contract pledge and donation can restore evidence',B.ev('withAll.delivered==5 and withAll.remaining==0'))
B.ex("__ns.roster['Chris Baker'].rank=4;__ns.roster['Chris Baker'].rankName='Member';demoted=__ns.SupplyContractView(origin)")
check('former verifier authority is rechecked at display time',B.ev('demoted.delivered==0'))
B.ex("__ns.MergeSupplyContract('Epu Bank',v);reattested=__ns.SupplyContractView(origin)")
check('current officer reattestation restores only exact retained evidence',B.ev('reattested.delivered==5'))
check('all peer review cases avoid runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
