"""Hypothetical fee/relist models distinguish material value from cash spending."""
from simcore import *
A=Client('Chris Baker')
A.ex("""
__row={quantity=2,cost=1000,price=1000,score=123}
__plan={buyCost=1000,direct={}}
__assume={feePct=5,depositCopper=100,failedListings=2}
__s=__ns.MarketProfitScenario(__row,3,__plan,__assume)
""")
check('selected output and all-material value include owned ingredients',A.ev('__s.output==6 and __s.materialCost==3000 and __s.cashMaterials==1000'))
check('fees and failed deposits reduce economic profit',A.ev('__s.payout==5700 and __s.failedListingLoss==200 and __s.economicProfit==2500'))
check('cash surplus is separate from economic profit',A.ev('__s.cashSurplus==4500 and __s.cashSurplus~=__s.economicProfit'))
check('cash reserve includes each assumed failed listing and final deposit',A.ev('__s.initialCash==1100 and __s.cashBeforeSale==1300'))
check('break-even price accounts for per-unit fee rounding',A.ev('__s.breakEvenUnitPrice==563 and __s.cashBreakEvenUnitPrice==211'))
check('break-even price is the minimum whole-copper threshold',A.ev('math.floor(__s.breakEvenUnitPrice*.95)*6>=3200 and math.floor((__s.breakEvenUnitPrice-1)*.95)*6<3200'))
check('fees remain labelled as assumptions not verified market facts',A.ev('__s.feeOrigin')=='user assumption; not source-verified')
check('scenario never rewrites row plan or user inputs',A.ev('__row.score==123 and __row.cost==1000 and __plan.buyCost==1000 and __assume.feePct==5'))
A.ex('__owned=__ns.MarketProfitScenario(__row,3,{buyCost=0,direct={}},{feePct=5,depositCopper=0})')
check('fully owned materials still have quoted opportunity cost',A.ev('__owned.materialCost==3000 and __owned.cashMaterials==0 and __owned.economicProfit==2700 and __owned.cashSurplus==5700'))
A.ex('__unknown=__ns.MarketProfitScenario(__row,3,__plan,{depositCopper=100,failedListings=2})')
check('unknown fee cannot produce payout profit or break-even',A.ev('__unknown.payout==nil and __unknown.economicProfit==nil and __unknown.breakEvenUnitPrice==nil and __unknown.cashMaterials==1000'))
A.ex('__unknown=__ns.MarketProfitScenario(__row,3,__plan,{feePct=5,failedListings=2})')
check('unknown deposit keeps failed-listing losses and profit unavailable',A.ev('__unknown.failedListingLoss==nil and __unknown.economicProfit==nil and __unknown.initialCash==nil'))
A.ex('__zero=__ns.MarketProfitScenario(__row,3,__plan,{feePct=5,failedListings=0})')
check('zero failures need no invented deposit for economic profit',A.ev('__zero.failedListingLoss==0 and __zero.economicProfit==2700 and __zero.initialCash==nil'))
A.ex('__zero=__ns.MarketProfitScenario({quantity=1,cost=0,price=0},1,{buyCost=0},{feePct=0,depositCopper=0})')
check('zero prices costs and fee are valid without infinite ROI',A.ev('__zero.economicProfit==0 and __zero.roi==nil and __zero.breakEvenUnitPrice==0 and __zero.initialCash==0'))
A.ex('__unknown=__ns.MarketProfitScenario({quantity=1,price=1000},1,{buyCost=0},{feePct=5,depositCopper=0})')
check('missing material valuation cannot become free profit',A.ev('__unknown.materialCost==nil and __unknown.economicProfit==nil and __unknown.cashSurplus==950'))
A.ex('__unknown=__ns.MarketProfitScenario(__row,1,{}, {feePct=5,depositCopper=0})')
check('missing direct purchase prices keep cash scenario unavailable',A.ev('__unknown.economicProfit==900 and __unknown.cashMaterials==nil and __unknown.cashSurplus==nil'))
A.ex('__loss=__ns.MarketProfitScenario(__row,1,__plan,{feePct=5,depositCopper=100,failedListings=5,salePriceCopper=100})')
check('explicit lower sale price produces a loss scenario',A.ev('__loss.economicProfit==-1310 and __loss.unitSalePrice==100'))
for label,crafts,quantity in [('zero batch','0','1'),('fractional batch','1.5','1'),('fractional output','1','1.5'),('nan batch','0/0','1')]:
 check(label+' is rejected',A.ev('not __ns.MarketProfitScenario({quantity='+quantity+'},'+crafts+',{},{}).valid'))
