"""E11 publication/promotion source paths with an in-memory fake GitHub only."""
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
import pilot_release as release
import curseforge_upload as cf

failed = 0

def check(name, ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name)
    failed += not ok


def rejects(fn):
    try:
        fn()
    except (ValueError, OSError):
        return True
    return False


TAG, SHA = 'v0.47.0', 'a'*40
class FakeGitHub:
    def __init__(self):
        self.source = SHA
        self.meta = dict(id=77, tag_name=TAG, draft=False, prerelease=True, assets=[])
        self.blobs = {}
        self.uploads = []
        self.promotions = []
        self.stable = dict(id=66,tag_name='v0.43.3',draft=False,prerelease=False)
    def commit(self, tag):
        return self.source
    def release(self, tag):
        return copy.deepcopy(self.meta)
    def latest(self):
        return copy.deepcopy(self.meta if self.meta['prerelease'] is False else self.stable)
    def changelog(self, source):
        assert source == self.source
        return b'## 0.47.0\nExact pilot source notes\n'
    def upload(self, tag, paths):
        self.uploads.append([p.name for p in paths])
        for path in paths:
            raw = path.read_bytes()
            self.blobs[path.name] = raw
            self.meta['assets'].append(dict(id=len(self.blobs), name=path.name, size=len(raw),
                state='uploaded', digest='sha256:'+hashlib.sha256(raw).hexdigest(),
                browser_download_url=f'https://github.com/{release.REPO}/releases/download/{tag}/{path.name}'))
    def download(self, tag, name, directory):
        (Path(directory)/name).write_bytes(self.blobs[name])
    def promote(self, release_id):
        self.promotions.append(release_id)
        self.meta['prerelease'] = False

