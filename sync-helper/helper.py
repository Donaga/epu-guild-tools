"""EPU shared-folder helper: no Discord login or bot token required."""
from pathlib import Path
import argparse,json,os,subprocess,sys,threading,time,secrets
if not getattr(sys,'frozen',False):
    sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'epu-discord')]
import shared_bridge as bridge
import app_update

HOME=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'EPUGuildSync'
def read(path):
    try:return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError,ValueError):return {}
def connection(folder,wow):
    folder=Path(folder)
    cfg=read(folder/'connection.json')
    if not all(cfg.get(k) for k in ('helper','guild','secret','characters')) or len(cfg['secret'])<32:raise ValueError('Select the shared helper folder containing connection.json from your organiser.')
    cfg.update(folder=str(folder),wow_path=str(Path(wow)))
    return cfg
def diagnose(folder,wow,local=None,probe=False):
    """Inspect setup, with an optional signed cloud round-trip probe. Never return secrets."""
    local={} if local is None else local; rows=[]
    def add(name,status,detail):rows.append({'check':name,'status':status,'detail':detail})
    try:cfg=connection(folder,wow)
    except (OSError,ValueError,TypeError,KeyError):
        add('Connection','FAIL','Choose the private shared folder containing a valid connection.json. Ask your organiser to reissue it if damaged.');return rows
    add('Connection','PASS','Private connection file loaded; its key is not displayed.')
    addon=Path(wow)/'Interface'/'AddOns'/'EPUGuild'
    if (addon/'EPUGuild.toc').is_file():add('Addon','PASS','EPU is installed in this WoW folder. Fully restart WoW after updating new addon files.')
    else:add('Addon','FAIL','Choose the Forever client folder containing Interface/AddOns/EPUGuild/EPUGuild.toc, or install EPU there.')
    feed=None
    try:
        feed=bridge.verify(Path(folder)/'to-game.json',cfg['helper'],cfg['guild'],'feed',cfg['secret'])
        payload=feed['payload']
        add('Incoming cloud feed','PASS','Signed bot feed received '+str(max(0,int(time.time()-feed['issued'])))+' seconds ago.')
        allowed=set(cfg['characters']) & set(payload.get('characters') or [])
        if payload.get('enabled') and allowed:add('Character approval','PASS','Bot permits: '+', '.join(sorted(allowed))+'. Log into one of these characters and /reload.')
        else:add('Character approval','FAIL','Helper is disabled or no characters match the organiser approval. Ask an officer to check this connection.')
        sent=local.get('upload_sequence')
        if sent and payload.get('received_sequence',0)>=sent:add('Bot receipt','PASS','The bot acknowledged your last uploaded game snapshot.')
        elif sent:add('Bot receipt','WAIT','Your snapshot has not been acknowledged. Check Drive/OneDrive syncing and that the organiser bot is running.')
        else:add('Bot receipt','WAIT','No game snapshot uploaded yet. Log in on an approved character, /reload, and start syncing.')
    except (OSError,ValueError,TypeError,KeyError):
        add('Incoming cloud feed','WAIT','No valid recent signed bot feed. Mark the shared folder available offline; check the cloud client, connection folder and organiser bot.')
    paths=bridge.core.find_saved_variables(wow)
    if not paths:add('Game export','WAIT','No saved EPU data found. Log into WoW with EPU enabled, then /reload or log out.')
    else:
        approved=False
        for path in paths:
            try:
                gd=bridge.core.load_guild_data(path,cfg['guild'])
                if gd.db.get('syncHelperCharacter') in set(cfg['characters']) and gd.db.get('syncHelperGuild')==gd.key:approved=True
            except (OSError,ValueError,KeyError,TypeError):pass
        add('Game export','PASS' if approved else 'WAIT','Approved character export found.' if approved else 'Saved data exists, but no approved helper-character export matched. Log into an approved character and /reload.')
    nonce=local.get('diagnostic_nonce')
    if probe:
        nonce=secrets.token_hex(16)
        try:
            bridge.atomic(Path(folder)/'diagnostic-probe.json',bridge.envelope(cfg['helper'],cfg['guild'],'probe',{'nonce':nonce},cfg['secret']))
            local['diagnostic_nonce']=nonce;local['diagnostic_at']=time.time()
            add('Cloud round trip','WAIT','Probe written. Let the cloud sync, then click Check setup again. The organiser bot must also have this update.')
        except OSError:add('Cloud round trip','FAIL','Cannot write to the shared folder. Check editor access and available disk space.')
    elif nonce:
        try:
            ack=bridge.verify(Path(folder)/'diagnostic-ack.json',cfg['helper'],cfg['guild'],'probe-ack',cfg['secret'])
            if ack['payload'].get('nonce')!=nonce:raise ValueError('Old acknowledgement')
            add('Cloud round trip','PASS','The bot received your probe and its signed reply returned. Both directions worked for this test.')
        except (OSError,ValueError,KeyError,TypeError):add('Cloud round trip','WAIT','No matching signed reply yet. Check both cloud clients and organiser bot; a locally writable folder alone does not prove cloud sync.')
    else:add('Cloud round trip','NOT TESTED','Use Test cloud round trip to verify both directions. OneDrive and Google Drive are both supported.')
    return rows

