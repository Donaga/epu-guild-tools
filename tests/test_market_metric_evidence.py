"""Metric scopes and timestamps stay separate; price refresh never invents demand freshness."""
from simcore import *
A = Client('Chris Baker')
A.ex("""
AHledgerAPI={GetPrice=function(id)
 return {minBuyout=id==30000 and 10000 or 1000,median=id==30000 and 10000 or 1000,
   soldPerDay=100,updated=id==30000 and __now or __now-25000,snapshot=id==2589,market='Test source market'}
end}
__ns.cdb.recipes={Tailoring={rank=100,market={[30000]={quantity=2,reagents={2589,1,2592,2}}}}}
__craft=__ns.CraftingMarketRows('ledger',{Tailoring=100})[1]
__metrics=__craft.metricEvidence
""")
check('price records its own source timestamp',A.ev('__metrics.price.sourceAt==__now'))
check('volume never borrows the price timestamp',A.ev('__metrics.volume.available and __metrics.volume.sourceAt==nil'))
check('missing sell-through remains unavailable',A.ev('not __metrics.sellThrough.available'))
check('AHledger realm or region scope is unconfirmed',A.ev('__metrics.price.scope')=='source market; realm/region scope unconfirmed')
check('quote observation time is distinct from source age',A.ev('__metrics.volume.queriedAt==__now and __metrics.volume.sourceAt==nil'))
check('selected recipe keeps every ingredient quote',A.ev('#__craft.ingredientEvidence==2'))
check('ingredient quote keeps old timestamp and snapshot flag',A.ev('__craft.ingredientEvidence[1].metric.sourceAt==__now-25000 and __craft.ingredientEvidence[1].metric.snapshot'))
check('evidence does not change profit or reagent costs',A.ev('__craft.price==10000 and __craft.cost==3000 and __craft.profit==16000'))
A.ex('__lines=table.concat(__ns.MarketEvidenceLines(__craft)," / ")')
check('per-metric lines visibly preserve missing data','Sell-through evidence: unavailable' in A.ev('__lines') and 'Units/day evidence: AHledger' in A.ev('__lines'))
check('known ingredient snapshot and stale age are visible','bundled snapshot' in A.ev('__lines') and '(stale)' in A.ev('__lines'))
A.ex("""
AHledgerAPI.GetPrice=function(id)
 if id==2592 then return nil end
 return {minBuyout=1000,updated=__now}
end
__missing=__ns.CraftingMarketRows('ledger',{Tailoring=100})[1]
""")
check('missing ingredient quote remains unavailable without a cost',A.ev('__missing.cost==nil and not __missing.ingredientEvidence[2].metric.available'))
A.ex("""
AHledgerAPI.GetPrice=function(id) return {minBuyout=id==2589 and 1000 or 100,updated=__now} end
__ns.cdb.recipes.Tailoring.market[30000].alts={{quantity=2,reagents={2592,1}}}
__alternate=__ns.CraftingMarketRows('ledger',{Tailoring=100})[1]
""")
check('ingredient evidence follows the selected cheaper recipe',A.ev('__alternate.cost==100 and #__alternate.ingredientEvidence==1 and __alternate.ingredientEvidence[1].item==2592'))
A.ex('__ns.cdb.recipes.Tailoring.market[30000].alts=nil')
A.ex("""
TSM_API={GetCustomPriceValue=function(source,item)
 return ({dbminbuyout=6000,dbregionsaleavg=7000,dbregionsoldperday=40,dbregionsalerate=0})[source]
end}
__tsm=__ns.GatheringMarketRows('tsm')[1]
""")
check('TSM listing price is scoped separately from regional demand',A.ev('__tsm.metricEvidence.price.scope=="realm listing" and __tsm.metricEvidence.volume.scope=="regional estimate"'))
check('zero sell-through is known zero not unavailable',A.ev('__tsm.rate==0 and __tsm.metricEvidence.sellThrough.available'))
check('TSM query does not invent source timestamps',A.ev('__tsm.metricEvidence.price.sourceAt==nil and __tsm.metricEvidence.sellThrough.sourceAt==nil'))
A.ex('TSM_API.GetCustomPriceValue=function(source) return ({dbregionsaleavg=7000})[source] end; __regional=__ns.GatheringMarketRows("tsm")[1]')
check('TSM regional fallback changes price scope',A.ev('__regional.metricEvidence.price.scope')=='regional average')
A.ex("""
Auctionator={API={v1={GetAuctionPriceByItemID=function() return 5000 end,GetAuctionAgeByItemID=function() return 2 end}}}
__auction=__ns.GatheringMarketRows('auctionator')[1]
""")
check('Auctionator scan age applies only to price',A.ev('__auction.metricEvidence.price.ageDays==2 and __auction.metricEvidence.volume.ageDays==nil'))
check('Auctionator cannot invent demand metrics',A.ev('not __auction.metricEvidence.volume.available and not __auction.metricEvidence.sellThrough.available'))
A.ex('__future={metricEvidence={price={available=true,source="Test",scope="Test",sourceAt=__now+600}}}; __futureLines=table.concat(__ns.MarketEvidenceLines(__future)," / ")')
check('future timestamp is not called fresh','future; freshness unconfirmed' in A.ev('__futureLines'))
A.ex('AHledgerAPI.GetPrice=function() return {minBuyout=1000,updated="2026-12-10"} end; __date=__ns.GatheringMarketRows("ledger")[1]')
check('date-only price does not claim precise age','precise age unknown' in A.ev('table.concat(__ns.MarketEvidenceLines(__date)," / ")'))
A.ex('__ns.VENDOR_PRICES={[2589]=200}; __vendor=__ns.CraftingMarketRows("ledger",{Tailoring=100})[1]')
check('vendor fallback identifies reference instead of market freshness',A.ev('__vendor.ingredientEvidence[1].metric.timeless and __vendor.ingredientEvidence[1].metric.source=="EPU vendor table"'))
A.ex("""
AHledgerAPI.GetPrice=function(id) return {minBuyout=10000,median=10000,soldPerDay=40,updated=__now} end
SlashCmdList.EPUGUILD('market'); EPUGuildGatheringMarket.buyTab:Click()
__hover=nil
for _,button in ipairs(__frames) do if button.row and button.row.item==30000 and button.summary then __hover=button end end
GameTooltip._lines={}; __hover:GetScript('OnEnter')(__hover); __hoverLines=table.concat(GameTooltip._lines,' / ')
""")
check('actual craft tooltip shows per-metric and ingredient evidence','Price evidence: AHledger' in A.ev('__hoverLines') and 'Sell-through evidence: unavailable' in A.ev('__hoverLines') and 'Ingredient 2589 evidence:' in A.ev('__hoverLines'))
check('malformed or missing row has no invented evidence',A.ev('#__ns.MarketEvidenceLines(nil)==0'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
