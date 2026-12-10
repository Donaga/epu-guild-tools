"""Signed cloud round trip proves both directions, without exposing credentials."""
import importlib.util,json,tempfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epu-discord'))
import shared_bridge as bridge
spec=importlib.util.spec_from_file_location('epu_helper',Path(__file__).resolve().parents[1]/'sync-helper/helper.py')
helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);folder=root/'shared';folder.mkdir();wow=root/'wow';wow.mkdir()
    cfg={'helper':'volunteer','guild':'Example Guild','secret':'x'*48,'characters':['Tyler Baker']}
    (folder/'connection.json').write_text(json.dumps(cfg))
    local={}
    rows=helper.diagnose(folder,wow,local,probe=True)
    assert any(r['check']=='Cloud round trip' and r['status']=='WAIT' for r in rows)
    assert local.get('diagnostic_nonce')
    assert cfg['secret'] not in json.dumps(rows)
    assert any(r['check']=='Addon' and r['status']=='FAIL' for r in rows)
    probe=bridge.verify(folder/'diagnostic-probe.json',cfg['helper'],cfg['guild'],'probe',cfg['secret'])
    assert probe['payload']['nonce']==local['diagnostic_nonce']
    class State:
        data={'inbox':[]}
        def save(self):pass
    bot={'guild_key':cfg['guild'],'sync_helpers':{cfg['helper']:{'folders':[str(folder)],'secret':cfg['secret'],'characters':cfg['characters']}}}
    bridge.publish(bot,State())
    rows=helper.diagnose(folder,wow,local)
    assert any(r['check']=='Cloud round trip' and r['status']=='PASS' for r in rows)
    ack=json.loads((folder/'diagnostic-ack.json').read_text());ack['payload']['nonce']='wrong';(folder/'diagnostic-ack.json').write_text(json.dumps(ack))
    assert any(r['check']=='Cloud round trip' and r['status']=='WAIT' for r in helper.diagnose(folder,wow,local))
    bridge.atomic(folder/'diagnostic-ack.json',bridge.envelope(cfg['helper'],cfg['guild'],'probe-ack',{'nonce':'0'*32},cfg['secret']))
    assert any(r['check']=='Cloud round trip' and r['status']=='WAIT' for r in helper.diagnose(folder,wow,local))
    assert any(r['check']=='Connection' and r['status']=='FAIL' for r in helper.diagnose(root/'missing',wow))
print('PASS helper diagnostics: signed round trip, stale nonce and forged response rejection, missing setup and credential privacy')
