"""A06 catalog parity, immediate freshness, bounded work, and actual bank refresh widgets."""
from simcore import check
from bank_catalog_fixture import fixture
import sys
A=fixture()
def ok(label,expr): check(label,A.ev(expr))
def parity(label): ok(label,'__ns.Canonical(__ns.BankCatalog())==__ns.Canonical(__ReferenceBankCatalog())')
parity('large catalog equals frozen pre-optimization implementation')
A.ex("__ns.G().bank.Odd={items={[999900]='x',foo=3,[999901]=4,[999902]='3'},seen={[999902]=true}}; __ns.db.itemClass[999902]={2,0}")
parity('unrelated malformed stock does not break catalog and numeric strings retain history counts')
ok('valid stock beside malformed entries still appears', '__ns.BankCatalog()[999901] and __ns.BankCatalog()[999902]')
A.ex('__ns.G().bank.Odd=nil')
A.ex('''
local g=__ns.G(); before=__ns.Canonical(g)
local originalPairs=pairs; passes=0
pairs=function(t) if t==g.donations then passes=passes+1 end; return originalPairs(t) end
local originalCount=__ns.BankCount; counts=0
__ns.BankCount=function(...) counts=counts+1; return originalCount(...) end
__ReferenceBankCatalog(); oldPasses=passes; oldCounts=counts
passes=0; counts=0; __ns.BankCatalog(); newPasses=passes; newCounts=counts
pairs=originalPairs; __ns.BankCount=originalCount
''')
ok('donations scanned once instead of once per holder plus history', 'oldPasses==25 and newPasses==1')
ok('physical totals built once instead of 600 holder scans', 'oldCounts==600 and newCounts==0')
ok('catalog read does not mutate guild records', '__ns.Canonical(__ns.G())==before')
A.ex('''
local g=__ns.G(); g.bank={Active={items={[999001]=2,[999002]=0},seen={[999003]=true,[999004]=true,[999005]=true}},
 Retired={retired=true,items={[999006]=5},seen={[999007]=true}}}
g.donations={old={item=999008,n=2,to='Active'},orphan={item=999009,n=2,to=__ns.GB_KEY},
 other={item=999010,n=2,to='Other'},void={item=999011,n=1,to='Active',void=true},dup={item=999012,n=1,to='Active',dup=true},
 zero={item=999013,n=0,to='Active'},bad={item='invalid',n=1,to='Active'}}
__ns.db.itemClass={}
for i=999001,999013 do __ns.db.itemClass[i]={7,0} end
__ns.db.itemClass[999003]={2,0}; __ns.db.itemClass[999004]={4,0}; __ns.db.itemClass[999005]=nil
c=__ns.BankCatalog()
''')
parity('retired, orphan, void, duplicate, zero and unknown history preserve existing rules')
ok('sold-out weapon armor and unknown metadata excluded', 'not c[999003] and not c[999004] and not c[999005]')
ok('retired consumable stock remains history only', 'c[999006] and c[999007]')
ok('legacy guild-bank donation survives absent snapshot', 'c[999009] and not c[999010]')
ok('void and duplicate records still document historical item existence', 'c[999011] and c[999012] and not c[999013]')
A.ex('__ns.G().bank.Active.items[999003]=1')
parity('restock visible immediately without Changed or version bump')
ok('restocked weapon appears', '__ns.BankCatalog()[999003]')
A.ex('__ns.G().bank.Active.items[999003]=0')
ok('depleted weapon disappears immediately', 'not __ns.BankCatalog()[999003]')
A.ex('__ns.db.itemClass[999005]={7,0}')
ok('late item metadata appears immediately', '__ns.BankCatalog()[999005]')
A.ex('__ns.db.itemClass[999006]={4,0}; __ns.G().bank.Retired.retired=nil')
ok('reactivated holder physical gear appears immediately', '__ns.BankCatalog()[999006]')
A.ex('__ns.G().bank.Retired.retired=true')
ok('retirement removes sold-out historical gear immediately', 'not __ns.BankCatalog()[999006]')
A.ex('__ns.G().donations.old=nil')
ok('donation removal does not leave persistent catalog state', 'not __ns.BankCatalog()[999008]')
A.ex('__ns.G().donations.new={item=999008,n=3,to="Active"}')
ok('new donation appears immediately', '__ns.BankCatalog()[999008]')
A.ex('c=__ns.BankCatalog(); c[999008]=nil')
ok('returned tables are detached from later calls', '__ns.BankCatalog()[999008]')
# Diverse transitions: compare exact membership after every edit, not just aggregate size.
A.ex('''
math.randomseed(6026); same=true
local g=__ns.G()
for iteration=1,80 do
 local id=999001+math.random(0,12)
 g.bank.Active.items[id]=math.random(0,5)
 g.bank.Retired.retired=iteration%2==0
 __ns.db.itemClass[id]={({2,4,7})[iteration%3+1],0}
 if iteration%5==0 then g.donations.new={item=id,n=1,to='Active'} end
 if __ns.Canonical(__ns.BankCatalog())~=__ns.Canonical(__ReferenceBankCatalog()) then same=false end
end
''')
ok('80 deterministic stock retirement donation and metadata transitions match reference', 'same')
A.ex('__ns.G().bank={}; __ns.G().donations={}')
parity('replacement/empty guild tables have no old results')
A.ex('local saved=__ns.G; __ns.G=function() return nil end; empty=next(__ns.BankCatalog())==nil; __ns.G=saved')
ok('no guild returns empty catalog', 'empty')

B=fixture(3,60,50)
B.ex('''
made=0
local mt=getmetatable(UIParent); local fs,tex=mt.CreateFontString,mt.CreateTexture
mt.CreateFontString=function(...) made=made+1; return fs(...) end
mt.CreateTexture=function(...) made=made+1; return tex(...) end
local cf=CreateFrame; CreateFrame=function(...) made=made+1; return cf(...) end
__ns.UI:Show(); __ns.UI:SetView('bank'); __ns.UI:Refresh(); __ns.UI:Refresh()
warm=made
for i=1,25 do __ns.UI:Refresh() end
''')
check('25 actual bank page refreshes allocate no widgets after warmup',B.ev('made==warm'))
check('real bank refresh still renders rows', B.ev('#__ns.UI.rows>0'))
check('no runtime errors in parity or UI fixtures', (A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
