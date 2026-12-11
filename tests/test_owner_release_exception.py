"""Exact immutable release approval; no live PASS fabrication or general bypass."""
import copy,json,os,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import pilot_release as r
failed=0
def check(name,ok):
 global failed
 print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok
def rejects(fn):
 try:fn()
 except (ValueError,KeyError,TypeError):return True
 return False
e=json.loads((Path(__file__).resolve().parents[1]/'docs/release-evidence/v0.47.2.json').read_text(encoding='utf-8'))
m={key:e[key] for key in ('tag','source_commit','release_id','assets','gate_profile')}
record={'sha256':e['manifest_sha256']}
check('exact owner approval accepts unchanged observed and unverified results',r.validate_evidence(e,m,record,'Donaga') is None)
check('full gate inventory remains present and only witnessed helper case passes',len(e['live_checks'])==68 and [k for k,v in e['live_checks'].items() if v=='PASS']==['helper.packaged-startup'] and e['review_checks']=={'E12':'NOT REVIEWED'})
for owner in (None,'github-actions[bot]','another-user'):
 check('other or absent actor cannot use exception '+str(owner),rejects(lambda:r.validate_evidence(e,m,record,owner)))
for key,val in [('tag','v0.47.3'),('release_id',1),('source_commit','a'*40),('manifest_sha256','b'*64)]:
 altered=copy.deepcopy(e);altered[key]=val
 manifest=copy.deepcopy(m)
 if key in manifest:manifest[key]=val
 metadata=dict(record,sha256=val) if key=='manifest_sha256' else record
 check('even matching replacement metadata cannot reuse approval '+key,rejects(lambda:r.validate_evidence(altered,manifest,metadata,'Donaga')))
for key,val in [('approved_by','other'),('instruction','approve everything'),('scope','all-releases'),('unverified_checks_disclosed',False),('future_gate_requirements_unchanged',False)]:
 altered=copy.deepcopy(e);altered['owner_exception'][key]=val
 check('explicit scope cannot weaken '+key,rejects(lambda:r.validate_evidence(altered,m,record,'Donaga')))
for change in ({'live_checks':{}},{'review_checks':{'E12':'REVIEWED'}},{'excluded_scopes':{}},{'simulation':True}):
 altered=dict(e,**change)
 check('unknown or fabricated evidence remains rejected '+str(list(change)[0]),rejects(lambda:r.validate_evidence(altered,m,record,'Donaga')))
normal=copy.deepcopy(e);normal.pop('owner_exception')
check('ordinary path still refuses unverified cases',rejects(lambda:r.validate_evidence(normal,m,record,'Donaga')))
normal['live_checks']={k:'PASS' for k in normal['live_checks']};normal['review_checks']={'E12':'REVIEWED'}
check('ordinary fully evidenced path is unchanged',r.validate_evidence(normal,m,record) is None)
run={'event':'workflow_dispatch','head_branch':'main','path':'.github/workflows/promote-pilot.yml','actor':{'id':26768670,'login':'Donaga'},'triggering_actor':{'id':26768670,'login':'Donaga'}}
class API:
 def __init__(self,value):self.value=value
 def run(self,*args):
  assert args==('api','repos/Donaga/epu-guild-tools/actions/runs/123')
  return json.dumps(self.value)
with patch.dict(os.environ,{'GITHUB_RUN_ID':'123','OWNER_RELEASE_EXCEPTION':r.OWNER_CONFIRMATION}):
 check('owner actor is checked against actual workflow API metadata',r.approved_workflow_owner(API(run))=='Donaga')
 for key,val in [('event','push'),('head_branch','other'),('path','.github/workflows/test.yml'),('actor',{'id':1,'login':'Donaga'}),('triggering_actor',{'id':1})]:
  altered=dict(run,**{key:val})
  check('non-owner or wrong workflow cannot dispatch '+key,rejects(lambda:r.approved_workflow_owner(API(altered))))
 with patch.dict(os.environ,{'OWNER_RELEASE_EXCEPTION':''}):
  check('default dispatch does not activate exception',rejects(lambda:r.approved_workflow_owner(API(run))))
notes=r.promotion_changelog(b'## 0.47.2\nOriginal notes\n\n## 0.47.1\nOlder notes\n',e).decode()
check('CurseForge current-version notes disclose the one-time exception before older sections',notes.index('one-time exception')<notes.index('## 0.47.1') and 'volunteer cloud roundtrip' in notes)
check('ordinary changelog bytes remain unchanged',r.promotion_changelog(b'unchanged',{})==b'unchanged')
check('exception cannot publish notes without its version section',rejects(lambda:r.promotion_changelog(b'## 0.47.3\nWrong version',e)))
print('Owner exception checks:',failed,'failed');sys.exit(bool(failed))
