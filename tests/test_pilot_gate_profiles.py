"""Unknown/reduced/version-drift/module-drift profiles fail before publishing."""
import copy
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import pilot_gate_profiles as gates
import pilot_release as publisher
failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok

def rejects(fn):
    try:fn()
    except (ValueError,OSError):return True
    return False

actual=gates.profile_binding('v0.47.5',verify_inventory=True)
check('reputation profile separates 68 live gates, one review and unsupported automatic readiness',len(actual['required_checks'])==68 and 'reputation.native' in actual['required_checks'] and 'C09' in actual['required_checks'] and actual['required_reviews']==['E12'] and set(actual['excluded_scopes'])=={'C09.automatic-readiness','D10.Routes'})
check('new registry entry needs an explicit reviewed policy',rejects(lambda:gates.policy('v0.46.1')))
check('unknown release version has no foundation fallback',rejects(lambda:gates.profile_binding('v0.44.1')))
check('missing manifest profile rejected',rejects(lambda:gates.validate_binding('v0.47.5',None)))
check('published 0.44 profile remains archived and validates without newer inventory',gates.validate_binding('v0.44.0',gates.profile_binding('v0.44.0'))==list(gates.REQUIRED_CHECKS))
check('published 0.44 scope cannot attest new XP modules',rejects(lambda:gates.profile_binding('v0.44.0',verify_inventory=True)))
for archived in ('v0.44.0','v0.45.0','v0.45.1','v0.46.0'):
    old=gates.profile_binding(archived)
    expected_checks=gates.QUEST_REQUIRED_CHECKS if archived=='v0.46.0' else gates.REQUIRED_CHECKS
    expected_excluded=gates.QUEST_EXCLUDED_SCOPES if archived=='v0.46.0' else gates.EXCLUDED_SCOPES
    check('archived gate policy unchanged '+archived,old['required_checks']==list(expected_checks) and 'reputation.native' not in old['required_checks'] and old['excluded_scopes']==expected_excluded and gates.validate_binding(archived,old)==list(expected_checks))
    check('archived source inventory cannot attest added candidate modules '+archived,rejects(lambda tag=archived:gates.profile_binding(tag,verify_inventory=True)))
    manifest=dict(tag=archived,source_commit='a'*40,release_id=1,assets=[],gate_profile=old)
    evidence=dict(schema=1,simulation=False,tag=archived,source_commit='a'*40,release_id=1,assets=[],gate_profile=old,
                  manifest_sha256='b'*64,reviewed_by='synthetic fixture',evidence_reference='not live evidence',recorded_at='2026-01-01T00:00:00+00:00',
                  live_checks={key:'PASS' for key in old['required_checks']},review_checks={'E12':'REVIEWED'},excluded_scopes=old['excluded_scopes'])
    check('archived artifact evidence still validates original gate policy '+archived,publisher.validate_evidence(evidence,manifest,{'sha256':'b'*64}) is None)

archived=gates.profile_binding('v0.47.0')
check('published reputation pilot cannot attest newly added gear modules', rejects(lambda:gates.profile_binding('v0.47.0',verify_inventory=True)))
check('published reputation pilot retains its 68-gate policy',archived['required_checks']==list(gates.REPUTATION_REQUIRED_CHECKS) and archived['excluded_scopes']==actual['excluded_scopes'])
check('archived and current patch profiles are bound separately',archived['id']!=actual['id'] and archived['sha256']!=actual['sha256'] and rejects(lambda:gates.validate_binding('v0.47.5',archived)) and rejects(lambda:gates.validate_binding('v0.47.0',actual)))
manifest=dict(tag='v0.47.0',source_commit='a'*40,release_id=1,assets=[],gate_profile=archived)
evidence=dict(schema=1,simulation=False,tag='v0.47.0',source_commit='a'*40,release_id=1,assets=[],gate_profile=archived,
              manifest_sha256='b'*64,reviewed_by='synthetic fixture',evidence_reference='not live evidence',recorded_at='2026-01-01T00:00:00+00:00',
              live_checks={key:'PASS' for key in archived['required_checks']},review_checks={'E12':'REVIEWED'},excluded_scopes=archived['excluded_scopes'])
