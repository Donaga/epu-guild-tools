"""C11: real multi-client poll messages, ownership, replay/fork safety and UI."""
from simcore import *

A=Client('Chris Baker'); B=Client('Tyler Baker'); P=Client('Pip Baker')
clients.update({c.name:c for c in (A,B,P)}); tick(120)
for c in (A,B,P):
    c.ex("""
function __n(t) local n=0 for _ in pairs(t or {}) do n=n+1 end return n end
function __store() return __ns.cdb.activityPolls[__ns.GuildKey()] end
function __copy(t) return __ns.Deserialize(__ns.Serialize(t)) end
function __packet(id) return {schema=1,guild=__ns.GuildKey(),kind='poll',id=id,record=__copy(__store().polls[id])} end
__base=__now+7200
__events=__ns.Serialize(__ns.G().guildEvents); __responses=__ns.Serialize(__ns.G().eventResponses)
""")
poll=A.ev("(__ns.SaveActivityPoll({title='Synthetic availability poll',minutes=60,capacity=5,slots={__base,__base+3600,__base+7200}}))")
for c in (A,B,P): c.rt.globals()['poll']=poll
check('explicit creation returns owned poll ID',isinstance(poll,str) and poll.startswith('Chris Baker'))
tick(20)
check('real guild transport delivers separate v1 poll to two members',B.ev('__ns.ActivityPollView(poll).revision')==1 and P.ev('__ns.ActivityPollView(poll).revision')==1)
check('poll storage stays outside shared helper guild snapshot','Synthetic availability poll' not in A.ev('__ns.Serialize(__ns.G())'))
check('creator is not automatically signed up',A.ev('__events==__ns.Serialize(__ns.G().guildEvents) and __responses==__ns.Serialize(__ns.G().eventResponses)'))
B.ex('__ns.VoteActivityPoll(poll,1,{[__base]="yes",[__base+3600]="maybe"})')
P.ex('__ns.VoteActivityPoll(poll,1,{[__base]="yes",[__base+7200]="no"})')
tick(20)
check('simultaneous different voters both count',A.ev('__ns.ActivityPollView(poll).counts[__base].yes')==2)
check('maybe and no stay distinct',A.ev('__ns.ActivityPollView(poll).counts[__base+3600].maybe')==1 and A.ev('__ns.ActivityPollView(poll).counts[__base+7200].no')==1)
B.ex('__ns.VoteActivityPoll(poll,1,{[__base]="no"})');tick(15)
check('vote revision replaces rather than double counts',A.ev('__ns.ActivityPollView(poll).counts[__base].yes')==1 and A.ev('__ns.ActivityPollView(poll).counts[__base].no')==1)
check('withdrawn choices disappear',A.ev('__ns.ActivityPollView(poll).counts[__base+3600].maybe')==0)
check('voting never authors event response',A.ev('__responses==__ns.Serialize(__ns.G().eventResponses)'))
A.ex('__open=__packet(poll)')
check('duplicate poll replay is a no-op',A.ev('__ns.MergeActivityPoll("Chris Baker",__open,"GUILD")') is False and not A.ev('__ns.ActivityPollView(poll).conflict'))
A.ex('__bad=__copy(__open); __bad.record.title="forged"; __bad.record.revision=2; __bad.record.generation=2')
check('member cannot rewrite organizer even with higher revision',A.ev('__ns.MergeActivityPoll("Tyler Baker",__bad,"GUILD")') is False)
check('trusted officer cannot relay another owner record',B.ev('__ns.MergeActivityPoll("Chris Baker",{schema=1,guild=__ns.GuildKey(),kind="vote",id=poll.."\\030Pip Baker",record={who="Pip Baker",poll=poll,generation=1,sequence=50,changedAt=__now,choices={[__base]="yes"}}},"GUILD")') is False)
for alteration in ['__bad.schema=2','__bad.guild="OtherGuild"','__bad.record.owner="Outsider"','__bad.record.slots={__base,__base}','__bad.record.revision=0/0','__bad.record.changedAt=__now+301','__bad.record.title="bad|link"']:
    A.ex('__bad=__copy(__open); '+alteration)
    check('malformed/foreign packet rejected '+alteration,A.ev('__ns.MergeActivityPoll("Chris Baker",__bad,"GUILD")') is False)
