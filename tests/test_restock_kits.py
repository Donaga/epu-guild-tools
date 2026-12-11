"""Optional B10+B12 actual-module contract test; runs automatically when integrated.
Standalone candidate can set EPU_KIT_SOURCE to the reviewed B10 EPUGuild directory.
"""
import os
import sys
from pathlib import Path
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(5)
if not A.ev('type(__ns.PreviewKitBuilder)=="function"'):
    source=os.environ.get('EPU_KIT_SOURCE')
    if not source:
        print('SKIP B10 actual-module integration: KitBuilder is absent from this base; set EPU_KIT_SOURCE or integrate B10.')
        sys.exit(0)
    for name in ('ReviewedRequests.lua','KitBuilder.lua'):
        path=(Path(source)/name).as_posix()
        A.ex(f'assert(loadfile("{path}"))("EPUGuild",__ns)')
def ok(label,expr):check(label,A.ev(expr))
A.ex('''
local g=__ns.G();g.requests={old={who='Pip Baker',to='Tyler Baker',item=2589,qty=2,status='pending',t=__now,u=__now}}
g.bank={['Epu Bank']={items={[2589]=30},seen={[2589]=true},v=__now}}
g.kitTemplates.test={title='Upcoming supplies',lines={{item=2589,qty=10,mode='bank'}},t=__now}
options={template='test',recipient='Tyler Baker',counts={[2589]=3},mats='me',wait=true}
before=__ns.Canonical(g);private=__ns.Canonical(__ns.cdb);out=__ns.Canonical(__out)
r=__ns.PreviewRestockTarget(2589,options)
''')
ok('actual B10 missing excludes carried and existing requests', 'r.kit.units==5 and r.target==7 and r.ledger.requested==2')
ok('B12 consumption of real kit preview creates no requests or private plans', '__ns.Canonical(__ns.G())==before and __ns.Canonical(__ns.cdb)==private and __ns.Canonical(__out)==out')
A.ex('kit=__ns.PreviewKitBuilder(options);plan=__ns.CommitKitBuilder(kit)')
ok('disposable actual kit commit creates pending requests', 'plan~=nil')
ok('kit commit makes old restock proposal stale', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('r=__ns.PreviewRestockTarget(2589,options)')
ok('launched kit not double counted as upcoming', 'r.kit.units==0 and r.ledger.requested==7 and r.target==7')
A.ex('''
child=__ns.cdb.kitBuilder.plans[plan].batch.ids[1]
__ns.G().requests[child].status='approved'
__ns.AutoFillFor('Tyler Baker',{{2589,2}},child)
r=__ns.PreviewRestockTarget(2589,options)
''')
ok('real partial delivery accounting records exactly two units', '__ns.G().requests[child].delivered==2 and __ns.Remaining(__ns.G().requests[child])==3')
ok('partial mailed kit is not forecast again before recipient collection', 'r~=nil and r.kit.units==0 and r.ledger.requested==5')
ok('delivery history buffer stays separate from covered upcoming kit', 'r~=nil and r.history.units==2 and r.target==6')
A.ex('options.counts={[2589]=5};r=__ns.PreviewRestockTarget(2589,options)')
ok('collected units are not credited twice against kit goal', 'r.kit.units==0 and r.kit.goalCovered==5')
A.ex('options.counts={[2589]=3};savedChild=__ns.G().requests[child];__ns.G().requests[child]=nil;r=__ns.PreviewRestockTarget(2589,options)')
ok('missing exact child blocks rather than guessing tracked coverage', 'r==nil')
A.ex('__ns.G().requests[child]=savedChild;__ns.G().kitTemplates.other={title="Other goal",lines={{item=2589,qty=10,mode="bank"}}};options.template="other";r=__ns.PreviewRestockTarget(2589,options)')
ok('other template never borrows private cycle credit', 'r.kit.recordedCredit==0 and r.kit.units==2')
A.ex('options.template="test";r=__ns.PreviewRestockTarget(2589,options);__ns.AutoFillFor("Tyler Baker",{{2589,1}},child)')
ok('new partial delivery makes captured coverage stale', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('options.counts={};r=__ns.PreviewRestockTarget(2589,options)')
ok('actual unknown remote count blocks restock kit forecast', 'r==nil')
A.ex('options.recipient=__ns.me;__bags[0]={{2589,4}};r=__ns.PreviewRestockTarget(2589,options)')
ok('actual current bags feed upcoming kit', 'r.kit.units==6')
A.ex('__bags[0]={{2589,5}}')
ok('changed current bags invalidate apply', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('r=__ns.PreviewRestockTarget(2589,options);__ns.G().kitTemplates.test.lines[1].qty=12')
ok('changed template invalidates apply', 'not __ns.ApplyRestockTarget(r,20,"goal")')
A.ex('''
__ns.ShowRestockTargets(2589);w=EPUGuildRestockTargets
w.template='test';w.recipient:SetText('Tyler Baker');w.have:SetText('3');w.review:Click()
''')
ok('actual B12 UI refuses changed targets on an existing tracked kit cycle', 'w.report==nil')
A.ex('__ns.G().kitTemplates.test.lines[1].qty=10;w.review:Click()')
ok('actual B12 UI consumes the reviewed original B10 goal', 'w.report~=nil and w.report.kit.units==0 and w.report.kit.recordedCredit==3')
A.ex('w.clear:Click()')
ok('clear upcoming kit invalidates UI evidence', 'w.report==nil and w.template==nil')
ok('combined modules report no runtime errors', '(__errors or 0)==0')
sys.exit(1 if check.failed else 0)
