"""Automatic helper updates: publisher checksums, confined files, restart and rollback."""
import sys,pathlib,tempfile,json,hashlib,zipfile,io
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'sync-helper'))
import app_update as u

def package(v='0.44.0',extra=None):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(u.EXE,b'MZ'+b'x'*(1024*1024))
        z.writestr('README.md','helper instructions')
        z.writestr('helper-version.json',json.dumps({'version':v,'protocol':1}))
        if extra:z.writestr(extra,b'bad')
    return stream.getvalue()
def asset(data,v='0.44.0'):
    return {'version':v,'url':'https://github.com/'+u.REPO+'/releases/download/v'+v+'/EPU-Sync-Helper-'+v+'.zip','digest':hashlib.sha256(data).hexdigest(),'size':len(data)}
def release(a):
    return {'tag_name':'v'+a['version'],'draft':False,'prerelease':False,'assets':[{'name':'EPU-Sync-Helper-'+a['version']+'.zip','browser_download_url':a['url'],'digest':'sha256:'+a['digest'],'size':a['size']}]}
def rejected(fn):
    try:fn()
    except (ValueError,KeyError,zipfile.BadZipFile):return
    raise AssertionError('unsafe update accepted')

with tempfile.TemporaryDirectory() as tmp:
    root=pathlib.Path(tmp);home=root/'home';home.mkdir()
    private={'config.json':b'{"folder":"private","secret":"keep me"}','state.json':b'{"feed_sequence":123}'}
    for name,contents in private.items():(home/name).write_bytes(contents)
    source=root/u.EXE;source.write_bytes(b'MZold')
    initial=u.install(home,source,'0.43.0');old=initial['current']
    assert (home/u.EXE).exists()
    data=package();a=asset(data);calls=[]
    assert u.release_asset(release(a),'0.43.0')==a
    assert u.release_asset(release(a),'0.44.0') is None
    r=release(a);r['prerelease']=True;assert u.release_asset(r,'0.43.0') is None
    r=release(a);r['assets'][0]['digest']=None;rejected(lambda:u.release_asset(r,'0.43.0'))
    r=release(a);r['assets'][0]['browser_download_url']='https://evil.example/helper.zip';rejected(lambda:u.release_asset(r,'0.43.0'))
    rejected(lambda:u.safe_url('http://github.com/foo'))
    rejected(lambda:u.safe_url('https://github.com.evil.example/foo'))
    rejected(lambda:u.safe_url('https://user:pass@github.com/foo'))
    rejected(lambda:u.stage(home,a,b'tampered',lambda *_:calls.append('executed')))
    assert not calls
    bad=package(extra='../config.json');rejected(lambda:u.stage(home,asset(bad),bad,lambda *_:calls.append('executed')))
    assert not calls
    wrong=package(v='0.45.0');rejected(lambda:u.stage(home,asset(wrong),wrong,lambda *_:calls.append('executed')))
    staged=u.stage(home,a,data,lambda exe,v:calls.append((exe.name,v)))
    assert calls==[(u.EXE,'0.44.0')]
    assert u.read(home/'app.json')['current']==old
    rejected(lambda:u.app_path(home,{'version':'0.44.0','exe':'../outside.exe','sha256':'0'*64}))
    u.queue(home,staged,paused=True,background=True)
    assert u.read(home/'app.json')['pending_flags']=={'paused':True,'background':True}
    assert u.read(home/'app.json')['current']==old
    u.accept(home,old)
    assert u.read(home/'app.json')['pending']==staged  # accepting startup cannot erase a newer queued update
    # A bad new process never sends the token. The old version is selected again.
    launched=[]
    class Proc:
        pid=123
        def __init__(self,code):self.code=code;self.returncode=code
        def poll(self):return self.code
        def wait(self,**kwargs):return self.code
    def broken_new(args,**kwargs):
        v=pathlib.Path(args[0]).parent.name;launched.append(v)
        if v=='0.44.0':return Proc(1)
        u.atomic(home/'ready.json',{'token':args[args.index('--launch-token')+1],'version':v});return Proc(0)
    assert u.supervise(home,popen=broken_new)==0
    assert launched==['0.44.0','0.43.0']
    assert u.read(home/'app.json')['current']==old
    # Failed version is skipped until a newer release; settings remain untouched.
    assert u.read(home/'app.json')['failed_version']=='0.44.0'
    def get(url,limit):return json.dumps(release(a)).encode() if url==u.API else (_ for _ in ()).throw(AssertionError('download retried'))
    assert u.check(home,'0.43.0',get=get) is None
    # A successful switch accepts only a matching fresh startup acknowledgement.
    u.queue(home,staged)
    def good_new(args,**kwargs):
        u.atomic(home/'ready.json',{'token':args[args.index('--launch-token')+1],'version':'0.44.0'});return Proc(0)
    assert u.supervise(home,popen=good_new)==0
    state=u.read(home/'app.json');assert state['current']==staged and state['previous']==old and 'pending' not in state
    assert 'failed_version' not in state
    # Old stable launcher never downgrades a healthy newer installed app.
    assert u.install(home,source,'0.43.0')['current']==staged
    for name,contents in private.items():assert (home/name).read_bytes()==contents
    # Source/exe health output must match version and protocol, not just exit code.
    def healthy(args,**kwargs):u.atomic(args[-1],{'version':'0.44.0','protocol':1});return Proc(0)
    u.health_check(u.app_path(home,staged),'0.44.0',run=healthy)
    def incorrect(args,**kwargs):u.atomic(args[-1],{'version':'0.45.0','protocol':1});return Proc(0)
    rejected(lambda:u.health_check(u.app_path(home,staged),'0.44.0',run=incorrect))
print('PASS helper auto-update: verified assets, bounded paths, no downgrade, staged startup, rollback, privacy and version health checks')
