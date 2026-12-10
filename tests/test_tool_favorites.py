"""A09 favorites use real launcher controls and character SavedVariables startup."""
from simcore import *
from pathlib import Path
import json
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''
__ns.ShowToolLauncher()
function __pin(id)
 local w=EPUGuildToolLauncher
 for _,b in ipairs(w.pinButtons) do if b:IsShown() and b.toolID==id then b:Click();return true end end
 return false
end
function __open(id)
 local w=EPUGuildToolLauncher
 for _,b in ipairs(w.buttons) do if b:IsShown() and b.toolID==id then b:Click();return true end end
 return false
end
''')
check('existing launcher opens with pin controls',A.ev('EPUGuildToolLauncher:IsShown() and EPUGuildToolLauncher.pinButtons[1]:IsShown()'))
A.ex("EPUGuildToolLauncher.search:SetText('market');EPUGuildToolLauncher:Refresh()")
check('actual Pin button saves allowlisted tool ID',A.ev("__pin('market')") is True and A.ev("__ns.IsToolFavorite('market')") is True)
check('pin control changes to Unpin',A.ev("EPUGuildToolLauncher.pinButtons[1].text:GetText()")=='Unpin')
A.ex("EPUGuildToolLauncher.search:SetText('vault');EPUGuildToolLauncher:Refresh();__pin('vault');EPUGuildToolLauncher.search:SetText('')")
check('pinned tools move first in insertion order',A.ev("EPUGuildToolLauncher.buttons[1].toolID")=='market' and A.ev("EPUGuildToolLauncher.buttons[2].toolID")=='vault')
check('favorite IDs never expand into main navigation entries',A.ev('__ns.UI.nav.market~=nil and __ns.UI.nav.toolFavorites==nil'))
A.ex('EPUGuildToolLauncher.favorites:Click()')
check('actual Favorites filter displays only pinned tools',A.ev('#__ns.ToolLauncherCommands("",true)')==2 and A.ev('EPUGuildToolLauncher.favoritesOnly'))
A.ex("EPUGuildToolLauncher.search:SetText('vault')")
check('search combines with favorites filter',A.ev('#__ns.ToolLauncherCommands("vault",true)')==1 and A.ev('EPUGuildToolLauncher.buttons[1].toolID')=='vault')
A.ex("__pin('vault')")
check('actual Unpin immediately removes favorite-only result',not A.ev("__ns.IsToolFavorite('vault')") and A.ev('EPUGuildToolLauncher.empty:IsShown()'))
check('empty favorites explains recovery','Turn Favorites off' in A.ev('EPUGuildToolLauncher.empty:GetText()'))
A.ex('EPUGuildToolLauncher.favorites:Click()')
check('turning favorites off restores ordinary search results',A.ev('EPUGuildToolLauncher.buttons[1]:IsShown()') and A.ev('EPUGuildToolLauncher.buttons[1].toolID')=='vault')
A.ex("EPUGuildToolLauncher.search:SetText('market');__open('market')")
check('favorite Open still runs existing market destination',A.ev('__ns.UI.view')=='market' and not A.ev('EPUGuildToolLauncher:IsShown()'))
A.ex("__ns.ShowToolLauncher();EPUGuildToolLauncher.search:SetText('talents');EPUGuildToolLauncher.search.onEnter()")
check('Enter on a unique ordinary result still opens guides',A.ev('__ns.UI.view')=='membertools')
A.ex('__ns.ShowToolLauncher();EPUGuildToolLauncher.search:SetText("");EPUGuildToolLauncher.next:Click()')
check('Next still pages through all tools',A.ev('EPUGuildToolLauncher.page')==2)
A.ex('EPUGuildToolLauncher.previous:Click()')
check('Previous still restores first page',A.ev('EPUGuildToolLauncher.page')==1)
A.ex("__ns.SetToolFavorite('vault',true)")
ids=A.ev('__ns.ToolFavoriteIds()')
values=[ids[i] for i in range(1,len(ids)+1)]
char_save='EPUGuildCharDB={toolFavorites={version=1,ids={'+','.join(json.dumps(value) for value in values)+'}}}'
R=L.LuaRuntime(unpack_returned_tuples=True)
R.execute(Path(HERE,'stubs.lua').read_text(encoding='utf-8'))
R.execute('__name="Chris Baker";__rankName="Officer";__rankIndex=1;__roster={{"Chris Baker","Officer",1}}')
R.execute(char_save)
R.execute('__load('+json.dumps(ADDON)+')')
check('favorites survive actual fresh addon initialization from character SavedVariables',R.eval('__ns.IsToolFavorite("market") and __ns.IsToolFavorite("vault")'))
check('fresh initialization preserves saved pin order',R.eval('__ns.ToolLauncherCommands("",false)[1][3]')=='market')
A.ex('__characterA=__ns.cdb;__ns.cdb={};__ns.ShowToolLauncher()')
check('another character starts without first character favorites',A.ev('#__ns.ToolFavoriteIds()')==0 and A.ev('EPUGuildToolLauncher.favoritesOnly') is False)
A.ex("__ns.SetToolFavorite('guides',true)")
check('second character favorites do not change first character',A.ev('__characterA.toolFavorites.ids[1]')=='market' and A.ev('__ns.cdb.toolFavorites.ids[1]')=='guides')
A.ex('__ns.cdb=__characterA;EPUGuildToolLauncher:Refresh()')
check('switching character restores that character pin list',A.ev('EPUGuildToolLauncher.buttons[1].toolID')=='market')
A.ex('__favoriteSnapshot=__ns.Canonical(__ns.cdb.toolFavorites)')
check('unknown arbitrary command cannot be pinned',A.ev("(__ns.SetToolFavorite('ginvite Private Person',true))") is False)
check('private names cannot become favorite IDs',A.ev("(__ns.SetToolFavorite('A Private Person',true))") is False)
check('invalid changes leave existing preferences untouched',A.ev('__ns.Canonical(__ns.cdb.toolFavorites)==__favoriteSnapshot'))
check('favorite read returns a detached array',A.ev('(function() local ids=__ns.ToolFavoriteIds();ids[1]="bank";return __ns.ToolFavoriteIds()[1]=="market" end)()'))
A.ex('__ns.cdb.toolFavorites={version=1,ids={"market","market","A Private Person",{},"vault"}}')
check('duplicate and malformed IDs are safely excluded',A.ev('#__ns.ToolFavoriteIds()')==2)
A.ex('__ns.cdb.toolFavorites={version=99,ids={"market"}};__future=__ns.Canonical(__ns.cdb.toolFavorites)')
check('future format is not loaded or overwritten',A.ev('#__ns.ToolFavoriteIds()')==0 and A.ev("(__ns.SetToolFavorite('bank',true))") is False and A.ev('__ns.Canonical(__ns.cdb.toolFavorites)==__future'))
A.ex('__ns.cdb.toolFavorites=nil;__all=__ns.WorkflowCommands("");for i=1,12 do assert(__ns.SetToolFavorite(__all[i][3],true)) end')
check('favorite store is bounded at twelve allowlisted tools',A.ev('#__ns.ToolFavoriteIds()')==12 and A.ev('(__ns.SetToolFavorite(__all[13][3],true))') is False)
A.ex('__ns.SetToolFavorite(__all[1][3],false)')
check('unpin frees a place without clearing other favorites',A.ev('#__ns.ToolFavoriteIds()')==11 and A.ev('(__ns.SetToolFavorite(__all[13][3],true))') is True)
check('favorites stay outside guild and account settings',A.ev('__ns.G().toolFavorites==nil and __ns.db.settings.toolFavorites==nil'))
A.ex('__ns.cdb=nil')
check('favorite writes before character readiness fail safely',A.ev("(__ns.SetToolFavorite('market',true))") is False and A.ev('#__ns.ToolFavoriteIds()')==0)
check('launcher and favorites produce no runtime errors',(A.ev('__errors') or 0)==0)
if check.failed:sys.exit(1)
