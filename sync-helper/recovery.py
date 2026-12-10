"""Private helper backup actions. No live restore or automatic file discovery."""
from pathlib import Path
import datetime as dt
import json
import os
import uuid
import saved_backup

MAP_NAME = 'source-map.json'
MAX_MAP_BYTES = 1024 * 1024


def new_destination(parent, kind):
    if kind not in ('backup', 'rehearsal'):
        raise ValueError('Unknown recovery action.')
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%d-%H%M%S')
    return Path(parent) / ('EPU-' + kind + '-' + stamp + '-' + uuid.uuid4().hex[:8])


def map_status(bundle, manifest):
    """Check mapping matches this bundle, never authenticate its origin/paths."""
    path = Path(bundle) / MAP_NAME
    if not path.exists():
        return 'missing', []
    try:
        if path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
            raise ValueError('Linked mapping.')
        with path.open('rb') as stream:
            raw = stream.read(MAX_MAP_BYTES + 1)
        if len(raw) > MAX_MAP_BYTES:
            raise ValueError('Large mapping.')
        mapping = json.loads(raw.decode('utf-8'))
        if not isinstance(mapping, dict) or type(mapping.get('format')) is not int or mapping['format'] != 1:
            raise ValueError('Invalid mapping format.')
        bundle_id=manifest.get('id')
        if not isinstance(bundle_id,str) or len(bundle_id)!=32 or any(c not in '0123456789abcdef' for c in bundle_id):
            raise ValueError('Missing bundle identity.')
        if mapping.get('bundle_id') != bundle_id or not isinstance(mapping.get('files'), list):
            raise ValueError('Wrong bundle mapping.')
        entries = mapping['files']
        if len(entries) != len(manifest['files']):
            raise ValueError('Wrong mapping inventory.')
        for entry, record in zip(entries, manifest['files']):
            if not isinstance(entry, dict) or any(entry.get(k) != record[k] for k in ('file', 'sha256', 'bytes', 'variable')):
                raise ValueError('Wrong payload mapping.')
            origin = entry.get('selected_source')
            if not isinstance(origin, str) or not 1 <= len(origin) <= 4096:
                raise ValueError('Invalid source reference.')
        return 'matches', entries
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        return 'mismatch', []


def create_backup(sources, destination):
    sources = list(sources)
    manifest = saved_backup.snapshot(sources, destination)
    mapping = {'format': 1, 'bundle_id': manifest['id'], 'files': []}
    for source, record in zip(sources, manifest['files']):
        mapping['files'].append({**record, 'selected_source': str(Path(source).absolute())})
    try:
        raw = json.dumps(mapping, ensure_ascii=True, indent=2).encode('utf-8') + b'\n'
        if len(raw) > MAX_MAP_BYTES:
            raise ValueError('Mapping too large.')
        with (Path(destination) / MAP_NAME).open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    except (OSError, ValueError):
        # The snapshot is still verified. Do not mislabel a completed backup as
        # absent just because its optional private identity note could not save.
        return {'manifest': manifest, 'mapping': 'missing', 'entries': []}
    status, entries = map_status(destination, manifest)
    return {'manifest': manifest, 'mapping': status, 'entries': entries}


def inspect_backup(bundle):
    manifest = saved_backup.verify(bundle)
    status, entries = map_status(bundle, manifest)
    return {'manifest': manifest, 'mapping': status, 'entries': entries}


def rehearse_backup(bundle, destination):
    # Mapping is advisory only; it never chooses a file's destination.
    result = saved_backup.rehearse(bundle, destination)
    result['mapping'] = inspect_backup(bundle)['mapping']
    return result


def summary(result):
    manifest = result['manifest']
    lines = [str(len(manifest['files'])) + ' saved-data file(s) verified.',
             'Private snapshot: keep saved data and original paths out of public channels.']
    if result['mapping'] == 'matches':
        lines += ['Source map matches this bundle ID and payload hashes.',
                  'Origin/path labels are unverified references, never restore targets.']
        for entry in result['entries'][:10]:
            # JSON escaping keeps unusual characters in a path legible as text.
            lines.append(entry['file'] + ' (' + entry['variable'] + ') <- ' + json.dumps(entry['selected_source'], ensure_ascii=False))
        if len(result['entries']) > 10:
            lines.append('Remaining source references are in the private source-map.json.')
    else:
        lines.append('Source map ' + result['mapping'] + ': use your own private account/character notes. Do not trust source labels.')
    return '\n'.join(lines)