with tempfile.TemporaryDirectory(prefix='epu-promotion-') as temporary:
    root=Path(temporary)
    assets=root/'dist'
    assets.mkdir()
    for name in release.expected_names('0.47.0'):
        (assets/name).write_bytes(('inert fixture '+name).encode())
    api=FakeGitHub()
    manifest=release.attach(api,TAG,SHA,assets)
    check('attach preserves prerelease and creates immutable payload identity record', api.meta['prerelease'] is True and manifest['assets'] == [r for r in release.records(api.meta,TAG,True) if r['name'] != release.MANIFEST])
    check('pilot manifest binds source release and exact official asset IDs', manifest['source_commit']==SHA and manifest['release_id']==77 and all(r['id']>0 for r in manifest['assets']))
    check('attach performs payload upload once then manifest, never promotion', len(api.uploads)==2 and api.uploads[1]==[release.MANIFEST] and not api.promotions)
    check('rerun refuses rebuilding or overwriting an existing pilot', rejects(lambda:release.attach(api,TAG,SHA,assets)) and len(api.uploads)==2)
    for flags in ({'prerelease':False},{'draft':True}):
        other=FakeGitHub();other.meta.update(flags)
        check('nonpilot publication blocked '+str(flags),rejects(lambda:release.attach(other,TAG,SHA,assets)) and not other.uploads)
    check('source version mismatch is rejected', rejects(lambda:release.source_version('## Version: 0.43.0\n',TAG,SHA)))
    check('suffix pilot tags are not silently relabeled', rejects(lambda:release.source_version('## Version: 0.47.0\n','v0.47.0-rc.1',SHA)))
    check('matching numeric tag and source version accepted', release.source_version('## Version: 0.47.0\n',TAG,SHA) is None)
    manifest_record=next(r for r in release.records(api.meta,TAG,True) if r['name']==release.MANIFEST)
    evidence=dict(schema=1,simulation=False,tag=TAG,source_commit=SHA,release_id=77,
        assets=manifest['assets'],gate_profile=manifest['gate_profile'],
        review_checks={key:'REVIEWED' for key in manifest['gate_profile']['required_reviews']},excluded_scopes=manifest['gate_profile']['excluded_scopes'],manifest_sha256=manifest_record['sha256'],reviewed_by='fixture only',
        evidence_reference='synthetic fixture, not actual live evidence',recorded_at='2026-01-01T00:00:00+00:00',
        live_checks={key:'PASS' for key in manifest['gate_profile']['required_checks']})
    for index, change in enumerate([{'simulation':True},{'live_checks':{}},{'source_commit':'b'*40},
                                    {'manifest_sha256':'0'*64},{'reviewed_by':''},{'recorded_at':'2999-01-01T00:00:00+00:00'}]):
        altered=dict(evidence,**change)
        check('invalid or missing E06 evidence blocks mutation '+str(index), rejects(lambda:release.promote(api,TAG,altered,root/f'bad-{index}')) and not api.promotions)
    foundation_only = dict(evidence, live_checks={key:'PASS' for key in ('A01','A02','A03','B01','B03','C01','E01','rollback')})
    check('foundation-only live evidence cannot promote full roadmap candidate', rejects(lambda:release.promote(api,TAG,foundation_only,root/'foundation-only')) and not api.promotions)
    for key in ('reputation.native', 'C09', 'B10', 'E02', 'adapters.exact-versions', 'protocol.mixed-clients', 'ui.large-font', 'calendar.native', 'mail.unsent-drafts', 'helper.provider-roundtrip', 'helper.packaged-startup'):
        incomplete=copy.deepcopy(evidence);incomplete['live_checks'][key]='NOT RUN'
        check('required final candidate gate blocks promotion '+key, rejects(lambda:release.promote(api,TAG,incomplete,root/('missing-'+key))) and not api.promotions)
    for label, change in [('missing-review', {'review_checks':{}}), ('review-as-live', {'review_checks':{'E12':'PASS'}}), ('hidden-exclusion', {'excluded_scopes':{}})]:
        incomplete=dict(evidence,**change)
        check('review and blocked scope cannot be guessed '+label, rejects(lambda:release.promote(api,TAG,incomplete,root/label)) and not api.promotions)
    claimed_live=copy.deepcopy(evidence);claimed_live['live_checks']['C09.automatic-readiness']='PASS'
    check('unsupported adapter cannot be presented as a live pass', rejects(lambda:release.promote(api,TAG,claimed_live,root/'unsupported-pass')) and not api.promotions)
    no_binding=copy.deepcopy(evidence);no_binding.pop('gate_profile')
    check('legacy evidence without profile binding fails closed', rejects(lambda:release.promote(api,TAG,no_binding,root/'no-binding')) and not api.promotions)
    for label, altered in [('unknown',dict(manifest['gate_profile'],id='unknown-v9')), ('reduced',dict(manifest['gate_profile'],required_checks=['A01'])), ('changed-hash',dict(manifest['gate_profile'],sha256='0'*64))]:
        changed=copy.deepcopy(api);packet=copy.deepcopy(manifest);packet['gate_profile']=altered
        raw=json.dumps(packet).encode();changed.blobs[release.MANIFEST]=raw
        for asset in changed.meta['assets']:
            if asset['name']==release.MANIFEST:asset.update(size=len(raw),digest='sha256:'+hashlib.sha256(raw).hexdigest())
        claimed=copy.deepcopy(evidence);claimed['gate_profile']=altered;claimed['manifest_sha256']=hashlib.sha256(raw).hexdigest()
        check('matching forged manifest/evidence cannot downgrade profile '+label, rejects(lambda:release.promote(changed,TAG,claimed,root/label)) and not changed.promotions)
    partial=FakeGitHub();original_upload=partial.upload
    def interrupted_upload(tag, paths):
        original_upload(tag,paths[:1])
        raise OSError('synthetic interrupted attachment')
    partial.upload=interrupted_upload
    check('interrupted attachment leaves no installable manifest', rejects(lambda:release.attach(partial,TAG,SHA,assets)) and release.MANIFEST not in partial.blobs)
    partial.upload=original_upload;before_partial=copy.deepcopy(partial.meta)
    check('retry cannot overwrite or rebuild partially attached assets', rejects(lambda:release.attach(partial,TAG,SHA,assets)) and partial.meta==before_partial and len(partial.uploads)==1)
    tampered=copy.deepcopy(api)
    name=manifest['assets'][0]['name']
    tampered.blobs[name]=b'changed bytes'
    check('downloaded bytes must match approved pilot before metadata mutation', rejects(lambda:release.promote(tampered,TAG,evidence,root/'tampered')) and not tampered.promotions)
    moved=copy.deepcopy(api);moved.source='b'*40
    check('moved source tag blocks promotion',rejects(lambda:release.promote(moved,TAG,evidence,root/'moved')) and not moved.promotions)
    replaced=copy.deepcopy(api);replaced.meta['assets'][0]['id']=999
    check('replacement asset ID blocks promotion even with identical bytes',rejects(lambda:release.promote(replaced,TAG,evidence,root/'replaced')) and not replaced.promotions)
    old=copy.deepcopy(api);old.stable['tag_name']='v0.47.0'
    check('promotion cannot move latest backward',rejects(lambda:release.promote(old,TAG,evidence,root/'older')) and not old.promotions)
    before=copy.deepcopy(api.meta['assets']);blob_before=copy.deepcopy(api.blobs)
    receipt=release.promote(api,TAG,evidence,root/'verified')
    check('promotion only flips same release metadata after exact evidence',api.promotions==[77] and api.meta['prerelease'] is False and receipt['prerelease'] is False)
    check('promotion retains IDs and bytes and never uploads or builds',api.meta['assets']==before and api.blobs==blob_before and len(api.uploads)==2)
    check('CurseForge notes are retained from exact pilot source', (root/'verified'/'CHANGELOG.md').read_bytes()==api.changelog(SHA))
    addon=root/'verified'/'payload'/'EPUGuild-0.47.0.zip'
    check('CurseForge accepts only retained stable addon bytes',cf.require_promotion(str(addon),'0.47.0',receipt) is None)
    check('CurseForge refuses pilot receipt',rejects(lambda:cf.require_promotion(str(addon),'0.47.0',dict(receipt,prerelease=True))))
    addon.write_bytes(b'rebuilt')
    check('CurseForge refuses a rebuilt addon under the same version',rejects(lambda:cf.require_promotion(str(addon),'0.47.0',receipt)))
    # API adapter commands are inspected with an inert subprocess double.
    calls=[]
    with patch.object(release.subprocess,'run',side_effect=lambda args,**kw:(calls.append(args) or SimpleNamespace(returncode=0,stdout=b'{}'))):
        release.GitHub().promote(77)
        release.GitHub().upload(TAG,[Path('fixture.zip')])
    check('API mutation contains only prerelease/latest fields and upload never clobbers', '-F' in calls[0] and 'prerelease=false' in calls[0] and 'make_latest=true' in calls[0] and '--clobber' not in calls[1])
    env=dict(os.environ,GITHUB_ACTIONS='false',GITHUB_REPOSITORY=release.REPO)
    env.pop('GH_TOKEN',None);env.pop('GITHUB_TOKEN',None)
    proc=subprocess.run([sys.executable,str(Path(release.__file__)),'promote','--tag',TAG,'--directory',str(root/'cli'),'--execute'],env=env,capture_output=True,text=True)
    check('real CLI refuses publication outside authorized workflow context',proc.returncode==1 and not (root/'cli').exists())

