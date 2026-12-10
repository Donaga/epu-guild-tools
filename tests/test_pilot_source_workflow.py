"""Execute the literal source-package workflow commands against public source only."""
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import zipfile
ROOT=Path(__file__).resolve().parents[1]
text=(ROOT/'.github/workflows/release.yml').read_text()
commands=[line.strip() for line in text.splitlines() if line.strip().startswith('python tools/source_package.py ')]
failed=0

def check(name,ok):
    global failed
    print(('PASS ' if ok else 'FAIL ')+name);failed+=not ok

check('workflow explicitly builds and checks bot and updater only',[(shlex.split(c)[2],shlex.split(c)[4]) for c in commands]==[('build','bot'),('check','bot'),('build','updater'),('check','updater')])
check('broad bot and updater ZIP commands removed',not any('zip -r' in line and ('epu-discord' in line or 'cd updater' in line) for line in text.splitlines()))
check('executable helper build unchanged and source audit never substituted','./tools/build_sync_helper.ps1' in text and 'helper-source' not in text)
version=re.search(r'^## Version:\s*(\S+)',(ROOT/'EPUGuild/EPUGuild.toc').read_text(),re.M)[1]
with tempfile.TemporaryDirectory(prefix='epu-workflow-source-') as tmp:
    output=Path(tmp)
    for command in commands:
        args=shlex.split(command.replace('${VERSION}',version).replace('$VERSION',version))
        args[0]=sys.executable
        index=args.index('--archive')+1
        args[index]=str(output/Path(args[index]).name)
        result=subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
        check('actual workflow CLI '+args[2]+' '+args[4],result.returncode==0 and json.loads(result.stdout)['execution']=='NOT_PERFORMED')
    for archive in output.iterdir():
        with zipfile.ZipFile(archive) as bundle:
            names=bundle.namelist()
        check('packaged public source excludes private state '+archive.name,all(not name.endswith(('config.json','state.json','state.json.bak','updates.log','bot.lock')) and '.venv/' not in name and 'testwow/' not in name for name in names))
print('Pilot source workflow:',failed,'failed')
sys.exit(bool(failed))
