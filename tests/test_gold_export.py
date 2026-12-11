"""Manual CSV exports reconcile all retained tiers without inventing transactions."""
import csv
import io
from simcore import *
A=Client('Chris Baker')
A.ex("""
__ns.db.goldTracker={entries={
 {t=time()-10,who='Chris Baker',realm='Forever',cat='loot',delta=100},
 {t=time()-9,who='Pip Baker',realm='',cat='vendor',delta=-50},
 {t=time()-8,who='Chris Baker',realm='Forever',cat='alts',delta=300},
 {t=time()-7,who='Other Character',realm='Elsewhere',cat='loot',delta=9000}},
 hourly={[time()-7200]={Forever={['Chris Baker']={loot={700,0},repair={0,200}}},['']={['Pip Baker']={auction={600,20}}}}},
 daily={[1]={ends=86401,totals={Forever={['Chris Baker']={vendor={900,500},guildbank={50,70}},['Pip Baker']={loot={1000,0}}}}}},
 budgets={enabled=true,dailyGold=123,weeklyGold=456,warnChat=false}}
__entries=__ns.db.goldTracker.entries;__hours=__ns.db.goldTracker.hourly;__days=__ns.db.goldTracker.daily
""")
def export(char_only=False):
    result=A.ev('__ns.GoldHistoryCSV('+str(char_only).lower()+')')
    assert result[0] is not None
    return list(csv.DictReader(io.StringIO(result[0]))),result[1]
def reconcile(char_only=False):
    rows,count=export(char_only)
    totals=[0,0,0,0]
    bycat={}
    for r in rows:
        inc,exp=int(r['in_copper']),int(r['out_copper'])
        offset=2 if r['is_transfer']=='true' else 0
        totals[offset]+=inc;totals[offset+1]+=exp
        cat=bycat.setdefault(r['category'],[0,0]);cat[0]+=inc;cat[1]+=exp
    expected=A.ev('(function() local s=__ns.GetGoldSummary(0,'+str(char_only).lower()+');return s.income,s.expense,s.transferIn,s.transferOut end)()')
    ok=tuple(totals)==tuple(expected) and count==len(rows)
    for cat,tot in bycat.items():
        ok=ok and tuple(tot)==tuple(A.ev('(function() local s=__ns.GetGoldSummary(0,'+str(char_only).lower()+');return s.byCat["'+cat+'"].inc,s.byCat["'+cat+'"].exp end)()'))
    return ok
check('mixed raw/hour/day export reconciles income spending transfers and categories',reconcile())
check('character-only export reconciles all tiers and categories',reconcile(True))
rows,count=export()
check('CSV distinguishes every retained precision',set(r['precision'] for r in rows)=={'transaction','hour','day'})
check('realms filter identically while blank realm records are retained',all(r['realm']!='Elsewhere' for r in rows) and any(r['realm']=='' for r in rows))
check('archived days keep stored ends instead of inventing hours',all(r['end_exclusive_epoch']=='86401' for r in rows if r['precision']=='day'))
check('transactions have no invented period end',all(not r['end_exclusive_epoch'] for r in rows if r['precision']=='transaction'))
check('all currency values use exact copper',all(int(r['net_copper'])==int(r['in_copper'])-int(r['out_copper']) for r in rows))
check('CSV generation is deterministic',A.ev('__ns.GoldHistoryCSV(false)')==A.ev('__ns.GoldHistoryCSV(false)'))
check('export leaves history tables and budgets intact',A.ev('__entries==__ns.db.goldTracker.entries and __hours==__ns.db.goldTracker.hourly and __days==__ns.db.goldTracker.daily and __ns.db.goldTracker.budgets.dailyGold==123'))
A.ex('GetRealmName=function() return "" end')
check('unknown current realm includes all saved realms consistently',reconcile() and any(r['realm']=='Elsewhere' for r in export()[0]))
A.ex("""
__ns.db.goldTracker.entries[# __ns.db.goldTracker.entries+1]={t=time(),who='Pip, "The\\nAlt"',realm='',cat='loot',delta=1}
__ns.db.goldTracker.entries[# __ns.db.goldTracker.entries+1]={t=time(),who='=FORMULA()',realm='',cat='loot',delta=2}
""")
rows,_=export()
check('CSV quoting round-trips commas quotes and line breaks',any(r['character']=='Pip, "The\nAlt"' for r in rows))
check('spreadsheet formula-like text labels are inert',any(r['character']=="'=FORMULA()" for r in rows))
check('raw contributions are counted once alongside summary tiers',sum(int(r['in_copper']) for r in rows if r['precision']=='transaction')==9403)
A.ex("""
__copy=nil; __ns.ShowCopy=function(text,title) __copy={text=text,title=title} end
__ns.OpenGoldTracker()
function __clickGoldExport(label)
 for _,w in ipairs(EPUGuildGoldTracker.pool.used) do
  if w.GetText and w:GetText()==label and w:GetScript('OnClick') then w:Click(); return true end
 end
end
""")
check('opening gold tracker does not export automatically',A.ev('__copy') is None)
A.ex('__clickGoldExport("Export All CSV")')
check('explicit button opens manual copy with all-history scope',A.ev('__copy.title').startswith('Gold CSV: All / all alts') and 'schema,precision' in A.ev('__copy.text'))
A.ex('__clickGoldExport("All Alts"); __clickGoldExport("Export All CSV")')
check('export button follows selected character scope',all(r['character']=='Chris Baker' for r in csv.DictReader(io.StringIO(A.ev('__copy.text')))))
A.ex('__ns.db.goldTracker.daily[1].ends=nil')
check('malformed day precision aborts without partial CSV',A.ev('__ns.GoldHistoryCSV(false)')[0] is None)
check('corrupt export does not clear data',A.ev('__days==__ns.db.goldTracker.daily and #__ns.db.goldTracker.entries==6'))
A.ex('__ns.db.goldTracker={entries={},hourly={},daily={},budgets={}}')
rows,count=export()
check('empty history exports only a valid header',rows==[] and count==0)
check('no runtime errors',(A.ev('__errors') or 0)==0)
sys.exit(1 if check.failed else 0)
