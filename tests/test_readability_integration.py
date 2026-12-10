"""Actual main UI and D04 graph rendering with synthetic font/anchor measurements."""
from simcore import *
from readability_fixture import client
from time import perf_counter
A=client()
A.ex(r'''
local mt=getmetatable(UIParent)
mt.SetPoint=function(self,...) self._points=self._points or {}; self._points[#self._points+1]={...} end
mt.ClearAllPoints=function(self) self._points={} end
mt.GetPoint=function(self,i) return unpack((self._points or {})[i or 1] or {}) end
mt.SetWordWrap=function(self,v) self._wrap=v end
local function plain(s) return (s or ''):gsub('|c%x%x%x%x%x%x%x%x',''):gsub('|r',''):gsub('|H.-|h(.-)|h','%1') end
mt.GetStringWidth=function(self) return #plain(self:GetText())*((self._font or {})[2] or 12)*.55 end
mt.GetUnboundedStringWidth=mt.GetStringWidth
mt.GetStringHeight=function(self)
 local size=(self._font or {})[2] or 12; local n=0
 for line in (plain(self:GetText())..'\n'):gmatch('(.-)\n') do
  n=n+(self._wrap and math.max(1,math.ceil(#line*size*.55/math.max(1,self._w or 400))) or 1)
 end
 return n*(size+2)
end
__ns.G().bank={Alt={items={[2589]=30,[4306]=4},v=__now}}
__ITEMS[2589]='Extremely long translated linen cloth item name for wrapping and layout verification'
__ns.UI:Show(); __ns.UI:SetView('bank')
list=__ns.UI.rows[1]:GetParent(); listScroll=list:GetParent(); listScroll:SetWidth(240); listScroll:SetHeight(130)
__ns.UI:Refresh()
normalHeight=__ns.UI.rows[1]:GetHeight(); normalFont=select(2,__ns.UI.rows[1].title:GetFont())
__ns.OpenReadabilitySettings(); EPUGuildReadability.buttons.larger:Click()
''')
def ok(label,expr): check(label,A.ev(expr))
ok('actual selected size reaches existing main row fonts','select(2,__ns.UI.rows[1].title:GetFont())==16 and normalFont==12')
ok('main paragraphs and composer inputs are participating','select(2,__ns.UI.itemBox:GetFont())==16 and __ns.UI.itemBox:GetHeight()==30')
ok('larger wrapped bank rows reserve measured title and subtitle heights','(function() local r=__ns.UI.rows[1];return r:GetHeight()>normalHeight and r:GetHeight()>=r.title:GetStringHeight()+r.sub:GetStringHeight()+16 end)()')
ok('list child accumulates variable row heights','(function() local h=0 for _,r in ipairs(__ns.UI.rows) do if r:IsShown() then h=h+r:GetHeight() end end return list:GetHeight()==h end)()')
A.ex('''__ns.UI:SetView('requests');__ns.UI:SetSize(620,470); __ns.UI:Layout();__ns.UI.itemBox:GetParent():SetWidth(__ns.UI.mainWidth);__ns.UI:Layout()
composer=__ns.UI.itemBox:GetParent()
''')
ok('narrow larger composer wraps into two rows','composer:GetHeight()==78 and __ns.UI.noteBox._points[1][3]<__ns.UI.itemBox._points[1][3]')
ok('large composer first row fits measured available width','__ns.UI.itemBox:GetWidth()+__ns.UI.qtyBox:GetWidth()+__ns.UI.action:GetWidth()+32<=composer:GetWidth()')
A.ex('''__ns.UI:SetView('recipes'); bar=__ns.UI.bars.recipes
for i=1,8 do bar:Add(__ns.InterfaceButton(bar,'Very long translated filter label '..i,180,22),'left') end
__ns.UI.mainWidth=240;__ns.UI:Refresh()
''')
ok('adopted external toolbar labels opt into actual main settings','select(2,bar.controls[#bar.controls].button.text:GetFont())==16')
ok('narrow toolbar reflows long labels into multiple rows','bar.rowCount>2 and bar.rowStep>28')
ok('toolbar rows and height cover wrapped controls','(function() for _,w in pairs(bar.rowWidths) do if w>240 then return false end end for _,e in ipairs(bar.controls) do if e.button:IsShown() and e.button:GetHeight()<e.button.text:GetStringHeight()+8 then return false end end return bar:GetParent():GetHeight()>=6+bar.rowCount*bar.rowStep end)()')
A.ex('''__ns.UI:OpenDetails('item',2589); d=__ns.UI.details
d:Reset(nil,nil,'A long title','Subtitle'); d.textFont={'Fonts/Chat.ttf',19,'OUTLINE'}; custom=d:Text('Custom chat reading size')
__ns.UI:Hide(); EPUGuildReadability.buttons.standard:Click()
''')
ok('preference change leaves explicit custom chat font intact','select(1,custom:GetFont())=="Fonts/Chat.ttf" and select(2,custom:GetFont())==19')
A.ex("d:Reset(nil,nil,'Normal details',''); regular=d:Text('Normal body'); d:Finish()")
ok('pooled paragraph resets custom path and base size','regular==custom and select(2,regular:GetFont())==11 and select(1,regular:GetFont())~="Fonts/Chat.ttf"')
A.ex('''independent=__ns.InterfaceFont(UIParent,17); independent:SetFont('Fonts/Independent.ttf',17,'OUTLINE')
__ns.cdb.readability={version=1,textSize='larger'}; __fire('PLAYER_LOGIN')
d:Reset(nil,nil,'Details',''); paragraph=d:Text(string.rep('Long explanatory paragraph ',18));d:Buttons({{'A very long action label that must wrap inside the details panel',function() end}});d:Finish()
''')
ok('login reapplies persisted character choice to pre-existing main fonts','select(2,__ns.UI.itemBox:GetFont())==16')
ok('independent configured font remains excluded','select(1,independent:GetFont())=="Fonts/Independent.ttf" and select(2,independent:GetFont())==17')
ok('paragraph uses larger body size and measured scroll content','select(2,paragraph:GetFont())==15 and paragraph:GetHeight()==paragraph:GetStringHeight() and d.body:GetHeight()>paragraph:GetHeight()')
ok('long detail buttons fit and reserve wrapped text height','d.pools.btn[1]:GetWidth()<=d.panelWidth-28 and d.pools.btn[1]:GetHeight()>=d.pools.btn[1].text:GetStringHeight()+8')
A.ex('''__ns.UI:Show(); __ns.UI:SetView('requests');__ns.G().requests={r={who='Chris Baker',item=2589,qty=1,status='approved',t=__now}};__ns.UI:Refresh()''')
ok('key request state remains explicit text','__ns.UI.rows[1].pill.text:GetText()=="Approved"')
A.ex('''__ns.UI:SetView('bank');__ns.SetReadabilitySize('standard');__ns.UI:Refresh()
standardAgain=__ns.UI.rows[1]:GetHeight()
''')
ok('standard restores original row font and default height','select(2,__ns.UI.rows[1].title:GetFont())==12 and standardAgain==40')
A.ex("__ns.UI:SetView('requests')")
ok('standard restores composer height and input size','composer:GetHeight()==36 and __ns.UI.itemBox:GetHeight()==22')
A.ex('''__ns.UI:SetView('bank'); __ns.SetReadabilitySize('larger'); __ns.SetReadabilitySize('standard')
__ns.UI:Refresh(); warm=made; passes=__ns.UI.readabilityPasses
for i=1,20 do __ns.UI:Refresh() end
''')
ok('ordinary refresh does not traverse the font registry','__ns.UI.readabilityPasses==passes')
ok('ordinary refresh allocates no widgets after warmup','made==warm')
profile_start=perf_counter()
A.ex('''local mt=getmetatable(UIParent);mt.GetChildren=function() error('recursive traversal') end;mt.GetRegions=function() error('recursive traversal') end
warm=made
for i=1,20 do __ns.SetReadabilitySize('larger');__ns.SetReadabilitySize('standard') end
''')
print('Fixture: 40 explicit font changes %.3f ms/change, %d registered fonts, no widget growth' % ((perf_counter()-profile_start)*1000/40,A.ev('__ns.UI.readabilityFontVisits')))
ok('repeated real settings changes reuse main widgets without recursion','made==warm')
A.ex('listScroll:SetVerticalScroll(10000); __ns.UI.search:SetText("unmatchedxxxxxxxx")')
ok('shortened search results clamp list scroll','listScroll:GetVerticalScroll()==0')
A.ex("__ns.UI.search:SetText(''); __ns.UI:Hide()")

