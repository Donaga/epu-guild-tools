"""Real organizer CLI consumes optional signed health fixtures without mutation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'epu-discord'))
import helper_health as health
import shared_bridge as bridge
failed=0
def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok
with tempfile.TemporaryDirectory(prefix='epu-health-cli-') as temporary:
    root=Path(temporary);folder=root/'provider';folder.mkdir()
    cfg=dict(helper='PRIVATE_HELPER',guild='PRIVATE_GUILD',secret='PRIVATE_SECRET_'*5,characters=['PRIVATE_CHARACTER'],folder=str(folder))
    bridge.atomic(folder/'to-game.json',bridge.envelope(cfg['helper'],cfg['guild'],'feed',dict(enabled=True,characters=cfg['characters'],entries=[]),cfg['secret'],1))
    health.publish(cfg,{},'0.44.0',True)
    config=root/'private-config.json';config.write_text(json.dumps(dict(guild_key=cfg['guild'],sync_helpers={cfg['helper']:dict(enabled=True,secret=cfg['secret'],characters=cfg['characters'],folders=[str(folder)])})))
    before={str(p):p.read_bytes() for p in root.rglob('*') if p.is_file()}
    command=[sys.executable,str(ROOT/'epu-discord/helper_fleet.py'),'--config',str(config)]
    plain=subprocess.run(command,capture_output=True,text=True)
    machine=subprocess.run(command+['--json'],capture_output=True,text=True)
    rows=json.loads(machine.stdout)
    check('actual text CLI explicitly labels self-reported version',plain.returncode==0 and '0.44.0 (helper-reported;' in plain.stdout)
    check('actual JSON CLI distinguishes report from unknown online/import',machine.returncode==0 and rows[0]['helper_version']=='0.44.0' and rows[0]['helper_version_source']=='HELPER_REPORTED' and rows[0]['online']==rows[0]['game_import']=='UNKNOWN')
    check('actual CLI excludes private labels paths keys and report scope hash','PRIVATE_' not in plain.stdout+machine.stdout and str(root) not in plain.stdout+machine.stdout and health.scope_key(cfg) not in plain.stdout+machine.stdout)
    check('both organizer consumer modes are read-only',before=={str(p):p.read_bytes() for p in root.rglob('*') if p.is_file()})
    health.withdraw(cfg,{})
    result=subprocess.run(command+['--json'],capture_output=True,text=True);row=json.loads(result.stdout)[0]
    check('actual CLI stops exposing version after signed withdrawal',row['health_report']=='WITHDRAWN' and row['helper_version']=='UNKNOWN' and row['reported_observations'] is None)
print('Helper health CLI:',failed,'failed')
sys.exit(bool(failed))
