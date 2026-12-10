"""Read-only helper onboarding from existing diagnostics and stage observations.

The guide never invokes a probe, sync, reload, backup, network call or file write.
"""
from __future__ import annotations
import math
import time

CHECKS={'Connection','Addon','Character approval','Incoming cloud feed','Game export','Cloud round trip'}
DIAGNOSTIC_STATES={'PASS','FAIL','WAIT','NOT TESTED'}
STAGES={'Bot importer receipt','Saved importer outcomes','Incoming cloud feed','Local inbox staging','Saved game handling','Saved game export','Local upload','Bot receipt'}
STAGE_STATES={'VERIFIED','STAGED','IDLE','OBSERVED','PARTIAL','WAIT','UNKNOWN','DISABLED','WRITTEN','ACKNOWLEDGED','BLOCKED'}
TITLES=('Choose and check setup','Verify the cloud round trip','Save current game data','Inspect staging and game handling','Check receipt and review limits')
INSTRUCTIONS=(
    'Use Check setup in the main helper. Select the private shared helper folder and the Forever client folder. Approval must be current; this guide never changes your rank or helper grant.',
    'Use Test cloud round trip in the main helper only when you choose to send that probe. Then use Check setup and Refresh observations here. A signed feed or writable folder alone does not prove both cloud directions. OneDrive/Google Drive online and available-offline status must be checked in their own app.',
    'WoW writes saved data on /reload or logout. Inbound inbox changes load at login or /reload. Choose a safe moment yourself; this guide cannot force a reload or make running WoW reread files. An old saved export does not include later in-memory changes.',
    'Use Sync progress in the main helper for recorded stages. Staged data is not yet a game outcome. A handled queue ID may have been rejected or stale; it does not prove every request/revision was accepted.',
    'A local upload write is not cloud delivery. A signed bot receipt acknowledges a recorded upload sequence, not each Discord message edit or current game state. Backup, Verify backup and Rehearse recovery are separate explicit controls; this guide never runs them.',
)


def _stamp(value, now):
    return value if type(value) in (int,float) and 0<value<=now+300 and math.isfinite(value) else None


def sanitize(observations, now=None):
    """Keep only fixed labels/statuses, timestamps and an opaque context token."""
    now=time.time() if now is None else now
    result={'context':None,'observed_at':None,'diagnostics':{},'stages':{}}
    if not isinstance(observations,dict):return result
    token=observations.get('context_token')
    if isinstance(token,str) and len(token)==64 and all(c in '0123456789abcdef' for c in token):result['context']=token
    result['observed_at']=_stamp(observations.get('observed_at'),now)
    for key,field,names,states in [('diagnostics','check',CHECKS,DIAGNOSTIC_STATES),('stages','stage',STAGES,STAGE_STATES)]:
        rows=observations.get(key)
        if not isinstance(rows,list):continue
        for row in rows[:64]:
            if not isinstance(row,dict):continue
            name=row.get(field);status=row.get('status')
            if not isinstance(name,str) or name not in names:continue
            status=status if isinstance(status,str) and status in states else 'UNKNOWN'
            at=_stamp(row.get('at'),now)
            value={'status':status,'at':at,'age_seconds':max(0,int(now-at)) if at is not None else None}
            prior=result[key].get(name)
            if prior is not None and prior!=value:value={'status':'UNKNOWN','at':None,'age_seconds':None}
            result[key][name]=value
    return result