check('fee at 100 percent stays unavailable without division by zero',A.ev('__ns.MarketProfitScenario(__row,1,__plan,{feePct=100}).breakEvenUnitPrice') is None)
check('invalid relist count is rejected',A.ev('not __ns.MarketProfitScenario(__row,1,__plan,{feePct=5,failedListings=-1}).valid'))
check('invalid discount is rejected',A.ev('not __ns.MarketProfitScenario(__row,1,__plan,{feePct=5,vendorDiscountPct=101}).valid'))
A.ex("""
__vendor={quantity=2,cost=1000,price=1000,ingredientEvidence={
 {item=1,quantity=2,unitPrice=100,metric={available=true,timeless=true,source='EPU vendor table'}},
 {item=2,quantity=1,unitPrice=800,metric={available=true,source='AHledger'}}}}
__discount=__ns.MarketProfitScenario(__vendor,3,{buyCost=500,direct={[1]=3}},{feePct=5,depositCopper=0,vendorDiscountPct=10})
""")
check('discount applies only to quoted vendor components',A.ev('__discount.materialDiscount==60 and __discount.materialCost==2940'))
check('discounted missing cash differs from full vendor-material adjustment',A.ev('__discount.cashDiscount==30 and __discount.cashMaterials==470'))
A.ex("""
__duplicate={quantity=1,cost=300,price=1000,ingredientEvidence={
 {item=1,quantity=1,unitPrice=100,metric={available=true,timeless=true,source='EPU vendor table'}},
 {item=1,quantity=2,unitPrice=100,metric={available=true,timeless=true,source='EPU vendor table'}}}}
__dup=__ns.MarketProfitScenario(__duplicate,1,{buyCost=200,direct={[1]=2}},{feePct=5,depositCopper=0,vendorDiscountPct=10})
""")
check('repeated vendor ingredient does not double-discount missing cash',A.ev('__dup.materialDiscount==30 and __dup.cashDiscount==20'))
A.ex('__discount=__ns.MarketProfitScenario(__row,1,__plan,{feePct=5,depositCopper=0,vendorDiscountPct=10})')
check('missing vendor proof cannot discount arbitrary materials',A.ev('not __discount.vendorAdjustmentKnown and __discount.materialCost==nil and __discount.economicProfit==nil'))
A.ex('__bad=__ns.MarketProfitScenario({quantity=1,cost=math.huge,price=1000},1,__plan,{feePct=5,depositCopper=0})')
check('non-finite costs stay unknown',A.ev('__bad.materialCost') is None)
check('unsafe batch multiplication never produces a forecast',A.ev('__ns.MarketProfitScenario({quantity=1,cost=9007199254740991,price=1},1000000,{},{}).materialCost') is None)
A.ex('__scenarioLines=table.concat(__ns.MarketProfitScenarioLines(__s)," / ")')
check('presentation distinguishes assumed fees quoted value and cash','not source-verified' in A.ev('__scenarioLines') and 'includes owned' in A.ev('__scenarioLines') and 'cash surplus excludes owned-material value' in A.ev('__scenarioLines'))
check('presentation states final-sale and rounding assumptions','not a sales forecast' in A.ev('__scenarioLines') and 'rounded down per output item' in A.ev('__scenarioLines'))
check('invalid presentation has no invented numbers','Scenario unavailable' in A.ev('table.concat(__ns.MarketProfitScenarioLines(nil)," / ")'))
A.ex("""
AHledgerAPI={GetPrice=function(id) return {minBuyout=10000,median=10000,updated=__now} end}
__ns.VENDOR_PRICES={[2589]=100}
__ns.ItemCount=function() return 0 end
__ns.cdb.recipes={Tailoring={rank=100,market={[30000]={quantity=1,reagents={2589,2}}}}}
__quoted=__ns.CraftingMarketRows('ledger',{Tailoring=100})[1]
__plan=__ns.CraftingMaterialPlan('ledger',__quoted,2,{Tailoring=100})
__realScenario=__ns.MarketProfitScenario(__quoted,2,__plan,{feePct=5,depositCopper=0,vendorDiscountPct=10})
""")
check('real recipe quotes retain vendor unit price for sensitivity',A.ev('__quoted.ingredientEvidence[1].unitPrice==100 and __realScenario.materialDiscount==40 and __realScenario.cashDiscount==40'))
A.ex('__overflow=__ns.MarketProfitScenario({quantity=1,cost=9007199254740991,price=0},1,{buyCost=0},{feePct=5,depositCopper=9007199254740991,failedListings=1})')
check('unsafe combined material and relist cost stays unavailable',A.ev('__overflow.economicProfit==nil and __overflow.breakEvenUnitPrice==nil'))
A.ex('__inconsistent=__ns.MarketProfitScenario(__vendor,1,{buyCost=1,direct={[1]=2}},{feePct=5,depositCopper=0,vendorDiscountPct=10})')
check('inconsistent discount never clamps a cash quote to free',A.ev('__inconsistent.cashMaterials') is None)
A.ex("""
__minimal=true
for _,fee in ipairs({0,2.5,5,15,99.9}) do
 for _,cost in ipairs({0,1,19,1000}) do
  for _,quantity in ipairs({1,2,7}) do
   local s=__ns.MarketProfitScenario({quantity=quantity,cost=cost,price=1000},1,{buyCost=0},{feePct=fee,depositCopper=3,failedListings=2})
   local p=s.breakEvenUnitPrice
   if not p or math.floor(p*(100-fee)/100)*quantity<cost+6
      or p>0 and math.floor((p-1)*(100-fee)/100)*quantity>=cost+6 then __minimal=false end
  end
 end
end
""")
check('break-even stays minimal across fee output and cost boundaries',A.ev('__minimal'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
