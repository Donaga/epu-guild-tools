"""Personal training quotes dedupe known spell IDs and never learn or spend automatically."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(10)
A.ex("""
__ns.db.goldTracker={entries={},hourly={},daily={},budgets={enabled=true,dailyGold=123,weeklyGold=456}}
__budgets=__ns.db.goldTracker.budgets
__purchases=0;BuyTrainerService=function() __purchases=__purchases+1;error('must not train') end
CastSpellByID=function() __purchases=__purchases+1;error('must not cast') end
Enum=Enum or {};Enum.TrainerType={General=0,Pet=1};Enum.TooltipDataType={Spell=1,Item=2};Enum.SpellBookSpellBank={Player=0}
C_Trainer={GetTrainerType=function() return 0 end}
__known={}
C_SpellBook={IsSpellKnown=function(id,bank) assert(bank==0);return __known[id] or false end}
__services={
 {101,'Test Ability','Rank 1','used',50},{102,'Test Ability','Rank 2','available',100},
 {102,'Test Ability','Rank 2','available',100},{103,'Price Pending','','available'},
 {104,'Future Training','','unavailable',500},{105,'Requirement Pending','','mystery',60},
 {106,'Conflicting Quote','','available',200},{106,'Conflicting Quote','','available',300},
 {107,'Free Training','','available',0},{nil,'Unidentified Training','','available',1000}}
GetNumTrainerServices=function() return #__services end
GetTrainerServiceInfo=function(i) local r=__services[i];return r[2],r[4],nil,nil,r[3] end
GetTrainerServiceCost=function(i) return __services[i][5],false end
C_TooltipInfo={GetTrainerService=function(i) return {type=1,id=__services[i][1]} end}
__summary=__ns.TrainingPlanSummary()
""")
check('opening a summary never creates or modifies personal storage',A.ev('__ns.cdb.trainingPlanner') is None)
A.ex('__ok,__message=__ns.CaptureTrainingQuotes()')
check('capture needs an actually opened trainer event',A.ev('not __ok and __ns.cdb.trainingPlanner==nil'))
A.ex('__fire("TRAINER_SHOW")')
check('trainer show never captures automatically',A.ev('__ns.cdb.trainingPlanner') is None)
A.ex('__ok,__message=__ns.CaptureTrainingQuotes();__summary=__ns.TrainingPlanSummary()')
check('explicit native capture creates source-labelled private quotes',A.ev('__ok and #__summary.rows==7 and __ns.cdb.trainingPlanner.native[102].source=="native"'))
check('unidentified rows cannot be used as budget identities',A.ev('__summary.unidentified')==1)
check('duplicate spell ID only appears once',A.ev('(function() local n=0;for _,r in ipairs(__summary.rows) do if r.id==102 then n=n+1 end end;return n end)()')==1)
check('used native receipt prevents budgeting a learned old rank',A.ev('not __ns.SelectTrainingQuote(101,true)'))
A.ex('__ns.SelectTrainingQuote(102,true);__ns.SelectTrainingQuote(103,true);__ns.SelectTrainingQuote(104,true);__ns.SelectTrainingQuote(106,true);__ns.SelectTrainingQuote(107,true);__summary=__ns.TrainingPlanSummary()')
check('known quote subtotal includes higher rank once and honest zero cost',A.ev('__summary.quotedSubtotal==600 and __summary.selected==5'))
check('unknown and conflicting prices remain incomplete',A.ev('__summary.unknownCost==2 and not __summary.complete'))
check('unavailable requirements remain explicitly unconfirmed',A.ev('__summary.requirementsUnconfirmed')==1)
A.ex('__known[102]=true;__fire("SPELLS_CHANGED");__summary=__ns.TrainingPlanSummary()')
check('newly learned selected rank is excluded without a second cost',A.ev('__summary.excludedKnown==1 and __summary.quotedSubtotal==500'))
A.ex('__captureAt=__ns.cdb.trainingPlanner.native[104].at;__aged=__ns.TrainingPlanSummary(__captureAt+600)')
check('native source age tracks the observed quote timestamp',A.ev('(function() for _,r in ipairs(__aged.rows) do if r.id==104 then return r.age==600 end end end)()'))
A.ex('__count=GetNumTrainerServices;GetNumTrainerServices=function() return 0 end;__before=__ns.cdb.trainingPlanner.native[102];__ok=__ns.CaptureTrainingQuotes();GetNumTrainerServices=__count')
check('missing trainer rows never overwrite prior quote evidence',A.ev('not __ok and __before==__ns.cdb.trainingPlanner.native[102]'))
A.ex('__info=GetTrainerServiceInfo;GetTrainerServiceInfo=function() error("PRIVATE PATH secret") end;__ok,__message=__ns.CaptureTrainingQuotes();GetTrainerServiceInfo=__info')
check('failed trainer read keeps prior quotes and redacts exception text',A.ev('not __ok and __before==__ns.cdb.trainingPlanner.native[102]') and 'PRIVATE' not in A.ev('__message'))
A.ex('C_Trainer.GetTrainerType=function() return 1 end;__ok=__ns.CaptureTrainingQuotes();C_Trainer.GetTrainerType=function() return 0 end')
check('pet or unsupported trainer scope is never guessed',A.ev('not __ok'))
A.ex('__fire("TRAINER_CLOSED");__ok=__ns.CaptureTrainingQuotes()')
check('closed trainer cannot produce a fresh native observation',A.ev('not __ok and not __ns.TrainingTrainerOpen()'))
# Explicit optional WT_API read: no private addon tables, no quest/item training.
A.ex("""
__wtCalls=0
WT_API={version=99,GetSpells=function() __wtCalls=__wtCalls+1;error('must not call') end}
__ok=__ns.ImportTrainingEstimates()
""")
check('unsupported WT contract never calls addon functions',A.ev('not __ok and __wtCalls==0'))
A.ex("""
__ready=false
WT_API={version=1,Status={KNOWN='known',KNOWN_PET='knownPet',WEAPON_KNOWN='knownWeapon',AVAILABLE='available',WEAPON_AVAILABLE='weaponAvailable',PET='pet',IGNORED='ignored'},
 IsReady=function() return __ready end,
 GetSpells=function() __wtCalls=__wtCalls+1;return {
  {id=201,name='Estimated Ability',subText='Rank 1',cost=400,status='available',level=20},
  {id=202,name='Known Estimate',cost=500,status='known',level=1},
  {id=203,name='Quest Reward',cost=0,status='available',quest=true},
  {id=204,name='Pet Tome',cost=100,status='available',isItem=true},
  {id=206,name='Pet Ability',cost=100,status='pet'},
  {id=207,name='Ignored Ability',cost=100,status='ignored'},
  {id=205,name='Item Source',cost=100,status='available'},
  {id='SuccubusTome',name='String Item Key',cost=100,status='available'}} end,
 GetSource=function(id) return {kind=id==205 and 'item' or 'trainer',cost=id==201 and 400 or 500} end}
