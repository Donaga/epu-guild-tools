"""Read private local importer observations; no authority or delivery receipts."""
import math
STATES={'applied','partial','no_change','rejected','pending','unknown'}
REASONS={'data_changed','data_partial','unchanged','handler_pending','stale_bridge','role_blocked','expired_request','unsupported_kind','already_handled','unobserved'}
KINDS={'request','status','news','news_remove','checklist','sync_helper','guild_invite','event_create','event_response','unknown'}
NEXT={'invite_manual','calendar_manual','fulfil_manual','none'}
from import_evidence import signature
def summarize(exports,entries,now):
    """Exact local scope+payload correlation, with fixed aggregate public labels."""
    records={};ambiguous=set()
    for gd in exports:
        db=gd.db;bundle=db.get('importOutcomes')
        if not isinstance(bundle,dict) or bundle.get('v')!=1:continue
        rows=bundle.get('rows')
        rows=list(rows.values()) if isinstance(rows,dict) else rows
        if not isinstance(rows,list) or len(rows)>200:continue
        character=db.get('syncHelperCharacter')
        for r in rows:
            if not isinstance(r,dict) or r.get('guild')!=gd.key or r.get('character')!=character:continue
            at=r.get('at');state=r.get('state');reason=r.get('reason')
            if type(at) not in (int,float) or not math.isfinite(at) or not now-30*86400<=at<=now+300:continue
            if not isinstance(state,str) or state not in STATES or not isinstance(reason,str) or reason not in REASONS:continue
            if not isinstance(r.get('kind'),str) or r['kind'] not in KINDS or not isinstance(r.get('next'),str) or r['next'] not in NEXT or type(r.get('handled')) is not bool:continue
            expected={'applied':'data_changed','partial':'data_partial','no_change':'unchanged','pending':'handler_pending'}
            if state in expected and reason!=expected[state]:continue
            if state=='rejected' and reason not in ('stale_bridge','role_blocked','expired_request'):continue
            if state=='unknown' and reason not in ('unsupported_kind','already_handled','unobserved'):continue
            if state in ('applied','no_change') and not r['handled']:continue
            if state in ('pending','partial') and r['handled']:continue
            expected_next={'guild_invite':'invite_manual','event_create':'calendar_manual','request':'fulfil_manual'}.get(r['kind'],'none')
            if r['next']!=expected_next:continue
            ident=r.get('id');digest=r.get('signature')
            if not isinstance(ident,str) or len(ident)>180 or not isinstance(digest,str) or len(digest)>80:continue
            key=(ident,digest);value=(state,reason,r['next'],r['kind'])
            if key in records and records[key]!=value:ambiguous.add(key)
            records[key]=value
    counts={key:0 for key in STATES};manual=0;seen=0
    for e in entries:
        digest=signature(e);key=(e['id'],digest)
        value=records.get(key)
        if value is None or key in ambiguous or value[3]!=e['kind']:counts['unknown']+=1;continue
        state,_,next_step,_=value;counts[state]+=1;seen+=1
        if next_step!='none' and state=='applied':manual+=1
    status='IDLE' if not entries else 'BLOCKED' if counts['rejected'] else 'PARTIAL' if counts['pending'] or counts['partial'] or seen and counts['unknown'] else 'OBSERVED' if seen else 'UNKNOWN'
    detail='Saved importer evidence: '+', '.join(str(counts[k])+' '+k.replace('_',' ') for k in ('applied','no_change','rejected','pending','partial','unknown'))+'. '
    detail+=str(manual)+' applied data change(s) still identify a manual next step. Application means an observed EPU record change only; never proof of mail, guild invitations, native calendar publication or Discord delivery. Later running-game changes are unknown.'
    return status,detail

def receipt_summary(payload,local,cfg,now):
    """A signed bot feed attests receipt of volunteer-local observations only."""
    from import_evidence import valid_record,bounded,stamp
    unknown=('UNKNOWN','No matching signed per-action importer observation receipt for this upload. Older bot/helper versions and missing evidence stay unknown; no external action completion is implied.')
    receipt=payload.get('import_receipts_v1');own=local.get('import_observation_upload_v1');seq=local.get('upload_sequence')
    if payload.get('enabled') is not True:return unknown
    if not isinstance(receipt,dict) or set(receipt)!={'v','upload_sequence','guild','character','saved','received','actions'} or (type(receipt.get('v')) is not int or receipt.get('v')!=1) or not bounded(receipt):return unknown
    if not isinstance(own,dict) or (type(own.get('v')) is not int or own.get('v')!=1) or type(seq) is not int or type(receipt.get('upload_sequence')) is not int or receipt.get('upload_sequence')!=seq:return unknown
    character=receipt.get('character');guild=receipt.get('guild')
    if not isinstance(character,str) or character not in cfg.get('characters',[]) or character not in (payload.get('characters') or []) or character!=own.get('character'):return unknown
    if not isinstance(guild,str) or guild!=own.get('guild') or not (guild==cfg.get('guild') or guild.startswith(cfg.get('guild','')+' - ')):return unknown
    if not stamp(receipt.get('received'),now) or now-receipt['received']>86400 or not stamp(receipt.get('saved'),now) or receipt.get('saved')!=own.get('saved'):return unknown
    expected=own.get('actions');rows=receipt.get('actions')
    if not isinstance(expected,list) or len(expected)>200 or not isinstance(rows,list) or len(rows)>200:return unknown
    if any(not valid_record(r,now) for r in expected+rows):return unknown
    expected={tuple(r[k] for k in ('id','signature','kind','at','state','reason','handled','next')) for r in expected}
    observed=set()
    for r in rows:
        key=tuple(r[k] for k in ('id','signature','kind','at','state','reason','handled','next'))
        if key not in expected or key in observed:return unknown
        observed.add(key)
    counts={s:sum(r['state']==s for r in rows) for s in STATES}
    detail='Signed bot receipt of volunteer-local observations: '+', '.join(str(counts[k])+' '+k.replace('_',' ') for k in ('applied','no_change','rejected','pending','partial','unknown'))+'. '
    detail+=str(len(expected)-len(observed))+' submitted observation(s) lack this per-action receipt. The signature proves the configured connection, not a tamper-proof game result or physical mail, invite, native calendar or Discord-message delivery.'
    return ('IDLE' if not expected else 'PARTIAL' if len(observed)<len(expected) else 'ACKNOWLEDGED'),detail
