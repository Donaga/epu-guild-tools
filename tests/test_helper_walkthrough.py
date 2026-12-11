"""Read-only helper walkthrough uses actual diagnostics/stage and GUI callbacks."""
from pathlib import Path
import copy,json,math,sys,tempfile,types
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'sync-helper'),str(ROOT/'epu-discord')]
import helper,sync_walkthrough as guide
checks=0
def check(label,valid):
 global checks
 assert valid,label
 checks+=1;print('PASS '+label)
PRIVATE='PRIVATE PERSON C:/private/path secret-token=not-for-support'
NOW=1000000
snapshot={'context_token':'a'*64,'observed_at':NOW,
 'diagnostics':[{'check':name,'status':'PASS','detail':PRIVATE} for name in ['Connection','Addon','Character approval','Cloud round trip']],
 'stages':[{'stage':name,'status':status,'at':NOW-10,'detail':PRIVATE} for name,status in [
  ('Incoming cloud feed','VERIFIED'),('Local inbox staging','STAGED'),('Saved game handling','OBSERVED'),('Saved game export','OBSERVED'),('Local upload','WRITTEN'),('Bot receipt','ACKNOWLEDGED')]]}
steps,data=guide.guide_steps(snapshot,NOW)
check('complete recorded evidence is labelled observed rather than healthy',all(step['status']=='OBSERVED' for step in steps) and not any('healthy' in step for step in steps))
check('sanitizer and guide never copy private diagnostic text',PRIVATE not in json.dumps(data) and PRIVATE not in json.dumps(steps))
check('cloud guide names actual probe control and provider limits','Test cloud round trip' in steps[1]['instruction'] and 'available-offline' in steps[1]['instruction'])
check('game-save step explains manual login reload boundary','login or /reload' in steps[2]['instruction'] and 'cannot force' in steps[2]['instruction'])
check('handling acknowledgement does not prove action acceptance','not acceptance' in steps[3]['observation'] and 'rejected or stale' in steps[3]['instruction'])
check('receipt never claims individual Discord edits','Individual Discord edits remain unconfirmed' in steps[4]['observation'])
for raw in [None,{},dict(snapshot,context_token=PRIVATE),dict(snapshot,observed_at=math.nan)]:
 check('missing unbound or invalid snapshot cannot become healthy',all(s['status']=='UNKNOWN' for s in guide.guide_steps(raw,NOW)[0]))
for bad_at in [True,math.inf,math.nan,NOW+301,None]:
 raw=copy.deepcopy(snapshot);next(r for r in raw['stages'] if r['stage']=='Saved game export')['at']=bad_at
 check('invalid export timestamp cannot establish observed save '+str(bad_at),guide.guide_steps(raw,NOW)[0][2]['status']=='UNKNOWN')
raw=copy.deepcopy(snapshot);next(r for r in raw['stages'] if r['stage']=='Saved game export')['at']=10**1000
check('oversized timestamp integer fails closed without conversion error',guide.guide_steps(raw,NOW)[0][2]['status']=='UNKNOWN')
raw=copy.deepcopy(snapshot);raw['diagnostics']=[r for r in raw['diagnostics'] if r['check']!='Cloud round trip']
check('one-way signed feed does not invent a round-trip test',guide.guide_steps(raw,NOW)[0][1]['status']=='UNKNOWN')
raw=copy.deepcopy(snapshot);next(r for r in raw['stages'] if r['stage']=='Bot receipt')['status']='WAIT'
check('local upload alone is not a receipt',guide.guide_steps(raw,NOW)[0][4]['status']=='WAIT')
raw=copy.deepcopy(snapshot);raw['stages']=[r for r in raw['stages'] if r['stage']!='Incoming cloud feed']
check('receipt without verified feed cannot establish correlated proof',guide.guide_steps(raw,NOW)[0][4]['status']=='UNKNOWN')
raw=copy.deepcopy(snapshot);raw['diagnostics'].append({'check':'Connection','status':'FAIL','detail':PRIVATE})
check('conflicting duplicate diagnostics are unknown rather than last-wins',guide.guide_steps(raw,NOW)[0][0]['status']=='UNKNOWN')