# Gold: real marks, legend callbacks, exact existing totals, and historical controls.
A.ex('''
__ns.db.goldTracker={entries={
 {t=time()-5,who='Chris Baker',realm='Forever',cat='vendor',delta=-10000},
 {t=time()-4,who='Chris Baker',realm='Forever',cat='repair',delta=-3000},
 {t=time()-3,who='Chris Baker',realm='Forever',cat='training',delta=-1},
 {t=time()-2,who='Chris Baker',realm='Forever',cat='loot',delta=20000}},hourly={},daily={},budgets={enabled=true,dailyGold=123,weeklyGold=456}}
__ns.OpenGoldTracker(); gold=EPUGuildGoldTracker
function goldFrame(tag) for _,w in ipairs(gold.pool.used) do if w.epuPoolKind=='frame:'..tag then return w end end end
function goldButton(label) for _,w in ipairs(gold.pool.used) do if w.GetText and w:GetText()==label and w:GetScript('OnClick') then return w end end end
before=__ns.Canonical(__ns.db.goldTracker); __ns.SetReadabilitySize('larger')
pie=goldFrame('pie'); trend=goldFrame('trend'); bars=goldFrame('bars')
''')
ok('gold window participates without changing stored totals or budgets','select(2,gold.TitleText:GetFont())==20 and __ns.Canonical(__ns.db.goldTracker)==before')
ok('gold row controls fit the 480 pixel panel at largest size','(function() for _,w in ipairs(gold.pool.used) do if w.epuPoolKind:find("button:",1,true) and w._points then local p=w._points[1];if type(p[2])=="number" and p[2]+w:GetWidth()>480 then return false end end end return true end)()')
ok('every positive pie category including tiny share has actual segments and numbered callout','(function() local seg,mark={},{};local n=0 for _,w in ipairs(pie.epuPool.used) do if w.epuPoolKind=="texture:ARTWORK:segment" then seg[w.goldSlice]=true;n=n+1 elseif w.epuPoolKind=="font:11:slice-number" then mark[w.goldSlice]=w.goldLegendIndex end end return n==90 and seg.training and mark.training and seg.vendor and mark.vendor and seg.repair and mark.repair end)()')
ok('pie legend indices match actual callouts and leader lines','(function() local mark,hit={},{};local leaders=0 for _,w in ipairs(pie.epuPool.used) do if w.epuPoolKind=="font:11:slice-number" then mark[w.goldSlice]=w.goldLegendIndex elseif w.epuPoolKind=="frame:slice-legend-hit" then hit[w.goldSlice.id]=w.goldSlice.index elseif w.epuPoolKind=="texture:ARTWORK:leader" then leaders=leaders+1 end end for id,i in pairs(mark) do if hit[id]~=i then return false end end return leaders==3 end)()')
A.ex('''for _,w in ipairs(pie.epuPool.used) do if w.epuPoolKind=='frame:slice-legend-hit' and w.goldSlice.id=='training' then
 GameTooltip._lines={};w:GetScript('OnEnter')(w);sliceTip=GameTooltip:GetText()..' / '..table.concat(GameTooltip._lines,' / ')
end end''')
ok('real tiny-slice legend hover identifies its numbered category and recorded amount','sliceTip:find("Training",1,true)~=nil and sliceTip:find("Recorded spending",1,true)~=nil and sliceTip:find("1c",1,true)~=nil')
ok('spending bars retain adjacent text labels and spatially aligned marks','(function() local labels,marks={},{} for _,w in ipairs(bars.epuPool.used) do if w.goldCategory then if w.epuPoolKind:find("font:",1,true) then labels[w.goldCategory]=w else marks[w.goldCategory]=w end end end for id,label in pairs(labels) do if not marks[id] or label._points[1][3]~=marks[id]._points[1][3]+1 then return false end end return labels.training~=nil end)()')
ok('trend actual income marks are left of expense marks in every bucket','(function() for _,h in ipairs(trend.epuPool.used) do if h.goldTrend then local a,b=h.goldIncomeMark._points[1],h.goldExpenseMark._points[1];if a[4]>=b[4] or a[5]~=b[5] then return false end end end return true end)()')
A.ex('''for _,h in ipairs(trend.epuPool.used) do if h.goldTrend and h.goldTrend.inc>0 then GameTooltip._lines={};h:GetScript('OnEnter')(h);trendTip=table.concat(GameTooltip._lines,' / ') end end''')
ok('actual trend hover explicitly identifies left income and right expense','trendTip:find("Left bar - Gold in:",1,true)~=nil and trendTip:find("Right bar - Gold out:",1,true)~=nil')
ok('trend heading explains spatial series without color','(function() for _,w in ipairs(gold.pool.used) do if w.GetText and w:GetText()=="Gold trend: In = left bar; Out = right bar" then return true end end end)()')
A.ex('''goldButton('30 days'):Click();goldButton('7 days'):Click();goldButton('24 hours'):Click();goldButton('7 days'):Click()
__ns.SetReadabilitySize('standard');__ns.SetReadabilitySize('larger');warmGold=gold.pool:Made();warmAll=made
for i=1,12 do __ns.SetReadabilitySize('standard');__ns.SetReadabilitySize('larger');gold:Refresh() end
''')
ok('gold larger/default refresh and graph pools stop growing after warmup','gold.pool:Made()==warmGold and made==warmAll')
A.ex('gold.scroll:SetVerticalScroll(99999);__ns.SetReadabilitySize("standard")')
ok('gold scroll clamps after text-size shrink','gold.scroll:GetVerticalScroll()<=math.max(0,gold.child:GetHeight()-gold.scroll:GetHeight())')
ok('gold controls keep clear confirmation explicit','goldButton("Clear History")~=nil and gold.goldClearPending==nil')
ok('no addon runtime errors','(__errors or 0)==0')
sys.exit(bool(check.failed))
