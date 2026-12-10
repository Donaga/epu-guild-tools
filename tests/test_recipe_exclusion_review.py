"""Explicit exclusion review matches real recipe rows without altering filters/search."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex("""
__ITEMS[30000]='Linen Pack';__ITEMS[30001]='Iron Sword';__ITEMS[30002]='Bound Pack'
__ITEMS[30003]='Mystery Pack';__ITEMS[30004]='Healing Potion';__ITEMS[30005]='Restricted Pack';__ITEMS[30006]='Offline Bag'
__cls={[30000]={1,'Bag'},[30001]={2,'Swords'},[30002]={1,'Bag'},[30003]={1,'Bag'},[30004]={0,'Potion'},[30005]={1,'Bag'},[30006]={1,'Bag'}}
__reqlevel={[30000]=5,[30001]=30,[30002]=1,[30003]=0,[30004]=3,[30005]=1,[30006]=10}
local alice={who='Chris Baker',prof='Tailoring',diff=nil}
local tyler={who='Tyler Baker',prof='Tailoring',diff=false}
local offline={who='Pip Baker',prof='Tailoring'}
__catalog={
 {key='item:30000',item=30000,prof='Tailoring',crafters={alice,tyler}},
 {key='item:30001',item=30001,prof='Blacksmithing',crafters={offline}},
 {key='item:30002',item=30002,prof='Tailoring',crafters={tyler}},
 {key='item:30003',item=30003,prof='Tailoring',crafters={tyler}},
 {key='spell:Test Enchant',name='Test Enchant',prof='Enchanting',crafters={offline}},
 {key='item:30004',item=30004,prof='Alchemy',crafters={tyler}},
 {key='item:30005',item=30005,prof='Tailoring',crafters={offline}},
 {key='item:30006',item=30006,prof='Tailoring',crafters={offline}}}
__ns.RecipeIndex=function() return __catalog end
__ns.IsBoP=function(item) if item==30002 then return true elseif item==30003 then return nil else return false end end
__ns.IsDesignated=function(who,prof) return who=='Chris Baker' and prof=='Tailoring' end
__rosterExtra['Chris Baker']={[5]=false};__rosterExtra['Pip Baker']={[5]=false}
__ns.roster['Chris Baker'].online=false;__ns.roster['Tyler Baker'].online=true;__ns.roster['Pip Baker'].online=false
__useCalls=0
__ns.RecipeUseStatus=function(e)
 __useCalls=__useCalls+1
 if e.item==30003 or not e.item then return nil,'Requirements unconfirmed' end
 if e.item==30005 then return false,'Requires another class' end
 return true,'Requirements met'
end
__ns.UI:Show();__ns.UI:SetView('recipes')
function __review(state,q)
 __ns.UI.state.recipes=state;__ns.UI.search:SetText(q or '');__ns.UI:Refresh()
 local visible=__ns.UI.recipeTotal;local unknown=__ns.UI.recipeUnknown
 local eligible=__ns.UI.recipeEligible;local excluded=__ns.UI.recipeExcluded
 __useCalls=0
 local r=__ns.RecipeExclusionReview(state,q or '')
 local primary=0;for _,n in pairs(r.primaryCounts) do primary=primary+n end
 return r.visible==visible and r.unknownUse==unknown and r.useEligible==eligible and r.useExcluded==excluded
   and r.visible+r.hidden==r.catalog and primary==r.hidden,r
