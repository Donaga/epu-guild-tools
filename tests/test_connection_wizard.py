"""E10 real CLI and mutation paths; all configs/keys/folders are disposable fixtures."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import stat
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epu-discord'))
import connection_wizard as wizard
import shared_bridge as bridge

failed = 0


def check(name, ok):
    global failed
    print(('PASS ' if ok else 'FAIL ') + name)
    failed += not ok


def rejects(call, message=None):
    try:
        call()
    except wizard.WizardError as error:
        return message is None or message in str(error)
    return False


with tempfile.TemporaryDirectory(prefix='epu-e10-') as temporary:
    root = Path(temporary)
    private = root / 'private'
    private.mkdir()
    config = private / 'config.json'
    initial = dict(token='PRIVATE_BOT_TOKEN', guild_key='Fixture Guild', other_setting={'keep': 1}, sync_helpers={})
    config.write_bytes(wizard._encode(initial))
    a, b, c = [root / p for p in ('provider-a-helper-one', 'provider-b-helper-one', 'provider-a-helper-two')]
    for folder in (a, b, c):
        folder.mkdir()
    plan = wizard.prepare(config, 'create', 'one', ['Ana Stone', 'Ben Stone'], [a, b])
    check('preview preparation is read-only', not list(a.iterdir()) and json.loads(config.read_bytes()) == initial and list(private.iterdir()) == [config])
    preview = plan.preview()
    check('preview identifies character scope and individual folders', 'Ana Stone, Ben Stone' in preview and str(a) in preview and str(b) in preview)
    check('preview excludes token and generated key', 'PRIVATE_BOT_TOKEN' not in preview and b'PRIVATE_BOT_TOKEN' not in repr(plan).encode() and json.loads(plan.replacements[config])['sync_helpers']['one']['secret'] not in preview)
    check('preview states unchanged permissions and unknown cloud delivery', 'rank and game permissions are unchanged' in preview and 'do not prove' in preview)
    check('cancel writes nothing', wizard.apply(plan, 'cancel') is None and not list(a.iterdir()) and list(private.iterdir()) == [config])
    backup = wizard.apply(plan, 'APPLY')
    cfg = json.loads(config.read_bytes())
    one = cfg['sync_helpers']['one']
    connection = json.loads((a / 'connection.json').read_bytes())
    check('create writes matching existing connection format to both providers', connection == dict(helper='one', guild='Fixture Guild', secret=one['secret'], characters=['Ana Stone', 'Ben Stone']) and (a / 'connection.json').read_bytes() == (b / 'connection.json').read_bytes())
    helper_path = Path(__file__).resolve().parents[1] / 'sync-helper' / 'helper.py'
    spec = importlib.util.spec_from_file_location('fixture_helper_app', helper_path)
    helper_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper_app)
    loaded = helper_app.connection(str(a), str(root / 'fixture-wow'))
    check('existing helper loader accepts wizard-created connection unchanged', loaded['helper'] == 'one' and loaded['secret'] == one['secret'] and loaded['characters'] == one['characters'])
    check('new connection is member-only and unrelated config preserved', one['enabled'] and one['officer'] is False and cfg['token'] == initial['token'] and cfg['other_setting'] == initial['other_setting'])
    check('private backup is outside provider trees and preserves original config', backup.parent == private and (backup / '0.json').read_bytes() == wizard._encode(initial))
    manifest = json.loads((backup / 'manifest.json').read_bytes())
    check('backup records absence of newly created connection files', [r['existed'] for r in manifest['files']] == [True, False, False])
    check('already existing helper cannot be silently replaced', rejects(lambda: wizard.prepare(config, 'create', 'one', ['Other Person'], [c])))
    check('cross-helper shared folder cannot be reused', rejects(lambda: wizard.prepare(config, 'create', 'two', ['Other Person'], [a]), 'own separate'))
    nested = a / 'nested'
    nested.mkdir()
    check('nested helper folders rejected', rejects(lambda: wizard.prepare(config, 'create', 'two', ['Other Person'], [nested])))
    check('organizer config folder cannot become shared helper folder', rejects(lambda: wizard.prepare(config, 'create', 'two', ['Other Person'], [private])))
    check('duplicate provider folders rejected', rejects(lambda: wizard.prepare(config, 'create', 'two', ['Other Person'], [c, c])))
    check('scope flags cannot silently modify rotation', rejects(lambda: wizard.prepare(config, 'rotate', 'one', ['Other Person'])))
    wizard.apply(wizard.prepare(config, 'create', 'two', ['Chris Baker'], [c]), 'APPLY')
    before_rotation = json.loads(config.read_bytes())
    two_bytes = (c / 'connection.json').read_bytes()
    old_key = before_rotation['sync_helpers']['one']['secret']
    rotation = wizard.prepare(config, 'rotate', 'one')
    wizard.apply(rotation, 'APPLY')
    cfg = json.loads(config.read_bytes())
    new_key = cfg['sync_helpers']['one']['secret']
    check('rotation changes only selected helper key', old_key != new_key and cfg['sync_helpers']['two'] == before_rotation['sync_helpers']['two'] and two_bytes == (c / 'connection.json').read_bytes())
    check('rotation retains exact selected scope and role', {k:v for k,v in cfg['sync_helpers']['one'].items() if k != 'secret'} == {k:v for k,v in before_rotation['sync_helpers']['one'].items() if k != 'secret'})
    packet_path = root / 'signed.json'
    bridge.atomic(packet_path, bridge.envelope('one', 'Fixture Guild', 'feed', {'enabled': True}, new_key))
    check('rotated connection interoperates with existing signature verifier', bridge.verify(packet_path, 'one', 'Fixture Guild', 'feed', json.loads((a / 'connection.json').read_bytes())['secret'])['payload']['enabled'])
    try:
        bridge.verify(packet_path, 'one', 'Fixture Guild', 'feed', old_key)
        rejected = False
    except ValueError:
        rejected = True
    check('old key no longer verifies newly signed feeds', rejected)
    old_connection = (a / 'connection.json').read_bytes()
    revoke = wizard.prepare(config, 'revoke', 'one')
    wizard.apply(revoke, 'APPLY')
    cfg = json.loads(config.read_bytes())
    check('revoke independently disables one helper', cfg['sync_helpers']['one']['enabled'] is False and cfg['sync_helpers']['two']['enabled'] is True)
    check('revoke retains old connection key for normal signed disable publication', (a / 'connection.json').read_bytes() == old_connection and cfg['sync_helpers']['one']['secret'] == new_key)
    state = bridge.core.State(str(root / 'fixture-state.json'))
    bridge.publish(cfg, state)
    disabled = bridge.verify(a / 'to-game.json', 'one', 'Fixture Guild', 'feed', new_key)
    active = bridge.verify(c / 'to-game.json', 'two', 'Fixture Guild', 'feed', cfg['sync_helpers']['two']['secret'])
    check('existing publisher independently signs disabled and enabled feeds', disabled['payload']['enabled'] is False and active['payload']['enabled'] is True)
    check('rotation cannot reenable revoked connection', rejects(lambda: wizard.prepare(config, 'rotate', 'one')))
    stale = wizard.prepare(config, 'rotate', 'two')
    cfg['other_setting']['keep'] = 2
    config.write_bytes(wizard._encode(cfg))
    check('changed config invalidates preview', rejects(lambda: wizard.apply(stale, 'APPLY'), 'changed after preview'))
    stale = wizard.prepare(config, 'rotate', 'two')
    (c / 'connection.json').write_bytes(two_bytes + b' ')
    check('changed connection bytes invalidate preview', rejects(lambda: wizard.apply(stale, 'APPLY'), 'changed after preview'))
    (c / 'connection.json').write_bytes(two_bytes)
    old_config = config.read_bytes()
    old_conn = (c / 'connection.json').read_bytes()
    rollback = wizard.prepare(config, 'rotate', 'two')
    real_replace = wizard._replace
    def fail_config(path, raw):
        if path == config:
            raise OSError('PRIVATE_PATH_OR_SECRET_MUST_NOT_ESCAPE')
        return real_replace(path, raw)
    with patch.object(wizard, '_replace', side_effect=fail_config):
        check('interrupted config replacement reports rollback', rejects(lambda: wizard.apply(rollback, 'APPLY'), 'rolled back'))
    check('rollback restores selected files and preserves peer', config.read_bytes() == old_config and (c / 'connection.json').read_bytes() == old_conn and (a / 'connection.json').read_bytes() == old_connection)
    check('normal failure releases lock and temporary files', not list(private.glob('*.wizard-lock')) and not list(root.rglob('*.tmp')))
    lock = config.with_name(config.name + '.wizard-lock')
    lock.write_text('prior session')
    check('existing wizard lock prevents overlapping applies', rejects(lambda: wizard.apply(wizard.prepare(config, 'rotate', 'two'), 'APPLY'), 'lock exists'))
    lock.unlink()
    script = Path(wizard.__file__)
    command = [sys.executable, str(script), '--config', str(config), 'rotate', '--helper', 'two']
    result = subprocess.run(command, input='cancel\n', text=True, capture_output=True)
    check('actual CLI previews and cancels safely', result.returncode == 0 and 'Cancelled. No files changed.' in result.stdout and config.read_bytes() == old_config)
    result = subprocess.run(command, input='APPLY\n', text=True, capture_output=True)
    check('actual CLI confirmation applies existing connection rotation', result.returncode == 0 and 'Applied locally.' in result.stdout and json.loads(config.read_bytes())['sync_helpers']['two']['secret'] != json.loads(two_bytes)['secret'])
    check('CLI output never reveals credentials', all(value not in result.stdout + result.stderr for value in [old_key, new_key, initial['token'], json.loads(config.read_bytes())['sync_helpers']['two']['secret']]))
    result = subprocess.run([sys.executable, str(script), '--config', str(root / 'missing-private.json'), 'revoke', '--helper', 'two'], text=True, capture_output=True)
    check('CLI errors avoid raw paths and tracebacks', result.returncode == 1 and str(root) not in result.stdout + result.stderr and 'Traceback' not in result.stderr)
    # No folder writes are required to disable an inaccessible/offline connection.
    cfg = json.loads(config.read_bytes())
    cfg['sync_helpers']['two']['folders'] = [str(root / 'unavailable-provider')]
    config.write_bytes(wizard._encode(cfg))
    wizard.apply(wizard.prepare(config, 'revoke', 'two'), 'APPLY')
    check('revocation remains available when provider folder is absent', json.loads(config.read_bytes())['sync_helpers']['two']['enabled'] is False)
    # A folder gaining unrelated contents between preview and apply also invalidates creation.
    fresh = root / 'fresh'
    fresh.mkdir()
    create = wizard.prepare(config, 'create', 'three', ['Newbie Stone'], [fresh])
    (fresh / 'unrelated.txt').write_text('retain me')
    check('new folder contents invalidate pending creation', rejects(lambda: wizard.apply(create, 'APPLY'), 'must be empty') and (fresh / 'unrelated.txt').read_text() == 'retain me')

with tempfile.TemporaryDirectory(prefix='epu-e10-failures-') as temporary:
    root = Path(temporary)
    private = root / 'private'
    private.mkdir()
    config = private / 'config.json'
    original = wizard._encode({'guild_key': 'Fixture Guild', 'token': 'PRIVATE_TOKEN', 'sync_helpers': {}})
    config.write_bytes(original)
    a, b = root / 'a', root / 'b'
    a.mkdir()
    b.mkdir()
    plan = wizard.prepare(config, 'create', 'helper', ['Ana Stone'], [a, b])
    real_replace = wizard._replace
    def fail_second(path, raw):
        if path.parent == b:
            raise OSError('fixture failure')
        return real_replace(path, raw)
    with patch.object(wizard, '_replace', side_effect=fail_second):
        check('failure on second provider rolls back first provider', rejects(lambda: wizard.apply(plan, 'APPLY'), 'rolled back'))
    check('failed create leaves config and both provider folders unchanged', config.read_bytes() == original and not list(a.iterdir()) and not list(b.iterdir()))
    # Deliberately interrupt the rollback too: report incompleteness, keep backup.
    with patch.object(wizard, '_replace', side_effect=fail_second), patch.object(Path, 'unlink', autospec=True) as unlink:
        real_unlink = __import__('os').unlink
        def fail_connection(path, *args, **kwargs):
            if path.name == 'connection.json':
                raise OSError('fixture rollback failure')
            real_unlink(path)
        unlink.side_effect = fail_connection
        check('rollback failure is explicit instead of claiming success', rejects(lambda: wizard.apply(plan, 'APPLY'), 'rollback is incomplete'))
    check('incomplete rollback retains private original and unchanged bot config', config.read_bytes() == original and all((p / '0.json').read_bytes() == original for p in private.glob('connection-backup-*')))

with patch.object(Path, 'lstat', return_value=SimpleNamespace(st_mode=stat.S_IFDIR, st_reparse_tag=0xA0000003)):
    check('Windows junctions are rejected even before Python 3.12', rejects(lambda: wizard._path('fixture-junction'), 'Linked folders'))
with patch.object(Path, 'lstat', return_value=SimpleNamespace(st_mode=stat.S_IFLNK, st_reparse_tag=0)):
    check('symbolic links are rejected', rejects(lambda: wizard._path('fixture-link'), 'Linked folders'))

print('Connection wizard:', failed, 'failed')
sys.exit(bool(failed))
