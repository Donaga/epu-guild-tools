"""Read-only public Syndicator evidence is scoped, attributed and never spendable stock."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(5)
A.ex('__read=__ns.PersonalInventoryReview(2589,20)')
check('missing optional addon returns normal EPU fallback',A.ev('__read.status=="unavailable" and __read.purchaseAdjustment==0 and __read.carriedAdjustment==0'))
check('registration never invokes missing optional APIs',A.ev('not __ns.OptionalAddonCapability("inventory.syndicator.item").tested'))
A.ex("""
__calls=0;__moves=0
__current='Chris Baker-TestRealm'
__details={
 ['Chris Baker-TestRealm']={details={character='Chris Baker',realmNormalized='TestRealm',show={inventory=true}}},
 ['Pip Baker-TestRealm']={details={character='Pip Baker',realmNormalized='TestRealm',show={inventory=true}}},
 ['Hidden Baker-TestRealm']={details={character='Hidden Baker',realmNormalized='TestRealm',show={inventory=false}}}}
__ns.db.accountChars[__ns.GuildKey()]['Pip Baker']=123
__ns.db.accountChars[__ns.GuildKey()]['Hidden Baker']=124
__rosterExtra=__ns.roster['Pip Baker'];__ns.roster['Pip Baker']={};__ns.roster['Hidden Baker']={}
function __row(name,realm,bags,bank) return {character=name,realmNormalized=realm,bags=bags,bank=bank,mail=3,auctions=4,equipped=5,void=6} end
__rows={__row('Chris Baker','TestRealm',10,20),__row('Pip Baker','TestRealm',30,40),__row('Pip Baker','TestRealm',30,40),__row('Pip Baker','OtherRealm',800,900),__row('Other Person','TestRealm',800,900),__row('Hidden Baker','TestRealm',500,500)}
__summary={characters=__rows,guilds={{guild='PRIVATE',bank=99999}},warband={9999}}
Syndicator={API={IsReady=function() return true end,GetCurrentCharacter=function() return __current end,
 GetCharacter=function(id) return __details[id] end,
 GetInventoryInfoByItemID=function(item,realm,faction) __calls=__calls+1;assert(item==2589 and realm==true and faction==true);return __summary end,
 DeleteCharacter=function() __moves=__moves+1 end,ToggleCharacterHidden=function() __moves=__moves+1 end}}
