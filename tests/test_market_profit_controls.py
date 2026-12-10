"""D05 controls calculate explicit hypothetical assumptions without mutating live inputs."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''__ns.UI:Show();__row={name='Example craft',item=2589,quantity=2,cost=100,price=200,recipe={reagents={}}};__plan={buyCost=80,direct={}}
__ns.OpenMarketProfitScenario(__row,2,__plan)
''')
check('scenario opens from an eligible craft snapshot',A.ev('EPUGuildProfitScenario:IsShown()'))
check('fee and deposit require explicit user assumptions',A.ev('EPUGuildProfitScenario.inputs.feePct:GetText()=="" and EPUGuildProfitScenario.inputs.depositCopper:GetText()==""'))
A.ex('EPUGuildProfitScenario.calculate:Click()')
check('missing assumptions stay unknown rather than implying profit','unknown' in A.ev('EPUGuildProfitScenario.result:GetText()'))
A.ex(r'''local w=EPUGuildProfitScenario
w.inputs.feePct:SetText('5');w.inputs.depositCopper:SetText('10');w.inputs.failedListings:SetText('2');w.calculate:Click()
__expected=table.concat(__ns.MarketProfitScenarioLines(__ns.MarketProfitScenario(__row,2,__plan,{feePct=5,depositCopper=10,failedListings=2,salePriceCopper=200,vendorDiscountPct=0})),'\n\n')
''')
check('actual calculate button uses entered assumptions exactly',A.ev('EPUGuildProfitScenario.result:GetText()==__expected'))
check('result separates economic value and missing-material cash','Economic batch profit' in A.ev('EPUGuildProfitScenario.result:GetText()') and 'Cash surplus' in A.ev('EPUGuildProfitScenario.result:GetText()'))
check('result declares hypothetical complete sale and unverified fees','not a sales forecast' in A.ev('EPUGuildProfitScenario.result:GetText()') and 'not source-verified' in A.ev('EPUGuildProfitScenario.result:GetText()'))
A.ex('__row.cost=999;__plan.buyCost=999;EPUGuildProfitScenario.calculate:Click()')
check('opened snapshot cannot silently adopt changed row or plan',A.ev('EPUGuildProfitScenario.row.cost==100 and EPUGuildProfitScenario.plan.buyCost==80 and EPUGuildProfitScenario.result:GetText()==__expected'))
A.ex("EPUGuildProfitScenario.inputs.feePct:SetText('five');EPUGuildProfitScenario.calculate:Click()")
check('invalid typed assumptions get actionable explanation','Use numbers only' in A.ev('EPUGuildProfitScenario.result:GetText()'))
A.ex("EPUGuildProfitScenario.inputs.feePct:SetText('5');EPUGuildProfitScenario.inputs.failedListings:SetText('1.5');EPUGuildProfitScenario.calculate:Click()")
check('fractional relist counts never produce a profit result','Scenario unavailable' in A.ev('EPUGuildProfitScenario.result:GetText()'))
A.ex('__ns.OpenMarketProfitScenario(__row,1,__plan)')
check('selecting new snapshot clears prior fee and relist assumptions',A.ev('EPUGuildProfitScenario.inputs.feePct:GetText()=="" and EPUGuildProfitScenario.inputs.failedListings:GetText()=="0"'))
check('non-craft item cannot open scenario',A.ev('__ns.OpenMarketProfitScenario({item=2589},1,{})') is False)
A.ex('''__ns.ShowGatheringMarket();local m=EPUGuildGatheringMarket
m.selected=__row
__ns.CraftingMaterialPlan=function() return {buyCost=10,direct={}} end
m.scenario:Click()
''')
check('actual market detail button opens selected craft scenario',A.ev('EPUGuildProfitScenario.row.name=="Example craft" and EPUGuildProfitScenario:IsShown()'))
check('scenario never persists assumptions or changes source recipe',A.ev('__ns.cdb.marketScenario==nil and __row.cost==999'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
