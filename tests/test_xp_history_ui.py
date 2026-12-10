"""XP UI controls use scoped model APIs and never act or publish in game."""
from simcore import *
SETUP='''__xp=100;__xpmax=1000;__xplvl=10;__realm='UI Realm';UnitXP=function()return __xp end;UnitXPMax=function()return __xpmax end;UnitLevel=function()return __xplvl end;GetRealmName=function()return __realm end'''
A=Client('Chris Baker',setup=SETUP);clients[A.name]=A;tick(2)
A.ex('''
__nativeTrend,__nativeSummary,__nativeSession=__ns.GetXPTrend,__ns.GetXPSummary,__ns.GetXPSession
__nativeCategories=__ns.XPHistoryCategories
__wire,__ephemeral,__chat,__physical=0,0,0,0
local send=__ns.Send;__ns.Send=function(...)__wire=__wire+1;return send(...)end
local ephemeral=__ns.SendEphemeral;__ns.SendEphemeral=function(...)__ephemeral=__ephemeral+1;return ephemeral(...)end
SendChatMessage=function()__chat=__chat+1 end;SendMail=function()__physical=__physical+1 end;GuildInvite=SendMail;ReloadUI=SendMail;BuyTrainerService=SendMail
__calls={};__mode='normal';__dense=false
__ns.XPHistoryCategories={{id='quest',label='Quests',rgb={1,.7,.2}},{id='kill',label='Creature kills',rgb={1,.4,.3}},{id='exploration',label='Exploration',rgb={.3,.7,1}},{id='other',label='Other / unclassified',rgb={.6,.6,.6}}}
__ns.GetXPTrend=function(period,page,current)
 __calls[#__calls+1]={api='trend',period=period,page=page,current=current,who=__ns.me,realm=GetRealmName()}
 local count=period=='day' and 24 or period=='month' and 31 or 7
 local start=__ns.Now()-count*3600-page*count*3600;local bins={}
 for i=1,count do
  local populated=(i==1 or __dense) and __mode~='empty';local values=populated and {quest=2000,kill=1000,exploration=500,other=500} or {quest=0,kill=0,exploration=0,other=0}
  bins[i]={start=start+(i-1)*3600,finish=start+i*3600,total=populated and 4000 or 0,bySource=values,label='column '..i,available=true}
 end
 if __mode=='unknown' then bins[2].available=false;bins[2].total=nil;bins[2].bySource={};bins[2].coarse=true end
 return {start=start,finish=start+count*3600,buckets=bins,page=page,canOlder=__mode~='oldest',coarse=__mode=='unknown'}
end
__ns.GetXPSummary=function(start,finish,current)
 __calls[#__calls+1]={api='summary',start=start,finish=finish,current=current,who=__ns.me,realm=GetRealmName()}
 local n=__mode=='empty' and 0 or (__dense and (finish-start)/3600 or 1)
 return {total=4000*n,bySource={quest=2000*n,kill=1000*n,exploration=500*n,other=500*n},coverage='Fixture observed totals only; unknown source remains unclassified.'}
end
__ns.GetXPSession=function()return {xp=500,seconds=600,rate=3000,eta=900,coverage='Fixture current-login coverage'}end
function __xpText()local out={}for _,w in ipairs(EPUGuildXPHistory.pool.used)do if w.GetText then out[#out+1]=w:GetText()end end;return table.concat(out,' / ')end
function __xpButton(label)for _,w in ipairs(EPUGuildXPHistory.pool.used)do if w.text and w.text:GetText()==label and w:GetScript('OnClick')then return w end end end
function __xpClick(label)local b=__xpButton(label);assert(b,'Missing XP control '..label);b:Click()end
function __xpChart()for _,w in ipairs(EPUGuildXPHistory.pool.used)do if w.epuPoolKind=='frame:xp-chart'then return w end end end
function __xpHits()local out={};local chart=__xpChart();if chart then for _,w in ipairs(chart.epuPool.used)do if w.xpBucket then out[#out+1]=w end end end;table.sort(out,function(a,b)return a.xpBucket.start<b.xpBucket.start end);return out end
function __lastCall(api)for i=#__calls,1,-1 do if __calls[i].api==api then return __calls[i]end end end
GameTooltip.SetText=function(self,text)self._title=text;self._lines={}end
function __xpTip()return (GameTooltip._title or '')..' / '..table.concat(GameTooltip._lines or {},' / ')end
__mockTrend,__mockSummary,__mockSession=__ns.GetXPTrend,__ns.GetXPSummary,__ns.GetXPSession
SlashCmdList.EPUGUILD('xp')
''')
check('xp slash opens the actual independent window',A.ev('EPUGuildXPHistory:IsShown()'))
check('default weekly view invokes current-character scoped APIs',A.ev('__lastCall("trend").period=="week" and __lastCall("trend").current and __lastCall("summary").current'))
check('weekly chart has seven full-height interactive columns',A.ev('#__xpHits()==7 and __xpHits()[1]:GetHeight()==130'))
A.ex('__hit=__xpHits()[1];__hit:GetScript("OnEnter")(__hit)')
check('hover shows exact total and source amounts','4,000 recorded XP' in A.ev('__xpTip()') and 'Quests: 2,000' in A.ev('__xpTip()') and 'Other / unclassified: 500' in A.ev('__xpTip()'))
A.ex('__hit:GetScript("OnClick")(__hit)')
check('click keeps exact selected column details below chart','Selected:' in A.ev('__xpText()') and 'Quests: 2,000' in A.ev('__xpText()'))
check('period sources show real amounts and percentages','Quests: 2,000 XP (50.0%)' in A.ev('__xpText()') and 'Exploration: 500 XP (12.5%)' in A.ev('__xpText()'))
check('session line distinguishes login XP rate and ETA','500 XP / 10m 0s' in A.ev('__xpText()') and '3,000 XP/hr' in A.ev('__xpText()') and 'level ETA 15m 0s' in A.ev('__xpText()'))
A.ex('__xpClick("Daily")')
check('daily control requests hourly columns and resets period page',A.ev('#__xpHits()==24 and __lastCall("trend").period=="day" and __lastCall("trend").page==0'))
A.ex('__xpClick("Monthly");__xpClick("Previous period")')
check('monthly navigation requests older page with monthly scope',A.ev('#__xpHits()==31 and __lastCall("trend").period=="month" and __lastCall("trend").page==1'))
A.ex('__xpClick("Next period");__xpClick("Previous period");__xpClick("Current period")')
check('next and current controls navigate without negative pages',A.ev('__lastCall("trend").page==0 and not __xpButton("Next period"):IsEnabled()'))
A.ex('__xpClick("This character")')
check('all-alts control uses explicit current-realm aggregate API scope',A.ev('not __lastCall("trend").current and not __lastCall("summary").current and __lastCall("trend").realm=="UI Realm"'))
A.ex('__xpClick("All alts (realm)")')
check('switching back restores current-character scope',A.ev('__lastCall("trend").current and __lastCall("summary").current'))
A.ex('__mode="oldest";EPUGuildXPHistory:Refresh();__at=#__calls;__xpClick("Previous period")')
check('oldest bound disables previous navigation',A.ev('not __xpButton("Previous period"):IsEnabled() and #__calls==__at'))
A.ex('__mode="unknown";EPUGuildXPHistory:Refresh();__unknown=__xpHits()[2];__unknown:GetScript("OnEnter")(__unknown)')
check('unavailable hourly detail is unknown rather than a zero award','Hourly detail unavailable' in A.ev('__xpTip()') and '0 recorded XP' not in A.ev('__xpTip()'))
A.ex('__unknown:GetScript("OnClick")(__unknown)')
check('clicking unavailable column retains the precision explanation','hourly detail unavailable' in A.ev('__xpText()'))
check('unavailable column has a visible unknown glyph',A.ev('(function()for _,w in ipairs(__xpChart().epuPool.used)do if w.GetText and w:GetText()=="?"then return true end end return false end)()'))
A.ex('__mode="empty";EPUGuildXPHistory:Refresh()')
check('empty period has an honest installation coverage explanation','No XP recorded in this period' in A.ev('__xpText()') and 'older gains cannot be recovered' in A.ev('__xpText()'))
A.ex('__ns.GetXPSession=nil;EPUGuildXPHistory:Refresh()')
check('absent session API keeps unknown rate and ETA usable','level ETA --' in A.ev('__xpText()'))
A.ex('__ns.GetXPSession=function()return {xp=500,seconds=600,rate=3000,eta=900}end;__ns.GetXPTrend=nil;EPUGuildXPHistory:Refresh()')
check('missing history model clears old chart and explains restart','XP history is unavailable' in A.ev('__xpText()') and A.ev('__xpChart()') is None and not A.ev('EPUGuildXPHistory.refreshing'))
A.ex("__ns.GetXPTrend=__mockTrend;__ns.GetXPSummary=__mockSummary;__ns.GetXPSession=__mockSession;__mode='normal';EPUGuildXPHistory:Refresh();__xpClick('Weekly');__oldControl=__xpButton('Daily'):GetScript('OnClick');__oldHit=__xpHits()[1];__oldEnter=__oldHit:GetScript('OnEnter');__oldSelect=__oldHit:GetScript('OnClick');__ns.cdb={xpHistoryView={version=1,period='month',all=true}};__ns.me='Tyler Baker';GameTooltip._title='UNCHANGED';GameTooltip._lines={};__oldEnter(__oldHit)")
check('old-character hover cannot expose a stale column tooltip',A.ev('GameTooltip._title')=='UNCHANGED')
A.ex('__oldSelect(__oldHit)')
check('old-character column click resets selection and uses new scoped preferences',A.ev('EPUGuildXPHistory.selected==nil and __lastCall("trend").who=="Tyler Baker" and __lastCall("trend").period=="month" and not __lastCall("trend").current'))
A.ex('__oldControl()')
check('captured old-character navigation cannot overwrite new character preferences',A.ev('__ns.cdb.xpHistoryView.period=="month" and __ns.cdb.xpHistoryView.all'))
A.ex("__ns.cdb={xpHistoryView={version=1,period='month',all=true}};__ns.OpenXPHistory();__realm='SECOND REALM';__ns.OpenXPHistory()")
check('realm context change resets page and calls current-realm aggregate APIs',A.ev('__lastCall("trend").realm=="SECOND REALM" and __lastCall("trend").page==0 and not __lastCall("trend").current'))
A.ex('__ns.cdb.xpHistoryView={version=2,future="PRESERVE"};__futureView=__ns.Canonical(__ns.cdb.xpHistoryView);__xpClick("Daily")')
check('future private view preferences are preserved when using controls',A.ev('__futureView==__ns.Canonical(__ns.cdb.xpHistoryView)'))
A.ex('__dense=true;__mode="normal";__xpClick("Monthly");__xpHits()[1]:GetScript("OnClick")(__xpHits()[1]);EPUGuildXPHistory:Refresh();__made=EPUGuildXPHistory.pool:Made();__framesBefore=#__frames;for i=1,25 do EPUGuildXPHistory:Refresh() end')
check('twenty-five dense monthly refreshes keep frame and nested chart pools bounded',A.ev('EPUGuildXPHistory.pool:Made()==__made and #__frames==__framesBefore'))
A.ex('__goldOpened=0;__realGold=__ns.OpenGoldTracker;__ns.OpenGoldTracker=function()__goldOpened=__goldOpened+1 end;__xpClick("Gold tracker");__ns.OpenGoldTracker=__realGold')
check('XP window gold button invokes the existing tracker entrypoint',A.ev('__goldOpened')==1)
A.ex('__ns.GetXPTrend=__nativeTrend;__ns.GetXPSummary=__nativeSummary;__ns.GetXPSession=__nativeSession;__ns.db.xpHistory={schema=99,future="KEEP"};__future=__ns.Canonical(__ns.db.xpHistory);EPUGuildXPHistory:Refresh()')
check('future ledger remains unchanged while UI explains unavailable data',A.ev('__future==__ns.Canonical(__ns.db.xpHistory)') and 'Unsupported XP history' in A.ev('__xpText()'))
check('future unsupported ledger never claims a genuinely empty XP history','No XP recorded in this period' not in A.ev('__xpText()'))
check('XP controls and inspections alone enqueue no messages or protected actions',A.ev('__wire==0 and __ephemeral==0 and __chat==0 and __physical==0'))
# Entry-point checks use native unavailable data safely. Main UI Show may perform
# its existing roster refresh, so establish that baseline before the tile click.
for command in ('xphistory','experience'):
 A.ex('EPUGuildXPHistory:Hide();SlashCmdList.EPUGUILD("'+command+'")')
 check(command+' alias opens the same window',A.ev('EPUGuildXPHistory:IsShown()'))
