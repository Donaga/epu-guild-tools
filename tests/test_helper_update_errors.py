"""Updater errors identify the real step and safe code without sharing exception secrets."""
import sys,pathlib,tempfile,json,hashlib,zipfile,io,errno,subprocess,urllib.error
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'sync-helper'))
import app_update as u

PRIVATE='private-user secret-token=not-for-support https://github.com/private?signature=hidden'

def package():
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(u.EXE,b'MZ'+b'x'*(1024*1024))
        z.writestr('README.md','instructions')
        z.writestr('helper-version.json',json.dumps({'version':'0.44.0','protocol':1}))
    return buf.getvalue()

def release(data):
    return {'tag_name':'v0.44.0','draft':False,'prerelease':False,'assets':[{'name':'EPU-Sync-Helper-0.44.0.zip',
      'browser_download_url':'https://github.com/'+u.REPO+'/releases/download/v0.44.0/EPU-Sync-Helper-0.44.0.zip',
      'size':len(data),'digest':'sha256:'+hashlib.sha256(data).hexdigest()}]}

def capture(call):
    try:call()
    except u.UpdateFailure as error:
        assert PRIVATE not in str(error)
        details=u.failure_details(error)
        report=u.failure_report(details)
        for word in ('private-user','not-for-support','signature=hidden'):
            assert word not in report,report
        assert '%LOCALAPPDATA%\\EPUGuildSync\\updates.log' in report
        return details,report
    raise AssertionError('expected staged failure')

with tempfile.TemporaryDirectory() as tmp:
    home=pathlib.Path(tmp)
    old={'version':'0.43.3','exe':'old.exe','sha256':'old'}
    u.atomic(home/'app.json',{'current':old})
    u.atomic(home/'config.json',{'secret':PRIVATE,'folder':PRIVATE})
    before=(home/'app.json').read_bytes(),(home/'config.json').read_bytes()
    def fail_network(*_):raise urllib.error.URLError(OSError(errno.EHOSTUNREACH,PRIVATE))
    d,r=capture(lambda:u.check(home,'0.43.3',get=fail_network))
    assert d['stage']=='Release lookup' and 'GitHub' in d['message'] and d['code']=='errno '+str(errno.EHOSTUNREACH)
    data=package();meta=release(data)
    def fail_download(url,_):
        if url==u.API:return json.dumps(meta).encode()
        raise urllib.error.HTTPError(url,429,PRIVATE,{},None)
    d,r=capture(lambda:u.check(home,'0.43.3',get=fail_download))
    assert d['stage']=='Download' and d['code']=='HTTP 429' and 'wait' in d['action']
    def invalid_json(*_):return PRIVATE.encode()
    d,r=capture(lambda:u.check(home,'0.43.3',get=invalid_json))
    assert d['stage']=='Release verification' and d['code']=='PACKAGE_REJECTED'
    def corrupt(url,_):return json.dumps(meta).encode() if url==u.API else b'wrong'
    executed=[]
    d,r=capture(lambda:u.check(home,'0.43.3',get=corrupt,health=lambda *_:executed.append(True)))
    assert d['stage']=='Checksum verification' and d['code']=='CHECKSUM_MISMATCH' and not executed
    def good(url,_):return json.dumps(meta).encode() if url==u.API else data
    def blocked(*_):
        error=PermissionError(errno.EACCES,PRIVATE,PRIVATE);error.winerror=5;raise error
    d,r=capture(lambda:u.check(home,'0.43.3',get=good,health=blocked))
    assert d['stage']=='Windows startup check' and d['code']=='WinError 5'
    assert 'notifications' in d['action'] and 'Do not disable' in d['action']
    def timed_out(*_):raise subprocess.TimeoutExpired(PRIVATE,90)
    d,r=capture(lambda:u.check(home,'0.43.3',get=good,health=timed_out))
    assert d['stage']=='Windows startup check' and 'timed out' in d['message']
    def bad_health(*_):raise ValueError(PRIVATE)
    d,r=capture(lambda:u.check(home,'0.43.3',get=good,health=bad_health))
    assert d['code']=='STARTUP_CHECK_FAILED'
    assert before==((home/'app.json').read_bytes(),(home/'config.json').read_bytes())
    # Sanitized failure reports remain safe in the ordinary local updater log.
    u.log(home,r)
    assert PRIVATE not in (home/'updates.log').read_text()

