"""Personal dungeon boundaries, exact money and retention."""
from simcore import *
SETUP=r"""
__kind='none';__instance=36;__difficulty=1;__dungeon='The Deadmines'
IsInInstance=function()return __kind~='none',__kind end
GetInstanceInfo=function()return __dungeon,__kind,__difficulty,'Normal',5,false,false,__instance end
LOOT_ITEM_SELF='You receive loot: %s.'
LOOT_ITEM_SELF_MULTIPLE='You receive loot: %sx%d.'
"""
A=Client('Chris Baker',setup=SETUP);clients[A.name]=A
A.ex(r"""
function __drop(id,n,line)
 local msg=n==1 and string.format(LOOT_ITEM_SELF,__link(id)) or string.format(LOOT_ITEM_SELF_MULTIPLE,__link(id),n)
 __fire('CHAT_MSG_LOOT',msg,'Chris Baker',nil,nil,nil,nil,nil,nil,nil,nil,line)
end
function __enter(kind,id)
 __kind=kind;__instance=id or __instance;__fire('ZONE_CHANGED_NEW_AREA')
end
function __active() local r=__ns.GetDungeonRuns();return r end
function __cash(n,source)
 if source then __fire(source) end
 __money=__money+n;__fire('PLAYER_MONEY')
end
""")
check('outdoor view has no active run',A.ev('__active()') is None)
A.ex('__drop(2589,3,1);__enter("raid")')
check('outdoor drops and raids do not start runs',A.ev('__active()') is None)
A.ex('__enter("party");__drop(2589,3,2);__drop(2589,1,3);__drop(2589,1,3)')
check('personal stack plus single recorded once per line ID',A.ev('__active().items[2589].count')==4)
A.ex('__drop(2589,1,4)')
check('identical real drops with different IDs count',A.ev('__active().units')==5)
A.ex('__fire("CHAT_MSG_LOOT","Tyler Baker receives loot: "..__link(2589).."x9.");__fire("CHAT_MSG_LOOT","You create: "..__link(2589)..".")')
check('other players and crafts excluded',A.ev('__active().units')==5)
A.ex('__fire("ENCOUNTER_LOOT_RECEIVED",1,2589,__link(2589),5,"Chris Baker")')
check('encounter event does not duplicate chat loot',A.ev('__active().units')==5)
A.ex('__cash(1234,"CHAT_MSG_MONEY")')
check('real gold delta reaches run once',A.ev('__active().gold')==1234)
check('gold ledger records one matching transaction',A.ev('(function()local n=0 for _,e in ipairs(__ns.db.goldTracker.entries)do if e.delta==1234 then n=n+1 end end return n end)()')==1)
A.ex('__cash(100,"QUEST_TURNED_IN");__ns.RecordDungeonGold(-50,"repair");__ns.RecordDungeonGold(900,"trade");__ns.RecordDungeonGold(500,"guildbank");__ns.RecordDungeonGold(-500,"alts")')
check('loot/quest gold and repairs separate',A.ev('__active().gold')==1334 and A.ev('__active().repairs')==50)
check('trade separate and bank/alt transfers excluded',A.ev('__active().otherNet')==900)
A.ex('__ns.RecordDungeonGold(0/0,"loot");__ns.RecordDungeonGold(math.huge,"loot");issecretvalue=function(v)return type(v)=="table" end;__ns.RecordDungeonGold({},"loot");__fire("CHAT_MSG_LOOT",{});issecretvalue=nil')
check('secret and nonfinite observations ignored',A.ev('__active().gold')==1334)
tick(65)
check('inside elapsed time measured',A.ev('__active().seconds')>=65)
A.ex('__enter("none");__cash(200,"CHAT_MSG_MONEY");__drop(2589,4,8)')
paused=A.ev('__active().seconds');tick(60);A.ex('__enter("party")')
check('brief exit excludes outdoor time, gold and loot',abs(A.ev('__active().seconds')-paused)<1 and A.ev('__active().gold')==1334 and A.ev('__active().units')==5)
A.ex('LOOT_ITEM_SELF_MULTIPLE="Beute: %2$dx %1$s!";__fire("CHAT_MSG_LOOT","Beute: 2x "..__link(4306).."!",nil,nil,nil,nil,nil,nil,nil,nil,nil,9)')
check('localized positional quantities supported',A.ev('__active().items[4306].count')==2)
A.ex('__rows,__estimate,__unknown=__ns.DungeonLootRows(__active())')
check('vendor estimate separate from cash',A.ev('__estimate')==7 and A.ev('__unknown')==0 and A.ev('__active().gold')==1334)
A.ex('__itemInfo=GetItemInfo;GetItemInfo=function()return nil end;__rows,__estimate,__unknown=__ns.DungeonLootRows(__active())')
check('uncached item prices stay unknown',A.ev('__estimate')==0 and A.ev('__unknown')==7)
A.ex('GetItemInfo=__itemInfo;__ns.FinishDungeonRun()')
check('finish saves and suppresses auto restart',A.ev('__active()') is None and A.ev('#__ns.cdb.dungeonRuns.runs')==1)
savedStopped=A.ev('__ns.Serialize(__ns.cdb)')
C=Client('Chris Baker',setup=SETUP+';__kind="party"')
C.rt.globals().__saved=savedStopped
C.ex('__ns.cdb=__ns.Deserialize(__saved)')
check('finish suppression survives reload in same dungeon',C.ev('(function()local r=__ns.GetDungeonRuns();return r==nil end)()'))
check('completed summary keeps exact totals' ,A.ev('__ns.GetDungeonRunSummary(1).gold')==1334 and A.ev('__ns.GetDungeonRunSummary(1).units')==7)
A.ex('__ns.NewDungeonRun();LOOT_ITEM_SELF_MULTIPLE="You receive loot: %sx%d.";__drop(2589,1,10)')
check('new run starts separately',A.ev('__active().units')==1 and A.ev('#__ns.cdb.dungeonRuns.runs')==1)
A.ex('__enter("none")');tick(901);A.ex('__ns.CheckDungeonRun()')
check('long absence finalizes paused run',A.ev('__active()') is None and A.ev('#__ns.cdb.dungeonRuns.runs')==2)
A.ex('__enter("party",33)')
check('different dungeon starts another run',A.ev('__active().id')==33)
A.ex('__fire("PLAYER_LOGOUT")')
check('logout keeps active observations',A.ev('__ns.cdb.dungeonRuns.active.id')==33)
saved=A.ev('__ns.Serialize(__ns.cdb)')
B=Client('Chris Baker',setup=SETUP+';__kind="party";__instance=33')
B.rt.globals().__saved=saved
B.ex('__ns.cdb=__ns.Deserialize(__saved)')
check('reload restores run and saved history',B.ev('__ns.GetDungeonRuns().id')==33 and B.ev('#__ns.cdb.dungeonRuns.runs')==2)
A.ex('for i=1,105 do __ns.NewDungeonRun();__ns.RecordDungeonGold(10,"loot");__ns.FinishDungeonRun()end')
check('recent detail capped at 100 runs',A.ev('#__ns.cdb.dungeonRuns.runs')==100)
check('permanent daily summary survives pruning',A.ev('__ns.GetDungeonRunSummary().gold')==2384)
check('history never enters guild payload','dungeonRuns' not in A.ev('__ns.Serialize(__ns.G())'))
A.ex('SlashCmdList.EPUGUILD("dungeonloot")')
check('slash opens dungeon history',A.ev('EPUGuildDungeonRuns:IsShown()') is True)
A.ex('__ns.OpenGoldTracker()')
check('gold tracker still opens',A.ev('EPUGuildGoldTracker:IsShown()') is True)
A.ex('__labels={};for _,w in ipairs(EPUGuildGoldTracker.pool.used)do if w.text then __labels[w.text:GetText()]=w end end')
check('gold tracker exposes dungeon navigation',A.ev('__labels["Dungeon runs"]~=nil'))
A.ex('__labels["Dungeon runs"]:Click()')
check('navigation opens independent dungeon view',A.ev('EPUGuildDungeonRuns:IsShown()') is True and A.ev('EPUGuildGoldTracker:IsShown()') is False)
A.ex('__realErrorHandler=geterrorhandler;__observerErrors=0;geterrorhandler=function()return function()__observerErrors=__observerErrors+1 end end;__originalDungeonGold=__ns.RecordDungeonGold;__ns.RecordDungeonGold=function()error("synthetic observer failure")end;__beforeEntries=#__ns.db.goldTracker.entries;__cash(27,"CHAT_MSG_MONEY");__ns.RecordDungeonGold=__originalDungeonGold;geterrorhandler=__realErrorHandler')
check('secondary observer failure cannot block the real gold ledger',A.ev('#__ns.db.goldTracker.entries')==A.ev('__beforeEntries')+1 and A.ev('__ns.db.goldTracker.entries[#__ns.db.goldTracker.entries].delta')==27)
print('Dungeon gold:',check.failed,'failed');sys.exit(1 if check.failed else 0)
