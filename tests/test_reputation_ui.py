"""Reputation controls retain identity, expose filters and never act in game."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(2)
A.ex(r"""
__repReads=0;__changes={};__wire=0;__physical=0;__rows={};__categories={}
for i=1,30 do __categories[i]={id='Category '..i,label='Category '..i} end
for i=1,24 do __rows[i]={id=i,name='Faction '..i,category='Category 1',nativeCategory='Category 1',standing=5,standingName='Friendly',standard=true,remaining=2000,percent=50,goalRemaining=8000,goalName='Honored',session={gained=200,lost=50,net=150,rate=300,eta=96000},history={today={gained=200,lost=50,net=150},week={gained=500,lost=100,net=400},month={gained=700,lost=200,net=500}}} end
__ns.GetReputationTracker=function(options)
 __lastOptions=options;local rows={};for _,r in ipairs(__rows) do if not options.search or options.search=='' or r.name:find(options.search,1,true) then rows[#rows+1]=r end end
 return {available=__available~=false,storageAvailable=true,rows=rows,categories=__categories,coverage='Visible native rows only. Expand game Reputation headers to discover hidden factions.'}
end
__ns.RefreshReputationTracker=function()__repReads=__repReads+1 end
__ns.SetReputationFavorite=function(id,value)__changes.favorite={id,value};__rows[id].favorite=value;return true end
__ns.SetReputationGoal=function(id,value)__changes.goal={id,value};return true end
__ns.SetReputationNote=function(id,value)__changes.note={id,value};return true end
__ns.SetReputationCategory=function(id,value)__changes.category={id,value};return true end
__ns.Send=function()__wire=__wire+1 end;__ns.SendEphemeral=__ns.Send
SendChatMessage=function()__physical=__physical+1 end;SendMail=SendChatMessage;GuildInvite=SendChatMessage
function __repText()local t={}for _,w in ipairs(EPUGuildReputation.pool.used)do if w.GetText then t[#t+1]=w:GetText()end end;return table.concat(t,' / ')end
function __repButton(label)for _,w in ipairs(EPUGuildReputation.pool.used)do if w.text and w.text:GetText()==label and w:GetScript('OnClick')then return w end end end
function __repClick(label)local b=__repButton(label);assert(b,'Missing '..label);b:Click()end
function __pick(label)for _,b in ipairs(EPUGuildMenu.rows)do if b:IsShown() and b.text:GetText()==label then b:Click();return end end;error('Missing menu '..label)end
SlashCmdList.EPUGUILD('rep')
""")
check('rep slash opens discoverable reputation window',A.ev('EPUGuildReputation:IsShown() and __repReads==1'))
check('opening does not save preferences',A.ev('next(__changes)==nil'))
check('first page is bounded to ten faction cards',A.ev('__repText():find("Faction 10",1,true)~=nil and __repText():find("Faction 11",1,true)==nil'))
A.ex('__repClick("Next")')
check('next page shows new factions without duplicating earlier cards',A.ev('__repText():find("Faction 11",1,true)~=nil and __repText():find("Faction 1 -",1,true)==nil'))
A.ex('__repClick("Details")')
check('detail shows gains losses net history and estimate disclosure',A.ev('__repText():find("200 gained",1,true)~=nil and __repText():find("50 lost",1,true)~=nil and __repText():find("Last 30 local dates",1,true)~=nil and __repText():find("not guaranteed turn-ins",1,true)~=nil'))
A.ex('__repClick("Track faction")')
check('tracking edits only selected faction',A.ev('__changes.favorite[1]>=11 and __changes.favorite[2]==true'))
A.ex('__repClick("Goal: Honored");__pick("Revered")')
check('rank goal selection passes explicit rank identity',A.ev('__changes.goal[2]==7'))
A.ex('EPUGuildReputation.note:SetText("Recipe / vendor note");__repClick("Save note")')
check('note saves exact user-entered draft',A.ev('__changes.note[2]=="Recipe / vendor note"'))
A.ex('EPUGuildReputation.group:SetText("Profession unlocks");__repClick("Save category")')
check('custom category saves explicit user choice',A.ev('__changes.category[2]=="Profession unlocks"'))
A.ex('EPUGuildReputation.category:Click();__pick("More categories...");__pick("Category 15")')
check('long category lists are navigable without a screen-tall menu',A.ev('EPUGuildReputation.view.category=="Category 15"'))
A.ex('EPUGuildReputation.standing:Click();__pick("Exalted")')
check('standing filter uses stable numeric rank',A.ev('EPUGuildReputation.view.standing==8'))
A.ex('EPUGuildReputation.sort:Click();__pick("Closest to goal")')
check('sort control requests remaining-goal ordering',A.ev('EPUGuildReputation.view.sort=="remaining"'))
A.ex('EPUGuildReputation.favorites:Click();EPUGuildReputation.changed:Click()')
check('tracked and changed filters are independent',A.ev('EPUGuildReputation.view.favoritesOnly and EPUGuildReputation.view.changedOnly'))
A.ex('EPUGuildReputation.search:SetText("Faction 24");EPUGuildReputation.search:GetScript("OnTextChanged")(EPUGuildReputation.search);EPUGuildReputation:GetScript("OnUpdate")(EPUGuildReputation,.3)')
check('search narrows visible rows while input remains reusable',A.ev('__repText():find("1 matching factions",1,true)~=nil and EPUGuildReputation.search:GetText()=="Faction 24"'))
A.ex("for _,w in ipairs(__frames)do if w._parent==EPUGuildReputation and w.GetText and w:GetText()=='Clear filters' then w:Click();break end end")
check('clear filters restores browsing without changing saved favorites',A.ev('EPUGuildReputation.view.search=="" and not EPUGuildReputation.view.category and not EPUGuildReputation.view.standing and __changes.favorite[2]==true'))
A.ex('EPUGuildReputation.category:Click();__oldMenu=EPUGuildMenu.onPick;__ns.me="Tyler Baker";__ns.cdb={};__oldMenu("Category 3");EPUGuildReputation:Refresh()')
check('stale category menu cannot edit another character view',A.ev('EPUGuildReputation.view.category==nil'))
check('context switch removes prior personal detail drafts',A.ev('__repText():find("Goal remaining",1,true)==nil'))
A.ex('__available=false;__rows={};EPUGuildReputation:Refresh()')
check('missing native data displays unavailable rather than invented rows',A.ev('__repText():find("Native reputation data is unavailable",1,true)~=nil'))
A.ex('SlashCmdList.EPUGUILD("reputation");SlashCmdList.EPUGUILD("reps")')
check('reputation aliases open same window',A.ev('EPUGuildReputation:IsShown()'))
check('reading and editing private settings sends no game or guild actions',A.ev('__wire==0 and __physical==0'))
check('view introduces no event errors',A.ev('(__errors or 0)==0'))
print('Reputation UI:',check.failed,'failed')
sys.exit(1 if check.failed else 0)
