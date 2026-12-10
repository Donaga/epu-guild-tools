"""Read-only sync observations never invent live delivery, import or outcome proof."""
import importlib.util,json,tempfile,time,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epu-discord'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sync-helper'))
import shared_bridge as bridge
spec=importlib.util.spec_from_file_location('progress_helper',Path(__file__).resolve().parents[1]/'sync-helper/helper.py')
helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
n=0
def check(label,ok):
 global n
 assert ok,label
 n+=1;print('PASS '+label)
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);folder=root/'shared';folder.mkdir();wow=root/'wow';wow.mkdir()
 cfg={'helper':'private-helper','guild':'Private Guild','secret':'x'*48,'characters':['Private Player']}
 (folder/'connection.json').write_text(json.dumps(cfg))
 now=int(time.time()); ids=['private-action-a','private-action-b']
 payload={'enabled':True,'characters':cfg['characters'],'entries':[{'id':x,'kind':'request','note':'PRIVATE CONTENT'} for x in ids],'received_sequence':0}
 def feed(seq=100,p=None):
  bridge.atomic(folder/'to-game.json',bridge.envelope(cfg['helper'],cfg['guild'],'feed',payload if p is None else p,cfg['secret'],seq))
 def rows(local=None):return {r['stage']:r for r in helper.sync_progress(folder,wow,local,now)}
 feed()
 r=rows()
 check('seven stages are visible',len(r)==7)
 check('queue is a signed feed observation, not live Discord',r['Bot queue']['status']=='OBSERVED' and 'unknown' in r['Bot queue']['detail'])
 check('unwritten local stage remains waiting',r['Local inbox staging']['status']=='WAIT')
 check('missing saved export and upload remain waiting',r['Saved game export']['status']=='WAIT' and r['Local upload']['status']=='WAIT')
 local={'feed_sequence':100,'owned_ids':ids,'upload_sequence':300,'uploaded_at':now-20}
 r=rows(local)
 check('matching local staging does not claim game import',r['Local inbox staging']['status']=='STAGED' and r['Saved game handling']['status']=='WAIT')
 check('local upload is not cloud receipt',r['Local upload']['status']=='WRITTEN' and r['Bot receipt']['status']=='WAIT')
 gd=SimpleNamespace(key=cfg['guild'],db={'syncHelperCharacter':cfg['characters'][0],'syncHelperGuild':cfg['guild'],'syncHelperExported':now-60},inbox_done={ids[0]:now-60})
 before={p.name:p.read_bytes() for p in folder.iterdir()};state_before=json.dumps(local,sort_keys=True)
 with patch.object(bridge.core,'find_saved_variables',return_value=[root/'fake.lua']),patch.object(bridge.core,'load_guild_data',return_value=gd):
  r=rows(local)
  check('saved handling reports partial IDs without claiming application',r['Saved game handling']['status']=='OBSERVED' and '1 of 2' in r['Saved game handling']['detail'] and 'rejected/stale' in r['Saved game handling']['detail'])
  check('saved export timestamp is distinct from upload time',r['Saved game export']['at']==now-60 and r['Local upload']['at']==now-20)
  check('formatted observations have explicit UTC timestamps',' UTC' in helper.format_sync_progress(list(r.values())))
  text=json.dumps(r)
  check('progress hides secrets, names, IDs, content and paths',all(x not in text for x in [cfg['secret'],cfg['guild'],cfg['helper'],cfg['characters'][0],ids[0],'PRIVATE CONTENT',str(root)]))
  check('read-only view does not alter local state or shared files',before=={p.name:p.read_bytes() for p in folder.iterdir()} and state_before==json.dumps(local,sort_keys=True))
  payload['received_sequence']=300;feed()
  check('only signed sequence receipt acknowledges upload',rows(local)['Bot receipt']['status']=='ACKNOWLEDGED')
  other=dict(cfg,helper='other',folder=str(folder),wow_path=str(wow))
  unrelated={r['stage']:r for r in helper.sync_progress(folder,wow,local,now,context=other)}
  check('changing connection cannot reuse old staging or upload receipts',unrelated['Local inbox staging']['status']=='WAIT' and unrelated['Bot receipt']['status']=='WAIT')
  current=dict(cfg,folder=str(folder),wow_path=str(wow))
  bound={r['stage']:r for r in helper.sync_progress(folder,wow,local,now,context=current)}
  check('matching connection context retains verified receipts',bound['Bot receipt']['status']=='ACKNOWLEDGED')
  gd.db['syncHelperCharacter']='Unapproved Player'
  check('unapproved saved export cannot establish import',rows(local)['Saved game export']['status']=='WAIT')
 payload['enabled']=False;feed()
 check('disabled connection has an explicit staging state',rows(local)['Local inbox staging']['status']=='DISABLED')
 feed(seq=99)
 check('older signed feed is not presented as current',rows(local)['Incoming cloud feed']['status']=='WAIT')
 feed();data=json.loads((folder/'to-game.json').read_text());data['payload']['received_sequence']=999;(folder/'to-game.json').write_text(json.dumps(data))
 check('forged receipt cannot prove progress',rows(local)['Bot receipt']['status']=='UNKNOWN')
 payload['characters']=[{}];feed()
 check('malformed approval data remains non-actionable',rows(local)['Saved game export']['status']=='WAIT')
 check('missing connection returns a safe complete unknown view',len(helper.sync_progress(root/'missing',wow))==7)
print(str(n)+' sync-progress checks passed')
