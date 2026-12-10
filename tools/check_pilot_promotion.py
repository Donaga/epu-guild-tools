"""Read-only local comparison of pilot/stable candidate assets; never promotes.

Equality establishes byte identity only, not provenance, safety or live acceptance.
Run against explicitly selected local artifact directories. No extraction/execution.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

MAX_ASSET = 512 * 1024 * 1024


def _linked(path):
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or getattr(info, 'st_reparse_tag', 0) in (0xA0000003, 0xA000000C)


def expected_names(version):
    if not isinstance(version, str) or not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise ValueError('Use one existing numeric release version.')
    return sorted([prefix + '-' + version + '.zip' for prefix in
                   ('EPUGuild', 'epu-discord', 'EPU-Updater', 'EPU-Sync-Helper')] + ['release.json'])


def inventory(directory, version):
    directory = Path(directory).absolute()
    for parent in (directory, *directory.parents):
        if _linked(parent):
            raise ValueError('Linked artifact paths are not accepted.')
    names = expected_names(version)
    if set(p.name for p in directory.iterdir()) != set(names):
        raise ValueError('Artifact inventory must match the five release assets exactly.')
    records = []
    for name in names:
        path = directory / name
        if _linked(path) or not path.is_file():
            raise ValueError('Artifacts must be regular files.')
        before = path.stat()
        if not 0 < before.st_size <= MAX_ASSET:
            raise ValueError('Artifact size is invalid.')
        digest = hashlib.sha256()
        size = 0
        with path.open('rb') as stream:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_ASSET:
                    raise ValueError('Artifact exceeds the size limit.')
                digest.update(chunk)
        after = path.stat()
        if size != before.st_size or (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError('Artifact changed during observation.')
        records.append(dict(name=name, bytes=size, sha256=digest.hexdigest()))
    return records


def compare(pilot, candidate, version):
    """Return safe asset hashes only when the complete inventories are identical."""
    if Path(pilot).resolve() == Path(candidate).resolve():
        raise ValueError('Compare distinct artifact snapshots.')
    first, second = inventory(pilot, version), inventory(candidate, version)
    if first != second:
        raise ValueError('Candidate differs from the pilot bytes. Promotion is not established.')
    return {'version': version, 'identity': 'BYTE_IDENTICAL', 'assets': first,
            'live_acceptance': 'NOT_ESTABLISHED', 'publication': 'NOT_PERFORMED'}


def main(argv=None):
    class SafeParser(argparse.ArgumentParser):
        def error(self, message):
            self.print_usage(sys.stderr)
            self.exit(2, 'Invalid comparison arguments; use --help.\n')
    parser = SafeParser(prog='check-pilot-promotion', description=__doc__)
    parser.add_argument('--pilot-dir', required=True, type=Path)
    parser.add_argument('--candidate-dir', required=True, type=Path)
    parser.add_argument('--version', required=True)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(compare(args.pilot_dir, args.candidate_dir, args.version), sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError):
        print('Artifact identity check failed. Review the selected inventories privately; no promotion occurred.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
