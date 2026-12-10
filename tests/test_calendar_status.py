"""Calendar publication status reflects local evidence, never an inferred remote state."""
from simcore import *
A=Client('Chris Baker'); B=Client('Tyler Baker'); clients[A.name]=A;clients[B.name]=B;tick(20)
event=A.ev("__ns.SaveGuildEvent({kind='fishing',title='Fishing hour',zone='Canals',note='Bring bait',starts=__now+3600,minutes=60,slots=10})")
A.rt.globals()['event']=event;B.rt.globals()['event']=event
tick(30)
A.ex('''
Enum=Enum or {}; Enum.CalendarStatus={Signedup=7};Enum.CalendarEventType={Dungeon=1,Other=4}
C_DateAndTime={GetCurrentCalendarTime=function() local d=date('!*t',__now); return {year=d.year,month=d.month,monthDay=d.day,hour=d.hour,minute=d.min} end}
C_Calendar={GetEventInfo=function() return __info end,AreNamesReady=function() return __ready==true end,
 GetNumInvites=function() return 0 end,EventGetInvite=function() return nil end}
function __native()
 local r=__ns.CasualStore().guildEvents[event];local d=date('!*t',r.starts)
 return {title=__ns.EventCalendarTitle(r),description=__ns.EventCalendarDescription(event,r),creator=r.who,calendarType='GUILD_EVENT',time={year=d.year,month=d.month,monthDay=d.day,hour=d.hour,minute=d.min}}
end
function __status() return __ns.EventCalendarCopyStatus(event) end
''')
check('no native evidence means unverified, not not-published',A.ev('__status().state')=='unverified' and 'may exist' in A.ev('__status().detail'))
A.ex('CalendarFrame=NewMock(); ToggleCalendar=function() CalendarFrame:Show() end; __ns.OpenWoWCalendar()')
check('opening calendar alone supplies no publication evidence',A.ev('__status().state')=='unverified')
check('failed draft preparation does not imply draft or publication',A.ev('__ns.PrepareWoWCalendar(event)') is False and A.ev('__status().state')=='unverified')
A.ex('''__info=__native();CalendarCreateEventFrame=NewMock();CalendarCreateEventFrame.mode='create';CalendarCreateEventFrame:Show()''')
check('matching create-mode draft is not publication evidence',A.ev('__status().state')=='unverified' and not A.ev('__ns.OpenCalendarMatches(event)'))
A.ex('CalendarCreateEventFrame:Hide(); __ready=false')
check('reading saved matching native copy establishes local proof',A.ev('__status().state')=='linked')
check('copy proof does not claim attendees are ready',A.ev('__status().attendeesFresh') is False)
A.ex('__ready=true; __ns.ReadOpenCalendarSignups()')
check('successful attendee read is tracked separately',A.ev('__status().attendeesFresh') is True)
A.ex('__info=nil; __advance(181)')
check('attendee expiry does not erase last-seen copy proof',A.ev('__status().state')=='linked' and A.ev('__status().attendeesFresh') is False)
check('expired evidence never promises current publication','not a live publication guarantee' in A.ev('__status().detail') and 'Attendees are not current' in A.ev('__status().detail'))
for field,change in [('title',"r.title='Edited title'"),('start',"r.starts=r.starts+60;r.ends=r.ends+60"),('duration',"r.ends=r.ends+60"),('slots',"r.slots=r.slots+1"),('zone',"r.zone='Elsewhere'"),('note',"r.note='Edited details'"),('kind',"r.kind='other'")]:
    A.ex("__info=__native(); __status(); __info=nil; local r=__ns.CasualStore().guildEvents[event]; "+change)
    check('changed '+field+' marks prior proof for review',A.ev('__status().state')=='review')
    A.ex('__info=__native(); __status(); __info=nil')
