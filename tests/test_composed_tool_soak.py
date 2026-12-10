"""Composed source-only tool soak; no live game/provider/Discord actions."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(120)
A.ex('''
UnitClass=function() return 'Warrior','WARRIOR' end
__ns.GuidePlayer=function() return {class='WARRIOR',level=20,professions={[171]={name='Alchemy',rank=100}}} end
__wire=0;__ephemeral=0;__chat=0;__physical=0
local send=__ns.Send;__ns.Send=function(...) __wire=__wire+1;return send(...) end
local ephemeral=__ns.SendEphemeral;__ns.SendEphemeral=function(...) __ephemeral=__ephemeral+1;return ephemeral(...) end
SendChatMessage=function() __chat=__chat+1 end
SendMail=function() __physical=__physical+1 end;GuildInvite=SendMail;BuyTrainerService=SendMail;ReloadUI=SendMail
__tools={
 {'launcher',function() __ns.ShowToolLauncher() end,'EPUGuildToolLauncher'},
 {'today',function() __ns.ShowTodayTasks() end,'EPUGuildToday'},
 {'session',function() __ns.ShowSessionPlanner() end,'EPUGuildSessionPlan'},
 {'kit',function() __ns.ShowKitBuilder() end,'EPUGuildKitBuilder'},
 {'fulfillment',function() __ns.OpenFulfillmentQueue() end,'EPUGuildDeliveries'},
 {'training',function() __ns.OpenTrainingPlanner() end,'EPUGuildTrainingPlanner'},
 {'wishlist',function() __ns.OpenRecipeWishlist() end,'EPUGuildRecipeWishlist'},
 {'personal inventory',function() __ns.OpenPersonalInventory() end,'EPUGuildPersonalInventory'},
 {'route exchange',function() __ns.ShowEpuRouteExchange() end,'EPUGuildRouteExchange'},
 {'restock',function() __ns.ShowRestockTargets() end,'EPUGuildRestockTargets'},
 {'supplies',function() __ns.OpenSupplyContracts() end,'EPUGuildSupplyContracts'},
 {'profiles',function() __ns.ShowSettingsProfiles() end,'EPUGuildSettingsProfiles'},
 {'polls',function() __ns.OpenActivityPolls() end,'EPUGuildActivityPolls'},
 {'timeline',function() __ns.OpenSyncTimeline() end,'EPUGuildSyncTimeline'},
 {'walkthrough',function() __ns.ShowWalkthrough() end,'EPUGuildWalkthrough'},
 {'notices',function() __ns.UI:Show();__ns.UI:OpenDetails('noticerouting','all') end},
 {'reload advice',function() __ns.UI:Show();__ns.UI:OpenDetails('reloadadvice','all') end},
 {'mentors',function() SlashCmdList.EPUGUILD('mentors') end},
 {'mentor form',function() __ns.UI:OpenDetails('mentorprofile','own') end}}
function __made()local total=0;for _,tool in ipairs(__tools)do local w=tool[3] and _G[tool[3]];if w and w.pool and w.pool.Made then total=total+w.pool:Made() end end;return total end
__closeClicks=0
function __close(w)
 local shown=w:IsShown();local button=w.close
 if not button or not button.GetScript or not button:GetScript('OnClick') then
  for _,candidate in ipairs(__frames)do
   if candidate:GetParent()==w and candidate:GetScript('OnClick') and ((candidate.text and candidate.text:GetText()=='Ã—') or candidate:GetText()=='' and not candidate.text) then button=candidate;break end
  end
 end
 if button then button:Click();__closeClicks=__closeClicks+1 else w:Hide() end
 -- The generic mock does not dispatch OnHide; run the real top-level handler once.
 if shown and w:GetScript('OnHide') then w:GetScript('OnHide')(w) end
end
function __cycle()
 for _,tool in ipairs(__tools) do
  local ok,err=pcall(tool[2]);if not ok then error(tool[1]..': '..tostring(err)) end
  local w=tool[3] and _G[tool[3]]
  if tool[3] then assert(w,tool[1]..' named window unavailable') end
  if w then if w.Refresh then w:Refresh() end;__close(w) end
  __ns.UI:Hide()
 end
end
''')
A.ex('__cycle();__cycle();__baseline=#__frames;__baselineMade=__made();__detail={};for k,v in pairs(__ns.UI.details.pools) do __detail[k]=#v end')
check('all nineteen independent/detail entry points open and close together',A.ev('__baseline>0 and #__tools==19'))
A.ex('for i=1,25 do __cycle() end')
check('composed cycle invokes actual independent-window close callbacks',A.ev('__closeClicks>25*10'))
check('composed repeated open refresh close holds frame count after warmup',A.ev('#__frames==__baseline'))
check('composed independent pools hold font/control allocation after warmup',A.ev('__made()==__baselineMade'))
check('shared details wrapper chain holds widget pool after warmup',A.ev('(function() for k,v in pairs(__ns.UI.details.pools) do if #v>__detail[k] then return false end end return true end)()'))
check('read-only entry points enqueue no guild updates or peer advertisements',A.ev('__wire==0 and __ephemeral==0'))
check('read-only entry points never mail invite train reload or chat',A.ev('__physical==0 and __chat==0'))
check('composed opening produces no event-handler errors',(A.ev('__errors') or 0)==0)
# Private draft transitions are checked through the actual existing window controls.
A.ex('''
__firstCdb=__ns.cdb;__firstMe=__ns.me;__firstGuild=__ns.GuildKey
__ns.SaveRecipeWish('item:2589',171,'FIRST CHARACTER PRIVATE NOTE')
__ns.OpenRecipeWishlist();__wishText=EPUGuildRecipeWishlist.note:GetText();__staleSave=EPUGuildRecipeWishlist.save:GetScript('OnClick')
__ns.OpenTrainingPlanner();EPUGuildTrainingPlanner.capInput:SetText('123');__firstCapSave=nil;for _,b in ipairs(EPUGuildTrainingPlanner.pool.used) do if b.text and b.text:GetText()=='Set plan cap' then __firstCapSave=b:GetScript('OnClick') end end
__ns.cdb={};__ns.me='Tyler Baker';__secondCdb=__ns.cdb;__staleSave();__firstCapSave();__staleWishCleared=EPUGuildRecipeWishlist.note:GetText();__staleCapCleared=EPUGuildTrainingPlanner.capInput:GetText();__noWriteBeforeReopen=__ns.cdb.recipeWishlist==nil and __ns.cdb.trainingPlanner==nil
__ns.OpenRecipeWishlist();__secondWishText=EPUGuildRecipeWishlist.note:GetText()
__ns.OpenTrainingPlanner();__secondCapText=EPUGuildTrainingPlanner.capInput:GetText()
''')
check('captured callbacks before reopen redact and never write another character',A.ev('__noWriteBeforeReopen and __staleWishCleared=="" and __staleCapCleared==""'))
check('first character fixture has an actual private wish note',A.ev('__wishText')=='FIRST CHARACTER PRIVATE NOTE')
check('wishlist open clears previous character private draft',A.ev('__secondWishText')!='FIRST CHARACTER PRIVATE NOTE')
check('training open clears previous character planning-cap draft',A.ev('__secondCapText')!='123')
A.ex('''
__staleSave()
''')
check('stale wish draft never copies first character note to another character',A.ev('(function() for _,r in pairs((__ns.cdb.recipeWishlist or {}).entries or {}) do if r.note=="FIRST CHARACTER PRIVATE NOTE" then return false end end return true end)()'))
A.ex("__ns.cdb=__firstCdb;__ns.me=__firstMe;__ns.OpenTrainingPlanner();EPUGuildTrainingPlanner.capInput:SetText('456');__oldCapSave=nil;for _,b in ipairs(EPUGuildTrainingPlanner.pool.used) do if b.text and b.text:GetText()=='Set plan cap' then __oldCapSave=b:GetScript('OnClick') end end")
# Inventory uses only the existing public optional-addon API fixture.
A.ex("""
__inventoryQueries=0;__current='Chris Baker-TestRealm';__ns.MyChars=function() return {'Chris Baker','Pip Baker'} end
__details={['Chris Baker-TestRealm']={details={character='Chris Baker',realmNormalized='TestRealm',show={inventory=true}}},['Pip Baker-TestRealm']={details={character='Pip Baker',realmNormalized='TestRealm',show={inventory=true}}}}
Syndicator={API={IsReady=function()return true end,GetCurrentCharacter=function()return __current end,GetCharacter=function(id)return __details[id] end,GetInventoryInfoByItemID=function()__inventoryQueries=__inventoryQueries+1;return {characters={{character='Pip Baker',realmNormalized='TestRealm',bags=1,bank=2,mail=3,auctions=4,equipped=5,void=6}}}end}}
__ns.OpenPersonalInventory(2589,12);__oldInventoryRead=nil;for _,b in ipairs(EPUGuildPersonalInventory.pool.used) do if b.text and b.text:GetText()=='Review item' then __oldInventoryRead=b:GetScript('OnClick') end end
function __inventoryText()local out={} for _,w in ipairs(EPUGuildPersonalInventory.pool.used)do if w.GetText then out[#out+1]=w:GetText()end end;return table.concat(out,'|') end
__ns.OpenPersonalInventory();__firstInventory=__inventoryText();__sameInventoryQueries=__inventoryQueries
__ns.UI:OpenDetails('mentorprofile','own');__oldMentorSave=nil
for _,b in ipairs(__ns.UI.details.pools.btn) do if b:IsShown() and b.text:GetText()=='Publish opt-in' then __oldMentorSave=b:GetScript('OnClick') end end
__ns.cdb={};__ns.me='Tyler Baker';__ns.OpenPersonalInventory();__secondInventory=__inventoryText()
""")
check('same-scope inventory reopen preserves view without a fresh source query',A.ev('__sameInventoryQueries')==1)
check('inventory fixture genuinely shows first character optional snapshot','Pip Baker' in A.ev('__firstInventory'))
check('inventory reopen cannot retain previous character private cached review','Pip Baker' not in A.ev('__secondInventory'))
A.ex('__oldMentorSave()')
check('old character mentor-form callback cannot publish another character consent',A.ev('__ns.MentorProfile(__ns.me)') is None)
A.ex('__oldCapSave()')
check('captured training save rejects old character after reopen',A.ev('__ns.cdb.trainingPlanner') is None)
A.ex("EPUGuildRecipeWishlist.key:SetText('item:2589');EPUGuildRecipeWishlist.prof:SetText('171');EPUGuildRecipeWishlist.note:SetText('SECOND CHARACTER NOTE');__ns.OpenRecipeWishlist();EPUGuildRecipeWishlist.key:SetText('item:2589');EPUGuildRecipeWishlist.prof:SetText('171');EPUGuildRecipeWishlist.note:SetText('SECOND CHARACTER NOTE');EPUGuildRecipeWishlist.save:Click()")
check('new character can explicitly save its own current wishlist',A.ev('__ns.cdb.recipeWishlist.entries["171/item:2589"].note')=='SECOND CHARACTER NOTE')
A.ex("__ns.OpenTrainingPlanner();function __planButton(label) for _,b in ipairs(EPUGuildTrainingPlanner.pool.used) do if b.text and b.text:GetText()==label then return b end end end;EPUGuildTrainingPlanner.capInput:SetText('42');__planButton('Set plan cap'):Click()")
check('current training callback saves only current character plan cap',A.ev('__ns.TrainingPlanSummary().cap')==420000)
A.ex("EPUGuildTrainingPlanner.capInput:SetText('77');__ns.OpenTrainingPlanner();__sameDraft=EPUGuildTrainingPlanner.capInput:GetText();__guildCapSave=__planButton('Set plan cap'):GetScript('OnClick');__ns.GuildKey=function()return 'OTHER GUILD' end;__ns.OpenTrainingPlanner();__newGuildDraft=EPUGuildTrainingPlanner.capInput:GetText();EPUGuildTrainingPlanner.capInput:SetText('91');__guildCapSave()")
check('same character same scope keeps unsaved training draft',A.ev('__sameDraft')=='77' and A.ev('__ns.TrainingPlanSummary().cap')==420000)
check('guild transition clears draft and rejects earlier guild save',A.ev('__newGuildDraft')!='77' and A.ev('__ns.TrainingPlanSummary().cap')==420000)
A.ex("__storeSave=__planButton('Set plan cap'):GetScript('OnClick');__ns.cdb.trainingPlanner=__ns.Deserialize(__ns.Serialize(__ns.cdb.trainingPlanner));__ns.OpenTrainingPlanner();EPUGuildTrainingPlanner.capInput:SetText('99');__storeSave()")
check('replaced private planner store invalidates captured callback',A.ev('__ns.TrainingPlanSummary().cap')==420000)
A.ex("__ns.GuildKey=__firstGuild;__optionalQueries=0;Syndicator.API.GetInventoryInfoByItemID=function()__optionalQueries=__optionalQueries+1;return {characters={}}end;__oldInventoryRead()")
check('old inventory button never queries source in another context',A.ev('__optionalQueries')==0)
A.ex("__ns.OpenPersonalInventory();__ns.OpenPersonalInventory();__inventoryAfter=__inventoryText()")
check('opening empty private inventory review never auto queries optional source',A.ev('__optionalQueries')==0 and 'Pip Baker' not in A.ev('__inventoryAfter'))
A.ex("__ns.OpenRecipeWishlist();__wishStoreSave=EPUGuildRecipeWishlist.save:GetScript('OnClick');__ns.cdb.recipeWishlist={schema=1,entries={}};EPUGuildRecipeWishlist.key:SetText('item:2589');EPUGuildRecipeWishlist.prof:SetText('171');EPUGuildRecipeWishlist.note:SetText('DO NOT COPY');__wishStoreSave()")
check('replaced wishlist store rejects a captured save and clears private input',A.ev('next(__ns.cdb.recipeWishlist.entries)==nil and EPUGuildRecipeWishlist.note:GetText()==""'))
A.ex('__cycle();__cycle();__lateFrames=#__frames;__lateMade=__made();for i=1,10 do __cycle() end')
check('post-transition composed tool pools remain bounded after warmup',A.ev('#__frames==__lateFrames and __made()==__lateMade'))
check('private preference and review changes add no chat or protected actions',A.ev('__chat==0 and __physical==0'))
check('composed guarded transitions produce no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
