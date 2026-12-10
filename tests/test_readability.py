"""Actual A07 controls, persistence, fallback fonts, explicit scope and bounded refresh."""
from simcore import *
from pathlib import Path

from readability_fixture import client

A=client()
def ok(label,expr): check(label,A.ev(expr))
A.ex("__ns.cdb.privateNote='retain'; __ns.db.settings.scale=1.2; before=__ns.Canonical(__ns.G()); outbound=__ns.Canonical(__out)")
ok('default read does not create preferences','__ns.ReadabilitySize()=="standard" and __ns.cdb.readability==nil')
ok('invalid choices do not write preferences','not __ns.SetReadabilitySize("huge") and __ns.cdb.readability==nil')
A.ex("SlashCmdList.EPUGUILDREADABILITY(); w=EPUGuildReadability")
ok('standalone command opens real preview window','w:IsShown() and w.buttons.large~=nil')
A.ex('w.buttons.large:Click()')
ok('actual large button persists a character preference','__ns.cdb.readability.version==1 and __ns.cdb.readability.textSize=="large"')
ok('actual controls use explicit selected text','w.buttons.large:GetText()=="[Selected] Large" and w.selection:GetText():find("Large",1,true)~=nil')
ok('preview fonts use selected size','select(2,w.sample:GetFont())==16 and select(2,w.input:GetFont())==14 and select(2,w.input.ph:GetFont())==13')
A.ex('w.buttons.larger:Click(); w:Refresh(); w:Refresh()')
ok('repeated refresh never compounds font growth','select(2,w.sample:GetFont())==18 and select(2,w.TitleText:GetFont())==20')
ok('window scale and private settings are preserved','__ns.db.settings.scale==1.2 and __ns.cdb.privateNote=="retain"')
ok('preference changes never write guild state or send','__ns.Canonical(__ns.G())==before and __ns.Canonical(__out)==outbound')
A.ex("w.input:SetText('Zoë — 龍'); w:Refresh()")
ok('preview preserves typed language sample','w.input:GetText()=="Zoë — 龍"')
A.ex('w:Hide(); __ns.OpenReadabilitySettings()')
ok('reopening preserves choice and uses same window','w==EPUGuildReadability and __ns.ReadabilitySize()=="larger"')
A.ex("assert(loadfile('"+ADDON+"/Readability.lua'))('EPUGuild',__ns)")
ok('module reload reads existing saved choice','__ns.ReadabilitySize()=="larger" and __ns.ReadabilityFontSize(12)==16')
# Do not reopen after synthetic module reload: actual game reload recreates all UI.
A.ex('savedCharacter=__ns.cdb; __ns.cdb={}; other=__ns.ReadabilitySize(); __ns.cdb=savedCharacter')
ok('another character defaults independently','other=="standard"')
A.ex('saved=__ns.cdb.readability; __ns.cdb.readability={version=9,textSize="future",private="keep"}')
ok('future preference version is preserved','not __ns.SetReadabilitySize("large") and __ns.cdb.readability.version==9 and __ns.cdb.readability.private=="keep" and __ns.ReadabilitySize()=="standard"')
A.ex('__ns.cdb.readability=saved')
ok('invalid base size falls back to 12 before adjustment','__ns.ReadabilityFontSize(0/0)==16 and __ns.ReadabilityFontSize(100000)==16')
A.ex('''
local f=NewMock(); f:SetFont('Fonts/Locale.ttf',12,'OUTLINE'); font=f
protected=NewMock(); protected:SetFont('Fonts/Protected.ttf',12,''); protected.IsProtected=function() return true end
failed=NewMock(); failed:SetFont('Fonts/Existing.ttf',12,''); failed.SetFont=function() return false end
''')
ok('explicit font apply preserves actual file and flags','__ns.ApplyReadabilityFont(font,12) and select(1,font:GetFont())=="Fonts/Locale.ttf" and select(2,font:GetFont())==16 and select(3,font:GetFont())=="OUTLINE"')
ok('protected widgets are not modified','not __ns.ApplyReadabilityFont(protected,12) and select(2,protected:GetFont())==12')
ok('failed font application reports failure without replacement','not __ns.ApplyReadabilityFont(failed,12) and select(1,failed:GetFont())=="Fonts/Existing.ttf"')
ok('absent font metadata is safely left alone','not __ns.ApplyReadabilityFont(NewMock(),12)')
A.ex('issecretvalue=function(v) return v=="large" end')
ok('secret settings are rejected','not __ns.SetReadabilitySize("large")')
A.ex('issecretvalue=nil')
ok('states carry text including unknown and recorded limits','__ns.ReadabilityStateLabel("approved")=="Approved" and __ns.ReadabilityStateLabel("filled")=="Filled (recorded)" and __ns.ReadabilityStateLabel("novel")=="Unknown"')
A.ex("legend=__ns.ReadabilityLegendRows({{label='|cffff0000Spent|r',valueText='|cff00ff002 gold|r'},{label='Earned',valueText='3 gold'}})")
ok('legend retains explicit series meanings and strips color markup','legend[1].marker=="1" and legend[1].text=="1. Spent: 2 gold" and legend[2].text=="2. Earned: 3 gold"')
A.ex('longLabel=string.rep("龍",60)')
ok('legend preserves complete multibyte labels','__ns.ReadabilityLegendRows({{label=longLabel}})[1].label==longLabel')
A.ex('many={}; for i=1,100 do many[i]={label="series"} end')
ok('legend rows are bounded and detached','# __ns.ReadabilityLegendRows(many)==20 and legend[1].label=="Spent"')
ok('truncated legends explicitly report omitted series','select(2,__ns.ReadabilityLegendRows(many))==true and select(2,__ns.ReadabilityLegendRows({}))==false')

