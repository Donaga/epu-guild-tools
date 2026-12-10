"""B06 ledger against the real stock/request APIs (synthetic Lua 5.1 data)."""
import sys
from simcore import *

A = Client('Chris Baker'); clients[A.name] = A
tick(5)
A.ex('''
local g=__ns.G()
g.bank={Alt={items={[2589]=30},v=1}, Retired={items={[2589]=999},retired=true}}
g.bank[__ns.GB_KEY]={items={[2589]=20},v=1}
g.gbTabs={[1]={items={[2589]=10},name='Cloth'},[2]={items={[2589]=10},name='More'}}
g.requests={
 a={who='Tyler Baker',item=2589,qty=12,delivered=2,status='pending',t=1},
 b={who='Chris Stone',item=2589,qty=8,delivered=3,status='approved',t=2},
 c={who='Pip Baker',item=100,qty=4,delivered=1,status='approved',crafter='Chris Baker',mats='bank',key='item:100',t=3},
 d={who='Pip Baker',item=100,qty=100,status='pending',crafter='Chris Baker',mats='bank',key='item:100',t=4},
 e={who='Pip Baker',item=100,qty=100,status='approved',crafter='Chris Baker',mats='own',key='item:100',t=5},
 f={who='Tyler Baker',item=2589,qty=9,delivered=9,status='filled',t=6},
 h={who='Tyler Baker',item=2589,qty=99,status='cancelled',t=7},
 i={who='Tyler Baker',item=2589,qty=99,status='rejected',t=8},
 j={who='Pip Baker',item=101,qty=2,status='approved',crafter='Chris Baker',mats='bank',key='item:101',t=9},
 k={who='Tyler Baker',item=2589,qty=1,status='open',t=10},
}
g.mats={['item:100']={r={2589,2,2589,1,4306,4}}}
g.donations={a={item=2589,n=50,who='Tyler Baker',to='Alt',t=1},
 b={item=2589,n=500,void=true,t=2},c={item=2589,n=500,dup=true,t=3},d={item=4306,n=300,t=4}}
g.recipes[__ns.me]={profs={Tailoring={items={100}}}}
''')
fixed_output_fixture(A,'Chris Baker','Tailoring','item:100',{2589:3,4306:4})
A.ex('''local g=__ns.G();before=__ns.Canonical(g); outbound=__ns.Canonical(__out)
l=__ns.BankItemLedger(2589); rows=__ns.BankItemLedgerRows(2589)
''')
def ok(label, expr): check(label,A.ev(expr))
ok('physical excludes retired holders', 'l.physical==50')
ok('pending, approved and legacy open item requests use remaining', 'l.itemRequested==16')
ok('approved bank craft uses remaining crafts and all reagent entries', 'l.craftRequested==9')
ok('canonical totals reconcile', 'l.requested==25 and l.available==0 and not l.reconciled and l.knownReconciled and not l.availabilityKnown')
ok('no shortage when held stock covers demand', 'l.shortage==0')
ok('filled delivery remains visible without deduction', "(function() for _,r in ipairs(l.requests) do if r.id=='f' then return r.delivered==9 and r.deduction==0 end end end)()" )
ok('unshared approved materials are explicitly unknown', "#l.unknownMaterials==1 and l.unknownMaterials[1].id=='j'")
ok('void and duplicate donations excluded from historical total', 'l.recordedDonations==50 and #l.donations==3')
ok('tab breakdown does not duplicate physical stock', '#l.holdings==3 and l.holdings[1].n+l.holdings[2].n+l.holdings[3].n==50')
ok('rendering and ledger do not mutate guild state', '__ns.Canonical(__ns.G())==before')
ok('rendering and ledger do not send messages', '__ns.Canonical(__out)==outbound')
ok('stable rendering on repeated calls', '__ns.Canonical(rows)==__ns.Canonical(__ns.BankItemLedgerRows(2589))')
ok('rendered rows link requests and donations', "(function() local r,d=0,0; for _,v in ipairs(rows) do if v.detailKind=='request' then r=r+1 elseif v.detailKind=='donation' then d=d+1 end end return r==#l.requests+1 and d==3 end)()")
ok('rendered arithmetic and stock source evidence present', "rows[1].text:find('50 recorded',1,true)~=nil and #l.evidence>0")
A.ex("__ns.G().bank.Alt.items[2589]=0; __ns.G().bank[__ns.GB_KEY].items[2589]=5; l=__ns.BankItemLedger(2589)")
ok('overcommitted stock clamps availability and exposes shortage', 'l.available==0 and l.shortage==20 and not l.reconciled and l.knownReconciled')
A.ex("__ns.G().requests.b.delivered=8; l=__ns.BankItemLedger(2589)")
ok('new delivery reduces remaining once on refresh', 'l.itemRequested==11 and l.requested==20')
A.ex("__ns.G().gbTabs[1].items[2589]=500; l=__ns.BankItemLedger(2589)")
ok('mismatched tabs fall back to holder total', '#l.holdings==1 and l.holdings[1].n==5 and not l.holdings[1].tab')
A.ex("l.requests[1].deduction=999; l.donations[1].quantity=999; l.holdings[1].n=999")
ok('returned rows are detached from source records', '__ns.G().requests.a.qty==12 and __ns.G().donations.a.n==50 and __ns.BankCount(2589)==5')
ok('invalid item has empty presentation', '__ns.BankItemLedger(0)==nil and #__ns.BankItemLedgerRows(nil)==0')
A.ex("savedG=__ns.G; __ns.G=function() return nil end; l=__ns.BankItemLedger(2589)")
ok('no guild produces empty ledger', 'l.physical==0 and l.available==0 and #l.requests==0 and #l.donations==0')
A.ex('__ns.G=savedG')
ok('no runtime errors', '(__errors or 0)==0')
sys.exit(1 if check.failed else 0)

