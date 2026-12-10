"""Source release artifacts admit only public files and retain import closure."""
import importlib.util,json,os,sys,tempfile,zipfile,stat,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('source_package',ROOT/'tools/source_package.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
failed=0;count=0
def check(label,ok):
 global failed,count
 count+=1;failed+=not ok;print(('PASS ' if ok else 'FAIL ')+label)
def rejects(fn):
 try:fn()
 except (ValueError,OSError,SyntaxError,UnicodeError,zipfile.BadZipFile):return True
 return False
version=__import__('re').search(r'^## Version: (.+)$',(ROOT/'EPUGuild/EPUGuild.toc').read_text(),__import__('re').M)[1]
with tempfile.TemporaryDirectory() as temp:
 root=Path(temp);source=root/'source';source.mkdir()
 for component in ('bot','updater','helper-source'):
  for name in p.manifest(component).values():
   target=source/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/name).read_bytes())
 (source/'EPUGuild').mkdir();(source/'EPUGuild/EPUGuild.toc').write_text('## Version: '+version+'\n')
 private=('config.json','state.json','state.json.bak','updates.log','bot.lock','.env','connection.json','testwow/WTF/private.lua','.venv/private.py')
 for name in private:
  f=source/'epu-discord'/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b'PRIVATE FIXTURE DO NOT SHIP')
 for component in ('bot','updater','helper-source'):
  archive=root/(component+'.zip');report=p.build(source,archive,component,version)
  check(component+' exact public source build validates without execution',report['execution']=='NOT_PERFORMED' and p.check(archive,component,version)==report)
  with zipfile.ZipFile(archive) as z:
   check(component+' excludes every unlisted private fixture',not any(b'PRIVATE FIXTURE' in z.read(n) for n in z.namelist()))
 check('builder never overwrites a previous inspectable artifact',rejects(lambda:p.build(source,root/'bot.zip','bot',version)))
 check('mismatched source version rejected before output exists',rejects(lambda:p.build(source,root/'wrong.zip','bot','99.0.0')) and not (root/'wrong.zip').exists())
 with zipfile.ZipFile(root/'bot.zip') as z:good={n:z.read(n) for n in z.namelist()}
 def make(name,entries):
  dest=root/name
  with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
   for n,data in entries:z.writestr(n,data)
  return dest
 for name in private:
  bad=make('bad.zip',list(good.items())+[('epu-discord/'+name,b'private')])
  check('archive checker rejects private or unexpected '+name,rejects(lambda:p.check(bad,'bot',version)))
 for name in ('../escape.py','/absolute.py','epu-discord\\escape.py','epu-discord/../escape.py','EPUGUILD_INBOX/Inbox.lua'):
  bad=make('bad.zip',list(good.items())+[(name,b'private')])
  check('archive rejects unsafe path '+name,rejects(lambda:p.check(bad,'bot',version)))
 bad=make('bad.zip',list(good.items())+[(next(iter(good)),b'duplicate')])
 check('archive rejects duplicate member identity',rejects(lambda:p.check(bad,'bot',version)))
 bad=make('bad.zip',list(good.items())+[(next(iter(good)).upper(),b'case collision')])
 check('archive rejects Windows case collision',rejects(lambda:p.check(bad,'bot',version)))
 link=zipfile.ZipInfo('epu-discord/bot.py');link.create_system=3;link.external_attr=(stat.S_IFLNK|0o777)<<16
 bad=make('bad.zip',[(link if n=='epu-discord/bot.py' else n,data) for n,data in good.items()])
 check('archive rejects symbolic-link source entries',rejects(lambda:p.check(bad,'bot',version)))
 device=zipfile.ZipInfo('epu-discord/bot.py');device.create_system=3;device.external_attr=(stat.S_IFIFO|0o600)<<16
 bad=make('bad.zip',[(device if n=='epu-discord/bot.py' else n,data) for n,data in good.items()])
 check('archive rejects special device-like member types',rejects(lambda:p.check(bad,'bot',version)))
 check('archive check rejects malformed version labels',rejects(lambda:p.check(root/'bot.zip','bot','not-a-version')))
 rawalias=root/'raw-alias.zip';rawalias.write_bytes((root/'bot.zip').read_bytes().replace(b'epu-discord/bot.py',b'epu-discord\\bot.py'))
 check('raw Windows separator alias of an allowlisted filename is rejected',rejects(lambda:p.check(rawalias,'bot',version)))
 missing={n:d for n,d in good.items() if n!='epu-discord/import_evidence.py'}
 bad=make('bad.zip',missing.items())
 check('receipt source module omission is rejected',rejects(lambda:p.check(bad,'bot',version)))
 altered=dict(good);altered['epu-discord/bot.py']+=b'\nimport newly_added_local_module\n'
 bad=make('bad.zip',altered.items())
 check('unlisted new Python dependency fails source import closure',rejects(lambda:p.check(bad,'bot',version)))
 altered=dict(good);altered['epu-discord/README.md']+=b'\n[Missing guide](../docs/not-packaged.md)\n'
 bad=make('bad.zip',altered.items())
 check('extracted package rejects links to absent sibling documentation',rejects(lambda:p.check(bad,'bot',version)))
 check('actual bot README uses public links for guides outside its ZIP',b'](../docs/' not in good['epu-discord/README.md'] and b'](../sync-helper/' not in good['epu-discord/README.md'])
 altered=dict(good);cfg=json.loads(altered['epu-discord/config.example.json']);cfg['token']='PRIVATE';altered['epu-discord/config.example.json']=json.dumps(cfg).encode()
 bad=make('bad.zip',altered.items())
 check('populated token in example config is rejected',rejects(lambda:p.check(bad,'bot',version)))
 cfg['token']='PASTE-YOUR-BOT-TOKEN-HERE';cfg['sync_helpers']={'helper':{'secret':'PRIVATE'}};altered['epu-discord/config.example.json']=json.dumps(cfg).encode()
 bad=make('bad.zip',altered.items())
 check('private helper connection in example config is rejected',rejects(lambda:p.check(bad,'bot',version)))
 with zipfile.ZipFile(root/'helper-source.zip') as z:helper={n:z.read(n) for n in z.namelist()}
 helper['sync-helper/helper-version.json']=b'{"version":"99.0.0","protocol":1}'
 bad=make('bad.zip',helper.items())
 check('helper source metadata mismatch is rejected',rejects(lambda:p.check(bad,'helper-source',version)))
 original=p.linked
 with patch.object(p,'linked',side_effect=lambda path:path.name=='bot.py' or original(path)):
  check('source link detected before reading listed contents',rejects(lambda:p.build(source,root/'linked.zip','bot',version)))
 cli=subprocess.run([sys.executable,str(ROOT/'tools/source_package.py'),'check','--component','bot','--archive',str(root/'bot.zip'),'--version',version],capture_output=True,text=True)
 check('real CLI validates without imports/execution of packaged scripts',cli.returncode==0 and 'NOT_PERFORMED' in cli.stdout)
 check('private fixture files remain intact',all((source/'epu-discord'/name).read_bytes()==b'PRIVATE FIXTURE DO NOT SHIP' for name in private))
print('Source package checks:',count,'checks,',failed,'failed')
sys.exit(bool(failed))
