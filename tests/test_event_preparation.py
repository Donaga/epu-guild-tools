"""C06 synthetic current-character evidence and navigation regression tests."""
import sys
from simcore import *
A=Client('Chris Baker'); clients[A.name]=A; tick(5)
A.ex('''
-- Explicitly exercise the absent optional ledger even on integrated stacks.
__ns.BankItemLedger=nil
local g=__ns.G()
g.guildEvents={event={title='A run',dungeon='gnomeregan',status='scheduled',starts=__ns.Now()+3600,t=123}}
g.levelingProgress={[__ns.me]={t=99,done={gnomeregan=true}}}
g.requests={mine={item=2589,qty=5,status='approved',who=__ns.me},
 craft={item=2589,qty=3,status='approved',who=__ns.me,crafter='Pip Baker'},
 other={item=2589,qty=3,status='approved',who=__ns.me,to='Tyler Baker'},
 closed={item=2589,qty=3,status='filled',who=__ns.me}}
__ns.db.personalTrackers={consumables={{id=2589,name='Cloth',target=10}},lockouts={}}
__ns.db.personalTrackers.lockouts[GetRealmName()]={[__ns.me]={updated=77,items={{name='Gnomeregan',expires=__ns.Now()+100}}}}
__ns.GetPlayerLevel=function() return 25 end
GetItemCount=function(id) if id==2589 then return 4 else return 0 end end
C_Item=nil
__ns.CurrentQuests=function() return {[123]={title="Save Techbot's Brain!",done=false,progress='In progress'}} end
UnitFactionGroup=function() return 'Alliance' end
__ns.RecipeFor=function(key) if key=='item:2589' then return {key=key} end end
function step(id) for _,r in ipairs(p.steps) do if r.id==id then return r end end end
function action(stepID,id) local s=step(stepID); for _,a in ipairs(s and s.actions or {}) do if a.id==id then return a end end end
before=__ns.Canonical(g); beforePersonal=__ns.Canonical(__ns.db.personalTrackers); outbound=__ns.Canonical(__out)
p=__ns.EventPreparation('event')
''')
def ok(label,expr): check(label,A.ev(expr))
ok('exact supported event resolved', "p.supported and p.dungeon=='gnomeregan' and p.eventRevision==123")
ok('personal level is observed now and only suggested', "step('level').state=='below_suggested' and step('level').observedAt==p.generatedAt")
ok('old readiness does not prove current key possession', "step('key').state=='not_held' and step('key').recordedReady and step('key').recordedAt==99")
ok('exact quest-log match links actual quest', "step('quest:gnomeregan:1').state=='in_log' and action('quest:gnomeregan:1','quest').key==123")
ok('opposing faction catalog quest excluded', "step('quest:gnomeregan:2')==nil")
ok('quest giver uses its own city map', "action('quest:gnomeregan:1','giver').map==1455")
ok('lockouts retain observation timestamp and expiry', "step('lockouts').state=='recorded_lockout' and step('lockouts').observedAt==77 and #step('lockouts').expires==1")
ok('personal shortage is quantity missing in bags', "step('supply:2589').missing==6 and step('supply:2589').state=='missing'")
ok('bank and craft requests link only matching active recipient', "action('supply:2589','request:mine') and action('supply:2589','request:craft') and not action('supply:2589','request:other') and not action('supply:2589','request:closed')")
ok('real recipe opens crafter workflow', "action('supply:2589','recipe').key=='item:2589'")
ok('no B06 module means no invented availability', "step('supply:2589').bank==nil")
ok('evidence reads preserve records and send nothing', '__ns.Canonical(__ns.G())==before and __ns.Canonical(__ns.db.personalTrackers)==beforePersonal and __ns.Canonical(__out)==outbound')
A.ex("__ns.BankItemLedger=function(id) return {physical=20,available=7,requested=13,reconciled=true,evidence={'Alt: recorded stock'}} end; p=__ns.EventPreparation('event')")
ok('B06 canonical quantities and provenance are consumed when present', "step('supply:2589').bank.available==7 and step('supply:2589').bank.evidence[1]=='Alt: recorded stock'")
A.ex("__ns.BankItemLedger=function(id) return {physical=20,available=0,requested=13,reconciled=true,evidence={},unknownMaterials={{id='unresolved craft'}}} end; p=__ns.EventPreparation('event')")
ok('preparation carries unknown craft demand separately from physical stock', "step('supply:2589').bank.uncertain and step('supply:2589').bank.physical==20")

