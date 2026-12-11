"""Independent B06/B10/B12 contract tests against real loaded addon modules.
Synthetic data only; no request commits, successful policy applies or moves/sends.
"""
import sys
from simcore import *

A=Client('Chris Baker',setup='''
__clientBuild='60001';__clientInterface=16001;WOW_PROJECT_ID=1;__contextReads=0
GetBuildInfo=function() __contextReads=__contextReads+1;return '1.60.1',__clientBuild,'synthetic date',__clientInterface end
''')
clients[A.name]=A;tick(5)
def ok(label,expr):check(label,A.ev(expr))
A.ex('''
__observedBuildAPI=GetBuildInfo
function __clone(t) local out={};for k,v in pairs(t) do out[k]=type(v)=='table' and __clone(v) or v end;return out end
function __reset()
  GetBuildInfo=__observedBuildAPI;__clientBuild='60001';__clientInterface=16001;WOW_PROJECT_ID=1
  local g=__ns.G();g.requests={};g.unconf={};g.recipes={};g.needs.list={};g.donations={}
  g.bank={['Epu Bank']={items={[2589]=12,[4306]=20},seen={[2589]=true,[4306]=true},v=__ns.Now()}}
  g.mats={['item:30001']={r={2589,999,4306,999},q=99}}
  __ns.cdb.kitBuilder=nil;__ns.recipeIndex=nil;__ns.recipeByKey=nil
  local observations={};__ns.ObserveCraftOutput(observations,'item:30001',4,4,{2589,3,4306,2},'trade','Observed bundle',true,false)
  __ns.cdb.recipes.Tailoring={outputEvidence=observations,outputClient=__ns.CraftClientContext()}
  local record={t=__ns.Now(),profs={Tailoring={items={30001},spells={},rank=100,at=__ns.Now(),mq={[30001]=99}}}}
  local payload=__ns.AddPublishedOutputEvidence(record,{['item:30001']={r={2589,999}}})
  g.recipes[__ns.me]=payload.recipes[__ns.me]
  g.requests.craft={who='Tyler Baker',crafter=__ns.me,item=30001,key='item:30001',qty=5,delivered=0,status='approved',mats='bank',t=__ns.Now(),u=__ns.Now(),by=__ns.me}
  g.requests.direct={who='Tyler Baker',item=2589,qty=2,status='pending',t=__ns.Now(),u=__ns.Now()}
  g.kitTemplates.consumer={title='Material kit',lines={{item=2589,qty=6,mode='bank'}},t=__ns.Now()}
  options={template='consumer',recipient='Tyler Baker',counts={[2589]=1},mats='me',wait=false}
end
function __refresh()
  local g=__ns.G();plan=__ns.CraftMaterialPlan(g.requests.craft);held,asked,free,uncertainty=__ns.BankRequestStock(2589)
  ledger=__ns.BankItemLedger(2589);kit=__ns.PreviewKitBuilder(options);proposal=__ns.PreviewRestockTarget(2589,options)
end
function __capture() state=__ns.Canonical(__ns.G());private=__ns.Canonical(__ns.cdb);outbound=__ns.Canonical(__out);bags=__ns.Canonical(__bags) end
function __unchanged() return state==__ns.Canonical(__ns.G()) and private==__ns.Canonical(__ns.cdb) and outbound==__ns.Canonical(__out) and bags==__ns.Canonical(__bags) end
function __proof() return __ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence end
__reset();__capture();__refresh()
''')
ok('context was observed through actual GetBuildInfo entry point', '__contextReads>0 and __ns.db.gameClientContext.api=="GetBuildInfo" and __ns.db.gameClientContext.build=="60001"')
ok('published producer proof retains observed source context', '__ns.Canonical(__proof().client)==__ns.Canonical(__ns.CraftClientContext()) and __ns.Canonical(__proof().client)==__ns.Canonical(__ns.db.gameClientContext)')
ok('five outputs at fixed yield four require two fresh crafts', 'plan.known and plan.units==5 and plan.yield==4 and plan.crafts==2 and plan.output==8 and plan.extra==3')
ok('paired ingredient quantities are six cloth and four thread', 'plan.materials[1].id==2589 and plan.materials[1].n==6 and plan.materials[2].id==4306 and plan.materials[2].n==4')
ok('global mats and market mq cannot replace paired evidence', 'plan.perCraft[1].n==3 and plan.perCraft[2].n==2 and plan.yield~=99')
ok('B06 counts six craft materials plus two direct requests once', 'held==12 and asked==8 and free==4 and #uncertainty==0 and ledger.craftRequested==6 and ledger.itemRequested==2 and ledger.reconciled and ledger.availabilityKnown')
ok('second reagent uses its own paired cost', '(function() local l=__ns.BankItemLedger(4306);return l.requested==4 and l.available==16 and l.reconciled end)()')
ok('B10 material kit deducts recipient outstanding request once', 'kit.rows[1].missing==3 and kit.rows[1].available==4 and kit.rows[1].request==3 and kit.count==1')
ok('B12 separates eight ledger units from three additional kit units', 'proposal.minimum==8 and proposal.target==11 and proposal.kit.units==3 and proposal.ledger.reconciled')
ok('craft outputs never become material consumption history', 'proposal.history.units==0')
ok('real consumer previews have no state inventory or outbound side effects', '__unchanged()')
A.ex('savedProposal=proposal;__ns.G().requests.craft.delivered=1;__capture();__refresh();applied=__ns.ApplyRestockTarget(savedProposal,11,"goal")')
ok('partial output crossing batch boundary recomputes one craft', 'plan.known and plan.units==4 and plan.crafts==1 and plan.materials[1].n==3 and plan.materials[2].n==2')
ok('partial output refresh reaches real ledger kit and restock', 'ledger.requested==5 and free==7 and kit.rows[1].available==7 and proposal.minimum==5 and proposal.target==8')
ok('old restock proposal cannot apply after partial output change', 'not applied and __unchanged()')
A.ex('__ns.G().requests.craft.delivered=4;__capture();__refresh()')
ok('one remaining output still needs one whole fresh craft', 'plan.units==1 and plan.crafts==1 and ledger.craftRequested==3 and __unchanged()')
A.ex('__ns.G().requests.craft.delivered=5;__capture();__refresh()')
ok('zero remaining output leaves direct demand only', 'plan.units==0 and plan.crafts==0 and ledger.requested==2 and free==10 and __unchanged()')