__ok=__ns.ImportTrainingEstimates()
""")
check('unready WT data does not masquerade as an empty complete catalog',A.ev('not __ok and __wtCalls==0'))
A.ex('__ready=true;__ok,__message=__ns.ImportTrainingEstimates();__ns.SelectTrainingQuote(201,true);__summary=__ns.TrainingPlanSummary()')
check('compatible explicit WT import keeps estimates distinct from observations',A.ev('__ok and __ns.cdb.trainingPlanner.wt[201].source=="wt"') and 'underlying source-data age is unknown' in A.ev('__message'))
check('quest pet item and nonnumeric keys are excluded from trainer cost plan',A.ev('__ns.cdb.trainingPlanner.wtUnsupported==6 and __ns.cdb.trainingPlanner.wt[203]==nil and __ns.cdb.trainingPlanner.wt[204]==nil and __ns.cdb.trainingPlanner.wt[205]==nil and __ns.cdb.trainingPlanner.wt[206]==nil and __ns.cdb.trainingPlanner.wt[207]==nil'))
check('WT known statuses prevent re-budgeting an already learned spell',A.ev('not __ns.SelectTrainingQuote(202,true)'))
A.ex('__oldWT=__ns.cdb.trainingPlanner.wt[201];__get=WT_API.GetSpells;WT_API.GetSpells=function() error("PRIVATE TOKEN") end;__ok,__message=__ns.ImportTrainingEstimates();WT_API.GetSpells=__get')
check('broken optional addon cannot destroy previous personal estimates',A.ev('not __ok and __oldWT==__ns.cdb.trainingPlanner.wt[201]') and 'TOKEN' not in A.ev('__message'))
A.ex('__get=WT_API.GetSpells;WT_API.GetSpells=function() return {} end;__ok=__ns.ImportTrainingEstimates();__summary=__ns.TrainingPlanSummary()')
check('successful empty source snapshot keeps selections but withdraws absent prices',A.ev('__ok and __ns.cdb.trainingPlanner.selected[201] and __ns.cdb.trainingPlanner.wt[201].cost==400 and __ns.cdb.trainingPlanner.wt[201].sourceActive==false and __summary.unknownCost==3 and __summary.requirementsUnconfirmed==2'))
check('absent source row is explicitly unconfirmed in read-only summary',A.ev('(function() for _,r in ipairs(__summary.rows) do if r.id==201 then return r.cost==nil and r.status=="unknown" and not r.sourceActive end end end)()'))
A.ex('WT_API.GetSpells=__get;__ok=__ns.ImportTrainingEstimates()')
check('later explicit source read can reactivate the same selection',A.ev('__ok and __ns.cdb.trainingPlanner.wt[201].sourceActive==true and __ns.cdb.trainingPlanner.selected[201]'))
A.ex('__bank=Enum.SpellBookSpellBank;Enum.SpellBookSpellBank=nil;__summary=__ns.TrainingPlanSummary();Enum.SpellBookSpellBank=__bank')
check('missing native knowledge API never becomes false knowledge proof',A.ev('__summary.unknownKnowledge>0 and __summary.quotedSubtotal==0'))
A.ex('__ns.SetTrainingPlanCap(100);__summary=__ns.TrainingPlanSummary()')
check('personal cap compares quotes without changing gold spending budgets',A.ev('__summary.overCap and __budgets==__ns.db.goldTracker.budgets and __budgets.dailyGold==123 and __budgets.weeklyGold==456'))
A.ex('__ok=__ns.SetTrainingPlanCap(-1)')
check('invalid cap does not overwrite the current planning cap',A.ev('not __ok and __ns.cdb.trainingPlanner.cap==100'))
# Drive the actual independent window controls.
A.ex("""
SlashCmdList.EPUTRAINING()
function __trainButton(label)
 for _,w in ipairs(EPUGuildTrainingPlanner.pool.used) do if w.GetText and w:GetText()==label and w:GetScript('OnClick') then return w end end