def guide_steps(observations, now=None):
    now=time.time() if now is None else now
    data=sanitize(observations,now)
    steps=[{'id':name,'title':TITLES[i],'instruction':INSTRUCTIONS[i],'status':'UNKNOWN','observation':'No bound recorded observation is available. Use the named main-helper control, then refresh.'}
        for i,name in enumerate(('setup','cloud','save','handling','receipt'))]
    if data['context'] is None or data['observed_at'] is None:return steps,data
    diagnostics=data['diagnostics'];stages=data['stages']
    def diag(name):return diagnostics.get(name,{}).get('status','UNKNOWN')
    def stage(name):return stages.get(name,{}).get('status','UNKNOWN')
    def age(name):
        value=stages.get(name,{}).get('age_seconds')
        return str(value)+'s old' if value is not None else 'observation time unavailable'
    setup=[diag(name) for name in ('Connection','Addon','Character approval')]
    steps[0].update(status='FAIL' if 'FAIL' in setup else 'OBSERVED' if all(v=='PASS' for v in setup) else 'WAIT' if 'WAIT' in setup else 'UNKNOWN',
        observation='Connection: '+setup[0]+'; installed addon: '+setup[1]+'; character approval: '+setup[2]+'. This is recorded setup evidence, not a live cloud-service status.')
    cloud=diag('Cloud round trip')
    steps[1].update(status='OBSERVED' if cloud=='PASS' else cloud if cloud in ('WAIT','FAIL') else 'UNKNOWN',
        observation='Matching signed probe acknowledgement was observed for this test. Provider online/offline and future delivery remain unverified.' if cloud=='PASS' else
        'No verified matching round-trip acknowledgement is available here. The guide has not sent a probe.')
    export=stages.get('Saved game export',{})
    export_ok=export.get('status')=='OBSERVED' and export.get('at') is not None
    steps[2].update(status='OBSERVED' if export_ok else 'WAIT' if export.get('status')=='WAIT' else 'UNKNOWN',
        observation='Approved saved export: '+stage('Saved game export')+'; '+age('Saved game export')+'. Later game-memory changes are unknown.')
    handling=stages.get('Saved game handling',{})
    state='DISABLED' if stage('Local inbox staging')=='DISABLED' else 'OBSERVED' if handling.get('status')=='OBSERVED' and handling.get('at') is not None else 'IDLE' if handling.get('status')=='IDLE' else 'WAIT' if handling.get('status') in ('PARTIAL','WAIT') else 'UNKNOWN'
    steps[3].update(status=state,observation='Local staging: '+stage('Local inbox staging')+'; game handling: '+stage('Saved game handling')+' ('+age('Saved game handling')+'). Handling is not acceptance or end-to-end proof.')
    feed=stages.get('Incoming cloud feed',{});receipt=stages.get('Bot receipt',{})
    receipt_ok=feed.get('status')=='VERIFIED' and feed.get('at') is not None and receipt.get('status')=='ACKNOWLEDGED' and receipt.get('at') is not None
    steps[4].update(status='OBSERVED' if receipt_ok else 'WAIT' if receipt.get('status')=='WAIT' else 'UNKNOWN',
        observation='Local upload: '+stage('Local upload')+'; signed bot receipt: '+('ACKNOWLEDGED' if receipt_ok else 'not currently verified')+' ('+age('Bot receipt')+'). Individual Discord edits remain unconfirmed.')
    return steps,data