end
function __entry(report,key) for _,e in ipairs(report.entries) do if e.key==key then return e end end end
__ok,__all=__review({},'')
""")
check('all recipes including BoP reconcile with visible and hidden counts',A.ev('__ok and __all.catalog==8 and __all.shareable==7 and __all.visible==7 and __all.hidden==1'))
check('BoP has one explicit primary reason',A.ev('__all.primaryCounts.bop==1 and __entry(__all,"item:30002").primaryReason=="bop"'))
check('unknown binding is not invented as BoP',A.ev('__entry(__all,"item:30003").bindingStatus=="unknown" and __entry(__all,"item:30003").visible'))
check('usability is not checked unless active',A.ev('__useCalls==0 and __entry(__all,"item:30003").useStatus=="not_checked"'))
cases=[('profession',"{prof='Tailoring'}",''),('category',"{category='Bags'}",''),('level',"{level='mine'}",''),
 ('selected crafter',"{crafter='Chris Baker'}",''),('online',"{online=true}",''),('designated',"{designated=true}",''),
 ('skillup',"{skillup=true}",''),('search',"{}",'PACK'),('crafter name search',"{}",'tyler'),
 ('usable',"{usable=true}",''),('show excluded',"{usable=true,showExcluded=true}",''),
 ('mixed filters',"{prof='Tailoring',category='Bags',level='mine',online=true,designated=true,skillup=true,usable=true}",' pack ')]
for label,state,query in cases:
 A.ex('__ok,__last=__review('+state+','+repr(query)+')')
 check(label+' review matches actual recipe rows and primary counts',A.ev('__ok'))
A.ex('__ok,__scope=__review({prof="Tailoring",category="Bags",level="mine",online=true,designated=true,skillup=true,usable=true},"pack")')
check('different crafters may satisfy online and designated exactly as UI',A.ev('__scope.visible==1 and __entry(__scope,"item:30000").visible'))
check('non-nil false skill marker still matches actual skill-up behavior',A.ev('not __entry(__scope,"item:30000").flags.skillup'))
A.ex('__ok,__overlap=__review({prof="Alchemy",category="Potion",online=true,designated=true,skillup=true},"nothing")')
check('overlapping failure flags retain a single primary count',A.ev('__entry(__overlap,"item:30001").flags.profession and __entry(__overlap,"item:30001").flags.category and __entry(__overlap,"item:30001").flags.offline and __entry(__overlap,"item:30001").flags.search and __entry(__overlap,"item:30001").primaryReason=="profession"'))
A.ex('__ok,__use=__review({usable=true},"")')
check('unknown use is distinct from known unusable',A.ev('__use.unknownUse==2 and __use.primaryCounts.unknown_use==2 and __use.primaryCounts.unusable==1'))
check('unknown service is explained without claiming requirements met',A.ev('__entry(__use,"spell:Test Enchant").useStatus=="unknown" and __entry(__use,"spell:Test Enchant").useReason=="Requirements unconfirmed"'))
A.ex('__ok,__show=__review({usable=true,showExcluded=true,prof="Tailoring",online=true},"")')
check('Show excluded bypasses only usability, not profession or offline',A.ev('__ok and __entry(__show,"item:30003").visible and not __entry(__show,"item:30005").visible and not __entry(__show,"item:30004").visible'))
check('overlapping reason counts can include a visible shown exclusion',A.ev('__show.reasonCounts.unknown_use==1 and __show.primaryCounts.unknown_use==0'))
A.ex('__ns.roster["Pip Baker"].online=1;__numeric=__ns.RecipeExclusionReview({online=true},"");__ns.roster["Pip Baker"].online=false')
check('offline uses strict true, not a numeric online marker',A.ev('__entry(__numeric,"item:30006").flags.offline'))
A.ex("""
__ns.UI.search:SetText(' pack ');__ns.UI.state.recipes={prof='Tailoring',category='Bags',usable=true,showExcluded=true}
__state=__ns.UI.state.recipes;__page=__ns.UI.view;__prefs=__ns.cdb.pageFilters
__snapshot=__ns.RecipeExclusionReview(__state,__ns.UI.search:GetText())
""")
check('explicit review preserves current search filters page and saved preferences',A.ev('__ns.UI.search:GetText()==" pack " and __ns.UI.state.recipes==__state and __state.prof=="Tailoring" and __state.category=="Bags" and __state.usable and __state.showExcluded and __ns.UI.view==__page and __ns.cdb.pageFilters==__prefs'))
check('excluded preview can retain only matching-search entries',A.ev('(function() local n=0 for _,e in ipairs(__snapshot.entries) do if not e.visible and e.matchesSearch then n=n+1 end end return n>0 end)()'))
A.ex('__ok,__none=__review({prof="Unknown Profession"},"no match")')
check('empty view still explains catalog without losing query',A.ev('__ok and __none.visible==0 and __none.hidden==8 and __ns.UI.search:GetText()=="no match"'))
A.ex('__ok,__selected=__review({crafter="Chris Baker",online=true,designated=true},"pack")')
check('selected crafter need not personally satisfy other crafter-wide flags',A.ev('__ok and __selected.visible==1 and __entry(__selected,"item:30000").visible'))
A.ex('__catalog[# __catalog+1]={key="item:999999",item=999999,prof="Tailoring",crafters={{who="Tyler Baker",prof="Tailoring"}}};__ok,__pending=__review({level="mine",usable=true},"")')
check('unknown required level is explicit and use remains unchecked outside scope',A.ev('__ok and not __entry(__pending,"item:999999").levelKnown and __entry(__pending,"item:999999").flags.level and __entry(__pending,"item:999999").useStatus=="not_checked"'))
A.ex("""
__catalog={}
for i=1,260 do __catalog[i]={key='spell:Service '..i,name='Service '..i,prof='Enchanting',crafters={{who='Tyler Baker',prof='Enchanting'}}} end
__ok,__large=__review({},'')
""")
check('visible count matches full filtered total before UI row cap',A.ev('__ok and __large.visible==260 and #__large.entries==260'))
A.ex('__catalog={};__ok,__empty=__review({},"")')
check('empty catalog returns consistent zero counts',A.ev('__ok and __empty.catalog==0 and __empty.visible==0 and __empty.hidden==0 and #__empty.entries==0'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
