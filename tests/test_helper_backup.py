"""Private mapping references cannot redirect or invalidate safe offline recovery."""
import importlib.util, json, pathlib, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'sync-helper'),str(ROOT/'epu-discord')]
import recovery
import saved_backup
checks=0
def check(label,value):
 global checks
 assert value,label
 checks+=1; print('PASS '+label)
with tempfile.TemporaryDirectory() as temp:
 root=pathlib.Path(temp); account=root/'account';account.mkdir();char=root/'character';char.mkdir()
 sources=[account/'EPUGuild.lua',char/'EPUGuild.lua']
 data=[b'EPUGuildDB = { gold = { daily = { [1] = 50 } } }',b'EPUGuildCharDB = { guideBookmarks = { [1] = true } }']
 for path,raw in zip(sources,data):path.write_bytes(raw)
 bundle=root/'backup';result=recovery.create_backup(sources,bundle)
 check('private map matches payload hashes and bundle identity',result['mapping']=='matches')
 check('selection order and account/character variable names remain visible',result['entries'][0]['variable']=='EPUGuildDB' and result['entries'][1]['variable']=='EPUGuildCharDB' and result['entries'][0]['selected_source']==str(sources[0].absolute()))
 check('source map is explicitly not an authenticated restore target','unverified' in recovery.summary(result) and 'never restore targets' in recovery.summary(result))
 before={p:p.read_bytes() for p in bundle.iterdir()}
 recovery.inspect_backup(bundle)
 check('verification changes no backup bytes',before=={p:p.read_bytes() for p in bundle.iterdir()})
 mapping=json.loads((bundle/recovery.MAP_NAME).read_text());mapping['files'][0]['sha256']='0'*64
 (bundle/recovery.MAP_NAME).write_text(json.dumps(mapping))
 check('mismatched payload map rejected without rejecting valid saved data',recovery.inspect_backup(bundle)['mapping']=='mismatch' and saved_backup.verify(bundle)['files'][0]['bytes']==len(data[0]))
 rehearsal=root/'rehearsal';out=recovery.rehearse_backup(bundle,rehearsal)
 check('tampered map cannot redirect rehearsal or change output',out['mapping']=='mismatch' and (rehearsal/'save-001'/'EPUGuild.lua').read_bytes()==data[0] and sources[0].read_bytes()==data[0])
 second=root/'other';second_result=recovery.create_backup(sources,second)
 (bundle/recovery.MAP_NAME).write_bytes((second/recovery.MAP_NAME).read_bytes())
 check('source map cannot be swapped between identical-payload bundles',recovery.inspect_backup(bundle)['mapping']=='mismatch')
 (bundle/recovery.MAP_NAME).unlink()
 check('legacy backup without a map remains verified',recovery.inspect_backup(bundle)['mapping']=='missing')
 first=recovery.new_destination(root,'backup');other=recovery.new_destination(root,'backup')
 check('new offline destination is unique and not created by selection',first!=other and not first.exists() and first.parent==root)
 check('original selected files remain unchanged',all(p.read_bytes()==d for p,d in zip(sources,data)))
print(str(checks)+' recovery mapping checks passed')
