"""Guarded pilot attachment and same-release promotion. Network only in explicit CLI.

Tests inject a fixture API. No build, extraction or executable launch occurs here.
"""
import argparse
import base64
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

from check_pilot_promotion import expected_names, inventory
from pilot_gate_profiles import REQUIRED_CHECKS, profile_binding, validate_binding

REPO = 'Donaga/epu-guild-tools'
MANIFEST = 'pilot-manifest.json'
LIVE_CHECKS = REQUIRED_CHECKS  # Compatibility for fixture authors; enforcement uses the bound profile.


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version(tag):
    require(isinstance(tag, str) and re.fullmatch(r'v\d+\.\d+\.\d+', tag), 'Invalid numeric release tag')
    return tag[1:]


def source_version(toc, tag, source):
    require(bool(re.fullmatch(r'[0-9a-f]{40}', source)), 'Invalid source commit')
    found = re.findall(r'^## Version:\s*(\S+)\s*$', toc, re.M)
    require(found == [version(tag)], 'Tag must match the source TOC version')


def published_pilot(release, tag):
    require(isinstance(release, dict), 'Invalid release metadata')
    require(release.get('tag_name') == tag and release.get('draft') is False
            and release.get('prerelease') is True and type(release.get('id')) is int,
            'Operation requires the same published prerelease')


def records(release, tag, manifest=False):
    names = expected_names(version(tag)) + ([MANIFEST] if manifest else [])
    assets = release.get('assets')
    require(isinstance(assets, list) and len(assets) == len(names) and all(isinstance(a,dict) for a in assets), 'Unexpected asset inventory')
    result = []
    for asset in assets:
        name = asset.get('name')
        digest = asset.get('digest')
        require(name in names and type(asset.get('id')) is int and asset['id'] > 0
                and type(asset.get('size')) is int and 0 < asset['size'] <= 512*1024*1024
                and isinstance(digest, str) and re.fullmatch(r'sha256:[0-9a-f]{64}', digest)
                and asset.get('state') == 'uploaded'
                and asset.get('browser_download_url') == f'https://github.com/{REPO}/releases/download/{tag}/{name}',
                'Invalid official asset identity')
        result.append(dict(name=name, id=asset['id'], bytes=asset['size'], sha256=digest[7:]))
    require(len({r['name'] for r in result}) == len(names)
            and len({r['id'] for r in result}) == len(names), 'Duplicate asset identity')
    return sorted(result, key=lambda r:r['name'])


def without_ids(rows):
    return [{k:v for k,v in r.items() if k != 'id'} for r in rows]


# Explicit owner approval applies only to the already published immutable 0.47.2
# payload. It never changes a gate profile or supplies invented live PASS results.
OWNER_RELEASE = dict(tag='v0.47.2', release_id=477767592,
    source_commit='3ca94a4a119710029687b0bbc4d222e4c880b4fc',
    manifest_sha256='8f5aa28610c1c55147c25739bf4cf023faaf3e2e159a6fbcd5095ab5f62faa99')
OWNER_CONFIRMATION = 'APPROVE_0.47.2_ONLY'


def validate_owner_exception(evidence, owner_login):
    approval = evidence.get('owner_exception')
    require(isinstance(approval, dict) and owner_login == 'Donaga'
            and all(evidence.get(k) == v for k, v in OWNER_RELEASE.items()),
            'Owner exception is limited to the exact approved 0.47.2 release')
    require(approval.get('approved_by') == 'Donaga'
            and approval.get('instruction') == 'Do full release to guild'
            and approval.get('scope') == 'this-release-only'
            and approval.get('unverified_checks_disclosed') is True
            and approval.get('future_gate_requirements_unchanged') is True,
            'Explicit release-specific owner approval is required')
    checks = evidence['live_checks']
    require(all(v in ('PASS', 'NOT RUN') for v in checks.values())
            and checks.get('helper.packaged-startup') == 'PASS'
            and any(v == 'NOT RUN' for v in checks.values()),
            'Retain unverified checks and the observed helper startup result')
    require(evidence.get('review_checks') == {'E12': 'NOT REVIEWED'},
            'Owner release approval is not an invented documentary review')