__read=__ns.PersonalInventoryReview(2589,20)
""")
check('public signature requests realm and faction filters',A.ev('__calls==1 and __read.status=="review"'))
check('personal same-context character scope excludes others hidden and cross-realm',A.ev('#__read.rows==2 and __read.excluded==3'))
check('duplicate same-character source rows are never added together',A.ev('__read.duplicates==1 and __read.rows[2].counts.bags==30 and __read.rows[2].counts.bank==40'))
check('current bags and equipped counts cannot overlap ordinary carried stock',A.ev('__read.rows[1].current and __read.rows[1].counts.bags==nil and __read.rows[1].counts.equipped==nil and __read.rows[1].excludedCurrentBags==10'))
check('own-alt locations remain separate without a transferable total',A.ev('__read.rows[2].counts.mail==3 and __read.rows[2].counts.auctions==4 and __read.rows[2].counts.void==6 and __read.rows[2].available==nil'))
check('no fake age is borrowed from read time',A.ev('__read.readAt>0 and __read.sourceAge==nil and __read.rows[2].sourceAge==nil'))
A.ex('__lines=table.concat(__ns.PersonalInventoryReviewLines(__read)," / ")')
check('presentation labels unknown age and aggregate variants','age: unknown' in A.ev('__lines') and 'Variants are combined' in A.ev('__lines'))
check('mail and auction evidence never claims a completed transfer','not a completed transfer or sale' in A.ev('__lines'))
check('guild and warband private evidence never reaches output','PRIVATE' not in A.ev('__lines') and '99999' not in A.ev('__lines'))
check('purchase and request quantities remain unchanged',A.ev('__read.needed==20 and __read.purchaseAdjustment==0 and __read.bankAdjustment==0'))
A.ex('__rows[3].bags=31;__read=__ns.PersonalInventoryReview(2589)')
check('conflicting duplicates become unknown instead of cheap stock',A.ev('__read.conflicts==1 and __read.rows[2].unknown and __read.rows[2].counts.bags==nil'))
A.ex('__rows[3]=nil;__rows={__rows[1],__row("Pip Baker","TestRealm",nil,40)};__summary.characters=__rows;__read=__ns.PersonalInventoryReview(2589)')
check('missing quantity stays unknown rather than zero',A.ev('__read.rows[2].unknown and __read.rows[2].counts.bags==nil and __read.rows[2].counts.bank==40'))
A.ex('__secret={};issecretvalue=function(v) return rawequal(v,__secret) end;__rows[2].bank=__secret;__read=__ns.PersonalInventoryReview(2589)')
check('secret quantity is never compared or exported',A.ev('__read.status=="review" and __read.rows[2].counts.bank==nil'))
A.ex('issecretvalue=nil;__oldCurrent=__current;__current="Someone Else-TestRealm";__read=__ns.PersonalInventoryReview(2589);__current=__oldCurrent')
check('unconfirmed current context cannot expose another profile',A.ev('__read.status=="context-unknown" and #__read.rows==0'))
A.ex('__details[__current].details.realmNormalized="Changed";__read=__ns.PersonalInventoryReview(2589);__details[__current].details.realmNormalized="TestRealm"')
check('identity and realm metadata must agree exactly',A.ev('__read.status=="context-unknown"'))
A.ex('__ready=Syndicator.API.IsReady;Syndicator.API.IsReady=function() return false end;__before=__calls;__read=__ns.PersonalInventoryReview(2589)')
check('unready source never pretends no items exist',A.ev('__read.status=="unavailable" and __calls==__before'))
A.ex('Syndicator.API.IsReady=__ready;__getter=Syndicator.API.GetInventoryInfoByItemID;Syndicator.API.GetInventoryInfoByItemID=function() __calls=__calls+1;error("PRIVATE TOKEN") end;__before=__calls;__read=__ns.PersonalInventoryReview(2589);__read2=__ns.PersonalInventoryReview(2589)')
check('throwing source quarantines only that capability',A.ev('__calls==__before+1 and __read.status=="source-failed" and __ns.OptionalAddonCapability("inventory.syndicator.item").status=="disabled" and __ns.OptionalAddonCapability("inventory.syndicator.character").status=="available"'))
check('raw exception never enters returned explanation','TOKEN' not in A.ev('table.concat(__ns.PersonalInventoryReviewLines(__read)," ")'))
A.ex('Syndicator.API.GetInventoryInfoByItemID=__getter;__read=__ns.PersonalInventoryReview(2589)')
check('changed callable recovers without resetting every draw',A.ev('__read.status=="review"'))
A.ex('__oldRows=__summary.characters;__summary.characters="unexpected";__read=__ns.PersonalInventoryReview(2589);__summary.characters=__oldRows')
check('changed nested shape produces fixed incompatible fallback',A.ev('__read.status=="incompatible" and #__read.rows==0'))
A.ex('__read=__ns.PersonalInventoryReview(0)')
check('invalid item ID never invokes item query',A.ev('__read.status=="invalid-item"'))
A.ex('__summary.characters={};__read=__ns.PersonalInventoryReview(2589)')
check('empty source remains attributed snapshot evidence not proof of absence','not proof nobody owns' in A.ev('table.concat(__ns.PersonalInventoryReviewLines(__read)," ")'))
A.ex('__summary.characters={[2]=__row("Pip Baker","TestRealm",3,4)};__read=__ns.PersonalInventoryReview(2589)')
check('sparse source arrays cannot silently hide coverage',A.ev('__read.status=="incompatible" and #__read.rows==0'))
A.ex('__summary.characters={__row("Pip Baker","TestRealm",-1,math.huge)};__read=__ns.PersonalInventoryReview(2589)')
check('invalid numeric source values remain unavailable',A.ev('__read.status=="review" and __read.rows[1].counts.bags==nil and __read.rows[1].counts.bank==nil'))
A.ex('__secret={};issecretvalue=function(v) return rawequal(v,__secret) end;__summary.characters[1].character=__secret;__read=__ns.PersonalInventoryReview(2589);issecretvalue=nil')
check('secret character identity is excluded before comparison or display',A.ev('__read.status=="review" and #__read.rows==0 and __read.excluded==1'))
# Actual independent controls;
A.ex("__summary.characters={}")
# no addon queries merely opening/redrawing empty window.
A.ex("""
__before=__calls;SlashCmdList.EPUINVENTORY('')
function __invButton(text) for _,w in ipairs(EPUGuildPersonalInventory.pool.used) do if w.GetText and w:GetText()==text and w:GetScript('OnClick') then return w end end end
function __invText() local t={};for _,w in ipairs(EPUGuildPersonalInventory.pool.used) do if w.GetText then t[#t+1]=w:GetText() end end;return table.concat(t,' / ') end
""")
check('own slash opens an inert review window',A.ev('EPUGuildPersonalInventory:IsShown() and __calls==__before'))
A.ex('EPUGuildPersonalInventory.itemInput:SetText("2589");__invButton("Review item"):Click()')
check('actual review control reads only after explicit action',A.ev('__calls==__before+1') and 'Syndicator item-ID snapshot' in A.ev('__invText()'))
A.ex('__made=EPUGuildPersonalInventory.pool:Made();__before=__calls;for i=1,10 do EPUGuildPersonalInventory:Refresh() end')
check('redraw reuses widgets and never re-queries the source',A.ev('EPUGuildPersonalInventory.pool:Made()==__made and __calls==__before'))
A.ex('__invButton("Clear view"):Click()')
check('clear removes local view without touching optional source',A.ev('__calls==__before') and 'Enter an item ID' in A.ev('__invText()'))
check('optional character records were never modified',A.ev('__details["Pip Baker-TestRealm"].details.show.inventory and __moves==0'))
check('no private snapshot store enters shared or character persistence',A.ev('__ns.G().personalInventory==nil and __ns.db.personalInventory==nil and __ns.cdb.personalInventory==nil'))
B=Client('Tyler Baker');clients[B.name]=B
B.ex("Syndicator={API={IsReady=function() return true end,GetCurrentCharacter=function() return 'Tyler Baker-TestRealm' end,GetCharacter=function() return {details={character='Tyler Baker',realmNormalized='TestRealm',show={inventory=true}}} end,GetInventoryInfoByItemID=function() return {characters={}} end}};__read=__ns.PersonalInventoryReview(2589)")
check('ordinary members can review personal evidence without officer permissions',B.ev('__read.status=="review" and __read.purchaseAdjustment==0'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
