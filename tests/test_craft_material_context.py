"""Signed source-client context and inert actual Discord display callbacks."""
import ast, asyncio, copy, json, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'epu-discord'))
import epu_core as core
import shared_bridge as bridge
from simcore import check
NOW=1800000000;GUILD='Synthetic Guild - Realm';WHO='Chris Baker'
CTX=dict(api='GetBuildInfo',version='1.60.1',build='60001',interface=16001,project=1)
PROOF=dict(key='item:30001',state='fixed',quantity=5,reagents={'item:2589':2},source='trade',name='Observed cloth bundle')
RECORD=dict(t=NOW-5,profs={'Tailoring':dict(rank=100,at=NOW-10,items=[30001],spells=[],outputEvidence=dict(version=1,who=WHO,profession='Tailoring',guild=GUILD,at=NOW-10,client=copy.deepcopy(CTX),recipes={'item:30001':copy.deepcopy(PROOF)}))})
REQUEST=dict(who='Tyler Baker',crafter=WHO,item=30001,key='item:30001',qty=11,status='approved',mats='bank',t=NOW-4,u=NOW-3)
DB=dict(gameClientContext=copy.deepcopy(CTX),syncHelperExported=NOW,itemNames={2589:'Linen Cloth',30001:'Crafted Bundle'},itemClass={2589:[7,5]},guilds={GUILD:dict(members=[WHO,'Tyler Baker'],memberInfo={},bank={'Epu Bank':dict(items={2589:30},seen={2589:True},v=NOW-3)},recipes={WHO:copy.deepcopy(RECORD)},requests={'craft':copy.deepcopy(REQUEST)},needs={'list':{}},donations={})})
with tempfile.TemporaryDirectory() as folder,patch('time.time',return_value=NOW):
    gd=core.GuildData(copy.deepcopy(DB),GUILD);snap=bridge.public_snapshot(gd,WHO)
    check('public snapshot forwards only observed allowlisted client context',snap['gameClientContext']==CTX and 'recipeClientContexts' not in snap)
    check('string reagent identities survive signed JSON snapshot structure',snap['game']['recipes'][WHO]['profs']['Tailoring']['outputEvidence']['recipes']['item:30001']['reagents']=={'item:2589':2})
    cfg=dict(guild_key=GUILD,sync_helpers={})
    def upload(helper,snapshot,sequence):
        path=Path(folder)/helper;path.mkdir(exist_ok=True);secret='synthetic-test-secret-'+helper
        cfg['sync_helpers'][helper]=dict(characters=[WHO],folders=[str(path)],secret=secret,enabled=True)
        packet=bridge.envelope(helper,GUILD,'upload',dict(snapshot=copy.deepcopy(snapshot)),secret,sequence)
        bridge.atomic(path/'to-bot.json',packet);return packet
    upload('one',snap,1)
    base_db=copy.deepcopy(DB);base_db['guilds'][GUILD]['recipes']={};base_db['gameClientContext']['build']='old-local-build'
    base=core.GuildData(base_db,GUILD)
    merged,_=bridge.merge_public(base,cfg)
    check('real signed winning source restores per-character context without overwriting local client',merged.db['gameClientContext']['build']=='old-local-build' and merged.db['recipeClientContexts'][WHO]==CTX)
    check('Python after actual signed helper merge computes exact scoped ingredients',merged.craft_material_plan(REQUEST)['known'] and merged.craft_material_plan(REQUEST)['materials']==[(2589,6)])
    missing=copy.deepcopy(snap);missing.pop('gameClientContext',None);missing['game']['recipes'][WHO]['t']=NOW-2
    upload('one',missing,2);newer,_=bridge.merge_public(merged,cfg)
    check('new winning legacy source clears prior courier confidence',WHO in newer.db['recipeClientContexts'] and newer.db['recipeClientContexts'][WHO] is None and not newer.craft_material_plan(REQUEST)['known'])
    # Equal recipe revisions with contradictory context must not depend on folder order.
    first=copy.deepcopy(snap);second=copy.deepcopy(snap);second['gameClientContext']['build']='other-build'
    cfg['sync_helpers']={};upload('one',first,3);upload('two',second,3)
    a,_=bridge.merge_public(base,cfg);cfg['sync_helpers']=dict(reversed(list(cfg['sync_helpers'].items())));b,_=bridge.merge_public(base,cfg)
    check('overlapping equal revisions with contradictory client contexts fail closed in both orders',a.db['recipeClientContexts'][WHO] is None and b.db['recipeClientContexts'][WHO] is None and not a.craft_material_plan(REQUEST)['known'] and not b.craft_material_plan(REQUEST)['known'])
    cfg['sync_helpers']={};upload('one',first,4);upload('two',first,4);equal,_=bridge.merge_public(base,cfg)
    check('identical overlapping observations retain the same known context',equal.craft_material_plan(REQUEST)['known'])
    bad=copy.deepcopy(DB);bad['gameClientContext']['botToken']='NEVER-EXPORT';clean=bridge.public_snapshot(core.GuildData(bad,GUILD),WHO)
    check('future or private extra client fields are not forwarded',clean['gameClientContext'] is None and 'NEVER-EXPORT' not in json.dumps(clean))
    for field,value in [('interface',11509),('project',2),('build','different')]:
        altered=copy.deepcopy(DB);altered['gameClientContext'][field]=value
        check('Python client '+field+' mismatch is explicitly unknown',not core.GuildData(altered,GUILD).craft_material_plan(REQUEST)['known'])
    legacy=copy.deepcopy(DB);legacy.pop('gameClientContext')
    check('old client without exported context cannot borrow proof confidence',not core.GuildData(legacy,GUILD).craft_material_plan(REQUEST)['known'])
    # The signed envelope protects the new optional metadata exactly like existing fields.
    cfg['sync_helpers']={};packet=upload('one',snap,5);packet['payload']['snapshot']['gameClientContext']['build']='tampered';bridge.atomic(Path(folder)/'one'/'to-bot.json',packet)
    rejected,_=bridge.merge_public(base,cfg)
    check('tampered unsigned context is rejected by actual bridge verification',WHO not in rejected.g.get('recipes',{}))
    malformed_base=copy.deepcopy(base.db);malformed_base['recipeClientContexts']=[CTX]
    malformed_merged,_=bridge.merge_public(core.GuildData(malformed_base,GUILD),cfg)
    check('malformed previous courier context map cannot crash signed merge',isinstance(malformed_merged.db['recipeClientContexts'],dict))

