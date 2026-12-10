"""Composed M/p/v protocols retain distinct ownership and guild-bound delivery."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(120)
A.ex("""
__ns.G().requests={a={who='Tyler Baker',item=2589,qty=5,status='approved',t=__now-3,u=__now,by='Chris Baker'}}
__ns.ClaimDelivery('a');__claim=__ns.Deserialize(__ns.Serialize(__ns.G().deliveryClaimsV1.requests.a['Chris Baker']))
__ns.G().deliveryClaimsV1=nil
__accepted=__ns.MergeDeliveryClaim('Chris Baker',{v=1,guild='Other Guild - TestRealm',record=__claim},'GUILD')
""")
check('foreign guild claim cannot enter current guild store',A.ev('not __accepted and __ns.G().deliveryClaimsV1==nil'))
A.ex('__accepted=__ns.MergeDeliveryClaim("Chris Baker",{v=1,record=__claim},"GUILD")')
check('legacy unbound claim envelope fails closed',A.ev('not __accepted and __ns.G().deliveryClaimsV1==nil'))
A.ex('__accepted=__ns.MergeDeliveryClaim("Chris Baker",{v=1,guild=__ns.GuildKey(),record=__claim},"GUILD")')
check('current authenticated guild-bound claim remains accepted',A.ev('__accepted'))
A.ex('__send=__ns.Send;__sent=0;__ns.Send=function() __sent=__sent+1 end;__ns.comm.v("Epu Bank",{v=1,guild="Other Guild - TestRealm",query=true},"WHISPER");__ns.comm.v("Epu Bank",{v=1,query=true},"GUILD");__ns.Send=__send')
check('foreign and unbound queries cannot elicit claim details',A.ev('__sent')==0)
# Retained/chunked reliable queue traffic must not drain into a new guild.
Q=Client('Chris Baker');clients.clear();clients[Q.name]=Q;tick(120)
Q.ex("""
__ns.G().requests={a={who='Tyler Baker',item=2589,qty=5,status='approved',t=__now-3,u=__now,by='Chris Baker'}}
local send=__ns.Send;__ns.Send=function(kind,...) if kind=='v' then return send(kind,...) end end
__wire={};C_ChatInfo.SendAddonMessage=function(prefix,msg,channel,target) __wire[#__wire+1]={msg,channel,target};return Enum.SendAddonMessageResult.ChannelThrottle end
__ns.ClaimDelivery('a');__before=#__wire;__queued=__ns.QueueLength();__oldGuild=GetGuildInfo
GetGuildInfo=function() return 'Other Guild',__rankName,__rankIndex end
__advance(15)
""")
check('claim fixture exercised retained multi-part transmission',Q.ev('__before==1 and __queued>1'))
check('retained guild claim chunks are discarded on guild switch',Q.ev('#__wire==__before and __ns.QueueLength()==0'))
# Whisper replies use the same context guard, not only GUILD broadcasts.
Q.ex("""
GetGuildInfo=__oldGuild;__wire={};__ns.RefreshDeliveryClaims();__advance(70);__wire={}
__ns.comm.v('Epu Bank',{v=1,guild=__ns.GuildKey(),query=true},'WHISPER');__before=#__wire;__queued=__ns.QueueLength()
GetGuildInfo=function() return 'Other Guild',__rankName,__rankIndex end;__advance(70)
""")
check('foreign guild switch also discards queued private claim replies',Q.ev('#__wire==__before and __ns.QueueLength()==0'))
# Guard failures stay local and do not break unrelated reliable retries.
R=Client('Chris Baker');clients.clear();clients[R.name]=R;tick(120)
R.ex("""
__guardWire={};C_ChatInfo.SendAddonMessage=function(prefix,msg) __guardWire[#__guardWire+1]=msg end
__ns.Send('Z',{private='throwing guard'},nil,nil,function() error('PRIVATE GUARD') end)
__ns.Send('Z',{survives=true});__advance(3)
""")
check('throwing send guard fails closed without dropping unrelated traffic',R.ev('#__guardWire==1 and __guardWire[1]:find("survives",1,true)~=nil and __ns.QueueLength()==0'))
R.ex("__secret={};issecretvalue=function(v) return rawequal(v,__secret) end;__ns.Send('Z',{private='secret guard'},nil,nil,function() return __secret end);issecretvalue=nil")
check('secret guard result is never used as send permission',R.ev('#__guardWire==1 and __ns.QueueLength()==0'))
check('invalid send guard is rejected before enqueue',R.ev('__ns.Send("Z",{},nil,nil,true)==false'))
# Existing owner-authenticated protocols must keep their own guild boundaries.
A.ex("""
__base=__now+7200
__poll=__ns.SaveActivityPoll({title='Boundary poll',minutes=60,capacity=5,slots={__base,__base+3600}})
__ns.SetMentorProfile({mode='m',class='PALADIN',minutes=60})
__pollBefore=__ns.Canonical(__ns.ActivityPollView(__poll));__mentorBefore=__ns.MentorProfile(__ns.me).t
__bad={schema=1,guild='Other Guild - TestRealm',kind='poll',id=__poll,record={}}
__ok=__ns.MergeActivityPoll('Chris Baker',__bad,'GUILD')
__ns.comm.M('Tyler Baker',{v=1,g='Other Guild - TestRealm',o=true,t=__now+10},'GUILD')
""")
check('M p and v use three distinct registered owners',A.ev('type(__ns.comm.M)=="function" and type(__ns.comm.p)=="function" and type(__ns.comm.v)=="function" and __ns.comm.M~=__ns.comm.p and __ns.comm.p~=__ns.comm.v'))
check('foreign p packet cannot mutate current poll',A.ev('not __ok and __pollBefore==__ns.Canonical(__ns.ActivityPollView(__poll))'))
check('foreign M consent cannot create a counterpart',A.ev('__ns.MentorProfile("Tyler Baker")==nil and __ns.MentorProfile(__ns.me).t==__mentorBefore'))
# Mentor equal-revision consent forks must not depend on arrival order.
for reverse in (False,True):
    M=Client('Chris Baker');M.ex("__advance(120)")
    M.ex("__opt={v=1,g=__ns.GuildKey(),o=false,m='l',b=__now,s=__now,e=__now+3600,t=__now,c='PALADIN'};__off={v=1,g=__ns.GuildKey(),o=true,t=__now}")
    for packet in (['__off','__opt'] if reverse else ['__opt','__off']): M.ex("__ns.comm.M('Tyler Baker',"+packet+",'GUILD')")
    check('equal-revision withdrawal dominates either arrival order '+str(reverse),M.ev('__ns.MentorProfile("Tyler Baker").off'))
M=Client('Chris Baker');M.ex("__advance(120);__ns.SetMentorProfile({mode='m',class='PALADIN',minutes=60});__opt={v=1,g=__ns.GuildKey(),o=false,m='l',b=__now,s=__now,e=__now+3600,t=__now,c='PALADIN'};__ns.comm.M('Tyler Baker',__opt,'GUILD');__opt.c='MAGE';__ns.comm.M('Tyler Baker',__opt,'GUILD')")
check('divergent equal-revision active consent is excluded from matching',M.ev('not __ns.MentorProfile("Tyler Baker").active and #__ns.MentorMatches()==0'))
M.ex("__opt.t=__opt.t+1;__opt.c='PALADIN';__ns.comm.M('Tyler Baker',__opt,'GUILD')")
check('newer direct owner revision resolves mentor consent ambiguity',M.ev('__ns.MentorProfile("Tyler Baker").active and #__ns.MentorMatches()==1'))
check('review transport generated no runtime errors',(A.ev('__errors') or 0)==0 and (Q.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
