"""B12 real module and actual UI handlers, disposable simulated guild only."""
import sys
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(5)
def ok(label,expr): check(label,A.ev(expr))
A.ex('''
local g=__ns.G();g.requests={};g.bank={Alt={items={[2589]=10},v=1}}
g.requests.history={who='Tyler Baker',item=2589,qty=28,delivered=28,status='filled',t=1,u=__ns.Now(),deliveries={{t=__ns.Now()-86400,by=__ns.me,n=28}}}
g.requests.open={who='Tyler Baker',item=2589,qty=5,status='pending',t=1,u=__ns.Now()}
before=__ns.Canonical(g);out=__ns.Canonical(__out);r=__ns.PreviewRestockTarget(2589)
''')
ok('history counts retained direct deliveries', 'r.history.units==28 and r.history.events==1')
ok('minimum seven-day proxy and target demand plus fourteen-day proxy', 'r.minimum==7 and r.target==19')
ok('preview has no guild mutation or outbound messages', '__ns.Canonical(__ns.G())==before and __ns.Canonical(__out)==out')
ok('coverage never claims measured consumption', "r.confidence:find('not consumption',1,true)~=nil")
A.ex('r.target=999;applied=__ns.ApplyRestockTarget(r,99,"goal")')
ok('tampered proposal refused', 'not applied')
A.ex('r=__ns.PreviewRestockTarget(2589);__ns.G().requests.open.qty=6;applied=__ns.ApplyRestockTarget(r,99,"goal")')
ok('changed current demand refused', 'not applied')
A.ex('r=__ns.PreviewRestockTarget(2589);__ns.G().needs.list[2589]=3;applied=__ns.ApplyRestockTarget(r,99,"goal")')
ok('changed existing policy refused', 'not applied')
A.ex('r=__ns.PreviewRestockTarget(2589);applied=__ns.ApplyRestockTarget(r,23,"restock")')
ok('explicit edited minimum uses actual policy API', 'applied and __ns.G().needs.list[2589]==23')
ok('accepted preview cannot replay', 'not __ns.ApplyRestockTarget(r,24,"goal")')
A.ex('r=__ns.PreviewRestockTarget(2589);__ns.RejectRestockTarget(r)')
ok('rejected preview cannot apply', 'not __ns.ApplyRestockTarget(r,24,"goal")')
A.ex('r=__ns.PreviewRestockTarget(2589)')
for n in ['0','-1','1.5','1000001','0/0']:
    ok('invalid edited quantity '+n, f'not __ns.ApplyRestockTarget(r,{n},"goal")')
