"""Private timeline uses actual loaded data, not live disk or completion claims."""
from simcore import *
from pathlib import Path
import sys,tempfile,json,copy
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'epu-discord'),str(Path(__file__).resolve().parents[1]/'sync-helper')]
import epu_core as core,import_evidence as evidence
A=Client('Chris Baker');clients[A.name]=A;tick(2)
A.ex("__ns.G().bank.Bank={v=__now,money=0,items={[2589]=20},seen={[2589]=true}};EPUGuildInbox={{id='TIMELINE',kind='request',who='Tyler Baker',item=2589,qty=2,t=__now}};__ns.ProcessInbox();__reloads=0;__sends=0;ReloadUI=function() __reloads=__reloads+1 end;SendChatMessage=function() __sends=__sends+1 end")
check('local importer observation appears without a helper receipt',A.ev('#__ns.SyncTimelineRows()')==1 and A.ev('__ns.SyncTimelineRows()[1].state')=='applied' and A.ev('__ns.SyncTimelineRows()[1].submitted') is None)
A.ex('''__timelineFonts={};local factory=CreateFrame;CreateFrame=function(kind,name,parent,template) local f=factory(kind,name,parent,template);if name=='EPUGuildSyncTimeline' then local font=f.CreateFontString;f.CreateFontString=function(self,...) local out=font(self,...);__timelineFonts[#__timelineFonts+1]=out;return out end end;return f end;SlashCmdList.EPUGUILD('timeline')''')
check('actual slash opens independent timeline frame',A.ev('__ns.SyncTimelineWindow:IsShown()'))
check('actual window distinguishes unknown external stages','helper submission unknown' in A.ev('__timelineFonts[4]:GetText()') and 'Discord delivery: unknown' in A.ev('__timelineFonts[4]:GetText()'))
A.ex("__row=__ns.db.importOutcomes.rows[1];__report={};for k,v in pairs(__row) do if k~='guild' and k~='character' then __report[k]=v end end;__report.bot_received=__now;EPUGuildInboxDrop={v=1,entries={},importEvidence={v=1,guild=__ns.GuildKey(),character=__ns.me,written=__now,submitted=__now,upload_sequence=123,actions={__report}}}")
check('loaded exact companion report separates submission and bot observation',A.ev('__ns.SyncTimelineRows()[1].submitted==__now and __ns.SyncTimelineRows()[1].bot_received==__now'))
A.ex('__original=__ns.Deserialize(__ns.Serialize(EPUGuildInboxDrop));EPUGuildInboxDrop.importEvidence.actions[1].state="no_change";EPUGuildInboxDrop.importEvidence.actions[1].reason="unchanged"')
check('changed observation revision cannot attach an older bot report',A.ev('__ns.SyncTimelineRows()[1].bot_received') is None)
A.ex('EPUGuildInboxDrop=__ns.Deserialize(__ns.Serialize(__original));EPUGuildInboxDrop.importEvidence.character="Tyler Baker"')
check('other character report cannot attach to local history',A.ev('__ns.SyncTimelineRows()[1].submitted') is None)
A.ex('EPUGuildInboxDrop=__ns.Deserialize(__ns.Serialize(__original));EPUGuildInboxDrop.importEvidence.guild="OTHER"')
check('other guild report cannot attach to local history',A.ev('__ns.SyncTimelineRows()[1].submitted') is None)
A.ex('EPUGuildInboxDrop=__ns.Deserialize(__ns.Serialize(__original));EPUGuildInboxDrop.importEvidence.actions[1].bot_received=__now+301')
check('future report timestamp cannot imply a bot observation',A.ev('__ns.SyncTimelineRows()[1].bot_received') is None)
A.ex('EPUGuildInboxDrop=__ns.Deserialize(__ns.Serialize(__original));EPUGuildInboxDrop.importEvidence.note="PRIVATE"')
check('unknown private metadata fields fail closed',A.ev('__ns.SyncTimelineRows()[1].submitted') is None)
A.ex('EPUGuildInboxDrop=__ns.Deserialize(__ns.Serialize(__original));__secret={};issecretvalue=function(v) return v==__secret end;EPUGuildInboxDrop.importEvidence.actions[1].bot_received=__secret;__rows=__ns.SyncTimelineRows();issecretvalue=nil')
check('secret report fields cannot crash or become visible',A.ev('__rows[1].bot_received') is None)
A.ex('EPUGuildInboxDrop=__original;__trusted=__ns.IsTrusted;__helper=__ns.IsSyncHelper;__ns.IsTrusted=function() return false end;__ns.IsSyncHelper=function() return false end')
check('ordinary member cannot browse officer/helper private evidence',A.ev('#__ns.SyncTimelineRows()')==0)
A.ex('__ns.IsTrusted=__trusted;__ns.IsSyncHelper=__helper;for i=1,220 do local r={};for k,v in pairs(__row) do r[k]=v end;r.at=__now-i;r.id="PAGE"..i;__ns.db.importOutcomes.rows[i]=r end;__ns.OpenSyncTimeline()')
check('timeline row scan is bounded',A.ev('#__ns.SyncTimelineRows()')==200)
A.ex("__buttons={};for _,f in ipairs(__frames) do if f:GetParent()==__ns.SyncTimelineWindow and f:GetScript('OnClick') then __buttons[f:GetText()]=f end end;__pool=#__frames;for i=1,50 do __buttons.Next:Click();__buttons.Previous:Click() end;__buttons['Refresh loaded data']:Click()")
check('actual navigation callbacks reuse a fixed frame pool',A.ev('#__frames==__pool and __buttons.Next~=nil and __buttons.Previous~=nil'))
A.ex("__ns.IsTrusted=function() return false end;__ns.IsSyncHelper=function() return false end;__buttons['Refresh loaded data']:Click()")
check('actual refresh clears private row text after permission loss',A.ev('__timelineFonts[4]:GetText()==""'))
A.ex('__ns.IsTrusted=__trusted;__ns.IsSyncHelper=__helper')
A.ex("__ns.OpenSyncTimeline();__ns.IsTrusted=function() return false end;__ns.IsSyncHelper=function() return false end;__ns.Changed()")
tick(1)
check('debounced data change redacts an open timeline after helper revocation',A.ev('__timelineFonts[4]:GetText()==""'))
A.ex('__ns.IsTrusted=__trusted;__ns.IsSyncHelper=__helper')
check('timeline never reloads or sends game messages',A.ev('__reloads==0 and __sends==0'))
now=int(A.ev('__now'));entry={'id':'META','kind':'request','guild':'E Pluribus Unum','item':2589}
r={'id':'META','signature':evidence.signature(entry),'kind':'request','at':now,'state':'applied','reason':'data_changed','handled':True,'next':'fulfil_manual'}
own={'v':1,'guild':'E Pluribus Unum','character':'Chris Baker','saved':now,'feed_sequence':7,'actions':[r]}
local={'upload_sequence':12,'uploaded_at':now,'import_observation_upload_v1':own}
payload={'enabled':True,'characters':['Chris Baker'],'officer':False,'import_receipts_v1':{'v':1,'guild':own['guild'],'character':own['character'],'saved':now,'received':now,'upload_sequence':12,'actions':[r]}}
cfg={'guild':own['guild'],'characters':['Chris Baker']}
meta=evidence.timeline_metadata(payload,local,cfg,now)
check('carrier includes only validated fixed observations',meta['actions'][0]['bot_received']==now and 'PRIVATE' not in str(meta))
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'Inbox.lua';path.write_text(core.inbox_drop_text([],import_evidence=meta),encoding='utf-8')
 check('carrier remains top-level metadata rather than an action',core.parse_saved_variables(path.read_text())['EPUGuildInboxDrop']['entries']=={})
 A.ex('EPUGuildInboxDrop=nil');path.write_text(core.inbox_drop_text([],import_evidence=meta),encoding='utf-8')
 check('writing changed inbox on disk cannot change running addon memory',A.ev('EPUGuildInboxDrop') is None)
 A.ex('dofile('+json.dumps(str(path).replace('\\','/'))+')')
 check('explicit simulated startup loads sanitized companion metadata',A.ev('EPUGuildInboxDrop.importEvidence.v')==1)