def approved_workflow_owner(api):
    run_id = os.environ.get('GITHUB_RUN_ID', '')
    require(run_id.isdigit()
            and os.environ.get('OWNER_RELEASE_EXCEPTION') == OWNER_CONFIRMATION,
            'Exception requires its explicit dispatch confirmation')
    run = json.loads(api.run('api', f'repos/{REPO}/actions/runs/{run_id}'))
    require(run.get('event') == 'workflow_dispatch' and run.get('head_branch') == 'main'
            and run.get('path') == '.github/workflows/promote-pilot.yml'
            and run.get('actor', {}).get('id') == 26768670
            and run.get('actor', {}).get('login') == 'Donaga'
            and run.get('triggering_actor', {}).get('id') == 26768670,
            'Only the repository owner may dispatch this one-time exception')
    return 'Donaga'


def validate_evidence(evidence, manifest, manifest_record, owner_login=None):
    require(isinstance(evidence, dict), 'Invalid E06 evidence')
    required_checks = validate_binding(manifest['tag'], manifest.get('gate_profile'))
    require(evidence.get('gate_profile') == manifest['gate_profile'], 'Evidence gate profile differs')
    # This is a reviewed human record, never an inferred/simulated live pass.
    require(evidence.get('schema') == 1 and evidence.get('simulation') is False
            and evidence.get('tag') == manifest['tag']
            and evidence.get('source_commit') == manifest['source_commit']
            and evidence.get('release_id') == manifest['release_id']
            and evidence.get('assets') == manifest['assets']
            and evidence.get('manifest_sha256') == manifest_record['sha256'], 'E06 evidence does not bind these exact pilot assets')
    for key in ('reviewed_by', 'evidence_reference'):
        require(isinstance(evidence.get(key), str) and 0 < len(evidence[key].strip()) <= 500, 'Missing human review evidence')
    recorded = dt.datetime.fromisoformat(evidence.get('recorded_at', ''))
    require(recorded.tzinfo is not None and recorded <= dt.datetime.now(dt.timezone.utc), 'Invalid evidence time')
    checks = evidence.get('live_checks')
    require(isinstance(checks, dict) and set(checks) == set(required_checks), 'Exact live-check inventory required')
    require(evidence.get('excluded_scopes') == manifest['gate_profile']['excluded_scopes'], 'Excluded or blocked scope must remain explicit')
    if 'owner_exception' in evidence:
        validate_owner_exception(evidence, owner_login)
        return
    require(all(checks.get(k) == 'PASS' for k in required_checks), 'Required scoped live checks must all PASS')
    reviews = evidence.get('review_checks')
    required_reviews = manifest['gate_profile']['required_reviews']
    require(isinstance(reviews, dict) and set(reviews) == set(required_reviews)
            and all(reviews.get(k) == 'REVIEWED' for k in required_reviews), 'Documentary reviews must be recorded separately')
    require(evidence.get('excluded_scopes') == manifest['gate_profile']['excluded_scopes'], 'Excluded or blocked scope must remain explicit')


def attach(api, tag, source, directory):
    version(tag)
    gate_profile = profile_binding(tag, verify_inventory=True)
    require(re.fullmatch(r'[0-9a-f]{40}', source), 'Invalid source commit')
    require(api.commit(tag) == source, 'Tag source moved')
    before = api.release(tag)
    published_pilot(before, tag)
    require(before.get('assets') == [], 'Never overwrite or rebuild an existing pilot release')
    local = inventory(directory, version(tag))
    api.upload(tag, [Path(directory)/r['name'] for r in local])
    release = api.release(tag)
    published_pilot(release, tag)
    require(release['id'] == before['id'] and api.commit(tag) == source, 'Release identity changed')
    remote = records(release, tag)
    require(without_ids(remote) == local, 'Uploaded bytes differ from built bytes')
    manifest = dict(schema=1, tag=tag, source_commit=source, release_id=release['id'], assets=remote, gate_profile=gate_profile)
    path = Path(directory).parent / MANIFEST
    with path.open('xb') as stream:
        stream.write((json.dumps(manifest, sort_keys=True, indent=2)+'\n').encode())
    api.upload(tag, [path])
    final = api.release(tag)
    published_pilot(final, tag)
    final_records = records(final, tag, manifest=True)
    require([r for r in final_records if r['name'] != MANIFEST] == remote, 'Payload assets changed')
    metadata = next(r for r in final_records if r['name'] == MANIFEST)
    require(metadata['sha256'] == hashlib.sha256(path.read_bytes()).hexdigest(), 'Manifest upload differs')
    return manifest


