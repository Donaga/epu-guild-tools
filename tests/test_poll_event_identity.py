"""Synthetic C11 canonical identity, immutable evidence, delayed/reordered clients."""
from simcore import *

def init(name='Chris Baker'):
    c=Client(name)
    c.ex("""
function cp(t) return __ns.Deserialize(__ns.Serialize(t)) end
function count(t) local n=0 for _ in pairs(t) do n=n+1 end return n end
function store() return __ns.cdb.activityPolls[__ns.GuildKey()] end
function make()
 local id=__ns.SaveActivityPoll({title='Synthetic poll',minutes=60,capacity=5,slots={__now+7200,__now+10800}})
 __ns.ApproveActivityPollDraft(id,1,__now+7200); return id
end
""")
    return c

def wire(src,dst,expr,name='wire'):
    dst.rt.globals()[name]=src.ev('__ns.Serialize('+expr+')')

A=init(); A.ex('poll=make(); approval=cp(store().polls[poll])')
poll=A.ev('poll')
check('stale approval cannot create event',A.ev('(__ns.CreateGuildEventFromPoll(poll,1))') is None)
A.ex('event=__ns.CreateGuildEventFromPoll(poll,2); snapshot=cp(__ns.G().guildEvents[event])')
event=A.ev('event')
check('event ID injectively substitutes reserved namespace',event==poll.replace('\x1fP:','\x1fEP:',1))
check('one activity with immutable approval timestamp',A.ev('count(__ns.G().guildEvents)==1 and snapshot.created==approval.changedAt'))
check('votes and finalizer do not author signups',A.ev('count(__ns.G().eventResponses)==0'))
A.ex('before=__ns.Serialize(__ns.G().guildEvents); again=__ns.CreateGuildEventFromPoll(poll,2)')
check('duplicate finalization is byte-stable',A.ev('again==event and before==__ns.Serialize(__ns.G().guildEvents)'))
check('read draft reports canonical event',A.ev('__ns.ActivityPollDraft(poll).event==event and __ns.ActivityPollDraft(poll).activityCreated'))

# Second independent organizer device, same owned poll, later local clock.
D=init(); D.rt.globals()['poll']=poll
wire(A,D,'approval'); D.ex('__ns.MergeActivityPoll("Chris Baker",{schema=1,guild=__ns.GuildKey(),kind="poll",id=poll,record=__ns.Deserialize(wire)},"GUILD"); __now=__now+30; event=__ns.CreateGuildEventFromPoll(poll,2)')
check('another organizer device derives identical event ID',D.ev('event')==event)
wire(D,A,'__ns.G().guildEvents[event]'); A.ex('__ns.MergeCommunity("Chris Baker",{guildEvents={[event]=__ns.Deserialize(wire)}},false)')
wire(A,D,'snapshot'); D.ex('__ns.MergeCommunity("Chris Baker",{guildEvents={[event]=__ns.Deserialize(wire)}},false)')
check('delayed reordered finalizations retain one identity on both devices',A.ev('count(__ns.G().guildEvents)')==1 and D.ev('count(__ns.G().guildEvents)')==1)
check('later clock does not change immutable creation evidence',A.ev('__ns.G().guildEvents[event].created==snapshot.created'))

# Event before poll and poll before event on different receivers.
for order in ('event-first','poll-first'):
    B=init('Tyler Baker'); B.rt.globals()['poll']=poll; B.rt.globals()['event']=event
    wire(A,B,'snapshot','eventWire'); wire(A,B,'approval','pollWire')
    operations={'event':'__ns.MergeCommunity("Chris Baker",{guildEvents={[event]=__ns.Deserialize(eventWire)}},false)',
                'poll':'__ns.MergeActivityPoll("Chris Baker",{schema=1,guild=__ns.GuildKey(),kind="poll",id=poll,record=__ns.Deserialize(pollWire)},"GUILD")'}
    for k in (('event','poll') if order=='event-first' else ('poll','event')): B.ex(operations[k])
    check(order+' resolves recorded canonical event',B.ev('__ns.ActivityPollDraft(poll).event')==event)
    check(order+' nonowner cannot finalize',B.ev('(__ns.CreateGuildEventFromPoll(poll,2))') is None)