A.ex('''
EPUGuildXPHistory:Hide();__ns.UI:Show();__navigationWire=__wire;__ns.UI.nav.membertools:Click();__tile=false
for _,r in ipairs(__ns.UI.rows)do if r:IsShown() and r.data and r.data.key=='xphistory'then r:GetScript('OnClick')(r);__tile=true;break end end
''')
check('member-tools XP tile opens the actual window',A.ev('__tile and EPUGuildXPHistory:IsShown()'))
A.ex('''
EPUGuildXPHistory:Hide();__ns.ShowToolLauncher();EPUGuildToolLauncher.search:SetText('xp history');EPUGuildToolLauncher:Refresh();__launcher=false
for _,b in ipairs(EPUGuildToolLauncher.buttons)do if b:IsShown() and b.toolID=='xp'then b:Click();__launcher=true;break end end
''')
check('launcher searches and invokes the XP command',A.ev('__launcher and EPUGuildXPHistory:IsShown()'))
A.ex("__ns.OpenGoldTracker();__xpFromGold=false;for _,b in ipairs(EPUGuildGoldTracker.pool.used)do if b.GetText and b:GetText()=='XP history' and b:GetScript('OnClick')then EPUGuildXPHistory:Hide();b:Click();__xpFromGold=true;break end end")
check('gold tracker opens XP history through its actual button',A.ev('__xpFromGold and EPUGuildXPHistory:IsShown()'))
check('XP navigation adds no outbound beyond existing main-window roster bootstrap',A.ev('__wire==__navigationWire and __ephemeral==0 and __chat==0 and __physical==0'))
A.ex('EPUGuildXPHistory.selected=123;EPUGuildXPHistory:Hide();local hidden=EPUGuildXPHistory:GetScript("OnHide");if hidden then hidden(EPUGuildXPHistory)end;__callCount=#__calls;__ns.RefreshXPHistory()')
check('hidden public refresh avoids model queries and clears sticky selection',A.ev('#__calls==__callCount and EPUGuildXPHistory.selected==nil'))
check('UI fixture produces no event handler errors',(A.ev('__errors') or 0)==0)
# Real native event case: actual ledger after an authoritative UnitXP delta.
B=Client('Tyler Baker',setup=SETUP);clients[B.name]=B
B.ex("__ns.OpenXPHistory();__fire('QUEST_TURNED_IN',123,50);__xp=150;__fire('PLAYER_XP_UPDATE','player');__advance(4)")
check('actual native XP event reaches period summary and session',B.ev('__ns.GetXPSummary(0,nil,true).total==50 and __ns.GetXPSummary(0,nil,true).bySource.quest==50 and __ns.GetXPSession().xp==50'))
check('actual native event produces an interactive source column',B.ev('(function()for _,w in ipairs(EPUGuildXPHistory.pool.used)do if w.epuPoolKind=="frame:xp-chart"then for _,h in ipairs(w.epuPool.used)do if h.xpBucket and h.xpBucket.bySource.quest==50 then return true end end end end return false end)()'))
sys.exit(bool(check.failed))
