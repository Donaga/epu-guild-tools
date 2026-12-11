"""Composed handler ownership and wire case-sensitivity protect parallel protocol lanes."""
import json
from pathlib import Path
from simcore import *
root=Path(__file__).resolve().parents[1]
registry=json.loads((root/'data/addon_protocols.json').read_text(encoding='utf-8-sig'))
A=Client('Chris Baker');clients[A.name]=A
A.ex('''function __handlerOwners()
 local out={}
 for kind,fn in pairs(__ns.comm) do out[kind]=debug.getinfo(fn,'S').source:match('([^/\\\\]+)$') end
 return out
end''')
owners=A.ev('__handlerOwners()')
check('protocol registry has one-byte case-sensitive identifiers',all(len(k)==1 for k in registry['kinds']))
check('all actual registered handlers have declared owners',all(k in registry['kinds'] and owner in registry['kinds'][k]['owners'] for k,owner in owners.items()))
for kind,entry in registry['kinds'].items():
    if any((root/'EPUGuild'/name).is_file() for name in entry['owners']):
        check('loaded protocol '+kind+' keeps its declared handler owner',owners[kind] in entry['owners'])
A.ex('''__hits={};__oldHandlers={}
for _,kind in ipairs({'M','m','P','p','v','V'}) do
 __oldHandlers[kind]=__ns.comm[kind]
 local key=kind
 __ns.comm[kind]=function() __hits[key]=(__hits[key] or 0)+1 end
 __ns.HandleAddonMessage(__ns.PREFIX,'S'..kind..__ns.Serialize({schema=1}),'GUILD','Tyler Baker')
end
''')
check('real wire decoder preserves application-kind case',all(A.ev('__hits["'+k+'"]')==1 for k in ['M','m','P','p','v','V']))
A.ex("__ns.HandleAddonMessage('wrong','SM'..__ns.Serialize({}),'GUILD','Tyler Baker');__ns.HandleAddonMessage(__ns.PREFIX,'SM'..__ns.Serialize({}),'GUILD',__ns.me)")
check('wrong prefix and self echoes do not reach protocol handler',A.ev('__hits.M')==1)
A.ex("for _,kind in ipairs({'M','m','P','p','v','V'}) do __ns.comm[kind]=__oldHandlers[kind] end")
A.ex("__beforeHits=__ns.Canonical(__hits);__ns.HandleAddonMessage(__ns.PREFIX,'S?'..__ns.Serialize({schema=1}),'GUILD','Tyler Baker')")
check('unregistered application kind is ignored without handler fallback',A.ev('__ns.comm["?"]==nil and __ns.Canonical(__hits)==__beforeHits'))
check('no runtime error in composed protocol guard',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