A.ex('__info=__native(); __status(); __ns.CasualStore().guildEvents[event].note="Changed EPU note while old native copy stays open"')
check('rereading old native details cannot bless a new EPU signature',A.ev('__status().state')=='review')
A.ex('__info=__native(); __info.description=__info.description:gsub("\\n","\\r\\n")')
check('native line-ending normalization preserves matching metadata',A.ev('__status().state')=='linked')
A.ex('__info=__native();__info.description=__info.description.." Edited in WoW"')
check('native description mismatch requests review',A.ev('__status().state')=='review')
A.ex('__info=__native()')
check('actually reading corrected native copy clears mismatch',A.ev('__status().state')=='linked')
A.ex('__info=nil;__ns.CancelGuildEvent(event)')
check('cancellation marks recorded copy for separate review',A.ev('__status().state')=='review')
check('another member receives no local publication proof',B.ev('__ns.EventCalendarCopyStatus(event).state')=='unverified')
check('proof is not stored in shared event records',A.ev('__ns.CasualStore().guildEvents[event].calendarCopyStatus') is None)
# Prepare a genuine local draft for a separate activity, without publishing.
fresh=A.ev("__ns.SaveGuildEvent({kind='fishing',title='New fishing',zone='Canals',starts=__now+7200,minutes=60,slots=10})")
A.rt.globals()['draft']=fresh
A.ex('''
__info=nil;__published=0;C_Calendar.AddEvent=function() __published=__published+1 end
CalendarFrame.militaryTime=true; CalendarFrame_Update=function() end
CalendarCreateEventTitleEdit=NewMock();CalendarCreateEventDescriptionContainer={ScrollingEditBox=NewMock()}
CalendarCreateEventFrame:Hide();CalendarCreateEventFrame.mode=nil
C_Calendar.IsEventOpen=function() return false end
C_Calendar.SetAbsMonth=function() end;C_Calendar.GetMonthInfo=function() return {} end
C_Calendar.GetNumDayEvents=function() return 0 end;C_Calendar.GetDayEvent=function() end
for _,name in ipairs({'EventSetTitle','EventSetDescription','EventSetDate','EventSetTime','EventSetType','CreateGuildSignUpEvent'}) do C_Calendar[name]=function() end end
local r=__ns.CasualStore().guildEvents[draft];local d=date('!*t',r.starts)
CalendarDayButton1=NewMock();CalendarDayButton1.day=d.day;CalendarDayButton1.monthOffset=0
CalendarDayContextMenu_CreateGuildEvent=function() CalendarCreateEventFrame.mode='create';CalendarCreateEventFrame:Show() end
CalendarCreateEvent_UpdateEventTime=function() end;CalendarCreateEvent_UpdateEventType=function() end
''')
check('successful preparation records only draft evidence',A.ev('__ns.PrepareWoWCalendar(draft)') is True and A.ev('__ns.EventCalendarCopyStatus(draft).state')=='draft')
check('draft explicitly says publication is unverified','not verified published' in A.ev('__ns.EventCalendarCopyStatus(draft).label') and A.ev('__published')==0)
A.ex('__ns.CasualStore().guildEvents[draft].slots=12')
check('editing a prepared draft requests review',A.ev('__ns.EventCalendarCopyStatus(draft).state')=='review')
A.ex('__ns.UI:Show();__ns.UI:SetView("activities");__ns.UI.state.activities.kind="events";__ns.UI:Refresh();__ns.UI:OpenDetails("event",draft)')
text=A.ev('(function() local t={} for _,f in ipairs(__ns.UI.details.pools.text) do if f:IsShown() then t[#t+1]=f:GetText() end end return table.concat(t," / ") end)()')
check('event details visibly include copy status','WoW copy: Needs review' in text)
check('event rows visibly label local copy status',A.ev('(function() for _,r in ipairs(__ns.UI.rows) do if r:IsShown() and r.data and r.data.key=="event:"..draft then return r.data.sub:find("WoW: Needs review",1,true)~=nil end end end)()'))
check('no runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