root=Path(__file__).resolve().parents[1]
build=(root/'.github/workflows/release.yml').read_text()
promote=(root/'.github/workflows/promote-pilot.yml').read_text()
check('published event build is explicitly prerelease-gated', 'types: [published]' in build and 'github.event.release.prerelease == true && github.event.release.draft == false' in build and 'needs: [preflight,updater,helper]' in build)
check('pilot build has no CurseForge credentials or upload command', 'CF_API_KEY' not in build and 'curseforge_upload.py' not in build)
check('stable requires main dispatch confirmation and protected environment', 'workflow_dispatch:' in promote and "github.ref == 'refs/heads/main' && inputs.confirmation == 'PROMOTE'" in promote and 'environment: stable-release' in promote)
check('promotion workflow cannot rebuild or replace assets', all(token not in promote for token in ['zip -r','build_sync_helper','pyinstaller','release upload','--clobber']))
check('CurseForge step checks same retained asset and stable state', 'promotion/payload/EPUGuild-${VERSION}.zip' in promote and 'verify-stable' in promote and 'EPU_STABLE_PROMOTION_RECEIPT' in promote)
check('different pilot tags serialize stable promotion without cancelling a running job', '    concurrency:\n      group: stable-promotion\n      cancel-in-progress: false' in promote)
print('Pilot release workflow:',failed,'failed')
sys.exit(bool(failed))
