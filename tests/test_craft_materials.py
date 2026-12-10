"""Observed output/ingredient units through actual scans, mail, ledger and Python."""
from simcore import *
import copy, importlib.util, json, tempfile, time
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'epu-discord'))
import epu_core as core
import shared_bridge as bridge
A=Client('Chris Baker');B=Client('Tyler Baker');clients.update({A.name:A,B.name:B});tick(30)
for c in (A,B):c.ex('''
GetBuildInfo=function() return '1.60.1','60001','test date',16001 end;WOW_PROJECT_ID=1
__ns.db.gameClientContext=__ns.CraftClientContext()
''')
A.ex('''
GetTradeSkillLine=function() return 'Tailoring',100 end
GetNumTradeSkills=function() return 2 end
GetTradeSkillInfo=function(i) return i==1 and 'Batch output' or 'Single output','optimal' end
GetTradeSkillItemLink=function(i) return 'item:'..(i==1 and 30001 or 30002) end
GetTradeSkillNumReagents=function() return 1 end
GetTradeSkillReagentInfo=function(i,j) return 'Linen Cloth','icon',i==1 and 2 or 3 end
GetTradeSkillReagentItemLink=function() return 'item:2589' end
GetTradeSkillNumMade=function(i) return i==1 and 5 or 1,i==1 and 5 or 1 end
__fire('TRADE_SKILL_SHOW')
''');tick(5)
check('actual trade scan captures paired fixed output instead of market guesses',A.ev('__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence.recipes["item:30001"].quantity==5'))
check('proof is scoped to exact character profession guild timestamp and client',A.ev('(function() local p=__ns.G().recipes[__ns.me].profs.Tailoring;local e=p.outputEvidence;return e.who==__ns.me and e.profession=="Tailoring" and e.guild==__ns.GuildKey() and e.at==p.at and e.client.build=="60001" and e.client.interface==16001 and e.client.project==1 end)()'))
check('same output proof reaches another game client through existing sync',tick_until(lambda:B.ev('__ns.VerifiedRecipeOutput("item:30001","Chris Baker")~=nil'),60))
for c in (A,B):c.ex('''
__ns.G().bank={['Epu Bank']={items={[2589]=30},v=__now}}
__ns.G().requests={craft={who='Tyler Baker',crafter='Chris Baker',item=30001,key='item:30001',qty=14,delivered=3,status='approved',mats='bank',t=__now,u=__now,by='Chris Baker'},direct={who='Pip Baker',item=2589,qty=3,delivered=1,status='pending',t=__now,u=__now}}
__r=__ns.G().requests.craft;__p=__ns.CraftMaterialPlan(__r)
''')
check('eleven remaining output items need three fresh crafts at yield five',A.ev('__p.known and __p.units==11 and __p.crafts==3 and __p.output==15 and __p.extra==4 and __p.materials[1].n==6'))
check('base yield warns about procs options supplied materials and existing work','base yield' in A.ev('__p.caution') and 'not guaranteed' in A.ev('__p.caution'))
A.ex('__single=__ns.CraftMaterialPlan({crafter=__ns.me,key="item:30002",item=30002,qty=4,delivered=1})')
check('verified legacy single output retains three crafts and nine ingredients',A.ev('__single.known and __single.yield==1 and __single.crafts==3 and __single.materials[1].n==9'))
A.ex('__ns.G().mats["item:30001"]={r={2589,999}};__ns.G().recipes[__ns.me].profs.Tailoring.mq={[30001]=77};__p=__ns.CraftMaterialPlan(__r)')
check('unrelated global mats and market aggregate cannot change paired proof',A.ev('__p.yield==5 and __p.materials[1].n==6'))
check('bank stock counts output-to-craft materials once with direct remaining',A.ev('(function() local h,a,f,u=__ns.BankRequestStock(2589);return h==30 and a==8 and f==22 and #u==0 end)()'))
A.ex('__l=__ns.BankItemLedger(2589)')
check('actual ledger reconciles the same fresh craft deduction',A.ev('__l.reconciled and __l.craftRequested==6 and __l.itemRequested==2 and __l.available==22'))
A.ex('__ns.G().projects.example={tasks={{rid="craft",key="item:30001",qty=14,to="Tyler Baker"}},status="active"};__m,__unknown=__ns.ProjectMaterials(__ns.G().projects.example)')
check('project material consumer uses six ingredients rather than twenty two',A.ev('__m[2589]==6 and #__unknown==0'))
A.ex('__shopping,__unknown=__ns.ShoppingList()')
check('covered known shopping demand is empty without fabricated purchases',A.ev('#__shopping==0 and #__unknown==0'))
A.ex('''
__bags[0]={{2589,20}};MailFrame._shown=true;SendMailFrame._shown=true;__money=100000
__ns.MailCraftMats('craft');__attached=0;for _,s in pairs(__mailSlots) do __attached=__attached+s[2] end
''')
check('actual material-mail action attaches only ceil craft ingredients',A.ev('__attached==6 and __bags[0][1][2]==14 and __r.delivered==3 and __r.qty==14'))
check('actual mail subject distinguishes output and craft operations','x11 (3 crafts)' in A.ev('SendMailSubjectEditBox:GetText()'))
B.ex('__bags[0]={{2589,20}};MailFrame._shown=true;SendMailFrame._shown=true;__ns.MailCraftMats("craft");__attached=0;for _,s in pairs(__mailSlots) do __attached=__attached+s[2] end')
check('bank-funded request cannot be mailed by a requester without current bank authority',B.ev('__attached==0'))
B.ex('__ns.G().requests.craft.mats="me";__ns.MailCraftMats("craft");__attached=0;for _,s in pairs(__mailSlots) do __attached=__attached+s[2] end')
check('current requester still prepares their own supplied materials',B.ev('__attached==6'))
B.ex('__ns.G().requests.craft.who="Pip Baker";__mailSlots={};__ns.MailCraftMats("craft");__attached=0;for _,s in pairs(__mailSlots) do __attached=__attached+s[2] end')
check('unrelated member cannot prepare another requester materials',B.ev('__attached==0'))
A.ex('__ns.UI:Show();__ns.UI:OpenDetails("request","craft");__texts={};for i=1,__ns.UI.details.used.text do __texts[#__texts+1]=__ns.UI.details.pools.text[i]:GetText() end;__text=table.concat(__texts," ")')
check('actual craft details shows remaining output and ceil operations','3 fresh crafts' in A.ev('__text') and '11 remaining output items' in A.ev('__text'))
# Preserve actual scanner data for Python / bridge parity and subsequent guards.
def py(value):
    return {py(k):py(v) for k,v in value.items()} if L.lua_type(value)=='table' else value