changed=copy.deepcopy(payload);changed['import_receipts_v1']['actions'][0]['state']='invited'
check('invalid receipt never becomes a bot observation in carrier','bot_received' not in evidence.timeline_metadata(changed,local,cfg,now)['actions'][0])
check('missing old-helper submission stays unknown',evidence.timeline_metadata(payload,{},cfg,now) is None)
check('disabled connection produces no new carrier',evidence.timeline_metadata(dict(payload,enabled=False),local,cfg,now) is None)
A.ex("__ns.db.importOutcomes={v=2,rows={{future='PRIVATE FUTURE'}},future='PRESERVE'};__future=__ns.Canonical(__ns.db.importOutcomes);EPUGuildInboxDrop=nil;EPUGuildInbox={{id='FUTURE',kind='request',who='Tyler Baker',item=2589,qty=1,t=__now}};__ns.ProcessInbox()")
check('future observation schema is preserved byte-for-byte',A.ev('__future==__ns.Canonical(__ns.db.importOutcomes)'))
check('unavailable future recorder never blocks original inbox action',A.ev('__ns.G().requests["d-FUTURE"]~=nil and __ns.db.inboxDone.FUTURE~=nil'))
check('future observations remain unknown in current timeline',A.ev('#__ns.SyncTimelineRows()')==0)
check('timeline tests generate no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(bool(check.failed))