def promotion_changelog(changelog, evidence):
    if 'owner_exception' not in evidence:
        return changelog
    text = changelog.decode('utf-8')
    heading = re.search(r'^## 0\.47\.2[^\S\n]*$', text, re.M)
    require(heading is not None, 'Approved release changelog section missing')
    disclosure = ('\n\nStable publication was explicitly approved by the owner as a one-time '
                  'exception to incomplete full live acceptance. Remaining cases, including '
                  'volunteer cloud roundtrip, are unverified. Packaged helper startup and '
                  'normal managed-launch tests passed with protections unchanged. '
                  'Future acceptance requirements and all retained-byte checks remain enforced.\n')
    return (text[:heading.end()] + disclosure + text[heading.end():]).encode('utf-8')


def promote(api, tag, evidence, destination, owner_login=None):
    version(tag)
    before = api.release(tag)
    published_pilot(before, tag)
    latest = api.latest()
    require(latest.get('prerelease') is False and latest.get('draft') is False
            and tuple(map(int, version(tag).split('.'))) > tuple(map(int, version(latest.get('tag_name')).split('.'))),
            'Promotion must advance the current stable version')
    identities = records(before, tag, manifest=True)
    manifest_record = next(r for r in identities if r['name'] == MANIFEST)
    require(manifest_record['bytes'] <= 1024*1024, 'Manifest too large')
    destination = Path(destination)
    destination.mkdir()  # Refuse an existing download directory.
    metadata_dir = destination / 'metadata'
    metadata_dir.mkdir()
    api.download(tag, MANIFEST, metadata_dir)
    raw = (metadata_dir/MANIFEST).read_bytes()
    require(len(raw) == manifest_record['bytes'] and hashlib.sha256(raw).hexdigest() == manifest_record['sha256'], 'Manifest bytes differ')
    manifest = json.loads(raw)
    payload = [r for r in identities if r['name'] != MANIFEST]
    require(manifest.get('schema') == 1 and manifest.get('tag') == tag
            and manifest.get('release_id') == before['id'] and manifest.get('assets') == payload
            and re.fullmatch(r'[0-9a-f]{40}', manifest.get('source_commit',''))
            and api.commit(tag) == manifest['source_commit'], 'Manifest source/asset identity differs')
    validate_evidence(evidence, manifest, manifest_record, owner_login)
    payload_dir = destination / 'payload'
    payload_dir.mkdir()
    for record in payload:
        api.download(tag, record['name'], payload_dir)
    require(inventory(payload_dir, version(tag)) == without_ids(payload), 'Retained payload bytes differ')
    current = api.release(tag)
    published_pilot(current, tag)
    require(current['id'] == before['id'] and records(current,tag,True) == identities
            and api.commit(tag) == manifest['source_commit'], 'Pilot changed during verification')
    current_latest = api.latest()
    require(current_latest.get('id') == latest.get('id') and current_latest.get('tag_name') == latest.get('tag_name'),
            'Latest stable release changed during verification')
    changelog = api.changelog(manifest['source_commit'])
    require(isinstance(changelog, bytes) and len(changelog) <= 1024*1024, 'Invalid source changelog')
    (destination/'CHANGELOG.md').write_bytes(promotion_changelog(changelog, evidence))
    # The only promotion mutation changes metadata of this release. No upload/build.
    api.promote(before['id'])
    after = api.release(tag)
    require(after.get('id') == before['id'] and after.get('tag_name') == tag
            and after.get('draft') is False and after.get('prerelease') is False
            and records(after,tag,True) == identities and api.commit(tag) == manifest['source_commit'],
            'Post-promotion identity differs; stop distribution and review')
    return dict(tag=tag, source_commit=manifest['source_commit'], release_id=before['id'], prerelease=False, assets=identities,
                acceptance='owner-exception-0.47.2' if 'owner_exception' in evidence else 'full-live-gates',
                unverified_checks=[k for k, v in evidence['live_checks'].items() if v != 'PASS'],
                evidence_sha256=hashlib.sha256(json.dumps(evidence, sort_keys=True).encode()).hexdigest())


