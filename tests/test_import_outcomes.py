"""Importer observations describe EPU data, never physical or external actions."""
from simcore import *
import sys,tempfile,json,copy
from pathlib import Path
from types import SimpleNamespace
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'sync-helper'),str(Path(__file__).resolve().parents[1]/'epu-discord')]
import import_outcomes as outcomes
import epu_core as core
A=Client('Chris Baker');clients[A.name]=A;tick(2)
A.ex("__ns.G().bank.Bank={v=__now,money=0,items={[2589]=20},seen={[2589]=true}};__chat=0;__invite=0;SendChatMessage=function() __chat=__chat+1 end;GuildInvite=function() __invite=__invite+1 end")
def load(entries):
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'Inbox.lua';core.write_inbox(str(path),entries);A.ex('dofile('+json.dumps(str(path).replace('\\','/'))+');__ns.ProcessInbox()')
def row():return A.ev('__ns.db.importOutcomes.rows[1]')
def state():return row()['state']
request={'id':'FIXTURE-A','kind':'request','who':'Tyler Baker','item':2589,'qty':2,'note':'PRIVATE NOTE','t':int(A.ev('__now'))}
load([request])
check('actual request importer records changed EPU data only',state()=='applied' and row()['reason']=='data_changed' and row()['next']=='fulfil_manual')
check('application observation never sends mail invitation or chat',A.ev('__chat==0 and __invite==0'))
check('source digest matches helper byte-for-byte',row()['signature']==outcomes.signature(request))
A.ex('__oldAt=__ns.db.importOutcomes.rows[1].at;__oldU=__ns.G().requests["d-FIXTURE-A"].u')
load([request])
check('already handled replay preserves prior observation and data',A.ev('__ns.db.importOutcomes.rows[1].at==__oldAt and __ns.G().requests["d-FIXTURE-A"].u==__oldU'))
A.ex('__ns.db.inboxDone["FIXTURE-A"]=nil')
load([request])
check('existing request truthy return is no-change rather than application',state()=='no_change' and row()['reason']=='unchanged')
stale=dict(request,id='FIXTURE-STALE',bridge=True,guild='Different Guild',bridgeIssued=request['t'])
load([stale])
check('stale/cross-guild handled discard is explicit rejection',state()=='rejected' and row()['reason']=='stale_bridge' and A.ev('__ns.db.inboxDone["FIXTURE-STALE"]~=nil and __ns.G().requests["d-FIXTURE-STALE"]==nil'))
missing=dict(request,id='FIXTURE-WAIT',item=999999)
load([missing])
check('unresolved handler stays pending and retries without a success receipt',state()=='pending' and not row()['handled'] and A.ev('__ns.db.inboxDone["FIXTURE-WAIT"]==nil'))
unknown={'id':'FIXTURE-NEW','kind':'future_companion_kind','t':request['t']}
load([unknown])
check('unknown handled kind remains unknown instead of accepted',state()=='unknown' and row()['reason']=='unsupported_kind')
A.ex("__ns.IsTrusted=function() return false end;__ns.IsSyncHelper=function() return true end")
load([{'id':'FIXTURE-ROLE','kind':'news','title':'PRIVATE TITLE','text':'PRIVATE CONTENT','t':request['t']}])
check('helper role rejection neither grants permission nor marks handled',state()=='rejected' and row()['reason']=='role_blocked' and A.ev('__ns.db.inboxDone["FIXTURE-ROLE"]==nil'))
A.ex("__partial={id='FIXTURE-PARTIAL',kind='request',item=2589};__begin=__ns.BeginInboxOutcome(__partial);__ns.G().requests['d-FIXTURE-PARTIAL']={status='pending'};__ns.FinishInboxOutcome(__partial,__begin,false)")
check('partially changed record with false result cannot become accepted',state()=='partial' and row()['reason']=='data_partial' and not row()['handled'])
A.ex("__ns.InboxOutcomeSignature({id='UTF8',kind='request',note='é 😀',qty=1e12})")
check('UTF8 and integer formatting share a stable bounded digest',A.ev("__ns.InboxOutcomeSignature({id='UTF8',kind='request',note='é 😀',qty=1e12})")==outcomes.signature({'id':'UTF8','kind':'request','note':'é 😀','qty':10**12}))
A.ex("__secret={};issecretvalue=function(v) return v==__secret end;__secretDigest=__ns.InboxOutcomeSignature({id='SECRET',kind='request',note=__secret});issecretvalue=nil")
check('secret source values produce no persisted signature',A.ev('__secretDigest==nil'))
check('nested or excessive input cannot invent payload correlation',outcomes.signature({'id':'x','nested':{}}) is None and outcomes.signature({'id':'x','note':'x'*9000}) is None)
A.ex("for i=1,250 do local e={id='BOUND'..i,kind='request'};__ns.FinishInboxOutcome(e,__ns.BeginInboxOutcome(e),false) end")
check('private evidence retention is globally bounded',A.ev('#__ns.db.importOutcomes.rows')==200)
A.ex("__entry={id='scope',kind='request'};__scope=__ns.BeginInboxOutcome(__entry);__scope.guild='OTHER';__ns.FinishInboxOutcome(__entry,__scope,true)")
check('mismatched guild observation cannot write evidence',A.ev('__ns.db.importOutcomes.rows[1].id')=='BOUND250')
# Helper report validates only saved approved scope and never interpolates private data.
now=request['t'];entry=dict(request);sig=outcomes.signature(entry)
r={'guild':'PRIVATE GUILD','character':'PRIVATE CHAR','id':entry['id'],'signature':sig,'kind':'request','state':'applied','reason':'data_changed','next':'fulfil_manual','handled':True,'at':now}
gd=SimpleNamespace(key='PRIVATE GUILD',db={'syncHelperCharacter':'PRIVATE CHAR','importOutcomes':{'v':1,'rows':[r]}})
status,detail=outcomes.summarize([gd],[entry],now)
check('saved outcome display distinguishes application and manual next step',status=='OBSERVED' and '1 applied' in detail and '1 applied data change(s)' in detail and 'never proof' in detail)
check('public aggregate hides names IDs notes signatures and paths',all(x not in detail for x in ('PRIVATE','FIXTURE',sig,'/secret/path')))
check('changed payload with reused handled ID is unknown',outcomes.summarize([gd],[dict(entry,qty=3)],now)[0]=='UNKNOWN')
for field,value in [('guild','wrong'),('character','wrong'),('state',{}),('kind',{}),('next',{}),('at',float('inf'))]:
 bad=copy.deepcopy(gd);bad.db['importOutcomes']['rows'][0][field]=value
 try:result=outcomes.summarize([bad],[entry],now)[0]
 except Exception:result='CRASH'
 check('malformed or wrong-scope '+field+' evidence stays unknown',result=='UNKNOWN')
