"""Recipe search must keep matching rows visible and categories scoped to professions."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(20)
A.ex('''
local g=__ns.G()
local items={}; for i=30000,30100 do items[#items+1]=i end
__ITEMS[30000]='Linen Pack'; __ITEMS[30001]='Wool Pack'
__ITEMS[30002]='Copper Helm'; __ITEMS[30003]='Copper Sword'
g.recipes['Chris Baker']={t=__now,profs={Tailoring={rank=100,items=items},Enchanting={rank=100,spells={'Enchant Bracer - Health'}}}}
g.recipes['Tyler Baker']={t=__now,profs={Alchemy={rank=100,items={30101}}}}
-- The UI captured this global at load; its source stub reads these tables.
__cls={[30000]={1,'Bag'},[30001]={1,'Bag'},[30002]={4,'Plate'},[30003]={2,'Swords'},[30101]={0,'Potion'}}
__ns.recipeIndex=nil
__ns.UI:Show(); __ns.UI:SetView('recipes')
__listScroll=__ns.UI.rows[1]:GetParent():GetParent()
__listScroll:SetHeight(300); __ns.UI:Refresh(); __listScroll:SetVerticalScroll(1800)
__ns.UI.search:SetText('pack')
''')
check('search finds both packs',A.ev('__ns.UI.recipeTotal')==2)
check('search returns matching rows to visible top',A.ev('__listScroll:GetVerticalScroll()')==0)
check('first visible match is a pack', 'Pack' in A.ev('__ns.UI.rows[1].data.title'))
A.ex('__ns.UI.search:SetText(""); __listScroll:SetVerticalScroll(1800); __ns.UI.state.recipes.category="Bags"; __ns.UI:Refresh()')
check('category returns two bags',A.ev('__ns.UI.recipeTotal')==2)
check('filter shrink clamps old scroll offset',A.ev('__listScroll:GetVerticalScroll()')==0)
A.ex('__ns.UI.recipeCategoryChip:Click()')
check('category picker contains bags and consumables', A.ev('(function() local bag,potion=false,false for _,r in ipairs(EPUGuildMenu.rows) do if r:IsShown() then bag=bag or r.value=="Bags"; potion=potion or r.value=="Potion" end end return bag and potion end)()'))
A.ex('EPUGuildMenu:Hide(); __ns.UI.profChip:Click(); for _,r in ipairs(EPUGuildMenu.rows) do if r.value=="Alchemy" then r:Click(); break end end')
check('changing profession resets category',A.ev('__ns.UI.state.recipes.category') is None and A.ev('__ns.UI.recipeTotal')==1)
A.ex('__ns.UI.recipeCategoryChip:Click()')
check('categories include only selected profession outputs',A.ev('(function() local p=false for _,r in ipairs(EPUGuildMenu.rows) do if r:IsShown() then if r.value=="Bags" then return false end p=p or r.value=="Potion" end end return p end)()'))
A.ex('for _,r in ipairs(EPUGuildMenu.rows) do if r.value=="Potion" then r:Click(); break end end; __ns.UI.search:SetText("test item")')
check('category and search combine', A.ev('__ns.UI.recipeTotal')==1)
A.ex('__ns.UI.state.recipes.online=true; __ns.UI:Refresh()')
check('online scope still applies within category',A.ev('__ns.UI.recipeTotal')==1)
A.ex('__ns.UI.profChip:Click(); for _,r in ipairs(EPUGuildMenu.rows) do if r.value=="Enchanting" then r:Click(); break end end; __ns.UI.search:SetText("")')
check('service recipes remain available',A.ev('__ns.UI.recipeTotal')==1)
check('services have an explicit category',A.ev('__ns.RecipeCategory({name="Enchant Bracer - Health"})')=='Enchantments & services')
check('weapon types are separated',A.ev('__ns.RecipeCategory({item=30003})')=='Swords')
check('uncached item metadata remains explicit',A.ev('__ns.RecipeCategory({item=999999})')=='Item info pending')
A.ex('__ns.UI.state.recipes.category="Enchantments & services"; __ns.UI:Refresh(); __ns.UI.clearFilters:Click()')
check('clear filters clears category and profession',A.ev('__ns.UI.state.recipes.category==nil and __ns.UI.state.recipes.prof==nil'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
