"""Actual native XP events: totals, conservative source matches and retained history."""
from simcore import *
from pathlib import Path
import datetime
from zoneinfo import ZoneInfo

SETUP="""
__xplvl,__xp,__xpmax=10,100,1000
UnitLevel=function() return __xplvl end;UnitXP=function() return __xp end;UnitXPMax=function() return __xpmax end
ERR_QUEST_REWARD_EXP_I='Experience gained: %d.'
ERR_ZONE_EXPLORED_XP='Discovered %s: %d experience gained'
COMBATLOG_XPGAIN_FIRSTPERSON='%s dies, you gain %d experience.'
COMBATLOG_XPGAIN_EXHAUSTION1='%s dies, you gain %d experience. (%s exp %s bonus)'
"""
def fresh(name='Chris Baker'):
 c=Client(name,SETUP);return c
A=fresh()
def xp(c,n):c.ex(f'__xp={n};__fire("PLAYER_XP_UPDATE","player")')
def settle(c):c.ex('__advance(4)')
def summary(c):return c.ev('__ns.GetXPSummary(0,nil,true)')
A.ex('__fire("QUEST_TURNED_IN",123,50)');xp(A,150)
check('UnitXP change is immediate total while evidence is pending',summary(A).total==50 and summary(A).bySource.other==50)
settle(A)
check('quest event before actual gain classifies exactly once',summary(A).bySource.quest==50)
xp(A,210);A.ex('__fire("QUEST_TURNED_IN",124,60);__fire("CHAT_MSG_SYSTEM","Experience gained: 60.")');settle(A)
check('quest event after gain and duplicate chat do not add XP',summary(A).total==110 and summary(A).bySource.quest==110)
A.ex('__fire("QUEST_TURNED_IN",124,60);__fire("CHAT_MSG_SYSTEM","Experience gained: 60.")');settle(A)
check('source-only duplicate notifications never invent gains',summary(A).total==110)
A.ex('__fire("CHAT_MSG_COMBAT_XP_GAIN","Wolf dies, you gain 80 experience. (40 exp rested bonus)")');xp(A,290);settle(A)
check('rested total is awarded XP and is never added a second time',summary(A).bySource.kill==80 and summary(A).total==190)
A.ex('__fire("CHAT_MSG_SYSTEM","Discovered Forest: 30 experience gained")');xp(A,320);settle(A)
check('native exploration format labels actual gain',summary(A).bySource.exploration==30)
A.ex("COMBATLOG_XPGAIN_FIRSTPERSON='%2$d Erfahrung von %1$s.';__fire('CHAT_MSG_COMBAT_XP_GAIN','25 Erfahrung von Wölf.')")
xp(A,345);settle(A)
check('localized positional native format preserves amount argument identity',summary(A).bySource.kill==105)
A.ex('COMBATLOG_XPGAIN_FIRSTPERSON=nil;COMBATLOG_XPGAIN_EXHAUSTION1=nil;__fire("CHAT_MSG_COMBAT_XP_GAIN","Wolf dies, you gain 20 experience.")');xp(A,365);settle(A)
check('missing native format has no English fallback',summary(A).bySource.other==20)
B=fresh();B.ex('__fire("QUEST_TURNED_IN",1,50);__fire("CHAT_MSG_COMBAT_XP_GAIN","Wolf dies, you gain 50 experience.")');xp(B,150);settle(B)
check('conflicting equal source evidence remains unclassified',summary(B).total==50 and summary(B).bySource.other==50)
C=fresh();C.ex('__fire("QUEST_TURNED_IN",1,50)');xp(C,150);C.ex('__advance(0.1);__fire("QUEST_TURNED_IN",2,50)');xp(C,200);settle(C)
check('equal XP awards in the source window are ambiguous ties',summary(C).total==100 and summary(C).bySource.other==100)
D=fresh();D.ex('__fire("QUEST_TURNED_IN",1,50);__advance(5)');xp(D,150);settle(D)
check('expired source evidence cannot label a later gain',summary(D).bySource.other==50)
E=fresh();E.ex('__xp=990;__fire("PLAYER_LOGIN");__xplvl=11;__xp=30;__xpmax=1200;__fire("PLAYER_XP_UPDATE","player")');settle(E)
check('one level rollover uses previous exact XP maximum',summary(E).total==40)
E.ex('__xplvl=13;__xp=100;__xpmax=2000;__fire("PLAYER_XP_UPDATE","player")');settle(E)
check('multiple level jump adds no guessed XP and records visible gap',summary(E).total==40 and summary(E).unobserved==1)
E.ex('__xp=50;__fire("PLAYER_XP_UPDATE","player");__advance(1)')
check('negative same-level change resets baseline without phantom level',summary(E).total==40 and summary(E).unobserved==2)
F=fresh();F.ex('__xp=990;__fire("PLAYER_LOGIN");__xp=20;__fire("PLAYER_XP_UPDATE","player");__xplvl=11;__xpmax=1200;__fire("PLAYER_LEVEL_UP",11);__advance(1)')
check('XP reset preceding native level event is reconciled after API settles',summary(F).total==30)
F.ex('__fire("PLAYER_LOGOUT");__xp=200;__fire("PLAYER_LOGIN");__fire("PLAYER_XP_UPDATE","player")')
check('reload/login uses fresh baseline instead of offline delta',summary(F).total==30 and F.ev('__ns.GetXPSession().xp')==0)
xp(F,250);F.ex('__advance(10)')
check('session rates use this login only',F.ev('__ns.GetXPSession().xp==50 and __ns.GetXPSession().seconds>=10 and __ns.GetXPSession().rate>0'))
F.ex('__xpmax=0;__xp=0;__xplvl=60;__fire("PLAYER_XP_UPDATE","player");__advance(1)')
check('max-level zero bar has no invented ETA',F.ev('__ns.GetXPSession().remaining==nil and __ns.GetXPSession().eta==nil'))
G=fresh();G.ex('__fire("QUEST_TURNED_IN",1,50);__xp=150;__fire("PLAYER_XP_UPDATE","player");__ns.me="Tyler Baker";__xp=700;__fire("PLAYER_XP_UPDATE","player");__advance(4)')
check('character swap invalidates pending evidence and resets session',G.ev('__ns.GetXPSession().xp==0') and summary(G).total==0)
G.ex('__ns.me="Chris Baker";__fire("PLAYER_LOGIN")')
check('other character cannot relabel the earlier pending award',summary(G).total==50 and summary(G).bySource.other==50)
G.ex('GetRealmName=function() return "Different" end;__fire("PLAYER_XP_UPDATE","player")')
check('same name on another realm has isolated totals and session',summary(G).total==0 and G.ev('__ns.GetXPSession().xp')==0)
H=fresh();H.ex('issecretvalue=function(v) return type(v)=="table" and v.secret end;__secret={secret=true};UnitXP=function() return __secret end;__fire("PLAYER_XP_UPDATE","player");__fire("CHAT_MSG_COMBAT_XP_GAIN",__secret);__fire("QUEST_TURNED_IN",1,__secret);__fire("PLAYER_XP_UPDATE",__secret)')
check('secret XP chat reward and unit are rejected before unsafe operations',H.ev('(__errors or 0)==0') and summary(H).total==0 and summary(H).unobserved==1)
H.ex('UnitXP=function() return 500 end;__fire("PLAYER_XP_UPDATE","player");UnitXP=function() return 510 end;__fire("PLAYER_XP_UPDATE","player")');settle(H)
check('readable baseline after secret interval does not backfill missing XP',summary(H).total==10)
# Force actual retention through native events, not direct calls to a test-only record API.
R=fresh();R.ex('''__xp=0;__xpmax=100000;__fire("PLAYER_LOGIN");for i=1,2010 do __xp=i;__fire("PLAYER_XP_UPDATE","player") end;__advance(4)''')
check('raw history is capped at last 2000 authoritative entries',R.ev('#__ns.db.xpHistory.entries')==2000)
check('folding older entries preserves totals without duplication',summary(R).total==2010 and R.ev('next(__ns.db.xpHistory.hourly)~=nil'))
R.ex('__now=__now+92*86400;__ns.GetXPSummary(0,nil,true)')
check('expired hourly totals archive to permanent daily summaries',R.ev('next(__ns.db.xpHistory.hourly)==nil and next(__ns.db.xpHistory.daily)~=nil') and summary(R).total==2010)
R.ex('__now=__now+365*86400;__ns.GetXPSummary(0,nil,true)')
check('daily summaries do not expire after a year',summary(R).total==2010 and R.ev('__ns.XPHistoryLimits.dailyExpiry==false'))
R.ex('__dailyStart=next(__ns.db.xpHistory.daily);__daily=__ns.db.xpHistory.daily[__dailyStart];__partial=__ns.GetXPSummary(__dailyStart+1,__daily.finish-1,true)')
check('partial daily queries report coarse coverage instead of invented timestamps',R.ev('__partial.coarse and __partial.partialDaily and __partial.total==2010'))
# No future schema is interpreted, cleared, upgraded or appended.
Z=fresh();Z.ex('__future={schema=99,private="keep",entries={"future"}};__ns.db.xpHistory=__future;__xp=200;__fire("PLAYER_XP_UPDATE","player");__futureSummary=__ns.GetXPSummary();__futureTrend=__ns.GetXPTrend("day",0,true)')
check('future schema remains untouched and read-only',Z.ev('__ns.db.xpHistory==__future and __future.private=="keep" and #__future.entries==1 and __futureSummary.available==false'))
check('future schema still returns safe trend range and empty buckets',Z.ev('type(__futureTrend.start)=="number" and type(__futureTrend.finish)=="number" and #__futureTrend.buckets==0'))
check('source state stays private and sends no new messages',R.ev('__ns.db.xpHistory~=nil and __ns.G().xpHistory==nil'))
check('all native event fixtures have no runtime errors',all((c.ev('__errors') or 0)==0 for c in (A,B,C,D,E,F,G,H,R,Z)))

