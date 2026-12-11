"""Optional advisory importer evidence. Never consulted for authority or pruning."""
import json,math
STATES={'applied','partial','no_change','rejected','pending','unknown'}
REASONS={'data_changed','data_partial','unchanged','handler_pending','stale_bridge','role_blocked','expired_request','unsupported_kind','already_handled','unobserved'}
KINDS={'request','status','news','news_remove','checklist','sync_helper','guild_invite','event_create','event_response'}
OFFICER={'status','news','news_remove','checklist','sync_helper'}
FIELDS={'id','signature','kind','at','state','reason','handled','next'}
def stamp(value,now):return type(value) in (int,float) and math.isfinite(value) and now-30*86400<=value<=now+300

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

def valid_record(r,now):
    if not isinstance(r,dict) or set(r)!=FIELDS:return False
    if any(not isinstance(r.get(k),str) for k in ('id','signature','kind','state','reason','next')):return False
    if not 0<len(r['id'])<=180 or not 0<len(r['signature'])<=80 or r['kind'] not in KINDS or type(r['handled']) is not bool or not stamp(r['at'],now):return False
    state,reason=r['state'],r['reason']
    if state not in STATES or reason not in REASONS:return False
    expected={'applied':'data_changed','partial':'data_partial','no_change':'unchanged','pending':'handler_pending'}
    if state in expected and reason!=expected[state]:return False
    if state=='rejected' and reason not in ('stale_bridge','role_blocked','expired_request'):return False
    if state=='unknown' and reason not in ('unsupported_kind','already_handled','unobserved'):return False
    if state in ('applied','no_change') and not r['handled'] or state in ('pending','partial') and r['handled']:return False
    return r['next']=={'guild_invite':'invite_manual','event_create':'calendar_manual','request':'fulfil_manual'}.get(r['kind'],'none')

def bounded(value):
    try:return len(json.dumps(value,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8'))<=48000
    except (ValueError,TypeError,UnicodeError):return False

def build_upload(gd,entries,feed_sequence,now):
    """Private fields are projected explicitly; source payloads never exported."""
    bundle=gd.db.get('importOutcomes');character=gd.db.get('syncHelperCharacter');saved=gd.db.get('syncHelperExported')
    if not isinstance(bundle,dict) or (type(bundle.get('v')) is not int or bundle.get('v')!=1) or not isinstance(character,str) or not stamp(saved,now):return None
    rows=bundle.get('rows');rows=list(rows.values()) if isinstance(rows,dict) else rows
    if not isinstance(rows,list) or len(rows)>200:return None
    wanted={(e['id'],signature(e),e['kind']) for e in entries};actions=[]
    for raw in rows:
        if not isinstance(raw,dict) or raw.get('guild')!=gd.key or raw.get('character')!=character:continue
        r={key:raw.get(key) for key in FIELDS}
        if valid_record(r,now) and (r['id'],r['signature'],r['kind']) in wanted and r['at']<=saved+300:actions.append(r)
    result={'v':1,'character':character,'guild':gd.key,'saved':saved,'feed_sequence':feed_sequence,'actions':actions}
    return result if bounded(result) else None

def accept(packet,helper_cfg,guild,entries,expected_feed,previous,now):
    """Return validated local-file observations, never an action completion."""
    payload=packet.get('payload');seq=packet.get('sequence')
    if not isinstance(payload,dict) or type(seq) is not int or seq<=0:return None
    if isinstance(previous,dict) and type(previous.get('upload_sequence')) is int and seq<=previous['upload_sequence']:return None
    x=payload.get('import_observations_v1');snap=payload.get('snapshot')
    if not isinstance(x,dict) or set(x)!={'v','character','guild','saved','feed_sequence','actions'} or (type(x.get('v')) is not int or x.get('v')!=1) or not bounded(x) or not isinstance(snap,dict):return None
    if not isinstance(x.get('character'),str) or x.get('character')!=snap.get('character') or x.get('character') not in helper_cfg.get('characters',[]):return None
    scope=x.get('guild')
    if not isinstance(scope,str) or scope!=snap.get('guild_key') or not (scope==guild or scope.startswith(guild+' - ')):return None
    if not stamp(x.get('saved'),now) or x.get('saved')!=snap.get('saved'):return None
    if type(expected_feed) is not int or type(x.get('feed_sequence')) is not int or x['feed_sequence']!=expected_feed or not expected_feed:return None
    actions=x.get('actions')
    if not isinstance(actions,list) or len(actions)>200 or any(not valid_record(r,now) or r['at']>x['saved']+300 for r in actions):return None
    caps=payload.get('capabilities');officer=helper_cfg.get('officer') is True and isinstance(caps,list) and 'officer' in caps
    expected={(e['id'],signature(dict(e,guild=guild)),e['kind']) for e in entries if e.get('kind') in KINDS}
    accepted=[];seen=set()
    for r in actions:
        key=(r['id'],r['signature'],r['kind'])
        if key in seen:return None
        seen.add(key)
        if key in expected and (r['kind'] not in OFFICER or officer):accepted.append(dict(r))
    return {'v':1,'upload_sequence':seq,'guild':scope,'character':x['character'],'saved':x['saved'],'received':now,'officer':helper_cfg.get('officer') is True,'actions':accepted}

def timeline_metadata(payload,local,cfg,now):
    """Sanitized loaded-file report; Lua cannot independently authenticate it."""
    own=local.get('import_observation_upload_v1');seq=local.get('upload_sequence');submitted=local.get('uploaded_at')
    if payload.get('enabled') is not True or not isinstance(own,dict) or type(own.get('v')) is not int or own['v']!=1 or type(seq) is not int or seq<=0 or not stamp(submitted,now):return None
    who=own.get('character');guild=own.get('guild')
    if not isinstance(who,str) or who not in cfg.get('characters',[]) or who not in (payload.get('characters') or []):return None
    if not isinstance(guild,str) or not (guild==cfg.get('guild') or guild.startswith(cfg.get('guild','')+' - ')) or not stamp(own.get('saved'),now):return None
    actions=own.get('actions')
    if not isinstance(actions,list) or len(actions)>200 or any(not valid_record(r,now) for r in actions):return None
    receipt=payload.get('import_receipts_v1');accepted={}
    if (isinstance(receipt,dict) and set(receipt)=={'v','upload_sequence','guild','character','saved','received','actions'}
        and type(receipt.get('v')) is int and receipt['v']==1 and type(receipt.get('upload_sequence')) is int and receipt['upload_sequence']==seq
        and receipt.get('guild')==guild and receipt.get('character')==who and receipt.get('saved')==own['saved']
        and stamp(receipt.get('received'),now) and now-receipt['received']<=86400 and bounded(receipt)):
        rows=receipt.get('actions')
        if isinstance(rows,list) and len(rows)<=200 and all(valid_record(r,now) for r in rows):
            expected={tuple(r[k] for k in sorted(FIELDS)) for r in actions};seen=set();valid=True
            for r in rows:
                key=tuple(r[k] for k in sorted(FIELDS))
                if key not in expected or key in seen:valid=False;break
                seen.add(key)
            if valid:accepted={key:receipt['received'] for key in seen}
    rows=[]
    for r in actions:
        if r['kind'] in OFFICER and payload.get('officer') is not True:continue
        row=dict(r);received=accepted.get(tuple(r[k] for k in sorted(FIELDS)))
        if received is not None:row['bot_received']=received
        rows.append(row)
    result={'v':1,'guild':guild,'character':who,'written':now,'upload_sequence':seq,'submitted':submitted,'actions':rows}
    return result if bounded(result) else None
