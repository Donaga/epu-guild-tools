"""B11 synthetic private state, native source guards, relevance and real UI callbacks."""
from simcore import *
A=Client('Chris Baker'); B=Client('Tyler Baker')
for c in (A,B):
    c.ex("""
function cp(t) return __ns.Deserialize(__ns.Serialize(t)) end
function n(t) local c=0 for _ in pairs(t) do c=c+1 end return c end
__ns.GuidePlayer=function() return {professions={[171]={name='Alchemy',rank=100}}} end
__ns.G().recipes['Tyler Baker']={t=__now,profs={Alchemy={at=__now,rank=100,items={12345},spells={'Synthetic service'},m=1}}}
__ns.G().crafters['Tyler Baker']={t=__now,profs={Alchemy=100}}
__shared=__ns.Serialize(__ns.G()); __outBefore=#__out
GetBuildInfo=function() return '1.60.1','71346','Dec 9 2026',16001 end
GetLocale=function() return 'enUS' end
WOW_PROJECT_ID=99
ProfessionsFrame=CreateFrame('Frame');ProfessionsFrame:Show()
__sourceCalls=0
C_TradeSkillUI={
 IsTradeSkillLinked=function()return false end,IsTradeSkillGuild=function()return false end,
 IsTradeSkillGuildMember=function()return false end,IsNPCCrafting=function()return false end,
 GetBaseProfessionInfo=function()return {professionID=171}end,
 GetProfessionInfoByRecipeID=function(id)return {professionID=171}end,
 GetRecipeInfo=function(id)return {recipeID=id,name='Synthetic recipe',learned=false}end,
 GetRecipeSchematic=function(id,recraft) assert(recraft==false);return {recipeID=id,outputItemID=12345,quantityMin=1,quantityMax=2}end,
 GetRecipeSourceText=function(id) __sourceCalls=__sourceCalls+1;assert(id==9001);return '|cffffffffTrainer: Synthetic source|r' end,
}
__native=cp({})
""")
A.ex("wish=__ns.SaveRecipeWish('item:12345',171,'Private alchemy plan')")
check('explicit private wish saved',A.ev('wish')=='171/item:12345')
check('another character has no wishes',B.ev('#__ns.RecipeWishList()')==0)
check('wishlist never changes guild snapshots or sends traffic',A.ev('__shared==__ns.Serialize(__ns.G()) and #__out==__outBefore'))
check('other profession rejected',A.ev("(__ns.SaveRecipeWish('item:12345',197,''))") is None)
for key in ['item:0','item:00123','spell:','item:123|Hfoo','item:1\n']:
    A.rt.globals()['bad']=key
    check('bad key rejected '+repr(key),A.ev('(__ns.SaveRecipeWish(bad,171,""))') is None)
check('secret note rejected',A.ev("(__ns.SaveRecipeWish('item:12345',171,'bad|link'))") is None)
check('local knowledge starts unknown despite guild recipe',A.ev('__ns.RecipeWishView(wish).localScan.status')=='unknown')
check('eligible current real crafter shown',A.ev('#__ns.RecipeWishView(wish).crafters')==1)
check('source stays unknown before explicit capture',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='unknown' and A.ev('__sourceCalls')==0)
A.ex('__ns.cdb.recipes.Alchemy={professionID=171,t=__now,ids={},spells={}}')
check('output absence is not missing spell knowledge',A.ev('__ns.RecipeWishView(wish).localScan.status')=='not_observed' and A.ev('__ns.RecipeWishView(wish).knowledge')=='unknown')
A.ex('__ns.cdb.recipes.Alchemy.ids[12345]=true')
check('output presence is not exact learned spell knowledge',A.ev('__ns.RecipeWishView(wish).localScan.status')=='observed_output' and A.ev('__ns.RecipeWishView(wish).knowledge')=='unknown')
A.ex('__ns.cdb.recipes.Alchemy.t=__now-8*86400')
check('old local scan labeled stale',A.ev('__ns.RecipeWishView(wish).localScan.status')=='stale')
for alteration in ['__ns.G().crafters["Tyler Baker"].t=__now-8*86400',
                   '__ns.G().recipes["Tyler Baker"].profs.Alchemy.at=__now-8*86400',
                   '__ns.G().recipes["Tyler Baker"].t=__now+301',
                   '__ns.G().crafters["Tyler Baker"].profs={}',
                   '__ns.roster["Tyler Baker"]=nil']:
    A.ex('oldG=cp(__ns.G()); oldRoster=cp(__ns.roster); '+alteration)
    check('eligibility rechecks stale/member/profession '+alteration,A.ev('#__ns.RecipeWishView(wish).crafters')==0 and A.ev('#__ns.RecipeWishCandidates()')==0)
    A.ex('for k,v in pairs(oldG) do __ns.G()[k]=v end; __ns.roster=oldRoster')
