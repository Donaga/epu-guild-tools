"""Drive production helper recovery buttons with fixtures and display-free Tk."""
from pathlib import Path
import json,sys,tempfile,types
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'sync-helper'),str(ROOT/'epu-discord')]
import helper
checks=0
widgets=[];messages=[];threads=[];file_choices=[];directory_choices=[];answers=[];prompts=[]
def check(label,value):
 global checks
 assert value,label
 checks+=1;print('PASS '+label)
class Var:
 def __init__(self,value=None,**_):self.value=value
 def get(self):return self.value
 def set(self,value):self.value=value
class Widget:
 def __init__(self,*_,**kw):self.text=kw.get('text');self.command=kw.get('command');widgets.append(self)
 def pack(self,**_):pass
 def state(self,*_):pass
class Root(Widget):
 def __init__(self):super().__init__();self.callbacks={};self.grab=None
 def title(self,*_):pass
 def geometry(self,*_):pass
 def minsize(self,*_):pass
 def after(self,delay,callback):
  self.callbacks[callback.__name__]=callback
  if delay==0:callback()
 def state(self):return 'normal'
 def grab_current(self):return self.grab
 def destroy(self):pass
 def iconify(self):pass
 def mainloop(self):
  def button(name):return next(w for w in widgets if w.text==name)
  def finish():threads.pop(0)()
  check('helper GUI exposes all three recovery actions',all(any(w.text==text for w in widgets) for text in ('Backup','Verify backup','Rehearse recovery')))
  file_choices.append(tuple(str(p) for p in sources));directory_choices.append(str(private));answers.append(True)
  button('Backup').command()
  check('backup waits for worker and warns about selected private paths',len(threads)==1 and 'private' in prompts[-1][0].lower() and all(str(p) in prompts[-1][1] for p in sources))
  button('Verify backup').command();button('Start syncing').command();button('Check setup').command()
  check('busy recovery blocks other sync/recovery actions',len(threads)==1 and 'Wait for' in messages[-1][1])
  finish();bundle=next(private.glob('EPU-backup-*'))
  check('Backup button creates verified private bundle and identity map',(bundle/'manifest.json').exists() and (bundle/'source-map.json').exists() and 'Source map matches' in messages[-1][1])
  directory_choices.append(str(bundle));button('Verify backup').command();finish()
  check('Verify button shows account and character mapping','EPUGuildDB' in messages[-1][1] and 'EPUGuildCharDB' in messages[-1][1] and 'unverified' in messages[-1][1])
  mapping=json.loads((bundle/'source-map.json').read_text());mapping['bundle_id']='0'*32;(bundle/'source-map.json').write_text(json.dumps(mapping))
  directory_choices.append(str(bundle));button('Verify backup').command();finish()
  check('Verify button distinguishes broken identity map from valid backup','mismatch' in messages[-1][1] and 'saved-data file(s) verified' in messages[-1][1])
  directory_choices.extend((str(bundle),str(private)));answers.append(True)
  button('Rehearse recovery').command();finish();rehearsal=next(private.glob('EPU-rehearsal-*'))
  check('Rehearse button writes copies only to a NEW offline folder',(rehearsal/'save-001'/'EPUGuild.lua').read_bytes()==originals[0] and 'No live files restored' in messages[-1][1])
  check('rehearsal never follows source map as a restore target',all(p.read_bytes()==b for p,b in zip(sources,originals)))
  forbidden=case/'WTF';forbidden.mkdir();directory_choices.extend((str(bundle),str(forbidden)));answers.append(True)
  button('Rehearse recovery').command();finish()
  check('forbidden live-style destination is rejected without writes',not list(forbidden.iterdir()) and 'Recovery action failed' in messages[-1][1])
  check('error message does not leak selected private paths',str(case) not in messages[-1][1])
  file_choices.append(());button('Backup').command()
  check('cancelled file selection starts no worker',not threads)
  file_choices.append(tuple(str(p) for p in sources));directory_choices.append(str(private));answers.append(False)
  count=len(list(private.iterdir()));button('Backup').command()
  check('declining explicit backup confirmation creates nothing',not threads and count==len(list(private.iterdir())))
  self.grab=object();button('Backup').command();self.grab=None
  check('modal dialogs block recovery selection','Wait for' in messages[-1][1] and not threads)
  directory_choices.append(str(bundle));button('Verify backup').command();finish()
  check('busy state clears after failure and cancellation','saved-data file(s) verified' in messages[-1][1])
class Thread:
 def __init__(self,target,**_):self.target=target
 def start(self):threads.append(self.target)
def askyesno(*args,**_):prompts.append(args);return answers.pop(0)
tk=types.ModuleType('tkinter');tk.Tk=Root;tk.StringVar=tk.BooleanVar=Var
tk.ttk=types.SimpleNamespace(Frame=Widget,Label=Widget,Entry=Widget,Button=Widget,Checkbutton=Widget)
tk.filedialog=types.SimpleNamespace(askopenfilenames=lambda **_:file_choices.pop(0),askdirectory=lambda **_:directory_choices.pop(0))
tk.messagebox=types.SimpleNamespace(showinfo=lambda *args,**_:messages.append(args),showerror=lambda *args,**_:messages.append(args),askyesno=askyesno)
sys.modules['tkinter']=tk
with tempfile.TemporaryDirectory() as temp:
 case=Path(temp);private=case/'private';private.mkdir();home=case/'helper-home';home.mkdir()
 account=case/'account';account.mkdir();char=case/'char';char.mkdir()
 sources=[account/'EPUGuild.lua',char/'EPUGuild.lua'];originals=[b'EPUGuildDB = { gold = { daily = { [1] = 50 } } }',b'EPUGuildCharDB = { private = true }']
 for path,raw in zip(sources,originals):path.write_bytes(raw)
 raw_config=b'{"secret":"PRIVATE-SENTINEL","folder":"unchanged"}';(home/'config.json').write_bytes(raw_config)
 prior=helper.HOME,helper.threading,sys.platform
 try:
  helper.HOME=home;helper.threading=types.SimpleNamespace(Thread=Thread);sys.platform='linux'
  check('GUI recovery callbacks exit normally',helper.gui(paused=True)==0)
 finally:helper.HOME,helper.threading,sys.platform=prior
 check('recovery leaves helper credentials/config unchanged',(home/'config.json').read_bytes()==raw_config)
 check('recovery creates no helper state or updater change',sorted(p.name for p in home.iterdir())==['config.json'])
print(str(checks)+' helper recovery GUI checks passed')
