"""Historical trend controls preserve contribution precision and never repeat archives."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex("""
local d=date('*t',time());d.day=d.day-95;d.hour,d.min,d.sec,d.isdst=0,0,0,nil
__old=time(d);local ending=date('*t',__old);ending.day=ending.day+1;ending.isdst=nil;__oldEnd=time(ending)
__ns.db.goldTracker={entries={
 {t=__old+7200,who='Chris Baker',realm='Forever',cat='loot',delta=300},
 {t=time()-9,who='Chris Baker',realm='Forever',cat='loot',delta=100}},
 hourly={[__old+3600]={Forever={['Chris Baker']={vendor={200,0}}}}},
 daily={[__old]={ends=__oldEnd,totals={Forever={['Chris Baker']={loot={1200,0},repair={0,70},alts={0,40}},['Pip Baker']={loot={500,0}}}}}},
 budgets={enabled=true,dailyGold=123,weeklyGold=456,warnChat=false}}
__entries=__ns.db.goldTracker.entries;__hourly=__ns.db.goldTracker.hourly;__daily=__ns.db.goldTracker.daily
__hourBins,__hourRange=__ns.GoldTrendBins('day',false,__old+12*3600)
__weekBins,__weekRange=__ns.GoldTrendBins('week',false,__old+12*3600)
__lastDay=__weekBins[#__weekBins]
""")
check('archived daily amounts never become fabricated hourly values',A.ev('(function() local n=0 for _,b in ipairs(__hourBins) do if b.precision.day then n=n+1;if b.available or b.inc~=nil or b.exp~=nil then return false end end end return n>1 end)()'))
check('daily graph includes additive retained hourly and daily contributions exactly once',A.ev('__lastDay.available and __lastDay.inc==2200 and __lastDay.exp==70 and __lastDay.transferOut==40'))
check('daily source labels distinguish all retained precisions',A.ev('__lastDay.precision.day and __lastDay.precision.hour and __lastDay.precision.transaction'))
check('graph reads leave stored tier tables and budgets unchanged',A.ev('__entries==__ns.db.goldTracker.entries and __hourly==__ns.db.goldTracker.hourly and __daily==__ns.db.goldTracker.daily and __ns.db.goldTracker.budgets.dailyGold==123'))
A.ex("""
__current,__currentRange=__ns.GoldTrendBins('week',false)
__previous,__previousRange=__ns.GoldTrendBins('week',false,nil,1)
__before,__beforeRange=__ns.GoldTrendBins('week',false,nil,2)
__oldest,__oldestRange=__ns.GoldTrendBins('week',false,nil,1000000000)
""")
check('adjacent historical windows meet without overlap or gaps',A.ev('__previousRange.ends==__currentRange.starts and __beforeRange.ends==__previousRange.starts'))
check('current window cannot navigate into a future period',A.ev('not __currentRange.canNewer and __currentRange.page==0 and __currentRange.canOlder'))
check('excessive previous navigation clamps to earliest scoped observations',A.ev('not __oldestRange.canOlder and __oldestRange.canNewer and __old>=__oldestRange.starts and __old<__oldestRange.ends'))
A.ex('__negative,__negativeRange=__ns.GoldTrendBins("week",false,nil,-5)')
check('negative page cannot create future history',A.ev('__negativeRange.page==0 and __negativeRange.starts==__currentRange.starts'))
A.ex('__char,__charRange=__ns.GoldTrendBins("week",true,__old+12*3600)')
check('historical scopes preserve exact character accounting',A.ev('__char[#__char].inc==1700 and __char[#__char].exp==70'))
# Daily summaries recorded under another timezone must not appear in two days.
A.ex("""
__ns.db.goldTracker.daily={[__old+1800]={ends=__oldEnd+1800,totals={Forever={['Chris Baker']={loot={1200,0}}}}}}
__shifted,__shiftedRange=__ns.GoldTrendBins('week',false,__oldEnd+12*3600)
__shiftedUnavailable=0
for _,b in ipairs(__shifted) do if b.precision.day then
 __shiftedUnavailable=__shiftedUnavailable+1;assert(not b.available and b.inc==nil)
end end
""")
check('timezone-shifted archive crossing daily boundaries remains unsplittable',A.ev('__shiftedUnavailable')==2)
# Simulate a half-hour local zone without changing process or machine timezone.
# Pin the viewed instant to noon: near 23:00 host time the preceding midnight
# fixture is legitimately outside the trailing 24-hour window.
A.ex("""
__nativeDate,__nativeTime=date,time
local d=date('*t',time());d.hour,d.min,d.sec,d.isdst=0,0,0,nil;__midnight=time(d)
__ns.db.goldTracker={entries={},daily={},hourly={[__midnight-3600]={Forever={['Chris Baker']={loot={900,0}}}}},budgets={}}
date=function(fmt,t) return __nativeDate(fmt,(t or __nativeTime())+1800) end
time=function(t) return t and __nativeTime(t)-1800 or __nativeTime() end
__halfHours,__halfHourRange=__ns.GoldTrendBins('day',false,__midnight+12*3600)
__halfDays,__halfDayRange=__ns.GoldTrendBins('week',false,__midnight+12*3600)
__halfSum=0;for _,b in ipairs(__halfHours) do if b.available then __halfSum=__halfSum+b.inc end end
__halfBad=0;for _,b in ipairs(__halfDays) do if b.precision.hour and not b.available then __halfBad=__halfBad+1 end end
date,time=__nativeDate,__nativeTime
""")
check('epoch-aligned hourly storage remains exact in half-hour local zones',A.ev('__halfSum')==900)
check('half-hour-zone hourly labels disclose non-top-of-hour boundaries',A.ev('__halfHours[1].label:find(":30",1,true)~=nil'))
check('hour summaries straddling local days never repeat as exact daily values',A.ev('__halfBad')==2)
# Drive the real pooled navigation buttons and unavailable-bucket tooltip.
A.ex("""
__ns.db.goldTracker={entries={{t=time()-5,who='Chris Baker',realm='Forever',cat='loot',delta=100}},hourly={},
 daily={[__old]={ends=__oldEnd,totals={Forever={['Chris Baker']={loot={1200,0}}}}}},budgets={dailyGold=123,weeklyGold=456}}
__ns.OpenGoldTracker()
function __goldButton(label)
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do if w.GetText and w:GetText()==label and w:GetScript('OnClick') then return w end end
end
function __goldClick(label) local b=__goldButton(label);if b then b:Click() end end
function __goldHits()
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do if w.epuPoolKind=='frame:trend' then
  local hits={};for _,h in ipairs(w.epuPool.used) do if h.goldTrend then hits[#hits+1]=h end end;return hits
 end end
end
__initialStart=__goldHits()[1].goldTrend.starts
__goldClick('Previous period');__priorEnd=__goldHits()[#__goldHits()].goldTrend.ends
""")
check('actual Previous period button shows the preceding window',A.ev('EPUGuildGoldTracker.goldTrendPage==1 and __priorEnd==__initialStart'))
check('actual historical controls enable Next and Current',A.ev('__goldButton("Next period"):IsEnabled() and __goldButton("Current period"):IsEnabled()'))
A.ex('__goldClick("Next period")')
check('actual Next period returns to current without a future page',A.ev('EPUGuildGoldTracker.goldTrendPage==0 and not __goldButton("Next period"):IsEnabled()'))
A.ex('__goldClick("Previous period");__goldClick("Current period")')
check('actual Current period resets historical navigation',A.ev('EPUGuildGoldTracker.goldTrendPage')==0)
A.ex('__goldClick("Previous period");__goldClick("30 days")')
check('switching period resets navigation to current',A.ev('EPUGuildGoldTracker.goldTrendPage==0 and #__goldHits()==30'))
A.ex('__goldClick("Previous period");__goldClick("All Alts")')
check('switching character scope resets navigation',A.ev('EPUGuildGoldTracker.goldTrendPage')==0)
A.ex("""
__goldClick('24 hours')
local _,target=__ns.GoldTrendBins('day',true,nil,1000000000)
EPUGuildGoldTracker.goldTrendPage=target.page;EPUGuildGoldTracker:Refresh()
__unknownHit=nil;for _,h in ipairs(__goldHits()) do if not h.goldTrend.available then __unknownHit=h end end
GameTooltip._lines={};__unknownHit:GetScript('OnEnter')(__unknownHit)
__unknownTooltip=table.concat(GameTooltip._lines,' / ')
""")
check('actual coarse bucket tooltip explains unavailable amounts without daily repetition','Exact amounts unavailable' in A.ev('__unknownTooltip') and 'cannot be split or repeated' in A.ev('__unknownTooltip') and 'Gold in:' not in A.ev('__unknownTooltip'))
check('oldest scoped period disables further Previous navigation',A.ev('not __goldButton("Previous period"):IsEnabled()'))
A.ex('__goldClick("Current period");__emptyHit=__goldHits()[1];GameTooltip._lines={};__emptyHit:GetScript("OnEnter")(__emptyHit);__emptyTip=table.concat(GameTooltip._lines," / ")')
check('empty buckets admit missing coverage instead of proving zero activity','coverage is unknown' in A.ev('__emptyTip') and 'does not prove no activity' in A.ev('__emptyTip'))
A.ex('__made=EPUGuildGoldTracker.pool:Made();for i=1,20 do __goldClick("Previous period");__goldClick("Current period") end')
check('repeated historical navigation reuses pooled widgets',A.ev('EPUGuildGoldTracker.pool:Made()==__made'))
check('coverage hint stays within graph width',A.ev('(function() for _,w in ipairs(EPUGuildGoldTracker.pool.used) do if w.epuPoolKind=="font:10:trend-hint" then return w:GetWidth()==480 end end end)()'))
check('navigation stays session-only and cannot alter budgets',A.ev('__ns.db.goldTracker.goldTrendPage==nil and __ns.db.goldTracker.budgets.dailyGold==123 and __ns.db.goldTracker.budgets.weeklyGold==456'))
A.ex('__ns.db.goldTracker.entries[# __ns.db.goldTracker.entries+1]={t=time()+1000,who="Chris Baker",realm="Forever",cat="loot",delta=999};__future,__futureRange=__ns.GoldTrendBins("week",true)')
check('future-dated contributions are excluded rather than shown as future earnings',A.ev('__futureRange.ignoredFuture==1 and __future[#__future].inc==100'))
# Use deterministic IANA local-calendar fixtures without changing the machine TZ.
from datetime import datetime
from zoneinfo import ZoneInfo
zone=ZoneInfo('America/New_York')
C=Client('Chris Baker')
clock=[datetime(2026,11,5,12,tzinfo=zone).timestamp()]
def local_date(fmt,epoch=None):
 d=datetime.fromtimestamp(clock[0] if epoch is None else epoch,zone)
 if fmt=='*t': return C.rt.table_from(dict(year=d.year,month=d.month,day=d.day,hour=d.hour,min=d.minute,sec=d.second,isdst=bool(d.dst())))
 return d.strftime(fmt)
def local_time(table=None):
 if table is None:return clock[0]
 # Normalize calendar-day arithmetic, as WoW's time({day=day+n}) does.
 from datetime import timedelta
 d=datetime(int(table['year']),int(table['month']),1,tzinfo=zone)+timedelta(days=int(table['day'])-1,hours=int(table['hour'] or 0),minutes=int(table['min'] or 0),seconds=int(table['sec'] or 0))
 return d.timestamp()
C.rt.globals()['date']=local_date;C.rt.globals()['time']=local_time
for label,year,month,day,expected_hours in [('fall',2026,11,1,25),('spring',2026,3,8,23)]:
 clock[0]=datetime(year,month,day+4,12,tzinfo=zone).timestamp()
 starts=int(datetime(year,month,day,tzinfo=zone).timestamp())
 ends=int(datetime(year,month,day+1,tzinfo=zone).timestamp())
 C.ex('__ns.db.goldTracker={entries={{t='+str(starts-30*86400)+',who="Chris Baker",realm="Forever",cat="loot",delta=1}},hourly={},daily={['+str(starts)+']={ends='+str(ends)+',totals={Forever={["Chris Baker"]={loot={777,0}}}}}},budgets={}};__dst,__dstRange=__ns.GoldTrendBins("week",false)')
 check(label+' local-day archive stays exact without 24-hour assumptions',C.ev('(function() local total=0;local found=false for _,b in ipairs(__dst) do if not b.available then return false end total=total+b.inc;if b.inc==777 then found=b.ends-b.starts=='+str(expected_hours*3600)+' end end return total==777 and found end)()'))
 check(label+' historical local windows remain adjacent',C.ev('(function() local _,previous=__ns.GoldTrendBins("week",false,nil,1);return previous.ends==__dstRange.starts end)()'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