class WalkthroughWindow:
    def __init__(self,parent,tk,ttk,observe,is_busy):
        self.observe=observe;self.is_busy=is_busy;self.index=0;self.context=None;self.visible=True
        self.window=tk.Toplevel(parent);self.window.title('Sync walkthrough - recorded observations');self.window.geometry('650x690');self.window.minsize(600,650);self.window.transient(parent)
        self.window.protocol('WM_DELETE_WINDOW',self.dismiss)
        frame=ttk.Frame(self.window,padding=18);frame.pack(fill='both',expand=True)
        ttk.Label(frame,text='Follow the real sync controls',font=('Segoe UI',14,'bold')).pack(anchor='w')
        ttk.Label(frame,text='Read-only guidance. Nothing here starts syncing, sends a probe, writes files or reloads WoW.',wraplength=600).pack(anchor='w',pady=(6,12))
        self.rows=[]
        for title in TITLES:
            row=ttk.Label(frame,text=title,wraplength=590);row.pack(anchor='w',pady=3);self.rows.append(row)
        self.heading=tk.StringVar();self.body=tk.StringVar();self.observation=tk.StringVar();self.feedback=tk.StringVar()
        ttk.Label(frame,textvariable=self.heading,font=('Segoe UI',12,'bold'),wraplength=590).pack(anchor='w',pady=(18,6))
        ttk.Label(frame,textvariable=self.body,wraplength=590).pack(anchor='w',pady=5)
        ttk.Label(frame,textvariable=self.observation,wraplength=590).pack(anchor='w',pady=8)
        self.reviewed=tk.BooleanVar(value=False)
        self.review=ttk.Checkbutton(frame,text='I reviewed the limits (not end-to-end sync proof)',variable=self.reviewed,command=self.acknowledge);self.review.pack(anchor='w',pady=(12,4))
        ttk.Label(frame,textvariable=self.feedback,wraplength=590).pack(anchor='w',pady=4)
        buttons=ttk.Frame(frame);buttons.pack(fill='x',pady=(16,0))
        self.back=ttk.Button(buttons,text='Back',command=lambda:self.move(-1));self.back.pack(side='left')
        self.next=ttk.Button(buttons,text='Next',command=lambda:self.move(1));self.next.pack(side='left',padx=6)
        self.refresh_button=ttk.Button(buttons,text='Refresh observations',command=self.refresh);self.refresh_button.pack(side='left',padx=6)
        self.close=ttk.Button(buttons,text='Close guide',command=self.dismiss);self.close.pack(side='right')
        self.steps=[]
        self.refresh()

    def render(self):
        for i,(widget,step) in enumerate(zip(self.rows,self.steps)):
            widget.configure(text=str(i+1)+'. '+step['title']+' ['+step['status']+']')
        step=self.steps[self.index]
        self.heading.set('Step '+str(self.index+1)+' of '+str(len(self.steps))+': '+step['title'])
        self.body.set(step['instruction']);self.observation.set(step['observation'])
        self.back.state(['disabled'] if self.index==0 else ['!disabled'])
        self.next.state(['disabled'] if self.index==len(self.steps)-1 else ['!disabled'])

    def refresh(self):
        if not self.visible:return
        if self.is_busy():
            self.steps,_=guide_steps(None)
            for step in self.steps:step.update(status='WAIT',observation='A sync/recovery worker is busy. Recorded reads are paused; wait, then Refresh observations.')
            self.context=None;self.reviewed.set(False);self.feedback.set('Busy: previous observations are not shown as current.');self.render();return
        try:steps,data=guide_steps(self.observe())
        except Exception:
            steps,data=guide_steps(None);self.feedback.set('Could not read recorded observations. Use Check setup; no successful sync is assumed.')
        else:self.feedback.set('Missing observations remain unknown. Labels describe records, not live end-to-end health.')
        if data['context']!=self.context:self.reviewed.set(False)
        self.context=data['context'];self.steps=steps;self.render()

    def move(self,delta):
        if not self.visible:return
        self.index=max(0,min(len(TITLES)-1,self.index+delta));self.render()

    def acknowledge(self):
        if not self.visible or self.is_busy():
            self.reviewed.set(False);self.feedback.set('Wait until the current worker finishes. No sync proof was recorded.');return
        prior=self.context;self.refresh()
        if self.context is None or self.context!=prior:
            self.reviewed.set(False);self.feedback.set('Connection context changed or is unknown. Refresh and review it again.');return
        self.feedback.set('Instruction review only. This does not prove every Discord message or game action synchronized.' if self.reviewed.get() else 'Instruction review cleared; recorded statuses are unchanged.')

    def dismiss(self):
        self.visible=False;self.context=None;self.reviewed.set(False);self.steps=[];self.window.withdraw()


def show(parent,observe,is_busy):
    import tkinter as tk
    from tkinter import ttk
    guide=getattr(parent,'_epu_sync_walkthrough',None)
    if guide is None or not guide.window.winfo_exists():
        guide=WalkthroughWindow(parent,tk,ttk,observe,is_busy);parent._epu_sync_walkthrough=guide
    else:
        guide.observe=observe;guide.is_busy=is_busy;guide.visible=True;guide.index=0;guide.reviewed.set(False);guide.window.deiconify();guide.refresh()
    return guide
