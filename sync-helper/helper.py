"""EPU shared-folder helper: no Discord login or bot token required."""
from pathlib import Path
import argparse,json,os,subprocess,sys,threading,time,secrets
if not getattr(sys,'frozen',False):
    sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'epu-discord')]
import shared_bridge as bridge
import app_update
import recovery
import sync_walkthrough
import import_outcomes
import helper_health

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

def sync_progress(folder,wow,local=None,now=None,context=None):
    """Read existing signed receipts and saved exports. No network or file writes.

    Stages describe observations, not a promise that Discord/WoW is live. Saved
    inbox receipts prove an ID was handled, not that every revision was accepted.
    """
    local=local if isinstance(local,dict) else {}
    now=time.time() if now is None else now
    rows=[]
    def stamp(value):
        return value if type(value) in (int,float) and 0<value<=now+300 else None
    def add(stage,status,detail,at=None):
        at=stamp(at)
        rows.append({'stage':stage,'status':status,'detail':detail,'at':at,
                     'age_seconds':max(0,int(now-at)) if at is not None else None})
    try:
        cfg=connection(folder,wow)
        if context is not None:
            same=isinstance(context,dict) and all(context.get(k)==cfg.get(k) for k in ('helper','guild','secret'))
            same=same and Path(context.get('folder','')).resolve()==Path(cfg['folder']).resolve() and Path(context.get('wow_path','')).resolve()==Path(cfg['wow_path']).resolve()
            if not same:local={} # old connection receipts are not proof about the selected folders
        minimum=local.get('feed_sequence',0)
        minimum=minimum if type(minimum) is int and minimum>=0 else 0
        feed=bridge.verify(Path(folder)/'to-game.json',cfg['helper'],cfg['guild'],'feed',cfg['secret'],minimum)
        payload=feed['payload']; entries=payload.get('entries') or []
        if not isinstance(entries,list) or len(entries)>2000 or any(not isinstance(e,dict) or not isinstance(e.get('id'),str) or not isinstance(e.get('kind'),str) or e['kind'] not in bridge.KINDS for e in entries):
            raise ValueError('Invalid queue')
        ids={e['id'] for e in entries}
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        add('Bot queue','UNKNOWN','No current verified feed. Discord queue state is unknown; check setup and the cloud client.')
        add('Incoming cloud feed','WAIT','No valid signed feed for this connection. Old or modified copies are not treated as progress.')
        for stage in ('Local inbox staging','Saved game handling','Saved importer outcomes','Bot importer receipt','Saved game export','Local upload','Bot receipt'):
            add(stage,'UNKNOWN','Cannot correlate this stage without a current verified feed.')
        return rows
    add('Bot queue','OBSERVED',str(len(ids))+' queued ID(s) in this signed feed; Discord messages after it was issued are unknown.',feed['issued'])
    add('Incoming cloud feed','VERIFIED','Signature, connection, age and sequence checked locally; this is not a live cloud-service status.',feed['issued'])
    if not payload.get('enabled'):
        add('Local inbox staging','DISABLED','The organiser disabled this helper; no incoming actions should be imported.')
    else:
        owned=local.get('owned_ids') or []
        owned={v for v in owned if isinstance(v,str)} if isinstance(owned,list) else set()
        staged=len(ids & owned)
        same=local.get('feed_sequence')==feed['sequence']
        blocked=0
        try:
            toc=Path(wow)/'Interface'/'AddOns'/'EPUGuild'/'EPUGuild.toc'
            modules=toc.read_text(encoding='utf-8').splitlines() if toc.exists() else []
            officer=payload.get('officer') is True
            blocked=sum(1 for e in entries if
                (e.get('kind') in bridge.EVENT_MODULES and bridge.EVENT_MODULES[e['kind']] not in modules)
                or (e.get('kind') in bridge.OFFICER_KINDS and not officer))
        except (OSError,UnicodeError):
            blocked=None
        stage_status='IDLE' if not ids else 'BLOCKED' if blocked else 'STAGED' if same and staged==len(ids) else 'WAIT'
        detail=('No queued IDs in this feed.' if not ids else str(staged if same else 0)+' of '+str(len(ids))+' queued ID(s) have local staging records. '
                +'WoW still needs login or /reload to read changed inbox files.')
        if blocked:
            detail+=' '+str(blocked)+' queued action(s) cannot be staged with the installed event modules or this connection role. Ask the organiser to check addon compatibility and connection access; repeated reloads cannot fix that.'
        elif blocked is None:
            detail+=' Installed-module compatibility could not be checked.'
        add('Local inbox staging',stage_status,detail)
    def names(value):return {v for v in value if isinstance(v,str)} if isinstance(value,list) else set()
    approved=names(cfg.get('characters')) & names(payload.get('characters'))
    exports=[]
    try:paths=bridge.core.find_saved_variables(wow)
    except (OSError,ValueError):paths=[]
    for path in paths:
        if cfg.get('account') and (len(Path(path).parts)<3 or Path(path).parts[-3]!=cfg['account']):continue
        try:
            gd=bridge.core.load_guild_data(path,cfg['guild'])
            if gd.db.get('syncHelperCharacter') not in approved or gd.db.get('syncHelperGuild')!=gd.key or not bridge.guild_matches(gd.key,cfg['guild']):continue
            exports.append(gd)
        except (OSError,ValueError,KeyError,TypeError,AttributeError):continue
    observed=set()
    export_at=None
    for gd in exports:
        done=getattr(gd,'inbox_done',None)
        if isinstance(done,(dict,set,list,tuple)):observed.update(v for v in done if isinstance(v,str))
        at=stamp(gd.db.get('syncHelperExported'))
        if at is not None:export_at=max(export_at or 0,at)
    handled=len(ids & observed)
    add('Saved game handling','IDLE' if not ids else 'OBSERVED' if handled==len(ids) else 'PARTIAL' if handled else 'WAIT',
        str(handled)+' of '+str(len(ids))+' queue ID(s) have saved handling receipts. This can include rejected/stale actions; it does not confirm every revision or outcome. '
        +'Login or /reload imports; a later /reload or logout saves the result.',export_at)
    outcome_status,outcome_detail=import_outcomes.summarize(exports,entries,now)
    add('Saved importer outcomes',outcome_status,outcome_detail,export_at)
    add('Saved game export','OBSERVED' if export_at else 'WAIT',
        'Most recent approved saved export; changes still in WoW memory are not visible here.' if export_at else
        'No timestamped approved export found. Use an approved character, then save with /reload or logout.',export_at)
    sent=local.get('upload_sequence');sent=sent if type(sent) is int and sent>0 else None
    add('Local upload','WRITTEN' if sent else 'WAIT',
        'An upload was recorded locally. A local write alone does not prove cloud delivery.' if sent else
        'No upload recorded yet; start syncing after saving approved game data.',local.get('uploaded_at') if sent else None)
    receipt_status,receipt_detail=import_outcomes.receipt_summary(payload,local,cfg,now)
    receipt_at=(payload.get('import_receipts_v1') or {}).get('received') if receipt_status in ('ACKNOWLEDGED','PARTIAL','IDLE') else None
    add('Bot importer receipt',receipt_status,receipt_detail,receipt_at)
    received=payload.get('received_sequence',0)
    ack=sent is not None and type(received) is int and received>=sent
    add('Bot receipt','ACKNOWLEDGED' if ack else 'WAIT',
        'This signed feed acknowledges the latest locally recorded upload; individual Discord message edits remain unconfirmed.' if ack else
        'Latest upload has no receipt in this feed. Check both cloud clients and the organiser bot; do not assume a local write reached Discord.',feed['issued'] if ack else None)
    return rows