A.ex('ok=__ns.CaptureRecipeWishSource(wish,9001); view=__ns.RecipeWishView(wish)')
check('verified native IDs capture game-reported source',A.ev('ok and view.sourceStatus=="current_observation" and view.evidence.sourceText=="Trainer: Synthetic source"'))
check('source metadata keeps exact recipe, output, build and age',A.ev('view.evidence.recipeID==9001 and view.evidence.item==12345 and view.evidence.context.build=="71346" and view.evidence.context.interface==16001 and view.evidence.at==__now'))
check('only native boolean supplies exact unlearned evidence',A.ev('view.knowledge')=='reported_unlearned')
check('variable yield retained without exact variant claim',A.ev('view.evidence.minimum==1 and view.evidence.maximum==2 and view.output.exact==false'))
A.ex('view.evidence.sourceText="edited";view.evidence.context.build="bad"')
check('returned evidence detached',A.ev('__ns.RecipeWishView(wish).evidence.sourceText')=='Trainer: Synthetic source')
A.ex('GetBuildInfo=function()return "1.60.1","99999","Dec 9 2026",16001 end')
check('build change invalidates current source and learned evidence',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='build_or_locale_changed' and A.ev('__ns.RecipeWishView(wish).knowledge')=='unknown')
A.ex('GetBuildInfo=function()return "1.60.1","71346","Dec 9 2026",16001 end; GetLocale=function()return "deDE"end')
check('locale mismatch invalidates source',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='build_or_locale_changed')
A.ex('GetLocale=function()return "enUS"end; stored=__ns.cdb.recipeWishlist.entries[wish]; stored.evidence.at=__now-8*86400')
check('source age is re-evaluated',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='stale')
A.ex('stored.evidence.at=__now;stored.evidence.schema=2')
check('unknown evidence schema never considered verified',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='unsupported_evidence')
A.ex('stored.evidence.schema=1; savedAPI={} for k,v in pairs(C_TradeSkillUI) do savedAPI[k]=v end')
for alteration in ['C_TradeSkillUI.IsTradeSkillLinked=function()return true end',
                   'C_TradeSkillUI.IsTradeSkillGuildMember=nil',
                   'C_TradeSkillUI.IsNPCCrafting=function()return true end',
                   'C_TradeSkillUI.GetRecipeInfo=function()return {recipeID=9002,name="Wrong",learned=false}end',
                   'C_TradeSkillUI.GetRecipeSchematic=function()return {recipeID=9001,outputItemID=54321}end',
                   'C_TradeSkillUI.GetProfessionInfoByRecipeID=function()return {professionID=197}end',
                   'C_TradeSkillUI.GetBaseProfessionInfo=function()return {professionID=197}end',
                   'C_TradeSkillUI.GetRecipeInfo=function()error("Unavailable")end']:
    A.ex('C_TradeSkillUI={} for k,v in pairs(savedAPI) do C_TradeSkillUI[k]=v end; '+alteration)
    check('unsafe/unverified native context rejected '+alteration,A.ev('(__ns.CaptureRecipeWishSource(wish,9001))') is None)
    check('failed retry cannot label old source current',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='latest_capture_failed')
