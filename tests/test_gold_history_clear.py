"""Destructive gold-history clearing needs explicit, current, scoped consent."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(20)
A.ex('''
__money=100000; __fire('PLAYER_LOGIN')
__ns.db.goldTracker={entries={{t=time()-10,who='Chris Baker',realm='Forever',cat='loot',delta=12345},
 {t=time()-9,who='Pip Baker',realm='Elsewhere',cat='vendor',delta=-678}},
 hourly={[time()-7200]={Forever={['Chris Baker']={loot={500,0}}}}},
 daily={[1]={ends=86401,totals={Elsewhere={['Pip Baker']={loot={900,0}}}}}},
 budgets={enabled=true,dailyGold=123,weeklyGold=456,warnChat=false},trendPeriod='month'}
__ns.OpenGoldTracker()
function __goldButton(label)
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do
  if w.GetText and w:GetText()==label and w:GetScript('OnClick') then return w end
 end
end
function __goldClick(label) local b=__goldButton(label); if b then b:Click(); return true end end
function __goldText()
 local t={};for _,w in ipairs(EPUGuildGoldTracker.pool.used) do
  if w.GetText then t[#t+1]=w:GetText() end
 end;return table.concat(t,' / ')
end
__beforeEntries=__ns.db.goldTracker.entries; __beforeHours=__ns.db.goldTracker.hourly; __beforeDays=__ns.db.goldTracker.daily
__goldClick('Clear History')
''')
check('requesting clear leaves all three history tiers intact',A.ev('__beforeEntries==__ns.db.goldTracker.entries and __beforeHours==__ns.db.goldTracker.hourly and __beforeDays==__ns.db.goldTracker.daily'))
text=A.ev('__goldText()')
check('preview names permanent scope and actual tier counts','Transactions: 2. Hourly totals: 1. Permanent daily summaries: 1.' in text and 'ALL characters and ALL realms' in text)
check('preview explicitly preserves budgets/preferences and warns no undo','Budgets and preferences are kept' in text and 'Cannot be undone' in text)
A.ex('__goldClick("Cancel"); __goldClick("Session"); __goldClick("All Alts"); __goldClick("Clear History")')
check('filtered views still warn about global deletion scope','ALL characters and ALL realms' in A.ev('__goldText()') and 'Transactions: 2.' in A.ev('__goldText()'))
A.ex('__cancelled=__goldButton("Confirm clear"):GetScript("OnClick"); __goldClick("Cancel"); __cancelled()')
check('cancel and saved stale confirmation do not delete anything',A.ev('#__ns.db.goldTracker.entries')==2 and A.ev('next(__ns.db.goldTracker.daily)') is not None)
check('cancel removes confirmation controls',A.ev('__goldButton("Confirm clear")') is None)
A.ex('__goldClick("Clear History"); __old=__goldButton("Confirm clear"):GetScript("OnClick"); __money=__money+25; __fire("PLAYER_MONEY"); __old()')
check('new gold transaction revokes pending confirmation',A.ev('#__ns.db.goldTracker.entries')==3 and A.ev('EPUGuildGoldTracker.goldClearPending') is None)
check('new history explains that another review is needed','History changed. Review Clear History again' in A.ev('__goldText()'))
A.ex('''__goldClick('Clear History'); __hidden=__goldButton('Confirm clear'):GetScript('OnClick')
-- The mock Hide does not dispatch OnHide, so call the registered game handler.
EPUGuildGoldTracker:GetScript('OnHide')(EPUGuildGoldTracker); EPUGuildGoldTracker:Hide()
__hidden(); __ns.OpenGoldTracker(); __hidden()
''')
check('closing and reopening revokes old confirmation',A.ev('#__ns.db.goldTracker.entries')==3 and A.ev('EPUGuildGoldTracker.goldClearPending') is None)
A.ex('__goldClick("Clear History"); __replaced=__goldButton("Confirm clear"):GetScript("OnClick"); __ns.db.goldTracker.entries={{t=time(),who="Chris Baker",delta=99,cat="loot"}}; __replaced()')
check('replacing history invalidates a captured confirmation',A.ev('#__ns.db.goldTracker.entries')==1 and A.ev('__ns.db.goldTracker.entries[1].delta')==99)
A.ex('__goldClick("Clear History"); __confirm=__goldButton("Confirm clear"):GetScript("OnClick"); __goldClick("Confirm clear")')
check('explicit current confirmation clears all three tiers',A.ev('#__ns.db.goldTracker.entries==0 and next(__ns.db.goldTracker.hourly)==nil and next(__ns.db.goldTracker.daily)==nil'))
check('budgets and preferences remain unchanged',A.ev('__ns.db.goldTracker.budgets.dailyGold==123 and __ns.db.goldTracker.budgets.weeklyGold==456 and __ns.db.goldTracker.budgets.enabled and not __ns.db.goldTracker.budgets.warnChat and __ns.db.goldTracker.trendPeriod=="month"'))
A.ex('__money=__money+50; __fire("PLAYER_MONEY"); __confirm()')
check('used confirmation cannot delete subsequently recorded history',A.ev('#__ns.db.goldTracker.entries')==1)
A.ex('__goldClick("Clear History"); __goldClick("Cancel"); __made=EPUGuildGoldTracker.pool:Made(); for i=1,25 do __goldClick("Clear History"); EPUGuildGoldTracker:Refresh(); __goldClick("Cancel") end')
check('repeated previews reuse pooled widgets',A.ev('EPUGuildGoldTracker.pool:Made()==__made'))
check('confirmation is not persisted in SavedVariables',A.ev('__ns.db.goldTracker.goldClearPending') is None)
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
