"""Explicit local organizer connection wizard. Never starts a bot or sends data."""
import argparse
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import uuid

LIMIT = 8 * 1024 * 1024


class WizardError(Exception):
    """Fixed user-safe errors; never wrap raw configuration or OS exceptions."""


def _linked(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    # Python 3.10 also exposes Windows junction tags, before Path.is_junction.
    return stat.S_ISLNK(info.st_mode) or getattr(info, 'st_reparse_tag', 0) in (0xA0000003, 0xA000000C)


def _read(path):
    if _linked(path):
        raise WizardError('Linked files are not supported.')
    if not path.exists():
        return None
    with path.open('rb') as stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise WizardError('Selected file is too large.')
    return raw


def _json(raw):
    try:
        value = json.loads(raw)
    except (ValueError, TypeError, UnicodeError):
        raise WizardError('Selected JSON is invalid.') from None
    if not isinstance(value, dict):
        raise WizardError('Selected JSON must be an object.')
    return value


def _encode(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + '\n').encode('utf-8')


def _overlap(a, b):
    return a == b or a in b.parents or b in a.parents


def _path(value):
    path = Path(value).absolute()
    for part in (path, *path.parents):
        if _linked(part):
            raise WizardError('Linked folders are not supported.')
    return path.resolve()


@dataclass(repr=False)
class Plan:
    action: str
    helper: str
    characters: list
    folders: list
    officer: bool
    config_path: Path
    originals: dict = field(repr=False)
    replacements: dict = field(repr=False)

    def preview(self):
        # Local review only. Secret values and the remaining bot config never print.
        return '\n'.join([
            'LOCAL PRIVATE PREVIEW - do not post this screen publicly.',
            'Action: ' + self.action, 'Connection: ' + self.helper,
            'Character scope: ' + ', '.join(self.characters),
            'Existing officer transport: ' + ('yes (unchanged)' if self.officer else 'no'),
            'Organizer config: ' + str(self.config_path),
            *('Individual folder: ' + str(p) for p in self.folders),
            'New connections are member-only. Guild rank and game permissions are unchanged.',
            'A private verified backup is saved beside the organizer config before changes.',
            'Local folders do not prove provider sharing or cloud delivery.',
            'Rotation does not remove provider access. Remove former recipients in the provider before rotating.',
            'Pause the bot and affected helper before applying. Restart them after review.',
            'Revocation takes effect at the bot after its config reload; offline helpers may retain old feeds.',
            'Use the existing helper Test cloud round trip and matching signed reply after setup.',
        ])


def prepare(config_path, action, helper, characters=(), folders=()):
    """Validate and capture an offline preview. No writes, probes or config discovery."""
    if action not in ('create', 'rotate', 'revoke'):
        raise WizardError('Choose create, rotate or revoke.')
    if not isinstance(helper, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', helper):
        raise WizardError('Connection ID must use 1-64 letters, digits, underscores or hyphens.')
    path = _path(config_path)
    raw = _read(path)
    cfg = _json(raw)
    guild = cfg.get('guild_key')
    entries = cfg.get('sync_helpers', {})
    if not isinstance(guild, str) or not guild.strip() or not isinstance(entries, dict):
        raise WizardError('Config needs a guild key and a valid helper map.')
    if action == 'create':
        if helper in entries:
            raise WizardError('Connection already exists. Choose a new ID.')
        chars = list(dict.fromkeys(c.strip() for c in characters if isinstance(c, str)))
        if not chars or any(not c or len(c) > 100 or any(ord(x) < 32 for x in c) for c in chars):
            raise WizardError('Provide at least one complete character name without control characters.')
        selected = [_path(p) for p in folders]
        entry = dict(enabled=True, officer=False, characters=chars,
                     folders=list(map(str, selected)), secret=secrets.token_urlsafe(48))
    else:
        if characters or folders:
            raise WizardError('Rotation and revocation retain the existing folder and character scope.')
        if helper not in entries or not isinstance(entries[helper], dict):
            raise WizardError('Connection does not exist.')
        entry = dict(entries[helper])
        chars = entry.get('characters')
        if (not isinstance(chars, list) or not chars or any(not isinstance(c, str) or not c
                or len(c) > 100 or any(ord(x) < 32 for x in c) for c in chars)):
            raise WizardError('Existing character scope is invalid.')
        if not isinstance(entry.get('secret'), str) or len(entry['secret']) < 32:
            raise WizardError('Existing connection key is invalid.')
        selected = [_path(p) for p in entry.get('folders', [])]
        if action == 'rotate' and not entry.get('enabled', True):
            raise WizardError('Disabled connections cannot be rotated or re-enabled here.')
    if not selected or len(set(selected)) != len(selected):
        raise WizardError('Choose distinct individual provider folders.')
    for folder in selected:
        if action != 'revoke' and not folder.is_dir():
            raise WizardError('Provider folders must already exist locally.')
        if _overlap(folder, path.parent):
            raise WizardError('Keep organizer config and backups outside all helper folder trees.')
        if any(other != folder and _overlap(folder, other) for other in selected):
            raise WizardError('Provider folder trees must not overlap.')
        for key, other in entries.items():
            if key == helper:
                continue
            if not isinstance(other, dict):
                raise WizardError('Existing helper map is invalid.')
            for other_folder in other.get('folders', []):
                if _overlap(folder, _path(other_folder)):
                    raise WizardError('Each helper needs its own separate folder tree.')
        if action == 'create' and any(folder.iterdir()):
            raise WizardError('New connection folders must be empty.')
    originals = {path: raw}
    replacements = {}
    if action != 'revoke':
        for folder in selected:
            target = folder / 'connection.json'
            old = _read(target)
            originals[target] = old
            if action == 'rotate':
                expected = dict(helper=helper, guild=guild, secret=entry['secret'], characters=chars)
                if _json(old) != expected:
                    raise WizardError('Existing connection file differs from the selected config; review it first.')
        if action == 'rotate':
            entry['secret'] = secrets.token_urlsafe(48)
        connection = dict(helper=helper, guild=guild, secret=entry['secret'], characters=chars)
        replacements.update({folder / 'connection.json': _encode(connection) for folder in selected})
    else:
        entry['enabled'] = False
    cfg.setdefault('sync_helpers', {})[helper] = entry
    # Config is committed last; this is not a cross-file transaction.
    replacements[path] = _encode(cfg)
    return Plan(action, helper, chars, selected, bool(entry.get('officer', False)), path, originals, replacements)


def _replace(path, raw):
    temporary = path.with_name(path.name + '.wizard-' + uuid.uuid4().hex + '.tmp')
    try:
        with temporary.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def apply(plan, confirmation):
    """Apply exactly a captured preview after explicit confirmation; backup first.

    Caller must pause other writers. A lock serializes this wizard only. A crash
    can leave partial files; the private backup is retained for offline recovery.
    """
    if confirmation != 'APPLY':
        return None
    lock = plan.config_path.with_name(plan.config_path.name + '.wizard-lock')
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise WizardError('Wizard lock exists. Resolve the prior session before retrying.') from None
    os.close(descriptor)
    try:
        for path, old in plan.originals.items():
            if _path(path) != path or _read(path) != old:
                raise WizardError('Files changed after preview. Start a fresh preview.')
        # Recheck folder isolation and emptiness, including config changes above.
        prepare(plan.config_path, plan.action, plan.helper,
                plan.characters if plan.action == 'create' else (),
                plan.folders if plan.action == 'create' else ())
        backup = plan.config_path.parent / ('connection-backup-' + uuid.uuid4().hex)
        backup.mkdir(mode=0o700)
        manifest = []
        for number, (path, old) in enumerate(plan.originals.items()):
            record = dict(path=str(path), existed=old is not None)
            if old is not None:
                name = str(number) + '.json'
                with (backup / name).open('xb') as stream:
                    stream.write(old)
                    stream.flush()
                    os.fsync(stream.fileno())
                if (backup / name).read_bytes() != old:
                    raise WizardError('Private backup verification failed; nothing was applied.')
                record.update(file=name, sha256=hashlib.sha256(old).hexdigest())
            manifest.append(record)
        manifest_raw = _encode({'files': manifest})
        with (backup / 'manifest.json').open('xb') as stream:
            stream.write(manifest_raw)
            stream.flush()
            os.fsync(stream.fileno())
        if (backup / 'manifest.json').read_bytes() != manifest_raw:
            raise WizardError('Private backup manifest verification failed; nothing was applied.')
        changed = []
        try:
            for path, raw in plan.replacements.items():
                _replace(path, raw)
                changed.append(path)
                if _read(path) != raw:
                    raise OSError('verification failed')
        except (OSError, WizardError):
            restored = True
            for path in reversed(changed):
                try:
                    old = plan.originals[path]
                    if old is None:
                        path.unlink()
                    else:
                        _replace(path, old)
                    restored = restored and _read(path) == old
                except (OSError, WizardError):
                    restored = False
            if not restored:
                raise WizardError('Apply failed and rollback is incomplete. Keep services paused; inspect the private backup beside the config.') from None
            raise WizardError('Apply failed; changed files were rolled back. Private backup retained.') from None
        return backup
    finally:
        lock.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description='Local organizer connection preview and confirmation. No network or bot startup.')
    parser.add_argument('--config', required=True, type=Path, help='Explicit private organizer config, outside helper folders')
    parser.add_argument('action', choices=['create', 'rotate', 'revoke'])
    parser.add_argument('--helper', required=True)
    parser.add_argument('--character', action='append', default=[])
    parser.add_argument('--folder', action='append', default=[], type=Path)
    args = parser.parse_args(argv)
    try:
        plan = prepare(args.config, args.action, args.helper, args.character, args.folder)
        print(plan.preview())
        answer = input('With affected services paused, type APPLY to confirm; anything else cancels: ')
        backup = apply(plan, answer)
        if backup is None:
            print('Cancelled. No files changed.')
        else:
            print('Applied locally. Private backup verified beside organizer config. Restart services after review.')
            print('Provider sharing, signed probe round trip and live game verification remain external steps.')
        return 0
    except WizardError as error:
        print(str(error), file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError, EOFError):
        print('Unable to complete local setup. Check selected files and permissions; no cloud success is implied.', file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
