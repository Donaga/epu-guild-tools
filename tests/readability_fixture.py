"""Font-aware synthetic clients for readability controls and layout tests."""
from simcore import *
from pathlib import Path

def client(locale='enUS', reject=False, colors=False):
    c=Client.__new__(Client); c.name='Chris Baker'; c.rt=L.LuaRuntime(unpack_returned_tuples=True)
    c.ex(Path(HERE,'stubs.lua').read_text())
    c.ex('''__name='Chris Baker'; __rankName='Officer'; __rankIndex=1; __roster={{'Chris Baker','Officer',1}}
STANDARD_TEXT_FONT='Fonts/Locale.ttf'
fontSets=0;made=0
local mt=getmetatable(UIParent)
mt.SetFont=function(self,path,size,flags)
 fontSets=fontSets+1
 if rejectPrimary and path:find('Inter',1,true) then return false end
 self._font={path,size,flags}; return true
end
mt.GetFont=function(self) if self._font then return unpack(self._font) end end
local fs,tx=mt.CreateFontString,mt.CreateTexture
mt.CreateFontString=function(...) made=made+1; return fs(...) end
mt.CreateTexture=function(...) made=made+1; return tx(...) end
local cf=CreateFrame; CreateFrame=function(...) made=made+1; return cf(...) end
''')
    c.rt.globals().testLocale=locale; c.rt.globals().rejectPrimary=reject
    c.ex("GetLocale=function() return testLocale end")
    if colors:
        c.ex("""local mt=getmetatable(UIParent)
mt.SetTextColor=function(self,r,g,b,a) self.rgb={r,g,b,a or 1} end
mt.SetColorTexture=function(self,r,g,b,a) self.rgb={r,g,b,a or 1} end
""")
    c.ex(f'__load("{ADDON}")')
    return c
