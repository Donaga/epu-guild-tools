"""Clean spending donut retains exact category evidence without crowded callouts."""
from simcore import *
SETUP=r'''
local m=getmetatable(UIParent)
m.SetWordWrap=function(self,v)self.__wrap=v end
m.SetNonSpaceWrap=function(self,v)self.__nonspace=v end
m.GetStringHeight=function(self)
 local s=tostring(self:GetText() or '');local count=0;local width=math.max(1,self:GetWidth());local size=self.__renderSize or 12
 for line in (s..'\n'):gmatch('(.-)\n')do count=count+math.max(1,self.__wrap and math.ceil(#line*size*.5/width) or 1)end
 return math.max(14,count*(size+2))
end
'''
A=Client('Chris Baker',setup=SETUP);clients[A.name]=A;tick(2)
A.ex(r'''
__wire=0;__physical=0;__ns.Send=function()__wire=__wire+1 end;__ns.SendEphemeral=__ns.Send;SendMail=function()__physical=__physical+1 end;GuildInvite=SendMail;SendChatMessage=SendMail
__ns.db.goldTracker={entries={},hourly={},daily={},budgets={}}
for i,cat in ipairs({'vendor','repair','auction','mail','training','flight','trade','loot','other'})do table.insert(__ns.db.goldTracker.entries,{t=time()-1,who=__ns.me,cat=cat,delta=-(i==1 and 1000000 or i)})end
table.insert(__ns.db.goldTracker.entries,{t=time()-1,who=__ns.me,cat='guildbank',delta=-999999})
__summary=__ns.GetGoldSummary(0,true)
__ns.OpenGoldTracker()
function __pie()for _,w in ipairs(EPUGuildGoldTracker.pool.used)do if w.epuPoolKind=='frame:pie'then return w end end end
function __parts(kind)local t={}for _,w in ipairs(__pie().epuPool.used)do if w.epuPoolKind==kind then t[#t+1]=w end end;return t end
function __legends()return __parts('font:12:slice-legend')end
function __hits()return __parts('frame:slice-legend-hit')end
GameTooltip.SetText=function(self,s)self.__title=s end
GameTooltip.AddLine=function(self,s)self.__body=(self.__body or '')..s end
''')
check('all positive categories including tiny expenses retain a legend row',A.ev('#__legends()==9 and #__hits()==9'))
check('donut retains bounded90 colored segments',A.ev("#__parts('texture:ARTWORK:segment')==90"))
check('no outside slice numerals or leader lines are allocated',A.ev("#__parts('font:11:slice-number')==0 and #__parts('texture:ARTWORK:leader')==0"))
check('legend names have no redundant numeric prefixes',A.ev("(function()for _,w in ipairs(__legends())do if w:GetText():match('^%d+%.')then return false end end;return true end)()"))
check('legend labels retain exact amounts and percentages',A.ev("(function()for _,w in ipairs(__legends())do if not w:GetText():find('%%')or not w:GetText():find(': ',1,true)then return false end end;return true end)()"))
check('every visible segment has exact matching legend identity',A.ev("(function()local ids={}for _,h in ipairs(__hits())do ids[h.goldSlice.id]=true end;for _,s in ipairs(__parts('texture:ARTWORK:segment'))do if not ids[s.goldSlice]then return false end end;return true end)()"))
check('transfer gold remains excluded from spending charts',A.ev("(function()local sum=0 for _,h in ipairs(__hits())do if h.goldSlice.id=='guildbank'then return false end;sum=sum+h.goldSlice.value end;return sum==__summary.expense end)()"))
A.ex("for _,h in ipairs(__hits())do if h.goldSlice.id=='training'then __tiny=h;h:GetScript('OnEnter')(h)end end")
check('tiny category hover retains name and exact copper evidence',A.ev("GameTooltip.__title=='Training & Riding' and GameTooltip.__body:find('5c',1,true)~=nil"))
A.ex("GameTooltip.__body='';__tiny:GetScript('OnMouseDown')(__tiny)")
check('legend click preserves exact spending details',A.ev("GameTooltip.__body:find('Recorded spending',1,true)~=nil"))
check('center total has readable explicit scope and wrapping',A.ev("(function()local c=__parts('font:12:center')[1];return c and c:GetText():find('Spent\\n',1,true)==1 and c.__wrap and c.__nonspace and c:GetWidth()==84 end)()"))
A.ex(r'''
__ns.ReadabilityFontSize=function(n)return n+6 end
__ns.ApplyReadabilityFont=function(f,n)f.__baseSize=n;f.__renderSize=n+6 end
for i=1,30 do local name,value=debug.getupvalue(EPUGuildGoldTracker.Refresh,i);if not name then break end;if name=='CATEGORIES'then for _,c in ipairs(value)do if c.id=='training'then __oldLabel=c.label;__testCategory=c;c.label='Training and riding with an unusually long category name for wrapping' end end end end
EPUGuildGoldTracker:Refresh()
''')
check('legend uses larger base fonts with actual readability enlargement',A.ev("(function()for _,w in ipairs(__legends())do if w.__baseSize~=12 or w.__renderSize~=18 then return false end end;return true end)()"))
check('long category wrapping is allocated in hit row height',A.ev("(function()local label,hit for _,w in ipairs(__legends())do if w.goldSlice=='training'then label=w end end;for _,w in ipairs(__hits())do if w.goldSlice.id=='training'then hit=w end end;return label.__wrap and label.__nonspace and label:GetStringHeight()>36 and hit:GetHeight()>=label:GetStringHeight()+4 end)()"))
A.ex('__made=EPUGuildGoldTracker.pool:Made();__framesBefore=#__frames;for i=1,25 do EPUGuildGoldTracker:Refresh()end')
check('twenty-five dense wrapped refreshes retain bounded widgets',A.ev('EPUGuildGoldTracker.pool:Made()==__made and #__frames==__framesBefore'))
check('chart inspection preserves financial totals and history',A.ev('__ns.GetGoldSummary(0,true).expense==__summary.expense and #__ns.db.goldTracker.entries==10'))
check('chart interactions send nothing or perform protected actions',A.ev('__wire==0 and __physical==0 and (__errors or 0)==0'))
A.ex('__testCategory.label=__oldLabel;__ns.db.goldTracker.entries={};EPUGuildGoldTracker:Refresh()')
check('empty expenses hide the donut without stale legend content',A.ev('__pie()==nil'))
sys.exit(bool(check.failed))
