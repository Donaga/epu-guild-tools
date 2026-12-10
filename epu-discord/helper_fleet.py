"""Read-only organizer evidence; optional reported observations never prove live health.

Call collect(cfg) only with an organizer-approved in-memory configuration. The
returned list uses ordinal labels, never helper IDs, characters, paths or keys.
No CLI auto-loads a private configuration and no probe is created here.
"""
from pathlib import Path
import time

import shared_bridge as bridge
import helper_health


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
                   game_import='UNKNOWN', helper_version_source='UNKNOWN', health_report='UNKNOWN',
                   health_report_at=None, health_report_age=None, reported_observations=None, upload_at=None, upload_age=None,
                   game_save_at=None, game_save_age=None, feed_at=None, feed_age=None,
                   queued_count=None, oldest_queued_age=None, queue_unknown_age_count=None,
                   receipt='UNKNOWN', probe_at=None, probe_age=None,
                   probe_reply='UNKNOWN', probe_reply_at=None)
        rows.append(row)
        if not row['enabled']:
            row['status'] = 'DISABLED'
            continue
        health=helper_health.read_report(cfg['guild_key'],helper,entry,now)
        if health:
            row['health_report']=health['status']
            if health['status']=='HELPER_REPORTED':
                row.update(helper_version=health['version'] or 'UNKNOWN',
                           helper_version_source='HELPER_REPORTED' if health['version'] else 'UNKNOWN',
                           health_report_at=health['observed_at'],health_report_age=health['age'],
                           reported_observations=health['observations'])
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
             ('Online status and game import: UNKNOWN; versions below are helper-reported.'
              if any(r.get('helper_version_source')=='HELPER_REPORTED' for r in rows) else
              'Online status, helper version and game import: UNKNOWN.'),
             'Local receipts/replies do not prove cloud delivery or Discord updates.']
    for number, row in enumerate(rows, 1):
        enabled = row.get('enabled') is True
        lines.append(f'Connection {number}: ' + ('enabled' if enabled else 'disabled'))
        if not enabled:
            continue
        reported=helper_health.version(row.get('helper_version')) if row.get('helper_version_source')=='HELPER_REPORTED' else None
        lines.append('  Helper version: '+(reported+' (helper-reported; '+age(row.get('health_report_age'))+')' if reported else 'unknown'))
        if row.get('health_report')=='WITHDRAWN':lines.append('  Optional helper observations: withdrawn')
        observations=row.get('reported_observations')
        if isinstance(observations,dict) and row.get('health_report')=='HELPER_REPORTED':
            now=time.time()
            for key,label in (('feed_at','feed'),('upload_at','upload'),('game_save_at','game save')):
                lines.append('  Helper-reported '+label+': '+age(_age(observations.get(key),now)))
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


def load_report_config(path):
    """Read only an explicitly selected organizer config; retain bridge fields only."""
    import json
    path = Path(path)
    if not path.is_absolute():
        raise ValueError('Use an absolute config path')
    with path.open('rb') as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError('Config too large')
    cfg = json.loads(raw)
    if not isinstance(cfg, dict):
        raise ValueError('Invalid config')
    guild = cfg.get('guild_key')
    helpers = cfg.get('sync_helpers')
    def text(value, limit):
        return isinstance(value, str) and 0 < len(value) <= limit and not any(ord(c) < 32 for c in value)
    if not text(guild, 256) or not isinstance(helpers, dict) or len(helpers) > 1000:
        raise ValueError('Invalid config')
    selected = {}
    for helper, entry in helpers.items():
        if not text(helper, 256) or not isinstance(entry, dict):
            raise ValueError('Invalid connection')
        secret, characters, folders = entry.get('secret'), entry.get('characters'), entry.get('folders')
        if (not text(secret, 512) or len(secret) < 32
                or not isinstance(characters, list) or not characters
                or len(characters) > 1000 or any(not text(c, 100) for c in characters)
                or not isinstance(folders, list) or not folders or len(folders) > 20
                or any(not text(p, 4096) or not Path(p).is_absolute() for p in folders)
                or type(entry.get('enabled', True)) is not bool
                or type(entry.get('officer', False)) is not bool):
            raise ValueError('Invalid connection')
        selected[helper] = dict(secret=secret, characters=characters, folders=folders,
                                enabled=entry.get('enabled', True), officer=entry.get('officer', False))
    return {'guild_key': guild, 'sync_helpers': selected}


def main(argv=None):
    """Credential-safe organizer entry point. No config discovery or file writes."""
    import argparse
    import json
    import sys
    class SafeParser(argparse.ArgumentParser):
        def error(self, message):
            # argparse's default message can echo arbitrary argument values.
            self.print_usage(sys.stderr)
            self.exit(2, 'Invalid report arguments. Use --help for the supported options.\n')
    parser = SafeParser(prog='helper-fleet', description='Read-only organizer report from existing signed local evidence.')
    parser.add_argument('--config', required=True, type=Path, help='Explicit absolute private organizer config path (never printed)')
    parser.add_argument('--json', action='store_true', help='Print only redacted observation rows as JSON')
    args = parser.parse_args(argv)
    try:
        rows = collect(load_report_config(args.config))
        print(json.dumps(rows, ensure_ascii=True, allow_nan=False) if args.json else
              (format_report(rows) if rows else 'No configured helper connections.'))
        return 0
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        print('Unable to read a valid organizer report configuration or its evidence. Check the selected file privately.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
