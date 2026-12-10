"""Build/check allowlisted companion/updater source archives; never execute or install.

Only listed public source files are read. Unlisted local files (including private
configuration/state) are never opened. Archive checks reject all extra entries.
"""
import argparse
import ast
import json
import posixpath
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import zipfile

BOT = ('bot.py','connection_wizard.py','epu_core.py','event_sync.py','group_board.py','helper_fleet.py','helper_health.py',
       'import_evidence.py','links_roles.py','saved_backup.py','self_update.py','shared_bridge.py',
       'supervise.py','testkit.py','Install-Autostart.ps1','README.md','requirements.txt','start.bat','config.example.json')
UPDATER = ('Install-EPU.ps1','Update-EPU.ps1','Update EPU Guild Tools.bat','Update automatically at startup.bat','README.txt')
HELPER = ('helper.py','app_update.py','recovery.py','sync_walkthrough.py','import_outcomes.py','README.md','helper-version.json')
HELPER_SHARED = ('helper_health.py','shared_bridge.py','epu_core.py','saved_backup.py','import_evidence.py')
MAX_FILE = 4*1024*1024
MAX_TOTAL = 32*1024*1024

def manifest(component):
    if component=='bot': return {f'epu-discord/{n}':f'epu-discord/{n}' for n in BOT}
    if component=='updater': return {n:f'updater/{n}' for n in UPDATER}
    if component=='helper-source':
        return {**{f'sync-helper/{n}':f'sync-helper/{n}' for n in HELPER},**{f'epu-discord/{n}':f'epu-discord/{n}' for n in HELPER_SHARED}}
    raise ValueError('Unknown source package component')

def linked(path):
    info=path.lstat()
    return stat.S_ISLNK(info.st_mode) or getattr(info,'st_reparse_tag',0) in (0xA0000003,0xA000000C)

def regular(path):
    for p in (path,*path.parents):
        if linked(p): raise ValueError('Linked source/package paths are not allowed')
    if not path.is_file(): raise ValueError('Required source/package file is missing')

def version_text(root,version):
    if not isinstance(version,str) or not re.fullmatch(r'\d+\.\d+\.\d+',version): raise ValueError('Invalid source version')
    toc=root/'EPUGuild/EPUGuild.toc';regular(toc)
    if re.findall(r'^## Version:\s*(\S+)\s*$',toc.read_text(encoding='utf-8'),re.M)!=[version]: raise ValueError('Source version does not match requested archive version')

def validate_contents(contents,component,version):
    if set(contents)!=set(manifest(component)): raise ValueError('Archive must contain exactly the public source allowlist')
    text={}
    for name,data in contents.items():
        if not 0<len(data)<=MAX_FILE: raise ValueError('Source file size is invalid')
        text[name]=data.decode('utf-8-sig')
        if '\0' in text[name]: raise ValueError('Source text contains a null byte')
    if sum(map(len,contents.values()))>MAX_TOTAL: raise ValueError('Source package size is invalid')
    modules={PurePosixPath(n).stem for n in contents if n.endswith('.py')}
    standard=set(sys.stdlib_module_names)
    for name,value in text.items():
        if not name.endswith('.py'): continue
        tree=ast.parse(value,filename=name)
        for node in ast.walk(tree):
            if isinstance(node,ast.Import): imports=[a.name.split('.')[0] for a in node.names]
            elif isinstance(node,ast.ImportFrom): imports=[(node.module or '').split('.')[0]]
            else: continue
            if any(m and m not in modules and m not in standard and m!='discord' for m in imports): raise ValueError('Packaged local Python import is missing')
    for name,value in text.items():
        if not name.lower().endswith(('.md','.txt')): continue
        for link in re.findall(r'\]\(([^)\s]+)',value):
            if link.startswith(('https://','http://','mailto:','#')): continue
            target=posixpath.normpath(posixpath.join(posixpath.dirname(name),link.split('#',1)[0]))
            if target not in contents: raise ValueError('Packaged documentation has an unresolved relative link')
    if component=='bot':
        cfg=json.loads(text['epu-discord/config.example.json'])
        if not isinstance(cfg,dict) or cfg.get('token')!='PASTE-YOUR-BOT-TOKEN-HERE' or cfg.get('sync_helpers')!={} or cfg.get('account')!='' or cfg.get('curseforge_api_key')!='':
            raise ValueError('Example configuration must not contain private credentials or connection state')
        if any('secret' in key.lower() for key in cfg): raise ValueError('Unexpected private example configuration field')
    if component=='helper-source':
        info=json.loads(text['sync-helper/helper-version.json'])
        if info!={'version':version,'protocol':1}: raise ValueError('Helper source metadata/version mismatch')
    return {'component':component,'version':version,'files':len(contents),'bytes':sum(map(len,contents.values())),
            'execution':'NOT_PERFORMED','frozen_helper':'NOT_VERIFIED'}

def check(path,component,version):
    if not isinstance(version,str) or not re.fullmatch(r'\d+\.\d+\.\d+',version): raise ValueError('Invalid source version')
    path=Path(path).absolute();regular(path)
    if path.stat().st_size>MAX_TOTAL: raise ValueError('Source archive exceeds size limit')
    with zipfile.ZipFile(path) as z:
        entries=z.infolist();names=[e.filename for e in entries]
        if len(names)!=len(set(n.casefold() for n in names)): raise ValueError('Duplicate source archive entries')
        expected=set(manifest(component))
        for e in entries:
            name=e.orig_filename;p=PurePosixPath(name)
            mode=(e.external_attr>>16)&0xffff
            if name not in expected or p.is_absolute() or '..' in p.parts or '\\' in name or e.is_dir() or stat.S_IFMT(mode) not in (0,stat.S_IFREG): raise ValueError('Unexpected or linked source archive entry')
            if e.flag_bits&1 or not 0<e.file_size<=MAX_FILE: raise ValueError('Encrypted or oversized source archive entry')
        if set(names)!=expected or sum(e.file_size for e in entries)>MAX_TOTAL: raise ValueError('Incomplete source archive')
        return validate_contents({n:z.read(n) for n in names},component,version)

def build(root,output,component,version):
    root=Path(root).absolute();output=Path(output).absolute();version_text(root,version)
    for p in (output.parent,*output.parent.parents):
        if linked(p): raise ValueError('Linked output paths are not allowed')
    if output.exists(): raise ValueError('Refuse to overwrite an existing archive')
    contents={}
    for archive,source in manifest(component).items():
        path=root/source;regular(path)
        if path.stat().st_size>MAX_FILE: raise ValueError('Source file exceeds size limit')
        contents[archive]=path.read_bytes()
    report=validate_contents(contents,component,version)
    with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(contents.items()): z.writestr(name,data)
    check(output,component,version)
    return report

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('build','check'));parser.add_argument('--component',required=True,choices=('bot','updater','helper-source'))
    parser.add_argument('--archive',required=True,type=Path);parser.add_argument('--version',required=True);parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args(argv)
    try:
        report=build(args.root,args.archive,args.component,args.version) if args.action=='build' else check(args.archive,args.component,args.version)
        print(json.dumps(report,sort_keys=True));return 0
    except (OSError,ValueError,UnicodeError,SyntaxError,zipfile.BadZipFile):
        print('Source package validation failed; inspect the selected public source privately. No publication or execution occurred.',file=sys.stderr);return 1
if __name__=='__main__': raise SystemExit(main())
