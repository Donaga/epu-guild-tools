"""Malformed release metadata cannot be inferred published/stable; no real downloads or execution."""
import copy,json,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sync-helper'))
import app_update as u
failed=0;count=0
def check(label,ok):
 global failed,count
 count+=1;failed+=not ok;print(('PASS ' if ok else 'FAIL ')+label)
base='https://github.com/'+u.REPO+'/releases/download/v0.45.0/'
asset={'name':'EPU-Sync-Helper-0.45.0.zip','browser_download_url':base+'EPU-Sync-Helper-0.45.0.zip','digest':'sha256:'+'a'*64,'size':1234}
stable={'tag_name':'v0.45.0','draft':False,'prerelease':False,'assets':[asset]}
cases=[('both missing',{}),('draft missing',{'prerelease':False}),('prerelease missing',{'draft':False}),
 ('draft null',{'draft':None,'prerelease':False}),('prerelease null',{'draft':False,'prerelease':None}),
 ('draft numeric false',{'draft':0,'prerelease':False}),('prerelease numeric false',{'draft':False,'prerelease':0}),
 ('draft string',{'draft':'false','prerelease':False}),('prerelease string',{'draft':False,'prerelease':'false'}),
 ('draft list',{'draft':[],'prerelease':False}),('prerelease mapping',{'draft':False,'prerelease':{}})]
for label,flags in cases:
 release={'tag_name':stable['tag_name'],'assets':[copy.deepcopy(asset)],**flags}
 check('stable selector rejects unknown status '+label,u.release_asset(release,'0.44.0') is None)
 check('pilot selector also rejects malformed status '+label,u.select_pilot([release],'0.44.0') is None)
 with tempfile.TemporaryDirectory(prefix='epu-release-shape-') as temp:
  home=Path(temp);calls=[];health=[]
  def get(url,limit):
   calls.append(url)
   if url!=u.API:raise AssertionError('malformed metadata reached a download')
   return json.dumps(release).encode()
  candidate=u.check(home,'0.44.0',get=get,health=lambda *a:health.append(a))
  check('actual stable check stops before download/staging '+label,candidate is None and calls==[u.API] and not health and not list(home.iterdir()))
check('legacy published stable metadata remains eligible without pilot-only IDs',u.release_asset(stable,'0.44.0')['version']=='0.45.0')
check('true draft remains ineligible',u.release_asset(dict(stable,draft=True),'0.44.0') is None)
pilot=copy.deepcopy(stable);pilot.update(id=77,prerelease=True);pilot['assets'][0]['id']=5
pilot['assets'].append({'id':6,'name':'pilot-manifest.json','browser_download_url':base+'pilot-manifest.json','size':100,'digest':'sha256:'+'b'*64})
check('valid prerelease stays excluded by stable default',u.release_asset(pilot,'0.44.0') is None)
check('valid explicit pilot remains eligible with manifest requirement',u.release_asset(pilot,'0.44.0',True)['pilot']['release_id']==77)
pilot['assets'].pop()
check('valid pilot with incomplete manifest still waits',u.release_asset(pilot,'0.44.0',True) is None)
print('Helper release boundary checks:',count,'checks,',failed,'failed')
sys.exit(bool(failed))
