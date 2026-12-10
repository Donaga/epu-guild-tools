"""Foundation UI: multiple toolbar rows, requirement explanations and stock provenance."""
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(20)
A.ex('''
__ns.UI:Show(); __ns.UI:SetView('recipes')
__bar=__ns.UI.bars.recipes
for i=1,14 do
 local b=__ns.InterfaceButton(__bar,'Long translated filter label '..i,180,22)
 b.text:SetText('Long translated filter label '..i)
 __bar:Add(b,'left')
end
__bar:Fit(240)
''')
check('toolbar supports more than two rows',A.ev('__bar.rowCount')>2)
check('every wrapped row stays within measured width',A.ev('(function() for _,w in pairs(__bar.rowWidths) do if w>240 then return false end end return true end)()'))
A.ex('__ns.UI.mainWidth=240; __ns.UI:Refresh()')
check('toolbar reserves height for every row',A.ev('__bar:GetParent():GetHeight()')>=A.ev('__bar.rowCount')*22)
A.ex('''__ns.UI:CloseDetails(); __cls={[30000]={4,'Plate'}}; __ITEMS[30000]='Example Armor'
__white={r=1,g=1,b=1}; __red={r=1,g=.1,b=.1}
ITEM_MIN_LEVEL='Requires Level %d'; ITEM_CLASSES_ALLOWED='Classes: %s'
ITEM_REQ_SKILL='Requires %s (%d)'; ITEM_SPELL_TRIGGER_ONEQUIP='Equip: %s'
__tip={lines={{leftText='Example Armor'}, {leftText='Plate',leftColor=__white}, {leftText='Equip: Reduces movement speed',leftColor=__red}}}
C_TooltipInfo={GetItemByID=function() return __tip end}
''')
check('ambiguous red effects remain unconfirmed rather than admitted',A.ev('(__ns.RecipeUseStatus({item=30000}))') is None)
A.ex("__tip.lines[3]={leftText='-5 Stamina',leftColor=__red}")
check('known negative stat is not a use restriction',A.ev('(__ns.RecipeUseStatus({item=30000}))') is True)
A.ex("__tip.lines[3]={leftText='Use: Requires Engineering (100)',leftColor=__red}")
check('red activated-effect requirement is never admitted as usable',A.ev('(__ns.RecipeUseStatus({item=30000}))') is None)
A.ex("__tip.lines[3]={leftText='Requires Engineering (100)',leftColor=__red}")
check('actual red requirement remains excluded',A.ev('(__ns.RecipeUseStatus({item=30000}))') is False)
A.ex("__tip.lines[3]={leftText='Unfamiliar red restriction',leftColor=__red}")
check('unrecognized red data stays unknown',A.ev('(__ns.RecipeUseStatus({item=30000}))') is None)
A.ex("__ns.G().recipes['Chris Baker']={t=__now,profs={Blacksmithing={rank=100,items={30000}}}}; __ns.recipeIndex=nil; __ns.UI.state.recipes.usable=true; __ns.UI:Refresh(); __ns.UI.recipeExcludedChip:Click()")
check('excluded recipes can be shown with a concrete reason',A.ev('__ns.UI.recipeTotal')==1 and 'Unrecognized red' in A.ev('__ns.UI.rows[1].data.sub'))
A.ex("__ns.G().bank['Epu Bank']={v=__now,bankTime=__now-7200,items={[2589]=20}}; __ns.UI:SetView('bank'); __ns.UI:OpenDetails('item',2589)")
text=A.ev('(function() local t={} local d=__ns.UI.details for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t," / ") end)()')
check('item action panel names holder and snapshot age','Epu Bank' in text and '2 h ago' in text)
check('decision panel explains recorded versus available','available' in text and 'estimates' in text)
check('no duplicate provenance footer section',text.count('Epu Bank: 20 - recorded stock')==1)
A.ex('''MailFrame._shown=true; __ns.cdb.bankAlt=true; __money=100000
GetSendMailMoney=function() return 0 end; GetSendMailCOD=function() return 0 end
GetSendMailPrice=function() return 30 end
__ns.G().requests={preview={who='Tyler Baker',item=2589,qty=3,status='approved',t=__now,u=__now}}
__bags[0]={{2589,20}}
__ns.UI:OpenDetails('membermail','Tyler Baker')
function __dettext() local t={} local d=__ns.UI.details for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t,' / ') end
function __detclick(label)
 local d=__ns.UI.details
 for i=1,d.used.btn do local b=d.pools.btn[i] if b.text:GetText()==label then b:Click(); return true end end
end
''')
check('combined preview names full recipient and expected quantities','Mail to: Tyler Baker' in A.ev('__dettext()') and '3 of 3' in A.ev('__dettext()'))
A.ex("__detclick('Prepare draft')")
check('prepare opens actual draft review',A.ev('__ns.UI.details.kind')=='membermaildraft')
check('actual review shows game postage and recipient','Actual recipient: Tyler Baker' in A.ev('__dettext()') and 'Actual postage:' in A.ev('__dettext()'))
A.ex("SendMailNameEditBox:SetText('Pip Baker'); __detclick('Recheck actual draft')")
check('UI recheck exposes changed recipient warning','Recipient changed' in A.ev('__dettext()'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)