# Deterministic IANA calendar adapter exercises actual model across DST and half-hour zones.
def calendar(c,zone,instant):
    tz=ZoneInfo(zone)
    def date(fmt,t=None):
        dt=datetime.datetime.fromtimestamp(t if t is not None else c.ev('__now'),tz)
        if fmt=='*t':return c.rt.table_from(dict(year=dt.year,month=dt.month,day=dt.day,hour=dt.hour,min=dt.minute,sec=dt.second,wday=(dt.weekday()+1)%7+1,isdst=bool(dt.dst())))
        return dt.strftime(fmt)
    def timestamp(t=None):
        if t is None:return int(c.ev('__now'))
        year,month=int(t['year']),int(t['month']);year+=(month-1)//12;month=(month-1)%12+1
        dt=datetime.datetime(year,month,1,tzinfo=tz)+datetime.timedelta(days=int(t['day'])-1,hours=int(t['hour'] or 0),minutes=int(t['min'] or 0),seconds=int(t['sec'] or 0))
        if t['isdst'] is not None:
            choices=(dt.replace(fold=0),dt.replace(fold=1));dt=next((v for v in choices if bool(v.dst())==bool(t['isdst'])),dt)
        return int(dt.timestamp())
    c.rt.globals()['__datePy']=date;c.rt.globals()['__timePy']=timestamp
    c.ex('date=function(f,t) return __datePy(f,t) end;time=function(t) return __timePy(t) end;__now='+str(int(instant.timestamp())))
