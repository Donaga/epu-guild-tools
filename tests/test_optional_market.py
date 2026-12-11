"""Actual market adapters use per-operation guarded optional contracts."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(1)
A.ex('''
function __quote(source,item)
 for _,row in ipairs(__ns.GatheringMarketRows(source)) do if row.item==(item or 2447) then return row end end
end
AHledgerAPI=setmetatable({}, {__index=function() error('PRIVATE lookup error') end})
__q=__quote('ledger')
''')
check('throwing AHledger lookup produces unknown price without breaking rows',A.ev('__q.price==nil and not __q.metricEvidence.price.available'))
A.ex('''
__reads=0
AHledgerAPI={GetPrice=function() __reads=__reads+1; return setmetatable({}, {__index=function() error('PRIVATE row error') end}) end}
__q=__quote('ledger')
''')
check('throwing price-row field access is guarded and quarantined',A.ev('__q.price==nil and __reads==1 and __ns.OptionalAddonCapability("ledger.price").reason=="deferred-error"'))
A.ex('''
AHledgerAPI={GetPrice=function() return {minBuyout=500,median=600,soldPerDay=20} end}
__q=__quote('ledger')
''')
check('replacement AHledger API recovers original price and demand arithmetic',A.ev('__q.price==500 and __q.volume==20 and __q.score==10000'))
A.ex('''
TSM_API=5
__q=__quote('tsm')
''')
check('malformed TSM global falls back to unknown price',A.ev('__q.price==nil and __q.rate==nil'))
A.ex('''
__tsmCalls=0
TSM_API={GetCustomPriceValue=function() __tsmCalls=__tsmCalls+1; error('PRIVATE expression failure') end}
__q=__quote('tsm')
''')
check('failing TSM consumer stops retrying API for every catalog item',A.ev('__q.price==nil and __tsmCalls==1 and __ns.OptionalAddonCapability("tsm.price").status=="disabled"'))
A.ex('''
Auctionator={API={v1={GetAuctionPriceByItemID=function() return 800 end,GetAuctionAgeByItemID=function() error('PRIVATE scan age failure') end}}}
__q=__quote('auctionator')
''')
check('failed optional scan age does not erase working Auctionator price',A.ev('__q.price==800 and __q.ageDays==nil and __ns.OptionalAddonAvailable("auctionator.price")'))
check('failed scan age remains unknown in independent evidence',A.ev('__q.metricEvidence.price.ageDays==nil and __q.metricEvidence.volume.available==false'))
A.ex('Auctionator.API.v1=5; __q=__quote("auctionator")')
check('changed Auctionator shape does not throw through market',A.ev('__q.price==nil'))
A.ex('AHledgerAPI=5; TSM_API=5; Auctionator=5; __ns.UI:Show(); __ns.UI:SetView("market")')
check('actual market page opens without any compatible price provider',A.ev('__ns.UI.view=="market" and EPUGuildGatheringMarket:IsShown()'))
check('consumer errors never print private addon error text','PRIVATE' not in A.ev('table.concat(__log,"|")'))
check('no market runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
