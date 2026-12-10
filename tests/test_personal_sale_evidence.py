"""Journalator 173 verified public API shapes; synthetic records only."""
from simcore import *
A = Client('Chris Baker')
A.ex("""
__calls=0
local originalInfo=GetItemInfo
GetItemInfo=function(id) if id==2447 then return 'Fixture herb' end; return originalInfo(id) end
__ns.PersonalSaleEvidenceCapability()
SlashCmdList.EPUGUILD('sales 2447')
""")
check('slash opens dedicated window with selected item without reading', A.ev("EPUGuildPersonalSaleEvidence:IsShown() and EPUGuildPersonalSaleEvidence.item:GetText()=='2447' and __calls==0 and EPUGuildPersonalSaleEvidence.snapshot==nil"))
A.ex('EPUGuildPersonalSaleEvidence.read:Click()')
check('absent addon has useful fallback', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='missing' and EPUGuildPersonalSaleEvidence.result:GetText():find('still work normally',1,true)~=nil"))
A.ex("""
__loaded=false
C_AddOns.IsAddOnLoaded=function(name) assert(name=='Journalator_Statistics'); return __loaded end
C_AddOns.GetAddOnMetadata=function(name,key) return '173' end
Journalator={API={v1={
 GetRealmSuccessCountByItemName=function(caller,name) assert(caller=='EPUGuild' and name=='Fixture herb'); __calls=__calls+1; return 12 end,
 GetRealmFailureCountByItemName=function(caller,name) __calls=__calls+1; return 8 end,
 GetRealmLastSoldByItemName=function(caller,name) __calls=__calls+1; return 100 end,
}}}
EPUGuildPersonalSaleEvidence.read:Click()
""")
check('core placeholder API is not mistaken for loaded statistics', A.ev("__calls==0 and EPUGuildPersonalSaleEvidence.snapshot.status=='statistics-not-loaded'"))
A.ex('__loaded=true; __ns.PersonalSaleEvidenceCapability()')
check('capability inspection never invokes public data methods', A.ev('__calls==0'))
A.ex('EPUGuildPersonalSaleEvidence.read:Click(); __r=EPUGuildPersonalSaleEvidence.snapshot')
check('verified static API gets caller and localized name', A.ev('__calls==3 and __r.soldUnits==12 and __r.expiredOrCancelledUnits==8'))
check('personal fraction is based on recorded units not listings', A.ev('__r.sampleUnits==20 and __r.resolvedSaleFraction==.6 and __r.listingSaleRate==nil'))
check('missing window posting and expiration split remain unknown', A.ev("__r.window=='unknown' and __r.windowStart==nil and __r.windowEnd==nil and __r.unresolvedPostings==nil and __r.partialPostings==nil and __r.expiredUnits==nil and __r.cancelledUnits==nil and __r.lastSoldAt==nil"))
check('actual rendered text exposes correlation identity and window limits', A.ev("(function() local t=EPUGuildPersonalSaleEvidence.result:GetText(); return t:find('Window: unknown',1,true) and t:find('variants may be combined',1,true) and t:find('Unresolved postings, partial postings',1,true) and t:find('not market-wide sell-through',1,true) end)()"))
A.ex("""
AHledgerAPI={GetPrice=function() return {median=200,minBuyout=150,soldPerDay=900,updated='fixture-date',snapshot=true} end}
EPUGuildPersonalSaleEvidence.read:Click()
""")
check('market quote and volume stay distinct from personal outcomes', A.ev("(function() local t=EPUGuildPersonalSaleEvidence.result:GetText(); return t:find('Market units/day: 900',1,true) and t:find('market sell-through: unavailable',1,true) and t:find('source date supplied',1,true) and t:find('Personal recorded-outcome sold fraction: 60.0%',1,true) end)()"))
A.ex("Journalator.API.v1.GetRealmSuccessCountByItemName=function() return 0 end; Journalator.API.v1.GetRealmFailureCountByItemName=function() return 0 end; Journalator.API.v1.GetRealmLastSoldByItemName=function() return nil end; EPUGuildPersonalSaleEvidence.read:Click()")
check('zero outcome sample has no invented 0 or 100 percent rate', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='no-recorded-outcomes' and EPUGuildPersonalSaleEvidence.snapshot.resolvedSaleFraction==nil and EPUGuildPersonalSaleEvidence.snapshot.lastSoldUnitCopper==nil"))
A.ex("Journalator.API.v1.GetRealmFailureCountByItemName=function() return 5 end; EPUGuildPersonalSaleEvidence.read:Click()")
check('zero sold with actual failed units is explicit zero fraction and small sample', A.ev("EPUGuildPersonalSaleEvidence.snapshot.resolvedSaleFraction==0 and EPUGuildPersonalSaleEvidence.snapshot.sample=='Small recorded outcome sample'"))
A.ex("Journalator.API.v1.GetRealmFailureCountByItemName=function() return math.huge end; EPUGuildPersonalSaleEvidence.read:Click()")
check('infinity rejects whole personal snapshot instead of retaining previous counts', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='invalid-result' and EPUGuildPersonalSaleEvidence.snapshot.soldUnits==nil"))
A.ex("Journalator.API.v1.GetRealmFailureCountByItemName=function() return .5 end; EPUGuildPersonalSaleEvidence.read:Click()")
check('fractional units rejected', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='invalid-result'"))
A.ex("Journalator.API.v1.GetRealmFailureCountByItemName=function() error('PRIVATE LOG CONTENT') end; EPUGuildPersonalSaleEvidence.read:Click()")
check('API exception is fixed-message only and clears previous ratio', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='read-failed' and not EPUGuildPersonalSaleEvidence.result:GetText():find('PRIVATE',1,true) and EPUGuildPersonalSaleEvidence.snapshot.resolvedSaleFraction==nil"))
A.ex("C_AddOns.GetAddOnMetadata=function() return '174' end; __before=__calls; EPUGuildPersonalSaleEvidence.read:Click()")
check('unverified version is not silently trusted', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='version-unverified' and __calls==__before"))
A.ex("C_AddOns.GetAddOnMetadata=function() return '173' end; Journalator.API=setmetatable({}, {__index=function() error('PRIVATE LOOKUP') end}); EPUGuildPersonalSaleEvidence.read:Click()")
check('malformed lookup is contained', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='incompatible' and not EPUGuildPersonalSaleEvidence.result:GetText():find('PRIVATE',1,true)"))
A.ex("EPUGuildPersonalSaleEvidence.item:SetText('2770')")
check('changing item clears stale snapshot', A.ev('EPUGuildPersonalSaleEvidence.snapshot==nil'))
A.ex("EPUGuildPersonalSaleEvidence.item:SetText('-1'); EPUGuildPersonalSaleEvidence.read:Click()")
check('invalid item input rejects before provider reads', A.ev("EPUGuildPersonalSaleEvidence.snapshot.status=='invalid-item'"))
A.ex("EPUGuildPersonalSaleEvidence:Hide(); EPUGuildPersonalSaleEvidence:GetScript('OnHide')(EPUGuildPersonalSaleEvidence)")
check('closing window clears in-memory result', A.ev('EPUGuildPersonalSaleEvidence.snapshot==nil'))
A.ex("SlashCmdList.EPUGUILD('market')")
check('unrelated slash commands remain chained', A.ev("__ns.UI.view=='market'"))
A.ex("__r=__ns.ReadPersonalSaleEvidence(9999999)")
check('uncached item does not query a placeholder name', A.ev("__r.status=='item-name-unavailable'"))
A.ex("Journalator={API={v1={GetRealmSuccessCountByItemName=function() return 2 end,GetRealmFailureCountByItemName=function() return 3 end,GetRealmLastSoldByItemName=function() return 123 end}}}; local before=issecretvalue; issecretvalue=function(v) return v==123 end; __r=__ns.ReadPersonalSaleEvidence(2447); issecretvalue=before")
check('secret sale amount rejects snapshot', A.ev("__r.status=='invalid-result' and __r.resolvedSaleFraction==nil"))
check('no runtime errors', (A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