A.ex("GetItemCount=function() error('unavailable') end; p=__ns.EventPreparation('event')")
ok('unavailable inventory stays unknown, not zero', "step('key').state=='unknown' and step('supply:2589').missing==nil and step('supply:2589').observedAt==nil")
A.ex("GetItemCount=function() return 0/0 end; p=__ns.EventPreparation('event')")
ok('invalid inventory stays unknown', "step('supply:2589').held==nil")
A.ex("GetItemCount=function() return 1 end; issecretvalue=function(v) return v==1 end; p=__ns.EventPreparation('event'); issecretvalue=nil")
ok('secret inventory stays unknown', "step('key').held==nil")
A.ex("__ns.CurrentQuests=function() return {},'Quest API unavailable' end; p=__ns.EventPreparation('event')")
ok('unavailable quest evidence stays unknown with giver action', "step('quest:gnomeregan:1').state=='unknown' and not action('quest:gnomeregan:1','quest') and action('quest:gnomeregan:1','giver') and step('quest:gnomeregan:1').observedAt==nil")
A.ex("__ns.CurrentQuests=function() return {[123]={title=\"Save Techbot's Brain!\",done=true,progress='Ready to turn in'}} end; p=__ns.EventPreparation('event')")
ok('completed objectives mean ready to turn in, not completed chain', "step('quest:gnomeregan:1').state=='ready_to_turn_in'")
A.ex("__ns.CurrentQuests=function() return {[123]={title=\"Save Techbot's Brain!\"},[124]={title=\"Save Techbot's Brain!\"}} end; p=__ns.EventPreparation('event')")
ok('duplicate quest names do not choose arbitrary ID', "step('quest:gnomeregan:1').state=='unknown' and not action('quest:gnomeregan:1','quest')")
A.ex("__ns.G().guildEvents.event.dungeon='city_of_dalaran'; p=__ns.EventPreparation('event')")
ok('custom attunement absent record remains unknown', "step('key').state=='unknown'")
A.ex("__ns.G().levelingProgress[__ns.me].done.city_of_dalaran=true; p=__ns.EventPreparation('event')")
ok('manual attunement mark is recorded, not verified', "step('key').state=='recorded' and step('key').observedAt==99")
A.ex("__ns.G().guildEvents.event.dungeon='deadmines'; __ns.db.personalTrackers.lockouts={}; p=__ns.EventPreparation('event')")
ok('catalog no-key requirement explicit', "step('key').state=='not_required' and step('key').observedAt==nil")
ok('missing lockout snapshot never proves unsaved', "step('lockouts').state=='unknown' and step('lockouts').observedAt==nil")
A.ex("__ns.UI={Show=function() end,OpenDetails=function(_,kind,key) opened={kind,key} end}; __ns.OpenPersonalTrackers=function(tab) tracked=tab end; __ns.SetZoneWaypoint=function(map,x,y,name) waypoint={map,x,y,name} end")
ok('request click navigates without sending', "__ns.OpenEventPreparationAction('event','supply:2589','request:craft') and opened[1]=='request' and opened[2]=='craft' and __ns.Canonical(__out)==outbound")
ok('tracker click opens actual consumables tab', "__ns.OpenEventPreparationAction('event','supply:2589','trackers') and tracked=='consumables'")
ok('old dungeon quest action is rejected', "not __ns.OpenEventPreparationAction('event','quest:gnomeregan:1','giver')")
ok('giver click invokes existing waypoint', "__ns.OpenEventPreparationAction('event','quest:deadmines:1','giver') and waypoint[1]==1436")
A.ex("__ns.G().requests.craft.status='filled'")
ok('obsolete completed request action rejected on click', "not __ns.OpenEventPreparationAction('event','supply:2589','request:craft')")
A.ex("__ns.G().guildEvents.event.status='cancelled'")
ok('cancelled event rejects retained navigation actions', "not __ns.OpenEventPreparationAction('event','supply:2589','item')")
A.ex("__ns.G().guildEvents.event.status='scheduled'; __ns.G().guildEvents.event.dungeon='unknown'; p=__ns.EventPreparation('event')")
ok('unmatched dungeon preserves unknown', "not p.supported and #p.steps==1 and p.steps[1].state=='unknown'")
ok('missing event remains unsupported', "not __ns.EventPreparation('gone').supported")
ok('no runtime errors', '(__errors or 0)==0')
sys.exit(1 if check.failed else 0)
