"""B06/C06 visible controls reconcile data and revalidate retained actions."""
from simcore import *
A=Client('Chris Baker');clients[A.name]=A;tick(20)
A.ex('''local g=__ns.G()
g.bank={Alt={items={[2589]=20},v=__now,bankTime=__now-3600}}
g.requests={prep={who=__ns.me,item=2589,qty=5,status='approved',t=__now,u=__now}}
__ns.db.personalTrackers={consumables={{id=2589,name='Cloth',target=10}},lockouts={}}
GetItemCount=function(item) return item==2589 and 4 or 0 end;C_Item=nil
__ns.UI:Show();__ns.UI:SetView('bank');__ns.UI:OpenDetails('item',2589)
function __text() local d=__ns.UI.details;local t={} for i=1,d.used.text do t[#t+1]=d.pools.text[i]:GetText() end return table.concat(t,' / ') end
function __button(label) local d=__ns.UI.details for i=1,d.used.btn do local b=d.pools.btn[i] if b.text:GetText()==label then return b end end end
__button('Availability details'):Click()
''')
check('bank item entry opens the ledger pane',A.ev('__ns.UI.details.kind')=='itemledger')
check('ledger explains canonical physical/request arithmetic','20 physical - 5 item requests' in A.ev('__text()') and '15 available' in A.ev('__text()'))
check('ledger retains snapshot caveats and donation non-stock rule','snapshot accounting' in A.ev('__text()') and 'stock adjustment 0' in A.ev('__text()'))
A.ex("__retained=__button('Review request'):GetScript('OnClick');__ns.G().requests.prep=nil;__retained()")
check('stale ledger link does not open a deleted request',A.ev('__ns.UI.details.kind')=='itemledger')
A.ex('''__event=__ns.SaveGuildEvent({title='Gnomeregan run',dungeon='gnomeregan',kind='dungeon',starts=__now+3600,minutes=60,slots=5})
__ns.G().requests.prep={who=__ns.me,item=2589,qty=5,status='approved',t=__now,u=__now}
__ns.UI:SetView('activities');__ns.UI:OpenDetails('runprep',__event)
''')
check('preparation pane renders personal evidence and group context','Your preparation' in A.ev('__text()') and 'Group overview' in A.ev('__text()'))
check('personal shortage and canonical bank evidence are distinct','4 / 10 carried; 6 missing' in A.ev('__text()') and 'Not allocated to you' in A.ev('__text()'))
check('observations explicitly identify timestamps or unknown','Source:' in A.ev('__text()') and 'time unknown' in A.ev('__text()'))
A.ex("__oldLedger=__ns.BankItemLedger;__ns.BankItemLedger=function(item) local l=__oldLedger(item);l.available=0;l.unknownMaterials={{id='unknown craft'}};return l end;__ns.UI:OpenDetails('runprep',__event)")
check('actual preparation text avoids exact availability equation for unresolved crafts','available unknown' in A.ev('__text()') and '= 0 available' not in A.ev('__text()'))
A.ex("__ns.BankItemLedger=__oldLedger;__ns.UI:OpenDetails('runprep',__event)")

A.ex("__button('Review bank supplies'):Click()")
check('actual supply action opens existing item details',A.ev('__ns.UI.details.kind')=='item' and A.ev('__ns.UI.details.key')==2589)
A.ex("__ns.UI:OpenDetails('runprep',__event);__oldAction=__button('Review bank request'):GetScript('OnClick');__ns.G().requests.prep.status='filled';__oldAction()")
check('retained preparation action rejects completed request',A.ev('__ns.UI.details.kind')=='runprep')
check('no runtime errors',A.ev('(__errors or 0)==0'))
sys.exit(1 if check.failed else 0)
