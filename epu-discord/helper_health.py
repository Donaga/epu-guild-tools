"""Optional connection-scoped helper observations, never online/import proof.

Versioned signed sidecar; default off. Existing bridge payloads are unchanged.
"""
import hashlib
import json
import math
from pathlib import Path
import re
import time
import shared_bridge as bridge

FILENAME = 'helper-health-v1.json'
DIRECTION = 'helper-health-v1'
SETTINGS = 'health-report-settings.json'
MAX_BYTES = 4096
MAX_AGE = 1800
INTERVAL = 300
OBSERVATIONS = ('feed_at', 'upload_at', 'game_save_at')


def scope_key(config):
    fields = {k:config[k] for k in ('helper','guild','secret','characters')}
    if (any(not isinstance(fields[k],str) or not 0<len(fields[k])<=1024 for k in ('helper','guild','secret'))
            or len(fields['secret'])<32 or not isinstance(fields['characters'],list)
            or not 0<len(fields['characters'])<=100
            or any(not isinstance(c,str) or not 0<len(c)<=128 for c in fields['characters'])):
        raise ValueError('Invalid health report connection scope')
    fields['characters']=sorted(set(fields['characters']))
    return hashlib.sha256(bridge.canonical(fields)).hexdigest()


def settings(home):
    try:
        path=Path(home)/SETTINGS
        if path.stat().st_size>65536:return {}
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        if (not isinstance(data,dict) or type(data.get('schema')) is not int or data['schema']!=1
                or not isinstance(data.get('connections'),dict) or len(data['connections'])>100):return {}
        return {k:v for k,v in data['connections'].items() if isinstance(k,str) and re.fullmatch('[0-9a-f]{64}',k) and type(v) is bool}
    except (OSError,ValueError,RecursionError):return {}


def enabled(home,config):
    try:return settings(home).get(scope_key(config)) is True
    except (ValueError,KeyError,TypeError):return False


def set_enabled(home,config,value):
    if type(value) is not bool:raise ValueError('Explicit boolean consent required')
    key=scope_key(config);choices=settings(home)
    if key not in choices and len(choices)>=100:raise ValueError('Local consent limit reached')
    choices[key]=value
    bridge.atomic(Path(home)/SETTINGS,dict(schema=1,connections=choices))


def stamp(value,now):
    return int(value) if type(value) in (int,float) and 0<value<=now and math.isfinite(value) else None


def version(value):
    return value if isinstance(value,str) and len(value)<=32 and re.fullmatch(r'\d+\.\d+\.\d+',value) else None


def validate(packet,scope,now):
    issued=stamp(packet.get('issued'),now)
    if issued is None or now-issued>MAX_AGE or type(packet.get('sequence')) is not int or not 0<packet['sequence']<2**63:return None
    payload=packet.get('payload')
    if not isinstance(payload,dict) or type(payload.get('schema')) is not int or payload['schema']!=1 or payload.get('scope')!=scope:return None
    if payload.get('enabled') is False:
        return payload if set(payload)=={'schema','scope','enabled'} else None
    if payload.get('enabled') is not True or set(payload)!={'schema','scope','enabled','helper_version','observations'}:return None
    if payload['helper_version'] is not None and version(payload['helper_version']) is None:return None
    observations=payload['observations']
    if not isinstance(observations,dict) or set(observations)!=set(OBSERVATIONS):return None
    if any(value is not None and (type(value) is not int or stamp(value,issued)!=value) for value in observations.values()):return None
    return payload


def _packet(config,folder):
    path=Path(folder)/FILENAME
    if path.stat().st_size>MAX_BYTES:raise ValueError('Health observation too large')
    return bridge.verify(path,config['helper'],config['guild'],DIRECTION,config['secret'])