DB=py(A.ev('__ns.db'));now=A.ev('__ns.Now()');key=A.ev('__ns.GuildKey()');gd=core.GuildData(copy.deepcopy(DB),key)
with patch('time.time',return_value=now):
    p=gd.craft_material_plan(gd.requests['craft'])
    check('Python uses the same fixed output and fresh craft ingredient quantities',p['known'] and p['units']==11 and p['crafts']==3 and p['materials']==[(2589,6)])
    check('Python stock compatibility tuple agrees with Lua ledger',gd.bank_request_stock(2589)==(30,8,22))
    check('Python source evidence is explicitly available only when complete',gd.bank_request_stock_evidence(2589)['availabilityKnown'])
# Exact scope/context guards never fall back to old global mats or market q.
A.ex('__proof=__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence;__saved=__ns.Deserialize(__ns.Serialize(__proof));__proof.recipes["item:30001"].state="variable";__mailSlots={};__bags[0]={{2589,20}};__ns.MailCraftMats("craft")')
check('variable yield blocks exact mail before touching bags or draft',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20 and not __ns.CraftMaterialPlan(__r).known'))
for state in ('unknown','ambiguous','options'):
    A.ex(f'__proof.recipes["item:30001"].state="{state}"')
    check(state+' output evidence cannot become an exact material plan',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence=__ns.Deserialize(__ns.Serialize(__saved));__proof=__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence;__proof.client.build="other"')
check('mismatched observed build is unknown',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.client.build="60001";__proof.client.project=2')
check('mismatched client project is unknown',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.client.project=1;__proof.client.interface=11509')
check('mismatched interface/flavor is unknown',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.client.interface=16001;__build=GetBuildInfo;GetBuildInfo=nil')
check('missing live build API never inherits a known proof',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('GetBuildInfo=__build;__proof.who="Tyler Baker"')
check('another character proof cannot satisfy selected crafter',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.who=__ns.me;__proof.profession="Alchemy"')
check('another profession proof cannot satisfy same item',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.profession="Tailoring";__proof.guild="Other Guild"')
check('another guild proof cannot satisfy current source',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.guild=__ns.GuildKey();__proof.at=__proof.at-1')
check('observation timestamp must match profession scan',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.at=__saved.at;__proof.recipes["item:30001"].key="item:30002"')
check('same quantity from unrelated output identity is rejected',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__proof.recipes["item:30001"].key="item:30001";__r.item=30002')
check('request output must match its recipe key',not A.ev('__ns.CraftMaterialPlan(__r).known'))
A.ex('__r.item=30001;__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence=nil;__held,__asked,__free,__uncertain=__ns.BankRequestStock(2589);__l=__ns.BankItemLedger(2589);__restock,__why=__ns.RequestRestock("direct")')
check('legacy proof missing means conservative free with explicit uncertainty',A.ev('__held==30 and __asked==2 and __free==0 and #__uncertain==1 and not __l.reconciled and #__l.unknownMaterials==1'))
check('restock amount is unknown rather than invented full shortage',A.ev('__restock==nil and type(__why)=="string"'))
check('bank availability label never calls uncertainty exact zero','UNKNOWN' in A.ev('__ns.BankRequestAvailability(2589)'))
A.ex('__ns.UI:OpenDetails("item",2589);__texts={};for i=1,__ns.UI.details.used.text do __texts[#__texts+1]=__ns.UI.details.pools.text[i]:GetText() end;__text=table.concat(__texts," ")')
check('actual item details shows available/reserved unknown','quantities UNKNOWN' in A.ev('__text'))
A.ex('__ns.G().bank["Epu Bank"].items[2589]=0;__shopping,__unknown=__ns.ShoppingList();__ns.UI:SetView("shopping");__unknownRow=false;for _,r in ipairs(__ns.UI.rows) do if r.data and r.data.key=="shopping-unknown" then __unknownRow=true end end')
check('actual shopping view exposes unknown additional craft demand',A.ev('#__unknown==1 and __unknownRow'))
with patch('time.time',return_value=now):
    unknown_db=copy.deepcopy(DB);unknown_db['guilds'][key]['recipes'][A.name]['profs']['Tailoring'].pop('outputEvidence')
    unknown_gd=core.GuildData(unknown_db,key)
    check('Python legacy cache remains unknown without paired proof',not unknown_gd.craft_material_plan(unknown_gd.requests['craft'])['known'])
    check('Python availability text is unknown rather than confident numeric zero','UNKNOWN' in unknown_gd.bank_availability_text(2589) and not unknown_gd.bank_request_stock_evidence(2589)['availabilityKnown'])
    check('Python legacy restock amount is explicit unknown',unknown_gd.request_restock('direct') is None)
# Actual modern API observes variable, optional, duplicate and fixed outputs.
C=Client('Pip Baker');C.ex('''
GetBuildInfo=function() return '1.60.1','60001','test',16001 end;WOW_PROJECT_ID=1;__ns.db.gameClientContext=__ns.CraftClientContext()
GetNumTradeSkills=function() return 0 end
C_TradeSkillUI={GetBaseProfessionInfo=function() return {professionName='Blacksmithing',professionID=164,skillLevel=100} end,
GetAllRecipeIDs=function() return {1,2,3,4,5} end,GetRecipeInfo=function(id) return {learned=true,name='Observed '..id,relativeDifficulty=0} end,
GetRecipeSchematic=function(id)
 return {outputItemID=(id==3 or id==4) and 30003 or id==2 and 30004 or id==1 and 30005 or 30006,quantityMin=id==2 and 2 or 3,quantityMax=id==2 and 4 or 3,
 reagentSlotSchematics={{quantityRequired=2,reagents=id==1 and {{itemID=2589},{itemID=4306}} or {{itemID=2589}}}}}
end};__fire('TRADE_SKILL_SHOW');__advance(1);__advance(3)
__e=__ns.G().recipes[__ns.me].profs.Blacksmithing.outputEvidence
''')
check('modern variable range remains explicit instead of guessed average',C.ev('__e.recipes["item:30004"].state=="variable" and __e.recipes["item:30004"].minimum==2 and __e.recipes["item:30004"].maximum==4'))
check('modern optional ingredient choice cannot be exact',C.ev('__e.recipes["item:30005"].state=="options"'))
check('multiple recipe identities for one output remain ambiguous',C.ev('__e.recipes["item:30003"].state=="ambiguous"'))
check('single unambiguous modern recipe has observed fixed yield',C.ev('__ns.VerifiedRecipeOutput("item:30006",__ns.me).quantity==3'))
C.ex('__other=__ns.Deserialize(__ns.Serialize(__ns.G().recipes[__ns.me].profs.Blacksmithing));__other.outputEvidence.profession="Alchemy";__other.outputEvidence.recipes["item:30006"].quantity=4;__ns.G().recipes[__ns.me].profs.Alchemy=__other')
check('conflicting selected-crafter professions do not choose an arbitrary yield',C.ev('__ns.VerifiedRecipeOutput("item:30006",__ns.me)')[0] is None)
D=Client('Chris Stone',setup='__missingEvents.CRAFT_SHOW=nil;__missingEvents.CRAFT_UPDATE=nil');D.ex('''
GetBuildInfo=function() return '1.60.1','60001','test',16001 end;WOW_PROJECT_ID=1;__ns.db.gameClientContext=__ns.CraftClientContext()
GetCraftDisplaySkillLine=function() return 'Enchanting',100 end;GetNumCrafts=function() return 1 end
GetCraftInfo=function() return 'Enchant Test','', 'optimal' end;GetCraftItemLink=function() return nil end
GetCraftNumReagents=function() return 1 end;GetCraftReagentInfo=function() return 'Linen','icon',2 end;GetCraftReagentItemLink=function() return 'item:2589' end
__fire('CRAFT_SHOW');__advance(1);__advance(3);__service=__ns.CraftMaterialPlan({crafter=__ns.me,key='spell:Enchant Test',spell='Enchant Test',qty=3})
''')
check('actual craft service scan retains application units rather than item yield',D.ev('__service.known and __service.unit=="service applications" and __service.crafts==3 and __service.materials[1].n==6'))
# Explicit material mail cannot mark output fulfilled even if an input shares its ID.
D.ex('''
local outputs={};__ns.ObserveCraftOutput(outputs,'item:2589',2,2,{2589,1},'trade','Synthetic overlapping input/output',true,false)
__ns.SaveRecipes('Test profession',1,{[2589]=true},{},{},{},{['item:2589']={2589,1}},nil,nil,nil,outputs);__ns.PublishRecipes(true)
__ns.G().requests.overlap={who=__ns.me,crafter=__ns.me,item=2589,key='item:2589',qty=5,status='approved',mats='me',t=__now,u=__now}
__bags[0]={{2589,20}};MailFrame._shown=true;SendMailFrame._shown=true;__ns.MailCraftMats('overlap');SendMail(__ns.me);__advance(1)
''')
check('mail success for ingredients never marks requested output delivered',D.ev('(__ns.G().requests.overlap.delivered or 0)==0 and __ns.G().requests.overlap.status=="approved"'))
# Hard optional proof budget, real serialized envelope cap, and active-request priority.
P=Client('Chris Baker');P.ex('''
GetBuildInfo=function() return '1.60.1','60001','test',16001 end;WOW_PROJECT_ID=1
local ids,outputs,items={},{},{}
for id=30000,30200 do ids[id]=true;items[#items+1]=id;__ns.ObserveCraftOutput(outputs,'item:'..id,5,5,{2589,2},'trade','Observed '..id,true,false) end
__ns.cdb.recipes.Tailoring={rank=100,ids=ids,outputEvidence=outputs,outputClient=__ns.CraftClientContext(),t=__now}
__ns.G().requests.priority={who='Tyler Baker',crafter=__ns.me,key='item:30200',item=30200,qty=5,mats='bank',status='approved',t=__now,u=__now}
__record={t=__now,profs={Tailoring={rank=100,at=__now,items=items,spells={}}}}
__baseline=#('D'..__ns.Serialize({recipes={[__ns.me]=__record}}));__payload,__separate,__sig,__fits=__ns.AddPublishedOutputEvidence(__record)
__total=#('D'..__ns.Serialize(__payload));__extra=__total-__baseline
''')
check('optional proof increment is capped at eight KiB of actual payload',P.ev('__fits and __extra<=8192 and __total<=262144'))
check('proof truncation preserves every legacy profession item',P.ev('#__record.profs.Tailoring.items==201'))
check('active requested output proof wins over unrelated sorted recipes',P.ev('__record.profs.Tailoring.outputEvidence.recipes["item:30200"]~=nil'))
print('METRIC craft optional proof publication: baseline='+str(P.ev('__baseline'))+'B total='+str(P.ev('__total'))+'B incremental='+str(P.ev('__extra'))+'B; chunks=230B; token refill=1.1s; no sync deadline promised')
P.ex('''
__tight={t=__now,profs={Tailoring={rank=100,at=__now,items={30001},spells={},legacyPad=''}}}
local base=#('D'..__ns.Serialize({recipes={[__ns.me]=__tight}}));__tight.profs.Tailoring.legacyPad=string.rep('x',262144-base-100)
__tightPayload,_,_,__tightFits=__ns.AddPublishedOutputEvidence(__tight)
''')
check('tight real transport budget omits proof while retaining legacy payload',P.ev('__tightFits and __tight.profs.Tailoring.outputEvidence==nil and #__tight.profs.Tailoring.items==1 and #("D"..__ns.Serialize(__tightPayload))<=262144'))
with patch('time.time',return_value=now):
    mismatch=copy.deepcopy(DB);mismatch['gameClientContext']['build']='other'
    check('Python mismatched current export client cannot accept old proof',not core.GuildData(mismatch,key).craft_material_plan(mismatch['guilds'][key]['requests']['craft'])['known'])
    missing=copy.deepcopy(DB);missing.pop('gameClientContext',None)
    check('Python missing legacy export context remains unknown',not core.GuildData(missing,key).craft_material_plan(missing['guilds'][key]['requests']['craft'])['known'])
check('no runtime errors in actual scan mail and UI fixtures',all((c.ev('__errors') or 0)==0 for c in (A,B,C,D,P)))
# Retained UI callbacks must recheck live status, supplier and full label context.
A.ex('''
__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence=__ns.Deserialize(__ns.Serialize(__saved))
__r=__ns.G().requests.craft;__r.item=30001;__r.qty=14;__r.delivered=3;__r.status='approved';__r.mats='bank';__r.who='Tyler Baker';__r.crafter=__ns.me
function __clearDraft() __mailSlots={};__bags[0]={{2589,20}};SendMailNameEditBox:SetText('');SendMailSubjectEditBox:SetText('') end
function __materialCallback()
 __ns.UI:OpenDetails('request','craft')
 for i=1,__ns.UI.details.used.btn do local b=__ns.UI.details.pools.btn[i];if b.text:GetText():find('Mail materials to ',1,true) then return b:GetScript('OnClick') end end
 error('material button missing')
end
''')
for status in ('cancelled','rejected','filled'):
    A.ex(f'__r.status="approved";__clearDraft();__oldMaterial=__materialCallback();__ns.SetRequestStatus("craft","{status}");__oldMaterial()')
    check('retained material callback after '+status+' cannot attach or change recipient',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20 and SendMailNameEditBox:GetText()==""'))
A.ex('__r.status="approved";__r.mats="bank";__clearDraft();__oldMaterial=__materialCallback();__r.mats="me";__oldMaterial()')
check('retained material callback cannot override changed material supplier',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20'))
A.ex('__r.mats="bank";__clearDraft();__oldMaterial=__materialCallback();__bankTrust=__ns.IsBankTrusted;__ns.IsBankTrusted=function() return false end;__oldMaterial();__ns.IsBankTrusted=__bankTrust')
check('retained material callback rechecks current bank authority',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20'))
A.ex('__clearDraft();__oldMaterial=__materialCallback();__r.qty=29;__oldMaterial();__r.qty=14')
check('retained quantity label cannot silently prepare a larger material batch',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20'))
A.ex('__clearDraft();__oldMaterial=__materialCallback();__r.status="pending";__oldMaterial()')
check('changed request status invalidates an old otherwise permitted review',A.ev('next(__mailSlots)==nil'))
A.ex('__clearDraft();__ns.MailCraftMats("craft");__n=0;for _,s in pairs(__mailSlots) do __n=__n+s[2] end')
check('fresh permitted pending material plan does not introduce approval requirement',A.ev('__n==6 and __r.status=="pending"'))
A.ex('__r.status="approved";__clearDraft();__oldMaterial=__materialCallback();__currentProof=__ns.G().recipes[__ns.me].profs.Tailoring.outputEvidence.recipes["item:30001"];__currentProof.reagents["item:2589"]=4;__oldMaterial();__currentProof.reagents["item:2589"]=2')
check('new recipe material evidence requires a new UI review',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20'))
A.ex('__clearDraft();__oldMaterial=__materialCallback();__oldMaterial();__clearDraft();__oldMaterial()')
check('used UI material review cannot prepare another draft after manual clear',A.ev('next(__mailSlots)==nil and __bags[0][1][2]==20'))
# Another genuinely observed crafter of the same item would otherwise be valid.
B.ex('''
GetTradeSkillLine=function() return 'Tailoring',100 end;GetNumTradeSkills=function() return 1 end
GetTradeSkillInfo=function() return 'Batch output','optimal' end;GetTradeSkillItemLink=function() return 'item:30001' end
GetTradeSkillNumReagents=function() return 1 end;GetTradeSkillReagentInfo=function() return 'Linen','icon',2 end;GetTradeSkillReagentItemLink=function() return 'item:2589' end
GetTradeSkillNumMade=function() return 5,5 end;__fire('TRADE_SKILL_SHOW')
''');tick(6)
check('second valid crafter proof is available before stale-recipient test',tick_until(lambda:A.ev('__ns.VerifiedRecipeOutput("item:30001","Tyler Baker")~=nil'),60))
A.ex('__clearDraft();__oldMaterial=__materialCallback();__r.crafter="Tyler Baker";__validNew=__ns.CraftMaterialPlan(__r).known;__oldMaterial()')
check('old full-crafter label cannot silently mail another valid crafter',A.ev('__validNew and next(__mailSlots)==nil and SendMailNameEditBox:GetText()=="" and __bags[0][1][2]==20'))
# Malformed legacy/member data must not stop unrelated publication or exact planning.
P.ex('__ns.G().requests.missingKey={crafter=__ns.me,item=30001,qty=1,status="pending",who=__ns.me};__missingOk=pcall(function() __ns.AddPublishedOutputEvidence({t=__now,profs={Tailoring={rank=100,at=__now,items={30001},spells={}}}}) end)')
check('missing legacy request key is skipped by publisher priority',P.ev('__missingOk'))
for malformed in ('23','{Tailoring={items=23,spells=23}}','{Tailoring=23}'):
    A.ex('__ns.G().recipes["Tyler Baker"]={profs='+malformed+'};__malformedOk,__malformedPlan=pcall(__ns.CraftMaterialPlan,__r)')
    check('malformed profession container remains unknown without throwing '+malformed,A.ev('__malformedOk and not __malformedPlan.known'))
print(f"\n{check.failed} failed")
sys.exit(1 if check.failed else 0)
