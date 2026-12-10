"""Verified release updates and a stable per-user Windows helper launcher.

Only this repository's published helper asset is accepted. Configuration and bridge
state live outside versioned app folders and are never replaced by an update.
"""
from __future__ import annotations
import hashlib,json,os,re,secrets,shutil,subprocess,sys,time,urllib.request,urllib.parse,urllib.error,zipfile,io,errno
from pathlib import Path

REPO='Donaga/epu-guild-tools'
API='https://api.github.com/repos/'+REPO+'/releases/latest'
PILOT_API='https://api.github.com/repos/'+REPO+'/releases?per_page=100'
EXE='EPU-Sync-Helper.exe'
INTERVAL=1800
RESTART=75
ALREADY_RUNNING=76
PROTOCOL=1
MAX_DOWNLOAD=64*1024*1024
ALLOWED_HOSTS={'api.github.com','github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'}

def read(path):
    try:
        value=json.loads(Path(path).read_text(encoding='utf-8-sig'))
        return value if isinstance(value,dict) else {}
    except (OSError,ValueError):return {}

def atomic(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.'+secrets.token_hex(8)+'.tmp')
    try:
        tmp.write_text(json.dumps(value,sort_keys=True),encoding='utf-8');os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)

def version(value):
    if not isinstance(value,str) or not re.fullmatch(r'v?\d+\.\d+\.\d+',value):raise ValueError('Invalid release version')
    return tuple(int(n) for n in value.lstrip('v').split('.'))

VERSION=read(Path(__file__).with_name('helper-version.json')).get('version','0.0.0')

def log(home,message):
    path=Path(home)/'updates.log';path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and path.stat().st_size>256*1024:path.write_text(path.read_text(encoding='utf-8')[-64000:],encoding='utf-8')
    with path.open('a',encoding='utf-8') as f:f.write(time.strftime('%Y-%m-%d %H:%M:%S')+' '+message+'\n')

# Reports deliberately use fixed wording and numeric codes, never exception text,
# filenames, download URLs or private configuration. Exception strings can contain
# user paths, signed URL query strings and connection credentials.
UPDATE_STAGES={
    'release-lookup':'Release lookup', 'release-verification':'Release verification',
    'download':'Download', 'checksum':'Checksum verification',
    'package':'Package verification / staging', 'health-check':'Windows startup check',
    'restart':'Restart preparation', 'launch':'Launching the installed helper',
    'update-log':'Writing the local update log',
    'unknown':'Update check',
}

class UpdateFailure(ValueError):
    def __init__(self,stage,cause):
        self.stage=stage if stage in UPDATE_STAGES else 'unknown'
        self.cause=cause
        # Keep ValueError compatibility for callers rejecting unsafe packages.
        super().__init__('Helper update failed at '+UPDATE_STAGES[self.stage])

def failure_details(error,stage='unknown'):
    if isinstance(error,UpdateFailure):stage,error=error.stage,error.cause
    stage=stage if stage in UPDATE_STAGES else 'unknown'
    code_error=error.reason if isinstance(error,urllib.error.URLError) and isinstance(error.reason,OSError) else error
    winerror=getattr(code_error,'winerror',None)
    number=getattr(code_error,'errno',None)
    code=('WinError '+str(winerror)) if type(winerror) is int else ('errno '+str(number) if type(number) is int else '')
    if isinstance(error,urllib.error.HTTPError):
        code='HTTP '+str(error.code) if type(error.code) is int else 'HTTP error'
        message='GitHub did not accept the update request.'
        action='Retry later. For HTTP 403 or 429, wait before checking again; no download was installed.'
    elif isinstance(error,PermissionError) or winerror==5 or number in (errno.EACCES,errno.EPERM):
        message='Access denied by Windows or local file permissions.'
        action=('Check security-software notifications for EPU-Sync-Helper.exe and review file permissions. '
                'Do not disable protection; ask the organiser to review the detection.' if stage in ('health-check','launch')
                else 'Check permissions for the local helper app folder and review security-software notifications. Do not disable protection.')
    elif number==errno.ENOSPC or winerror==112:
        message='Not enough space to stage the helper update.'
        action='Free space on the local app drive, then check for updates again.'
    elif isinstance(error,(subprocess.TimeoutExpired,TimeoutError)):
        message='The startup check timed out.' if stage=='health-check' else 'The update step timed out.'
        action='Keep the current helper running, review the update log and retry later.'
    elif isinstance(error,urllib.error.URLError) or stage in ('release-lookup','download') and isinstance(error,OSError):
        message='The update download could not reach GitHub.'
        action='Check the internet connection and proxy/firewall rules, then retry later.'
    elif stage=='checksum':
        code='CHECKSUM_MISMATCH';message='The download did not match the official release checksum.'
        action='The package was rejected. Retry the official download later; do not run or manually substitute that file.'
    elif stage=='health-check':
        code=code or 'STARTUP_CHECK_FAILED';message='The downloaded helper did not pass its startup check.'
        action='Keep the current helper running and send the redacted update report to the organiser.'
    elif isinstance(error,(ValueError,KeyError,zipfile.BadZipFile)):
        code='PACKAGE_REJECTED';message='The release or package failed validation.'
        action='Keep the current helper. Retry later or ask the organiser to check the release packaging.'
    else:
        message='The update step could not complete safely.'
        action='Keep the current helper running. Retry later or send the redacted report to the organiser.'
    return {'stage':UPDATE_STAGES[stage],'code':code or 'NO_OS_CODE','message':message,'action':action}