# Legacy explicit editing and cancellation remain authoritative on retry.
A.ex('edited=__ns.SaveGuildEvent({title="Explicit later edit",starts=__now+16000,minutes=90,slots=8},event); afterEdit=__ns.Serialize(__ns.G().guildEvents); again=__ns.CreateGuildEventFromPoll(poll,2)')
check('legacy edit preserves origin and finalizer cannot restore old fields',A.ev('edited==event and again==event and afterEdit==__ns.Serialize(__ns.G().guildEvents) and __ns.G().guildEvents[event].pollOrigin.starts==snapshot.starts'))
A.ex('__ns.CancelGuildEvent(event); afterCancel=__ns.Serialize(__ns.G().guildEvents); again=__ns.CreateGuildEventFromPoll(poll,2)')
check('retry cannot resurrect cancellation',A.ev('again==event and afterCancel==__ns.Serialize(__ns.G().guildEvents) and __ns.G().guildEvents[event].status=="cancelled"'))
A.ex('__now=approval.selected+10; again=__ns.CreateGuildEventFromPoll(poll,2)')
check('existing event resolves even after selected time',A.ev('again==event'))

# Divergent approval on disconnected owner device maps to same key, never a second key.
F=init(); F.rt.globals()['poll']=poll; wire(D,F,'store().polls[poll]')
F.ex('r=__ns.Deserialize(wire); r.selected=r.slots[2]; __ns.MergeActivityPoll("Chris Baker",{schema=1,guild=__ns.GuildKey(),kind="poll",id=poll,record=r},"GUILD"); event=__ns.CreateGuildEventFromPoll(poll,2)')
check('conflicting disconnected approval still derives same identity',F.ev('event')==event)
wire(F,D,'__ns.G().guildEvents[event]')
D.ex('before=__ns.Serialize(__ns.G().guildEvents); __ns.MergeCommunity("Chris Baker",{guildEvents={[event]=__ns.Deserialize(wire)}},false)')
check('conflicting creation evidence never overwrites activity',D.ev('before==__ns.Serialize(__ns.G().guildEvents) and count(__ns.G().guildEvents)==1'))
check('conflict quarantines further finalization',D.ev('store().conflicts[poll] and __ns.CreateGuildEventFromPoll(poll,2)==nil'))

# Malformed snapshots, namespace injection, foreign creator, future bounds.
R=init('Tyler Baker'); R.rt.globals()['event']=event; wire(F,R,'__ns.G().guildEvents[event]')
for change in ['r.pollOrigin=nil','r.pollOrigin.approvedAt=__now+301','r.pollOrigin.created=__now+301',
               'r.pollOrigin.poll="Tyler Baker\\031P:1:123456:1"','r.pollOrigin.revision=99',
               'r.pollOrigin.starts=__now+29*86400','r.pollOrigin.minutes=481','r.pollOrigin.capacity=41',
               'r.pollOrigin.proposed={1,2}','r.created=r.created+1','r.who="Outsider"','r.pollOrigin=true']:
    R.ex('r=__ns.Deserialize(wire); '+change+'; __ns.MergeCommunity("Chris Baker",{guildEvents={[event]=r}},false)')
    check('invalid snapshot rejected: '+change,R.ev('count(__ns.G().guildEvents)')==0)
R.ex('r=__ns.Deserialize(wire); __ns.MergeCommunity("Pip Baker",{guildEvents={[event]=r}},false)')
check('untrusted different sender cannot author event',R.ev('count(__ns.G().guildEvents)')==0)
R.ex('__ns.MergeCommunity("Chris Baker",{guildEvents={[event.."x"]=r}},false)')
check('proof cannot be reused under alternate event key',R.ev('count(__ns.G().guildEvents)')==0)
R.ex('__ns.MergeCommunity("Chris Baker",{guildEvents={[event]=r}},false); r.pollOrigin.proposed[1]=1')
check('received immutable proof is detached',R.ev('__ns.G().guildEvents[event].pollOrigin.proposed[1]~=1'))
for value in [poll.replace('\x1fP:','\x1fE:'),poll+':2',poll.replace(':1',':01'), 'Tyler Baker'+poll[len('Chris Baker'):]]:
    A.rt.globals()['bad']=value
    check('noncanonical namespace rejected '+repr(value),A.ev('(__ns.PollActivityIdentity(bad,"Chris Baker"))') is None)