# Every uncertainty scenario must propagate through real downstream consumers.
def unknown(label,mutation,manual=False):
    A.ex('__reset();'+mutation+';__capture();__refresh();applied,applyReason=__ns.ApplyRestockTarget(proposal,20,"goal")')
    ok(label+' has no exact material plan', 'not plan.known and #plan.materials==0 and type(plan.reason)=="string"')
    ok(label+' exposes unknown availability instead of false free stock', '#uncertainty>0 and free==0 and not ledger.availabilityKnown and not ledger.reconciled and #ledger.unknownMaterials>0')
    ok(label+' blocks real kit allocation and policy apply', 'kit.count==0 and kit.rows[1].request==0 and not applied')
    ok(label+' retains uncertainty inside the restock report', 'proposal~=nil and proposal.partial and #proposal.ledger.unknownMaterials>0 and not proposal.ledger.reconciled')
    guidance='applyReason:find("manually with the crafter",1,true)~=nil and applyReason:find("rescan",1,true)==nil' if manual else 'applyReason:find("rescan",1,true)~=nil'
    ok(label+' prioritizes the explicit craft reason and correct next step', 'proposal.confidence:find(plan.reason,1,true)~=nil and applyReason:find(plan.reason,1,true)~=nil and '+guidance)
    ok(label+' stays read-only through refused action', '__unchanged()')