widgets=[];messages=[]
class Var:
 def __init__(self,value=None,**_):self.value=value
 def get(self):return self.value
 def set(self,value):self.value=value
class Widget:
 def __init__(self,*_,**kw):self.kw=kw;self.text=kw.get('text');self.command=kw.get('command');self.disabled=False;widgets.append(self)
 def pack(self,**_):pass
 def state(self,flags=None):
  if flags:self.disabled='disabled' in flags
 def configure(self,**kw):self.kw.update(kw);self.text=kw.get('text',self.text)
class Win(Widget):
 def __init__(self,*args,**kw):super().__init__(*args,**kw);self.callbacks={};self.protocols={};self.shown=True;self.destroyed=False;self.grab=None
 def title(self,*_):pass
 def geometry(self,*_):pass
 def minsize(self,*_):pass
 def transient(self,*_):pass
 def protocol(self,name,callback):self.protocols[name]=callback
 def winfo_exists(self):return not self.destroyed
 def withdraw(self):self.shown=False
 def deiconify(self):self.shown=True
 def state(self):return 'normal'
 def grab_current(self):return self.grab
 def destroy(self):self.destroyed=True
 def iconify(self):pass
 def after(self,delay,callback):self.callbacks[callback.__name__]=callback

tk=types.ModuleType('tkinter');tk.Toplevel=Win;tk.StringVar=tk.BooleanVar=Var
tk.ttk=types.SimpleNamespace(Frame=Widget,Label=Widget,Entry=Widget,Button=Widget,Checkbutton=Widget)
tk.messagebox=types.SimpleNamespace(showinfo=lambda *args,**_:messages.append(args),showerror=lambda *args,**_:messages.append(args),askyesno=lambda **_:False)
tk.filedialog=types.SimpleNamespace(askdirectory=lambda **_:None,askopenfilenames=lambda **_:())
sys.modules['tkinter']=tk
state={'busy':False,'calls':0,'raw':copy.deepcopy(snapshot)}
def observe():state['calls']+=1;return state['raw']
original_clock=guide.time
try:
 guide.time=types.SimpleNamespace(time=lambda:NOW)
 parent=Win();window=guide.show(parent,observe,lambda:state['busy'])
 check('guide opens actual Tk controls from provider',state['calls']==1 and len(window.rows)==5)
 window.next.command();check('actual Next advances instructions',window.index==1)
 window.back.command();check('actual Back restores previous instruction',window.index==0)
 before=len(widgets)
 for _ in range(30):window.refresh_button.command()
 check('repeated guide refresh creates no new widgets',len(widgets)==before)
 window.reviewed.set(True);window.review.command()
 check('review acknowledgement is explicitly not sync proof','does not prove every Discord' in window.feedback.get() and all(s['status']=='OBSERVED' for s in window.steps))
 state['raw']=dict(state['raw'],context_token='b'*64);window.refresh_button.command()
 check('changed connection context revokes prior review acknowledgement',not window.reviewed.get())
 state['busy']=True;before_calls=state['calls'];window.refresh_button.command()
 check('busy state prevents observation reads and clears prior evidence',state['calls']==before_calls and all(s['status']=='WAIT' for s in window.steps))
 window.reviewed.set(True);window.review.command()
 check('busy review callback cannot acknowledge sync',not window.reviewed.get() and 'No sync proof' in window.feedback.get())
 state['busy']=False;state['raw']={};window.refresh_button.command();window.reviewed.set(True);window.review.command()
 check('missing evidence cannot acquire a review-based healthy result',not window.reviewed.get() and all(s['status']=='UNKNOWN' for s in window.steps))
 def failed():raise OSError(PRIVATE)
 window.observe=failed;window.refresh_button.command()
 check('observation error text is generic and private details are excluded',PRIVATE not in window.feedback.get() and 'Could not read' in window.feedback.get())
 window.close.command();calls=state['calls'];window.refresh_button.command();window.next.command()
 check('dismissed guide revokes old refresh/navigation callbacks',not window.visible and state['calls']==calls and not window.steps)
 before=len(widgets);reopened=guide.show(parent,observe,lambda:state['busy'])
 check('reopening reuses pooled window and resets instruction review',reopened is window and len(widgets)==before and not window.reviewed.get())
finally:guide.time=original_clock

