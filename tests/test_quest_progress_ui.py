"""Quest evidence UI reads sources explicitly and preserves action boundaries."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(2)
A.ex(r"""
__attuneReads=0;__wire=0;__action=0
__ns.Send=function() __wire=__wire+1 end;__ns.SendEphemeral=__ns.Send
SendChatMessage=function()__action=__action+1 end;GuildInvite=SendChatMessage;SendMail=SendChatMessage
local g=__ns.G();g.levelingProgress=g.levelingProgress or {};g.levelingProgress[__ns.me]={done={fixture=true},t=42}
__ns.ReadAttuneProgress=function()
 __attuneReads=__attuneReads+1;return {state='available',version='16001-51',character=__ns.me,readAt=1000,chains={{id=1,name='Fixture chain',percent=100,completedSteps=2,totalSteps=2}}}
end
__ns.GetQuestEvidenceStatus=function()return {status='observing',version='12.19.1'}end
__ns.GetQuestEvidenceRows=function()return {{id=123,title='Fixture quest',state='reported',source='questie_report',providerReported=true,reason='provider_turn_in_not_native'}}end
__ns.GetQuestEvidence=function(id)return {id=id,title='Quest '..id,state='not_flagged',source='native_query',reason='not_flagged_not_overall_readiness'}end
function __qText()local out={}for _,w in ipairs(EPUGuildQuestProgress.pool.used)do if w.GetText then out[#out+1]=w:GetText()end end;return table.concat(out,' / ')end
function __qButton(label)for _,w in ipairs(EPUGuildQuestProgress.pool.used)do if w.text and w.text:GetText()==label and w:GetScript('OnClick')then return w end end end
function __qClick(label)local b=__qButton(label);assert(b,label);b:Click()end
SlashCmdList.EPUGUILD('questprogress')
""")
check('discoverable slash opens independent quest evidence window',A.ev('EPUGuildQuestProgress:IsShown()'))
check('opening never reads optional Attune progress',A.ev('__attuneReads==0'))
check('Questie source is labeled without native proof',A.ev('__qText():find("Questie%-reported turn%-in")~=nil'))
A.ex('__qClick("Read Attune progress")')
check('explicit click captures optional snapshot once',A.ev('__attuneReads==1 and __qText():find("100%% reported")~=nil'))
check('snapshot warns about inferred records and unknown age',A.ev('__qText():find("underlying record age unknown",1,true)~=nil and __qText():find("not game-confirmed",1,true)~=nil'))
A.ex('__qClick("Refresh evidence")')
check('refresh keeps snapshot without re-reading provider',A.ev('__attuneReads==1'))
A.ex('EPUGuildQuestProgress.questInput:SetText("456"); EPUGuildQuestProgress.questInput:GetScript("OnTextChanged")(EPUGuildQuestProgress.questInput);__qClick("Check quest ID")')
check('selected numeric quest queries native evidence distinctly',A.ev('__qText():find("Not flagged complete",1,true)~=nil'))
A.ex('EPUGuildQuestProgress.questInput:SetText("invalid");EPUGuildQuestProgress.questInput:GetScript("OnTextChanged")(EPUGuildQuestProgress.questInput);__qClick("Check quest ID")')
check('malformed IDs show validation without action',A.ev('__qText():find("Enter a numeric quest ID",1,true)~=nil'))
A.ex('__stale=__qButton("Read Attune progress");__ns.me="Tyler Baker";__ns.cdb={};__stale:Click()')
check('stale character control clears snapshot instead of reading it',A.ev('__attuneReads==1 and __qText():find("Fixture chain",1,true)==nil'))
A.ex('__qClick("Read Attune progress");EPUGuildQuestProgress:Hide();EPUGuildQuestProgress:GetScript("OnHide")(EPUGuildQuestProgress);__ns.OpenQuestProgress()')
check('hide clears personal snapshot',A.ev('__attuneReads==2 and __qText():find("Fixture chain",1,true)==nil'))
check('view sends no messages or protected actions',A.ev('__wire==0 and __action==0'))
check('manual readiness was never altered',A.ev('__ns.G().levelingProgress["Chris Baker"].done.fixture==true and __ns.G().levelingProgress["Chris Baker"].t==42'))
A.ex('__ns.ReadAttuneProgress=function()return {state="unknown",reason="unsupported_version"}end;__qClick("Read Attune progress")')
check('unsupported optional source visibly remains unavailable',A.ev('__qText():find("unsupported_version",1,true)~=nil'))
A.ex('SlashCmdList.EPUGUILD("readiness")')
check('readiness alias opens evidence without changing legacy dungeon action',A.ev('EPUGuildQuestProgress:IsShown()'))
# Real repeated provider caveats should not bury the chain list. Ambiguous
# chain warnings and unknown custom reasons must stay visible.
A.ex(r"""
__ns.me='Chris Baker';__ns.cdb={}
__ns.ReadAttuneProgress=function()
 local caution='Fixture provider caution.'
 local rows={}
 for i=1,17 do rows[i]={id=i,name='Readable chain '..i,percent=50,completedSteps=1,totalSteps=2,reason=caution..' Counts are stored non-spacer/non-follow-up marks, not the provider percentage denominator.'} end
 rows[2].completedSteps=nil;rows[2].totalSteps=nil;rows[2].reason=caution..' Step counts are unavailable because this chain has duplicate step identities; no definition was selected.'
 rows[3].reason='A separate chain-specific warning.'
 return {state='available',version='16001-51',character=__ns.me,readAt=1000,caution=caution,chains=rows}
end
__ns.OpenQuestProgress();__qClick('Read Attune progress')
function __occurrences(needle) local text=__qText();local n=0;local pos=1;while true do local a,b=text:find(needle,pos,true);if not a then return n end;n=n+1;pos=b+1 end end
""")
check('shared provider warning appears once instead of on every chain',A.ev('__occurrences("Fixture provider caution.")==1'))
check('stored-mark interpretation appears once per page',A.ev('__occurrences("Counts are stored non-spacer/non-follow-up marks")==1'))
check('ambiguous chain warning survives deduplication',A.ev('__qText():find("duplicate step identities",1,true)~=nil'))
check('unrecognized chain-specific warning survives deduplication',A.ev('__qText():find("A separate chain-specific warning.",1,true)~=nil'))
A.ex('__qClick("Next chains")')
check('next page retains its warning and correct chain without previous-page warning leakage',A.ev('__occurrences("Fixture provider caution.")==1 and __qText():find("Readable chain 17",1,true)~=nil and __qText():find("duplicate step identities",1,true)==nil'))
A.ex(r"""
local prior=__ns.ReadAttuneProgress
__ns.ReadAttuneProgress=function() local result=prior();result.chains[1].reason='FIXTURE_UNREADABLE';return result end
local readable=__ns.IsReadableString
__ns.IsReadableString=function(value) if value=='FIXTURE_UNREADABLE' then return false end;return readable(value) end
__qClick('Read Attune progress')
""")
check('unreadable chain warning remains unavailable without exposing its value',A.ev('__qText():find("Unavailable",1,true)~=nil and __qText():find("FIXTURE_UNREADABLE",1,true)==nil'))
print('Quest progress UI:',check.failed,'failed')
sys.exit(1 if check.failed else 0)
