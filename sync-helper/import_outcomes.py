"""Read private local importer observations; no authority or delivery receipts."""
import math
STATES={'applied','partial','no_change','rejected','pending','unknown'}
REASONS={'data_changed','data_partial','unchanged','handler_pending','stale_bridge','role_blocked','expired_request','unsupported_kind','already_handled','unobserved'}
KINDS={'request','status','news','news_remove','checklist','sync_helper','guild_invite','event_create','event_response','unknown'}
NEXT={'invite_manual','calendar_manual','fulfil_manual','none'}
def signature(entry):
    if not isinstance(entry,dict):return None
    values={};total=0
    for key,value in entry.items():
        if not isinstance(key,str) or len(key.encode('utf-8'))>80:return None
        if key in ('bridge','bridgeIssued'):continue
        if isinstance(value,str) and len(value.encode('utf-8'))<=8000:
            raw=value.encode('utf-8');encoded=b's'+str(len(raw)).encode()+b':'+raw
        elif type(value) is bool:encoded=b'b1' if value else b'b0'
        elif type(value) in (int,float) and math.isfinite(value) and abs(value)<=1e15 and value%1==0:encoded=('n'+format(value,'.0f')).encode()
        else:return None
        rawkey=key.encode('utf-8');total+=len(rawkey)+len(encoded)
        if total>24000 or len(values)>=48:return None
        values[rawkey]=encoded
    raw=b';'.join(str(len(k)).encode()+b':'+k+str(len(v)).encode()+b':'+v for k,v in sorted(values.items()))
    a=b=0
    for byte in raw:a=(a*131+byte)%4294967296;b=(b*257+byte)%4294967296
    return str(a)+'-'+str(b)+'-'+str(len(raw))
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
