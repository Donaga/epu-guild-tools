"""C02 conversion contracts against actual IANA DST rules, independent of host TZ."""
from simcore import *
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epu-discord'))
import event_sync

A=Client('Chris Baker')
original_time=A.rt.globals().time
original_date=A.rt.globals().date
zone=ZoneInfo('America/New_York')
def host_time(fields):
    return int(datetime(fields['year'], fields['month'], fields['day'], fields['hour'], fields['min'], fields['sec'] or 0,tzinfo=zone).timestamp())
def host_date(fmt, instant):
    utc=fmt.startswith('!')
    if utc:fmt=fmt[1:]
    value=datetime.fromtimestamp(instant,timezone.utc if utc else zone)
    if fmt=='*t':
        return A.rt.table_from(dict(year=value.year,month=value.month,day=value.day,hour=value.hour,min=value.minute,sec=value.second))
    return value.strftime(fmt)
A.rt.globals().__hostTime=host_time
A.rt.globals().__hostDate=host_date
A.ex('time=function(t) return __hostTime(t) end; date=function(fmt,t) return __hostDate(fmt,t) end')
def resolve(value, occurrence=None):
    return (A.rt.globals().__ns.ParseEventLocal(value,occurrence),)
def status(value):
    return A.rt.globals().__ns.EventLocalChoices(value)[0]

early=event_sync.event_start('2026-11-01 01:30','America/New_York','earlier')
late=event_sync.event_start('2026-11-01 01:30','America/New_York','later')
check('DST fall overlap remains unresolved without an explicit choice',resolve('2026-11-01 01:30')[0] is None and status('2026-11-01 01:30')=='ambiguous')
check('earlier overlap occurrence matches Discord exact instant',resolve('2026-11-01 01:30','earlier')[0]==early)
check('later overlap occurrence matches Discord exact instant',resolve('2026-11-01 01:30','later')[0]==late and late-early==3600)
check('unknown ambiguity choice cannot silently select an instant',resolve('2026-11-01 01:30','default')[0] is None)
check('spring gap cannot silently normalize to another start',resolve('2026-03-08 02:30')[0] is None and status('2026-03-08 02:30')=='gap')
for wall in ['2026-01-15 19:00','2026-07-15 19:00','2026-03-08 03:30']:
    check('ordinary local instant agrees with named-zone Discord '+wall,resolve(wall)[0]==event_sync.event_start(wall,'America/New_York'))
for value in ['2026-02-30 19:00','2026-13-01 19:00','2026-01-01 25:00','not a date']:
    check('invalid wall time rejected '+value,resolve(value)[0] is None)
zone=ZoneInfo('Australia/Lord_Howe')
check('half-hour DST overlap has two choices',status('2026-04-05 01:45')=='ambiguous' and resolve('2026-04-05 01:45','later')[0]-resolve('2026-04-05 01:45','earlier')[0]==1800)
check('half-hour spring gap is rejected',status('2026-10-04 02:15')=='gap')
zone=ZoneInfo('Asia/Kathmandu')
check('quarter-hour zone local conversion matches Discord',resolve('2026-07-15 19:00')[0]==event_sync.event_start('2026-07-15 19:00','Asia/Kathmandu'))
A.ex('C_DateAndTime=nil')
preview=A.rt.globals().__ns.EventTimePreview(early)
check('viewer preview shows UTC and unavailable realm honestly',preview['utc']=='2026-11-01 05:30 UTC' and preview['server']=='Unavailable' and 'future DST' in preview['serverBasis'])
check('viewer local display follows viewer timezone for same instant',preview['viewerLocal']=='2026-11-01 11:15')
for value in [math.nan,math.inf,-math.inf,'bad']:
    check('addon preview rejects invalid instant '+str(value),A.rt.globals().__ns.EventTimePreview(value) is None)
p=event_sync.event_time_preview(early,'America/New_York','America/Los_Angeles',19800)
check('named-zone preview preserves organizer/viewer date boundary',p['organizer']=='2026-11-01 01:30 -0400' and p['viewer']=='2026-10-31 22:30 -0700')
check('realm preview uses supplied current half-hour offset',p['server']=='2026-11-01 11:00' and 'future DST' in p['server_basis'])
check('preview keeps original stored instant',p['instant']==early)
for value in [True,math.nan,math.inf,'123']:
    try:event_sync.event_time_preview(value,'UTC','UTC')
    except ValueError:valid=True
    else:valid=False
    check('Discord preview rejects invalid instant '+str(value),valid)
for offset in [True,1,15*3600,1.5]:
    try:event_sync.event_time_preview(early,'UTC','UTC',offset)
    except ValueError:valid=True
    else:valid=False
    check('Discord preview rejects invalid observed realm offset '+str(offset),valid)
try:event_sync.event_time_preview(early,'No/Such_Zone','UTC')
except ValueError:valid=True
else:valid=False
check('unknown named zone is rejected rather than inferred',valid)
for organizer_zone,viewer_zone in [(None,'UTC'),('UTC',{}),('','UTC')]:
    try:event_sync.event_time_preview(early,organizer_zone,viewer_zone)
    except ValueError:valid=True
    else:valid=False
    check('invalid preview zone input stays a validation error '+str((organizer_zone,viewer_zone)),valid)
if check.failed:sys.exit(1)
