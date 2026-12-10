"""D12 consumer contract: real B06/B12 APIs and actual controls, synthetic data.

No CraftMaterialPlan/BankRequestStock/BankItemLedger/restock mock or aggregate proof.
Run again on the clean producer composition before considering this audit complete.
"""
import sys
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(5)
def ok(label,expr):check(label,A.ev(expr))
A.ex("""
local g=__ns.G()
g.bank={['Epu Bank']={items={[2589]=10},seen={[2589]=true},v=__ns.Now()}}
g.recipes={};g.mats={};g.donations={}
g.requests={
 history={who='Tyler Baker',item=2589,qty=28,delivered=28,status='filled',t=1,u=__ns.Now(),deliveries={{t=__ns.Now()-86400,by=__ns.me,n=28}}},
 unknownCraft={who='Pip Baker',item=100,qty=20,status='approved',crafter='Tyler Baker',mats='bank',key='item:100',t=__ns.Now(),u=__ns.Now(),by=__ns.me}
}
before=__ns.Canonical(g);outbound=__ns.Canonical(__out)
physical,requested,available,demandEvidence=__ns.BankRequestStock(2589)
ledger=__ns.BankItemLedger(2589);report,reason=__ns.PreviewSupplyContract(2589)
function demandWarning(text)
 text=type(text)=='string' and text:lower() or ''
 return text:find('unknown',1,true) and (text:find('material',1,true) or text:find('demand',1,true))
end
""")
ok('real physical stock stays exactly ten','physical==10 and ledger.physical==10')
ok('approved missing recipe materials remain unknown in actual ledger','#ledger.unknownMaterials==1 and ledger.unknownMaterials[1].id=="unknownCraft"')
ok('unknown craft contributes no invented numeric ingredient demand','requested==0 and ledger.craftRequested==0')
ok('usable retained delivery history does not erase unknown craft coverage','(not report or report.restock.history.units==28 and report.restock.history.events==1) and #ledger.unknownMaterials==1')
ok('preview is read-only for guild state and outbound messages','__ns.Canonical(__ns.G())==before and __ns.Canonical(__out)==outbound')
ok('missing shared recipe evidence recommends rescan','report and report.reason:find("not shared",1,true) and report.reason:find("rescan",1,true)')
ok('unknown demand exposes no numeric suggested quantity','report and report.demandKnown==false and report.suggested==nil')
ok('suggested quantity is absent or explicitly carries material-demand uncertainty','not report and demandWarning(reason) or report and (report.suggested==nil or demandWarning(report.reason) or demandWarning(report.caution) or demandWarning(report.restock.unknown) or demandWarning(report.restock.confidence))')
A.ex('SlashCmdList.EPUGUILD("supplies");w=EPUGuildSupplyContracts;w.item:SetText("2589");w.goal:SetText("7");w.review:Click();reviewText=w.status:GetText()')
ok('actual review keeps user chosen quantity instead of substituting forecast','w.goal:GetText()=="7"')
ok('actual review surfaces specific unknown demand rather than only historical consumption caveat','demandWarning(reviewText)')
ok('actual review separates exact stock and known deductions','reviewText:find("Physical stock 10",1,true) and reviewText:find("known request deductions 0",1,true)')
ok('unknown review never labels a numeric gap as complete','not reviewText:find("suggested gap",1,true) and reviewText:find("No suggested quantity",1,true)')
A.ex('w.title:SetText("Manual supply target");w.hours:SetText("24");w.create:Click();rows=__ns.SupplyContracts();id=rows[1] and rows[1].id')
ok('manual quantity is exact or honestly refused for unknown demand','id and rows[1].quantity==7 and rows[1].delivered==0 or not id and demandWarning(w.status:GetText())')
ok('manual entry is never replaced by a forecast after create','w.goal:GetText()=="7"')
ok('explicit target does not reserve physical stock or change requests','__ns.Canonical(__ns.G())==before and __ns.BankCount(2589)==10')
# If uncertainty blocks new creation, prove existing receipt completion separately.
# Temporarily remove the unknown fixture request to create a known-demand control;
# restore it before any pledge, receipt verification or completion.
A.ex('''if not id then
 local g=__ns.G();local missing=g.requests.unknownCraft;g.requests.unknownCraft=nil
 local clean=__ns.PreviewSupplyContract(2589);id=assert(__ns.CreateSupplyContract(clean,'Existing control',7,__ns.Now()+3600,__ns.GB_KEY))
 g.requests.unknownCraft=missing
end''')
A.ex('pledge=__ns.PledgeSupplyContract(id,7,false,__ns.SupplyContractContext(id));view=__ns.SupplyContractView(id)')
ok('uncertain forecast and own pledge do not imply delivery','pledge and view.delivered==0 and not __ns.CloseSupplyContract(id,false,view.context)')
A.ex("__ns.G().donations.actual={who=__ns.me,item=2589,n=7,to=__ns.GB_KEY,t=__ns.Now()};view=__ns.SupplyContractView(id);verified=__ns.VerifySupplyReceipt(id,'actual',view.context,view.receipts[1])")
ok('actual officer receipt verification stays independent of demand uncertainty','verified=="actual" and __ns.SupplyContractView(id).delivered==7')
A.ex('closed=__ns.CloseSupplyContract(id,false,__ns.SupplyContractView(id).context)')
ok('explicit completion still requires and accepts verified donation evidence','closed==id and __ns.SupplyContractView(id).status=="complete"')
ok('no Lua errors','(__errors or 0)==0')
sys.exit(1 if check.failed else 0)