no_space=u.failure_details(OSError(errno.ENOSPC,PRIVATE),'package')
assert 'space' in no_space['message'] and 'Free space' in no_space['action']
restart=u.failure_details(PermissionError(errno.EACCES,PRIVATE),'restart')
assert restart['stage']=='Restart preparation' and 'permissions' in restart['action']
unknown=u.failure_details(RuntimeError(PRIVATE),'invalid/private/stage')
assert unknown['stage']=='Update check' and PRIVATE not in u.failure_report(unknown)
print('PASS update failure diagnostics: real stages, safe OS/HTTP codes, actionable remedies, redaction and no activation/config changes')

# Drive the actual GUI callbacks with lightweight Tk surfaces: no display, no
# network and no downloaded executable. This checks worker -> UI -> copy wiring
# and verifies automatic restart failure backoff while manual retry stays usable.
import types
import helper
class Var:
    def __init__(self,value=None,**_):self.value=value
    def get(self):return self.value
    def set(self,value):self.value=value
class Widget:
    def __init__(self,*_,**kw):self.text=kw.get('text');self.command=kw.get('command');widgets.append(self)
    def pack(self,**_):pass
    def state(self,*_):pass
class Root(Widget):
    def __init__(self):super().__init__();self.callbacks={};self.clipboard='';self.window_state='normal';self.destroyed=False
    def title(self,*_):pass
    def geometry(self,*_):pass
    def minsize(self,*_):pass
    def after(self,delay,callback):
        self.callbacks[callback.__name__]=callback
        if delay==0:callback()
    def state(self):return self.window_state
    def grab_current(self):return None
    def clipboard_clear(self):self.clipboard=''
    def clipboard_append(self,text):self.clipboard+=text
    def iconify(self):self.window_state='iconic'
    def destroy(self):self.destroyed=True
    def mainloop(self):
        def button(name):return next(w for w in widgets if w.text==name)
        button('Sync progress').command()
        assert messages[-1][0]=='Sync progress - recorded observations' and 'Incoming cloud feed' in messages[-1][1]
        button('Check for updates').command()
        button('Update details').command()
        assert 'Windows startup check' in messages[-1][1]
        button('Copy update report').command()
        assert 'WinError 5' in self.clipboard and PRIVATE not in self.clipboard
        # A verified candidate can fail when saving the restart state. Automatic
        # application must wait rather than logging the same failure every second.
        u.check=lambda *_:{'version':'0.44.0'}
        button('Check for updates').command()
        button('Restart to update').command()
        assert len(queues)==1 and not self.destroyed
        self.window_state='iconic'
        self.callbacks['apply_when_minimized']()
        assert len(queues)==1
        button('Restart to update').command()
        assert len(queues)==2  # explicit user retry is still possible
class Thread:
    def __init__(self,target,**_):self.target=target
    def start(self):self.target()
widgets=[];messages=[];queues=[]
tk=types.ModuleType('tkinter');tk.Tk=Root;tk.StringVar=tk.BooleanVar=Var
tk.ttk=types.SimpleNamespace(Frame=Widget,Label=Widget,Entry=Widget,Button=Widget,Checkbutton=Widget)
tk.filedialog=types.SimpleNamespace(askdirectory=lambda **_:None)
tk.messagebox=types.SimpleNamespace(showinfo=lambda *args,**_:messages.append(args),showerror=lambda *args,**_:messages.append(args))
sys.modules['tkinter']=tk
originals=(u.check,u.queue,helper.threading,helper.time,helper.HOME,sys.argv,getattr(sys,'frozen',None))
try:
    with tempfile.TemporaryDirectory() as folder:
        helper.HOME=pathlib.Path(folder)
        helper.threading=types.SimpleNamespace(Thread=Thread)
        helper.time=types.SimpleNamespace(monotonic=lambda:100,time=lambda:100)
        def gui_failure(*_):
            error=PermissionError(errno.EACCES,PRIVATE,PRIVATE);error.winerror=5
            raise u.UpdateFailure('health-check',error)
        def queue_failure(*args,**kwargs):
            queues.append(True);raise PermissionError(errno.EACCES,PRIVATE,PRIVATE)
        u.check=gui_failure;u.queue=queue_failure
        sys.argv=['helper','--managed'];sys.frozen=True
        # Skip Windows instance locking only: all tested update callbacks are the
        # production callbacks. No process launch or Windows API is exercised.
        old_platform=sys.platform;sys.platform='linux'
        try:assert helper.gui()==0
        finally:sys.platform=old_platform
finally:
    u.check,u.queue,helper.threading,helper.time,helper.HOME,sys.argv,old_frozen=originals
    if old_frozen is None:del sys.frozen
    else:sys.frozen=old_frozen
print('PASS helper GUI callbacks: safe failure details, copied report, background restart backoff and explicit retry')
