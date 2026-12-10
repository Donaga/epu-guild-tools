"""Private SavedVariables snapshots and isolated restore rehearsals.

Never executes Lua, writes into a WoW installation, or bundles bot/helper keys.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid

import epu_core

FORMAT = 1
MAX_BYTES = 64 * 1024 * 1024
VARIABLES = {'EPUGuildDB', 'EPUGuildCharDB'}
BLOCKED_PARTS = {'wtf', 'interface', 'addons', 'epuguildsync'}


def _plain(path):
    path = Path(os.path.abspath(path))
    for part in (path, *path.parents):
        if part.is_symlink() or (hasattr(part, 'is_junction') and part.is_junction()):
            raise ValueError('Links and junctions are not supported for backup or rehearsal paths.')
    return path


def _offline(path):
    path = _plain(path)
    if any(part.lower() in BLOCKED_PARTS for part in path.parts):
        raise ValueError('Choose a private recovery folder outside game and helper directories.')
    return path


def _read(path):
    path = _plain(path)
    before = path.stat()
    if not path.is_file() or before.st_size > MAX_BYTES:
        raise ValueError('Expected a regular saved-data file no larger than 64 MiB.')
    with path.open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    after = path.stat()
    if len(data) > MAX_BYTES or (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError('Saved data changed while being read; retry after logging out.')
    return data


def _variable(data):
    try:
        parsed = epu_core.parse_saved_variables(data.decode('utf-8-sig'))
    except (ValueError, UnicodeError, IndexError, StopIteration, RecursionError, OverflowError) as exc:
        raise ValueError('Saved data could not be parsed safely; original files were not changed.') from exc
    if len(parsed) != 1 or next(iter(parsed)) not in VARIABLES or not isinstance(next(iter(parsed.values())), dict):
        raise ValueError('Only EPUGuildDB or EPUGuildCharDB table saves are supported.')
    return next(iter(parsed))


def snapshot(sources, destination):
    """Create a new private bundle. Never overwrite or prune another backup."""
    sources = list(sources)
    if not 1 <= len(sources) <= 256:
        raise ValueError('Select between 1 and 256 EPU saved-data files.')
    destination = _offline(destination)
    records, payloads = [], []
    for index, source in enumerate(sources, 1):
        source = _plain(source)
        if source.name != 'EPUGuild.lua':
            raise ValueError('Select EPUGuild.lua SavedVariables files, not configuration or credentials.')
        data = _read(source)
        variable = _variable(data)
        filename = f'save-{index:03d}.lua'
        records.append({'file': filename, 'variable': variable, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
        payloads.append(data)
    manifest = {'format': FORMAT, 'id': uuid.uuid4().hex, 'created_utc': dt.datetime.now(dt.timezone.utc).isoformat(), 'files': records}
    destination.mkdir(parents=False, exist_ok=False)
    # An incomplete bundle has no manifest and cannot pass verification.
    for record, data in zip(records, payloads):
        with (destination / record['file']).open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
    with (destination / 'manifest.json').open('x', encoding='utf-8') as stream:
        json.dump(manifest, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())
    verify(destination)
    return manifest


def verify(bundle):
    """Verify size, digest and parseability; checksum integrity is not authentication."""
    bundle = _plain(bundle)
    try:
        manifest = json.loads(_read(bundle / 'manifest.json').decode('utf-8'))
        if not isinstance(manifest, dict) or type(manifest.get('format')) is not int or manifest['format'] != FORMAT:
            raise ValueError('Unsupported backup format.')
        records = manifest['files']
        if not isinstance(records, list) or not 1 <= len(records) <= 256:
            raise ValueError('Invalid backup inventory.')
        for index, record in enumerate(records, 1):
            if not isinstance(record, dict) or record.get('file') != f'save-{index:03d}.lua':
                raise ValueError('Invalid backup filename or order.')
            data = _read(bundle / record['file'])
            if type(record.get('bytes')) is not int or len(data) != record['bytes'] or hashlib.sha256(data).hexdigest() != record.get('sha256'):
                raise ValueError('Backup integrity check failed.')
            if _variable(data) != record.get('variable'):
                raise ValueError('Backup variable inventory does not match.')
    except (KeyError, TypeError, UnicodeError, RecursionError) as exc:
        raise ValueError('Malformed backup manifest.') from exc
    return manifest


def rehearse(bundle, destination):
    """Materialize a verified snapshot in a NEW offline directory, never live saves."""
    bundle = _plain(bundle)
    manifest = verify(bundle)
    destination = _offline(destination)
    # Read and revalidate all bytes before creating any output. Do not trust a
    # verification result if the cloud client changed a file in the meantime.
    payloads = []
    for record in manifest['files']:
        data = _read(bundle / record['file'])
        if hashlib.sha256(data).hexdigest() != record['sha256']:
            raise ValueError('Backup changed after verification.')
        payloads.append(data)
    destination.mkdir(parents=False, exist_ok=False)
    for index, (record, data) in enumerate(zip(manifest['files'], payloads), 1):
        slot = destination / f'save-{index:03d}'
        slot.mkdir()
        target = slot / 'EPUGuild.lua'
        with target.open('xb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if _read(target) != data or _variable(data) != record['variable']:
            raise ValueError('Rehearsal verification failed; do not use its output.')
    return {'files': len(payloads), 'status': 'verified rehearsal; no live files restored'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    create = commands.add_parser('snapshot', help='Create a NEW private backup directory')
    create.add_argument('--source', type=Path, action='append', required=True)
    create.add_argument('--destination', type=Path, required=True)
    check = commands.add_parser('verify', help='Read-only integrity and parse check')
    check.add_argument('bundle', type=Path)
    restore = commands.add_parser('rehearse', help='Restore only to a NEW offline rehearsal directory')
    restore.add_argument('bundle', type=Path)
    restore.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'snapshot':
            result = snapshot(args.source, args.destination)
            print(f"Verified private backup: {len(result['files'])} files. Contains private saved data; do not publish.")
        elif args.command == 'verify':
            result = verify(args.bundle)
            print(f"Integrity verified: {len(result['files'])} files. No live files changed.")
        else:
            result = rehearse(args.bundle, args.destination)
            print(f"Verified rehearsal: {result['files']} files. No live files restored.")
    except (OSError, ValueError) as exc:
        # Do not print OS exception paths, saved contents, or private inventory.
        print('Backup/rehearsal failed. Check file access, save validity, backup integrity, and use a new offline destination.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
