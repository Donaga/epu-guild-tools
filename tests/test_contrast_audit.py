"""Contrast arithmetic and real paint/state audit regression checks."""
from simcore import *
from contrast_audit import ratio,capture
check('black white reference ratio',abs(ratio((0,0,0),(1,1,1))-21)<1e-10)
check('identical colors ratio one',ratio((.3,.4,.5),(.3,.4,.5))==1)
check('ratio is symmetric',ratio((.1,.2,.3),(.8,.7,.6))==ratio((.8,.7,.6),(.1,.2,.3)))
check('sRGB breakpoint reference',abs(ratio((.04045,)*3,(0,)*3)-1.0626160990712074)<1e-10)
try:
    ratio((2,0,0),(0,0,0));valid=False
except ValueError:
    valid=True
check('invalid channel cannot yield credible ratio',valid)
A,rows=capture()
by={r['surface']:r for r in rows}
check('actual button painter measured all six states',len([r for r in rows if 'boundary' in r])==6)
check('active button state text meets audit 4.5 reference',all(by[k]['text']>=4.5 for k in ('normal','hover','selected','selected hover','accent')))
check('selected mark is present without changing label',by['selected']['marked'] and not by['normal']['marked'] and by['normal']['label']==by['selected']['label'])
check('audit keeps disabled separate from active reference',by['disabled']['text']>1 and not by['disabled']['marked'])
A.ex("""
local old=__ns.InterfaceColors
local oldText={unpack(button.text.auditRGB)}
__ns.InterfaceColors={text={0,0,0},panel={1,1,1}}
button:GetScript('OnEnable')(button)
replacementIgnored=button.bg.auditRGB[1]~=1
__ns.InterfaceColors=old
local before=button.bg.auditRGB[1];local original=old.gold[1]
old.gold[1]=.123
staleBeforePaint=button.bg.auditRGB[1]==before
button:GetScript('OnEnable')(button)
sharedRepaint=button.bg.auditRGB[1]==.123
old.gold[1]=original
""")
check('replacing exported palette does not replace captured main palette',A.ev('replacementIgnored'))
check('in-place mutation leaves previously painted texture stale',A.ev('staleBeforePaint'))
check('independent factory button also consumes shared mutated palette on repaint',A.ev('sharedRepaint'))
A.ex("""
__ns.UI:Show();__ns.UI:SetView('requests');__ns.UI.state.requests.filter='all'
statusLabels={}
for _,state in ipairs({'pending','approved','filled','rejected','cancelled'}) do
 __ns.G().requests={a={who='Chris Baker',item=2589,qty=1,status=state,t=__now}}
 __ns.UI:Refresh()
 statusLabels[state]=__ns.UI.rows[1].pill.text:GetText()
end
""")
check('actual request pills retain five distinct textual states',A.ev('(function() local seen={} local n=0 for _,label in pairs(statusLabels) do if seen[label] or label=="" then return false end seen[label]=true;n=n+1 end return n==5 end)()'))
check('no runtime errors in actual paint callbacks',A.ev('(__errors or 0)==0'))
sys.exit(bool(check.failed))
