"""D12 consumer of actual producer scans; no manually assembled recipe proof.

GetBuildInfo and native profession rows are synthetic inputs. Production scanning,
publishing, CraftMaterialPlan, BankRequestStock, BankLedger and D12 run unchanged.
"""
import sys
from pathlib import Path
from simcore import *
if not (Path(ADDON)/"CraftMaterials.lua").is_file():
    print("FAIL actual CraftMaterials producer is not composed; clean-head dependency pending")
    sys.exit(1)
A=Client('Chris Baker',setup="GetBuildInfo=function()return 'Synthetic client','60001','synthetic date',16001 end;WOW_PROJECT_ID=1")
clients[A.name]=A;tick(5)
def ok(label,expr):check(label,A.ev(expr))
A.ex("""
local g=__ns.G();g.requests={};g.donations={};g.recipes={};g.mats={}
g.bank={['Epu Bank']={items={[2589]=10},seen={[2589]=true},v=__ns.Now()}}
__TS={{'Synthetic bundle','easy',2996}};__TSR={[1]={{2589,2}}}
GetTradeSkillNumMade=function()return 5,5 end
__fire('TRADE_SKILL_SHOW')
""")
tick(4)
A.ex("""
g=__ns.G();g.requests.craft={who='Tyler Baker',crafter=__ns.me,item=2996,key='item:2996',qty=11,status='approved',mats='bank',t=__ns.Now(),u=__ns.Now(),by=__ns.me}
plan=__ns.CraftMaterialPlan(g.requests.craft)
held,asked,free,uncertainty=__ns.BankRequestStock(2589);ledger=__ns.BankItemLedger(2589)
knownPreview=__ns.PreviewSupplyContract(2589)
observed=g.recipes[__ns.me].profs.Tailoring.outputEvidence
""")
ok('native scan publishes its actually observed GetBuildInfo context','observed.client and observed.client.api=="GetBuildInfo" and observed.client.build=="60001" and __ns.db.gameClientContext.build=="60001"')
ok('actual scanner fixed yield drives remaining craft count','plan.known and plan.yield==5 and plan.crafts==3 and plan.materials[1].id==2589 and plan.materials[1].n==6')
ok('actual fourth return is empty for paired fixed observation','held==10 and asked==6 and free==4 and type(uncertainty)=="table" and #uncertainty==0')
ok('known ledger reconciles without changing exact physical stock','ledger.physical==10 and ledger.craftRequested==6 and ledger.knownReconciled and ledger.reconciled and ledger.availabilityKnown')
ok('actual D12 consumes known material demand','knownPreview and knownPreview.restock.ledger.requested==6 and knownPreview.suggested==0')
A.ex("GetTradeSkillNumMade=function()return 5,7 end;__fire('TRADE_SKILL_UPDATE')")
tick(4)
A.ex('plan=__ns.CraftMaterialPlan(g.requests.craft);held,asked,free,uncertainty=__ns.BankRequestStock(2589);ledger=__ns.BankItemLedger(2589)')
ok('variable native output remains unknown rather than selecting one yield','not plan.known and #plan.materials==0')
ok('unknown demand conservatively clamps free without erasing physical stock','held==10 and asked==0 and free==0 and #uncertainty==1 and uncertainty[1].id=="craft" and type(uncertainty[1].reason)=="string"')
ok('ledger distinguishes known arithmetic from unavailable demand coverage','ledger.knownReconciled and not ledger.reconciled and not ledger.availabilityKnown and #ledger.stockUncertainty==1 and #ledger.unknownMaterials==1')
A.ex('stale,staleReason=__ns.CreateSupplyContract(knownPreview,"Stale",4,__ns.Now()+3600,__ns.GB_KEY)')
ok('changed actual source invalidates previously reviewed supply proposal','not stale')
ok('variable-output refusal preserves reason and recommends manual review, not rescan','staleReason:find("variable",1,true) and staleReason:find("Review requirements with the crafter",1,true) and not staleReason:find("rescan",1,true)')
A.ex('GetTradeSkillNumMade=function()return 5,5 end;__fire("TRADE_SKILL_UPDATE")')
tick(4)
ok('fresh fixed native scan restores known plan','__ns.CraftMaterialPlan(g.requests.craft).known')
A.ex('knownPreview=__ns.PreviewSupplyContract(2589)')
A.ex("GetBuildInfo=function()return 'Synthetic client','60002','synthetic date',16001 end;held,asked,free,uncertainty=__ns.BankRequestStock(2589)")
ok('real current-client build change invalidates prior observed evidence','held==10 and free==0 and #uncertainty==1 and not __ns.CraftMaterialPlan(g.requests.craft).known')
A.ex('mismatch,mismatchReason=__ns.CreateSupplyContract(knownPreview,"Changed build",4,__ns.Now()+3600,__ns.GB_KEY);mismatchPreview=__ns.PreviewSupplyContract(2589)')
ok('outdated client evidence names actual producer reason and rescan step','not mismatch and mismatchReason:find("build/interface/project",1,true) and mismatchReason:find("rescan",1,true) and mismatchPreview.reason:find("rescan",1,true)')
A.ex('__fire("TRADE_SKILL_UPDATE")')
tick(4)
ok('actual rescan on new observed build restores known material count','__ns.CraftMaterialPlan(g.requests.craft).known and __ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence.client.build=="60002"')
A.ex('__TSR[1]={};__fire("TRADE_SKILL_UPDATE")')
tick(4)
A.ex('optionsPreview=__ns.PreviewSupplyContract(2589)')
ok('optional or incomplete native ingredients recommend manual review rather than repeated rescan','optionsPreview.reason:find("optional ingredient choices",1,true) and optionsPreview.reason:find("Review requirements with the crafter",1,true) and not optionsPreview.reason:find("rescan",1,true)')
A.ex("__TS={{'Synthetic first bundle','easy',2996},{'Synthetic second bundle','easy',2996}};__TSR={[1]={{2589,2}},[2]={{2589,3}}};__fire('TRADE_SKILL_UPDATE')")
tick(4)
A.ex('ambiguousPreview=__ns.PreviewSupplyContract(2589);__ns.OpenSupplyContracts();w=EPUGuildSupplyContracts;w.item:SetText("2589");w.goal:SetText("9");w.review:Click()')
ok('duplicate native output identity is explained as ambiguous with manual guidance','ambiguousPreview.reason:find("ambiguous",1,true) and ambiguousPreview.reason:find("arrange materials manually",1,true) and not ambiguousPreview.reason:find("rescan",1,true)')
ok('actual ambiguous review preserves typed value and does not promise a rescan fix','w.goal:GetText()=="9" and w.status:GetText():find("ambiguous",1,true) and not w.status:GetText():find("rescan",1,true)')
A.ex('GetBuildInfo=nil;held,asked,free,uncertainty=__ns.BankRequestStock(2589)')
ok('missing native context cannot borrow existing proof confidence','held==10 and free==0 and #uncertainty==1')
ok('no Lua runtime errors','(__errors or 0)==0')
sys.exit(1 if check.failed else 0)
