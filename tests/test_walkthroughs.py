"""A12 real-control walkthrough progress without automating workflow outcomes."""
from simcore import *
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(30)
for c in (A,B):c.ex('''
__ns.G().bank['Guild Bank']={v=__now,items={[2589]=40}}
function __guide(id) for _,row in ipairs(EPUGuildWalkthrough.rows) do if row.open.stepID==id then return row end end end
function __step(id) local report=__ns.WalkthroughReport();for _,r in ipairs(report and report.steps or {}) do if r.id==id then return r end end end
function __click(label) for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()==label then b:Click();return true end end return false end
function __requests() local n=0;for _ in pairs(__ns.G().requests) do n=n+1 end;return n end
''')
B.ex("__old=__ns.NewRequest(2589,1,'old private note');__before=__requests();__ns.ShowWalkthrough('request',{item=2589})")
check('request guide does not mistake pre-existing request for new creation',B.ev("__step('created').observed") is False)
B.ex("__ns.G().requests.late={who=__ns.me,item=2589,qty=1,status='pending',t=__now-600,u=__now-600};EPUGuildWalkthrough.refresh:Click()")
check('late-arriving old guild record is not treated as new submission',B.ev("__step('created').observed") is False)
B.ex("__guide('browse').open:Click()")
check('actual guide Open reaches real Bank item details',B.ev('__ns.UI.view')=='bank' and B.ev('__ns.UI.details.kind')=='item')
check('opening request guide creates no request',B.ev('__requests()==__before+1'))
B.ex("__guide('recipient').open:Click();__ns.UI.qtyBox:SetText('2');EPUGuildWalkthrough.refresh:Click()")
check('guide exposes actual composer and full default recipient',B.ev('__ns.UI.view')=='requests' and B.ev("__step('recipient').canAcknowledge") is True and 'Tyler Baker' in B.ev("__step('recipient').text"))
B.ex("__guide('recipient').review:Click();__reviewedReport=EPUGuildWalkthrough.report")
check('explicit recipient review advances only review step',B.ev("__step('recipient').observed") is True and B.ev("__step('created').observed") is False)
B.ex("__ns.MyChars=function() return {'Tyler Baker','Pip Baker'} end;__ns.UI.forBtn:Click();for _,r in ipairs(EPUGuildMenu.rows) do if r:IsShown() and r.value=='Pip Baker' then r:Click();break end end")
check('changed real recipient invalidates stale review callback',B.ev("__ns.AcknowledgeWalkthroughStep(__reviewedReport,'recipient')")[0] is False)
B.ex('EPUGuildWalkthrough.refresh:Click()')
check('recipient change revokes previous review state',B.ev("__step('recipient').observed") is False and 'Pip Baker' in B.ev("__step('recipient').text"))
B.ex("__guide('recipient').review:Click();__ns.UI.noteBox:SetText('new private request note');__ns.UI.action:Click();EPUGuildWalkthrough.refresh:Click()")
check('real Request button produces observed saved-request evidence',B.ev('__requests()==__before+2') and B.ev("__step('created').observed") is True)
check('request creation is not labelled delivery or instant sync proof','not delivery' in B.ev("__step('created').text"))
B.ex("__guide('status').open:Click();__newRequest=__ns.UI.details.key")
check('status action opens actual newly created request details',B.ev('__newRequest~=__old') and B.ev('__ns.G().requests[__newRequest].to')=='Pip Baker')
check('guide never copies private request notes',B.ev("(function() local r=__ns.WalkthroughReport();for _,s in ipairs(r.steps) do if s.text:find('private request note',1,true) then return false end end return true end)()"))
B.ex("__captured=EPUGuildWalkthrough.report;__ns.G().requests[__newRequest].status='cancelled'")
check('cancelled request revokes captured navigation',B.ev("__ns.OpenWalkthroughStep(__captured,'status')")[0] is False)
check('delivery guide is unavailable to ordinary member',B.ev("__ns.BeginWalkthrough('delivery')")[0] is None)
# The requested signup is created by another player, not by the guide.
event=A.ev("__ns.SaveGuildEvent({kind='fishing',title='Fishing lesson',zone='Canals',note='',starts=__now+3600,minutes=60,slots=5})")
A.rt.globals().event=event;B.rt.globals().event=event;tick(30)
B.ex("__ns.UI:Show();__ns.UI:SetView('activities');__ns.UI:OpenDetails('event',event);__click('Signup walkthrough')")
check('contextual event button starts guide on actual event',B.ev('EPUGuildWalkthrough:IsShown()') and B.ev("__step('event').observed") is True)
check('starting signup walkthrough does not sign player up',B.ev("__ns.G().eventResponses[event..'\\030'..__ns.me]") is None)
B.ex("__click('Going');EPUGuildWalkthrough:GetScript('OnUpdate')(EPUGuildWalkthrough,1.1)")
check('actual Going control advances saved-response evidence',B.ev("__step('response').observed") is True)
check('signup guide separates EPU from unobserved native status',B.ev("__step('native').observed") is False and 'No fresh native signup' in B.ev("__step('native').text"))
B.ex("__guide('native').skip:Click();__saved=__ns.Canonical(__ns.cdb.walkthroughs)")
check('skip stays labelled skipped without inventing native proof',B.ev("__step('native').skipped") is True and B.ev("__step('native').observed") is False)
check('private progress stores guide/step IDs without participant event IDs or notes',all(value not in B.ev('__saved') for value in ['Tyler Baker','Pip Baker','Fishing lesson',event,'private request note']))
B.ex("__guide('native').open:Click()")
check('native guidance opens existing calendar pane without publishing',B.ev('__ns.UI.details.kind')=='eventcalendar')
check('helper limitations remain explicit','Discord is not live' in B.ev('EPUGuildWalkthrough.limits:GetText()') and 'never forces a reload' in B.ev('EPUGuildWalkthrough.limits:GetText()'))
B.ex('''
Enum=Enum or {};Enum.CalendarStatus={Signedup=7}
C_DateAndTime={GetCurrentCalendarTime=function() local c=date('!*t',__now);return {year=c.year,month=c.month,monthDay=c.day,hour=c.hour,minute=c.min} end}
local r=__ns.G().guildEvents[event];local c=date('!*t',r.starts)
__native={title=r.title,description=__ns.EventCalendarDescription(event,r),creator=r.who,calendarType='GUILD_EVENT',time={year=c.year,month=c.month,monthDay=c.day,hour=c.hour,minute=c.min}}
C_Calendar={GetEventInfo=function() return __native end,AreNamesReady=function() return true end,GetNumInvites=function() return 1 end,EventGetInvite=function() return {name=__ns.me,inviteStatus=7} end}
__ns.UI:FillDetails();__click('Refresh open event');EPUGuildWalkthrough.refresh:Click()
''')
check('actual native refresh can establish fresh matching local response',B.ev("__step('native').observed") is True)
B.ex('__advance(181);EPUGuildWalkthrough.refresh:Click()')
check('expired native observation does not stay completed',B.ev("__step('native').observed") is False)
B.ex('__captured=EPUGuildWalkthrough.report;__ns.G().guildEvents[event].status="cancelled"')
check('cancelled event revokes signup guide actions',B.ev("__ns.OpenWalkthroughStep(__captured,'event')")[0] is False)
# Officer delivery: user controls the existing preview/prepare/review buttons.
A.ex('''
MailFrame._shown=true;__ns.cdb.bankAlt=true;__money=100000
GetSendMailMoney=function() return 0 end;GetSendMailCOD=function() return 0 end
GetSendMailPrice=function() local n=0;for _ in pairs(__mailSlots) do n=n+1 end;return n*30 end
__bags[0]={{2589,20}}
__ns.G().requests.delivery={who='Tyler Baker',item=2589,qty=3,status='approved',t=__now,u=__now}
__sent=0;SendMail=function() __sent=__sent+1 end
__ns.UI:Show();__ns.UI:SetView('requests');__ns.UI:OpenDetails('request','delivery');__click('Delivery walkthrough')
function __attached() local n=0;for _,v in pairs(__mailSlots) do n=n+v[2] end;return n end
''')
check('actual approved-request button starts bank delivery guide',A.ev('EPUGuildWalkthrough:IsShown()') and A.ev("__step('request').observed") is True)
A.ex("__guide('preview').open:Click()")
check('guide preview navigation attaches nothing',A.ev('__ns.UI.details.kind')=='membermail' and A.ev('__attached()')==0 and A.ev('__sent')==0)
check('preview evidence does not count as prepared draft',A.ev("__step('preview').observed") is True and A.ev("__step('draft').observed") is False)
A.ex("__click('Prepare draft');EPUGuildWalkthrough.refresh:Click()")
check('only real Prepare draft control advances matching draft evidence',A.ev('__attached()')==3 and A.ev("__step('draft').observed") is True and A.ev('__sent')==0)
check('actual review remains explicit until user checks it',A.ev("__step('review').observed") is False and A.ev("__step('review').canAcknowledge") is True)
A.ex("__guide('review').review:Click();__reviewReport=EPUGuildWalkthrough.report")
check('explicit actual-draft review advances safely without Send',A.ev("__step('review').observed") is True and A.ev('__sent')==0)
check('delivery review never claims recipient receipt','not delivery proof' in A.ev("__step('review').text"))
A.ex("SendMailNameEditBox:SetText('Pip Baker')")
check('changed actual draft rejects stale acknowledgement',A.ev("__ns.AcknowledgeWalkthroughStep(__reviewReport,'review')")[0] is False)
A.ex('EPUGuildWalkthrough.refresh:Click()')
check('changed recipient clears review evidence',A.ev("__step('review').observed") is False)
A.ex('__captured=EPUGuildWalkthrough.report;__bank=__ns.IsBankTrusted;__ns.IsBankTrusted=function() return false end')
check('revoked officer capability immediately blocks guide navigation',A.ev("__ns.OpenWalkthroughStep(__captured,'preview')")[0] is False)
A.ex('__ns.IsBankTrusted=__bank;__ns.ShowWalkthrough("request",{item=2589});__captured=EPUGuildWalkthrough.report;__character=__ns.cdb;__ns.cdb={}')
check('character switch revokes guide and cannot write other character progress',A.ev("__ns.SkipWalkthroughStep(__captured,'browse')")[0] is False and A.ev('__ns.cdb.walkthroughs') is None)
A.ex('__ns.cdb=__character;__ns.ShowWalkthrough("request",{item=2589})')
A.ex('''
__made=0;local cf=CreateFrame;CreateFrame=function(...) __made=__made+1;return cf(...) end
local mt=getmetatable(UIParent);local fs,tx=mt.CreateFontString,mt.CreateTexture
mt.CreateFontString=function(...) __made=__made+1;return fs(...) end;mt.CreateTexture=function(...) __made=__made+1;return tx(...) end
for i=1,30 do EPUGuildWalkthrough:Refresh() end
''')
check('repeated guide refresh makes no widgets',A.ev('__made')==0)
A.ex('__before=#__out;__guide("browse").skip:Click();EPUGuildWalkthrough.dismiss:Click()')
check('skip and dismiss progress never sends addon messages',A.ev('#__out==__before'))
check('dismissed guide has no usable previous action context',A.ev("__ns.OpenWalkthroughStep(__captured,'browse')")[0] is False)
A.ex('__ns.cdb.walkthroughs={version=99,guides={private="future"}};__future=__ns.Canonical(__ns.cdb.walkthroughs);__ns.ShowWalkthrough("request",{item=2589});__guide("browse").skip:Click();EPUGuildWalkthrough.dismiss:Click()')
check('unknown private progress format is preserved',A.ev('__ns.Canonical(__ns.cdb.walkthroughs)==__future'))
A.ex('__ns.ShowWalkthrough("request",{item=2589});__hiddenReport=EPUGuildWalkthrough.report;EPUGuildWalkthrough:Hide()')
check('hidden guide window independently blocks captured navigation',A.ev("__ns.OpenWalkthroughStep(__hiddenReport,'browse')")[0] is False)
check('guide creates no runtime errors',(A.ev('__errors') or 0)==0 and (B.ev('__errors') or 0)==0)
if check.failed:sys.exit(1)