# Actual helper Sync walkthrough button: only synthetic selected folders/config.
class RootWindow(Win):
 def mainloop(self):
  def button(name):return next(w for w in widgets if w.text==name)
  button('Sync walkthrough').command();window=self._epu_sync_walkthrough
  check('production helper button opens guide using actual recorded readers',window.steps[0]['status']=='OBSERVED')
  check('production reader can observe existing signed probe acknowledgement without creating a probe',window.steps[1]['status']=='OBSERVED' and not (shared/'diagnostic-probe.json').exists())
  check('missing approved saved export stays unverified in real callback',window.steps[2]['status']=='WAIT')
  check('guide opening and refresh produce no file writes',files_before==files())
  visible=' '.join(str(w.text or '')+' '+str(w.kw.get('textvariable').get() if w.kw.get('textvariable') else '') for w in widgets)
  check('actual helper guide excludes names paths and secrets from displayed evidence',PRIVATE not in visible and cfg['secret'] not in visible and cfg['helper'] not in visible)
  folder_var=next(w.kw['textvariable'] for w in widgets if isinstance(w.kw.get('textvariable'),Var) and w.kw['textvariable'].get()==str(shared))
  window.reviewed.set(True);window.review.command();folder_var.set(str(other));window.refresh_button.command()
  check('selecting another helper folder resets review and ignores old nonce receipt',not window.reviewed.get() and window.steps[1]['status']=='UNKNOWN')
  check('connection switch does not write helper config/state',files_before==files())
  calls=[];original_diagnose=helper.diagnose
  def counted(*args,**kwargs):calls.append(True);return original_diagnose(*args,**kwargs)
  helper.diagnose=counted
  def cancel_during_busy(**_):
   window.refresh_button.command();window.reviewed.set(True);window.review.command()
   check('actual reserved recovery worker blocks guide reader and review',not calls and not window.reviewed.get() and all(s['status']=='WAIT' for s in window.steps))
   return ()
  old_dialog=tk.filedialog.askopenfilenames;tk.filedialog.askopenfilenames=cancel_during_busy
  try:button('Backup').command()
  finally:tk.filedialog.askopenfilenames=old_dialog;helper.diagnose=original_diagnose
  check('cancelled normal recovery dialog plus guide creates no files',files_before==files())
  window.close.command();check('production guide close is private session-only',not window.visible and files_before==files())

tk.Tk=RootWindow
with tempfile.TemporaryDirectory() as temp:
 case=Path(temp);home=case/'home';home.mkdir();shared=case/'shared';shared.mkdir();other=case/'other';other.mkdir();wow=case/'wow';addon=wow/'Interface/AddOns/EPUGuild';addon.mkdir(parents=True);(addon/'EPUGuild.toc').write_text('fixture')
 cfg={'helper':'private-helper-sentinel','guild':'Example Guild','secret':'x'*48,'characters':[PRIVATE]}
 cfg2=dict(cfg,helper='other-helper-sentinel',secret='y'*48)
 nonce='a'*32
 for folder,c in [(shared,cfg),(other,cfg2)]:
  (folder/'connection.json').write_text(json.dumps(c))
  helper.bridge.atomic(folder/'to-game.json',helper.bridge.envelope(c['helper'],c['guild'],'feed',{'enabled':True,'characters':[PRIVATE],'entries':[]},c['secret']))
  helper.bridge.atomic(folder/'diagnostic-ack.json',helper.bridge.envelope(c['helper'],c['guild'],'probe-ack',{'nonce':nonce},c['secret']))
 (home/'config.json').write_text(json.dumps(dict(cfg,folder=str(shared),wow_path=str(wow))))
 (home/'state.json').write_text(json.dumps({'diagnostic_nonce':nonce,'diagnostic_at':1}))
 def files():return {str(p.relative_to(case)):p.read_bytes() for p in case.rglob('*') if p.is_file()}
 files_before=files();previous=helper.HOME,sys.platform
 try:
  helper.HOME=home;sys.platform='linux'
  check('actual helper guide callback exits normally',helper.gui(paused=True)==0)
 finally:helper.HOME,sys.platform=previous
 check('all guide operations preserve fixture files byte-for-byte',files_before==files())
print(str(checks)+' helper walkthrough checks passed')