def sync_progress_advice(rows):
    """Fixed, shareable next steps from recorded stages, never live delivery proof."""
    stages={r.get('stage'):r.get('status') for r in rows if isinstance(r,dict)}
    if stages.get('Incoming cloud feed')!='VERIFIED':
        return 'Next check: incoming cloud feed. Use Check setup, confirm both cloud apps and the organiser bot are running, then reopen this report. No current verified feed is available.'
    status=stages.get('Local inbox staging')
    if status=='DISABLED':
        return 'Next check: connection access. The organiser disabled this helper. Ask them to review it; reloading WoW will not restore access.'
    if status=='BLOCKED':
        return 'Next check: addon compatibility or connection role. Some queued actions cannot be staged. Ask the organiser to review this connection and the installed addon before reloading.'
    if status not in ('STAGED','IDLE'):
        return 'Next check: local inbox staging. Start syncing and let the current check finish, then reopen this report. Saving WoW before staging cannot import these queued updates.'
    if stages.get('Saved importer outcomes') in ('BLOCKED','PARTIAL'):
        return 'Next check: importer outcomes. Review the fixed applied, rejected, pending and unknown counts below. An EPU data change is not a completed invite, mail, calendar publication or Discord edit; repeating reloads cannot fix a rejected role or expired action.'
    if stages.get('Saved game handling') not in ('OBSERVED','IDLE'):
        return 'Next check: saved game handling. When convenient, log into an approved character or /reload to import; a later /reload or logout saves the result. Nothing forces a reload, and saved receipts can include rejected actions.'
    if stages.get('Saved game export')!='OBSERVED':
        return 'Next check: saved game export. Use an approved character and save with /reload or logout when convenient; changes still in game memory are invisible to this helper.'
    if stages.get('Local upload')!='WRITTEN':
        return 'Next check: local upload. Start syncing after saving the approved game data and let a check finish. No upload is recorded for this connection yet.'
    if stages.get('Bot receipt')!='ACKNOWLEDGED':
        return 'Next check: bot receipt. Leave both cloud apps and the organiser bot running, then refresh this report. A local upload does not prove cloud delivery; another WoW reload alone cannot supply a bot receipt.'
    return 'Recorded stages observed. This is a snapshot, not live end-to-end confirmation: newer Discord/game changes, rejected actions and individual Discord message edits remain unconfirmed.'