for malformed in (23,{'profs':23},{'profs':{'Tailoring':{'items':23}}},{'profs':{'Tailoring':{'items':[30001],'spells':23}}}):
    db=copy.deepcopy(DB);db['guilds'][GUILD]['recipes'][WHO]=malformed
    check('Python malformed source record is explicit unknown '+str(malformed),not core.GuildData(db,GUILD).craft_material_plan(REQUEST)['known'])

for field,value in [('state',{}),('state',[]),('reagents',23)]:
    db=copy.deepcopy(DB);db['guilds'][GUILD]['recipes'][WHO]['profs']['Tailoring']['outputEvidence']['recipes']['item:30001'][field]=value
    check('Python malformed proof field remains unknown '+field+str(value),not core.GuildData(db,GUILD).craft_material_plan(REQUEST)['known'])
db=copy.deepcopy(DB);db['recipeClientContexts']=[CTX]
check('Python malformed source-context map remains unknown',not core.GuildData(db,GUILD).craft_material_plan(REQUEST)['known'])

for crafter in ([],{},'',23):
    request=copy.deepcopy(REQUEST);request['crafter']=crafter
    check('Python malformed selected crafter remains unknown '+str(crafter),not core.GuildData(copy.deepcopy(DB),GUILD).craft_material_plan(request)['known'])
gd=core.GuildData(copy.deepcopy(DB),GUILD);calls=[];original=gd.bank_request_stock_evidence
def counted(*args,**kw):calls.append(args);return original(*args,**kw)
gd.bank_request_stock_evidence=counted
with patch('time.time',return_value=NOW):rows=gd.requestable_items()
check('Python requestable catalog calculates stock evidence once per item',len(calls)==len(rows)==1 and rows[0]['availabilityKnown'] and 'available' in rows[0]['availabilityText'])

huge=10**400
ctx=copy.deepcopy(CTX);ctx['interface']=huge
check('huge integer client interface fails bounds before finite conversion',core.game_client_context(ctx) is None)
db=copy.deepcopy(DB);db['guilds'][GUILD]['recipes'][WHO]['profs']['Tailoring']['outputEvidence']['recipes']['item:30001']['quantity']=huge
check('huge integer observed output fails bounds without overflow',not core.GuildData(db,GUILD).craft_material_plan(REQUEST)['known'])
for field in ('qty','delivered'):
    request=copy.deepcopy(REQUEST);request[field]=huge
    check('huge integer requested '+field+' fails bounds without overflow',not core.GuildData(copy.deepcopy(DB),GUILD).craft_material_plan(request)['known'])

