"""E11 contract safeguards only. No real binaries, downloads or release mutation."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sync-helper'))
import check_pilot_promotion as promotion
import app_update as updater

failed = 0

def check(name, ok):
    global failed
    print(('PASS ' if ok else 'FAIL ') + name)
    failed += not ok


def rejects(fn):
    try:
        fn()
    except ValueError:
        return True
    return False

version = '0.44.0'
with tempfile.TemporaryDirectory(prefix='epu-pilot-contract-') as temporary:
    root = Path(temporary)
    pilot, candidate = root / 'pilot', root / 'candidate'
    pilot.mkdir()
    candidate.mkdir()
    for name in promotion.expected_names(version):
        (pilot / name).write_bytes(('fixture only: '+name).encode())
        shutil.copyfile(pilot / name, candidate / name)
    before = {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()}
    check('same directory cannot masquerade as two promotion snapshots', rejects(lambda:promotion.compare(pilot,pilot,version)))
    result = promotion.compare(pilot, candidate, version)
    check('complete byte-identical inventory passes identity only', result['identity'] == 'BYTE_IDENTICAL' and result['live_acceptance'] == 'NOT_ESTABLISHED' and result['publication'] == 'NOT_PERFORMED')
    check('report contains exact asset hashes without local paths', len(result['assets']) == 5 and all(r['sha256'] == hashlib.sha256((pilot/r['name']).read_bytes()).hexdigest() for r in result['assets']) and str(root) not in json.dumps(result))
    check('comparison makes no filesystem changes', before == {p.relative_to(root):p.read_bytes() for p in root.rglob('*') if p.is_file()})
    target = candidate / ('EPU-Sync-Helper-'+version+'.zip')
    original = target.read_bytes()
    target.write_bytes(bytes([original[0]^1]) + original[1:])
    check('same-name same-size rebuilt bytes cannot pass promotion identity', rejects(lambda:promotion.compare(pilot,candidate,version)))
    target.write_bytes(original)
    target.unlink()
    check('missing asset cannot pass identity', rejects(lambda:promotion.compare(pilot,candidate,version)))
    target.write_bytes(original)
    extra = candidate / 'config.json'
    extra.write_text('PRIVATE_SECRET')
    check('unexpected asset including private config rejects inventory', rejects(lambda:promotion.compare(pilot,candidate,version)))
    extra.unlink()
    manifest = candidate / 'release.json'
    original_manifest = manifest.read_bytes()
    manifest.write_bytes(original_manifest + b' ')
    check('metadata must retain identical bytes too', rejects(lambda:promotion.compare(pilot,candidate,version)))
    manifest.write_bytes(original_manifest)
    check('retagged candidate cannot reuse a different version inventory', rejects(lambda:promotion.compare(pilot,candidate,'0.45.0')))
    check('suffix version is not silently treated as compatible existing updater format', rejects(lambda:promotion.compare(pilot,candidate,'0.44.0-rc.1')))
    command = [sys.executable, str(Path(promotion.__file__)), '--pilot-dir', str(pilot), '--candidate-dir', str(candidate), '--version', version]
    proc = subprocess.run(command, capture_output=True, text=True)
    check('actual CLI reports identity without promotion', proc.returncode == 0 and json.loads(proc.stdout)['publication'] == 'NOT_PERFORMED')
    target.write_bytes(b'changed')
    proc = subprocess.run(command, capture_output=True, text=True)
    check('actual CLI rejects mismatch without leaking paths or contents', proc.returncode == 1 and not proc.stdout and str(root) not in proc.stderr and 'changed' not in proc.stderr)
    asset_name = 'EPU-Sync-Helper-'+version+'.zip'
    url = 'https://github.com/'+updater.REPO+'/releases/download/v'+version+'/'+asset_name
    release = dict(tag_name='v'+version, draft=False, prerelease=False,
                   assets=[dict(name=asset_name,browser_download_url=url,digest='sha256:'+'a'*64,size=100)])
    check('existing stable selection accepts validated stable metadata', updater.release_asset(release,'0.43.0')['version'] == version)
    prerelease = dict(release, prerelease=True)
    check('stable default excludes a higher numeric prerelease', updater.release_asset(prerelease,'0.43.0') is None)
    check('stable default excludes drafts', updater.release_asset(dict(release,draft=True),'0.43.0') is None)
    calls = []
    def get(url, limit):
        calls.append(url)
        if url != updater.API:
            raise AssertionError('no download permitted')
        return json.dumps(prerelease).encode()
    def health(*args):
        raise AssertionError('no binary execution permitted')
    check('normal update path never downloads or runs a prerelease', updater.check(root/'home','0.43.0',get=get,health=health) is None and calls == [updater.API])
    bad = copy.deepcopy(release)
    bad['assets'][0]['digest'] = None
    check('checksum metadata remains mandatory', rejects(lambda:updater.release_asset(bad,'0.43.0')))
    called = []
    asset = updater.release_asset(release,'0.43.0')
    check('tampered package rejected before health execution', rejects(lambda:updater.stage(root/'home',asset,b'tampered',lambda *_:called.append(True))) and not called)
print('Pilot contract:', failed, 'failed')
sys.exit(bool(failed))