A.ex('saved=__ns.IsBankTrusted;__ns.IsBankTrusted=function() return false end')
ok('officer authority rechecked', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('__ns.IsBankTrusted=saved;__now=__now+181')
ok('expired proposal refused', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('r=__ns.PreviewRestockTarget(2589);savedCdb=__ns.cdb;__ns.cdb={}')
ok('character change refused', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('__ns.cdb=savedCdb;local h=__ns.G().requests.history;h.deliveries[2]=h.deliveries[1];r=__ns.PreviewRestockTarget(2589)')
ok('ambiguous duplicate history excluded', 'r.history.units==0 and r.history.excluded==1')
A.ex('local h=__ns.G().requests.history;h.deliveries[2]=nil;h.reopenedAt=__ns.Now();r=__ns.PreviewRestockTarget(2589)')
ok('reopened request history excluded', 'r.history.units==0')
A.ex('local h=__ns.G().requests.history;h.reopenedAt=nil;h.deliveries[1].t=__ns.Now()+1;r=__ns.PreviewRestockTarget(2589)')
ok('future events excluded', 'r.history.units==0')
A.ex('local h=__ns.G().requests.history;h.deliveries[1].t=__ns.Now()-86400;h.deliveries[1].n=2;r=__ns.PreviewRestockTarget(2589)')
ok('retained subset counted with incomplete warning', 'r.history.units==2 and r.history.incomplete==1')
A.ex('__ns.G().requests.history.crafter=__ns.me;r=__ns.PreviewRestockTarget(2589)')
ok('craft output never treated as material consumption', 'r.history.units==0')
A.ex('__ns.G().requests.history.crafter=nil;__ns.G().requests.history.deliveries[1].n="28";r=__ns.PreviewRestockTarget(2589)')
ok('malformed delivery quantities excluded', 'r.history.units==0 and r.history.excluded==1')
A.ex('r=__ns.PreviewRestockTarget(2589,{template="x"})')
ok('missing kit integration is explicit blocker', 'r==nil')
A.ex('''
__ns.PreviewKitBuilder=function(options) return {recipient=options.recipient,title='Upcoming',rows={{item=2589,mode='bank',missing=8,outstanding=6}}} end
r=__ns.PreviewRestockTarget(2589,{recipient='Tyler Baker',template='x'})
''')
ok('kit missing amount is additional to existing deductions', 'r.kit.units==8 and r.target==14')
A.ex('__ns.PreviewKitBuilder=function() return {rows={{item=2589,mode="bank"}}} end')
ok('unknown kit count not assumed zero', '__ns.PreviewRestockTarget(2589,{})==nil')
A.ex('__ns.PreviewKitBuilder=nil;SlashCmdList.EPUGUILD("restock");w=EPUGuildRestockTargets;w.item:SetText("2589");w.review:Click()')
ok('slash opens real proposal controls', 'w:IsShown() and w.report~=nil and w.minimum:IsEnabled()')
A.ex('w.minValue:SetText("31");w.minimum:Click()')
ok('actual UI accepts edited minimum', '__ns.G().needs.list[2589]==31 and w.report==nil')
A.ex('w.review:Click();w.targetValue:SetText("42");w.target:Click()')
ok('actual UI accepts edited one-time target', '__ns.G().needs.list[2589].q==42 and __ns.G().needs.list[2589].k=="g"')
A.ex('w.review:Click();before=__ns.Canonical(__ns.G());out=__ns.Canonical(__out);w.reject:Click()')
ok('UI rejection is private', 'w.report==nil and __ns.Canonical(__ns.G())==before and __ns.Canonical(__out)==out')
A.ex('w.review:Click();w.item:SetText("4306")')
ok('editing source invalidates proposal', 'w.report==nil and not w.target:IsEnabled()')
A.ex('frames=#__frames;for i=1,50 do __ns.ShowRestockTargets(2589);w.review:Click() end')
ok('reopening UI uses bounded controls', '#__frames==frames')
ok('no runtime errors', '(__errors or 0)==0')
A.ex('''
local h=__ns.G().requests.history;h.deliveries={{t=__ns.Now()-29*86400,by=__ns.me,n=28}};h.delivered=28
r=__ns.PreviewRestockTarget(2589)
''')
ok('old valid detail excluded from rolling window', 'r.history.units==0 and r.history.excluded==0')
A.ex('__ns.G().requests.history.deliveries[1].t=__ns.Now()-100;__ns.G().unconf={req={history=true}};r=__ns.PreviewRestockTarget(2589)')
ok('unconfirmed request detail excluded', 'r.history.units==0 and r.history.excluded==1')
A.ex('__ns.G().unconf.req={};__ns.G().requests.history.deliveries[1].by="Tyler Baker";r=__ns.PreviewRestockTarget(2589)')
ok('nonbank actor delivery detail excluded', 'r.history.units==0')
A.ex('__ns.G().requests.history.deliveries={};r=__ns.PreviewRestockTarget(2589)')
ok('manual filled without events is incomplete not inferred consumption', 'r.history.units==0 and r.history.incomplete==1')
A.ex('r=__ns.PreviewRestockTarget(2589);__ns.G().bank.Alt.items[2589]=100')
ok('stock changes invalidate Apply', 'not __ns.ApplyRestockTarget(r,25,"goal")')
A.ex('''
__ns.PreviewKitBuilder=function() return {recipient=__ns.me,rows={{item=2589,mode='craft',missing=8}}} end
r=__ns.PreviewRestockTarget(2589,{})
''')
ok('crafted upcoming kit is unknown material demand', 'r.kit.units==0 and r.kit.coverage:find("unknown",1,true)~=nil')
A.ex('''
__ns.PreviewKitBuilder=nil;actions={};local det={Section=function() end,Text=function() end,Buttons=function(self,list) for _,b in ipairs(list) do actions[b[1]]=b[2] end end}
__ns.AddPersonalActions('item',2589,det);actions['Review restock target']()
''')
ok('existing item details hook opens correct item', 'EPUGuildRestockTargets.item:GetText()=="2589"')
A.ex('w.review:Click();before=__ns.Canonical(__ns.G());w:Hide();w.minimum:Click()')
ok('hidden window callback cannot apply', '__ns.Canonical(__ns.G())==before')
sys.exit(1 if check.failed else 0)



