"""Interactive trend totals, period switching and permanent daily gold summaries."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(20)
A.ex('''
__ns.db.goldTracker={entries={},hourly={},daily={},budgets={}}
local now=time()
__ns.db.goldTracker.entries={
 {t=now-10,who='Chris Baker',realm='Forever',cat='loot',delta=12345},
 {t=now-9,who='Chris Baker',realm='Forever',cat='repair',delta=-678},
 {t=now-8,who='Chris Baker',realm='Forever',cat='alts',delta=-90000},
 {t=now-7,who='Pip Baker',realm='Forever',cat='loot',delta=10000}}
function __tiptext()
 return (GameTooltip._title or '')..' / '..table.concat(GameTooltip._lines,' / ')
end
GameTooltip.SetOwner=function(self,owner) self._owner=owner end
GameTooltip.IsOwned=function(self,owner) return self._owner==owner end
GameTooltip.SetText=function(self,text) self._title=text; self._lines={} end
__ns.OpenGoldTracker()
function __trend()
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do
  if w.epuPoolKind=='frame:trend' then return w end
 end
end
function __hits()
 local t={}; for _,w in ipairs(__trend().epuPool.used) do
  if w.goldTrend then t[#t+1]=w end
 end; return t
end
function __click(label)
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do
  if w.GetText and w:GetText()==label and w:GetScript('OnClick') then w:Click(); return true end
 end
end
''')
check('weekly graph has seven interactive full-height columns',A.ev('#__hits()')==7 and A.ev('__hits()[1]:GetHeight()')==96)
A.ex('__last=__hits()[7]; __last:GetScript("OnEnter")(__last)')
text=A.ev('__tiptext()')
check('hover shows exact gold silver copper income','Gold in: 2g 23s 45c' in text)
check('hover shows spending and signed net','Gold out: 0g 6s 78c' in text and 'Net: +2g 16s 67c' in text)
check('transfers excluded from net and shown separately','Transfers excluded: 0g 0s 0c in / 9g 0s 0c out' in text)
check('hover labels character scope and local time','All alts' in text and 'local time' in text)
A.ex('__last:GetScript("OnMouseDown")(__last)')
check('click also shows the column amounts','Gold in:' in A.ev('__tiptext()'))
A.ex('__click("24 hours")')
check('daily view shows 24 hourly columns',A.ev('#__hits()')==24)
check('each hourly bucket ends where the next begins',A.ev('__hits()[1].goldTrend.ends==__hits()[2].goldTrend.starts'))
A.ex('__click("30 days")')
check('monthly view shows thirty daily columns',A.ev('#__hits()')==30)
A.ex('__click("All Alts"); __hits()[30]:GetScript("OnEnter")(__hits()[30])')
check('This Char scope excludes alt income','Gold in: 1g 23s 45c' in A.ev('__tiptext()') and 'This character' in A.ev('__tiptext()'))
A.ex('__zero=__hits()[1]; __zero:GetScript("OnEnter")(__zero)')
check('zero days still have selectable amounts','Gold in: 0g 0s 0c' in A.ev('__tiptext()') and 'No recorded' in A.ev('__tiptext()'))
A.ex('__ns.OpenGoldTracker(); __made=EPUGuildGoldTracker.pool:Made(); for i=1,30 do EPUGuildGoldTracker:Refresh() end')
check('redrawing reuses tooltip targets without growing frames',A.ev('EPUGuildGoldTracker.pool:Made()==__made'))
# Fold a three-year-old bucket into daily storage without losing per-character,
# realm, spending category or transfer amounts. Repeated logins must not double it.
A.ex('''
local d=date('*t',time()-3*365*86400); d.hour,d.min,d.sec,d.isdst=0,0,0,nil
__oldDay=time(d)
__ns.db.goldTracker.hourly[__oldDay+3600]={
 Forever={['Chris Baker']={loot={12345,0},repair={0,678},alts={0,90000}},['Pip Baker']={loot={10000,0}}},
 Elsewhere={['Chris Baker']={loot={99999,0}}}}
__fire('PLAYER_LOGIN')
__archived=__ns.GetGoldSummary(__oldDay,false,__oldDay+86400)
''')
check('old hourly detail moves to a daily archive',A.ev('__ns.db.goldTracker.hourly[__oldDay+3600]') is None and A.ev('__ns.db.goldTracker.daily[__oldDay]') is not None)
check('archived income spending and transfers remain exact',A.ev('__archived.income==22345 and __archived.expense==678 and __archived.transferOut==90000 and __archived.fromDaily'))
check('archived character scope remains exact',A.ev('__ns.GetGoldSummary(__oldDay,true,__oldDay+86400).income')==12345)
A.ex('__fire("PLAYER_LOGIN"); __fire("PLAYER_LOGIN")')
check('repeated archive migrations do not count twice',A.ev('__ns.GetGoldSummary(__oldDay,false,__oldDay+86400).income')==22345)
check('daily summaries explicitly have no expiry',A.ev('__ns.GoldTrackerLimits.dailyExpiry') is False)
check('partial archived-day queries disclose daily precision',A.ev('__ns.GetGoldSummary(__oldDay+100,false,__oldDay+200).dailyPartial') is True)
A.ex('__ns.OpenGoldTracker(); __click("Clear History"); __click("Confirm clear")')
check('clear history removes permanent summaries as well',A.ev('next(__ns.db.goldTracker.daily)==nil and next(__ns.db.goldTracker.hourly)==nil and #__ns.db.goldTracker.entries==0'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
