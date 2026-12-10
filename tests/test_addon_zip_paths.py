"""Addon ZIP validation rejects Windows aliases and linked/duplicate members without extraction."""
import importlib.util,re,stat,sys,tempfile,warnings,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('addon_zip_checker',ROOT/'tools/check_addon_zip.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
failed=0;checks=0
def check(name,ok):
 global failed,checks
 checks+=1;failed+=not ok;print(('PASS ' if ok else 'FAIL ')+name)
toc=(ROOT/'EPUGuild/EPUGuild.toc').read_text();version=re.search(r'^## Version: (.+)$',toc,re.M)[1]
toc=re.sub(r'^## X-CurseForge-Version:.*\n','',toc,flags=re.M).replace('## Version: '+version,'## Version: '+version+'\n## X-CurseForge-Version: '+version)
with tempfile.TemporaryDirectory() as temp:
 root=Path(temp);good=root/'good.zip'
 with zipfile.ZipFile(good,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('EPUGuild/',b'')
  for f in sorted((ROOT/'EPUGuild').rglob('*')):
   if f.is_file():z.writestr(f.relative_to(ROOT).as_posix(),toc.encode() if f.name=='EPUGuild.toc' else f.read_bytes())
 check('ordinary addon with explicit directory entry remains valid',not p.problems(good,version)[0])
 original=good.read_bytes()
 cases=[
  ('duplicate exact member','EPUGuild/Core.lua',None),('Windows case collision','EPUGuild/CORE.LUA',None),
  ('parent traversal','EPUGuild/../escape.lua',None),('embedded traversal','EPUGuild/Media/../../escape.lua',None),
  ('absolute POSIX path','/EPUGuild/escape.lua',None),('absolute drive path','C:/EPUGuild/escape.lua',None),
  ('Windows separator','EPUGuild/Media\\escape.lua',None),('alternate data stream','EPUGuild/Core.lua:payload',None),
  ('trailing dot alias','EPUGuild/Inbox.lua.',None),('trailing space alias','EPUGuild/Inbox.lua ',None),
  ('reserved device name','EPUGuild/CON.lua',None),('reserved numbered device','EPUGuild/COM1.txt',None),
  ('question wildcard','EPUGuild/file?.lua',None),('control character','EPUGuild/file\x01.lua',None),
  ('empty path component','EPUGuild//file.lua',None),('empty trailing directory component','EPUGuild//',None),
  ('symlink file','EPUGuild/fake.lua',stat.S_IFLNK),('symlink directory','EPUGuild/fake/',stat.S_IFLNK),
  ('special member','EPUGuild/fifo.lua',stat.S_IFIFO),('directory mode disguised as file','EPUGuild/wrong.lua',stat.S_IFDIR)]
 for label,name,kind in cases:
  bad=root/'bad.zip';bad.write_bytes(original)
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',UserWarning)
   with zipfile.ZipFile(bad,'a') as z:
    entry=zipfile.ZipInfo(name)
    if kind:entry.create_system=3;entry.external_attr=(kind|0o777)<<16
    z.writestr(entry,b'-- synthetic extra')
  # Windows ZipInfo normalizes separators on write; patch both name headers
  # without changing lengths so inspection sees an actual backslash ZIP name.
  if label=='Windows separator':bad.write_bytes(bad.read_bytes().replace(name.replace('\\','/').encode(),name.encode()))
  check(label+' rejected',bool(p.problems(bad,version)[0]))
 check('inspection never extracts an extra file',(not (root/'escape.lua').exists()) and set(f.name for f in root.iterdir())=={'good.zip','bad.zip'})
print('Addon ZIP path checks:',checks,'checks,',failed,'failed')
sys.exit(bool(failed))
