"""B07 action-time guards, using disposable bank fixtures and real vault callbacks."""
from simcore import *


def fixture():
    a = Client('Chris Baker')
    a.ex("""
__advance(120)
__gb={{{2589,20}},{{2589,5}}}; __tabName='Cloth'; __left=3; __view=true; __deposit=true
GetGuildBankTabInfo=function(tab) return __tabName..tab,'icon',__view,__deposit,5,__left end
GetGuildBankItemInfo=function(tab,slot) local x=__gb[tab][slot]; if x then return 'icon',x[2],__locked end; return nil,nil,__locked end
__actions=0
AutoStoreGuildBankItem=function() __actions=__actions+1 end
PickupGuildBankItem=function() __actions=__actions+1 end
__fire('GUILDBANKFRAME_OPENED'); __advance(2); __ns.OpenGuildVault()
for _,w in ipairs(EPUGuildVault.pool.used) do if w.entry and w.entry.id==2589 then __button=w end end
function __click() __button:GetScript('OnClick')(__button,'RightButton') end
function __drag() __button:GetScript('OnDragStart')(__button) end
__messages={}; __ns.Print=function(s) __messages[#__messages+1]=s end
""")
    return a


for label, change, reason in [
    ('closed bank', "__fire('GUILDBANKFRAME_CLOSED')", 'visit changed'),
    ('reopened visit', "__fire('GUILDBANKFRAME_CLOSED'); __fire('GUILDBANKFRAME_OPENED')", 'visit changed'),
    ('renamed tabs', "__tabName='New name'", 'name changed'),
    ('revoked visibility', '__view=false', 'no longer view'),
    ('exhausted withdrawals', '__left=0', 'no withdrawals'),
    ('unknown allowance', '__left=nil', 'allowance is unavailable'),
    ('locked slots', '__locked=true', 'locked'),
    ('loading tabs', 'local old=__ns.GuildBankLiveStacks; __ns.GuildBankLiveStacks=function() local s,t,p=old(); for _,v in pairs(t) do v.loaded=false end; return s,t,p end', 'to load'),
    ('replaced item', '__gb[1][1]={14047,20}; __gb[2][1]={14047,5}', 'slot changed'),
    ('changed quantity', '__gb[1][1][2]=19; __gb[2][1][2]=4', 'slot changed'),
]:
    for action in ['__click()', '__drag()']:
        a = fixture()
        a.ex(change + '; ' + action)
        check(label + ' blocks ' + action, a.ev('__actions') == 0 and reason in a.ev('__messages[#__messages]'))

for allowance in [3, -1]:
    a = fixture()
    a.ex('__left=' + str(allowance) + '; __click()')
    check('valid allowance submits once: ' + str(allowance), a.ev('__actions') == 1)

a = fixture()
a.ex("__gb[1][1]={14047,20}; __click()")
check('unchanged alternate stack is still usable', a.ev('__actions') == 1)

for label, switch, reason in [
    ('permission change during tab switch', '__left=0', 'no withdrawals'),
    ('bank closes during tab switch', "__fire('GUILDBANKFRAME_CLOSED')", 'visit changed'),
    ('lock during tab switch', '__locked=true', 'locked'),
    ('cursor occupied during tab switch', '__cursor={2589,1}', 'Clear the cursor'),
    ('tab switch fails', '__gbTab=2', 'did not switch'),
]:
    a = fixture()
    a.ex('__gbTab=2; SetCurrentGuildBankTab=function(t) __gbTab=t; ' + switch + ' end; __click()')
    check(label, a.ev('__actions') == 0 and reason in a.ev('__messages[#__messages]'))

for label, change, reason in [
    ('deposit permission revoked', '__deposit=false', 'deposit'),
    ('deposit permission unknown', '__deposit=nil', 'permission'),
    ('deposit target locked', '__locked=true', 'locked'),
    ('deposit bank closed', "__fire('GUILDBANKFRAME_CLOSED')", 'Open the guild bank'),
]:
    a = fixture()
    a.ex('__cursor={2589,1}; ' + change + '; __ok=__ns.GuildVaultDeposit()')
    check(label, a.ev('__ok') is False and a.ev('__actions') == 0 and reason.lower() in a.ev('__messages[#__messages]').lower())

for label, change in [
    ('name', "__tabName='Renamed'"),
    ('permission', '__deposit=false'),
    ('lock', '__locked=true'),
    ('cursor', '__cursor={14047,1}'),
    ('closed bank', "__fire('GUILDBANKFRAME_CLOSED')"),
    ('failed switch', '__gbTab=2'),
    ('target', '__gb[1][2]={14047,20}'),
]:
    a = fixture()
    a.ex('__cursor={2589,1}; __gbTab=2; SetCurrentGuildBankTab=function(t) __gbTab=t; ' + change + ' end; __ok=__ns.GuildVaultDeposit()')
    check('deposit rechecks ' + label + ' after switching', a.ev('__ok') is False and a.ev('__actions') == 0)

a = fixture()
a.ex('__cursor={2589,1}; __ok,__tab,__slot,__status=__ns.GuildVaultDeposit()')
check('accepted deposit reports request only even if server does nothing', a.ev('__ok') and a.ev('__actions') == 1 and a.ev('__status') == 'requested' and a.ev('__gb[1][1][2]') == 20)
check('no success message on unconfirmed deposit', a.ev('#__messages') == 0)
check('no Lua errors', (a.ev('__errors') or 0) == 0)
sys.exit(1 if check.failed else 0)
