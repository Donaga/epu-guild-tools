"""C03 one-row signup evidence uses existing authority and explicit expiry."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(120)
event=A.ev("__ns.SaveGuildEvent({kind='fishing',title='Fishing night',zone='Canals',starts=__now+3600,minutes=60,slots=10})")
A.rt.globals().event=event
A.ex("""
function __row(who) local rows=__ns.SignupReconciliation(event); for _,r in ipairs(rows) do if r.who==who then return r end end end
__ns.G().eventResponses[event..'\\030Tyler Baker']={event=event,who='Tyler Baker',state='going',role='m',note='Teach fishing',via='discord',t=__now}
""")
check('missing native snapshot keeps imported Discord response authoritative',A.ev("__row('Tyler Baker').effectiveSource")=='Discord imported' and A.ev("__row('Tyler Baker').effectiveState")=='going')
check('missing snapshot is explicit per participant',A.ev("__row('Tyler Baker').nativeStatus")=='missing' and 'No WoW attendee snapshot' in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))"))
A.ex("""
Enum=Enum or {};Enum.CalendarStatus={Accepted=2,Declined=3,Confirmed=4,Out=5,Standby=6,Signedup=7,NotSignedup=8,Tentative=9}
C_DateAndTime={GetCurrentCalendarTime=function() local c=date('!*t',__now);return {year=c.year,month=c.month,monthDay=c.day,hour=c.hour,minute=c.min} end}
local r=__ns.G().guildEvents[event];local c=date('!*t',r.starts)
__info={title=r.title,description=__ns.EventCalendarDescription(event,r),creator=r.who,calendarType='GUILD_EVENT',time={year=c.year,month=c.month,monthDay=c.day,hour=c.hour,minute=c.min}}
__invites={{name='Tyler Baker',inviteStatus=3},{name='Pip Baker',inviteStatus=9}}
C_Calendar={GetEventInfo=function() return __info end,AreNamesReady=function() return true end,GetNumInvites=function() return #__invites end,EventGetInvite=function(i) return __invites[i] end}
__ns.ReadOpenCalendarSignups()
""")
check('fresh native decline wins over imported going',A.ev("__row('Tyler Baker').effectiveSource")=='WoW calendar' and A.ev("__row('Tyler Baker').effectiveState")=='declined')
check('fresh disagreement and imported source are retained',A.ev("__row('Tyler Baker').conflict") is True and A.ev("__row('Tyler Baker').source")=='Discord imported')
check('single evidence text states winner and disagreement',all(s in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))") for s in ['WoW calendar wins',"Can't make it",'Disagrees with Discord imported Going','expires in 180s']))
check('native response retains imported role-note provenance',A.ev("__row('Tyler Baker').roleSource")=='Discord imported' and 'Role/note from Discord imported' in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))"))
check('native-only participant has one current response',A.ev("__row('Pip Baker').effectiveState")=='tentative' and A.ev("__row('Pip Baker').epu") is None)
A.ex("local e=__ns.CalendarSignupEvidence(event);e.rows['Tyler Baker'].state='going'")
check('evidence records cannot mutate authoritative snapshot',A.ev("__ns.CalendarSignupSnapshot(event).rows['Tyler Baker'].state")=='declined')
check('evidence never rewrites imported shared response',A.ev("__ns.G().eventResponses[event..'\\030Tyler Baker'].state")=='going')
check('participant winner matches existing combined EventResponses',A.ev("(function() for _,r in ipairs(__ns.EventResponses(event)) do if r.who=='Tyler Baker' then return r.state==__row(r.who).effectiveState end end end)()"))
A.ex('__advance(179)')
check('fresh snapshot age and remaining lifetime are exact',A.ev("__row('Tyler Baker').nativeAgeSeconds")==179 and A.ev("__row('Tyler Baker').nativeExpiresInSeconds")==1)
A.ex('__advance(1)')
check('native authority expires exactly at 180 seconds',A.ev("__row('Tyler Baker').nativeStatus")=='expired' and A.ev("__row('Tyler Baker').effectiveSource")=='Discord imported')
check('expired disagreement is historical rather than current conflict',A.ev("__row('Tyler Baker').observedConflict") is True and not A.ev("__row('Tyler Baker').conflict"))
check('expired native response is explicitly not counted',all(s in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))") for s in ['Discord imported wins: Going','snapshot expired','Last observed WoW:', 'not counted']))
check('expired native-only participant has no current winner',A.ev("__row('Pip Baker').effectiveState") is None and 'No current response counted' in A.ev("__ns.SignupEvidenceText(__row('Pip Baker'))"))
check('expired native-only row does not become combined attendance',A.ev("(function() for _,r in ipairs(__ns.EventResponses(event)) do if r.who=='Pip Baker' then return false end end return true end)()"))
A.ex("__ns.G().guildEvents[event].title='Different title'")
check('changed event title invalidates old native evidence',A.ev("__row('Tyler Baker').nativeStatus")=='mismatch' and 'earlier title/start' in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))"))
check('mismatched native-only participants are not presented as this event',A.ev("__row('Pip Baker')") is None)
A.ex("""
__staged={
 {kind='event_response',guild=__ns.GuildKey(),event=event,who='Tyler Baker',state='tentative',id='older',t=__now-10,revision=1},
 {kind='event_response',guild=__ns.GuildKey(),event=event,who='Tyler Baker',state='declined',id='new',t=__now,revision=2},
 {kind='event_response',guild=__ns.GuildKey(),event=event,who='Tyler Baker',state='going',id='other',t=__now-5,revision=1}}
__ns.InboxEntries=function() return __staged end
""")
check('newest staged response selected independent of inbox order',A.ev("__row('Tyler Baker').pending")=='declined')
check('pending import does not displace current response',A.ev("__row('Tyler Baker').effectiveState")=='going' and 'awaiting import; not counted' in A.ev("__ns.SignupEvidenceText(__row('Tyler Baker'))"))
A.ex("__ns.db.inboxDone=__ns.db.inboxDone or {};__ns.db.inboxDone.new=true")
check('handled staged entries are no longer pending',A.ev("__row('Tyler Baker').pending")=='going')
A.ex("__ns.db.inboxDone.new=nil;__staged={__staged[2],__staged[1],__staged[3]}")
check('reordered inbox retains same newest pending response',A.ev("__row('Tyler Baker').pending")=='declined')
A.ex("__staged[1].guild='Another guild'")
check('foreign guild pending responses are excluded',A.ev("__row('Tyler Baker').pending")=='going')
A.ex("__staged[3].who='Unknown Person';__staged[2].t=__now-8*86400")
check('unknown members and stale pending imports are excluded',A.ev("__row('Tyler Baker').pending") is None)
A.ex("__ns.IsTrusted=function() return false end;__ns.IsSyncHelper=function() return false end;__staged[2].t=__now")
check('ordinary members never see locally staged helper imports',A.ev("__row('Tyler Baker').pending") is None)
A.ex("""
__ns.UI:Show();__ns.UI:SetView('activities');__ns.UI:OpenDetails('event',event)
function __paneltext() local t={} local d=__ns.UI.details for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t,' / ') end
""")
check('actual event pane explains effective imported signup source','Discord imported wins: Going' in A.ev('__paneltext()'))
check('actual event pane warns about changed calendar signature','different event details' in A.ev('__paneltext()'))
check('ordinary member pane does not reveal staged import','awaiting import' not in A.ev('__paneltext()'))
if check.failed:sys.exit(1)
