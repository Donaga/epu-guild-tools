"""Actual scoped paints, preference controls, recycling and recipe semantics."""
from simcore import *
from readability_fixture import client
from time import perf_counter
def ratio(a,b):
    def lum(rgb):
        return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),rgb))
    x,y=sorted((lum(a),lum(b)))
    return (y+.05)/(x+.05)
def rgb(expr):
    t=A.ev(expr);return tuple(t[i] for i in (1,2,3))
check('contrast reference black white is 21',ratio((0,0,0),(1,1,1))==21)
A=client(colors=True)
def ok(label,expr): check(label,A.ev(expr))
A.ex("""
__ns.UI:Show();__ns.UI:SetView('requests');__ns.OpenReadabilitySettings();w=EPUGuildReadability
exported=__ns.Canonical(__ns.InterfaceColors)
external=__ns.InterfaceButton(UIParent,'Independent',100,22)
input=__ns.UI.itemBox;button=__ns.UI.action
normal=__ns.Canonical({input.bg.rgb,input.edges[1].rgb,button.bg.rgb,button.text.rgb})
__ns.SetReadabilitySize('larger');w.contrast:Click()
""")
ok('actual contrast control persists high without losing text size','__ns.ReadabilityContrast()=="high" and __ns.ReadabilitySize()=="larger" and w.contrast:GetText():find("High",1,true)~=nil')
check('actual high input boundary exceeds 3 to 1',ratio(rgb('input.bg.rgb'),rgb('input.edges[1].rgb'))>=3)
ok('existing input background and edges repaint immediately','input.bg.rgb[1]==0 and input.edges[1].rgb[1]==.7')
ok('exported palette and existing independent button stay standard','__ns.Canonical(__ns.InterfaceColors)==exported and external.bg.rgb[1]==__ns.InterfaceColors.panel[1]')
A.ex("""external:GetScript('OnEnter')(external);newExternal=__ns.InterfaceInput(UIParent,100,'Independent')
button:GetScript('OnEnter')(button);button:SetOn(true)
""")
ok('independent hover and new independent input stay standard','external.bg.rgb[1]==__ns.InterfaceColors.hover[1] and newExternal.bg.rgb[1]==__ns.InterfaceColors.input[1]')
ok('selected hover uses private high palette with visible selection mark','button.bg.rgb[1]==.14 and button.mark:IsShown()')
check('actual selected hover text and mark exceed contrast references',ratio(rgb('button.bg.rgb'),rgb('button.text.rgb'))>=4.5 and ratio(rgb('button.bg.rgb'),rgb('button.mark.rgb'))>=3)
A.ex("button:GetScript('OnDisable')(button)")
ok('disabled painter uses scoped contrast text','button.text.rgb[1]==.7 and not button.mark:IsShown()')
A.ex("button:GetScript('OnEnable')(button);button:SetOn(false);button:GetScript('OnLeave')(button)")
A.ex("""d=__ns.UI.details;d:Reset(nil,nil,'Test','');d.textFont={'Fonts/Chat.ttf',19,''}
chat=d:Text('Custom text |cff123456colored link|r');chatRGB=__ns.Canonical(chat.rgb)
__ns.UI:Hide();__ns.SetReadabilityContrast('standard');__ns.SetReadabilityContrast('high')
""")
ok('custom paragraph color font and inline markup survive contrast changes','__ns.Canonical(chat.rgb)==chatRGB and select(1,chat:GetFont())=="Fonts/Chat.ttf" and chat:GetText():find("|cff123456",1,true)~=nil')
A.ex("d:Reset(nil,nil,'Normal','');body=d:Text('Ordinary paragraph');field=d:Field('Quantity',1);d:Finish()")
ok('pooled paragraph resets to high semantic text and new field has high edge','body==chat and body.rgb[1]==1 and field.edges[1].rgb[1]==.7')
A.ex("__ns.SetReadabilityContrast('standard')")
ok('existing pooled paragraph restores default semantic color','body.rgb[1]==__ns.InterfaceColors.text[1]')
A.ex("input.IsProtected=function() return true end;protectedRGB=__ns.Canonical(input.rgb);__ns.SetReadabilityContrast('high');protectedKept=__ns.Canonical(input.rgb)==protectedRGB;input.IsProtected=nil;__ns.SetReadabilityContrast('standard')")
ok('protected input is excluded from registry repaint','protectedKept')
ok('default restoration matches original controls','__ns.Canonical({input.bg.rgb,input.edges[1].rgb,button.bg.rgb,button.text.rgb})==normal')
A.ex("__ns.SetReadabilityContrast('high');__ns.SetReadabilitySize('large')")
ok('text size change preserves contrast choice','__ns.ReadabilityContrast()=="high" and __ns.ReadabilitySize()=="large"')
A.ex("saved=__ns.cdb.readability;__ns.cdb.readability={version=99,contrast='future',textSize='future'}")
ok('future preferences survive both setters','not __ns.SetReadabilityContrast("standard") and not __ns.SetReadabilitySize("standard") and __ns.cdb.readability.version==99')
A.ex("__ns.cdb.readability=saved;issecretvalue=function(v) return v=='secret' end")
ok('invalid and secret contrast values rejected','not __ns.SetReadabilityContrast("secret") and not __ns.SetReadabilityContrast("blue")')
A.ex("issecretvalue=nil;__ns.SetReadabilityContrast('standard');__ns.cdb.readability.contrast='high';__fire('PLAYER_LOGIN')")
ok('login applies persisted high palette to existing controls','input.edges[1].rgb[1]==.7')
profile_start=perf_counter()
A.ex("""
__ns.UI:Show();__ns.UI:SetView('requests');__ns.SetReadabilityContrast('standard');__ns.SetReadabilityContrast('high')
local mt=getmetatable(UIParent);mt.GetChildren=function() error('frame walk') end;mt.GetRegions=function() error('region walk') end
warm=made;warmPaint=__ns.UI.contrastPaintVisits;passes=__ns.UI.contrastPaintPasses
for i=1,20 do __ns.UI:Refresh() end
normalPasses=__ns.UI.contrastPaintPasses
for i=1,30 do __ns.SetReadabilityContrast('standard');__ns.SetReadabilityContrast('high') end
""")
print('Fixture: warmup + 20 refreshes + 60 contrast changes %.3f ms; %d live painters' % ((perf_counter()-profile_start)*1000,A.ev('__ns.UI.contrastPaintVisits')))
ok('ordinary refresh does not traverse contrast registry','normalPasses==passes')
ok('repeated actual contrast changes do not allocate widgets or walk trees','made==warm and __ns.UI.contrastPaintPasses==passes+60 and __ns.UI.contrastPaintVisits<=warmPaint')
# Source data keys follow the existing recipe index contract.
A.ex("""
__ns.G().recipes={}
for i,diff in ipairs({'o','y','g'}) do
 local who='Crafter '..i;__ns.roster[who]={online=i==1}
 __ns.G().recipes[who]={t=__now,profs={Tailoring={rank=100,items={30000+i},diff={['item:'..(30000+i)]=diff}}}}
end
__ns.recipeIndex=nil;__ns.UI:SetView('recipes');recipeText={}
for _,r in ipairs(__ns.UI.rows) do if r:IsShown() and r.data.item then recipeText[r.data.item]=r.sub:GetText():gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r','') end end
""")
for item,label in [(30001,'always'),(30002,'usually'),(30003,'sometimes')]:
    ok('actual recipe row preserves '+label+' likelihood without color',f'recipeText[{item}] and recipeText[{item}]:find("[skill-up: {label}]",1,true)~=nil')
ok('actual recipe rows explicitly distinguish observed online status','recipeText[30001]:find("[online]",1,true)~=nil and recipeText[30002]:find("[not seen online]",1,true)~=nil')
A.ex("quality=__ns.Canonical(__ns.UI.rows[1].title.rgb);__ns.SetReadabilityContrast('standard');__ns.SetReadabilityContrast('high')")
ok('item quality title color is excluded from semantic repaint','__ns.Canonical(__ns.UI.rows[1].title.rgb)==quality')
ok('recipe footer no longer requires color interpretation','not __ns.UI.footerText:GetText():find("Green = online",1,true)')
for locale,reject in [('zhCN',False),('koKR',False),('enUS',True)]:
    c=client(locale,reject,colors=True);c.ex('__ns.SetReadabilityContrast("high");__ns.UI:Show()')
    check(locale+' contrast keeps locale/fallback font',c.ev('select(1,__ns.UI.itemBox:GetFont())=="Fonts/Locale.ttf"'))
ok('no runtime errors','(__errors or 0)==0')
sys.exit(bool(check.failed))