def failure_report(details):
    return ('EPU Sync Helper update report\nVersion: '+VERSION+'\nStage: '+details['stage']+
            '\nCode: '+details['code']+'\nResult: '+details['message']+'\nNext step: '+details['action']+
            '\nRecovery: verified installed copies and the existing rollback policy are retained.'+
            '\nLocal log: %LOCALAPPDATA%\\EPUGuildSync\\updates.log'+
            '\nThis report excludes exception text, personal paths, URLs and connection credentials.')

def checked_step(stage,fn,*args):
    try:return fn(*args)
    except UpdateFailure:raise
    except Exception as error:raise UpdateFailure(stage,error) from error

def safe_url(url):
    p=urllib.parse.urlparse(url)
    if p.scheme!='https' or p.hostname not in ALLOWED_HOSTS or p.username or p.password or p.port not in (None,443):raise ValueError('Untrusted update URL')
    return url

class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        safe_url(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def fetch(url,limit):
    request=urllib.request.Request(safe_url(url),headers={'User-Agent':'EPU-Sync-Helper/'+VERSION,'Accept':'application/vnd.github+json' if url in (API,PILOT_API) else 'application/octet-stream'})
    with urllib.request.build_opener(Redirects()).open(request,timeout=30) as response:
        safe_url(response.geturl())
        if int(response.headers.get('Content-Length','0'))>limit:raise ValueError('Update exceeds size limit')
        data=response.read(limit+1)
        if len(data)>limit:raise ValueError('Update exceeds size limit')
        return data

def release_asset(release,current,allow_prerelease=False):
    # GitHub supplies explicit booleans. Unknown/malformed flags are never
    # evidence of a published stable release or consent to skip pilot checks.
    if not isinstance(release,dict) or release.get('draft') is not False or type(release.get('prerelease')) is not bool:return None
    if release['prerelease'] and not allow_prerelease:return None
    tag=release.get('tag_name');target=version(tag)
    if target<=version(current):return None
    v=tag.lstrip('v');name='EPU-Sync-Helper-'+v+'.zip'
    url='https://github.com/'+REPO+'/releases/download/'+tag+'/'+name
    for asset in release.get('assets',[]):
        if asset.get('name')!=name:continue
        digest=asset.get('digest','')
        if asset.get('browser_download_url')!=url or not isinstance(digest,str) or not re.fullmatch(r'sha256:[0-9a-fA-F]{64}',digest):raise ValueError('Helper release has no verified SHA-256 digest')
        if type(asset.get('size')) is not int or not 0<asset['size']<=MAX_DOWNLOAD:raise ValueError('Invalid helper asset size')
        result={'version':v,'url':url,'digest':digest[7:].lower(),'size':asset['size']}
        if release.get('prerelease'):
            manifests=[a for a in release.get('assets',[]) if a.get('name')=='pilot-manifest.json']
            if not manifests:return None  # Pilot publication is not yet complete.
            if len(manifests)!=1:raise ValueError('Ambiguous pilot manifest')
            manifest=manifests[0];manifest_url='https://github.com/'+REPO+'/releases/download/'+tag+'/pilot-manifest.json'
            md=manifest.get('digest','')
            if (type(release.get('id')) is not int or type(asset.get('id')) is not int
                or manifest.get('browser_download_url')!=manifest_url
                or type(manifest.get('size')) is not int or not 0<manifest['size']<=1024*1024
                or not isinstance(md,str) or not re.fullmatch(r'sha256:[0-9a-fA-F]{64}',md)):
                raise ValueError('Pilot manifest identity is invalid')
            result['pilot']={'release_id':release['id'],'tag':tag,'asset_id':asset['id'],
                             'url':manifest_url,'size':manifest['size'],'digest':md[7:].lower()}
        return result
    return None  # The release's packaging may still be running.

def contained(home,path):
    home=Path(home).resolve();path=Path(path).resolve()
    if not path.is_relative_to(home):raise ValueError('Update path is outside the helper app folder')
    return path

def descriptor(home,exe,v):
    exe=contained(home,exe)
    return {'version':v,'exe':str(exe.relative_to(Path(home).resolve())),'sha256':hashlib.sha256(exe.read_bytes()).hexdigest()}

def app_path(home,entry):
    version(entry['version'])
    path=contained(home,Path(home)/entry['exe'])
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=entry.get('sha256'):raise ValueError('Installed helper is missing or changed')
    return path

def hidden_options():
    if sys.platform!='win32':return {}
    info=subprocess.STARTUPINFO();info.dwFlags|=subprocess.STARTF_USESHOWWINDOW;info.wShowWindow=0
    return {'startupinfo':info,'creationflags':subprocess.CREATE_NO_WINDOW}

def health_check(exe,expected,run=subprocess.run):
    result=exe.with_name('health-'+secrets.token_hex(8)+'.json')
    try:
        p=run([str(exe),'--health-check','--health-output',str(result)],timeout=90,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**hidden_options())
        data=read(result)
        if p.returncode!=0 or data.get('version')!=expected or data.get('protocol')!=PROTOCOL:raise ValueError('The downloaded helper did not pass its startup check')
    finally:
        try:result.unlink(missing_ok=True)
        except OSError:pass

def stage(home,asset,data,health=health_check):
    step='checksum'
    try:
        if len(data)!=asset['size'] or hashlib.sha256(data).hexdigest()!=asset['digest']:raise ValueError('Downloaded helper checksum does not match GitHub')
        step='package'
        folder=contained(home,Path(home)/'versions'/asset['version']);folder.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=z.namelist()
            if len(names)!=3 or set(names)!={EXE,'README.md','helper-version.json'}:raise ValueError('Unexpected helper package contents')
            if any(i.file_size>MAX_DOWNLOAD or i.external_attr>>16 & 0o170000==0o120000 for i in z.infolist()):raise ValueError('Unsafe helper package')
            meta=json.loads(z.read('helper-version.json'))
            if meta.get('version')!=asset['version'] or meta.get('protocol')!=PROTOCOL:raise ValueError('Package version does not match release')
            exe=z.read(EXE)
            if len(exe)<1024*1024 or not exe.startswith(b'MZ'):raise ValueError('Invalid Windows helper executable')
            # Stage only fixed filenames, never arbitrary archive paths or scripts.
            target=folder/EXE
            if target.exists() and target.read_bytes()!=exe:raise ValueError('A different helper already occupies this version folder')
            target.write_bytes(exe);(folder/'README.md').write_bytes(z.read('README.md'))
            (folder/'helper-version.json').write_text(json.dumps(meta),encoding='utf-8')
        step='health-check'
        health(target,asset['version'])
        step='package'
        return descriptor(home,target,asset['version'])
    except UpdateFailure:raise
    except Exception as error:raise UpdateFailure(step,error) from error

def update_channel(settings):
    # Invalid/missing preferences never opt into prereleases.
    return 'pilot' if settings.get('channel')=='pilot' and settings.get('pilot_opt_in') is True else 'stable'


def select_pilot(releases,current):
    if not isinstance(releases,list) or len(releases)>100:raise ValueError('Invalid pilot release listing')
    candidates=[]
    for release in releases:
        if not isinstance(release,dict) or release.get('draft'):continue
        try:version(release.get('tag_name'))
        except ValueError:continue
        asset=release_asset(release,current,allow_prerelease=True)
        if asset:candidates.append(asset)
    return max(candidates,key=lambda a:version(a['version']),default=None)


def verify_pilot_manifest(asset,raw):
    pilot=asset['pilot']
    if len(raw)!=pilot['size'] or hashlib.sha256(raw).hexdigest()!=pilot['digest']:
        raise ValueError('Pilot manifest checksum mismatch')
    manifest=json.loads(raw)
    if (not isinstance(manifest,dict) or type(manifest.get('schema')) is not int or manifest['schema']!=1
        or manifest.get('tag')!=pilot['tag'] or manifest.get('release_id')!=pilot['release_id']
        or not isinstance(manifest.get('source_commit'),str)
        or not re.fullmatch(r'[0-9a-f]{40}',manifest['source_commit'])):
        raise ValueError('Pilot manifest release/source mismatch')
    rows=manifest.get('assets')
    if not isinstance(rows,list) or len(rows)!=5 or any(not isinstance(r,dict) for r in rows):
        raise ValueError('Pilot payload inventory is invalid')
    expected={prefix+'-'+asset['version']+'.zip' for prefix in ('EPUGuild','epu-discord','EPU-Updater','EPU-Sync-Helper')}|{'release.json'}
    if any(not isinstance(r.get('name'),str) for r in rows) or {r['name'] for r in rows}!=expected:
        raise ValueError('Pilot payload names are invalid')
    helper=next(r for r in rows if r['name']=='EPU-Sync-Helper-'+asset['version']+'.zip')
    if helper.get('id')!=pilot['asset_id'] or helper.get('bytes')!=asset['size'] or helper.get('sha256')!=asset['digest']:
        raise ValueError('Pilot manifest does not bind this helper asset')


def check(home,current,get=fetch,health=health_check):
    channel=update_channel(read(Path(home)/'update-settings.json'))
    release=checked_step('release-lookup',get,PILOT_API if channel=='pilot' else API,1024*1024)
    release=checked_step('release-verification',json.loads,release)
    asset=checked_step('release-verification',select_pilot if channel=='pilot' else release_asset,release,current)
    if not asset:return None
    settings=read(Path(home)/'app.json')
    if settings.get('failed_version')==asset['version']:return None
    if 'pilot' in asset:
        manifest=checked_step('release-lookup',get,asset['pilot']['url'],1024*1024)
        checked_step('release-verification',verify_pilot_manifest,asset,manifest)
    data=checked_step('download',get,asset['url'],MAX_DOWNLOAD)
    candidate=stage(home,asset,data,health)
    checked_step('update-log',log,home,'Verified helper '+candidate['version']+'; ready to restart.')
    return candidate

def queue(home,candidate,paused=False,background=False):
    app_path(home,candidate)
    state=read(Path(home)/'app.json');state['pending']=candidate
    state['pending_flags']={'paused':paused,'background':background};atomic(Path(home)/'app.json',state)

def install(home,source,current=VERSION):
    home=Path(home);home.mkdir(parents=True,exist_ok=True)
    state=read(home/'app.json')
    launcher=home/EXE
    if not launcher.exists():shutil.copy2(source,launcher)
    if state.get('current'):
        try:
            app_path(home,state['current'])
            if version(state['current']['version'])>=version(current):return state
        except (OSError,ValueError,KeyError):pass
    folder=home/'versions'/current;folder.mkdir(parents=True,exist_ok=True)
    exe=folder/EXE
    if source.resolve()!=exe.resolve():shutil.copy2(source,exe)
    candidate=descriptor(home,exe,current)
    if state.get('current'):
        state['pending']=candidate;state['pending_flags']={}
    else:state={'current':candidate}
    launcher=home/EXE
    if not launcher.exists():shutil.copy2(source,launcher)
    atomic(home/'app.json',state)
    return state

def accept(home,candidate):
    state=read(Path(home)/'app.json');old=state.get('current')
    if old and old!=candidate:state['previous']=old
    state['current']=candidate
    if state.get('pending')==candidate:
        state.pop('pending',None);state.pop('pending_flags',None)
    failed=state.get('failed_version')
    if failed and version(candidate['version'])>=version(failed):state.pop('failed_version',None)
    atomic(Path(home)/'app.json',state)

def rollback(home,candidate):
    state=read(Path(home)/'app.json');fallback=state.get('current')
    if fallback==candidate:fallback=state.get('previous')
    if fallback:
        try:app_path(home,fallback)
        except (OSError,ValueError,KeyError):fallback=None
    state['failed_version']=candidate['version'];state.pop('pending',None);state.pop('pending_flags',None)
    if fallback:state['current']=fallback
    atomic(Path(home)/'app.json',state);log(home,'Helper '+candidate['version']+' failed to start; '+('restoring '+fallback['version'] if fallback else 'no working fallback available')+'.')
    return fallback

def ready(home,token):
    if token and re.fullmatch('[0-9a-f]{32}',token):atomic(Path(home)/'ready.json',{'token':token,'version':VERSION})

def supervise(home,initial_args=(),popen=subprocess.Popen,sleep=time.sleep,clock=time.monotonic):
    home=Path(home);args=list(initial_args);restored=False
    while True:
        state=read(home/'app.json');candidate=state.get('pending') or state.get('current')
        if not candidate:raise ValueError('No installed helper')
        try:exe=app_path(home,candidate)
        except (OSError,ValueError,KeyError):
            fallback=rollback(home,candidate)
            if not fallback or restored:return 1
            restored=True;continue
        token=secrets.token_hex(16)
        flags=state.get('pending_flags',{})
        if flags:args=[flag for key,flag in [('paused','--paused'),('background','--background')] if flags.get(key)]
        try:proc=popen([str(exe),'--managed','--launch-token',token,*args],stdin=subprocess.DEVNULL,**({'creationflags':subprocess.CREATE_NO_WINDOW} if sys.platform=='win32' else {}))
        except OSError as error:
            try:log(home,failure_report(failure_details(error,'launch')))
            except OSError:pass
            fallback=rollback(home,candidate)
            if not fallback or restored:return 1
            restored=True;continue
        began=clock();ack=False
        while clock()-began<45:
            data=read(home/'ready.json');ack=data.get('token')==token and data.get('version')==candidate['version']
            code=proc.poll()
            if code is not None:break
            if ack:break
            sleep(.2)
        code=proc.poll()
        if code==ALREADY_RUNNING:return code
        if not ack or (code is not None and code not in (0,RESTART)):
            if code is None:
                if sys.platform=='win32':subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**hidden_options())
                else:proc.terminate()
                proc.wait(timeout=15)
            fallback=rollback(home,candidate)
            if not fallback or restored:return 1
            restored=True;continue
        accept(home,candidate)
        code=proc.wait()
        if code==RESTART:restored=False;continue
        if code!=0 and not restored:
            fallback=rollback(home,candidate)
            if fallback and fallback!=candidate:restored=True;continue
        return code