def format_sync_progress(rows):
    blocks=[sync_progress_advice(rows)]
    for row in rows:
        at=row.get('at')
        when=('\nObserved timestamp: '+time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime(at))) if at is not None else '\nTimestamp: unavailable'
        age=row.get('age_seconds')
        if age is not None:when+=' ('+str(age)+' seconds ago)'
        blocks.append(row['status']+' - '+row['stage']+'\n'+row['detail']+when)
    return '\n\n'.join(blocks)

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
def sync_cycle(config,local):
    message=bridge.helper_cycle(config,local)
    try:helper_health.publish(config,local,app_update.VERSION,helper_health.enabled(HOME,config))
    except (OSError,ValueError,TypeError,KeyError,RecursionError):message+=' Optional helper observations could not be updated.'
    return message

def gui(background=False,paused=False,launch_token=None,smoke=False):
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    saved=read(HOME/'config.json'); local=read(HOME/'state.json')
    root=tk.Tk(); root.title('EPU Guild Sync Helper '+app_update.VERSION); root.geometry('700x730'); root.minsize(650,700)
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
    health_opt_in=tk.BooleanVar(value=helper_health.enabled(HOME,saved))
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
        try:message=sync_cycle(config,local);bridge.atomic(HOME/'state.json',local)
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
            health_opt_in.set(helper_health.enabled(HOME,config))
            running=True;generation+=1;status.set('Syncing…')
        except Exception as error:messagebox.showerror('Check your setup',str(error),parent=root)
    def change_health_consent():
        active=config or saved
        previous=helper_health.enabled(HOME,active)
        if busy or (config is None and not previous):
            health_opt_in.set(previous)
            messagebox.showinfo('Helper observations','Start syncing the selected connection and wait for its current check before changing sharing.',parent=root);return
        try:
            selected=connection(folder.get(),wow.get())
            if helper_health.scope_key(selected)!=helper_health.scope_key(active):
                health_opt_in.set(previous)
                messagebox.showinfo('Helper observations','Start syncing the selected connection before changing its sharing choice.',parent=root);return
            desired=health_opt_in.get() is True
            if desired and not messagebox.askyesno('Share limited helper observations?',
                'Share this running helper version and recorded feed/upload/save times with the organiser for this connection? '
                'No names, notes, locations or paths are included. These observations do not prove online status or game completion.',parent=root):
                health_opt_in.set(previous);return
            helper_health.set_enabled(HOME,active,desired)
            if previous and not desired:
                try:helper_health.withdraw(active,local);bridge.atomic(HOME/'state.json',local)
                except (OSError,ValueError,TypeError,KeyError):pass
            status.set('Optional observations enabled for this connection.' if desired else 'Sharing is off. Previously shared observations may remain until expiry.')
        except (OSError,ValueError,TypeError,KeyError):
            health_opt_in.set(previous)
            messagebox.showerror('Helper observations','Could not save this connection sharing choice. No permission bypass is available.',parent=root)
    ttk.Checkbutton(frame,text='Share limited helper observations for this connection',variable=health_opt_in,command=change_health_consent).pack(anchor='w')
    def check_setup(probe=False):
        if busy:
            messagebox.showinfo('Check setup','Wait for the current sync check to finish.',parent=root);return
        try:
            report=diagnose(folder.get(),wow.get(),local,probe)
            bridge.atomic(HOME/'state.json',local)
            messagebox.showinfo('Sync helper setup', '\n\n'.join(r['status']+' - '+r['check']+'\n'+r['detail'] for r in report),parent=root)
        except OSError:messagebox.showerror('Check setup','Unable to save diagnostic state. Check disk space and local folder permissions.',parent=root)
    def show_sync_progress():
        if busy:
            messagebox.showinfo('Sync progress','Wait for the current sync check to finish.',parent=root);return
        messagebox.showinfo('Sync progress - recorded observations',format_sync_progress(sync_progress(folder.get(),wow.get(),local,context=config or saved)),parent=root)
    def walkthrough_observations():
        # No probes, writes or sync cycle: only the existing recorded readers.
        import hashlib
        scope=config or saved
        try:current=connection(folder.get(),wow.get())
        except (OSError,ValueError,TypeError,KeyError):current={}
        same=isinstance(scope,dict) and bool(current) and all(scope.get(k)==current.get(k) for k in ('helper','guild','secret','account','characters'))
        same=same and Path(scope.get('folder','')).resolve()==Path(folder.get()).resolve() and Path(scope.get('wow_path','')).resolve()==Path(wow.get()).resolve()
        state=dict(local) if same else {}
        identity={'folder':str(Path(folder.get()).resolve()),'wow':str(Path(wow.get()).resolve()),
            'helper':current.get('helper'),'guild':current.get('guild'),'secret':current.get('secret'),
            'account':current.get('account'),'characters':current.get('characters')}
        token=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
        return {'context_token':token,'observed_at':time.time(),
            'diagnostics':diagnose(folder.get(),wow.get(),state,probe=False),
            'stages':sync_progress(folder.get(),wow.get(),state,context=scope)}
    def show_sync_walkthrough():
        sync_walkthrough.show(root,walkthrough_observations,lambda:busy)
    def recovery_action(action):
        nonlocal busy
        if busy or checking_update or root.grab_current() is not None:
            messagebox.showinfo('Private saved-data recovery','Wait for the current sync, update check or dialog to finish.',parent=root);return
        # Reserve the worker slot throughout the file dialogs too: a scheduled
        # sync must not begin while the user is choosing backup inputs.
        busy=True
        try:
            if action=='backup':
                sources=filedialog.askopenfilenames(title='Select EPUGuild.lua saved-data files (private)',filetypes=[('EPU saved data','EPUGuild.lua')],parent=root)
                if not sources:busy=False;return
                parent=filedialog.askdirectory(title='Choose a PRIVATE recovery folder outside WoW (new snapshot inside)',mustexist=True,parent=root)
                if not parent:busy=False;return
                destination=recovery.new_destination(parent,'backup')
                prompt=('Create a private backup in:\n'+str(destination)+'\n\nSelected files, in numbered payload order:\n'+'\n'.join(str(i)+'. '+str(path) for i,path in enumerate(sources,1))+
                    '\n\nThis includes private guild/player data and a source map with original paths. Keep it private. Quit WoW normally first for the latest saved data. No live files will be changed.')
                if not messagebox.askyesno('Create private backup?',prompt,parent=root):busy=False;return
                operation=lambda: 'Private backup created in:\n'+str(destination)+'\n\n'+recovery.summary(recovery.create_backup(sources,destination))
            else:
                bundle=filedialog.askdirectory(title='Select private EPU backup containing manifest.json',mustexist=True,parent=root)
                if not bundle:busy=False;return
                if action=='verify':
                    operation=lambda:'Read-only verification:\n'+recovery.summary(recovery.inspect_backup(bundle))
                else:
                    parent=filedialog.askdirectory(title='Choose PRIVATE offline parent for a NEW recovery rehearsal',mustexist=True,parent=root)
                    if not parent:busy=False;return
                    destination=recovery.new_destination(parent,'rehearsal')
                    if not messagebox.askyesno('Rehearse offline recovery?', 'Verify the backup and write copies ONLY to a new offline folder:\n'+str(destination)+'\n\nThis does not restore live WoW files. Source-map paths are never used as destinations.',parent=root):busy=False;return
                    def operation():
                        result=recovery.rehearse_backup(bundle,destination)
                        return ('Verified offline rehearsal: '+str(result['files'])+' file(s).\n'+str(destination)+
                            '\nNo live files restored. Mapping: '+result['mapping']+' (origin/path labels unverified). Keep output private.')
            def finished(message,error):
                nonlocal busy
                busy=False
                if error:messagebox.showerror('Private saved-data recovery',message,parent=root)
                else:messagebox.showinfo('Private saved-data recovery',message,parent=root)
            def work_recovery():
                try:message=operation();error=False
                except Exception:
                    message='Recovery action failed. Check save validity, backup integrity, access and disk space. Choose a NEW private destination outside WoW/helper folders. No live files were restored. An interrupted output may remain; verify before relying on it.';error=True
                root.after(0,lambda:finished(message,error))
            threading.Thread(target=work_recovery,daemon=True).start()
        except Exception:
            busy=False
            messagebox.showerror('Private saved-data recovery','Unable to start recovery action. Check the selected files and folder permissions. No live files restored.',parent=root)
    recovery_buttons=ttk.Frame(frame);recovery_buttons.pack(fill='x',pady=(8,0))
    ttk.Label(recovery_buttons,text='Private saved data:').pack(side='left')
    ttk.Button(recovery_buttons,text='Backup',command=lambda:recovery_action('backup')).pack(side='left',padx=5)
    ttk.Button(recovery_buttons,text='Verify backup',command=lambda:recovery_action('verify')).pack(side='left',padx=5)
    ttk.Button(recovery_buttons,text='Rehearse recovery',command=lambda:recovery_action('rehearse')).pack(side='left',padx=5)
    diagnostics=ttk.Frame(frame);diagnostics.pack(fill='x',pady=(8,0))
    ttk.Button(diagnostics,text='Check setup',command=check_setup).pack(side='left')
    ttk.Button(diagnostics,text='Sync progress',command=show_sync_progress).pack(side='left',padx=8)
    ttk.Button(diagnostics,text='Test cloud round trip',command=lambda:check_setup(True)).pack(side='left',padx=8)
    ttk.Button(diagnostics,text='Sync walkthrough',command=show_sync_walkthrough).pack(side='left',padx=8)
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
        print(sync_cycle(config,local));bridge.atomic(HOME/'state.json',local);return 0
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
