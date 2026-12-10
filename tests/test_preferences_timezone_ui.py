"""Actual page controls persist scoped filters and resolve ambiguous event times."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''__ns.UI:Show();__ns.UI:SetView('recipes')
__ns.UI.recipeUsableChip:Click();__ns.UI.onlineChip:Click()
__ns.UI.state.activities.kind='events';__ns.UI.state.activities.mine=true;__ns.UI:Refresh()
''')
check('actual recipe buttons persist character preferences',A.ev('__ns.cdb.pageFilters.pages.recipes.usable and __ns.cdb.pageFilters.pages.recipes.online'))
A.ex("__ns.UI:SetView('news');__ns.UI.nav.activities:Click()")
check('activities sidebar respects saved board instead of forcing all',A.ev('__ns.UI.state.activities.kind')=='events')
A.ex('''__ns.UI.state.recipes.usable=false;__ns.UI.state.recipes.online=false
__fire('PLAYER_LOGIN')''')
check('login restores saved recipe filter choices',A.ev('__ns.UI.state.recipes.usable and __ns.UI.state.recipes.online'))
A.ex('''__ns.cdb.guideBookmarks={private='retain'};__ns.UI:SetView('recipes')
__ns.UI.search:SetText('private search');__ns.UI:Refresh();__ns.UI.clearFilters:Click()
''')
check('clear filters resets visible recipe choices',A.ev('not __ns.UI.state.recipes.usable and not __ns.UI.state.recipes.online'))
check('recipe clear preserves activities and private bookmarks',A.ev('__ns.cdb.pageFilters.pages.activities.kind=="events" and __ns.cdb.guideBookmarks.private=="retain"'))
check('search remains excluded from saved data',A.ev('__ns.cdb.pageFilters.pages.recipes.query==nil'))
B=Client('Tyler Baker')
check('another character does not inherit filter preferences',not B.ev('__ns.UI.state.recipes.usable'))
A.ex('''__ns.cdb.pageFilters.pages.market={source='tsm',craftMode=true,skillOnly=false,craftSort='skill',guildScope=true}
__ns.UI:SetView('market')''')
check('market restores actual craft/scope controls',A.ev('EPUGuildGatheringMarket.scope.text:GetText()')=='Scope: Guild')
A.ex("EPUGuildGatheringMarket.gatherTab:Click()")
check('actual gather click persists mode',A.ev('__ns.cdb.pageFilters.pages.market.craftMode') is False)
A.ex('''__ns.UI:SetView('activities');__ns.UI:OpenDetails('eventform','new')
function __clickLabel(label)
 local d=__ns.UI.details
 for i=1,d.used.btn do local b=d.pools.btn[i] if b.text:GetText()==label then b:Click();return true end end
end
function __detailText()
 local d=__ns.UI.details;local t={}
 for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end
 return table.concat(t,' / ')
end
__realChoices=__ns.EventLocalChoices;__realParse=__ns.ParseEventLocal
__ns.EventLocalChoices=function(text)
 if text=='2030-11-03 01:30' then return 'ambiguous',{__now+3600,__now+7200} end
 if text=='2030-03-10 02:30' then return 'gap',{} end
 return __realChoices(text)
end
__ns.ParseEventLocal=function(text,occurrence)
 if text=='2030-11-03 01:30' then
  return occurrence=='earlier' and __now+3600 or occurrence=='later' and __now+7200 or nil
 end
 if text=='2030-03-10 02:30' then return nil end
 return __realParse(text,occurrence)
end
__ns.UI.details.pools.box[4]:SetText('2030-11-03 01:30')
''')
check('actual form explains both repeated-time instants','occurs twice' in A.ev('__detailText()') and 'Earlier UTC' in A.ev('__detailText()'))
A.ex("__beforeEvents=0;for _ in pairs(__ns.G().guildEvents) do __beforeEvents=__beforeEvents+1 end;__clickLabel('Create event')")
check('save refuses unresolved repeated local clock',A.ev('(function() local n=0 for _ in pairs(__ns.G().guildEvents) do n=n+1 end return n end)()')==A.ev('__beforeEvents'))
A.ex("__clickLabel('Later occurrence')")
check('explicit later choice updates preview','Chosen: later occurrence' in A.ev('__detailText()'))
A.ex("__ns.UI.details.pools.box[4]:SetText('2030-03-10 02:30')")
check('gap explains nonexistent local time','does not exist' in A.ev('__detailText()'))
A.ex("__ns.UI.details.pools.box[4]:SetText('2030-11-03 01:30')")
check('changing start invalidates previous overlap choice','occurs twice' in A.ev('__detailText()'))
A.ex("__clickLabel('Earlier occurrence');__clickLabel('Create event')")
check('actual save uses explicitly selected shared instant',A.ev('(function() for _,e in pairs(__ns.G().guildEvents) do if e.starts==__now+3600 then return true end end return false end)()'))
A.ex("__ns.UI:OpenDetails('eventform','new');__clickLabel('Choose type')")
check('pooled buttons are reenabled for the next panel',A.ev('(function() local d=__ns.UI.details for i=1,d.used.btn do local b=d.pools.btn[i] if b.text:GetText()=="Choose type" then return b:IsEnabled() end end end)()') is not False)
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