for locale,reject in [('zhCN',False),('koKR',False),('enUS',True)]:
    c=client(locale,reject); c.ex('__ns.SetReadabilitySize("larger"); __ns.OpenReadabilitySettings()')
    check(f'{locale} fallback retained (primary rejected={reject})',c.ev("select(1,EPUGuildReadability.sample:GetFont())=='Fonts/Locale.ttf' and select(2,EPUGuildReadability.sample:GetFont())==18"))

B=client(); B.ex('''__ns.OpenReadabilitySettings(); w=EPUGuildReadability; w:Refresh()
local mt=getmetatable(UIParent)
mt.GetChildren=function() error('recursive traversal') end
mt.GetRegions=function() error('recursive traversal') end
-- The main registry has weak keys. Synthetic parent frames do not retain all
-- child font objects, so collection may shrink its live set between clicks.
-- Count each actual application, never multiply the last snapshot by 100.
__ns.UI:ApplyReadability()
local maxRegistry=__ns.UI.readabilityFontVisits
local setFont=mt.SetFont
local writes={}
mt.SetFont=function(self,...)
  writes[self]=(writes[self] or 0)+1
  return setFont(self,...)
end
warm=made; initialTimers=#__timers; startSets=fontSets
exactPasses=true; boundedPasses=true; singleWrites=true; expectedSets=0
for i=1,100 do
  writes={}
  local before=fontSets
  w.buttons[i%2==0 and 'larger' or 'standard']:Click()
  local visits=__ns.UI.readabilityFontVisits or 0
  expectedSets=expectedSets+#w.fontRows+visits
  exactPasses=exactPasses and fontSets-before==#w.fontRows+visits
  boundedPasses=boundedPasses and visits<=maxRegistry
  for _,count in pairs(writes) do singleWrites=singleWrites and count==1 end
  -- Deliberately exercise weak-registry collection; keep traversal forbidden.
  if i%10==0 then writes={};collectgarbage('collect') end
end
''')
check('100 actual settings clicks allocate no additional widgets',B.ev('made==warm'))
check('application visits only a fixed explicit widget list',B.ev('w.lastFontVisits==#w.fontRows and #w.fontRows==12 and exactPasses and fontSets-startSets==expectedSets'))
check('registry never exceeds warmed bound and each font is written once per click',B.ev('boundedPasses and singleWrites'))
check('count fixture has no hidden extra gold or main refresh work',B.ev('not __ns.UI:IsShown() and EPUGuildGoldTracker==nil'))
check('no timer or per-frame traversal added',B.ev('#__timers==initialTimers and w:GetScript("OnUpdate")==nil'))
check('no runtime errors',not A.ev('__errors') and not B.ev('__errors'))
sys.exit(bool(check.failed))