check('whisper channel cannot inject polls',A.ev('__ns.MergeActivityPoll("Chris Baker",__open,"WHISPER")') is False)
check('unknown schema does not throw on malformed payload',A.ev('__ns.MergeActivityPoll("Chris Baker",true,"GUILD")') is False)
B.ex('__draft,__why=__ns.ApproveActivityPollDraft(poll,1,__base)')
check('another organizer cannot approve',B.ev('__draft') is None)
A.ex('__ns.SaveActivityPoll({title="Revised poll",minutes=90,capacity=5,slots={__base,__base+7200}},poll,1)');tick(15)
check('organizer edit advances generation and invalidates prior votes',B.ev('__ns.ActivityPollView(poll).generation')==2 and B.ev('__ns.ActivityPollView(poll).counts[__base].yes')==0)
B.ex('__ok,__why=__ns.VoteActivityPoll(poll,1,{[__base]="yes"})')
check('stale vote UI revision rejected',B.ev('__ok') is None)
A.ex('__draft,__why=__ns.ApproveActivityPollDraft(poll,1,__base)')
check('stale approval preview rejected',A.ev('__draft') is None)
A.ex('__draft,__why=__ns.ApproveActivityPollDraft(poll,2,__base+1)')
check('non-proposed instant rejected',A.ev('__draft') is None)
A.ex('__draft=__ns.ApproveActivityPollDraft(poll,2,__base); __approved=__packet(poll); __again=__ns.ApproveActivityPollDraft(poll,2,__base)')
tick(15)
check('approval yields stable proposal-only ID',A.ev('__draft.id==__again.id and __draft.activityCreated==false and __draft.state=="proposal_only"'))
check('approved draft synced without creating activity',B.ev('__ns.ActivityPollDraft(poll).starts')==A.ev('__base') and B.ev('__n(__ns.G().guildEvents)')==0)
A.ex('__bad=__copy(__open); __bad.record.revision=2; __bad.record.generation=2')
check('stale open replay cannot resurrect approved poll',A.ev('__ns.MergeActivityPoll("Chris Baker",__bad,"GUILD")') is False and A.ev('__ns.ActivityPollView(poll).status')=='approved')
B.ex('__ok=__ns.VoteActivityPoll(poll,3,{[__base]="yes"})')
check('approved poll rejects late votes',B.ev('__ok') is None)
A.ex('__other=__ns.ApproveActivityPollDraft(poll,3,__base+7200)')
check('duplicate approval cannot select a second time',A.ev('__other') is None)
A.ex('__bad=__copy(__approved); __bad.record.selected=__base+7200; __ns.MergeActivityPoll("Chris Baker",__bad,"GUILD")')
check('same revision divergent finalization quarantines draft',A.ev('__ns.ActivityPollView(poll).conflict') and A.ev('(__ns.ActivityPollDraft(poll))') is None)
B.ex('__bad=__packet(poll); __bad.record.revision=4; __bad.record.selected=__base+7200; __ns.MergeActivityPoll("Chris Baker",__bad,"GUILD")')
check('higher revision divergent finalization also quarantines draft',B.ev('__ns.ActivityPollView(poll).conflict'))
# Approved snapshot may arrive before creation; no event side effect either way.
D=Client('Newbie Stone'); D.rt.globals()['poll']=poll
D.rt.globals()['__wire']=A.ev('__ns.Serialize(__approved)')
D.ex('__ns.MergeActivityPoll("Chris Baker",__ns.Deserialize(__wire),"GUILD")')
check('late join can receive terminal snapshot directly',D.ev('__ns.ActivityPollView(poll).status')=='approved')
check('terminal snapshot never calls event creation',D.ev('(function() local n=0 for _ in pairs(__ns.G().guildEvents) do n=n+1 end return n end)()')==0)
# More scenarios on a fresh open poll.
A.ex('__second=__ns.SaveActivityPoll({title="Second poll",minutes=60,capacity=5,slots={__base,__base+3600}})')
second=A.ev('__second')
for c in (A,B,P): c.rt.globals()['second']=second
tick(15)
B.ex('__ns.VoteActivityPoll(second,1,{[__base]="yes"}); __v=__copy(__store().votes[second.."\\030"..__ns.me])');tick(15)
A.rt.globals()['__voteWire']=B.ev('__ns.Serialize(__v)')
A.ex('__v=__ns.Deserialize(__voteWire); __v.choices[__base]="no"; __ns.MergeActivityPoll("Tyler Baker",{schema=1,guild=__ns.GuildKey(),kind="vote",id=second.."\\030Tyler Baker",record=__v},"GUILD")')
check('same sequence vote fork excludes ambiguous ballot',A.ev('__ns.ActivityPollView(second).counts[__base].yes')==0 and A.ev('__ns.ActivityPollView(second).counts[__base].no')==0)
B.ex('__ns.VoteActivityPoll(second,1,{[__base]="maybe"})');tick(15)
check('explicit newer voter choice resolves ballot fork',A.ev('__ns.ActivityPollView(second).counts[__base].maybe')==1)
A.ex('__copyView=__ns.ActivityPollView(second); __copyView.slots[1]=1; __copyView.counts[__base].yes=999')
check('returned view is detached',A.ev('__ns.ActivityPollView(second).slots[1]')==A.ev('__base'))
A.ex('__before=__n(__out); __ns.ActivityPollList(); __ns.ActivityPollView(second)')
check('inspection does not send messages',A.ev('__n(__out)==__before'))
# Real standalone window and callbacks; no shared main-page edits.
A.ex("SlashCmdList.EPUGUILD('polls')")
check('explicit slash opens independent window',A.ev('EPUGuildActivityPolls:IsShown()'))
# Direct references are intentional UI fixture access, not alternate implementation.
A.ex('EPUGuildActivityPolls.slots[1].choose:GetScript("OnClick")()')
check('choose time requires separate explicit approval',A.ev('EPUGuildActivityPolls.confirm:IsShown()') and A.ev('__ns.ActivityPollView(second).status')=='open')
A.ex('__staleConfirm=EPUGuildActivityPolls.confirm:GetScript("OnClick"); __ns.CancelActivityPoll(second,1); __staleConfirm()')
check('refresh/cancel invalidates stale confirmation',A.ev('__ns.ActivityPollView(second).status')=='cancelled')
# Actual create form: review changed input, DST ambiguity, then explicit sharing.
A.ex("""
EPUGuildActivityPolls.create:Click()
local f=EPUGuildActivityPolls.new
f.title:SetText('Window poll'); f.times[1]:SetText(date('%Y-%m-%d %H:%M',__base+10800)); f.times[2]:SetText(date('%Y-%m-%d %H:%M',__base+14400))
f.review:Click(); f.title:SetText('Changed after review'); f.share:Click()
""")
check('changed form cannot share an old preview', 'Form changed' in A.ev('EPUGuildActivityPolls.message:GetText()'))
A.ex("EPUGuildActivityPolls.new.review:Click(); EPUGuildActivityPolls.new.share:Click()")
check('real form creates shared poll only after review',A.ev('__ns.ActivityPollList()[1].title')=='Changed after review')
A.ex("""
EPUGuildActivityPolls.slots[1].choose:Click(); EPUGuildActivityPolls.confirm:Click()
__windowPoll=__ns.ActivityPollList()[1].id
""")
check('actual approval button produces proposal only',A.ev('__ns.ActivityPollDraft(__windowPoll).state')=='proposal_only' and A.ev('__n(__ns.G().guildEvents)')==0)
A.ex("""
EPUGuildActivityPolls.create:Click(); __parse=__ns.ParseEventLocal
__ns.ParseEventLocal=function(value,occurrence) if occurrence=='later' then return __base+18000 end end
EPUGuildActivityPolls.new.review:Click()
""")
check('ambiguous local time needs explicit occurrence', 'ambiguous' in A.ev('EPUGuildActivityPolls.message:GetText()'))
A.ex('__ns.ParseEventLocal=__parse')
# Queue rejection is preserved locally and reported; no fabricated receipt.
A.ex("""
__send=__ns.Send; __ns.Send=function() return false end
__refused,__reason=__ns.SaveActivityPoll({title='Queue refusal',minutes=60,capacity=5,slots={__base,__base+3600}})
__sent,__rejected=__ns.ShareOwnActivityPolls(); __ns.Send=__send
""")
check('queue rejection keeps local poll and explicit retry message',A.ev('__refused') is not None and 'queue refused' in A.ev('__reason'))
check('explicit sharing counts refused sends separately',A.ev('__sent')==0 and A.ev('__rejected')>0)
# Reload-style reconstruction uses only character-scoped persistence.
A.ex('__savedPolls=__ns.Serialize(__ns.cdb.activityPolls); __ns.cdb.activityPolls=__ns.Deserialize(__savedPolls)')
check('approved proposal survives saved-state reconstruction',A.ev('__ns.ActivityPollDraft(__windowPoll).id') is not None)
A.ex('__draftStart=__ns.ActivityPollDraft(__windowPoll).starts; __now=__draftStart')
check('expired approved proposal cannot be handed off',A.ev('(__ns.ActivityPollDraft(__windowPoll))') is None)
check('UI and transport generated no runtime errors',all((c.ev('__errors') or 0)==0 and c.ev('__ns.lastMessageError') is None for c in (A,B,P,D)))
print('Activity poll checks:',check.failed,'failed')
sys.exit(bool(check.failed))
