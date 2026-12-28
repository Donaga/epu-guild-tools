"""Reviewed, versioned live-gate profiles. Never infer PASS or an omitted scope."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {'v0.44.0': 'roadmap-0.44-v1', 'v0.45.0': 'roadmap-xp-0.45-v1', 'v0.45.1': 'roadmap-xp-0.45.1-v1', 'v0.46.0': 'roadmap-quest-0.46-v1', 'v0.47.0': 'roadmap-reputation-0.47-v1', 'v0.47.1': 'roadmap-reputation-0.47.1-v1', 'v0.47.2': 'roadmap-reputation-0.47.2-v1', 'v0.47.3': 'roadmap-reputation-0.47.3-v1', 'v0.47.4': 'roadmap-reputation-0.47.4-v1', 'v0.47.5': 'roadmap-reputation-0.47.5-v1', 'v0.47.6': 'roadmap-reputation-0.47.6-v1', 'v0.47.7': 'roadmap-reputation-0.47.7-v1', 'v0.47.8': 'roadmap-reputation-0.47.8-v1'}
ROADMAP_CHECKS = tuple(f'{group}{number:02d}' for group in 'ABCDE' for number in range(1, 13))
REQUIRED_REVIEWS = ('E12',)
EXCLUDED_SCOPES = {
    'C09': 'Questie/Attune runtime completion adapter excluded: no verified supported API and Forever ID mapping; no completion claims.',
    'D10.Routes': 'Third-party Routes adapter excluded pending verified contract; the implemented EPU route review/import scope still requires D10 live evidence.',
}
REQUIRED_CHECKS = tuple(key for key in ROADMAP_CHECKS if key not in ('C09', 'E12')) + (
    'rollback', 'adapters.exact-versions', 'protocol.mixed-clients',
    'ui.large-font', 'calendar.native', 'mail.unsent-drafts',
    'helper.provider-roundtrip', 'helper.packaged-startup')
# Archived releases retain their exact required/excluded scope. The new
# read-only quest evidence surface is tested without claiming automatic readiness.
QUEST_REQUIRED_CHECKS = tuple(key for key in ROADMAP_CHECKS if key != 'E12') + REQUIRED_CHECKS[-8:]
QUEST_EXCLUDED_SCOPES = {
    'C09.automatic-readiness': 'Automatic event/attunement readiness, cross-addon completion agreement and Forever quest/attunement ID mapping remain unsupported; current-character read-only evidence is the required C09 scope.',
    'D10.Routes': EXCLUDED_SCOPES['D10.Routes'],
}


REPUTATION_REQUIRED_CHECKS = QUEST_REQUIRED_CHECKS + ('reputation.native',)


def policy(tag):
    if tag in ('v0.47.0', 'v0.47.1', 'v0.47.2', 'v0.47.3', 'v0.47.4', 'v0.47.5', 'v0.47.6', 'v0.47.7', 'v0.47.8'):
        return REPUTATION_REQUIRED_CHECKS, QUEST_EXCLUDED_SCOPES
    if tag == 'v0.46.0':
        return QUEST_REQUIRED_CHECKS, QUEST_EXCLUDED_SCOPES
    if tag in ('v0.44.0', 'v0.45.0', 'v0.45.1'):
        return REQUIRED_CHECKS, EXCLUDED_SCOPES
    raise ValueError('No reviewed live-gate policy for this candidate version')


SOURCE_SUFFIXES = {'.lua', '.xml', '.toc', '.py', '.ps1', '.yml', '.yaml'}
SOURCE_DIRS = ('EPUGuild', 'epu-discord', 'sync-helper', 'updater', 'tools', '.github/workflows')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def source_inventory(root):
    paths = []
    for directory in SOURCE_DIRS:
        for path in (Path(root)/directory).rglob('*'):
            if '__pycache__' in path.parts or path.suffix.lower() not in SOURCE_SUFFIXES:
                continue
            if path.is_symlink():
                raise ValueError('Linked candidate source is not supported')
            if path.is_file():
                paths.append(path.relative_to(root).as_posix())
    return sorted(paths)


def profile_binding(tag, root=ROOT, verify_inventory=False):
    identifier = PROFILES.get(tag)
    if not identifier:
        raise ValueError('No reviewed live-gate profile for this candidate version')
    required_checks, excluded_scopes = policy(tag)
    path = Path(root)/'docs'/'release-gates'/(identifier+'.json')
    profile = json.loads(path.read_text(encoding='utf-8-sig'))
    if (not isinstance(profile, dict) or type(profile.get('schema')) is not int or profile['schema'] != 1
            or profile.get('id') != identifier or profile.get('tag') != tag
            or profile.get('required_checks') != list(required_checks)
            or profile.get('required_reviews') != list(REQUIRED_REVIEWS)
            or profile.get('excluded_scopes') != excluded_scopes):
        raise ValueError('Unknown or reduced live-gate profile')
    descriptions = profile.get('requirements')
    if (not isinstance(descriptions, dict) or set(descriptions) != set(required_checks) | set(REQUIRED_REVIEWS) | {'C09'}
            or any(not isinstance(v, str) or not v.strip() for v in descriptions.values())):
        raise ValueError('Missing live-gate requirement definition')
    inventory = profile.get('source_inventory')
    if (not isinstance(inventory, list) or not inventory or any(not isinstance(p, str) for p in inventory)
            or inventory != sorted(set(inventory))):
        raise ValueError('Invalid reviewed source inventory')
    if verify_inventory and inventory != source_inventory(root):
        raise ValueError('Candidate modules changed; review a new live-gate profile')
    return dict(id=identifier, sha256=digest(profile), required_checks=list(required_checks),
                source_inventory_sha256=digest(inventory), required_reviews=list(REQUIRED_REVIEWS),
                excluded_scopes=dict(excluded_scopes))


def validate_binding(tag, binding, root=ROOT):
    if binding != profile_binding(tag, root):
        raise ValueError('Manifest live-gate profile is unknown or differs from reviewed scope')
    return binding['required_checks']