# Execute only the actual callback definitions, never bot startup/config/login.
source=(ROOT/'epu-discord'/'bot.py').read_text(encoding='utf-8');tree=ast.parse(source)
selected=[]
for node in tree.body:
    if isinstance(node,(ast.AsyncFunctionDef,ast.FunctionDef)) and node.name in ('item_autocomplete','request_cmd','craft_cmd','bank_cmd','request_embed'):
        node.decorator_list=[];node.returns=None
        for argument in (*node.args.posonlyargs,*node.args.args,*node.args.kwonlyargs):argument.annotation=None
        if node.args.vararg:node.args.vararg.annotation=None
        if node.args.kwarg:node.args.kwarg.annotation=None
        selected.append(node)
class Choice:
    def __init__(self,**kw):self.__dict__.update(kw)
class Embed(Choice):
    def add_field(self,**kw):
        if not hasattr(self,'fields'):self.fields=[]
        self.fields.append(SimpleNamespace(**kw))
    def set_footer(self,**kw):self.footer=kw
class Response:
    def __init__(self):self.messages=[]
    async def send_message(self,*args,**kw):self.messages.append((args,kw))
class State:
    def __init__(self):self.data={'inbox':[]}
    def characters_for(self,user):return ['Tyler Baker']
    def queue_request(self,who,item,name,qty,note,discord,to):
        entry=dict(id='test-'+str(len(self.data['inbox'])),kind='request',who=who,item=item,qty=qty,note=note,t=NOW)
        if to:entry['to']=to
        self.data['inbox'].append(entry);return entry
async def exercise():
    current=[core.GuildData(copy.deepcopy(DB),GUILD)];state=State();posted=[];flushed=[]
    async def post(*args):posted.append(args)
    ns=dict(STATUS_COLOR={},core=core,read_latest=lambda:current[0],state=state,flush_inbox=lambda:flushed.append(True),post_or_edit=post,cfg={'wowhead':'https://example.invalid'},app_commands=SimpleNamespace(Choice=Choice),discord=SimpleNamespace(Embed=Embed,Color=SimpleNamespace(blurple=lambda:0)))
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),'actual-bot-material-callbacks','exec'),ns)
    def interaction():return SimpleNamespace(user=SimpleNamespace(id=1,display_name='Synthetic tester'),response=Response())
    with patch('time.time',return_value=NOW):
        i=interaction();await ns['craft_cmd'](i,'id:30001');text=i.response.messages[0][1]['embed'].description
        check('actual Discord craft callback names the observed crafter base yield',WHO in text and '5 output items per craft' in text and 'Linen Cloth x2' in text)
        check('actual Discord craft callback excludes proc and supply guarantees','not guaranteed' in text and 'not live material availability' in text)
        current[0].g['recipes'][WHO]['profs']['Tailoring']['outputEvidence']['recipes']['item:30001']['state']='variable'
        i=interaction();await ns['craft_cmd'](i,'id:30001');text=i.response.messages[0][1]['embed'].description
        check('actual Discord craft callback explicitly labels unknown exact ingredients','UNKNOWN' in text and 'Linen Cloth x2' not in text)
        i=interaction();await ns['bank_cmd'](i,'linen');text=i.response.messages[0][0][0]
        check('actual Discord bank callback never relabels unknown as exact zero','UNKNOWN' in text and '0 available' not in text)
        emb=ns['request_embed']('direct',dict(who='Tyler Baker',item=2589,qty=2,status='pending'),current[0])
        check('actual persistent request embed exposes unknown restock instead of omitting it',any(f.name=='Available / restock quantity' and 'UNKNOWN' in f.value and 'manually' in f.value for f in emb.fields))
        current[0].item_names[2589]='Linen Cloth '+('x'*110)
        choices=await ns['item_autocomplete'](interaction(),'')
        check('actual 100-character autocomplete keeps uncertainty before a long item name',choices[0].name.startswith('Unknown availability') and len(choices[0].name)<=100)
        i=interaction();await ns['request_cmd'](i,'id:2589',2)
        text=i.response.messages[0][0][0]
        check('actual request callback keeps pending request while stating unknown restock','Restock quantity is unknown' in text and 'UNKNOWN' in text and posted[-1][1]['status']=='pending')
        check('callback test uses only inert local post/flush substitutes',len(posted)==1 and len(flushed)==1)
asyncio.run(exercise())
print(f"\n{check.failed} failed")
sys.exit(1 if check.failed else 0)
