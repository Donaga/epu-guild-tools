"""E09 synthetic signed roundtrip, consent isolation and privacy; no live sources."""
import copy
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'epu-discord'),str(ROOT/'sync-helper')]
import shared_bridge as bridge
import helper_health as health
import helper_fleet as fleet
import helper

failed=0
def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok
NOW=1800000000
with tempfile.TemporaryDirectory(prefix='epu-health-') as directory, patch.object(bridge.time,'time',return_value=NOW):
    root=Path(directory);home=root/'home';folders=[root/'one',root/'two',root/'delayed']
    for folder in folders:folder.mkdir()
    cfg=dict(helper='PRIVATE_HELPER',guild='PRIVATE_GUILD',secret='PRIVATE_SECRET_'*5,characters=['PRIVATE_CHARACTER'],folder=str(folders[0]))
    other=dict(cfg,helper='PRIVATE_OTHER',secret='PRIVATE_SECOND_SECRET_'*4,folder=str(folders[1]))
    organizer=dict(guild_key=cfg['guild'],sync_helpers={cfg['helper']:dict(enabled=True,secret=cfg['secret'],characters=cfg['characters'],folders=[str(folders[0]),str(folders[2])]),other['helper']:dict(enabled=True,secret=other['secret'],characters=other['characters'],folders=[str(folders[1])])})
    def seed(config):
        folder=Path(config['folder'])
        bridge.atomic(folder/'to-game.json',bridge.envelope(config['helper'],config['guild'],'feed',dict(enabled=True,characters=config['characters'],entries=[]),config['secret'],10))
        snap=dict(character=config['characters'][0],guild_key=config['guild'],saved=NOW-90,game={'note':'PRIVATE_NOTE','location':'PRIVATE_LOCATION'},itemNames={},itemClass={})
        bridge.atomic(folder/'to-bot.json',bridge.envelope(config['helper'],config['guild'],'upload',dict(snapshot=snap,acked=[]),config['secret'],11))
    seed(cfg);seed(other)
    with patch.object(bridge,'verify',side_effect=AssertionError('shared files must not be read')):
        check('default-off publication does not read or write provider folder',health.publish({}, {}, '0.44.0') is False)
    check('absent consent remains off for both independent connections',not health.enabled(home,cfg) and not health.enabled(home,other))
    for label,data in [('wrong-schema',{'schema':True,'connections':{health.scope_key(cfg):True}}),('string-consent',{'schema':1,'connections':{health.scope_key(cfg):'true'}}),('unknown-schema',{'schema':2,'connections':{health.scope_key(cfg):True}})]:
        bridge.atomic(home/health.SETTINGS,data)
        check('malformed preference never opts in '+label,not health.enabled(home,cfg))
    (home/health.SETTINGS).write_text('['*1500+'0'+']'*1500)
    check('deep malformed local preference cannot enable or interrupt syncing',not health.enabled(home,cfg))
    health.set_enabled(home,cfg,True)
    check('explicit consent is private and connection-specific',health.enabled(home,cfg) and not health.enabled(home,other) and 'PRIVATE_' not in (home/health.SETTINGS).read_text())
    check('key rotation and scope change require fresh opt-in',not health.enabled(home,dict(cfg,secret='NEW_PRIVATE_KEY_'*5)) and not health.enabled(home,dict(cfg,characters=['PRIVATE_NEW_CHARACTER'])))
    local={}
    with patch.object(helper,'HOME',home),patch.object(bridge,'helper_cycle',return_value='ordinary sync completed'):
        check('real helper cycle publishes only with prior explicit consent',helper.sync_cycle(cfg,local)=='ordinary sync completed' and (folders[0]/health.FILENAME).exists())
    report=health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']])
    check('signed report identifies version as helper-reported, never online',report['status']=='HELPER_REPORTED' and report['version']==helper.app_update.VERSION)
    check('only bounded recorded source times are included',report['observations']==dict(feed_at=NOW,upload_at=NOW,game_save_at=NOW-90))
    packet=json.loads((folders[0]/health.FILENAME).read_text());payload=packet['payload']
    check('report payload contains no private labels keys notes locations or paths','PRIVATE_' not in json.dumps(payload) and str(root) not in json.dumps(payload))
    rows=fleet.collect(organizer);text=fleet.format_report(rows);encoded=json.dumps(rows)
    check('organizer CLI consumer labels actual reported version separately',rows[0]['helper_version_source']=='HELPER_REPORTED' and rows[0]['helper_version']==helper.app_update.VERSION and 'helper-reported' in text)
    check('reported timestamps never claim online game import or provider success',rows[0]['online']==rows[0]['game_import']=='UNKNOWN' and rows[1]['helper_version']=='UNKNOWN')
    check('formatted and structured fleet output remains redacted',all(value not in text+encoded for value in ('PRIVATE_',str(root),cfg['secret'],'location','note')))
    before=(folders[0]/health.FILENAME).read_bytes()
    check('publication is bounded to five-minute interval',health.publish(cfg,local,helper.app_update.VERSION,True) is False and (folders[0]/health.FILENAME).read_bytes()==before)
    health.publish(other,{},'0.44.0',True)
    check('one connection revocation preserves other reported evidence',health.read_report(cfg['guild'],cfg['helper'],dict(organizer['sync_helpers'][cfg['helper']],enabled=False)) is None and health.read_report(cfg['guild'],other['helper'],organizer['sync_helpers'][other['helper']]) is not None)
    health.publish(other,{},'unknown-version-text',True)
    unknown=fleet.collect(organizer)[1]
    check('unobservable running version stays unknown without dropping recorded sources',unknown['helper_version']=='UNKNOWN' and unknown['health_report']=='HELPER_REPORTED' and 'Helper-reported feed:' in fleet.format_report([unknown]))
    health.publish(other,{},'0.44.0',True)
    (folders[2]/health.FILENAME).write_bytes(before)
    entry=organizer['sync_helpers'][cfg['helper']]
    reverse=dict(entry,folders=list(reversed(entry['folders'])))
    same_sequence=packet['sequence']
    check('identical same-sequence provider copies remain usable',health.read_report(cfg['guild'],cfg['helper'],entry)==health.read_report(cfg['guild'],cfg['helper'],reverse) and health.read_report(cfg['guild'],cfg['helper'],entry)['status']=='HELPER_REPORTED')
    withdrawal=dict(schema=1,scope=payload['scope'],enabled=False)
    bridge.atomic(folders[2]/health.FILENAME,bridge.envelope(cfg['helper'],cfg['guild'],health.DIRECTION,withdrawal,cfg['secret'],same_sequence))
    check('equal-sequence withdrawal dominates active copy in both provider orders',health.read_report(cfg['guild'],cfg['helper'],entry)==health.read_report(cfg['guild'],cfg['helper'],reverse)=={'status':'WITHDRAWN'})
    divergent=dict(payload,helper_version='0.44.1')
    bridge.atomic(folders[2]/health.FILENAME,bridge.envelope(cfg['helper'],cfg['guild'],health.DIRECTION,divergent,cfg['secret'],same_sequence))
    check('equal-sequence conflicting active reports fail closed in both orders',health.read_report(cfg['guild'],cfg['helper'],entry) is None and health.read_report(cfg['guild'],cfg['helper'],reverse) is None)
    bridge.atomic(folders[2]/health.FILENAME,bridge.envelope(cfg['helper'],cfg['guild'],health.DIRECTION,divergent,cfg['secret'],same_sequence+1))
    check('strictly newer observation resolves active fork independently of provider order',health.read_report(cfg['guild'],cfg['helper'],entry)==health.read_report(cfg['guild'],cfg['helper'],reverse) and health.read_report(cfg['guild'],cfg['helper'],entry)['version']=='0.44.1')
    bridge.atomic(folders[0]/health.FILENAME,bridge.envelope(cfg['helper'],cfg['guild'],health.DIRECTION,withdrawal,cfg['secret'],same_sequence))
    check('strictly newer observation can follow earlier withdrawal',health.read_report(cfg['guild'],cfg['helper'],entry)['version']=='0.44.1')
    (folders[0]/health.FILENAME).write_bytes(before);(folders[2]/health.FILENAME).write_bytes(before)
    health.set_enabled(home,cfg,False);health.withdraw(cfg,local)
    check('withdrawal supersedes delayed old provider report',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']])=={'status':'WITHDRAWN'})
    check('opt-out stops further writes on actual cycle',not health.enabled(home,cfg) and health.publish(cfg,local,'0.44.1',health.enabled(home,cfg)) is False)
    check('withdrawn organizer version returns to unknown',fleet.collect(organizer)[0]['helper_version']=='UNKNOWN')
    (folders[0]/health.FILENAME).write_bytes(before);(folders[2]/health.FILENAME).unlink()
    with patch.object(bridge.time,'time',return_value=NOW+health.MAX_AGE+1):
        check('missed withdrawal cannot leave indefinite report history',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None)
    with patch.object(bridge.time,'time',return_value=NOW-1):
        check('future report remains unknown',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None)
    changed=copy.deepcopy(payload);changed['schema']=2
    for name,value in [('unknown-schema',changed),('private-extra',dict(payload,note='PRIVATE_NOTE')),('invalid-version',dict(payload,helper_version='PRIVATE_VERSION')),('changed-scope',dict(payload,scope='0'*64)),('future-source',dict(payload,observations=dict(payload['observations'],feed_at=NOW+10))),('oversized-time',dict(payload,observations=dict(payload['observations'],feed_at=10**1000)))]:
        bridge.atomic(folders[0]/health.FILENAME,bridge.envelope(cfg['helper'],cfg['guild'],health.DIRECTION,value,cfg['secret'],12))
        check('signed malformed report rejected '+name,health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None)
    (folders[0]/health.FILENAME).write_bytes(before.replace(b'"enabled":true',b'"enabled":false'))
    check('tampered signature rejected',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None)
    (folders[0]/health.FILENAME).write_text('['*1500+'0'+']'*1500)
    check('bounded deeply nested report is ignored without disrupting other rows',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None and fleet.collect(organizer)[1]['health_report']=='HELPER_REPORTED')
    (folders[0]/health.FILENAME).write_text('{partial')
    check('interrupted report does not disrupt independent helper',health.read_report(cfg['guild'],cfg['helper'],organizer['sync_helpers'][cfg['helper']]) is None and fleet.collect(organizer)[1]['health_report']=='HELPER_REPORTED')
    disabled=dict(enabled=False,characters=cfg['characters'],entries=[])
    bridge.atomic(folders[0]/'to-game.json',bridge.envelope(cfg['helper'],cfg['guild'],'feed',disabled,cfg['secret'],20))
    check('organizer-disabled connection publishes no new health data',health.publish(cfg,{},'0.44.0',True) is False)
    check('rotated organizer key rejects previously signed report',health.read_report(cfg['guild'],other['helper'],dict(organizer['sync_helpers'][other['helper']],secret='NEW_PRIVATE_KEY_'*5)) is None)
print('Helper health reports:',failed,'failed')
sys.exit(bool(failed))