end
function __trainText()
 local lines={};for _,w in ipairs(EPUGuildTrainingPlanner.pool.used) do if w.GetText then lines[#lines+1]=w:GetText() end end;return table.concat(lines,' / ')
end
""")
check('independent window is discoverable through its own slash command',A.ev('EPUGuildTrainingPlanner:IsShown()'))
check('closed trainer capture control is disabled',A.ev('not __trainButton("Capture trainer"):IsEnabled()'))
check('actual window explains estimated source and incomplete requirements','underlying data age unknown' in A.ev('__trainText()') and 'requirements unconfirmed' in A.ev('__trainText()'))
A.ex('EPUGuildTrainingPlanner.capInput:SetText("2.50");__trainButton("Set plan cap"):Click()')
check('actual cap control stores only the personal planning amount',A.ev('__ns.cdb.trainingPlanner.cap==25000 and __budgets.dailyGold==123'))
A.ex('__trainButton("Clear selections"):Click();__summary=__ns.TrainingPlanSummary()')
check('clear selections preserves quote history and existing budgets',A.ev('__summary.selected==0 and __ns.cdb.trainingPlanner.native[102]~=nil and __ns.cdb.trainingPlanner.wt[201]~=nil and __budgets.dailyGold==123'))
A.ex("""
__captureCalls=0;__oldInfo=GetTrainerServiceInfo;GetTrainerServiceInfo=function(i) __captureCalls=__captureCalls+1;return __oldInfo(i) end
__fire('TRAINER_SHOW');__trainButton('Capture trainer'):Click();GetTrainerServiceInfo=__oldInfo
""")
check('actual capture control reads current trainer without training',A.ev('__captureCalls==10 and __purchases==0'))
A.ex('__beforeWTCalls=__wtCalls;__trainButton("Read WT estimates"):Click()')
check('actual optional read control uses the explicit guarded adapter',A.ev('__wtCalls==__beforeWTCalls+1') and 'WT_API v1 player estimates' in A.ev('__trainText()'))
A.ex('__made=EPUGuildTrainingPlanner.pool:Made();for i=1,20 do EPUGuildTrainingPlanner:Refresh() end')
check('repeated plan refreshes reuse pooled controls',A.ev('EPUGuildTrainingPlanner.pool:Made()==__made'))
check('no training purchasing or protected action was attempted',A.ev('__purchases')==0)
check('planner remains character-private and absent from shared guild fields',A.ev('__ns.G().trainingPlanner==nil and __ns.db.trainingPlanner==nil and __ns.cdb.trainingPlanner~=nil'))
# Actual E05 registration/quarantine consumer path.
check('training capabilities register inertly as untested contracts',A.ev('__ns.OptionalAddonCapability("training.wt.ready").contractVersion==1 and __ns.OptionalAddonCapability("training.wt.source").tested'))
A.ex('__reads=0;WT_API.GetSpells=function() __reads=__reads+1;error("private adapter failure") end;__ok=__ns.ImportTrainingEstimates();__ok2=__ns.ImportTrainingEstimates()')
check('same failing optional function is quarantined across explicit reads',A.ev('not __ok and not __ok2 and __reads==1 and __ns.OptionalAddonCapability("training.wt.spells").status=="disabled"'))
check('quarantine does not disable source or native trainer capture',A.ev('__ns.OptionalAddonCapability("training.wt.source").status=="available" and __ns.CaptureTrainingQuotes()'))
A.ex('WT_API.GetSpells=function() return {} end;__ok=__ns.ImportTrainingEstimates()')
check('a replaced optional function recovers without resetting on draw',A.ev('__ok and __ns.OptionalAddonCapability("training.wt.spells").status=="available"'))
check('unknown registry key cannot become optional training evidence',A.ev('not __ns.CallOptionalAddon("training.wt.invented")'))
# Conflicting duplicate optional records keep known evidence and unknown price.
A.ex("""
WT_API.GetSpells=function() return {{id=301,name='Duplicate Known',cost=100,status='known'},{id=301,name='Duplicate Known',cost=200,status='available'}} end
WT_API.GetSource=function(id) return {kind='trainer',cost=100} end
__ok=__ns.ImportTrainingEstimates();__sourceKnown=__ns.cdb.trainingPlanner.wt[301].sourceKnown
""")
check('duplicate optional records cannot discard known status evidence',A.ev('__ok and __sourceKnown and not __ns.SelectTrainingQuote(301,true)'))
A.ex("""
__services={{201,'Native observed estimate overlap','','available',800}}
__fire('TRAINER_SHOW');__ok=__ns.CaptureTrainingQuotes();__ns.SelectTrainingQuote(201,true);__summary=__ns.TrainingPlanSummary()
""")
check('observed native quote takes priority over optional price estimates',A.ev('(function() for _,r in ipairs(__summary.rows) do if r.id==201 then return r.source=="native" and r.cost==800 end end end)()'))
A.ex('__captured=__ns.cdb.trainingPlanner;__ns.cdb.trainingPlanner={v=999,private="preserve me"};__ok=__ns.SetTrainingPlanCap(1);__invalid=__ns.TrainingPlanSummary()')
check('unknown personal schema is preserved rather than replaced',A.ev('not __ok and __invalid.storageUnavailable and __ns.cdb.trainingPlanner.v==999 and __ns.cdb.trainingPlanner.private=="preserve me"'))
A.ex('__ns.cdb.trainingPlanner=__captured')
# Re-evaluate the actual module on an older base without registration API.
B=Client('Tyler Baker');clients[B.name]=B
B.ex('__ns.RegisterOptionalAddonCapability=nil;__fallbackCalls=0;WT_API={version=1,Status={KNOWN="known",AVAILABLE="available"},IsReady=function() return true end,GetSpells=function() __fallbackCalls=__fallbackCalls+1;return {} end,GetSource=function() return {} end}')
B.rt.execute('(function(...) '+open(os.path.join(ADDON,'TrainingPlanner.lua'),encoding='utf-8').read()+" end)('EPUGuild',__ns)")
B.ex('__ok=__ns.ImportTrainingEstimates()')
check('older base still uses explicit protected optional reads',B.ev('__ok and __fallbackCalls==1'))
B.ex('WT_API.GetSpells=function() error("private old-base failure") end;__ok,__message=__ns.ImportTrainingEstimates()')
check('older base optional exceptions remain contained and redacted',B.ev('not __ok') and 'private' not in B.ev('__message'))
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
