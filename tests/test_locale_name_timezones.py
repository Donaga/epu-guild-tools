"""A08 shared name/profession/timezone fixtures cross Lua and companion boundaries."""
from simcore import *
from pathlib import Path
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'epu-discord'))
import epu_core,event_sync
fixture=json.loads((ROOT/'tests/fixtures/locale_names_timezones.json').read_text(encoding='utf-8'))
A=Client('Chris Baker');clients[A.name]=A;tick(20)
for name in fixture['names']:
    full=name['first']+' '+name['last']
    A.rt.globals().full=full
    A.ex("__ns.roster[full]={name=full,rank='Member',rankIndex=3}")
for name in fixture['names']:
    full=name['first']+' '+name['last'];A.rt.globals().full=full
    check('exact full guild name survives '+full,A.ev('__ns.Member(full)')==full)
    check('invite parser preserves accents/apostrophes/long name '+full,epu_core.invite_character(name['first'],name['last'])==full and epu_core.invite_from_message('Character: '+full)==full)
    check('saved Lua text preserves complete UTF-8 name '+full,epu_core.parse_saved_variables('EPUGuildDB = { ["name"] = '+json.dumps(full,ensure_ascii=False)+' }')['EPUGuildDB']['name']==full)
    A.ex('__oldUnitName=GetUnitName;GetUnitName=function() return full end')
    check('unit full-name API preserves unique full name '+full,A.ev("__ns.UnitFullName('player')")==full)
    A.ex('GetUnitName=__oldUnitName')
check('duplicate accented first name remains ambiguous',A.rt.globals().__ns.Member('Élodie') is None)
check('unique surname-prefix search preserves straight apostrophe',A.rt.globals().__ns.FindMember("O'Con")=="Élodie O'Connell")
check('curly apostrophe surname is not silently folded to another character',A.rt.globals().__ns.Member('Élodie O’Connell') is None)
check('unknown Unicode case variation does not guess a recipient',A.rt.globals().__ns.Member('élodie') is None)
A.rt.globals().full='Élodie O\'Connell'
check('extra whitespace is normalized without stripping surname or accents',A.rt.globals().__ns.Member("  Élodie   O'Connell  ")=="Élodie O'Connell")
A.ex('GetNumSkillLines=nil;C_SkillInfo=nil;GetProfessions=function() return 1 end')
for prof in fixture['professions']:
    A.rt.globals().prof=A.rt.table_from(prof)
    A.ex('GetProfessionInfo=function() return prof.localized,nil,prof.rank,nil,nil,nil,prof.id end;__ns.ScanProfessions()')
    check('shared profession scan canonicalizes stable localized ID '+prof['localized'],A.ev('__ns.G().crafters[__ns.me].profs[prof.canonical]')==prof['rank'] and A.ev('__ns.G().crafters[__ns.me].profs[prof.localized]') is None)
    check('personal profession display retains localized name '+prof['localized'],A.ev('__ns.GuidePlayer().professions[prof.id].name')==prof['localized'])
A.ex("GetProfessionInfo=function() return 'Métier inconnu',nil,77,nil,nil,nil,9999 end;__ns.ScanProfessions()")
check('unknown profession ID preserves supplied name rather than guessing',A.ev("__ns.G().crafters[__ns.me].profs['Métier inconnu']")==77 and A.ev('__ns.GuidePlayer().professions[186]') is None)
A.ex("GetProfessions=nil;GetProfessionInfo=nil;TRADE_SKILLS='Berufe';GetNumSkillLines=function() return 2 end;GetSkillLineInfo=function(i) if i==1 then return 'Berufe',true else return 'Bergbau',false,nil,80 end end;__ns.ScanProfessions()")
check('legacy localized header is scanned without guessing stable profession ID',A.ev("__ns.G().crafters[__ns.me].profs.Bergbau")==80 and A.ev('__ns.GuidePlayer().professions[186]') is None)
for clock in fixture['clocks']:
    zone=ZoneInfo(clock['zone'])
    def host_time(fields):
        return int(datetime(fields['year'],fields['month'],fields['day'],fields['hour'],fields['min'],fields['sec'] or 0,tzinfo=zone).timestamp())
    def host_date(fmt,instant):
        utc=fmt.startswith('!');fmt=fmt[1:] if utc else fmt
        value=datetime.fromtimestamp(instant,timezone.utc if utc else zone)
        if fmt=='*t':return A.rt.table_from(dict(year=value.year,month=value.month,day=value.day,hour=value.hour,min=value.minute,sec=value.second))
        return value.strftime(fmt)
    A.rt.globals().__hostTime=host_time;A.rt.globals().__hostDate=host_date
    A.ex('time=function(t) return __hostTime(t) end;date=function(fmt,t) return __hostDate(fmt,t) end;C_DateAndTime=nil')
    instant=A.rt.globals().__ns.ParseEventLocal(clock['wall'])
    expected=event_sync.event_start(clock['wall']+' '+clock['offset'])
    check('non-whole-hour/DST wall time shares exact instant '+str(clock),instant==expected and event_sync.event_start(clock['wall'],clock['zone'])==expected)
    preview=A.rt.globals().__ns.EventTimePreview(instant)
    companion=event_sync.event_time_preview(instant,clock['zone'],'UTC')
    check('viewer and UTC previews agree across boundaries '+clock['zone']+' '+clock['wall'],preview['viewerLocal']==clock['wall'] and preview['utc']==companion['utc'])
if check.failed:sys.exit(1)
