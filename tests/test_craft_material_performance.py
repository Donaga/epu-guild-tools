"""Bounded synthetic real bank refresh, with fresh action decisions after rendering."""
from simcore import *
import time
A=Client('Chris Baker');clients[A.name]=A;tick(5)
A.ex("""
GetBuildInfo=function() return '1.60.1','60001','test',16001 end;WOW_PROJECT_ID=1
local g=__ns.G();g.bank={['Epu Bank']={v=__now,items={},seen={}}};g.requests={};g.recipes={}
local items,proofs={},{}
for i=1,600 do local id=30000+i;items[#items+1]=id;g.bank['Epu Bank'].items[id]=200;g.bank['Epu Bank'].seen[id]=true;__ITEMS[id]='Synthetic material '..i end
proofs['item:30600']={key='item:30600',source='trade',state='fixed',name='Observed batch',quantity=5,reagents={['item:30001']=2}}
g.recipes[__ns.me]={t=__now,profs={Tailoring={at=__now,items=items,spells={},outputEvidence={version=1,who=__ns.me,profession='Tailoring',guild=__ns.GuildKey(),at=__now,client=__ns.CraftClientContext(),recipes=proofs}}}}
for i=1,40 do g.requests['craft'..i]={who='Tyler Baker',crafter=__ns.me,item=30600,key='item:30600',qty=11,status='approved',mats='bank',t=__now} end
__originalPlan=__ns.CraftMaterialPlan;__planCalls=0
__ns.CraftMaterialPlan=function(...) __planCalls=__planCalls+1;return __originalPlan(...) end
__realReader=__ns.BankRequestReader
-- Equivalent pre-change numeric reader: old raw mats and output qty multiplication.
__legacyReader=function() return function(id)
 local held=__ns.BankCount(id);local asked=0
 for _,r in pairs(__ns.G().requests) do if r.crafter and r.status=='approved' and r.mats=='bank' then
  for _,m in ipairs(__ns.MatsFor(r.key)) do if m.id==id then asked=asked+m.n*__ns.Remaining(r) end end
 elseif r.item==id and __ns.IsActiveRequest(r) then asked=asked+__ns.Remaining(r) end end
 return held,asked,math.max(0,held-asked),{}
end end
__ns.G().mats['item:30600']={r={30001,2},t=__now}
__ns.UI:Show();__ns.UI:SetView('bank')
""")
def measure(reader):
 A.ex('__ns.BankRequestReader='+reader+';__planCalls=0')
 start=time.perf_counter();A.ex('__ns.UI:Refresh()');return (time.perf_counter()-start)*1000,A.ev('__planCalls')
old,_=measure('__legacyReader');new,calls=measure('__realReader')
print('METRIC real synthetic bank refresh:600 items/40 craft requests/600-recipe source; legacy raw-mats %.2fms; verified %.2fms; plan calls %s'%(old,new,calls))
check('verified bank refresh plans per active craft, not per rendered item',40<=calls<=120)
check('representative verified refresh stays under two seconds',new<2000)
check('refresh renders the real bank and no runtime errors',A.ev('__ns.UI.view=="bank" and (__errors or 0)==0'))
A.ex('__held,__asked=__ns.BankRequestStock(30001);__ns.G().requests.craft1.qty=31;__held2,__asked2=__ns.BankRequestStock(30001)')
check('action stock decision recomputes changed request after rendered snapshot',A.ev('__asked==240 and __asked2==248'))
A.ex('__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence.recipes["item:30600"].quantity=1;__held3,__asked3=__ns.BankRequestStock(30001)')
check('action stock decision recomputes changed output evidence',A.ev('__asked3==920'))
sys.exit(1 if check.failed else 0)