unknown('legacy proof absent','__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence=nil')
unknown('bounded export omits selected recipe','__proof().recipes["item:30001"]=nil')
unknown('variable observed yield','local p=__proof().recipes["item:30001"];p.state="variable";p.minimum=2;p.maximum=4;p.quantity=nil',manual=True)
unknown('optional ingredients','__proof().recipes["item:30001"].state="options"',manual=True)
unknown('ambiguous output observation','__proof().recipes["item:30001"].state="ambiguous"',manual=True)
unknown('wrong source guild','__proof().guild="Other Guild"')
unknown('wrong source character','__proof().who="Tyler Baker"')
unknown('wrong profession binding','__proof().profession="Alchemy"')
unknown('scan timestamp mismatch','__proof().at=__proof().at-1')
unknown('client build mismatch','__proof().client.build="other-build"')
unknown('client interface mismatch','__proof().client.interface=11509')
unknown('client project mismatch','__proof().client.project=2')
unknown('client context omitted','__proof().client=nil')
unknown('legacy proof envelope version','__proof().version=0')
unknown('actual build API unavailable','GetBuildInfo=nil')
unknown('actual build API fails','GetBuildInfo=function() error("synthetic unavailable") end')
unknown('live client changed after export','__clientBuild="60002"')
unknown('unconfirmed recipe source','__ns.G().unconf.recipes={[__ns.me]=true}',manual=True)
unknown('incomplete paired ingredients','__proof().recipes["item:30001"].reagents={}',manual=True)
unknown('same output conflicting profession reagents','local p=__clone(__ns.G().recipes[__ns.me].profs.Tailoring);p.outputEvidence.profession="Alchemy";p.outputEvidence.recipes["item:30001"].reagents["item:2589"]=4;__ns.G().recipes[__ns.me].profs.Alchemy=p',manual=True)
unknown('same output conflicting profession yield','local p=__clone(__ns.G().recipes[__ns.me].profs.Tailoring);p.outputEvidence.profession="Alchemy";p.outputEvidence.recipes["item:30001"].quantity=2;__ns.G().recipes[__ns.me].profs.Alchemy=p',manual=True)
unknown('second matching profession lacks proof','local p=__clone(__ns.G().recipes[__ns.me].profs.Tailoring);p.outputEvidence=nil;__ns.G().recipes[__ns.me].profs.Alchemy=p')
A.ex('''
__reset();local p=__clone(__ns.G().recipes[__ns.me].profs.Tailoring);p.outputEvidence.profession='Alchemy';__ns.G().recipes[__ns.me].profs.Alchemy=p
__capture();__refresh()
''')
ok('two professions with agreeing paired quantities remain exact', 'plan.known and plan.crafts==2 and ledger.requested==8 and __unchanged()')
A.ex('''
__reset();__proof().recipes['item:30001']=nil;__capture()
__ns.ShowRestockTargets(2589);EPUGuildRestockTargets.review:Click()
ui=EPUGuildRestockTargets;rows=__ns.BankItemLedgerRows(2589)
''')
ok('B06 presentation explicitly labels unknown availability', 'rows[1].text:find("UNKNOWN",1,true)~=nil')
ok('actual B12 review retains visible unknown material warning', 'ui.report~=nil and #ui.report.ledger.unknownMaterials==1 and ui.coverage:GetText():find("Unknown craft-material lists: 1",1,true)~=nil')
A.ex('ui.minValue:SetText("20");ui.minimum:Click()')
ok('actual B12 Apply refuses uncertain demand without mutating policy', '__ns.G().needs.list[2589]==nil and __unchanged()')
ok('unknown numeric summary explicitly labels only a partial baseline', 'ui.summary:GetText():find("Partial known-demand baseline",1,true)~=nil and ui.summary:GetText():find("Full target UNKNOWN",1,true)~=nil')
A.ex('ui.targetValue:SetText("37");ui.target:Click()')
ok('both refused Apply controls preserve user-entered quantities', 'ui.minValue:GetText()=="20" and ui.targetValue:GetText()=="37" and __unchanged()')
ok('UI refusal explains the rescan and refresh next step', 'ui.status:GetText():find("Full target unknown",1,true)~=nil and ui.status:GetText():find("rescan",1,true)~=nil and ui.status:GetText():find("refresh",1,true)~=nil')
A.ex('''
__reset();__ns.G().requests.history={who='Tyler Baker',item=2589,qty=28,delivered=28,status='filled',t=__ns.Now()-100,u=__ns.Now(),deliveries={{t=__ns.Now()-50,by=__ns.me,n=28}}}
__proof().recipes['item:30001']=nil;__capture();__refresh()
''')
ok('unresolved craft reason outranks otherwise usable retained history', 'proposal.history.units==28 and proposal.confidence:find("unresolved craft demand",1,true)~=nil and proposal.confidence:find(plan.reason,1,true)~=nil')
ok('partial baseline retains existing formula without speculative craft units', 'proposal.minimum==7 and proposal.target==19 and proposal.partial and __unchanged()')
A.ex('__reset();__capture();__refresh();__ns.ShowRestockTargets(2589);ui=EPUGuildRestockTargets;ui.review:Click()')
ok('known demand keeps existing formula and confidence', 'not proposal.partial and proposal.minimum==8 and proposal.target==11 and proposal.confidence=="Unknown: no usable recent delivery detail"')
ok('known UI keeps suggested values without unknown-target wording', 'ui.summary:GetText():find("Suggested minimum 8; target 8.",1,true)~=nil and ui.summary:GetText():find("Full target UNKNOWN",1,true)==nil and __unchanged()')
ok('no runtime errors', '(__errors or 0)==0')
sys.exit(1 if check.failed else 0)
