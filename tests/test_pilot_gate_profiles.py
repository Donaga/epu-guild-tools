"""Unknown/reduced/version-drift/module-drift profiles fail before publishing."""
import copy
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import pilot_gate_profiles as gates
failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok

def rejects(fn):
    try:fn()
    except (ValueError,OSError):return True
    return False

actual=gates.profile_binding('v0.45.1',verify_inventory=True)
check('profile separates 66 live gates, one review and unsupported scopes',len(actual['required_checks'])==66 and actual['required_reviews']==['E12'] and set(actual['excluded_scopes'])=={'C09','D10.Routes'})
check('unknown release version has no foundation fallback',rejects(lambda:gates.profile_binding('v0.44.1')))
check('missing manifest profile rejected',rejects(lambda:gates.validate_binding('v0.45.1',None)))
check('published 0.44 profile remains archived and validates without newer inventory',gates.validate_binding('v0.44.0',gates.profile_binding('v0.44.0'))==list(gates.REQUIRED_CHECKS))
check('published 0.44 scope cannot attest new XP modules',rejects(lambda:gates.profile_binding('v0.44.0',verify_inventory=True)))
profile=json.loads((gates.ROOT/'docs/release-gates/roadmap-xp-0.45.1-v1.json').read_text())
with tempfile.TemporaryDirectory(prefix='epu-gate-profile-') as directory:
    root=Path(directory);folder=root/'docs/release-gates';folder.mkdir(parents=True)
    path=folder/'roadmap-xp-0.45.1-v1.json'
    def write(value):path.write_text(json.dumps(value))
    write(profile)
    for relative in profile['source_inventory']:
        source=root/relative;source.parent.mkdir(parents=True,exist_ok=True);source.write_text('inert source inventory fixture')
    check('exact reviewed module inventory accepts attachment preflight',gates.profile_binding('v0.45.1',root,True)==actual)
    added=root/'EPUGuild/NewModule.lua';added.write_text('inert')
    check('future module cannot silently inherit old profile',rejects(lambda:gates.profile_binding('v0.45.1',root,True)))
    check('archived profile verification does not require newer main module inventory',gates.validate_binding('v0.45.1',actual,root)==list(gates.REQUIRED_CHECKS))
    added.unlink()
    (root/profile['source_inventory'][0]).unlink()
    check('removed module requires renewed reviewed scope',rejects(lambda:gates.profile_binding('v0.45.1',root,True)))
    for label,mutate in [('id',lambda p:p.update(id='unknown')),('tag',lambda p:p.update(tag='v0.44.1')),('checks',lambda p:p.update(required_checks=['A01'])),('description',lambda p:p['requirements'].pop('E02'))]:
        bad=copy.deepcopy(profile);mutate(bad);write(bad)
        check('invalid profile refused '+label,rejects(lambda:gates.profile_binding('v0.45.1',root)))
    changed=copy.deepcopy(profile);changed['requirements']['A01']+=' changed scope';write(changed)
    check('definition changes invalidate previously bound manifest hash',rejects(lambda:gates.validate_binding('v0.45.1',actual,root)))
    path.unlink()
    check('absent reviewed profile never defaults',rejects(lambda:gates.profile_binding('v0.45.1',root)))
print('Pilot gate profiles:',failed,'failed')
sys.exit(bool(failed))