def _write(config,local,payload,now):
    key=scope_key(config);previous=local.get('health_report_v1')
    previous=previous if isinstance(previous,dict) else {}
    prior_sequence=previous.get('sequence') if previous.get('scope')==key else None
    sequence=max(int(now*1000),prior_sequence+1 if type(prior_sequence) is int and prior_sequence>0 else 1)
    try:
        existing=_packet(config,config['folder'])
        if validate(existing,key,now) is not None:sequence=max(sequence,existing['sequence']+1)
    except (OSError,ValueError,TypeError,KeyError,RecursionError):pass
    packet=bridge.envelope(config['helper'],config['guild'],DIRECTION,payload,config['secret'],sequence)
    if len(bridge.canonical(packet))>MAX_BYTES:raise ValueError('Health observation too large')
    bridge.atomic(Path(config['folder'])/FILENAME,packet)
    local['health_report_v1']=dict(scope=key,sequence=sequence,issued=now,version=payload.get('helper_version'))
    return True


def publish(config,local,running_version,consent=False):
    if consent is not True:return False  # No shared-folder read or write by default.
    now=time.time();key=scope_key(config);previous=local.get('health_report_v1')
    previous=previous if isinstance(previous,dict) else {}
    if previous.get('scope')==key and previous.get('version')==version(running_version) and stamp(previous.get('issued'),now) is not None and now-previous['issued']<INTERVAL:return False
    folder=Path(config['folder'])
    feed=bridge.verify(folder/'to-game.json',config['helper'],config['guild'],'feed',config['secret'])
    payload=feed.get('payload')
    if (not isinstance(payload,dict) or payload.get('enabled') is not True
            or not isinstance(payload.get('characters'),list)
            or any(not isinstance(c,str) for c in payload['characters'])
            or not set(config['characters']).intersection(payload['characters'])):return False
    observations=dict(feed_at=stamp(feed['issued'],now),upload_at=None,game_save_at=None)
    try:
        upload=bridge.verify(folder/'to-bot.json',config['helper'],config['guild'],'upload',config['secret'])
        snapshot=upload['payload']['snapshot']
        if isinstance(snapshot,dict) and snapshot.get('character') in set(config['characters']).intersection(payload['characters']) and bridge.guild_matches(snapshot.get('guild_key'),config['guild']):
            observations.update(upload_at=stamp(upload['issued'],now),game_save_at=stamp(snapshot.get('saved'),now))
    except (OSError,ValueError,TypeError,KeyError,RecursionError):pass
    return _write(config,local,dict(schema=1,scope=key,enabled=True,helper_version=version(running_version),observations=observations),now)


def withdraw(config,local):
    return _write(config,local,dict(schema=1,scope=scope_key(config),enabled=False),time.time())


def read_report(guild,helper,entry,now=None):
    """Read-only organizer consumer; invalid, expired or revoked evidence is unknown."""
    if entry.get('enabled',True) is not True:return None
    now=time.time() if now is None else now
    config=dict(helper=helper,guild=guild,secret=entry.get('secret'),characters=entry.get('characters'))
    try:key=scope_key(config)
    except (ValueError,KeyError,TypeError):return None
    found=[]
    for folder in entry.get('folders',[]):
        try:
            packet=_packet(config,folder);payload=validate(packet,key,now)
            if payload is not None:found.append((packet,payload))
        except (OSError,ValueError,TypeError,KeyError,RecursionError):continue
    if not found:return None
    highest=max(packet['sequence'] for packet,payload in found)
    latest=[(packet,payload) for packet,payload in found if packet['sequence']==highest]
    # Provider enumeration is not authority. Equal-sequence withdrawal always
    # suppresses an enabled copy; divergent enabled copies stay unknown.
    if any(not payload['enabled'] for packet,payload in latest):return dict(status='WITHDRAWN')
    if len({bridge.canonical(packet) for packet,payload in latest})!=1:return None
    packet,payload=latest[0]
    return dict(status='HELPER_REPORTED',version=payload['helper_version'],observed_at=packet['issued'],
                age=int(now-packet['issued']),observations=dict(payload['observations']))
