"""Exercise real shopping, bag and route consumers with missing/throwing APIs."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(1)
A.ex('''
__ns.ShoppingList=function() return {{id=2589,buy=3}} end
Auctionator={API={v1={CreateShoppingList=function(caller,name,terms) __export={caller,name,terms[1]} end}}}
__ns.ExportAuctionator()
''')
check('shopping export works without optional search conversion',A.ev('__export[1]=="EPUGuild" and __export[3]=="Linen Cloth"'))
A.ex('Auctionator.API.v1.ConvertToSearchString=function() error("private path and token") end; __ns.ExportAuctionator()')
check('throwing search formatter keeps literal-name export fallback',A.ev('__export[3]=="Linen Cloth" and __ns.OptionalAddonCapability("auctionator.search").status=="disabled" and __ns.HasAuctionator()'))
A.ex('''
__exports=0
Auctionator.API.v1.CreateShoppingList=function() __exports=__exports+1; error('PRIVATE KEY abc123') end
__ns.ExportAuctionator(); __ns.ExportAuctionator()
''')
check('failed shopping export is not repeatedly invoked',A.ev('__exports')==1)
check('failed shopping API disables export capability',not A.ev('__ns.HasAuctionator()'))
check('user export error never contains raw addon exception', 'PRIVATE KEY' not in A.ev('table.concat(__log,"|")'))
A.ex('Auctionator.API.v1.CreateShoppingList=function(caller,name,terms) __export={caller,name,terms[1]} end; __ns.ExportAuctionator()')
check('replacement shopping API recovers real export',A.ev('__ns.HasAuctionator() and __export[3]=="Linen Cloth"'))
A.ex('''
__refreshes=0
Baganator.API.RequestItemButtonsRefresh=function() __refreshes=__refreshes+1; error('PRIVATE refresh error') end
__ns.RefreshBagMarkers(); __ns.RefreshBagMarkers()
''')
check('bag refresh errors are quarantined without breaking Blizzard bags',A.ev('__refreshes==1 and __ns.OptionalAddonCapability("baganator.refresh").status=="disabled" and __ns.OptionalAddonAvailable("baganator.widget")'))
A.ex('__callbackResult=__corner.onUpdate(nil,5)')
check('deferred widget callback error is contained',A.ev('__callbackResult==nil and __ns.OptionalAddonCapability("baganator.widget").reason=="deferred-error"'))
A.ex('Baganator.API.RequestItemButtonsRefresh=function() __refreshes=__refreshes+1 end; __ns.RefreshBagMarkers()')
check('failed widget does not disable working bag refresh',A.ev('__refreshes==2 and __ns.OptionalAddonAvailable("baganator.refresh")'))
A.ex('''
local hbd={GetPlayerZonePosition=function() return .1,.2,999 end,GetZoneSize=function() return 1000,1000 end}
LibStub=function(name) if name=='HereBeDragons-2.0' then return hbd end end
__ns.HERB_SPOTS[999]={[2447]={{.1,.2}}}
__ns.cdb.herbSpots={[999]={[2447]={{.3,.4}}}}
__iterations=0
GatherMate2={GetNodesForZone=function()
 local count=0
 return function()
  __iterations=__iterations+1; count=count+1
  if count==1 then return 10,401 end
  error('PRIVATE deferred iterator failure')
 end
end,DecodeLoc=function() return .8,.9 end}
__points=__ns.GatheringRoutePreview(nil,182)
''')
check('deferred iterator failure retains bundled and personal route points only',A.ev('#__points==2 and __points[1].x==.1 and __points[2].x==.3'))
check('deferred iterator is disabled after consumer catches it',A.ev('__ns.OptionalAddonCapability("gathermate.nodes").reason=="deferred-error"'))
A.ex('__again=__ns.GatheringRoutePreview(nil,182)')
check('subsequent previews keep standalone fallback without retrying failed iterator',A.ev('#__again==2 and __iterations==2'))
A.ex('''
GatherMate2={GetNodesForZone=function() return pairs({[10]=401}) end,
DecodeLoc=function() return .8,.9 end,
GetNameForNode=function() error('private name failure') end}
__ITEMS[2447]='Peacebloom'
__points=__ns.GatheringRoutePreview(2447,182)
''')
check('optional name failure retains standalone matching-herb points',A.ev('#__points==2 and __ns.OptionalAddonCapability("gathermate.name").status=="disabled" and __ns.OptionalAddonAvailable("gathermate.nodes")'))
A.ex('__points=__ns.GatheringRoutePreview(nil,182)')
check('all-material routes do not require optional node-name API',A.ev('#__points')==3)
A.ex('GatherMate2.DecodeLoc=function() return -1,5 end; __points=__ns.GatheringRoutePreview(nil,182)')
check('bad external coordinates do not replace known route points',A.ev('#__points==2 and __ns.OptionalAddonCapability("gathermate.decode").status=="disabled"'))
check('actual consumer failure paths produce no runtime errors',(A.ev('__errors') or 0)==0)
B=Client('Tyler Baker')
B.ex("""
__registrations=0
Baganator.API.RegisterCornerWidget=function(label,id,check,create,options)
 __registrations=__registrations+1; create(nil)
end
__fire('PLAYER_LOGIN')
""")
check('synchronous registration callback failure remains quarantined',B.ev('__registrations==1 and __ns.OptionalAddonCapability("baganator.widget").reason=="deferred-error"'))
B.ex('__fire("PLAYER_LOGIN")')
check('failed synchronous registration is not silently retried',B.ev('__registrations')==1)
check('synchronous registration failure causes no runtime error',(B.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