def desktop_shortcut(home):
    if sys.platform!='win32':return
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as key:
            desktop=Path(os.path.expandvars(winreg.QueryValueEx(key,'Desktop')[0]))
        if not desktop.is_dir():return
        def quote(v):return "'"+str(v).replace("'","''")+"'"
        launcher=Path(home)/EXE;link=desktop/'EPU Guild Sync Helper.lnk'
        script="$s=(New-Object -ComObject WScript.Shell).CreateShortcut("+quote(link)+");$s.TargetPath="+quote(launcher)+";$s.WorkingDirectory="+quote(home)+";$s.Description='EPU Guild Sync Helper';$s.Save()"
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],timeout=15,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,**hidden_options())
    except (OSError,subprocess.TimeoutExpired):pass

def bootstrap(home,args=(),shortcut=True):
    home=Path(home);home.mkdir(parents=True,exist_ok=True)
    import msvcrt
    handle=(home/'manager.lock').open('a+b')
    if handle.tell()==0:handle.write(b'0');handle.flush()
    handle.seek(0)
    try:
        try:msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None,'The sync helper is already running. Use its existing window.','EPU Guild Sync Helper',0)
            return ALREADY_RUNNING
        install(home,Path(sys.executable))
        if shortcut:desktop_shortcut(home)
        return supervise(home,args)
    finally:handle.close()