# Local collision, cap and interrupted post-commit notification.
C=init(); C.ex('poll=make(); event=__ns.PollActivityIdentity(poll,__ns.me); __ns.G().guildEvents[event]={who=__ns.me,title="collision"}; before=__ns.Serialize(__ns.G().guildEvents)')
check('occupied canonical key refuses without overwrite',C.ev('__ns.CreateGuildEventFromPoll(poll,2)==nil and before==__ns.Serialize(__ns.G().guildEvents)'))
C.ex('__ns.G().guildEvents={}; for i=1,10 do __ns.G().guildEvents[tostring(i)]={who=__ns.me,status="scheduled",ends=__now+500} end')
check('ten upcoming limit retained',C.ev('(__ns.CreateGuildEventFromPoll(poll,2))') is None)
C.ex('__ns.G().guildEvents={}; for i=1,500 do __ns.G().guildEvents[tostring(i)]={who="Pip Baker",status="cancelled",ends=__now} end')
check('five hundred stored event limit retained',C.ev('(__ns.CreateGuildEventFromPoll(poll,2))') is None)
C.ex('__ns.G().guildEvents={}; oldChanged=__ns.Changed; __ns.Changed=function() error("synthetic post-commit fault") end; ok=pcall(__ns.CreateGuildEventFromPoll,poll,2); __ns.Changed=oldChanged; again=__ns.CreateGuildEventFromPoll(poll,2)')
check('retry after interrupted publication retains committed identity',C.ev('not ok and again==event and count(__ns.G().guildEvents)==1'))

# Actual standalone UI: approve, preview creation, confirm, repeat callback.
U=init(); U.ex('poll=__ns.SaveActivityPoll({title="UI fixture",slots={__now+7200,__now+10800},minutes=60,capacity=5}); SlashCmdList.EPUGUILD("polls"); EPUGuildActivityPolls.slots[1].choose:Click(); EPUGuildActivityPolls.confirm:Click()')
check('UI approval remains proposal only',U.ev('count(__ns.G().guildEvents)==0'))
U.ex('EPUGuildActivityPolls.finalize:Click()')
check('UI creation preview does not commit',U.ev('count(__ns.G().guildEvents)==0 and EPUGuildActivityPolls.confirm:IsShown()'))
U.ex('callback=EPUGuildActivityPolls.confirm:GetScript("OnClick"); callback(); callback()')
check('explicit confirm creates exactly one stored activity',U.ev('count(__ns.G().guildEvents)==1 and count(__ns.G().eventResponses)==0'))

U.ex('EPUGuildActivityPolls.finalize:Click()')
check('recorded activity button opens existing event details',U.ev('__ns.UI:IsShown() and count(__ns.G().guildEvents)==1'))

# Real paced transport, independent of direct merge fixtures above.
N=init(); M=init('Tyler Baker'); clients.update({N.name:N,M.name:M}); tick(120)
N.ex('poll=make(); event=__ns.CreateGuildEventFromPoll(poll,2)')
M.rt.globals()['poll']=N.ev('poll'); M.rt.globals()['event']=N.ev('event'); tick(30)
check('paced addon transport delivers one canonical activity',M.ev('__ns.G().guildEvents[event]~=nil and count(__ns.G().guildEvents)==1'))
check('paced transport keeps approval separate from signups',M.ev('__ns.ActivityPollDraft(poll).activityCreated and count(__ns.G().eventResponses)==0'))

# Local approval input is revalidated; no caller-supplied proof is trusted.
V=init(); V.ex('poll=make(); saved=cp(store().polls[poll])')
for change in ['p.created=__now+301','p.changedAt=__now+301','p.selected=__now+29*86400',
               'p.minutes=481','p.capacity=41','p.owner="Tyler Baker"','p.created=p.created-1','p.revision=3']:
    V.ex('store().polls[poll]=cp(saved); p=store().polls[poll]; '+change)
    check('local invalid approval rejected '+change,V.ev('(__ns.CreateGuildEventFromPoll(poll,p.revision))') is None)
V.ex('store().polls[poll]=cp(saved); store().conflicts[poll]=true')
check('known poll fork refuses creation',V.ev('(__ns.CreateGuildEventFromPoll(poll,2))') is None)

# Ordinary legacy events keep independent random IDs and organizer signups.
L=init(); L.ex('a=__ns.SaveGuildEvent({title="Legacy A",starts=__now+7200,minutes=60,slots=5}); b=__ns.SaveGuildEvent({title="Legacy B",starts=__now+7200,minutes=60,slots=5})')
check('legacy SaveGuildEvent creation remains independent',L.ev('a~=b and count(__ns.G().guildEvents)==2 and count(__ns.G().eventResponses)==2 and __ns.G().guildEvents[a].pollOrigin==nil'))
check('fixtures generated no Lua runtime errors',all((c.ev('__errors') or 0)==0 and c.ev('__ns.lastMessageError') is None for c in (A,B,C,D,F,R,U,L)))
print('Poll event identity checks:',check.failed,'failed')
sys.exit(bool(check.failed))
