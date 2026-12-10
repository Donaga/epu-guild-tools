"""C05 deterministic EPU queue parity and role-change explanation, no promotion."""
from simcore import *
from pathlib import Path
import copy,types
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epu-discord'))
import event_sync
A=Client('Chris Baker');clients[A.name]=A;tick(30)
event=A.ev("__ns.SaveGuildEvent({kind='dungeon',title='Dungeon run',zone='Stormwind',starts=__now+3600,minutes=60,slots=3,places={t=1,h=1,d=1}})")
A.rt.globals().event=event
A.ex("""
local responses=__ns.G().eventResponses
responses[event..'\\030Tyler Baker']={who='Tyler Baker',event=event,state='going',role='t',note='',t=__now+10,via='discord'}
responses[event..'\\030Pip Baker']={who='Pip Baker',event=event,state='going',role='t',note='',t=__now+10}
responses[event..'\\030Chris Stone']={who='Chris Stone',event=event,state='tentative',role='h',note='',t=__now+5}
function __place(who) for _,r in ipairs(__ns.EventWaitlistEvidence(event)) do if r.who==who then return r end end end
""")
check('same-time queue order breaks ties by full character name',A.ev("__place('Pip Baker').position")<A.ev("__place('Tyler Baker').position"))
check('per-role queue numbers exclude other roles',A.ev("__place('Pip Baker').rolePosition")==1 and A.ev("__place('Tyler Baker').rolePosition")==2)
check('tentative participant has no queue position',A.ev("__place('Chris Stone').position") is None)
check('open tank slot does not automatically confirm signups',A.ev("__place('Pip Baker').status")=='Waitlist' and A.ev("__place('Pip Baker').openRoleSlots")==1)
check('waitlist text explains explicit confirmation requirement','Awaiting organiser confirmation' in A.ev("__ns.EventWaitlistText(__place('Pip Baker'))"))
check('source distinguishes imported Discord from in-game response',A.ev("__place('Tyler Baker').source")=='Discord imported' and A.ev("__place('Pip Baker').source")=='In game')
check('organizer can explicitly confirm one tank',A.ev("__ns.ConfirmEventPlace(event,'Tyler Baker',true)") is True)
check('confirmed exact response leaves waitlist',A.ev("__place('Tyler Baker').status")=='Confirmed' and A.ev("__place('Tyler Baker').position") is None)
check('confirmed role consumes its slot',A.ev("__place('Pip Baker').openRoleSlots")==0 and A.ev("__place('Pip Baker').roleConfirmed")==1)
check('second tank cannot silently overbook role capacity',A.ev("__ns.ConfirmEventPlace(event,'Pip Baker',true)") is None and A.ev("__place('Pip Baker').status")=='Waitlist')
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.role='h';r.t=r.t+1")
check('changed role invalidates prior confirmation',A.ev("__place('Tyler Baker').status")=='Waitlist' and 'Role changed from Tank' in A.ev("__place('Tyler Baker').reason"))
check('old tank slot is released in current-response evidence',A.ev("__place('Pip Baker').openRoleSlots")==1)
check('new healer role awaits separate confirmation',A.ev("__place('Tyler Baker').openRoleSlots")==1 and A.ev("__place('Tyler Baker').rolePosition")==1)
check('role change does not promote another waiter automatically',A.ev("__place('Pip Baker').status")=='Waitlist')
check('organizer can reconfirm changed role',A.ev("__ns.ConfirmEventPlace(event,'Tyler Baker',true)") is True and A.ev("__place('Tyler Baker').status")=='Confirmed')
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.note='Changed';r.t=r.t+1")
check('same-role response edit requires reconfirmation honestly','Response changed since confirmation' in A.ev("__place('Tyler Baker').reason"))
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.state='declined'")
check('declined response has no confirmed place or queue position',A.ev("__place('Tyler Baker').status")=='declined' and A.ev("__place('Tyler Baker').position") is None)
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.state='going'")
def python_value(value):
    if L.lua_type(value)=='table':return {k:python_value(v) for k,v in value.items()}
    return value
r=python_value(A.ev('__ns.G().guildEvents[event]'))
responses=python_value(A.ev('__ns.AddonEventResponses(event)'))
replies=list(responses.values())
original_r=copy.deepcopy(r);original_replies=copy.deepcopy(replies)
python_rows=event_sync.waitlist_evidence(r,replies)
lua_rows=python_value(A.ev('__ns.EventWaitlistEvidence(event)'))
check('Lua and Discord deterministic queue order match',[row['who'] for row in lua_rows.values()]==[row['who'] for row in python_rows])
fields=['status','position','rolePosition','source','reason','roleCapacity','roleConfirmed','openRoleSlots','queueBasis','nativeBasis']
check('Lua and Discord confirmation queue evidence agree exactly',all(lua_rows[i+1].get(f)==row.get(f) for i,row in enumerate(python_rows) for f in fields))
check('Lua and Discord participant explanation text agrees',all(A.rt.globals().__ns.EventWaitlistText(A.rt.globals().__ns.EventWaitlistEvidence(event)[i+1])==event_sync.waitlist_text(row) for i,row in enumerate(python_rows)))
check('Discord evidence never mutates event or response records',r==original_r and replies==original_replies)
replies.reverse()
check('Discord queue ignores source list ordering',[row['who'] for row in event_sync.waitlist_evidence(r,replies)]==[row['who'] for row in python_rows])
gd=types.SimpleNamespace(g={'eventResponses':{str(i):reply for i,reply in enumerate(replies)}},members={reply['who']:{} for reply in replies})
state=types.SimpleNamespace(data={'inbox':[]})
card=event_sync.card(gd,state,event,r)
check('Discord waitlist includes queue and release reason',any('Waitlist #' in field.value and 'Response changed since confirmation' in field.value for field in card.fields))
check('Discord card explains update-based ordering',any(field.name=='Waitlist order' and 'Updates may move the queue' in field.value for field in card.fields))
check('Discord explicitly excludes native calendar snapshots from card','WoW calendar attendees are not included' in card.footer.text)
check('unsupported no-role-slot event has no invented queue',event_sync.waitlist_evidence({},replies)==[])
check('addon unknown event has no invented queue',len(A.ev("__ns.EventWaitlistEvidence('missing')"))==0)
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.role='g'")
check('unsupported helper role explains why confirmation is unavailable','No Helper slots are configured' in A.ev("__place('Tyler Baker').reason"))
r=python_value(A.ev('__ns.G().guildEvents[event]'))
replies=list(python_value(A.ev('__ns.AddonEventResponses(event)')).values())
check('unsupported role explanation agrees on Discord',any(row['who']=='Tyler Baker' and 'No Helper slots are configured' in row['reason'] for row in event_sync.waitlist_evidence(r,replies)))
A.ex("local r=__ns.G().eventResponses[event..'\\030Tyler Baker'];r.role='h';__ns.G().guildEvents[event].places.h=0")
check('zero-capacity role explicitly asks for group adjustment','No Healer slots are configured' in A.ev("__place('Tyler Baker').reason"))
A.ex("""
__ns.UI:Show();__ns.UI:SetView('activities');__ns.UI:OpenDetails('event',event)
function __participantText() local d=__ns.UI.details;local t={} for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t,' / ') end
""")
check('actual participant pane labels EPU place separately','EPU place:' in A.ev('__participantText()'))
check('actual participant pane shows role-capacity blocker','No Healer slots are configured' in A.ev('__participantText()'))
check('actual participant pane retains response-source explanation','wins:' in A.ev('__participantText()'))
if check.failed:sys.exit(1)
