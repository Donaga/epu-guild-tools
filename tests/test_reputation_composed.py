"""Composed native reputation events, private model and actual UI controls."""
from simcore import *
SETUP=r'''__repValues={4000,5000};__mutations=0
GetRealmName=function()return 'Composed realm'end
GetCurrentRegion=nil
C_Reputation={GetNumFactions=function()return 2 end,GetFactionDataByIndex=function(i)return {factionID=100+i,name='Faction '..i,reaction=5,currentReactionThreshold=3000,nextReactionThreshold=9000,currentStanding=__repValues[i],isHeader=false,isCollapsed=false,isHeaderWithRep=false,isChild=false}end}
for _,key in ipairs({'SetWatchedFactionByID','ExpandFactionHeader','CollapseFactionHeader','SetFactionInactive','SetFactionActive'})do C_Reputation[key]=function()__mutations=__mutations+1 end end
'''
A=Client('Chris Baker',setup=SETUP);clients[A.name]=A;tick(2)
A.ex(r'''
__ns.RegionalNames=function()return false end
__ns.RefreshReputationTracker()
__out={};__chat=0;SendChatMessage=function()__chat=__chat+1 end
function __repText()local t={}for _,w in ipairs(EPUGuildReputation.pool.used)do if w.GetText then t[#t+1]=w:GetText()end end;return table.concat(t,' / ')end
function __repButton(label)for _,w in ipairs(EPUGuildReputation.pool.used)do if w.text and w.text:GetText()==label and w:GetScript('OnClick')then return w end end end
function __repClick(label)local b=__repButton(label);assert(b,'Missing '..label);b:Click()end
function __repPick(label)for _,b in ipairs(EPUGuildMenu.rows)do if b:IsShown() and b.text:GetText()==label then b:Click();return end end;error('Missing '..label)end
function __row(id)for _,r in ipairs(__ns.GetReputationTracker().rows)do if r.id==id then return r end end end
__ns.OpenReputationTracker()
''')
check('actual native snapshot opens two faction cards',A.ev('EPUGuildReputation:IsShown() and #EPUGuildReputation.report.rows==2'))
check('first snapshot is baseline, not earned reputation',A.ev('__row(101).session.net==0 and __row(101).history.today.net==0'))
A.ex('__repValues[1]=4500;__fire("UPDATE_FACTION");__advance(.3);EPUGuildReputation:Refresh();__repClick("Details")')
check('actual native update reaches detail amounts and daily history',A.ev('__repText():find("500 gained",1,true)~=nil and __row(101).history.today.net==500'))
A.ex('__repClick("Track faction")')
check('actual track control persists only the selected faction',A.ev('__row(101).favorite==true and __row(102).favorite==false'))
A.ex('__repClick("Goal: Honored (auto)");__repPick("Revered")')
check('actual goal menu stores selected standard rank',A.ev('__row(101).goalRank==7'))
A.ex('__repClick("Goal: Revered");__repPick("Next rank (automatic)")')
check('automatic goal reset passes nil and restores next rank',A.ev('__row(101).goalRank==6'))
A.ex('EPUGuildReputation.note:SetText("First note");__repClick("Save note")')
check('actual note control stores plain private note',A.ev('__row(101).note=="First note"'))
A.ex('__oldSave=__repButton("Save note"):GetScript("OnClick");__oldButton=__repButton("Save note");__repClick("Details");EPUGuildReputation.note:SetText("Second draft");EPUGuildReputation.note:GetScript("OnTextChanged")(EPUGuildReputation.note);__oldSave(__oldButton)')
check('captured old detail save cannot move new faction draft to old faction',A.ev('__row(101).note=="First note" and __row(102).note==""'))
A.ex('__repClick("Save note")')
check('current detail save targets current faction',A.ev('__row(102).note=="Second draft"'))
A.ex('EPUGuildReputation.group:SetText("all");__repClick("Save category");EPUGuildReputation.category:Click();__repPick("all")')
check('custom category named all remains a real filter',A.ev('#EPUGuildReputation.report.rows==1 and EPUGuildReputation.report.rows[1].id==102'))
check('initialized private store does not show false unavailable warning',A.ev('EPUGuildReputation.report.storageAvailable==true and EPUGuildReputation.report.reason==nil'))
A.ex('__oldSave=__repButton("Save note"):GetScript("OnClick");__oldButton=__repButton("Save note");__oldChar=__ns.cdb;__ns.cdb={};__ns.me="Tyler Baker";__oldSave(__oldButton)')
check('captured old character save cannot create new private preferences',A.ev('__row(101).note=="" and __row(102).note==""'))
check('character change drops previous native session delta',A.ev('__row(101).session.net==0'))
A.ex('__allocated=EPUGuildReputation.pool:Made();__framesBefore=#__frames;for i=1,25 do EPUGuildReputation:Refresh()end')
check('repeated composed refreshes allocate no more frames',A.ev('#__frames==__framesBefore and EPUGuildReputation.pool:Made()==__allocated'))
check('actual controls never mutate native pane or send guild messages',A.ev('__mutations==0 and __chat==0 and #__out==0'))
check('composed event handlers remain error free',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
