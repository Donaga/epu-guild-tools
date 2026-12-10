"""Actual Tk consent callbacks through inert widgets and temporary local settings."""
from pathlib import Path
import sys
import tempfile
import types
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sync-helper'))
import helper
import helper_health as health
failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok
mode='normal'
widgets=[];workers=[];messages=[];confirmations=[];withdrawals=[];scheduled={}
class Var:
    def __init__(self,value=None,**kw):self.value=value
    def get(self):return self.value
    def set(self,value):self.value=value
class Widget:
    def __init__(self,*args,**kw):self.text=kw.get('text');self.command=kw.get('command');self.variable=kw.get('variable');widgets.append(self)
    def pack(self,**kw):pass
    def state(self,*args):pass
class Root(Widget):
    def title(self,*args):pass
    def geometry(self,*args):pass
    def minsize(self,*args):pass
    def after(self,delay,callback):
        if delay==0:callback()
        else:scheduled[delay]=callback
    def state(self):return 'normal'
    def grab_current(self):return None
    def destroy(self):pass
    def iconify(self):pass
    def mainloop(self):
        def button(name):return next(w for w in widgets if w.text==name)
        control=button('Share limited helper observations for this connection')
        if mode=='paused-revoke':
            control.variable.set(False);control.command()
            check('paused helper can revoke saved consent without starting sync',not health.enabled(helper.HOME,cfg) and len(withdrawals)==2 and not workers)
            return
        check('actual health checkbox begins off independently of pilot opt-in',control.variable.get() is False and helper.app_update.update_channel(helper.app_update.read(helper.HOME/'update-settings.json'))=='pilot')
        control.variable.set(True);control.command()
        check('consent cannot attach to an unstarted connection',control.variable.get() is False and not (helper.HOME/health.SETTINGS).exists())
        button('Start syncing').command()
        confirmations.append(False);control.variable.set(True);control.command()
        check('declined GUI consent creates no sharing preference',control.variable.get() is False and not (helper.HOME/health.SETTINGS).exists())
        confirmations.append(True);control.variable.set(True);control.command()
        check('affirmative GUI consent is persisted for active scope only',health.enabled(helper.HOME,cfg))
        check('health choice preserves separate updater consent bytes',(helper.HOME/'update-settings.json').read_bytes()==pilot_bytes)
        scheduled[100]()
        control.variable.set(False);control.command()
        check('active sync prevents consent race',control.variable.get() is True and not withdrawals)
        workers.pop()()
        control.variable.set(False);control.command()
        check('opt-out persists locally and requests signed withdrawal',not health.enabled(helper.HOME,cfg) and len(withdrawals)==1)
        confirmations.append(True);control.variable.set(True)
        with patch.object(health,'set_enabled',side_effect=OSError('PRIVATE_SECRET_PATH')):control.command()
        check('failed write restores checkbox without leaking exception',control.variable.get() is False and 'PRIVATE_SECRET_PATH' not in repr(messages))
        confirmations.append(True);control.variable.set(True);control.command()
        selected['config']=dict(cfg,secret='rotated-private-key-'*4)
        button('Start syncing').command()
        check('connection rotation resets checkbox to default off',control.variable.get() is False and not health.enabled(helper.HOME,selected['config']))
        check('health GUI actions do not create provider report directly',not (Path(cfg['folder'])/health.FILENAME).exists())
class Thread:
    def __init__(self,target,args=(),**kw):self.target=lambda:target(*args)
    def start(self):workers.append(self.target)
tk=types.ModuleType('tkinter');tk.Tk=Root;tk.StringVar=tk.BooleanVar=Var
tk.ttk=types.SimpleNamespace(Frame=Widget,Label=Widget,Entry=Widget,Button=Widget,Checkbutton=Widget)
tk.filedialog=types.SimpleNamespace(askdirectory=lambda **kw:None)
tk.messagebox=types.SimpleNamespace(showinfo=lambda *args,**kw:messages.append(args),showerror=lambda *args,**kw:messages.append(args),askyesno=lambda *args,**kw:confirmations.pop(0))
with tempfile.TemporaryDirectory(prefix='epu-health-gui-') as temporary:
    home=Path(temporary)/'home';folder=Path(temporary)/'provider';folder.mkdir()
    cfg=dict(helper='fixture',guild='fixture-guild',secret='fixture-key-'*6,characters=['fixture-character'],folder=str(folder),wow_path=str(Path(temporary)/'wow'))
    selected={'config':cfg}
    helper.app_update.atomic(home/'update-settings.json',dict(channel='pilot',pilot_opt_in=True,automatic=False))
    pilot_bytes=(home/'update-settings.json').read_bytes()
    with patch.dict(sys.modules,{'tkinter':tk}),patch.object(helper,'HOME',home),patch.object(helper,'connection',side_effect=lambda *args:dict(selected['config'])),patch.object(helper,'startup'),patch.object(helper,'threading',types.SimpleNamespace(Thread=Thread)),patch.object(helper.bridge,'helper_cycle',return_value='fixture cycle'),patch.object(health,'publish',return_value=False),patch.object(health,'withdraw',side_effect=lambda *args:withdrawals.append(True)),patch.object(sys,'platform','linux'):
        helper.gui()
        widgets.clear();scheduled.clear();selected['config']=cfg
        helper.app_update.atomic(home/'config.json',cfg)
        health.set_enabled(home,cfg,True)
        mode='paused-revoke'
        helper.gui(paused=True)
print('Helper health GUI:',failed,'failed')
sys.exit(bool(failed))
