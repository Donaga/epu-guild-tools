"""Private backup integrity and isolated recovery: never mutate live fixtures."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epu-discord'))
import saved_backup as backup


def passed(label):
    print('PASS ' + label)


def rejects(fn, label):
    try:
        fn()
    except (OSError, ValueError):
        passed(label)
    else:
        raise AssertionError(label)


with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    source = root / 'account' / 'EPUGuild.lua'
    source.parent.mkdir()
    data = b'EPUGuildDB = { ["goldDaily"] = { ["2026-12-10"] = { ["in"] = 125, ["out"] = 42 } }, ["privateNote"] = "private marker" }\n'
    source.write_bytes(data)
    char = root / 'character' / 'EPUGuild.lua'
    char.parent.mkdir()
    char.write_bytes(b'EPUGuildCharDB = { ["filters"] = { ["mine"] = true } }\n')
    bundle = root / 'backup-one'
    manifest = backup.snapshot([source, char], bundle)
    assert manifest['format'] == 1 and len(manifest['files']) == 2
    assert source.read_bytes() == data
    passed('account/character snapshots preserve original bytes and tables')
    inventory = (bundle / 'manifest.json').read_text()
    assert 'private marker' not in inventory and str(source) not in inventory
    passed('manifest excludes saved contents and source paths')
    before = {p.name: p.read_bytes() for p in bundle.iterdir()}
    backup.verify(bundle)
    assert before == {p.name: p.read_bytes() for p in bundle.iterdir()}
    passed('verification is read-only')
    rejects(lambda: backup.snapshot([source], bundle), 'existing backup is never overwritten')
    restored = root / 'rehearsal'
    result = backup.rehearse(bundle, restored)
    assert result['files'] == 2 and (restored / 'save-001' / 'EPUGuild.lua').read_bytes() == data
    assert (restored / 'save-002' / 'EPUGuild.lua').read_bytes() == char.read_bytes()
    passed('restore rehearsal preserves daily summaries and preferences exactly')
    rejects(lambda: backup.rehearse(bundle, restored), 'existing restore destination is never overwritten')
    # A broken current save does not block recovering an older verified bundle.
    source.write_bytes(b'EPUGuildDB = { broken')
    backup.rehearse(bundle, root / 'corrupt-save-recovery')
    assert source.read_bytes() == b'EPUGuildDB = { broken'
    passed('corrupt live fixture recovery rehearses without overwriting active save')
    rejects(lambda: backup.snapshot([source], root / 'bad-save'), 'malformed source rejected before output creation')
    assert not (root / 'bad-save').exists()
    source.write_bytes(data)
    altered = bundle / 'save-001.lua'
    altered.write_bytes(data + b' ')
    rejects(lambda: backup.rehearse(bundle, root / 'tampered-output'), 'tampered payload blocks rehearsal before output creation')
    assert not (root / 'tampered-output').exists()
    altered.write_bytes(data)
    original = (bundle / 'manifest.json').read_bytes()
    for mutation, label in [
        (lambda m: m.update(format=2), 'unknown format rejected'),
        (lambda m: m.update(format=True), 'boolean format rejected'),
        (lambda m: m['files'][0].update(file='../EPUGuild.lua'), 'manifest path traversal rejected'),
        (lambda m: m['files'][0].update(bytes=True), 'boolean byte count rejected'),
        (lambda m: m['files'][0].update(variable='WrongDB'), 'variable mismatch rejected'),
        (lambda m: m.update(files=[]), 'empty inventory rejected'),
    ]:
        current = json.loads(original)
        mutation(current)
        (bundle / 'manifest.json').write_text(json.dumps(current))
        rejects(lambda: backup.verify(bundle), label)
    (bundle / 'manifest.json').write_bytes(original)
    for forbidden in ['WTF', 'Interface', 'AddOns', 'EPUGuildSync']:
        parent = root / forbidden
        parent.mkdir()
        rejects(lambda: backup.rehearse(bundle, parent / 'output'), 'rehearsal refuses ' + forbidden + ' directories')
    cfg = root / 'connection.json'
    cfg.write_text('{"secret":"do-not-copy"}')
    rejects(lambda: backup.snapshot([cfg], root / 'config-backup'), 'connection credentials are not accepted as saved data')
    source.write_text('OTHER = {}')
    rejects(lambda: backup.snapshot([source], root / 'wrong-variable'), 'unexpected saved variable rejected')
    source.write_text('EPUGuildDB = {}\nOTHER = {}')
    rejects(lambda: backup.snapshot([source], root / 'extra-variable'), 'extra top-level variables rejected')
    source.write_bytes(data)
    with patch.object(backup, 'MAX_BYTES', 10):
        rejects(lambda: backup.snapshot([source], root / 'oversized'), 'oversized save rejected')
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
        assert backup.main(['verify', str(root / 'private-personal-path')]) == 1
    assert 'private-personal-path' not in stderr.getvalue()
    passed('CLI failures do not expose private paths or contents')
    # Model a cloud file changing between the initial verify and rehearsal read.
    real_verify = backup.verify
    def swap_after_verify(path):
        checked = real_verify(path)
        altered.write_bytes(data + b' ')
        return checked
    with patch.object(backup, 'verify', swap_after_verify):
        rejects(lambda: backup.rehearse(bundle, root / 'changed-output'), 'post-verification file swap blocked')
    assert not (root / 'changed-output').exists()
    altered.write_bytes(data)
    # Mutate the actual fixture after its bytes are read but before the second
    # stat, reproducing an interrupted concurrent save rather than mocking failure.
    original_open = Path.open
    class ChangingRead:
        def __init__(self, stream): self.stream = stream
        def __enter__(self): return self
        def __exit__(self, *args): self.stream.close()
        def read(self, limit):
            contents = self.stream.read(limit)
            with original_open(source, 'ab') as writer:
                writer.write(b' ')
            return contents
    def open_with_change(path, *args, **kwargs):
        stream = original_open(path, *args, **kwargs)
        return ChangingRead(stream) if path == source and args and args[0] == 'rb' else stream
    with patch.object(Path, 'open', open_with_change):
        rejects(lambda: backup.snapshot([source], root / 'unstable'), 'concurrent source write produces no backup')
    assert not (root / 'unstable').exists()
