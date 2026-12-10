"""Connected workflow behaviour: relevance, provenance, no implicit actions and recovery."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(30)
check('launcher covers budget and travel tasks',A.ev('#__ns.WorkflowCommands("budget")')>0 and A.ev('#__ns.WorkflowCommands("flight")')>0)
check('launcher finds mail tools by task',A.ev('#__ns.WorkflowCommands("mail")')>=1)
A.ex("SlashCmdList.EPUGUILD('tools')")
check('launcher opens a searchable window',A.ev('EPUGuildToolLauncher:IsShown()'))
A.ex("EPUGuildToolLauncher.search:SetText('talents'); EPUGuildToolLauncher:Refresh()")
check('search narrows to guides',A.ev('#__ns.WorkflowCommands("talents")')==1)
A.ex('EPUGuildToolLauncher.search.onEnter()')
check('Enter opens the selected real guide task',A.ev('__ns.UI.view')=='membertools')
A.ex("""GetNumGroupMembers=function() return 2 end; IsInRaid=function() return false end
__ns.UnitFullName=function(u) if u=='party1' then return 'Tyler Baker' end end
UnitIsConnected=function() return true end
__ns.roster['Tyler Baker'].online=false
""")
check('live group connection wins over offline roster',A.ev('(__ns.PlayerOnline("Tyler Baker"))') is True)
A.ex("UnitGroupRolesAssigned=function(u) return u=='player' and 'TANK' or 'HEALER' end; __roles,__missing=__ns.MissingPartyRoles()")
check('missing role filter uses party composition',A.ev('__roles.dps') is True and not A.ev('__roles.tank') and A.ev('__missing.dps')==3)
check('listing age unknown before any search',A.ev('__ns.LFGSearchAge()') is None)
A.ex("__fire('LFG_LIST_SEARCH_RESULTS_RECEIVED'); __advance(4)")
check('search age starts on received results',A.ev('__ns.LFGSearchAge()')>=4)
A.ex("__sentBefore=#__log; __ns.LogChat('whisper','Tyler Baker','Still want to join?',true,'fail'); ChatFrame_OpenChat=function(text) __prepared=text end")
check('failed line available for recovery',A.ev('__ns.LatestFailedWhisper("Tyler Baker").msg')=='Still want to join?')
A.ex('__ns.ShowFailedWhisper("Tyler Baker")')
check('recovery opens actual details',A.ev('__ns.UI.details.kind')=='failedwhisper')
A.ex('__ns.RetryFailedWhisper("Tyler Baker")')
check('retry prepares chat without sending',A.ev('__prepared')=='/w Tyler Baker Still want to join?' and A.ev('#__log')==A.ev('__sentBefore'))
A.ex("__ns.LogChat('whisper','Tyler Baker','Delivered later',true)")
check('successful later message hides stale retry',A.ev('__ns.LatestFailedWhisper("Tyler Baker")') is None)
check('market with missing timestamp does not claim freshness',A.ev('(__ns.MarketConfidence({volume=10,rate=.5}))')=='Unknown')
check('snapshot never gets strong confidence',A.ev('(__ns.MarketConfidence({snapshot=true,updated=__now,volume=10,rate=.5}))')=='Low')
check('stale data loses confidence',A.ev('(__ns.MarketConfidence({updated=__now-90000,volume=10,rate=.5}))')=='Low')
check('recent listing without demand is limited',A.ev('(__ns.MarketConfidence({updated=__now}))')=='Limited')
A.ex("__ns.CommunityState().quietStart='22:00'; __ns.CommunityState().muted.test=true; __ns.ApplyNotificationPreset('organiser')")
check('organiser preset makes event alerts instant',A.ev('__ns.CommunityState().categories.events')=='instant')
check('preset keeps quiet hours and mutes',A.ev('__ns.CommunityState().quietStart')=='22:00' and A.ev('__ns.CommunityState().muted.test') is True)
A.ex("SlashCmdList.EPUGUILD('noticepresets')")
check('notification presets reachable through actual UI',A.ev('__ns.UI.details.kind')=='noticepresets')
A.ex("""ITEM_CLASSES_ALLOWED='Classes: %s'; ITEM_UNIQUE_EQUIPPABLE='Unique-Equipped'
LOCALIZED_CLASS_NAMES_MALE={WARRIOR='Warrior',MAGE='Mage'}
C_TooltipInfo={GetItemByID=function(id) return {lines={{leftText='Classes: Mage'}}} end}
""")
check('class-only gear for another class rejected',A.ev('(__ns.BankGearRestrictions(30010,"WARRIOR"))') is False)
A.ex("C_TooltipInfo.GetItemByID=function() return {lines={{leftText='Unique-Equipped'}}} end; GetInventoryItemID=function(_,slot) if slot==11 then return 30010 end end")
check('already worn unique item excluded',A.ev('(__ns.BankGearRestrictions(30010,"WARRIOR"))') is False)
A.ex("""C_TooltipInfo=nil; __ns.cdb.bankGear={profile='healer'}
GetItemStats=function(id) return __ns.ItemID(id)==30010 and {ITEM_MOD_INTELLECT_SHORT=10} or {ITEM_MOD_INTELLECT_SHORT=2} end
GetInventoryItemLink=function() return 30011 end
__score,__baseline=__ns.BankGearRoleComparison(30010,'INVTYPE_CHEST','WARRIOR')
""")
check('optional role score compares current equipment',A.ev('__score')==10 and A.ev('__baseline')==2)
check('weapons retain item-level fallback rather than guessing DPS',A.ev('__ns.BankGearRoleComparison(30010,"INVTYPE_WEAPON","WARRIOR")') is None)
A.ex("__ns.G().bank['Epu Bank']={items={[2589]=20},bankTime=__now-3600,v=__now}; __evidence=table.concat(__ns.BankStockEvidence(2589),' / ')")
check('bank-alt stock discloses recorded provenance', 'recorded stock' in A.ev('__evidence') and 'Epu Bank' in A.ev('__evidence'))
A.ex("__event=__ns.SaveGuildEvent({title='The Deadmines',dungeon='The Deadmines',kind='dungeon',zone='Westfall',note='',starts=__now+3600,minutes=60,slots=5})")
check('event fixture created',A.ev('__event') is not None)
A.ex("__ns.G().eventResponses[__event..'\\030Tyler Baker']={event=__event,who='Tyler Baker',state='going',role='h',via='discord'}; __ns.CalendarSignupSnapshot=function() return {at=GetTime(),rows={['Tyler Baker']={who='Tyler Baker',state='declined',role='g',note=''}}} end; __review=__ns.SignupReconciliation(__event)")
check('reconciliation retains imported source and exposes conflict',A.ev("(function() for _,r in ipairs(__review) do if r.who=='Tyler Baker' then return r.source=='Discord imported' and r.conflict end end end)()"))
A.ex("__ns.UI:OpenDetails('signupreview',__event)")
check('signup source review renders',A.ev('__ns.UI.details.kind')=='signupreview')
A.ex("__prep=__ns.RunPreparation(__event); __ns.UI:OpenDetails('runprep',__event)")
check('preparation matches the event dungeon',A.ev('__prep[1].title')=='The Deadmines')
check('preparation reports missing lockout evidence', 'lockout' in A.ev('table.concat((function() local t={} for _,r in ipairs(__prep) do t[#t+1]=r.text end return t end)()," / ")').lower())
A.ex("__ns.UI:OpenDetails('fulfilhelp','all')")
check('fulfilment explanation renders',A.ev('__ns.UI.details.kind')=='fulfilhelp')
A.ex("SlashCmdList.EPUGUILD('bank')")
check('bank launcher destination opens the bank page',A.ev('__ns.UI.view')=='bank')
A.ex("SlashCmdList.EPUGUILD('requests')")
check('requests launcher destination opens its page',A.ev('__ns.UI.view')=='requests')
A.ex("SlashCmdList.EPUGUILD('syncoverview')")
check('sync overview shortcut opens the status page',A.ev('__ns.UI.view')=='sync')
A.ex("""__ns.G().requests['blocked']={item=2589,qty=50,status='approved',who='Tyler Baker',t=__now}
__ns.BankHoldings=function() return {{holder='Epu Bank',n=20}},20 end
__ns.RequestRestock=function() return 30 end
__blockers=table.concat(__ns.RequestBlockers('blocked'),' / ')
""")
check('delivery explanation identifies bank alt and reserved shortage','Epu Bank' in A.ev('__blockers') and 'restock: 30' in A.ev('__blockers'))
A.ex("__ns.RequestRestock=function() return nil,'Craft output evidence is unknown; review materials.' end; __unknownBlockers=table.concat(__ns.RequestBlockers('blocked'),' / ')")
check('unknown craft demand is explained without numeric comparison or false zero','Craft output evidence is unknown' in A.ev('__unknownBlockers') and 'restock: 0' not in A.ev('__unknownBlockers'))

A.ex("""__ns.GuildBankIsOpen=function() return true end
__ns.GuildBankTabPlan=function() return {home={Cloth=2}} end
__ns.GuildBankLiveStacks=function() return {},{[2]={name='Cloth',loaded=true,canDeposit=true,empty={4}}},0 end
__previewTab,__previewSlot,__previewText=__ns.GuildVaultDepositPreview(2589)
""")
check('deposit preview chooses the actual category destination',A.ev('__previewTab')==2 and A.ev('__previewSlot')==4 and 'Cloth' in A.ev('__previewText'))
A.ex("__ns.GuildBankLiveStacks=function() return {},{[2]={name='Cloth',loaded=true,canDeposit=false,empty={4}}},0 end")
check('deposit preview does not suggest a forbidden tab',A.ev('(__ns.GuildVaultDepositPreview(2589))') is None)
check('no runtime errors from connected screens',(A.ev('__errors') or 0)==0)
print('Workflow polish checks:',check.failed,'failed')
sys.exit(bool(check.failed))