T=fresh();ny=ZoneInfo('America/New_York')
for month,day,hours in ((3,8,23),(11,1,25)):
    calendar(T,'America/New_York',datetime.datetime(2026,month,day,12,tzinfo=ny))
    T.ex('__trend=__ns.GetXPTrend("day",0,true)')
    check('local DST day has actual '+str(hours)+' hours',T.ev('#__trend.buckets')==hours and T.ev('__trend.finish-__trend.start')==hours*3600)
    check('DST hour intervals are contiguous and never duplicated by timestamp',T.ev('(function() local prev=__trend.start;for _,b in ipairs(__trend.buckets) do if b.start~=prev or b.finish<=b.start then return false end;prev=b.finish end;return prev==__trend.finish end)()'))
calendar(T,'Asia/Kolkata',datetime.datetime(2026,12,10,12,tzinfo=ZoneInfo('Asia/Kolkata')))
T.ex('__trend=__ns.GetXPTrend("day",0,true)')
check('half-hour timezone starts at local midnight rather than UTC hour',T.ev('__trend.start%3600==1800 and __trend.buckets[1].label=="00:00" and #__trend.buckets==24'))
T.ex('__trend=__ns.GetXPTrend("month",0,true)')
check('month trend uses actual calendar days',T.ev('#__trend.buckets==31 and __trend.finish>__trend.start'))
# Permanent daily summaries cannot be spread over hourly points.
calendar(T,'America/New_York',datetime.datetime(2026,11,2,12,tzinfo=ny))
ds=int(datetime.datetime(2026,11,1,tzinfo=ny).timestamp());de=int(datetime.datetime(2026,11,2,tzinfo=ny).timestamp())
T.ex(f'__ns.db.xpHistory={{schema=1,entries={{}},hourly={{}},daily={{[{ds}]={{finish={de},totals={{Forever={{[__ns.me]={{quest=900}}}}}}}}}},gaps={{}}}};__trend=__ns.GetXPTrend("day",1,true)')
check('archived DST day summary preserves exact whole-day source total',T.ev('__ns.GetXPSummary(__trend.start,__trend.finish,true).total==900'))
check('archived day never fabricates hourly XP distribution',T.ev('#__trend.buckets==25 and (function() for _,b in ipairs(__trend.buckets) do if b.available~=false or b.total~=nil or not b.coarse then return false end end;return true end)()'))
T.ex('__trend=__ns.GetXPTrend("week",1,true)')
check('week keeps day totals on one real day instead of repeating them',T.ev('(function() local n=0;for _,b in ipairs(__trend.buckets) do n=n+(b.total or 0) end;return n==900 and #__trend.buckets==7 end)()'))
T.ex('__trend=__ns.GetXPTrend("day",1000000000,true)')
check('huge page clamps to earliest scoped recorded day before date conversion',T.ev('__trend.page==1 and __trend.start=='+str(ds)+' and not __trend.canOlder'))
T.ex('__ns.db.xpHistory.daily={};__ns.db.xpHistory.hourly={[1735776000]={finish=1735779600,totals={Elsewhere={[__ns.me]={quest=100}}}},[1735779600]={finish=1735783200,totals={Forever={["Tyler Baker"]={quest=100}}}}};__trend=__ns.GetXPTrend("day",10000,true)')
check('other realm or other character cannot expand this-character history navigation',T.ev('__trend.page==0 and not __trend.canOlder'))
T.ex('__trend=__ns.GetXPTrend("month",10000,false)')
check('all-alt history safely includes its actual earliest month',T.ev('__trend.page>0 and not __trend.canOlder'))
U=fresh();U.ex('__xp=0;__xpmax=10000;__fire("PLAYER_LOGIN");__xpTimers=0;local after=C_Timer.After;C_Timer.After=function(d,fn) if debug.getinfo(fn,"S").source:find("XPHistory.lua",1,true) then __xpTimers=__xpTimers+1 end;return after(d,fn) end;for i=1,500 do __fire("QUEST_TURNED_IN",i,1);__xp=i;__fire("PLAYER_XP_UPDATE","player") end')
check('rapid awards use a bounded single reconciliation timer',U.ev('__xpTimers==1'))
settle(U)
check('source overflow keeps observed totals and does not guess attribution',summary(U).total==500 and summary(U).bySource.other==500)
V=fresh();V.ex('__fire("CHAT_MSG_SYSTEM","Experience gained: 50.");__xp=150;__fire("PLAYER_XP_UPDATE","player");__fire("QUEST_TURNED_IN",44,50);__advance(4)')
check('quest chat before numeric quest event labels once in reverse order',summary(V).total==50 and summary(V).bySource.quest==50)
V.ex('__xp=160;__fire("PLAYER_XP_UPDATE","pet");__advance(4)')
check('non-player XP events cannot change the player baseline',summary(V).total==50)
V.ex('__fire("PLAYER_LOGOUT");__atLogout=__ns.GetXPSession().seconds;__advance(20)')
check('logged-out time is excluded from the stopped login session',V.ev('__ns.GetXPSession().seconds==__atLogout'))
check('calendar and capacity fixtures produce no runtime errors',all((c.ev('__errors') or 0)==0 for c in (T,U,V)))