check('archived 0.47.0 artifact evidence preserves original acceptance scope',publisher.validate_evidence(evidence,manifest,{'sha256':'b'*64}) is None)
check('new required C09 cannot inherit old exclusions',actual['excluded_scopes']!=gates.EXCLUDED_SCOPES)
profile=json.loads((gates.ROOT/'docs/release-gates/roadmap-reputation-0.47.5-v1.json').read_text())
with tempfile.TemporaryDirectory(prefix='epu-gate-profile-') as directory:
    root=Path(directory);folder=root/'docs/release-gates';folder.mkdir(parents=True)
    path=folder/'roadmap-reputation-0.47.5-v1.json'
    def write(value):path.write_text(json.dumps(value))
    write(profile)
    for relative in profile['source_inventory']:
        source=root/relative;source.parent.mkdir(parents=True,exist_ok=True);source.write_text('inert source inventory fixture')
    check('exact reviewed module inventory accepts attachment preflight',gates.profile_binding('v0.47.5',root,True)==actual)
    added=root/'EPUGuild/NewModule.lua';added.write_text('inert')
    check('future module cannot silently inherit old profile',rejects(lambda:gates.profile_binding('v0.47.5',root,True)))
    check('archived profile verification does not require newer main module inventory',gates.validate_binding('v0.47.5',actual,root)==list(gates.REPUTATION_REQUIRED_CHECKS))
    added.unlink()
    (root/profile['source_inventory'][0]).unlink()
    check('removed module requires renewed reviewed scope',rejects(lambda:gates.profile_binding('v0.47.5',root,True)))
    for label,mutate in [('id',lambda p:p.update(id='unknown')),('tag',lambda p:p.update(tag='v0.44.1')),('checks',lambda p:p.update(required_checks=['A01'])),('description',lambda p:p['requirements'].pop('E02'))]:
        bad=copy.deepcopy(profile);mutate(bad);write(bad)
        check('invalid profile refused '+label,rejects(lambda:gates.profile_binding('v0.47.5',root)))
    bad=copy.deepcopy(profile);bad['required_checks']=list(gates.REQUIRED_CHECKS);bad['excluded_scopes']=dict(gates.EXCLUDED_SCOPES);write(bad)
    check('new quest source cannot opt into legacy C09 omission',rejects(lambda:gates.profile_binding('v0.47.5',root)))
    bad=copy.deepcopy(profile);bad['required_checks']=list(gates.QUEST_REQUIRED_CHECKS);bad['requirements'].pop('reputation.native');write(bad)
    check('new reputation source cannot reuse previous quest-only live scope',rejects(lambda:gates.profile_binding('v0.47.5',root)))
    bad=copy.deepcopy(profile);bad['requirements'].pop('reputation.native');write(bad)
    check('native reputation gate must define its acceptance observation',rejects(lambda:gates.profile_binding('v0.47.5',root)))
    bad=copy.deepcopy(profile);bad['excluded_scopes'].pop('C09.automatic-readiness');write(bad)
    check('partial read-only adapter cannot hide automatic-readiness limitation',rejects(lambda:gates.profile_binding('v0.47.5',root)))
    changed=copy.deepcopy(profile);changed['requirements']['A01']+=' changed scope';write(changed)
    check('definition changes invalidate previously bound manifest hash',rejects(lambda:gates.validate_binding('v0.47.5',actual,root)))
    path.unlink()
    check('absent reviewed profile never defaults',rejects(lambda:gates.profile_binding('v0.47.5',root)))
print('Pilot gate profiles:',failed,'failed')
sys.exit(bool(failed))
