"""Explicit pilot preference, pinned manifests and actual display-free GUI callbacks."""
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import zipfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sync-helper'))
import app_update as u

failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name)
    failed+=not ok


def package(v):
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(u.EXE,b'MZ'+b'x'*(1024*1024))
        z.writestr('README.md','fixture')
        z.writestr('helper-version.json',json.dumps({'version':v,'protocol':1}))
    return buf.getvalue()


def release(v,pilot=False):
    data=package(v);tag='v'+v
    name='EPU-Sync-Helper-'+v+'.zip'
    base='https://github.com/'+u.REPO+'/releases/download/'+tag+'/'
    item=dict(id=5,name=name,size=len(data),digest='sha256:'+hashlib.sha256(data).hexdigest(),browser_download_url=base+name)
    meta=dict(id=77,tag_name=tag,draft=False,prerelease=pilot,assets=[item])
    rows=[dict(id=i+1,name=prefix+'-'+v+'.zip',bytes=10,sha256='a'*64) for i,prefix in enumerate(['EPUGuild','epu-discord','EPU-Updater'])]
    rows += [dict(id=4,name='release.json',bytes=10,sha256='b'*64),dict(id=5,name=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())]
    raw=json.dumps(dict(schema=1,tag=tag,source_commit='a'*40,release_id=77,assets=rows)).encode()
    if pilot:
        meta['assets'].append(dict(id=6,name='pilot-manifest.json',size=len(raw),digest='sha256:'+hashlib.sha256(raw).hexdigest(),browser_download_url=base+'pilot-manifest.json'))
    return meta,data,raw

stable,stable_data,_=release('0.44.0')
pilot,pilot_data,manifest=release('0.45.0',True)
for settings in ({},{'channel':'pilot'},{'pilot_opt_in':True},{'channel':'pilot','pilot_opt_in':'true'},{'channel':'other','pilot_opt_in':True}):
    check('missing or invalid opt-in stays stable '+str(settings),u.update_channel(settings)=='stable')
check('only explicit persisted true opts into pilot',u.update_channel({'channel':'pilot','pilot_opt_in':True})=='pilot')
check('default release selector still rejects prerelease',u.release_asset(pilot,'0.43.0') is None)
check('opted-in selection chooses newest numeric eligible release',u.select_pilot([pilot,stable],'0.43.0')['version']=='0.45.0')
check('opted-in user can receive newer stable release',u.select_pilot([pilot,release('0.46.0')[0]],'0.43.0')['version']=='0.46.0')
incomplete=release('0.47.0',True)[0];incomplete['assets']=incomplete['assets'][:1]
check('incomplete pilot publication is not installable',u.select_pilot([incomplete,pilot],'0.43.0')['version']=='0.45.0')
check('draft is never installable',u.select_pilot([dict(pilot,draft=True)],'0.43.0') is None)
check('leaving pilot does not downgrade installed version',u.release_asset(stable,'0.45.0') is None)
check('same pilot promoted stable does not reinstall same version',u.release_asset(dict(pilot,prerelease=False),'0.45.0') is None)
with tempfile.TemporaryDirectory(prefix='epu-channel-') as temporary:
    home=Path(temporary)
    calls=[];health=[]
    def get(url,limit):
        calls.append(url)
        if url==u.API:return json.dumps(stable).encode()
        if url==u.PILOT_API:return json.dumps([pilot,stable]).encode()
        if url.endswith('pilot-manifest.json'):return manifest
        return pilot_data if '0.45.0' in url else stable_data
    candidate=u.check(home,'0.43.0',get=get,health=lambda *args:health.append(args))
    check('default actual check uses stable endpoint only',candidate['version']=='0.44.0' and calls[0]==u.API and u.PILOT_API not in calls)
    u.atomic(home/'update-settings.json',{'automatic':False,'channel':'pilot','pilot_opt_in':True})
    calls.clear();health.clear()
    candidate=u.check(home,'0.43.0',get=get,health=lambda *args:health.append(args))
    check('pilot check verifies manifest before fetching helper',candidate['version']=='0.45.0' and calls[0]==u.PILOT_API and calls[1].endswith('pilot-manifest.json') and calls[2].endswith('.zip') and len(health)==1)
    check('pilot verification does not activate or queue the staged binary',not (home/'app.json').exists())
    def bad_manifest(url,limit):
        return b'tampered' if url.endswith('pilot-manifest.json') else get(url,limit)
    calls.clear();health.clear()
    try:u.check(home,'0.43.0',get=bad_manifest,health=lambda *args:health.append(args));rejected=False
    except u.UpdateFailure as error:rejected=error.stage=='release-verification'
    check('manifest checksum failure prevents helper download and execution',rejected and len(calls)==1 and not health)
    # Even a correctly checksummed manifest must bind the exact helper asset.
    mismatched=json.loads(manifest);mismatched['assets'][-1]['id']=999
    bad_raw=json.dumps(mismatched).encode();altered=copy.deepcopy(pilot)
    altered['assets'][-1].update(size=len(bad_raw),digest='sha256:'+hashlib.sha256(bad_raw).hexdigest())
    selected=u.release_asset(altered,'0.43.0',True)
    try:u.verify_pilot_manifest(selected,bad_raw);rejected=False
    except ValueError:rejected=True
    check('manifest must bind the selected helper asset ID',rejected)
    health.clear()
    def blocked(*args):raise PermissionError('fixture denied')
    try:u.check(home,'0.43.0',get=get,health=blocked);rejected=False
    except u.UpdateFailure as error:rejected=error.stage=='health-check'
    check('pilot cannot bypass blocked startup check or activate itself',rejected and not (home/'app.json').exists())
    u.atomic(home/'app.json',{'failed_version':'0.45.0'})
    calls.clear()
    check('failed pilot version retains existing retry suppression',u.check(home,'0.43.0',get=get,health=blocked) is None and calls==[u.PILOT_API])

print('Helper pilot selection:',failed,'failed')
sys.exit(bool(failed))
