"""Actual organizer CLI, using only temporary configs and signed evidence."""
import contextlib
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epu-discord'))
import helper_fleet as fleet
import shared_bridge as bridge

failed = 0

def check(name, ok):
    global failed
    print(('PASS ' if ok else 'FAIL ') + name)
    failed += not ok

with tempfile.TemporaryDirectory(prefix='epu-fleet-cli-') as directory:
    root = Path(directory)
    folder = root / 'PRIVATE_FOLDER'
    folder.mkdir()
    secret = 'PRIVATE_SECRET' * 4
    config = root / 'PRIVATE_CONFIG.json'
    cfg = {'token': 'PRIVATE_BOT_TOKEN', 'guild_key': 'PRIVATE_GUILD', 'private_note': 'PRIVATE_NOTE',
           'sync_helpers': {'PRIVATE_HELPER': {'enabled': True, 'secret': secret,
               'characters': ['PRIVATE_CHARACTER'], 'folders': [str(folder)]}}}
    config.write_text(json.dumps(cfg))
    payload = {'snapshot': {'character': 'PRIVATE_CHARACTER', 'guild_key': 'PRIVATE_GUILD',
                           'saved': int(time.time())-60, 'game': {'notes': 'PRIVATE_CONTENT', 'location': 'PRIVATE_LOCATION'},
                           'itemNames': {}, 'itemClass': {}}}
    bridge.atomic(folder / 'to-bot.json', bridge.envelope('PRIVATE_HELPER', 'PRIVATE_GUILD', 'upload', payload, secret))
    bridge.atomic(folder / 'diagnostic-probe.json', bridge.envelope('PRIVATE_HELPER', 'PRIVATE_GUILD', 'probe', {'nonce':'a'*32}, secret))
    bridge.atomic(folder / 'diagnostic-ack.json', bridge.envelope('PRIVATE_HELPER', 'PRIVATE_GUILD', 'probe-ack', {'nonce':'a'*32}, secret))
    command = [sys.executable, str(Path(fleet.__file__)), '--config', str(config)]
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
    result = subprocess.run(command, capture_output=True, text=True)
    check('real CLI renders signed evidence with safe ordinal labels', result.returncode == 0 and 'Connection 1: enabled' in result.stdout and 'reply published locally' in result.stdout)
    check('text output explicitly preserves unknown online version and import', 'Online status, helper version and game import: UNKNOWN.' in result.stdout)
    check('text output excludes config keys paths identities contents and nonces', all(value not in result.stdout+result.stderr for value in ['PRIVATE_', str(root), secret, 'a'*32]))
    result = subprocess.run(command + ['--json'], capture_output=True, text=True)
    rows = json.loads(result.stdout)
    check('real JSON CLI returns sanitized signed observations', result.returncode == 0 and rows[0]['status'] == 'UPLOAD_OBSERVED' and rows[0]['probe_reply'] == 'PUBLISHED_LOCALLY')
    check('JSON output preserves unknown fields and exposes no private labels', all(rows[0][k] == 'UNKNOWN' for k in ('online','helper_version','game_import')) and 'PRIVATE_' not in result.stdout)
    check('both CLI modes leave every fixture byte unchanged', before == {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()})
    projected = fleet.load_report_config(config)
    check('validated config projection drops unrelated credentials and notes', set(projected) == {'guild_key','sync_helpers'} and 'PRIVATE_BOT_TOKEN' not in json.dumps(projected) and 'PRIVATE_NOTE' not in json.dumps(projected))
    with patch.object(bridge, 'atomic', side_effect=AssertionError('no writes')), patch.object(bridge, 'publish', side_effect=AssertionError('no publication')), contextlib.redirect_stdout(io.StringIO()):
        check_status = fleet.main(['--config', str(config)])
    check('CLI never creates a probe or publishes a feed', check_status == 0)
    invalid = [[], {}, dict(cfg, guild_key=42), dict(cfg, sync_helpers=[])]
    for field, value in [('secret','short'),('characters','PRIVATE_CHARACTER'),('folders',['relative']),('enabled','yes')]:
        bad = copy.deepcopy(cfg)
        bad['sync_helpers']['PRIVATE_HELPER'][field] = value
        invalid.append(bad)
    for index, value in enumerate(invalid):
        config.write_text(json.dumps(value))
        result = subprocess.run(command, capture_output=True, text=True)
        check('invalid config fails without echo or traceback '+str(index), result.returncode == 1 and 'PRIVATE_' not in result.stderr and str(root) not in result.stderr and 'Traceback' not in result.stderr and not result.stdout)
    config.write_text('{PRIVATE_SECRET')
    result = subprocess.run(command, capture_output=True, text=True)
    check('malformed JSON error never echoes parser content', result.returncode == 1 and 'PRIVATE_' not in result.stderr)
    config.write_text('x'*(1024*1024+1))
    result = subprocess.run(command, capture_output=True, text=True)
    check('oversized config rejected with fixed error', result.returncode == 1 and len(result.stderr) < 200)
    result = subprocess.run(command + ['--PRIVATE_SECRET'], capture_output=True, text=True)
    check('argument errors never echo unknown values or script paths', result.returncode == 2 and 'PRIVATE_' not in result.stderr and str(root) not in result.stderr)
    result = subprocess.run([sys.executable, str(Path(fleet.__file__))], capture_output=True, text=True)
    check('config is explicit and never autodiscovered', result.returncode == 2 and not result.stdout)
    config.write_text(json.dumps({'guild_key':'Fixture Guild','sync_helpers':{}}))
    result = subprocess.run(command, capture_output=True, text=True)
    check('empty fleet has clear output', result.returncode == 0 and 'No configured helper connections.' in result.stdout)
print('Helper fleet CLI:', failed, 'failed')
sys.exit(bool(failed))
