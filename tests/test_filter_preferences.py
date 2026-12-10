"""Character-only, allowlisted preferences survive reload without retaining private UI state."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(1)
A.ex('''
__ns.cdb.guideBookmarks={private='keep'}
__ns.UI.state.recipes.prof='Tailoring'; __ns.UI.state.recipes.category='Bags'
__ns.UI.state.recipes.level='mine'; __ns.UI.state.recipes.usable=true
__ns.UI.state.recipes.crafter='A Private Person'; __ns.UI.state.recipes.query='private search'
__ns.SavePageFilters('recipes',__ns.UI.state.recipes)
__ns.SavePageFilters('activities',{kind='events',mine=true,near=false,eventDate='2026-12-11',draft={title='private'}})
__ns.SavePageFilters('market',{source='tsm',craftMode=true,skillOnly=false,buySort='roi',professionFilter=164,gatherFilter=186,guildScope=true,guildProfession='Blacksmithing',selected={item=123},cap=900})
''')
check('recipe preference values stored',A.ev('__ns.cdb.pageFilters.pages.recipes.prof=="Tailoring" and __ns.cdb.pageFilters.pages.recipes.usable'))
check('crafter names and search text excluded',A.ev('__ns.cdb.pageFilters.pages.recipes.crafter==nil and __ns.cdb.pageFilters.pages.recipes.query==nil'))
check('dated activity selection and drafts remain transient',A.ev('__ns.cdb.pageFilters.pages.activities.eventDate==nil and __ns.cdb.pageFilters.pages.activities.draft==nil'))
check('market preferences exclude selected item and spending cap',A.ev('__ns.cdb.pageFilters.pages.market.selected==nil and __ns.cdb.pageFilters.pages.market.cap==nil'))
A.ex('''
__saved=__ns.cdb.pageFilters
__loaded={crafter='session person'}
__ns.LoadPageFilters('recipes',__loaded)
''')
check('reloaded preferences retain level and usability',A.ev('__loaded.prof=="Tailoring" and __loaded.category=="Bags" and __loaded.level=="mine" and __loaded.usable'))
check('load does not replace unrelated session state',A.ev('__loaded.crafter=="session person"'))
A.ex('__loaded.category="Sword"')
check('loaded state is detached from saved state',A.ev('__ns.cdb.pageFilters.pages.recipes.category=="Bags"'))
A.ex('__ns.UI.state.recipes.category="Plate"')
check('saved snapshot detached from live UI state',A.ev('__ns.cdb.pageFilters.pages.recipes.category=="Bags"'))
A.ex('__ns.ClearPageFilters("recipes",__loaded)')
check('clear resets only selected page defaults',A.ev('__loaded.prof==nil and __loaded.category==nil and __loaded.level==nil and __loaded.usable==false and __loaded.crafter=="session person"'))
check('clear preserves other page preferences and bookmarks',A.ev('__ns.cdb.pageFilters.pages.activities.kind=="events" and __ns.cdb.pageFilters.pages.market.buySort=="roi" and __ns.cdb.guideBookmarks.private=="keep"'))
check('clear removes saved page so stale filters cannot return',A.ev('__ns.cdb.pageFilters.pages.recipes==nil and not __ns.LoadPageFilters("recipes",{})'))
A.ex('''
__ns.cdb.pageFilters=__saved
__ns.cdb.pageFilters.pages.recipes={prof={},category='bad|escape',level=999,usable='yes',online=true,showExcluded=true}
__bad={prof='stale',category='stale',level='soon',usable=true}
__ns.LoadPageFilters('recipes',__bad)
''')
check('invalid filters fall back to defaults rather than hide all rows',A.ev('__bad.prof==nil and __bad.category==nil and __bad.level==nil and __bad.usable==false and __bad.online and __bad.showExcluded'))
A.ex('''
__ns.SavePageFilters('market',{source='unknown',buySort='buy-all',professionFilter=0/0,gatherFilter=123,skillOnly='yes',craftSort='bad'})
__market={}; __ns.LoadPageFilters('market',__market)
''')
check('invalid market options and NaN fail closed',A.ev('__market.source==nil and __market.buySort==nil and __market.professionFilter==nil and __market.gatherFilter==nil and __market.skillOnly==true and __market.craftSort==nil'))
check('unknown pages cannot be persisted',not A.ev('__ns.SavePageFilters("officer",{secret="private"})'))
A.ex('__ns.cdb.pageFilters={version=99,pages={recipes={prof="Future"}}}')
check('unknown future version is not loaded',not A.ev('__ns.LoadPageFilters("recipes",{})'))
check('unknown future version is not overwritten',not A.ev('__ns.SavePageFilters("recipes",{prof="Tailoring"})'))
check('unknown future version clear is nondestructive',not A.ev('__ns.ClearPageFilters("recipes",__bad)') and A.ev('__ns.cdb.pageFilters.version==99 and __ns.cdb.pageFilters.pages.recipes.prof=="Future"'))
A.ex('''
__characterA=__ns.cdb
__ns.cdb={}; __other={}
__ns.LoadPageFilters('activities',__other)
''')
check('a new character has no previous character filters',A.ev('__other.kind==nil and __ns.cdb.pageFilters==nil'))
A.ex('__ns.SavePageFilters("activities",{kind="kits",mine=false,near=true})')
check('saving another character does not modify the first',A.ev('__characterA.pageFilters.version==99 and __ns.cdb.pageFilters.pages.activities.kind=="kits"'))
A.ex('__ns.cdb=nil')
check('saving before SavedVariables readiness is safe',not A.ev('__ns.SavePageFilters("recipes",{})'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