def startup(enabled):
    if sys.platform!='win32':return
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run') as key:
        if enabled:
            if getattr(sys,'frozen',False):args=[str(HOME/app_update.EXE),'--background']
            else:
                pythonw=Path(sys.executable).with_name('pythonw.exe')
                args=[str(pythonw if pythonw.exists() else Path(sys.executable)),str(Path(__file__).resolve()),'--background']
            winreg.SetValueEx(key,'EPU Guild Sync Helper',0,winreg.REG_SZ,subprocess.list2cmdline(args))
        else:
            try:winreg.DeleteValue(key,'EPU Guild Sync Helper')
            except FileNotFoundError:pass
def gui(background=False,paused=False,launch_token=None,smoke=False):
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    saved=read(HOME/'config.json'); local=read(HOME/'state.json')
    root=tk.Tk(); root.title('EPU Guild Sync Helper '+app_update.VERSION); root.geometry('700x650'); root.minsize(650,620)
    instance=None
    if sys.platform=='win32':
        import msvcrt
        HOME.mkdir(parents=True,exist_ok=True);instance=open(HOME/'instance.lock','a+b')
        if instance.tell()==0:instance.write(b'0');instance.flush()
        instance.seek(0)
        try:msvcrt.locking(instance.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            instance.close();root.withdraw();messagebox.showinfo('Already running','The EPU sync helper is already running. Use its existing window.',parent=root);root.destroy();return app_update.ALREADY_RUNNING
    frame=ttk.Frame(root,padding=20);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='Help keep the guild connected',font=('Segoe UI',15,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Use a shared OneDrive or Google Drive folder. No Discord token is needed.',wraplength=600).pack(anchor='w',pady=(5,15))
    folder=tk.StringVar(value=saved.get('folder','')); wow=tk.StringVar(value=saved.get('wow_path',r'C:\Program Files (x86)\World of Warcraft\_forever_'))
    def choose(var):
        path=filedialog.askdirectory(parent=root,initialdir=var.get() or str(Path.home()))
        if path:var.set(path)
    for label,var in [('Shared helper folder',folder),('WoW Forever folder',wow)]:
        ttk.Label(frame,text=label).pack(anchor='w');row=ttk.Frame(frame);row.pack(fill='x',pady=(3,10))
        ttk.Entry(row,textvariable=var).pack(side='left',fill='x',expand=True)
        ttk.Button(row,text='Browse…',command=lambda v=var:choose(v)).pack(side='right',padx=(8,0))
    auto=tk.BooleanVar(value=saved.get('startup',False))
    ttk.Checkbutton(frame,text='Start this helper when I sign into Windows',variable=auto).pack(anchor='w',pady=(0,8))
    status=tk.StringVar(value='Choose your folders, then select Start syncing.')
    ttk.Label(frame,textvariable=status,wraplength=600).pack(anchor='w',pady=(5,10))
    ttk.Label(frame,text='WoW imports updates at login or /reload. Your guild rank is unchanged.\nKeep this app running or minimized while you play.',wraplength=600).pack(anchor='w')
    running=False;busy=False;config=None; generation=0
    checking_update=False;pending_update=None;restart_code=0;last_update_report=None;restart_not_before=0
    buttons=ttk.Frame(frame);buttons.pack(fill='x',pady=(15,0))
    def stop():
        nonlocal running,generation
        running=False;generation+=1;status.set('Syncing paused after the current check finishes.')
    def complete(message,token):
        nonlocal busy
        busy=False
        if token==generation and running:status.set(message)
    def work(token):
        try:message=bridge.helper_cycle(config,local);bridge.atomic(HOME/'state.json',local)
        except Exception as error:message=str(error)
        root.after(0,lambda:complete(message,token))
    def tick():
        nonlocal busy
        if running and not busy:
            busy=True;threading.Thread(target=work,args=(generation,),daemon=True).start()
        root.after(15000,tick)
    def start():
        nonlocal running,config,generation,local
        if busy:return
        try:
            new=connection(folder.get(),wow.get())
            if config and (config['helper'],config['guild'],config['folder'])!=(new['helper'],new['guild'],new['folder']):local={}
            config=new;config['startup']=auto.get();bridge.atomic(HOME/'config.json',config);startup(auto.get())
            running=True;generation+=1;status.set('Syncing…')
        except Exception as error:messagebox.showerror('Check your setup',str(error),parent=root)
    def check_setup(probe=False):
        if busy:
            messagebox.showinfo('Check setup','Wait for the current sync check to finish.',parent=root);return
        try:
            report=diagnose(folder.get(),wow.get(),local,probe)
            bridge.atomic(HOME/'state.json',local)
            messagebox.showinfo('Sync helper setup', '\n\n'.join(r['status']+' - '+r['check']+'\n'+r['detail'] for r in report),parent=root)
        except OSError:messagebox.showerror('Check setup','Unable to save diagnostic state. Check disk space and local folder permissions.',parent=root)
    diagnostics=ttk.Frame(frame);diagnostics.pack(fill='x',pady=(8,0))
    ttk.Button(diagnostics,text='Check setup',command=check_setup).pack(side='left')
    ttk.Button(diagnostics,text='Test cloud round trip',command=lambda:check_setup(True)).pack(side='left',padx=8)
    ttk.Button(buttons,text='Start syncing',command=start).pack(side='left')
    ttk.Button(buttons,text='Pause',command=stop).pack(side='left',padx=8)
    ttk.Button(buttons,text='Minimize',command=root.iconify).pack(side='right')
    preferences=app_update.read(HOME/'update-settings.json')
    automatic=tk.BooleanVar(value=preferences.get('automatic',True))
    accepted_pilot=app_update.update_channel(preferences)=='pilot'
    pilot=tk.BooleanVar(value=accepted_pilot)
    update_status=tk.StringVar(value='Version '+app_update.VERSION+' - automatic update checks every 30 minutes.')
    ttk.Label(frame,textvariable=update_status,wraplength=600).pack(anchor='w',pady=(10,0))
    def save_update_preference():
        try:
            app_update.atomic(HOME/'update-settings.json',{'automatic':automatic.get(),
                'channel':'pilot' if pilot.get() else 'stable','pilot_opt_in':pilot.get() is True})
            return True
        except OSError:
            update_status.set('Could not save the update preference; check local disk permissions.')
            return False
    def change_pilot_channel():
        nonlocal accepted_pilot,pending_update
        if checking_update:
            pilot.set(accepted_pilot)
            messagebox.showinfo('Update channel','Wait for the current update check to finish before changing channels.',parent=root)
            return
        if pilot.get() and not messagebox.askyesno('Opt into pilot updates?',
            'Pilot releases are prereleases for consenting testers. Keep private backups and retain the previous helper. '
            'Enable pilot updates on this installation? Turning this off stops future pilot selection; it does not downgrade the installed helper.',parent=root):
            pilot.set(accepted_pilot);return
        if not save_update_preference():
            pilot.set(accepted_pilot);return
        accepted_pilot=pilot.get() is True
        pending_update=None
        restart_button.state(['disabled'])
        update_status.set('Update channel: '+('pilot (explicit opt-in)' if accepted_pilot else 'stable')+'. Check for updates when ready.')
    ttk.Checkbutton(frame,text='Keep this helper up to date automatically',variable=automatic,command=save_update_preference).pack(anchor='w')
    ttk.Checkbutton(frame,text='Opt into pilot helper updates on this installation',variable=pilot,command=change_pilot_channel).pack(anchor='w')
    update_buttons=ttk.Frame(frame);update_buttons.pack(fill='x',pady=(6,0))
    def restart_for_update():
        nonlocal restart_code,restart_not_before
        if not pending_update:return
        if busy or root.grab_current() is not None:
            update_status.set('Update ready; waiting for the current sync or dialog to finish.');return
        try:
            bridge.atomic(HOME/'state.json',local)
            app_update.queue(HOME,pending_update,paused=not running,background=root.state()=='iconic')
            restart_code=app_update.RESTART;root.destroy()
        except (OSError,ValueError,KeyError) as error:
            restart_not_before=time.monotonic()+app_update.INTERVAL
            show_update_failure(app_update.failure_details(error,'restart'))
    restart_button=ttk.Button(update_buttons,text='Restart to update',command=restart_for_update)
    restart_button.pack(side='right');restart_button.state(['disabled'])
    def show_update_failure(details):
        nonlocal last_update_report
        last_update_report=app_update.failure_report(details)
        update_status.set(details['stage']+': '+details['message']+' ('+details['code']+'). Current helper kept. Select Update details for next steps.')
        report_button.state(['!disabled']);detail_button.state(['!disabled'])
        try:app_update.log(HOME,last_update_report)
        except OSError:
            update_status.set(update_status.get()+' The local update log could not be written.')
    def update_complete(candidate,error):
        nonlocal checking_update,pending_update
        checking_update=False
        if error:show_update_failure(error)
        elif candidate:
            pending_update=candidate;restart_button.state(['!disabled'])
            update_status.set('Version '+candidate['version']+' is verified and ready. It installs when minimized, or choose Restart to update.')
        else:update_status.set('Version '+app_update.VERSION+' - no newer verified helper is available.')
    def update_work():
        try:candidate=app_update.check(HOME,app_update.VERSION);error=None
        except Exception as exc:candidate=None;error=app_update.failure_details(exc)
        root.after(0,lambda:update_complete(candidate,error))
    def check_updates():
        nonlocal checking_update
        if checking_update or pending_update:return
        if not getattr(sys,'frozen',False) or '--managed' not in sys.argv:
            update_status.set('Automatic app replacement is available in the installed Windows helper.');return
        checking_update=True;update_status.set('Checking GitHub for a verified helper update...')
        threading.Thread(target=update_work,daemon=True).start()
    ttk.Button(update_buttons,text='Check for updates',command=check_updates).pack(side='left')
    def copy_update_report():
        if not last_update_report:return
        root.clipboard_clear();root.clipboard_append(last_update_report)
        messagebox.showinfo('Update report copied','The redacted report is on your clipboard. It contains the failed step and safe error code, but no folders, connection keys or download URLs. Review it before sharing.',parent=root)
    report_button=ttk.Button(update_buttons,text='Copy update report',command=copy_update_report)
    report_button.pack(side='left',padx=6);report_button.state(['disabled'])
    detail_button=ttk.Button(update_buttons,text='Update details',command=lambda:messagebox.showinfo('Last update failure',last_update_report,parent=root))
    detail_button.pack(side='left');detail_button.state(['disabled'])
    def update_tick():
        if automatic.get():check_updates()
        root.after(app_update.INTERVAL*1000,update_tick)
    def apply_when_minimized():
        if pending_update and automatic.get() and time.monotonic()>=restart_not_before and root.state()=='iconic' and not busy:restart_for_update()
        root.after(1000,apply_when_minimized)
    root.after(15000,update_tick)
    root.after(1000,apply_when_minimized)
    root.after(100,tick)
    if saved and not paused:root.after(200,start)
    if background:root.after(300,root.iconify)
    app_update.ready(HOME,launch_token)
    if smoke:root.after(1000,root.destroy)
    try:root.mainloop()
    finally:
        if instance:instance.close()
    return restart_code
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--background',action='store_true');parser.add_argument('--paused',action='store_true')
    parser.add_argument('--once',action='store_true');parser.add_argument('--config')
    parser.add_argument('--managed',action='store_true');parser.add_argument('--launch-token')
    parser.add_argument('--ui-smoke-test',action='store_true')
    parser.add_argument('--health-check',action='store_true');parser.add_argument('--health-output')
    args=parser.parse_args()
    if args.health_check:
        import tkinter
        if not args.health_output:return 1
        app_update.atomic(Path(args.health_output),{'version':app_update.VERSION,'protocol':app_update.PROTOCOL})
        return 0
    if args.once:
        config=read(args.config or HOME/'config.json');local=read(HOME/'state.json')
        print(bridge.helper_cycle(config,local));bridge.atomic(HOME/'state.json',local);return 0
    if getattr(sys,'frozen',False) and not args.managed:
        flags=(["--background"] if args.background else [])+(["--paused"] if args.paused else [])
        if args.ui_smoke_test:flags.append("--ui-smoke-test")
        return app_update.bootstrap(HOME,flags,shortcut=not args.ui_smoke_test)
    return gui(args.background,args.paused,args.launch_token,args.ui_smoke_test) or 0

if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception:
        app_update.log(HOME,'Helper startup failed.')
        raise