A.ex('C_TradeSkillUI=savedAPI; ProfessionsFrame:Hide()')
check('closed profession window cannot capture',A.ev('(__ns.CaptureRecipeWishSource(wish,9001))') is None)
A.ex('ProfessionsFrame:Show(); C_TradeSkillUI.GetRecipeSourceText=nil; __ns.CaptureRecipeWishSource(wish,9001)')
check('missing source API records mapping but source stays unknown',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='source_unknown')
A.ex('C_TradeSkillUI.GetRecipeInfo=function(id)return {recipeID=id,name="Known",learned=true,nextRecipeID=9002}end; C_TradeSkillUI.GetRecipeSourceText=function()error("Must not read next-rank source")end; __ns.CaptureRecipeWishSource(wish,9001)')
check('learned recipe never borrows next-rank source',A.ev('__ns.RecipeWishView(wish).knowledge')=='reported_learned' and A.ev('__ns.RecipeWishView(wish).sourceStatus')=='source_unknown')
A.ex('service=__ns.SaveRecipeWish("spell:Synthetic service",171,"")')
check('service wish remains explicitly ambiguous',A.ev('__ns.RecipeWishView(service).output.kind')=='service' and A.ev('(__ns.CaptureRecipeWishSource(service,9001))') is None)
A.ex('oldPlayer=__ns.GuidePlayer;__ns.GuidePlayer=function()return {professions={}}end; list,hidden=__ns.RecipeWishList()')
check('unlearned profession hides but preserves private wishes',A.ev('#list==0 and hidden==2 and n(__ns.cdb.recipeWishlist.entries)==2'))
check('inactive profession has no eligible crafter claims',A.ev('#__ns.RecipeWishView(wish).crafters')==0)
A.ex('__ns.GuidePlayer=oldPlayer; __ns.cdb.recipeWishlist=cp(__ns.cdb.recipeWishlist)')
check('private state survives saved-state reconstruction',A.ev('#__ns.RecipeWishList()')==2)

A.ex('stored=__ns.cdb.recipeWishlist.entries[wish];stored.evidence.at=__now+301')
check('future observed evidence never current',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='stale')
A.ex('stored.evidence.at=__now;stored.evidence.contract="unknown-version"')
check('unsupported native contract fails closed',A.ev('__ns.RecipeWishView(wish).sourceStatus')=='unsupported_evidence')
A.ex('beforeCalls=__sourceCalls;__ns.RecipeWishList();__ns.RecipeWishCandidates()')
check('reading wishlist never calls source API',A.ev('__sourceCalls==beforeCalls'))
A.ex('GetBuildInfo=nil')
check('missing build metadata refuses capture',A.ev('(__ns.CaptureRecipeWishSource(wish,9001))') is None)

# Actual standalone form and callbacks, no shared UI mutation.
B.ex('SlashCmdList.EPUGUILD("wishlist")')
check('explicit slash opens independent source review',B.ev('EPUGuildRecipeWishlist:IsShown()'))
B.ex('EPUGuildRecipeWishlist.candidate:Click()')
check('guild output suggestion does not save automatically',B.ev('#__ns.RecipeWishList()')==0)
B.ex('EPUGuildRecipeWishlist.key:SetText("item:12345"); EPUGuildRecipeWishlist.prof:SetText("171"); EPUGuildRecipeWishlist.note:SetText("Private fixture note"); EPUGuildRecipeWishlist.save:Click()')
check('UI explicitly saves private wish and note',B.ev('#__ns.RecipeWishList()==1 and __ns.RecipeWishList()[1].note=="Private fixture note"'))
B.ex('EPUGuildRecipeWishlist.recipe:SetText("9001");EPUGuildRecipeWishlist.capture:Click()')
check('UI explicit capture displays source/version evidence', '71346' in B.ev('EPUGuildRecipeWishlist.details:GetText()') and 'Synthetic source' in B.ev('EPUGuildRecipeWishlist.details:GetText()'))
B.ex('EPUGuildRecipeWishlist.remove:Click()')
check('UI removal affects only private wishlist',B.ev('#__ns.RecipeWishList()==0 and __shared==__ns.Serialize(__ns.G()) and #__out==__outBefore'))
A.ex('__ns.PublishRecipes(true); payload=__ns.Serialize(__ns.G()); private=__ns.Serialize(__ns.cdb.recipeWishlist)')
check('existing recipe publishing never exports wishlist notes or source text','Private alchemy plan' not in A.ev('payload') and 'Synthetic source' not in A.ev('payload'))
check('no runtime errors from UI or native fixtures',A.ev('__ns.lastMessageError') is None and B.ev('__ns.lastMessageError') is None)
B.ex('for i=1,100 do __ns.SaveRecipeWish("item:"..(50000+i),171,"") end')
check('private wishlist bounded at one hundred entries',B.ev('#__ns.RecipeWishList()')==100 and B.ev('(__ns.SaveRecipeWish("item:99999",171,""))') is None)
check('existing entry note editable at capacity',B.ev('(__ns.SaveRecipeWish("item:50001",171,"Updated"))') is not None)
print('Recipe wishlist checks:',check.failed,'failed')
sys.exit(bool(check.failed))