N=fresh();N.ex('issecretvalue=function(v) return v==444 end;__xp=444;__fire("PLAYER_XP_UPDATE","player");__advance(4)')
check('numeric secret XP is rejected even though its Lua type is number',summary(N).total==0 and summary(N).unobserved==1)
for api in ('UnitLevel','UnitXPMax'):
    c=fresh();c.ex('issecretvalue=function(v) return v==444 end;'+api+'=function() return 444 end;__xp=150;__fire("PLAYER_XP_UPDATE","player");__advance(4)')
    check('numeric secret '+api+' cannot authorize a guessed XP delta',summary(c).total==0 and summary(c).unobserved==1 and (c.ev('__errors') or 0)==0)
Q=fresh();Q.ex('__fire("QUEST_TURNED_IN",1,20);__fire("CHAT_MSG_COMBAT_XP_GAIN","Wolf dies, you gain 30 experience.")');xp(Q,150);settle(Q)
check('coalesced multiple-source delta is not guessed from subset amounts',summary(Q).total==50 and summary(Q).bySource.other==50)
M=fresh();M.ex('__xp=150;__fire("PLAYER_XP_UPDATE","player");__advance(4);__realm=GetRealmName();__ns.db.xpHistory.entries[# __ns.db.xpHistory.entries+1]={t=__ns.Now(),who="Tyler Baker",realm=__realm,xp=70,source="quest"}')
check('all-alt summary sums only this realm while current toon stays separate',M.ev('__ns.GetXPSummary(0,nil,true).total==50 and __ns.GetXPSummary(0,nil,false).total==120'))
M.ex('GetRealmName=function() return "" end;__fire("PLAYER_XP_UPDATE","player")')
check('unknown realm is a separate scope rather than mixing saved realms',summary(M).total==0 and 'Realm is unknown' in summary(M).coverage)
N.ex('__ns.db.xpHistory.entries[1]={t=__ns.Now()-1000,realm="Forever",who=__ns.me,xp=1,source="other",pending=true};__fire("PLAYER_LOGIN")')
check('crash/reload clears persisted pending attribution without new XP',N.ev('not __ns.db.xpHistory.entries[1].pending and __ns.GetXPSession().xp==0'))

W=fresh();W.ex('COMBATLOG_XPGAIN_FIRSTPERSON="%1$s + %2$d";ERR_QUEST_REWARD_EXP_I="%1$d + %2$d";__fire("CHAT_MSG_COMBAT_XP_GAIN","50 + 100")');xp(W,200);settle(W)
check('colliding native message formats cannot pick the first source category',summary(W).total==100 and summary(W).bySource.other==100)

P=fresh();xp(P,150);P.ex('__ns.db.xpHistory.schema=99;__futureBefore=__ns.Canonical(__ns.db.xpHistory);__advance(4);__fire("PLAYER_LOGOUT");__fire("PLAYER_LOGIN");__ns.GetXPTrend("day",10000,true)')
check('in-place future schema remains byte-for-byte read-only with pending timers',P.ev('__ns.Canonical(__ns.db.xpHistory)==__futureBefore'))

print(f"\n{check.failed} failed")
sys.exit(1 if check.failed else 0)
