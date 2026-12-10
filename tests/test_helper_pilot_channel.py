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
import helper

failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name)
    failed+=not ok


# Actual helper GUI callbacks with inert widgets, deferred worker and temporary home.
widgets=[];workers=[];messages=[];confirmations=[];queues=[]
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
    def state(self):return 'normal'
    def grab_current(self):return None
    def destroy(self):pass
    def iconify(self):pass
    def mainloop(self):
        def button(name):return next(w for w in widgets if w.text==name)
        channel=button('Opt into pilot helper updates on this installation')
        check('GUI begins on stable without local opt-in',channel.variable.get() is False)
        confirmations.append(False);channel.variable.set(True);channel.command()
        check('declining actual GUI confirmation writes no preference',channel.variable.get() is False and not (helper.HOME/'update-settings.json').exists())
        confirmations.append(True);channel.variable.set(True);channel.command()
        check('confirming actual GUI persists local opt-in',u.update_channel(u.read(helper.HOME/'update-settings.json'))=='pilot')
        automatic=button('Keep this helper up to date automatically')
        automatic.variable.set(False);automatic.command()
        check('automatic preference does not silently erase channel',u.update_channel(u.read(helper.HOME/'update-settings.json'))=='pilot')
        button('Check for updates').command()
        channel.variable.set(False);channel.command()
        check('in-flight update prevents a channel race',channel.variable.get() is True and 'Wait' in messages[-1][1])
        workers.pop()()
        channel.variable.set(False);channel.command()
        button('Restart to update').command()
        check('opting out discards unqueued pending pilot and stops restart',not queues and u.update_channel(u.read(helper.HOME/'update-settings.json'))=='stable')
        prior=(helper.HOME/'update-settings.json').read_bytes()
        confirmations.append(True);channel.variable.set(True)
        with patch.object(u,'atomic',side_effect=OSError('fixture write failure')):channel.command()
        check('failed preference write restores UI and stable choice',channel.variable.get() is False and (helper.HOME/'update-settings.json').read_bytes()==prior)
class Thread:
    def __init__(self,target,**kw):self.target=target
    def start(self):workers.append(self.target)
tk=types.ModuleType('tkinter');tk.Tk=Root;tk.StringVar=tk.BooleanVar=Var
tk.ttk=types.SimpleNamespace(Frame=Widget,Label=Widget,Entry=Widget,Button=Widget,Checkbutton=Widget)
tk.filedialog=types.SimpleNamespace(askdirectory=lambda **kw:None)
tk.messagebox=types.SimpleNamespace(showinfo=lambda *args,**kw:messages.append(args),showerror=lambda *args,**kw:messages.append(args),askyesno=lambda *args,**kw:confirmations.pop(0))
with tempfile.TemporaryDirectory(prefix='epu-pilot-gui-') as temporary, patch.dict(sys.modules,{'tkinter':tk}), \
        patch.object(helper,'HOME',Path(temporary)), patch.object(helper,'threading',types.SimpleNamespace(Thread=Thread)), \
        patch.object(u,'check',return_value={'version':'0.45.0'}), patch.object(u,'queue',side_effect=lambda *args,**kw:queues.append(True)), \
        patch.object(sys,'argv',['helper','--managed']), patch.object(sys,'frozen',True,create=True), patch.object(sys,'platform','linux'):
    helper.gui()
print('Helper pilot channel:',failed,'failed')
sys.exit(bool(failed))