class GitHub:
    def run(self, *args):
        result = subprocess.run(['gh', *args], capture_output=True, timeout=300)
        require(result.returncode == 0, 'GitHub operation failed; no bypass is allowed')
        return result.stdout

    def release(self, tag):
        return json.loads(self.run('api', f'repos/{REPO}/releases/tags/{tag}'))

    def commit(self, tag):
        return json.loads(self.run('api', f'repos/{REPO}/commits/{tag}'))['sha']

    def latest(self):
        return json.loads(self.run('api', f'repos/{REPO}/releases/latest'))

    def changelog(self, source):
        data = json.loads(self.run('api', f'repos/{REPO}/contents/CHANGELOG.md?ref={source}'))
        require(data.get('encoding') == 'base64', 'Source changelog unavailable')
        return base64.b64decode(data['content'])

    def upload(self, tag, paths):
        self.run('release', 'upload', tag, *(str(p) for p in paths), '--repo', REPO)

    def download(self, tag, name, directory):
        self.run('release', 'download', tag, '--pattern', name, '--dir', str(directory), '--repo', REPO)

    def promote(self, release_id):
        self.run('api', '--method', 'PATCH', f'repos/{REPO}/releases/{release_id}',
                 '-F', 'prerelease=false', '-f', 'make_latest=true')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['preflight','attach','promote','verify-stable'])
    parser.add_argument('--tag', required=True)
    parser.add_argument('--source')
    parser.add_argument('--directory', type=Path)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    try:
        v = version(args.tag)
        if args.operation == 'preflight':
            event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
            published_pilot(event['release'], args.tag)
            profile_binding(args.tag, verify_inventory=True)
            source_version(Path('EPUGuild/EPUGuild.toc').read_text(), args.tag, args.source)
            require(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip() == args.source, 'Checkout source differs')
        else:
            require(args.execute and os.environ.get('GITHUB_ACTIONS') == 'true'
                    and os.environ.get('GITHUB_REPOSITORY') == REPO, 'Explicit authorized workflow execution required')
            if args.operation == 'attach':
                source_version(Path('EPUGuild/EPUGuild.toc').read_text(), args.tag, args.source)
                attach(GitHub(), args.tag, args.source, args.directory)
            elif args.operation == 'verify-stable':
                receipt = json.loads(Path('promotion-receipt.json').read_text())
                release = GitHub().release(args.tag)
                require(receipt.get('tag') == args.tag and receipt.get('prerelease') is False
                        and release.get('id') == receipt.get('release_id')
                        and release.get('prerelease') is False and release.get('draft') is False
                        and records(release,args.tag,True) == receipt['assets']
                        and GitHub().commit(args.tag) == receipt['source_commit']
                        and inventory(args.directory,v) == without_ids([r for r in receipt['assets'] if r['name'] != MANIFEST]),
                        'Stable release or retained bytes changed')
            else:
                require(os.environ.get('GITHUB_REF') == 'refs/heads/main'
                        and os.environ.get('PROMOTION_CONFIRMATION') == 'PROMOTE', 'Promotion requires explicit main-branch dispatch')
                evidence = json.loads(Path(f'docs/release-evidence/{args.tag}.json').read_text())
                api = GitHub()
                owner = approved_workflow_owner(api) if 'owner_exception' in evidence else None
                receipt = promote(api, args.tag, evidence, args.directory, owner)
                Path('promotion-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
        print('Release identity checks completed.')
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        print('Release gate failed. Keep distribution stopped and review the evidence; no retry bypass is provided.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
