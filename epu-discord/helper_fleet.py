"""Read-only organizer evidence; no new wire fields or live-health inference.

Call collect(cfg) only with an organizer-approved in-memory configuration. The
returned list uses ordinal labels, never helper IDs, characters, paths or keys.
No CLI auto-loads a private configuration and no probe is created here.
"""
from pathlib import Path
import time

import shared_bridge as bridge


def _stamp(value, now):
    return type(value) in (int, float) and 0 < value <= now


def _age(value, now):
    return int(now - value) if _stamp(value, now) else None


def _packets(cfg, helper, entry, filename, direction):
    for folder in entry.get('folders', []):
        try:
            packet = bridge.verify(Path(folder) / filename, helper,
                                   cfg['guild_key'], direction, entry['secret'])
            if isinstance(packet.get('payload'), dict):
                yield packet
        except (OSError, ValueError, KeyError, TypeError):
            # Never return exception strings, which may contain private paths.
            continue


def _latest(packets):
    return max(packets, key=lambda p: p['sequence'], default=None)


def collect(cfg):
    """Return safe evidence rows from existing signed files without mutation.

    Missing, invalid, expired or future observation timestamps remain unknown.
    A queued count is a feed snapshot, not outstanding work proven at the game.
    A receipt means it was published locally, not received by the helper.
    Labels follow configuration insertion order; callers must not persist them
    as connection identifiers or substitute private labels in shareable output.
    """
    now = time.time()
    uploads = dict(bridge.read_helper_uploads(cfg))
    rows = []
    for number, (helper, entry) in enumerate(cfg.get('sync_helpers', {}).items(), 1):
        row = dict(connection=f'Connection {number}', enabled=bool(entry.get('enabled', True)),
                   status='UNKNOWN', online='UNKNOWN', helper_version='UNKNOWN',
                   game_import='UNKNOWN', upload_at=None, upload_age=None,
                   game_save_at=None, game_save_age=None, feed_at=None, feed_age=None,
                   queued_count=None, oldest_queued_age=None, queue_unknown_age_count=None,
                   receipt='UNKNOWN', probe_at=None, probe_age=None,
                   probe_reply='UNKNOWN', probe_reply_at=None)
        rows.append(row)
        if not row['enabled']:
            row['status'] = 'DISABLED'
            continue
        upload = uploads.get(helper)
        if upload and _stamp(upload['issued'], now):
            row.update(status='UPLOAD_OBSERVED', upload_at=upload['issued'],
                       upload_age=_age(upload['issued'], now))
            saved = upload['payload']['snapshot'].get('saved')
            if _stamp(saved, now):
                row.update(game_save_at=saved, game_save_age=_age(saved, now))
        feed = _latest(_packets(cfg, helper, entry, 'to-game.json', 'feed'))
        if feed and _stamp(feed['issued'], now):
            row.update(feed_at=feed['issued'], feed_age=_age(feed['issued'], now))
            payload = feed['payload']
            entries = payload.get('entries')
            if (isinstance(entries, list) and len(entries) <= 2000
                    and all(isinstance(e, dict) and isinstance(e.get('id'), str)
                            and isinstance(e.get('kind'), str)
                            and e['kind'] in bridge.KINDS for e in entries)):
                ages = [_age(e.get('t'), now) for e in entries]
                known = [age for age in ages if age is not None]
                row.update(queued_count=len(entries),
                           oldest_queued_age=max(known, default=None),
                           queue_unknown_age_count=sum(age is None for age in ages))
            received = payload.get('received_sequence')
            if row['upload_at'] is not None and type(received) is int:
                row['receipt'] = ('PUBLISHED_FOR_OBSERVED_UPLOAD'
                                  if received >= upload['sequence'] else 'NOT_YET_PUBLISHED')
        probe = _latest(p for p in _packets(cfg, helper, entry, 'diagnostic-probe.json', 'probe')
                        if isinstance(p['payload'].get('nonce'), str)
                        and len(p['payload']['nonce']) == 32)
        if probe and _stamp(probe['issued'], now):
            row.update(probe_at=probe['issued'], probe_age=_age(probe['issued'], now),
                       probe_reply='NOT_OBSERVED')
            reply = _latest(p for p in _packets(cfg, helper, entry, 'diagnostic-ack.json', 'probe-ack')
                            if p['payload'].get('nonce') == probe['payload']['nonce']
                            and probe['issued'] <= p['issued'] <= now)
            if reply:
                row.update(probe_reply='PUBLISHED_LOCALLY', probe_reply_at=reply['issued'])
    return rows


def format_report(rows):
    """Render only fixed labels and validated scalar evidence from collect()."""
    def age(value):
        return f'{value}s ago' if type(value) is int and value >= 0 else 'unknown'

    lines = ['Helper fleet: recorded organizer-side evidence',
             'Online status, helper version and game import: UNKNOWN.',
             'Local receipts/replies do not prove cloud delivery or Discord updates.']
    for number, row in enumerate(rows, 1):
        enabled = row.get('enabled') is True
        lines.append(f'Connection {number}: ' + ('enabled' if enabled else 'disabled'))
        if not enabled:
            continue
        lines.append('  Signed upload: ' + age(row.get('upload_age'))
                     + '; saved game export: ' + age(row.get('game_save_age')))
        count = row.get('queued_count')
        queue = str(count) if type(count) is int and count >= 0 else 'unknown'
        lines.append('  Queued at feed publication: ' + queue
                     + '; oldest known action: ' + age(row.get('oldest_queued_age'))
                     + '; feed observed: ' + age(row.get('feed_age')))
        unknown = row.get('queue_unknown_age_count')
        if type(unknown) is int and unknown > 0:
            lines.append(f'  Queued actions with unknown age: {unknown}')
        receipt = {'PUBLISHED_FOR_OBSERVED_UPLOAD': 'published for observed upload',
                   'NOT_YET_PUBLISHED': 'not yet published for observed upload'}
        reply = {'PUBLISHED_LOCALLY': 'reply published locally; helper receipt unknown',
                 'NOT_OBSERVED': 'no matching reply observed'}
        lines.append('  Bot receipt: ' + receipt.get(row.get('receipt'), 'unknown'))
        lines.append('  Opt-in probe: ' + age(row.get('probe_age')) + '; '
                     + reply.get(row.get('probe_reply'), 'reply unknown'))
    return '\n'.join(lines)
