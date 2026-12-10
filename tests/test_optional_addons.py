"""Optional adapters inspect shape safely and quarantine failures independently."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(1)
A.ex('Auctionator=nil; __calls=0')
check('missing addon is explicit',A.ev('__ns.OptionalAddonCapability("ledger.price").status')=='missing')
check('unknown contract is explicit',A.ev('__ns.OptionalAddonCapability("invented.api").status')=='unknown')
check('unknown API is never called',A.ev('(select(1,__ns.CallOptionalAddon("invented.api")))==false'))
A.ex('AHledgerAPI={GetPrice=function(item) __calls=__calls+1; return {median=item} end}')
check('shape inspection reports available but untested',A.ev('__ns.OptionalAddonAvailable("ledger.price") and not __ns.OptionalAddonCapability("ledger.price").tested'))
check('inspection has no external side effects',A.ev('__calls')==0)
A.ex('__ok,__row=__ns.CallOptionalAddon("ledger.price",2447)')
check('static adapter passes original args and results',A.ev('__ok and __row.median==2447 and __calls==1'))
check('successful invocation is recorded separately from presence',A.ev('__ns.OptionalAddonCapability("ledger.price").tested'))
A.ex('__list=__ns.OptionalAddonCapabilities(); __list[1].status="modified"')
check('status records do not mutate registry',A.ev('__ns.OptionalAddonCapability("ledger.price").status')=='available')
A.ex('''
Auctionator={API={v1={GetAuctionPriceByItemID=function(addon,item) return item==2447 and 500 or nil end,
GetAuctionAgeByItemID=function() error('PRIVATE PATH TOKEN character-name') end}}}
''')
A.ex('__ok,__value=__ns.CallOptionalAddon("auctionator.price","EPUGuild",2447)')
check('Auctionator static arguments match existing adapter',A.ev('__ok and __value==500'))
A.ex('__ok,__value=__ns.CallOptionalAddon("auctionator.price","EPUGuild",999)')
check('missing cached price is not failure',A.ev('__ok and __value==nil and __ns.OptionalAddonAvailable("auctionator.price")'))
A.ex('__ok,__reason=__ns.CallOptionalAddon("auctionator.age","EPUGuild",2447)')
check('throwing API is isolated',A.ev('not __ok and __reason=="api-error" and __ns.OptionalAddonCapability("auctionator.age").status=="disabled"'))
check('failure does not disable sibling capability or other addon',A.ev('__ns.OptionalAddonAvailable("auctionator.price") and __ns.OptionalAddonAvailable("ledger.price")'))
check('raw exception data is not returned or retained',A.ev('__reason=="api-error" and __ns.OptionalAddonCapability("auctionator.age").reason=="api-error"'))
A.ex('''
__throws=0; TSM_API={GetCustomPriceValue=function() __throws=__throws+1; error('private') end}
__ns.CallOptionalAddon('tsm.price','dbminbuyout','i:2447')
__ns.CallOptionalAddon('tsm.price','dbminbuyout','i:2447')
''')
check('same failed API is not retried on every draw',A.ev('__throws')==1)
A.ex('__ns.ResetOptionalAddonCapability("tsm.price"); __ns.CallOptionalAddon("tsm.price","dbminbuyout","i:2447")')
check('explicit retry reopens one failed API only',A.ev('__throws==2 and __ns.OptionalAddonCapability("auctionator.age").status=="disabled"'))
A.ex('TSM_API.GetCustomPriceValue=function(key,item) return key=="dbregionsalerate" and item=="i:2447" and 0.4 or nil end; __ok,__value=__ns.CallOptionalAddon("tsm.price","dbregionsalerate","i:2447")')
check('replaced API can recover without retrying old failure',A.ev('__ok and __value==0.4'))
A.ex('Auctionator.API.v1="old-format"')
check('changed nested shape is incompatible',A.ev('__ns.OptionalAddonCapability("auctionator.price").status')=='incompatible')
A.ex('AHledgerAPI={GetPrice=true}')
check('changed method type cannot be called',not A.ev('__ns.OptionalAddonAvailable("ledger.price")'))
A.ex('AHledgerAPI=setmetatable({}, {__index=function() error("private discovery failure") end})')
check('throwing API lookup is guarded',A.ev('__ns.OptionalAddonCapability("ledger.price").status')=='incompatible')
A.ex('TSM_API.GetCustomPriceValue=function() return 0/0 end; __ok,__reason=__ns.CallOptionalAddon("tsm.price","bad","i:2447")')
check('NaN result quarantines that capability',A.ev('not __ok and __reason=="invalid-result"'))
A.ex('TSM_API.GetCustomPriceValue=function() return math.huge end; __ok,__reason=__ns.CallOptionalAddon("tsm.price","bad","i:2447")')
check('infinite result rejected',A.ev('not __ok and __reason=="invalid-result"'))
A.ex('''
__secret={}; issecretvalue=function(value) return rawequal(value,__secret) end
AHledgerAPI={GetPrice=function() return __secret end}
__ok,__reason=__ns.CallOptionalAddon('ledger.price',2447)
''')
check('secret result is neither exposed nor compared',A.ev('not __ok and __reason=="invalid-result"'))
A.ex('''
GatherMate2={marker=true,GetNodesForZone=function(self,map,kind,whole)
 assert(self.marker and map==12 and kind=='Herb' and whole)
 return next,{[123]=456},nil
end,DecodeLoc=function(self,coord) assert(self.marker and coord==123); return .25,.75 end,
GetNameForNode=function(self,kind,node) assert(self.marker); return 'Peacebloom' end}
__ok,__iterator,__state,__initial=__ns.CallOptionalAddon('gathermate.nodes',12,'Herb',true)
''')
check('method adapter passes self and preserves iterator tuple',A.ev('__ok and type(__iterator)=="function" and __state[123]==456 and __initial==nil'))
A.ex('__ok,__x,__y=__ns.CallOptionalAddon("gathermate.decode",123)')
check('coordinate decoder preserves both values',A.ev('__ok and __x==0.25 and __y==0.75'))
A.ex('GatherMate2.DecodeLoc=function() return 3,-1 end; __ok,__reason=__ns.CallOptionalAddon("gathermate.decode",123)')
check('invalid node coordinates fail independently',A.ev('not __ok and __reason=="invalid-result" and __ns.OptionalAddonAvailable("gathermate.nodes")'))
A.ex('GatherMate2.GetNodesForZone=function() return nil end; __ok,__reason=__ns.CallOptionalAddon("gathermate.nodes",12,"Herb",true)')
check('missing iterator is invalid rather than successful empty data',A.ev('not __ok and __reason=="invalid-result"'))
A.ex('''
Baganator={API={RequestItemButtonsRefresh=function(reason) __refresh=reason end,
RegisterCornerWidget=function(label,id,check,create,options) __widget={label,id,options.corner} end}}
__before=__refresh; __ns.OptionalAddonCapabilities()
''')
check('presence inspection does not register widgets or refresh bags',A.ev('__refresh==__before and __widget==nil'))
A.ex('__ok=__ns.CallOptionalAddon("baganator.refresh",{"widgets"}); __wok=__ns.CallOptionalAddon("baganator.widget","EPU", "epu",function() end,function() end,{corner="top_left"})')
check('explicit write operations preserve existing static call convention',A.ev('__ok and __wok and __refresh[1]=="widgets" and __widget[3]=="top_left"'))
check('registry contract is versioned without guessing addon versions',A.ev('__ns.OptionalAddonCapability("baganator.refresh").contractVersion==1 and __ns.OptionalAddonCapability("baganator.refresh").version==nil'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
