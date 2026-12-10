"""Signed optional importer receipts are advisory, scoped and independent of ack authority."""
import copy,json,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'epu-discord'),str(Path(__file__).resolve().parents[1]/'sync-helper')]
import shared_bridge as bridge,epu_core as core,import_evidence as evidence,import_outcomes
failed=0
def check(name,ok):
 global failed
 print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok
now=1800000000
with tempfile.TemporaryDirectory() as tmp,patch.object(bridge.time,'time',return_value=now):
 root=Path(tmp);folder=root/'private';folder.mkdir();wow=root/'wow';addon=wow/'Interface'/'AddOns'/'EPUGuild';addon.mkdir(parents=True);(addon/'EPUGuild.toc').write_text('InviteRequests.lua\n')
 sv=wow/'WTF'/'Account'/'ACCOUNT'/'SavedVariables'/'EPUGuild.lua';sv.parent.mkdir(parents=True);sv.write_text('fixture bytes only')
 secret='PRIVATE_SECRET'*5;guild='PRIVATE_GUILD';character='PRIVATE_CHARACTER';helper='PRIVATE_HELPER'
 cfg={'guild_key':guild,'sync_helpers':{helper:{'enabled':True,'secret':secret,'characters':[character],'folders':[str(folder)]}}}
 hc={'helper':helper,'guild':guild,'secret':secret,'characters':[character],'folder':str(folder),'wow_path':str(wow)}
 state=core.State(str(root/'state.json'))
 entry={'id':'PRIVATE_ACTION','kind':'request','who':'Applicant Test','item':2589,'qty':2,'t':now,'note':'PRIVATE_NOTE'}
 staged=dict(entry,guild=guild)
 row={'id':entry['id'],'signature':evidence.signature(staged),'kind':'request','at':now,'state':'applied','reason':'data_changed','handled':True,'next':'fulfil_manual'}
 db={'syncHelperCharacter':character,'syncHelperGuild':guild,'syncHelperExported':now,'importOutcomes':{'v':1,'rows':[dict(row,guild=guild,character=character,note='PRIVATE_NOT_EXPORTED')]}}
 game={'requests':{'d-'+entry['id']:{'who':entry['who'],'item':2589,'qty':2}}}
 gd=SimpleNamespace(key=guild,db=db,g=game,inbox_done={entry['id']:now})
 state.data['inbox']=[entry];bridge.publish(cfg,state);local={}
 with patch.object(bridge.core,'find_saved_variables',return_value=[sv]),patch.object(bridge.core,'load_guild_data',return_value=gd):bridge.helper_cycle(hc,local)
 packet=bridge.verify(folder/'to-bot.json',helper,guild,'upload',secret)
 check('actual helper uploads separately versioned optional observations',packet['payload']['import_observations_v1']['actions']==[row])
 check('optional upload projects no raw content or extra source fields','PRIVATE_NOTE' not in json.dumps(packet['payload']['import_observations_v1']) and 'PRIVATE_NOT_EXPORTED' not in str(packet['payload']['import_observations_v1']))
 check('public game snapshot remains separate from private evidence','importOutcomes' not in str(packet['payload']['snapshot']))
 bridge.reconcile_helper_acks(cfg,state)
 check('existing ack still prunes matching request independently',state.data['inbox']==[])
 ledger=copy.deepcopy(state.data['bridge_import_receipts_v1'][helper]);check('bot records validated observation before pruning',ledger['actions']==[row])
 bridge.publish(cfg,state);feed=bridge.verify(folder/'to-game.json',helper,guild,'feed',secret)
 check('bot returns per-action receipt through signed optional field',feed['payload']['import_receipts_v1']['upload_sequence']==local['upload_sequence'])
 status,detail=import_outcomes.receipt_summary(feed['payload'],local,hc,now)
 check('helper matches signed receipt to its exact observation upload',status=='ACKNOWLEDGED' and '1 applied' in detail and 'not a tamper-proof' in detail)
 check('receipt aggregate contains no character guild IDs notes paths or keys',all(v not in detail for v in [character,guild,entry['id'],entry['note'],secret,str(root)]))
 original=copy.deepcopy(packet);original['sequence']+=100
 expected=packet['payload']['import_observations_v1']['feed_sequence']
 for label,mutate in [
  ('unsupported version',lambda x:x.update(v=2)),('boolean version',lambda x:x.update(v=True)),('wrong character',lambda x:x.update(character='Wrong Person')),
  ('wrong guild',lambda x:x.update(guild='OTHER')),('old feed',lambda x:x.update(feed_sequence=expected-1)),
  ('extra raw field',lambda x:x.update(note='PRIVATE')),
  ('mismatched state reason',lambda x:x['actions'][0].update(reason='role_blocked')),
  ('unsupported completion code',lambda x:x['actions'][0].update(state='mail_sent')),
  ('future observation',lambda x:x['actions'][0].update(at=now+301)),
  ('excessive records',lambda x:x.update(actions=x['actions']*201))]:
  bad=copy.deepcopy(original);mutate(bad['payload']['import_observations_v1'])
  check(label+' extension cannot establish observation receipt',evidence.accept(bad,cfg['sync_helpers'][helper],guild,[entry],expected,None,now) is None)
 changed=copy.deepcopy(entry);changed['qty']=9
 check('same ID with changed queue payload receives no accepted action',evidence.accept(original,cfg['sync_helpers'][helper],guild,[changed],expected,None,now)['actions']==[])
 check('equal and older signed upload sequences cannot rewrite optional ledger',evidence.accept(packet,cfg['sync_helpers'][helper],guild,[entry],expected,ledger,now) is None)
 duplicate=copy.deepcopy(original);duplicate['payload']['import_observations_v1']['actions']*=2
 check('duplicate per-action observations invalidate optional extension',evidence.accept(duplicate,cfg['sync_helpers'][helper],guild,[entry],expected,None,now) is None)
 pending=copy.deepcopy(original);pending['payload']['import_observations_v1']['actions'][0].update(state='pending',reason='handler_pending',handled=False)
 check('pending data stays pending through receipt validation',evidence.accept(pending,cfg['sync_helpers'][helper],guild,[entry],expected,None,now)['actions'][0]['state']=='pending')
 news=dict(entry,kind='news');newsrow=dict(row,kind='news',next='none',signature=evidence.signature(dict(news,guild=guild)))
 officer_packet=copy.deepcopy(original);officer_packet['payload']['import_observations_v1']['actions']=[newsrow]
 check('optional evidence cannot grant officer receipt scope',evidence.accept(officer_packet,cfg['sync_helpers'][helper],guild,[news],expected,None,now)['actions']==[])
 # Invalid optional data must not block the unchanged original ack path.
 state.data['inbox']=[entry];bad=copy.deepcopy(packet['payload']);bad['import_observations_v1']={'v':999}
 bridge.atomic(folder/'to-bot.json',bridge.envelope(helper,guild,'upload',bad,secret,packet['sequence']+1000));bridge.reconcile_helper_acks(cfg,state)
 check('malformed optional extension leaves existing ack pruning behavior intact',state.data['inbox']==[] and state.data['bridge_import_receipts_v1'][helper]==ledger)
 bridge.publish(cfg,state);newfeed=bridge.verify(folder/'to-game.json',helper,guild,'feed',secret)
 check('receipt from a different upload sequence is not reused','import_receipts_v1' not in newfeed['payload'])
 for label,mutate in [('changed local upload',lambda p,l:l.update(upload_sequence=l['upload_sequence']+1)),('changed receipt state',lambda p,l:p['import_receipts_v1']['actions'][0].update(state='pending',reason='handler_pending',handled=False)),('unapproved character',lambda p,l:p.update(characters=[]))]:
  p=copy.deepcopy(feed['payload']);l=copy.deepcopy(local);mutate(p,l)
  check(label+' cannot establish helper receipt',import_outcomes.receipt_summary(p,l,hc,now)[0]=='UNKNOWN')
 check('old bot without optional receipt remains unknown',import_outcomes.receipt_summary({},local,hc,now)[0]=='UNKNOWN')
 cfg['sync_helpers'][helper]['enabled']=False;bridge.publish(cfg,state);disabled=bridge.verify(folder/'to-game.json',helper,guild,'feed',secret)
 check('disabled connection receives no optional receipt','import_receipts_v1' not in disabled['payload'])
 state.data['bridge_import_receipts_v1']=['MALFORMED PRIVATE']
 bridge.publish(cfg,state)
 check('malformed optional private ledger cannot block ordinary feed',bridge.verify(folder/'to-game.json',helper,guild,'feed',secret)['payload']['enabled'] is False)
 check('no authority fields were introduced',set(packet['payload'])=={'snapshot','acked','capabilities','import_observations_v1'} and 'importOutcomes' not in str(game))
sys.exit(bool(failed))