other=copy.deepcopy(gd);other.db['importOutcomes']['rows'][0].update(state='no_change',reason='unchanged')
check('conflicting helper observations remain unknown',outcomes.summarize([gd,other],[entry],now)[0]=='UNKNOWN')
check('old exporter without evidence stays unknown',outcomes.summarize([SimpleNamespace(key=gd.key,db={})],[entry],now)[0]=='UNKNOWN')
check('no queued action is idle, not acceptance',outcomes.summarize([gd],[],now)[0]=='IDLE')
# Optional evidence failures must not affect the original dispatcher.
A.ex("__beginHook=__ns.BeginInboxOutcome;__ns.BeginInboxOutcome=function() error('PRIVATE ERROR') end")
load([dict(request,id='FIXTURE-HOOK')])
check('optional recorder failure cannot block request application',A.ev('__ns.G().requests["d-FIXTURE-HOOK"]~=nil and __ns.db.inboxDone["FIXTURE-HOOK"]~=nil'))
A.ex('__ns.BeginInboxOutcome=__beginHook')
# Read the real dumped Lua variables, not a hand-built evidence object.
A.ex("__ns.IsTrusted=function() return true end")
export_entry=dict(request,id='FIXTURE-EXPORT',note='PRIVATE EXPORT NOTE')
load([export_entry])
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'EPUGuild.lua';A.ex('__fire("PLAYER_LOGOUT");__dumpSV('+json.dumps(str(path).replace('\\','/'))+')')
 saved=core.load_guild_data(str(path),'E Pluribus Unum')
 check('actual saved export retains locally scoped outcome evidence',outcomes.summarize([saved],[export_entry],now)[0]=='OBSERVED')
 import shared_bridge
 public=shared_bridge.public_snapshot(saved,saved.db['syncHelperCharacter'],True)
 check('public signed snapshot does not upload private importer evidence','importOutcomes' not in str(public) and 'FIXTURE-EXPORT' not in str(public.get('importOutcomes','')))
partial=copy.deepcopy(gd);partial.db['importOutcomes']['rows'][0].update(state='partial',reason='data_partial',handled=False)
check('partial application gives a partial stage, not success',outcomes.summarize([partial],[entry],now)[0]=='PARTIAL')
rejected=copy.deepcopy(gd);rejected.db['importOutcomes']['rows'][0].update(state='rejected',reason='stale_bridge')
check('rejection gives a blocked stage instead of completion',outcomes.summarize([rejected],[entry],now)[0]=='BLOCKED')
inconsistent=copy.deepcopy(gd);inconsistent.db['importOutcomes']['rows'][0]['reason']='role_blocked'
check('contradictory applied reason cannot establish acceptance',outcomes.summarize([inconsistent],[entry],now)[0]=='UNKNOWN')
import helper as helper_gui
check('role rejection advice precedes generic unhandled reload advice',helper_gui.sync_progress_advice([{'stage':k,'status':v} for k,v in [('Incoming cloud feed','VERIFIED'),('Local inbox staging','STAGED'),('Saved game handling','WAIT'),('Saved importer outcomes','BLOCKED')]]).startswith('Next check: importer outcomes.'))
check('no importer fixture runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
