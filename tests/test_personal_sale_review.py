"""Selected Market row comparison controls; synthetic evidence only."""
from simcore import *
A=Client('Chris Baker')
A.ex("""
__ns.ShowGatheringMarket()
__calls=0; __marketCalls=0
GetItemInfo=function(id) return 'Fixture item '..id end
__ns.ItemMarketValue=function() __marketCalls=__marketCalls+1; return 500,{volume=77},'fixture' end
__row={item=2447,name='Fixture',price=200,volume=40,rate=.25,metricEvidence={}}
EPUGuildGatheringMarket.selected=__row
EPUGuildGatheringMarket.personalSales:Click()
""")
check('actual Market detail button opens item review without queries',A.ev("EPUGuildPersonalSaleEvidence:IsShown() and EPUGuildPersonalSaleEvidence.item:GetText()=='2447' and __calls==0 and __marketCalls==0"))
check('review labels displayed snapshot and unread personal evidence',A.ev("EPUGuildPersonalSaleEvidence.result:GetText():find('Personal evidence: not read',1,true) and EPUGuildPersonalSaleEvidence.result:GetText():find('not refreshed',1,true)"))
A.ex('__saved=EPUGuildPersonalSaleEvidence.marketReview.text; __row.volume=999; EPUGuildPersonalSaleEvidence.read:Click()')
check('absent API retains independent frozen market evidence',A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='missing' and EPUGuildPersonalSaleEvidence.marketReview.text==__saved and EPUGuildPersonalSaleEvidence.result:GetText():find('Market units/day: 40',1,true) and __marketCalls==0"))
A.ex("""
C_AddOns.IsAddOnLoaded=function() return true end
C_AddOns.GetAddOnMetadata=function() return '173' end
Journalator={API={v1={GetRealmSuccessCountByItemName=function() __calls=__calls+1; return 1 end,GetRealmFailureCountByItemName=function() __calls=__calls+1; return 2 end,GetRealmLastSoldByItemName=function() __calls=__calls+1; return nil end}}}
EPUGuildPersonalSaleEvidence.read:Click()
""")
check('explicit read uses personal API but never refreshes frozen market quote',A.ev('__calls==3 and __marketCalls==0'))
check('review exposes sparse sample window expiration and variant limits',A.ev("(function() local t=EPUGuildPersonalSaleEvidence.result:GetText(); return t:find('Small recorded outcome sample',1,true) and t:find('Window: unknown',1,true) and t:find('expiration-only count',1,true) and t:find('variants may be combined',1,true) and t:find('not market-wide sell-through',1,true) end)()"))
A.ex("EPUGuildPersonalSaleEvidence.item:SetText('2770')")
check('editing item clears both personal and market snapshots',A.ev('EPUGuildPersonalSaleEvidence.snapshot==nil and EPUGuildPersonalSaleEvidence.marketReview==nil'))
A.ex('EPUGuildPersonalSaleEvidence.read:Click()')
check('new item explicit read uses current independent market source',A.ev('__calls==6 and __marketCalls==1 and EPUGuildPersonalSaleEvidence.snapshot.item==2770'))
A.ex('__ns.ShowPersonalSaleEvidence(2770,__row)')
check('mismatched row is never compared to another item',A.ev('EPUGuildPersonalSaleEvidence.marketReview==nil and EPUGuildPersonalSaleEvidence.snapshot==nil'))
A.ex('EPUGuildGatheringMarket.personalSales:Click(); EPUGuildPersonalSaleEvidence:GetScript("OnHide")(EPUGuildPersonalSaleEvidence)')
check('closing review discards both snapshots',A.ev('EPUGuildPersonalSaleEvidence.marketReview==nil and EPUGuildPersonalSaleEvidence.snapshot==nil'))
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
