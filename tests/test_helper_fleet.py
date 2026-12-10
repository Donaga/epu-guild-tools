"""E09 report contract: synthetic signed folders, no private config or network."""
import copy
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'epu-discord'))
import shared_bridge as bridge
import helper_fleet as fleet

failed = 0


def check(name, ok):
    global failed
    print(('PASS ' if ok else 'FAIL ') + name)
    failed += not ok


NOW = 1800000000
with tempfile.TemporaryDirectory(prefix='epu-e09-') as directory, \
        patch.object(bridge.time, 'time', return_value=NOW):
    root = Path(directory)
    folders = [root / 'private-provider-a', root / 'private-provider-b']
    for folder in folders:
        folder.mkdir()
    secret = 'PRIVATE_KEY_' * 5
    helper = 'PRIVATE_HELPER'
    cfg = {'guild_key': 'PRIVATE_GUILD', 'sync_helpers': {
        helper: dict(enabled=True, secret=secret, characters=['PRIVATE_CHARACTER'],
                     folders=list(map(str, folders))),
        'PRIVATE_SECOND_HELPER': dict(enabled=False, secret='unused', folders=[str(root / 'absent')])}}

    def write(filename, direction, payload, seq=1, issued=NOW-30, folder=0, signer=helper):
        with patch.object(bridge.time, 'time', return_value=issued):
            packet = bridge.envelope(signer, cfg['guild_key'], direction, payload, secret, seq)
        bridge.atomic(folders[folder] / filename, packet)
        return packet

    snap = dict(character='PRIVATE_CHARACTER', guild_key='PRIVATE_GUILD - Forever',
                saved=NOW-90, game={'notes': 'PRIVATE_NOTE', 'location': 'PRIVATE_LOCATION'},
                itemNames={}, itemClass={})
    payload = dict(snapshot=snap, acked=['PRIVATE_ACTION'])
    row = fleet.collect(cfg)[0]
    check('missing evidence is unknown, never offline', row['status'] == 'UNKNOWN' and row['online'] == 'UNKNOWN')
    check('disabled row exposes no stale evidence', fleet.collect(cfg)[1]['status'] == 'DISABLED' and fleet.collect(cfg)[1]['upload_at'] is None)
    write('to-bot.json', 'upload', payload, seq=10)
    row = fleet.collect(cfg)[0]
    check('signed approved upload exposes timestamp and save age', row['upload_age'] == 30 and row['game_save_age'] == 90)
    check('upload does not invent version online or import evidence', all(row[k] == 'UNKNOWN' for k in ('online', 'helper_version', 'game_import')))
    feed = dict(entries=[dict(id='PRIVATE_ACTION', kind='request', t=NOW-120),
                         dict(id='PRIVATE_UNKNOWN_TIME', kind='status')], received_sequence=9)
    write('to-game.json', 'feed', feed)
    row = fleet.collect(cfg)[0]
    check('queue snapshot includes unknown ages explicitly', row['queued_count'] == 2 and row['oldest_queued_age'] == 120 and row['queue_unknown_age_count'] == 1)
    check('older feed receipt does not acknowledge newer observed upload', row['receipt'] == 'NOT_YET_PUBLISHED')
    feed['received_sequence'] = 10
    write('to-game.json', 'feed', feed, seq=2)
    check('matching receipt is only local publication evidence', fleet.collect(cfg)[0]['receipt'] == 'PUBLISHED_FOR_OBSERVED_UPLOAD')
    feed['received_sequence'] = True
    write('to-game.json', 'feed', feed, seq=3)
    check('boolean receipt sequence stays unknown', fleet.collect(cfg)[0]['receipt'] == 'UNKNOWN')
    nonce = 'a' * 32
    write('diagnostic-probe.json', 'probe', {'nonce': nonce}, issued=NOW-20)
    check('opt-in probe can be observed without writing a reply', fleet.collect(cfg)[0]['probe_reply'] == 'NOT_OBSERVED')
    write('diagnostic-ack.json', 'probe-ack', {'nonce': 'b'*32}, issued=NOW-10)
    check('mismatched probe reply does not establish evidence', fleet.collect(cfg)[0]['probe_reply'] == 'NOT_OBSERVED')
    write('diagnostic-ack.json', 'probe-ack', {'nonce': nonce}, issued=NOW-25)
    check('reply older than probe does not establish evidence', fleet.collect(cfg)[0]['probe_reply'] == 'NOT_OBSERVED')
    write('diagnostic-ack.json', 'probe-ack', {'nonce': nonce}, issued=NOW-10, folder=1)
    row = fleet.collect(cfg)[0]
    check('matching signed reply across providers is locally published only', row['probe_reply'] == 'PUBLISHED_LOCALLY' and row['probe_age'] == 20)
    write('diagnostic-probe.json', 'probe', {'nonce': 'c'*32}, seq=2, issued=NOW-5, folder=1)
    check('newer delayed probe cannot inherit older acknowledgement', fleet.collect(cfg)[0]['probe_reply'] == 'NOT_OBSERVED')
    write('to-bot.json', 'upload', dict(payload, snapshot=dict(snap, saved=NOW-2)), seq=11, issued=NOW-2, folder=1)
    check('newest upload selected across provider copies', fleet.collect(cfg)[0]['upload_age'] == 2)
    reordered = copy.deepcopy(cfg)
    reordered['sync_helpers'][helper]['folders'].reverse()
    check('provider enumeration does not change report', fleet.collect(cfg) == fleet.collect(reordered))
    original = copy.deepcopy(cfg)
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
    with patch.object(bridge, 'atomic', side_effect=AssertionError('must not write')), \
            patch.object(bridge, 'publish', side_effect=AssertionError('must not publish')):
        rows = fleet.collect(cfg)
        report = fleet.format_report(rows)
    after = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
    check('report does not mutate files or input configuration', before == after and cfg == original)
    encoded = json.dumps(rows) + report
    check('structured and formatted reports exclude secrets identities notes and paths',
          all(value not in encoded for value in ['PRIVATE_', secret, str(root), nonce, 'private-provider']))
    check('report states receipt and online evidence limits', 'UNKNOWN' in report and 'do not prove cloud delivery' in report)
    spoofed = copy.deepcopy(rows)
    spoofed[0].update(connection='PRIVATE_NAME', status='PRIVATE_ERROR', receipt='PRIVATE_RECEIPT', probe_reply='PRIVATE_NONCE')
    check('formatter never echoes arbitrary labels or status text', 'PRIVATE_' not in fleet.format_report(spoofed))
    write('to-bot.json', 'upload', payload, seq=12, issued=NOW+5, folder=1)
    row = fleet.collect(cfg)[0]
    check('future upload cannot appear current', row['upload_age'] is None and row['receipt'] == 'UNKNOWN')
    for folder in (0, 1):
        write('to-bot.json', 'upload', payload, issued=NOW-86401, folder=folder)
    check('expired uploads stay unknown', fleet.collect(cfg)[0]['upload_at'] is None)
    write('to-bot.json', 'upload', payload, signer='wrong-helper')
    check('wrong helper signed upload stays unknown', fleet.collect(cfg)[0]['upload_at'] is None)
    write('to-bot.json', 'upload', dict(payload, snapshot=dict(snap, character='unapproved')))
    check('unapproved character upload stays unknown', fleet.collect(cfg)[0]['upload_at'] is None)
    write('to-bot.json', 'upload', payload)
    raw = json.loads((folders[0] / 'to-bot.json').read_text())
    raw['payload']['snapshot']['saved'] = NOW
    bridge.atomic(folders[0] / 'to-bot.json', raw)
    check('tampered upload stays unknown', fleet.collect(cfg)[0]['upload_at'] is None)
    (folders[0] / 'to-bot.json').write_text('{')
    check('partial upload does not break other connection rows', len(fleet.collect(cfg)) == 2 and fleet.collect(cfg)[0]['upload_at'] is None)
    write('to-game.json', 'feed', {'entries': 'PRIVATE_MALFORMED', 'received_sequence': []}, seq=4)
    check('malformed signed queue is unknown without raw payload output', fleet.collect(cfg)[0]['queued_count'] is None)
    write('to-game.json', 'feed', {'entries': [{'id': 'bad', 'kind': []}]}, seq=5)
    check('malformed action kind cannot break fleet reporting', fleet.collect(cfg)[0]['queued_count'] is None)
    write('to-game.json', 'feed', [], seq=6)
    check('non-object signed payload cannot break fleet reporting', fleet.collect(cfg)[0]['feed_at'] is None)
    cfg['sync_helpers'][helper]['enabled'] = False
    check('revocation suppresses all retained observations', fleet.collect(cfg)[0]['probe_at'] is None and fleet.collect(cfg)[0]['feed_at'] is None)

print('Helper fleet:', failed, 'failed')
sys.exit(bool(failed))
