"""Native visible reputation, scoped preferences and observed-only cumulative history."""
from simcore import *
from pathlib import Path
path=(Path(__file__).resolve().parents[1]/'EPUGuild'/'ReputationTracker.lua').as_posix()
A=Client('Chris Baker');A.ex('if not __ns.GetReputationTracker then assert(loadfile('+repr(path)+'))("EPUGuild",__ns) end')
A.ex("""
function __setupRep()
 __ns.me='Chris Baker';__ns.cdb={};__scope='@region:1';__known=true;__reads=0;__getError=false
 __ns.GetXPHistoryScope=function() return __scope,__known and 'Region 1' or 'Unknown scope',__known end
 __repRows={
  {name='Alliance',isHeader=true},
  {name='Cities',isHeader=true,isChild=true},
  {factionID=72,name='Stormwind',reaction=5,currentReactionThreshold=3000,nextReactionThreshold=9000,currentStanding=4000,isChild=true},
  {factionID=69,name='Darnassus',reaction=4,currentReactionThreshold=0,nextReactionThreshold=3000,currentStanding=200,isChild=true},
  {factionID=169,name='Cartel',reaction=4,currentReactionThreshold=0,nextReactionThreshold=3000,currentStanding=100,isHeader=true,isHeaderWithRep=true},
  {factionID=170,name='Harbor',reaction=7,currentReactionThreshold=21000,nextReactionThreshold=42000,currentStanding=25000,isChild=true},
  {factionID=171,name='Odd friend',reaction=5,currentReactionThreshold=100,nextReactionThreshold=200,currentStanding=150,isChild=true},
  {factionID=172,name='Exalted',reaction=8,currentReactionThreshold=42000,nextReactionThreshold=43000,currentStanding=42000},
 }
 C_Reputation={GetNumFactions=function() __reads=__reads+1;if __getError then error('PRIVATE NATIVE TOKEN') end;return #__repRows end,
 GetFactionDataByIndex=function(i) __reads=__reads+1;return __repRows[i] end,
 IsFactionParagon=function(id) __reads=__reads+1;return false end,
 IsMajorFaction=function(id) __reads=__reads+1;return false end}
 C_GossipInfo={GetFriendshipReputation=function(id) __reads=__reads+1;return nil end}
 __ns.RefreshReputationUI=function() __uiRefreshes=(__uiRefreshes or 0)+1 end
 issecretvalue=nil
 __fire('PLAYER_LOGIN')
end
function __rep(id,options)
 local view=__ns.GetReputationTracker(options);for _,r in ipairs(view.rows) do if r.id==id then return r end end
end
__setupRep()
""")
check('initial native snapshot establishes baseline with no fabricated gain',A.ev('__rep(72).session.gained==0 and __rep(72).history.today.gained==0'))
check('native nested header path categorizes rows without expanding panes',A.ev('__rep(72).nativeCategory=="Alliance / Cities" and __rep(170).category=="Cartel"'))
check('header factions with reputation remain visible',A.ev('__rep(169).isHeader and __rep(169).id==169'))
check('valid private storage has no false uninitialized warning',A.ev('__ns.GetReputationTracker().storageAvailable and __ns.GetReputationTracker().reason==nil'))
check('classic standing displays cumulative and within-rank quantities',A.ev('__rep(72).current==4000 and __rep(72).progress==1000 and __rep(72).progressMax==6000 and __rep(72).remaining==5000'))
check('next standing is the automatic standard goal',A.ev('__rep(72).standard and __rep(72).goalAutomatic and __rep(72).goalRank==6 and __rep(72).goalRemaining==5000'))
check('terminal exalted is reached without a misleading empty progress percent',A.ev('__rep(172).maxReached and __rep(172).percent==100 and __rep(172).goalRemaining==0 and __rep(172).remaining==0'))
check('nonstandard native bars do not gain a classic target or ETA',A.ev('not __rep(171).standard and __rep(171).goalRemaining==nil and __rep(171).session.eta==nil'))
A.ex('__repRows[3].currentStanding=4100;__fire("UPDATE_FACTION");__advance(10);__repRows[3].currentStanding=4050;__fire("UPDATE_FACTION");__advance(10)')
check('observed increases and decreases are recorded separately',A.ev('__rep(72).session.gained==100 and __rep(72).session.lost==50 and __rep(72).session.net==50'))
check('rate and ETA use net gain per actual monotonic login hour',A.ev('math.abs(__rep(72).session.rate-9000)<0.01 and math.abs(__rep(72).session.eta-1980)<0.01'))
check('daily seven and thirty calendar day totals agree on observed changes',A.ev('__rep(72).history.today.net==50 and __rep(72).history.week.gained==100 and __rep(72).history.month.lost==50'))
A.ex('__repRows[3].reaction=6;__repRows[3].currentReactionThreshold=9000;__repRows[3].nextReactionThreshold=21000;__repRows[3].currentStanding=9005;__ns.RefreshReputationTracker()')
check('standing rollover uses cumulative currentStanding rather than bar reset math',A.ev('__rep(72).session.gained==5055 and __rep(72).session.lost==50 and __rep(72).progress==5'))
A.ex('__savedRow=table.remove(__repRows,3);__ns.RefreshReputationTracker();__savedRow.currentStanding=12000;table.insert(__repRows,3,__savedRow);__ns.RefreshReputationTracker()')
check('collapsed or missing faction resets baseline without backfilling hidden gains',A.ev('__rep(72).session.gained==5055 and __ns.GetReputationTracker().coverage:find("Unobserved",1,true)~=nil'))
A.ex('__repRows[3].currentStanding=12010;__ns.RefreshReputationTracker()')
check('new visible updates resume from the fresh baseline',A.ev('__rep(72).session.gained==5065'))
A.ex('__getError=true;__ns.RefreshReputationTracker();__getError=false;__repRows[3].currentStanding=13000;__ns.RefreshReputationTracker()')
check('native error interval resets baseline and never invents missed earnings',A.ev('__rep(72).session.gained==5065'))
A.ex('__repRows[3].currentStanding=13010;__ns.RefreshReputationTracker()')
check('actual post-error change is tracked normally',A.ev('__rep(72).session.gained==5075'))
A.ex('__duplicate={};for k,v in pairs(__repRows[3]) do __duplicate[k]=v end;__duplicate.name="Ambiguous name";__duplicate.currentStanding=14000;__repRows[# __repRows+1]=__duplicate;__ns.RefreshReputationTracker()')
check('duplicate faction IDs become ambiguous unknown rather than two tracked sources',A.ev('__rep(72).ambiguous and not __rep(72).standard and __rep(72).current==nil'))
check('ambiguous faction preferences cannot be changed',not A.ev('(__ns.SetReputationFavorite(72,true))'))
A.ex('table.remove(__repRows);__ns.RefreshReputationTracker()')
check('duplicate resolution establishes baseline without invented gain',A.ev('__rep(72).session.gained==5075'))
check('favorite setter uses real faction ID and returns success',A.ev('__ns.SetReputationFavorite(72,true)') is True)
check('favorite-only filter selects the selected current character faction',A.ev('#__ns.GetReputationTracker({favoritesOnly=true}).rows==1 and __ns.GetReputationTracker({favoritesOnly=true}).rows[1].id==72'))
check('explicit exalted goal uses verified classic cumulative threshold',A.ev('__ns.SetReputationGoal(72,8)') is True and A.ev('__rep(72).goalRank==8 and __rep(72).goalRemaining==28990 and not __rep(72).goalAutomatic'))
check('default next-rank goal can be restored explicitly',A.ev('__ns.SetReputationGoal(72,nil)') is True and A.ev('__rep(72).goalAutomatic and __rep(72).goalRank==7'))
check('nonstandard faction goal is refused',not A.ev('(__ns.SetReputationGoal(171,8))'))
check('invalid target rank is rejected without storage mutation',not A.ev('(__ns.SetReputationGoal(72,3))'))
check('private notes and user categories can be edited safely',A.ev('__ns.SetReputationNote(72,"Unlock recipes later")') is True and A.ev('__ns.SetReputationCategory(72,"Profession unlocks")') is True)
check('custom category preserves original native category evidence',A.ev('__rep(72).category=="Profession unlocks" and __rep(72).nativeCategory=="Alliance / Cities"'))
check('categories use stable labels as filter IDs',A.ev('(function() for _,c in ipairs(__ns.GetReputationTracker().categories) do if c.id=="Profession unlocks" then return c.label==c.id end end end)()'))
check('search includes player note and category with case folding',A.ev('#__ns.GetReputationTracker({search="UNLOCK"}).rows==1'))
check('category standing changed and favorite filters combine',A.ev('#__ns.GetReputationTracker({category="Profession unlocks",standing=6,changedOnly=true,favoritesOnly=true}).rows==1'))
check('sort by remaining places reached target first',A.ev('__ns.GetReputationTracker({sort="remaining"}).rows[1].id==172'))
check('sort by observed gains uses current session data',A.ev('__ns.GetReputationTracker({sort="gained"}).rows[1].id==72'))
A.ex('__copy=__rep(72);__copy.history.today.gained=999;__copy.session.gained=999;__copy.note="changed"')
check('returned rows are detached from private preferences and counters',A.ev('__rep(72).session.gained==5075 and __rep(72).note=="Unlock recipes later" and __rep(72).history.today.gained==5075'))
A.ex('__prefsBefore=__ns.Canonical(__ns.cdb.reputationTracker)')
check('overlong and markup-bearing personal fields are rejected',not A.ev('(__ns.SetReputationNote(72,string.rep("x",241)))') and not A.ev('(__ns.SetReputationCategory(72,"|Hunsafe"))'))
check('rejected field edits preserve stored data',A.ev('__prefsBefore==__ns.Canonical(__ns.cdb.reputationTracker)'))
A.ex('__scope="@region:3";__repRows[3].currentStanding=18000;__ns.RefreshReputationTracker()')
check('region change isolates history favorites goals and session baseline',A.ev('__rep(72).session.net==0 and __rep(72).history.today.net==0 and not __rep(72).favorite and __rep(72).note==""'))
A.ex('__scope="@region:1";__ns.RefreshReputationTracker()')
check('returning scope restores only its private preferences and observed history',A.ev('__rep(72).favorite and __rep(72).note=="Unlock recipes later" and __rep(72).history.today.gained==5075 and __rep(72).session.net==0'))
A.ex('__scope="";__known=false;__privateBefore=__ns.Canonical(__ns.cdb.reputationTracker);__ns.RefreshReputationTracker()')
check('unknown scope cannot assign private preferences or history to guessed region',not A.ev('(__ns.SetReputationFavorite(72,true))') and A.ev('__privateBefore==__ns.Canonical(__ns.cdb.reputationTracker) and not __ns.GetReputationTracker().storageAvailable'))
A.ex('__known=true;__scope="@region:1";__ns.RefreshReputationTracker();__ns.me="Tyler Baker";__ns.RefreshReputationTracker()')
check('same cdb pointer cannot leak preferences to a changed character identity',A.ev('not __rep(72).favorite and __rep(72).note=="" and not __ns.GetReputationTracker().storageAvailable'))
A.ex('__setupRep();__future={schema=99,scopes={},private="keep"};__ns.cdb.reputationTracker=__future;__futureBefore=__ns.Canonical(__future);__repRows[3].currentStanding=4500;__ns.RefreshReputationTracker();__ns.SetReputationFavorite(72,true)')
check('future storage stays byte-for-byte read-only while native rows remain visible',A.ev('__futureBefore==__ns.Canonical(__future) and __ns.GetReputationTracker().available and not __ns.GetReputationTracker().storageAvailable'))
A.ex('__setupRep();__ns.cdb.reputationTracker.scopes[__scope].notes[72]={private="keep"};__badBefore=__ns.Canonical(__ns.cdb.reputationTracker);__ns.RefreshReputationTracker();__ns.SetReputationGoal(72,8)')
check('malformed preference data is preserved rather than reset or overwritten',A.ev('__badBefore==__ns.Canonical(__ns.cdb.reputationTracker) and not __ns.GetReputationTracker().storageAvailable'))
# Native legacy tuple: factionID must be slot14, not a row index/name.
A.ex("""__setupRep();C_Reputation=nil;C_GossipInfo=nil
GetNumFactions=function() return 2 end
GetFactionInfo=function(i) if i==1 then return 'Legacy group',nil,4,0,3000,0,false,false,true,false,false,false,false,0 end
 return 'Legacy faction',nil,4,0,3000,200,false,false,false,false,false,false,true,529 end
__fire('PLAYER_LOGIN')""")
check('legacy parser binds exact faction ID in slot14',A.ev('#__ns.GetReputationTracker().rows==1 and __rep(529).name=="Legacy faction" and __rep(529).nativeCategory=="Legacy group"'))
A.ex('GetFactionInfo=function() return "No ID",nil,4,0,3000,100,false,false,false,false,false,false,false,nil end;__ns.RefreshReputationTracker()')
check('missing legacy ID never falls back to name or visible row index',A.ev('#__ns.GetReputationTracker().rows==0'))
A.ex('__setupRep();issecretvalue=function(v) return v==4500 end;__repRows[3].currentStanding=4500;__ns.RefreshReputationTracker()')
check('secret numeric standing is rejected before arithmetic',A.ev('not __rep(72).available and __rep(72).session.net==0'))
A.ex('__repRows[3].currentStanding=5000;issecretvalue=nil;__ns.RefreshReputationTracker()')
check('readable standing after secret interval establishes a fresh baseline',A.ev('__rep(72).session.net==0'))
A.ex('__setupRep();C_GossipInfo.GetFriendshipReputation=function(id) return {friendshipFactionID=id==72 and 72 or 0} end;__ns.RefreshReputationTracker()')
check('friendship flags suppress classic projection even when thresholds look standard',A.ev('not __rep(72).standard and __rep(72).goalRemaining==nil'))
A.ex('__setupRep();C_Reputation.IsFactionParagon=function(id) return id==72 end;__ns.RefreshReputationTracker()')
check('paragon flags suppress normal goal and observed standard delta tracking',A.ev('not __rep(72).standard and __rep(72).session.eta==nil'))
A.ex('__setupRep();C_Reputation.IsMajorFaction=function(id) return id==72 end;__ns.RefreshReputationTracker()')
check('major-faction progression is not guessed as classic standing',A.ev('not __rep(72).standard'))
A.ex('__setupRep();__repRows={};for i=1,512 do __repRows[i]={name="Faction "..i,factionID=1000+i,reaction=4,currentReactionThreshold=0,nextReactionThreshold=3000,currentStanding=10} end;__reads=0;__ns.RefreshReputationTracker();__view=__ns.GetReputationTracker()')
check('native calls remain at or below1000 including faction getters and probes',A.ev('__reads<=1000 and __view.reads<=1000'))
check('read-budget truncation is explicit and never represented as complete discovery',A.ev('#__view.rows<512 and __view.coverage:find("bounded reads",1,true)~=nil'))
A.ex('__setupRep();__repRows[3].currentStanding=4100;__repTimerCalls=0;local after=C_Timer.After;C_Timer.After=function(d,fn) if debug.getinfo(fn,"S").source:find("ReputationTracker.lua",1,true) then __repTimerCalls=__repTimerCalls+1 end;return after(d,fn) end;for i=1,100 do __fire("UPDATE_FACTION") end;__advance(1)')
check('UPDATE_FACTION burst coalesces into one owner-bound read',A.ev('__repTimerCalls==1 and __rep(72).session.gained==100'))
A.ex('__repRows[3].currentStanding=4200;__fire("UPDATE_FACTION");__oldCdb=__ns.cdb;__ns.cdb={};__advance(1);__ns.RefreshReputationTracker()')
check('stale queued callback cannot attribute old character-owner changes',A.ev('__rep(72).session.net==0 and __ns.cdb~=__oldCdb'))
A.ex('__setupRep();__repRows[3].currentStanding=4100;__ns.RefreshReputationTracker();__fire("PLAYER_LOGOUT");__logoutSeconds=__rep(72).session.seconds;__advance(20)')
check('logout stops elapsed rate time and prevents writes from stale controls',A.ev('__rep(72).session.seconds==__logoutSeconds') and not A.ev('(__ns.SetReputationFavorite(72,true))'))
A.ex('__repRows[3].currentStanding=8000;__fire("PLAYER_LOGIN")')
check('new login never treats offline standing difference as earnings',A.ev('__rep(72).session.net==0 and __rep(72).history.today.gained==100'))
A.ex('__setupRep();__repRows[3].currentStanding=4100;__ns.RefreshReputationTracker();__oldDays=__ns.Canonical(__ns.cdb.reputationTracker.scopes[__scope].daily);__now=__now+366*86400;__ns.RefreshReputationTracker()')
check('old daily summaries persist beyond a year without automatic expiry',A.ev('__oldDays==__ns.Canonical(__ns.cdb.reputationTracker.scopes[__scope].daily) and __ns.ReputationTrackerLimits.dailyExpiry==false and __rep(72).history.today.net==0'))
A.ex('local d=date("*t",__ns.Now());d.hour,d.min,d.sec,d.isdst=0,0,0,nil;d.day=d.day+1;__futureDay=time(d);d.day=d.day+1;local finish=time(d);__ns.cdb.reputationTracker.scopes[__scope].daily[__futureDay]={finish=finish,factions={[72]={gained=500,lost=0}}};__dateBefore=__ns.Canonical(__ns.cdb.reputationTracker);__view=__ns.GetReputationTracker()')
check('future-dated days are excluded from current totals with clock warning',A.ev('__rep(72).history.today.gained==0 and __view.clockUncertainty and __view.coverage:find("computer clock",1,true)~=nil'))
check('future-dated history remains preserved without deletion or reassignment',A.ev('__dateBefore==__ns.Canonical(__ns.cdb.reputationTracker)'))
A.ex('__snapshotG=__ns.Canonical(__ns.G());__snapshotOut=__ns.Canonical(__out);__ns.GetReputationTracker();__ns.SetReputationNote(72,"Private only")')
check('personal history preferences never enter guild records or addon sends',A.ev('__snapshotG==__ns.Canonical(__ns.G()) and __snapshotOut==__ns.Canonical(__out)'))
A.ex('__setupRep();__ns.SetReputationCategory(72,"all")')
check('custom category named all is an exact filter rather than special alias',A.ev('#__ns.GetReputationTracker({category="all"}).rows==1 and __ns.GetReputationTracker({category="all"}).rows[1].id==72'))
A.ex('__setupRep();local d=date("*t",__ns.Now());d.hour,d.min,d.sec,d.isdst=0,0,0,nil;local ds=time(d);d=date("*t",ds);d.day=d.day+1;d.isdst=nil;local finish=time(d);__ns.cdb.reputationTracker.scopes[__scope].daily[ds-1800]={finish=finish-1800,factions={[72]={gained=123,lost=2}}};__coarseBefore=__ns.Canonical(__ns.cdb.reputationTracker);__view=__ns.GetReputationTracker()')
check('partial retained local day cannot claim an exact Today total after timezone shift',A.ev('__rep(72).history.today.available==false and __rep(72).history.today.coarse and __rep(72).history.today.net==nil and __view.clockUncertainty'))
check('whole retained day remains exact in wider fully covering local-date range',A.ev('__rep(72).history.week.available and __rep(72).history.week.net==121'))
check('overlapping daily precision warning preserves original history',A.ev('__coarseBefore==__ns.Canonical(__ns.cdb.reputationTracker) and __view.coverage:find("not split or guessed",1,true)~=nil'))
A.ex('__setupRep();__repRows[3].currentStanding=4100;__ns.RefreshReputationTracker();__wall=__ns.Now;__ns.Now=function() return nil end;__repRows[3].currentStanding=4200;__ns.RefreshReputationTracker();__view=__ns.GetReputationTracker()')
check('missing wall clock never labels all-time saved reputation as Today',A.ev('__rep(72).history.today.available==false and __rep(72).history.today.net==nil and __rep(72).session.gained==200 and __view.clockUncertainty'))
A.ex('__ns.Now=__wall;__view=__ns.GetReputationTracker()')
check('undated observed session change remains explicit and is not invented into a saved day',A.ev('__rep(72).history.today.available==false and __ns.cdb.reputationTracker.scopes[__scope].daily[next(__ns.cdb.reputationTracker.scopes[__scope].daily)].factions[72].gained==100 and __view.coverage:find("not assigned",1,true)~=nil'))
check('all actual event fixtures produce no handler errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
