"""B05 real explanation controls preserve search and only change selected filters."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''__ITEMS[30000]='Linen Pack';__ITEMS[30001]='Bound Pack';__ITEMS[30002]='Mystery Pack'
__entries={}
for i=30000,30002 do __entries[# __entries+1]={key='item:'..i,item=i,prof='Tailoring',crafters={{who='Tyler Baker',prof='Tailoring'}}} end
__ns.RecipeIndex=function() return __entries end
__ns.FindRecipe=function(key) for _,e in ipairs(__entries) do if e.key==key then return e end end end
__ns.IsBoP=function(item) return item==30001 end
__ns.RecipeUseStatus=function(e) if e.item==30002 then return nil,'Requirements not confirmed' end return true end
__ns.UI:Show();__ns.UI:SetView('recipes');__ns.UI.state.recipes.usable=true;__ns.UI.state.recipes.online=true
__ns.UI.search:SetText('Pack');__ns.UI:Refresh();__ns.UI.recipeReviewChip:Click()
function __reviewText() local d=__ns.UI.details;local t={} for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t,' / ') end
function __reviewClick(label) local d=__ns.UI.details for i=1,d.used.btn do local b=d.pools.btn[i] if b.text:GetText()==label then b:Click();return true end end end
''')
check('actual toolbar opens the explanation panel',A.ev('__ns.UI.details.kind')=='recipereview')
check('panel reconciles full catalog and primary hidden counts','3 catalog entries' in A.ev('__reviewText()') and '2 hidden' in A.ev('__reviewText()'))
check('panel distinguishes binding and unconfirmed requirements','Bind-on-pickup output' in A.ev('__reviewText()') and 'Character requirements unconfirmed' in A.ev('__reviewText()'))
check('opening review does not clear search or active filters',A.ev('__ns.UI.search:GetText()=="Pack" and __ns.UI.state.recipes.usable and __ns.UI.state.recipes.online'))
A.ex("__reviewClick('Show requirement exclusions')")
check('explicit requirement reveal changes only reveal state',A.ev('__ns.UI.state.recipes.showExcluded and __ns.UI.state.recipes.usable and __ns.UI.state.recipes.online and __ns.UI.search:GetText()=="Pack"'))
check('BoP remains hidden after requirement reveal','1 hidden' in A.ev('__reviewText()') and 'Bound Pack' in A.ev('__reviewText()'))
A.ex("__reviewClick('Include offline crafters')")
check('one scoped filter action preserves query and other choices',A.ev('not __ns.UI.state.recipes.online and __ns.UI.state.recipes.usable and __ns.UI.state.recipes.showExcluded and __ns.UI.search:GetText()=="Pack"'))
A.ex("__reviewClick('Inspect recipe')")
check('excluded preview opens the existing specific recipe detail',A.ev('__ns.UI.details.kind')=='recipe' and A.ev('__ns.UI.details.key')=='item:30001')
check('bound-output inspection does not offer a bank request shortcut',not A.ev('__reviewClick("Request one from the bank")'))
check('inspection preserves the original search',A.ev('__ns.UI.search:GetText()')=='Pack')
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
