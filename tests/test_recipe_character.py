"""Character-level and personal eligibility are output requirements, not recipe rank."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(20)
A.ex('''
__reqlevel={[30000]=0,[30001]=20,[30002]=21,[30003]=25,[30004]=26,[30005]=10,[30006]=10,[30007]=10,[30008]=10}
__cls={}; for i=30000,30008 do __cls[i]={4,'Armor'} end
__cls[30007]={2,'Swords'}; __cls[30000]={1,'Bag'}; __cls[30005]={7,'Cloth'}; __cls[30008]={0,'Potion'}
__ns.G().recipes['Chris Baker']={t=__now,profs={Tailoring={rank=200,items={30000,30001,30002,30003,30004,30005,30006,30007,30008},spells={'Enchant Bracer - Health'}}}}
__ns.recipeIndex=nil
__white={r=1,g=1,b=1}; __red={r=1,g=.1,b=.1}
C_PlayerInfo={CanUseItem=function() error('restricted API must not be called') end}
__tip={}
for i=30000,30008 do __tip[i]={lines={{leftText='Item title',leftColor=__red},{leftText='Requirements',leftColor=__white}}} end
C_TooltipInfo={GetItemByID=function(id) return __tip[id] end}
__ns.UI:Show(); __ns.UI:SetView('recipes')
''')
check('no level restriction starts with all outputs/services',A.ev('__ns.UI.recipeTotal')==10)
A.ex('__ns.UI.recipeLevelChip:Click(); for _,r in ipairs(EPUGuildMenu.rows) do if r.value=="mine" then r:Click();break end end')
check('My level includes equal-level and no-level items',A.ev('__ns.UI.recipeTotal')==6)
check('required level displayed on recipe rows',A.ev('(function() for _,r in ipairs(__ns.UI.rows) do if r:IsShown() and r.data.item==30001 then return r.data.sub:find("Requires level 20",1,true)~=nil end end end)()'))
A.ex('__ns.UI.state.recipes.level="soon"; __ns.UI:Refresh()')
check('next five levels include 21 and 25 but exclude 26',A.ev('__ns.UI.recipeTotal')==2)
A.ex('__ns.UI.state.recipes.level=21; __ns.UI:Refresh()')
check('level band uses required level rather than item level or crafting rank',A.ev('__ns.UI.recipeTotal')==3)
A.ex('__ns.UI.clearFilters:Click(); __ns.UI.recipeUsableChip:Click()')
check('Usable now excludes higher-level items, materials and services',A.ev('__ns.UI.recipeTotal')==5)
check('item title quality color is not an eligibility restriction',A.ev('(__ns.RecipeUseStatus({item=30000}))') is True)
A.ex("__tip[30006].lines[2]={leftText='Classes: Mage',leftColor=__red}; __ns.UI:Refresh()")
check('class-restricted equipment excluded',A.ev('__ns.UI.recipeTotal')==4)
A.ex("__tip[30007].lines[2]={leftText='One-Hand',leftColor=__white,rightText='Swords',rightColor=__red}; __ns.UI:Refresh()")
check('untrained weapon proficiency excluded from right tooltip column',A.ev('__ns.UI.recipeTotal')==3)
A.ex("__tip[30008].lines[2]={leftText='Requires Alchemy (100)',leftColor=__red}; __ns.UI:Refresh()")
check('profession requirement excludes otherwise level-appropriate consumable',A.ev('__ns.UI.recipeTotal')==2)
A.ex('__tip[30001]=nil; __ns.UI:Refresh()')
check('unknown tooltip is excluded and counted',A.ev('__ns.UI.recipeTotal')==1 and A.ev('__ns.UI.recipeUnknown')==2)
check('footer explains conservative eligibility and services','unconfirmed' in A.ev('__ns.UI.footerText:GetText()'))
A.ex('__tip[30001]={lines={{leftText="Item title"},{leftText="Armor"}}}; __ns.UI:Refresh()')
check('missing tooltip colors are unknown, not proof of eligibility',A.ev('__ns.UI.recipeTotal')==1)
A.ex('__tip[30001].lines[2].leftColor=__white; __ns.UI.search:SetText("30001")')
check('usability combines with text search',A.ev('__ns.UI.recipeTotal')==1)
A.ex('__ns.UI.search:SetText(""); __ns.UI.state.recipes.category="Bags"; __ns.UI.state.recipes.level="mine"; __ns.UI:Refresh()')
check('category, level and usability intersect',A.ev('__ns.UI.recipeTotal')==1)
A.ex('C_TooltipInfo=nil; __ns.UI.state.recipes.category=nil; __ns.UI:Refresh()')
check('missing API does not claim usability or crash',A.ev('__ns.UI.recipeTotal')==0)
A.ex('__ns.UI.clearFilters:Click()')
check('empty search clears stale eligibility count',A.ev('__ns.UI.recipeUnknown')==0)
check('clear resets level and usability',A.ev('__ns.UI.state.recipes.level==nil and not __ns.UI.state.recipes.usable'))
check('clearing filters restores services and materials',A.ev('__ns.UI.recipeTotal')==10)
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
