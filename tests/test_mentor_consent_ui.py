"""C10 stale callbacks, reload withdrawal and bounded UI remain consent-safe."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients[A.name]=A;clients[B.name]=B;tick(2)
for c in (A,B):
 c.ex('''
 UnitClass=function() return 'Warrior','WARRIOR' end
 __chat=0;__invite=0;SendChatMessage=function() __chat=__chat+1 end;GuildInvite=function() __invite=__invite+1 end
 ChatFrame_SendTell=function(who) __prepared=who end
 function __choose(label)
  for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()==label then b:Click();return true end end return false
 end
 local send=__ns.SendEphemeral
 __ns.SendEphemeral=function(kind,data,...) if kind=='M' and not data.q then __packet=__ns.Deserialize(__ns.Serialize(data)) end;return send(kind,data,...) end
 ''')
A.ex("__ns.SetMentorProfile({mode='m',class='WARRIOR',minutes=60})")
B.ex("__ns.SetMentorProfile({mode='l',class='WARRIOR',minutes=60})")
assert tick_until(lambda:A.ev('#__ns.MentorMatches()')==1,timeout=30)
A.ex("SlashCmdList.EPUGUILD('mentors');__opened=__choose('Prepare whisper')")
check('actual mentor suggestion prepares contact without sending',A.ev('__opened and __prepared=="Tyler Baker" and __chat==0 and __invite==0'))
A.ex("__oldButton=nil;for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()=='Prepare whisper' then __oldButton=b:GetScript('OnClick');break end end;__oldContext=__ns.MentorMatches()[1].context")
B.ex('__old=__ns.Deserialize(__ns.Serialize(__packet));__ns.StopMentoring()')
assert tick_until(lambda:A.ev('__ns.MentorProfile("Tyler Baker").off'),timeout=30)
A.ex('__prepared=nil;__oldButton()')
check('actual stale UI callback cannot contact a withdrawn person',A.ev('__prepared==nil and __chat==0'))
A.ex("__own=__ns.MentorOwnerContext();__ns.SetMentorProfile({mode='m',class='WARRIOR',minutes=60});__staleSave=__ns.SetMentorProfile({mode='l',class='MAGE',minutes=60},__own)")
check('stale own-profile context cannot silently replace newer consent',A.ev('not __staleSave and __ns.MentorProfile(__ns.me).mode=="m"'))
B.ex("__ns.SetMentorProfile({mode='l',profession=164,minutes=60})")
A.ex("__ns.SetMentorProfile({mode='m',profession=164,minutes=60})")
assert tick_until(lambda:A.ev('#__ns.MentorMatches()')==1,timeout=30)
A.ex('__row=__ns.MentorMatches()[1]')
check('absent class/language stay unknown while explicit profession can match','Class topic unspecified' in A.ev('table.concat(__row.unknown,"|")') and 'language unknown' in A.ev('table.concat(__row.unknown,"|")'))
B.ex('__conflict=__ns.Deserialize(__ns.Serialize(__packet));__conflict.m="m"')
A.rt.globals().conflict=A.rt.eval('function(s) return __ns.Deserialize(s) end')(B.ev('__ns.Serialize(__conflict)'))
A.ex('__ns.comm.M("Tyler Baker",conflict,"GUILD")')
check('conflicting same-revision advertisement cannot rewrite or retain active consent',A.ev('__ns.MentorProfile("Tyler Baker").mode=="l" and __ns.MentorProfile("Tyler Baker").conflict and #__ns.MentorMatches()==0'))
B.ex("__ns.SetMentorProfile({mode='l',profession=164,minutes=60})")
assert tick_until(lambda:A.ev('#__ns.MentorMatches()')==1,timeout=30)
A.ex('__row=__ns.MentorMatches()[1]')
A.ex('__ns.roster["Tyler Baker"].online=false;__prepared=nil;__contact=__ns.PrepareMentorContact("Tyler Baker",__row.context)')
check('offline roster state blocks contact even with a recent advertisement',A.ev('not __contact and __prepared==nil'))
A.ex('__ns.roster["Tyler Baker"].online=true;__muted=__ns.MuteMentor("Tyler Baker",1,__row.context);__until=__ns.MentorMutes()[1].untilAt')
check('timed hide revalidates current pair context',A.ev('__muted and #__ns.MentorMatches()==0'))
tick(61)
check('private timed hide expires without a public message',A.ev('#__ns.MentorMutes()==0 and #__ns.MentorMatches()==1 and __chat==0'))
A.ex('''
__ns.UI:OpenDetails('mentorprofile','own')
__ns.UI.details.pools.box[1]:SetText('')
__failedForm=__choose('Publish opt-in')
''')
check('blank availability input cannot silently publish defaults',A.ev('__failedForm and __ns.UI.details.kind=="mentorprofile"'))
A.ex("__ns.UI.details.pools.box[1]:SetText('0');__ns.UI.details.pools.box[2]:SetText('45');__published=__choose('Publish opt-in')")
check('actual form publishes an explicit opt-in and opens suggestions',A.ev('__published and __ns.UI.details.kind=="mentors" and __ns.MentorProfile(__ns.me).active'))
# A fresh client has no live consent even when its old revision is retained.
old_time=B.ev('__now');old_sequence=B.ev('__ns.CommunityState().mentorSequence')
R=Client('Tyler Baker');R.ex('__advance('+str(old_time-R.ev('__now'))+')');clients[B.name]=R
R.ex('__ns.CommunityState().mentorSequence='+str(old_sequence)+';__fire("PLAYER_LOGIN")')
check('reload keeps only the private revision, not renewed opt-in',R.ev('__ns.MentorProfile(__ns.me)') is None)
old_serialized=B.ev('__ns.Serialize(__packet)')
R.rt.globals().old=R.rt.eval('function(s) return __ns.Deserialize(s) end')(old_serialized)
R.ex('__ns.comm.M(__ns.me,old,"GUILD")')
check('self-echo of an old packet cannot opt a reloaded client back in',R.ev('__ns.MentorProfile(__ns.me)') is None)
tick(4)
assert tick_until(lambda:A.ev('__ns.MentorProfile("Tyler Baker").off'),timeout=30)
check('reload withdrawal is newer than the prior public declaration',R.ev('__ns.MentorProfile(__ns.me).off and __ns.CommunityState().mentorSequence>'+str(old_sequence)))
# A new explicit choice made before delayed withdrawal must win.
old_time=R.ev('__now');seq=R.ev('__ns.CommunityState().mentorSequence')
S=Client('Tyler Baker');S.ex('__advance('+str(old_time-S.ev('__now'))+')');clients[R.name]=S
S.ex('__ns.CommunityState().mentorSequence='+str(seq)+';__fire("PLAYER_LOGIN");__ns.SetMentorProfile({mode="l",profession=164,minutes=60})')
tick(4)
check('delayed reload cleanup cannot cancel a new explicit opt-in',S.ev('__ns.MentorProfile(__ns.me).active and not __ns.MentorProfile(__ns.me).off'))
# Bounded matching/pool fixture uses authenticated current-roster owners only.
P=Client('Chris Stone');clients.clear();clients[P.name]=P
P.ex('''
__ns.SetMentorProfile({mode='m',class='WARRIOR',minutes=60})
for i=1,1100 do
 local who=string.format('Learner%04d Test',i);__ns.roster[who]={online=true,level=20,rankName='Member',rank=3}
 __ns.comm.M(who,{v=1,g=__ns.GuildKey(),o=false,m='l',b=__ns.Now(),s=__ns.Now(),e=__ns.Now()+3600,t=__ns.Now(),c='WARRIOR'},'GUILD')
end
__rows,__total=__ns.MentorMatches()
SlashCmdList.EPUGUILD('mentors')
function __click(label) for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()==label then b:Click();return end end end
for i=1,12 do __click('Next');__click('Previous') end
''')
check('profile registry and suggestion scan are bounded',P.ev('#__rows==50 and __total==999'))
check('paged suggestions reuse the existing widget pool',P.ev('#__ns.UI.details.pools.btn<=60 and #__ns.UI.details.pools.text<=70'))
P.ex('__ctx=__rows[1].context;__other=__rows[2].who;__cross=__ns.PrepareMentorContact(__other,__ctx)')
check('pair context cannot be replayed against an identical different participant',P.ev('not __cross'))
P.ex('__before=__ns.MentorProfile(__ns.me).expires;__advance(3601)')
check('planned availability expires without automatic renewal',P.ev('__ns.MentorProfile(__ns.me).expires==__before and not __ns.MentorProfile(__ns.me).active and #__ns.MentorMatches()==0'))
check('UI/ownership/reload tests produce no runtime errors',(A.ev('__errors') or 0)==0 and (R.ev('__errors') or 0)==0 and (S.ev('__errors') or 0)==0 and (P.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
