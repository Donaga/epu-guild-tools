"""Combined real callbacks: consent/character scopes, preparation routing and discovery."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(2)
A.ex("""
function cp(t)return __ns.Deserialize(__ns.Serialize(t))end
function button(label)
 for _,b in ipairs(__ns.UI.details.pools.btn)do if b:IsShown() and b.text:GetText()==label then return b end end
end
function count(t)local n=0 for _ in pairs(t or {})do n=n+1 end return n end
function event(id)
 __ns.G().guildEvents[id]={who='Tyler Baker',by='Tyler Baker',title='Synthetic dungeon',kind='dungeon',dungeon='gnomeregan',
 status='scheduled',starts=__now+600,ends=__now+1800,created=__now,t=__now,slots=5,minLevel=1,maxLevel=60,zone='',note=''}
 return __ns.G().guildEvents[id]
end
__ns.GetPlayerLevel=function()return 25 end;UnitLevel=function()return 25 end
UnitClass=function()return 'Warrior','WARRIOR' end
__baseCharacter=__ns.cdb
""")
# An unsubmitted real mentor form must not acquire another character's consent.
A.ex("SlashCmdList.EPUGUILD('mentors');button('My opt-in'):Click();oldPublish=button('Publish opt-in'):GetScript('OnClick');oldOwner=__ns.MentorOwnerContext();__ns.cdb=cp(__ns.cdb);__ns.me='Tyler Baker';oldPublish()")
check('stale mentor form cannot opt in another same-guild character',A.ev('__ns.MentorProfile(__ns.me)==nil'))
check('stale owner token rejects same-guild character switch',A.ev('(__ns.SetMentorProfile({mode="m",class="WARRIOR",minutes=60},oldOwner))') is False)
A.ex("__ns.me='Chris Baker';__ns.cdb=__baseCharacter;__ns.SetMentorProfile({mode='m',class='WARRIOR',minutes=60});savedOwner=__ns.MentorOwnerContext();__ns.cdb=cp(__ns.cdb)")
check('new character data scope does not restore prior live opt-in',A.ev('__ns.MentorProfile(__ns.me)==nil'))
check('old token cannot publish even when displayed name is unchanged',A.ev('(__ns.SetMentorProfile({mode="l",class="WARRIOR",minutes=60},savedOwner))') is False)
A.ex('__ns.cdb=__baseCharacter;ctx=__ns.MentorOwnerContext();__ns.CommunityState().mentorMutes={ ["Tyler Baker"]=__now+60 };untilAt=__now+60;__ns.cdb=cp(__ns.cdb)')
check('captured unhide cannot alter another character scope',A.ev('__ns.UnmuteMentor("Tyler Baker",untilAt,ctx)') is False and A.ev('__ns.CommunityState().mentorMutes["Tyler Baker"]==untilAt'))
A.ex('__ns.cdb=__baseCharacter;__ns.CommunityState().mentorSequence=__now;__fire("PLAYER_LOGIN");__ns.cdb=cp(__ns.cdb);__ns.me="Tyler Baker";__advance(3)')
check('delayed reload withdrawal belongs to original character',A.ev('__ns.MentorProfile(__ns.me)==nil'))
A.ex('__ns.me="Chris Baker";__ns.cdb=__baseCharacter')

# Poll review and voting callbacks bind the viewing character, not just guild/id.
A.ex("""
SlashCmdList.EPUGUILD('polls');EPUGuildActivityPolls.create:Click()
EPUGuildActivityPolls.new.title:SetText('Character scoped poll')
EPUGuildActivityPolls.new.times[1]:SetText(date('%Y-%m-%d %H:%M',__now+7200))
EPUGuildActivityPolls.new.times[2]:SetText(date('%Y-%m-%d %H:%M',__now+10800))
EPUGuildActivityPolls.new.review:Click();__ns.cdb=cp(__ns.cdb);__ns.me='Tyler Baker'
EPUGuildActivityPolls.new.share:Click()
""")
check('old poll preview cannot publish for new character',A.ev('#__ns.ActivityPollList()==0'))
A.ex("""
__ns.me='Chris Baker';__ns.cdb=__baseCharacter
poll=__ns.SaveActivityPoll({title='Vote context',slots={__now+7200,__now+10800},minutes=60,capacity=5})
SlashCmdList.EPUGUILD('polls');oldVote=EPUGuildActivityPolls.slots[1].votes[1]:GetScript('OnClick')
__ns.cdb=cp(__ns.cdb);__ns.me='Tyler Baker';oldVote()
""")
check('old poll vote callback cannot author new character ballot',A.ev('next(__ns.ActivityPollView(poll).mine)==nil'))
A.ex("""
__ns.me='Chris Baker';__ns.cdb=__baseCharacter;SlashCmdList.EPUGUILD('polls')
EPUGuildActivityPolls.slots[1].choose:Click();confirm=EPUGuildActivityPolls.confirm:GetScript('OnClick')
__ns.cdb=cp(__ns.cdb);confirm()
""")
check('old approval callback rejects changed character store',A.ev('__ns.ActivityPollView(poll).status')=='open')
A.ex('__ns.cdb=__baseCharacter;EPUGuildActivityPolls:Hide()')

# Actual reminder controls must not act on a new event time or another character.
A.ex("event('review');__ns.FollowUpdates('event','review',true);__ns.UI:Show();__ns.UI:OpenDetails('event','review');snooze=button('Snooze 5m'):GetScript('OnClick');e=__ns.G().guildEvents.review;e.starts=e.starts+60;e.ends=e.ends+60;snooze()")
check('stale reminder button cannot snooze a rescheduled event',A.ev('not (__ns.CommunityState().eventReminderSnoozes or {}).review'))
A.ex("__ns.UI:OpenDetails('event','review');button('Snooze 5m'):Click();cancel=button('Cancel snooze'):GetScript('OnClick');__ns.cdb=cp(__ns.cdb);cancel()")
check('old cancel snooze cannot clear another character state',A.ev('__ns.CommunityState().eventReminderSnoozes.review~=nil'))
A.ex('__ns.cdb=__baseCharacter')

# Preparation launcher uses owned event IDs, never catalogue dungeon IDs.
A.ex("""
__ns.G().guildEvents={};event('review')
__menu=__ns.OpenMenu;__ns.OpenMenu=function(parent,options,value,callback) menuOptions=options;menuPick=callback end
SlashCmdList.EPUGUILD('preparation')
""")
check('preparation command lists relevant event IDs',A.ev('#menuOptions==1 and menuOptions[1].value=="review"'))
A.ex('menuPick("review")')
check('preparation menu opens actual supported checklist',A.ev('__ns.UI.details.kind=="runprep" and __ns.UI.details.key=="review" and __ns.EventPreparation("review").supported'))
A.ex('SlashCmdList.EPUGUILD("preparation");__ns.G().guildEvents.review.status="cancelled";__ns.UI:OpenDetails("event","review");menuPick("review")')
check('cancelled event cannot use captured preparation selection',A.ev('__ns.UI.details.kind')=='event')
A.ex('event("review");SlashCmdList.EPUGUILD("preparation");__ns.cdb=cp(__ns.cdb);menuPick("review")')
check('preparation choice rejects changed character context',A.ev('__ns.UI.details.kind')=='event')
A.ex('__ns.cdb=__baseCharacter;__ns.G().guildEvents.review.minLevel=50;menuOptions=nil;result=__ns.ShowActivityPreparation()')
check('unrelated level range has no suggested preparation',A.ev('result==false and menuOptions==nil'))
A.ex('event("review");__ns.G().eventResponses["review\\030"..__ns.me]={who=__ns.me,event="review",state="declined",role="d",t=__now};menuOptions=nil;result=__ns.ShowActivityPreparation()')
check('explicit decline suppresses suggested preparation',A.ev('result==false and menuOptions==nil'))
A.ex('__ns.G().eventResponses={};__ns.roster["Tyler Baker"]=nil;menuOptions=nil;result=__ns.ShowActivityPreparation()')
check('departed organizer has no preparation suggestion',A.ev('result==false and menuOptions==nil'))
check('session planner excludes departed organizer events',A.ev('(function()for _,c in ipairs(__ns.CreateSessionPlan(20,true).cards)do if c.id=="event:review" then return false end end return true end)()'))
A.ex('__ns.roster["Tyler Baker"]={online=true,level=25,rank=3,rankName="Member"};__ns.G().eventResponses["review\\030"..__ns.me]={who=__ns.me,event="review",state="declined",role="d",t=__now}')
check('session planner excludes explicitly declined event',A.ev('(function()for _,c in ipairs(__ns.CreateSessionPlan(20,true).cards)do if c.id=="event:review" then return false end end return true end)()'))

# Discovery uses the actual pooled buttons and chained slash/extension handlers.
A.ex('__ns.G().eventResponses={};__ns.OpenMenu=__menu;__ns.UI:OpenDetails("event","review");before=__ns.Canonical(__ns.G());beforeOut=#__out')
for label in ['Availability polls','Plan a casual session','Mentors / learners','Choose activity preparation','Snooze 5m']:
    A.rt.globals()['label']=label
    check('event detail exposes '+label,A.ev('button(label)~=nil'))
A.ex('button("Availability polls"):Click()')
check('actual discovery opens poll window',A.ev('EPUGuildActivityPolls:IsShown()'))
A.ex('button("Plan a casual session"):Click()')
check('actual discovery opens session planner',A.ev('EPUGuildSessionPlan:IsShown()'))
A.ex('button("Mentors / learners"):Click()')
check('actual discovery opens consent screen without opt-in',A.ev('__ns.UI.details.kind')=='mentors')
check('navigation has no shared writes or outbound traffic',A.ev('before==__ns.Canonical(__ns.G()) and beforeOut==#__out'))
A.ex('SlashCmdList.EPUGUILD("sessionplan");SlashCmdList.EPUGUILD("polls");SlashCmdList.EPUGUILD("mentors");SlashCmdList.EPUGUILD("today")')
check('combined slash wrappers preserve existing and added commands',A.ev('EPUGuildToday:IsShown() and EPUGuildSessionPlan:IsShown() and EPUGuildActivityPolls:IsShown() and __ns.UI.details.kind=="mentors"'))
check('review paths produce no runtime errors',A.ev('__ns.lastMessageError') is None and (A.ev('__errors') or 0)==0)
print('Combined activity checks:',check.failed,'failed')
sys.exit(bool(check.failed))
