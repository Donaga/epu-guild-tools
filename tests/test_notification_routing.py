"""Actual notification routing deduplicates cross-feature revisions and explains suppression."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(1)
A.ex('''
local s=__ns.CommunityState();s.mode='instant';s.categories={};s.muted={};s.inbox={};s.seen={}
__log={};__sends=0;__ns.Send=function() __sends=__sends+1 end
__ns.Notify('Event update','first',nil,{category='events',kind='event',key='event42',revision=101})
__ns.Notify('Another event source','duplicate',nil,{category='activities',kind='event',key='event42',revision=101})
''')
check('one event revision produces only one actionable alert across categories',A.ev('#__log')==1)
check('cross-source suppression records an explanation',A.ev('__ns.NotificationRoutingHistory()[1].reason')=='duplicate')
A.ex("__ns.Notify('Revised event','second',nil,{category='events',kind='event',key='event42',revision=102}); __ns.Notify('Stale source retry','old',nil,{category='activities',kind='event',key='event42',revision=101})")
check('older revision retries cannot re-alert after a newer revision',A.ev('#__log')==2)
A.ex("""__ns.G().guildEvents.event42={who='Tyler Baker',status='scheduled',starts=__now+600,ends=__now+4200,title='Actual event'}
__ns.CommunityState().followed[__ns.PersonalToken('event','event42')]=true
__ns.Notify('Reminder','soon',nil,{category='reminders',kind='event',key='event42',revision='reminder:'..__ns.G().guildEvents.event42.starts})""")
check('a distinct reminder revision is not lost to update deduplication',A.ev('#__log')==3)
A.ex('''
local s=__ns.CommunityState();s.mode='digest';s.inbox={}
__ns.Notify('digest event','one',nil,{category='events',kind='event',key='digest42',revision=1})
__ns.Notify('digest duplicate','two',nil,{category='activities',kind='event',key='digest42',revision=1})
''')
check('digest also retains one copy across feature categories',A.ev('(function() local n=0 for _ in pairs(__ns.CommunityState().inbox) do n=n+1 end return n end)()')==1)
A.ex('''
local s=__ns.CommunityState();s.mode='instant';s.categories.events='off'
__ns.Notify('muted category','not shown',nil,{category='events',kind='event',key='category42',revision=1})
s.categories.activities='instant'
__ns.Notify('eligible source','shown',nil,{category='activities',kind='event',key='category42',revision=1})
''')
check('an Off category cannot consume another eligible source revision',A.ev('__log[#__log]:find("eligible source",1,true)~=nil'))
A.ex("__ns.MuteUpdates('event','post42',true);__before=#__log;__ns.Notify('SECRET muted content','do not display',nil,{category='events',kind='event',key='post42',revision=1})")
check('post-muted content is never delivered',A.ev('#__log==__before and __ns.NotificationRoutingHistory()[1].reason=="post-muted"'))
A.ex('''
local s=__ns.CommunityState();s.categories={};s.mode='off'
__off=__ns.NotificationPolicyDetails('events')
s.mode='digest';s.categories.events='instant';__digest=__ns.NotificationPolicyDetails('events')
s.mode='instant';s.categories.events='off';__category=__ns.NotificationPolicyDetails('events')
''')
check('explanation matches global and category precedence',A.ev('__off.reason=="global-off" and __digest.reason=="global-digest" and __category.reason=="category-off"'))
A.ex('''
local s=__ns.CommunityState();s.categories={};s.mode='instant'
__date=date;date=function(fmt,t) if fmt=='%H:%M' then return '23:30' end return __date(fmt,t) end
__ns.SetQuietHours('22:00','07:00');__before=#__log
__ns.Notify('quiet event','collect',nil,{category='events',kind='event',key='quiet42',revision=1})
''')
check('actual quiet-hours delivery routes to digest with reason',A.ev('#__log==__before and __ns.NotificationRoutingHistory()[1].reason=="quiet-hours"'))
A.ex("__ns.SetQuietHours('','');date=__date;__ns.personalCatchingUp=true;__catch=__ns.NotificationPolicyDetails('events');__ns.personalCatchingUp=nil")
check('historical catch-up has its own routing reason',A.ev('__catch.reason')=='catch-up')
A.ex('''
local s=__ns.CommunityState();s.mode={bad=true};s.categories=true;s.muted=true
__malformed=__ns.NotificationPolicyDetails('events');s.categories={};s.muted={};s.mode='instant'
''')
check('malformed policy preferences fall back safely',A.ev('__malformed.policy')=='instant')
A.ex('''
local s=__ns.CommunityState();s.mode='digest';s.categories={events='instant'};s.quietStart='22:00';s.quietEnd='07:00';s.muted.keep=true
__ns.ApplyNotificationPreset('organiser');__preset=__ns.NotificationPolicyDetails('events')
''')
check('explicit organiser preset fulfills promised event instant and other digest routing',A.ev('__ns.CommunityState().mode=="instant" and __ns.CommunityState().categories.events=="instant" and __ns.CommunityState().categories.requests=="digest"'))
check('explicit preset preserves quiet hours and post mutes',A.ev('__ns.CommunityState().quietStart=="22:00" and __ns.CommunityState().muted.keep'))
A.ex('''
__ns.UI:Show();__ns.UI:OpenDetails('noticeform','all')
function __clickLabel(label)
 for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()==label then b:Click();return true end end
end
__opened=__clickLabel('Why alerts go here')
function __detailText()
 local out={} for _,t in ipairs(__ns.UI.details.pools.text) do if t:IsShown() then out[#out+1]=t:GetText() or '' end end return table.concat(out,' / ')
end
''')
check('why-routing explanation is reachable from actual notification UI',A.ev('__opened and __ns.UI.details.kind=="noticerouting"'))
check('explanation displays current categories and session audit',A.ev('__detailText():find("Current routing",1,true)~=nil and __detailText():find("Recent routing",1,true)~=nil'))
check('routing audit contains no title/body/key values','SECRET' not in A.ev('__ns.Serialize(__ns.NotificationRoutingHistory())') and 'event42' not in A.ev('__ns.Serialize(__ns.NotificationRoutingHistory())'))
A.ex('''
local history=__ns.NotificationRoutingHistory();history[1].reason='changed'
''')
check('audit readers cannot mutate recorded routing decisions',A.ev('__ns.NotificationRoutingHistory()[1].reason~="changed"'))
check('notification routing never performs guild actions',A.ev('__sends')==0)
B=Client('Tyler Baker');clients[B.name]=B;tick(1)
B.ex('''
__log={};local s=__ns.CommunityState();s.mode='instant';s.categories={};s.seen={};s.inbox={}
__ns.Notify('SECRET invite target','PRIVATE member detail',nil,{category='activities',kind='guildinvite',key='private42',revision=1})
''')
check('invite permission gate holds even if a producer uses another category',B.ev('#__log==0 and next(__ns.CommunityState().inbox)==nil and __ns.NotificationRoutingHistory()[1].reason=="invite-permission"'))
check('unauthorized invite audit never stores target or body','SECRET' not in B.ev('__ns.Serialize(__ns.NotificationRoutingHistory())') and 'private42' not in B.ev('__ns.Serialize(__ns.NotificationRoutingHistory())'))
A.ex("""
local s=__ns.CommunityState();s.mode='instant';s.quietStart=nil;s.quietEnd=nil;s.categories={};s.inbox={}
s.seen['events\\030event\\031legacy42']={revision='7',at=__now};__before=#__log
__ns.Notify('Legacy replay','hidden',nil,{category='activities',kind='event',key='legacy42',revision=7})
""")
check('legacy category-prefixed dedup survives cross-feature upgrade',A.ev('#__log==__before'))
A.ex("""
local s=__ns.CommunityState();s.mode='digest';s.categories.events='instant'
__fire('PLAYER_LOGIN')
""")
check('login does not silently migrate previously saved organiser-style settings',A.ev('__ns.CommunityState().mode=="digest" and __ns.CommunityState().categories.events=="instant"'))
A.ex("""
local s=__ns.CommunityState();s.mode='instant';s.categories={};s.inbox={}
__ns.DeferOverflowNotice('overflow','saved',nil,{category='events',kind='event',key='overflow42',revision=1,digest=false})
""")
check('overflow is always retained in digest with explicit routing reason',A.ev('__ns.NotificationRoutingHistory()[1].reason=="overflow" and __ns.CommunityState().inbox["events\\030event\\031overflow42"]~=nil'))
A.ex("""
local before=__ns.Serialize(__ns.CommunityState())
__ns.NotificationPolicyDetails('events');__ns.NotificationRoutingHistory()
__readonly=before==__ns.Serialize(__ns.CommunityState())
""")
check('reading policy and audit does not change existing preferences',A.ev('__readonly'))
A.ex("""
local s=__ns.CommunityState();s.mode='off'
for i=1,45 do __ns.Notify('private title','private body',nil,{category='events',kind='event',key='bounded'..i,revision=i}) end
""")
check('session routing history remains bounded without message contents',A.ev('#__ns.NotificationRoutingHistory()')==30 and 'private body' not in A.ev('__ns.Serialize(__ns.NotificationRoutingHistory())'))
A.ex("__ns.db.settings.notices=false;__ns.UI:OpenDetails('noticerouting','all')")
check('visible explanation distinguishes disabled popup switch',A.ev('__detailText():find("popup switch is Off",1,true)~=nil'))
B.ex("__ns.UI:Show();__ns.UI:OpenDetails('noticerouting','all')")
check('unauthorized routing UI renders without exposing invite content','SECRET' not in B.ev('(function() local out={} for _,t in ipairs(__ns.UI.details.pools.text) do if t:IsShown() then out[#out+1]=t:GetText() or "" end end return table.concat(out,"|") end)()'))
A.ex("""
__ns.db.settings.notices=true;local s=__ns.CommunityState();s.mode='instant';s.categories={};s.muted={};s.seen={}
__ns.Notify('handled event','one',nil,{category='events',kind='event',key='off42',revision=1})
__ns.MuteUpdates('event','off42',true)
__ns.Notify('handled event','must stay silent',nil,{category='events',kind='event',key='off42',revision=1})
""")
check('post mute reason stays primary for an already handled revision',A.ev('__ns.NotificationRoutingHistory()[1].reason')=='post-muted')
check('new routing produces no runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
